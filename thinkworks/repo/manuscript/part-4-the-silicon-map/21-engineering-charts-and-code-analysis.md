# Chapter 21

## Engineering Charts and Code Analysis

This chapter is the bridge between the prose and the package. It's where we look at the code we've written across Parts Two and Three and ask the question a good engineer asks: does this actually work, and what does it look like when it doesn't?

The latency budget as a chart

The voice path budget from Part Two is a stack of stage budgets that must sum to 300 ms. Here it is as a stacked bar, with the worst-case budget for each stage:

End-to-end budget: 300 ms
0        60       140      180      200      260      300

|--------|--------|--------|--------|--------|--------|
[ ingress ][  ASR  ][prefill][decode][  TTS  ][ egress ]
  10 ms     60 ms    40 ms   20 ms    60 ms    40 ms


The chart is deliberately not to scale of the median. It's to scale of the budget. The median for each stage is much smaller — the median decode step is a few milliseconds, the median ASR is tens of milliseconds — but the budget is what the pacer enforces, and the pacer marks a frame late when the worst case exceeds the budget. This is the visual version of the argument in Chapter 10: the tail is the product.

Throughput vs. batch size

The batch policy from Part Two makes a specific claim: for a memory-bound decode, step time is roughly flat in batch size, so throughput scales linearly with batch size until you hit a compute or memory limit. Here's what that looks like:

tokens/s (per node)
  ^
  |                                    .─────  compute-bound
  |                              .─────
  |                        .─────
  |                  .─────
  |            .─────
  |      .─────
  | .─────
  |──────────────────────────────────────────> batch size
  |  memory-bound: slope = 1/batch (throughput flat per sequence)


The important thing in this chart is what is not shown: the per-sequence latency. Per-sequence latency is the inverse of the step time, and it is flat in batch size because step time is flat. Batching increases total throughput without improving per-user latency. This is the fact that makes "we're at 95% GPU utilization" a useless statement about responsiveness.

The memory hierarchy on a log scale

The weight geography from Part Two is a set of tiers with latency and bandwidth that differ by orders of magnitude. On a linear scale the tiers collapse; on a log scale they're a staircase:

latency (ns, log)
  10^7 ┤                                    ███ network
       │                                    ███
  10^6 ┤                                    ███
       │                              ███   ███
  10^5 ┤                              ███   ███
       │                        ███   ███   ███
  10^4 ┤                        ███   ███   ███
       │                  ███   ███   ███   ███
  10^3 ┤                  ███   ███   ███   ███
       │            ███   ███   ███   ███   ███
  10^2 ┤            ███   ███   ███   ███   ███
       │      ███   ███   ███   ███   ███   ███
   10  ┤      ███   ███   ███   ███   ███   ███
       │  ███ ███   ███   ███   ███   ███   ███
    1  └──█───█─────█─────█─────█─────█─────█────> tier
          ROM  SRAM  HBM  DDR  NVMe  net


The chart is the argument for ROM in one image. The base weights live in the leftmost tier because they are read on every token. The KV cache lives in HBM because it is written and read on every token but changes. The checkpoints live in NVMe because they are cold. Placement is the design.

Code review: compute_batch_cap

The batch policy code from Part Two has a flaw that I want to name explicitly, because it's the kind of flaw that looks like a simplification and is actually a bug.

python
def compute_batch_cap(slot_budget_ms, measured_step_ms, safety_margin=0.8):
    usable_ms = slot_budget_ms * safety_margin
    if measured_step_ms > usable_ms:
        return BatchCap(0, "...")
    return BatchCap(10_000, "memory-bound decode; time is flat in batch size")


The function returns a hard cap of 10,000 for every case where the step time fits. The comment says this is because decode is memory-bound and time is flat in batch. That's mostly true. But the cap of 10,000 is not a batch cap in any meaningful sense — it's no cap at all, because the KV cache will run out long before 10,000 sequences. The real batch cap is a function of KV memory, not time:

max_batch = (HBM_usable - base_weights) / kv_per_sequence


The function should take the KV memory budget as a parameter and return the minimum of the time-based cap and the memory-based cap. As written, it hands the scheduler a number that looks like a constraint and is actually a no-op. The scheduler will happily try to batch 10,000 sequences and then OOM on the KV cache. This is a bug that would not show up in unit tests (the function returns a plausible number) and would show up in production as a memory allocation failure under load.

The fix is small:

python
def compute_batch_cap(slot_budget_ms, measured_step_ms, kv_memory_budget_mb,
                      kv_per_sequence_mb, safety_margin=0.8):
    usable_ms = slot_budget_ms * safety_margin
    if measured_step_ms > usable_ms:
        return BatchCap(0, "step exceeds slot")
    time_cap = 10_000
    memory_cap = int(kv_memory_budget_mb // kv_per_sequence_mb)
    cap = min(time_cap, memory_cap)
    return BatchCap(cap, f"min(time_cap={time_cap}, memory_cap={memory_cap})")


Code review: TdmPacer

The pacer from Part Two has a subtler issue. It measures each slot independently — it starts a timer, awaits the coroutine, and checks whether the elapsed time exceeded the budget. That's the right thing to measure. But it does not enforce the frame boundary. A frame is 10 ms; if the ingress slot takes 9 ms and the ASR slot takes 9 ms, the frame is 18 ms and the next frame is already late before it starts. The pacer should track the cumulative time within a frame and mark the frame late when the sum exceeds the frame budget, not just when any single slot exceeds its own budget.

The fix is a frame-level accumulator:

python
class TdmPacer:
    def __init__(self, ...):
        self._frame_start = time.perf_counter()
        self._frame_elapsed = 0.0

    async def run_slot(self, stage, coro):
        t0 = time.perf_counter()
        result = await coro
        elapsed = time.perf_counter() - t0
        self._frame_elapsed += elapsed
        budget = self._budget_s(stage)
        if elapsed > budget or self._frame_elapsed > self._frame_budget_s:
            self._mark_late(stage, elapsed, budget)
        return result

    def next_frame(self):
        self._frame_start = time.perf_counter()
        self._frame_elapsed = 0.0


This is the difference between per-slot pacing and frame pacing. The 1995 TDM machine paced at the frame level, because the frame is the unit that the telephone network allocates. The pacer should too.

Code review: RomLoader

The ROM loader from Part Two checks that the PCR matches the expected value and that the manifest has a signature (non-None). It does not actually verify the signature cryptographically. That's a placeholder, and it's a placeholder that's worth flagging because a non-None signature is not a verified signature. The fix is to delegate to an attestation service:

python
def load_weights(manifest_path, tpm, rom_pcr_index, expected_pcr, attestation):
    manifest = RomManifest.read(manifest_path)
    rom_pcr = tpm.read_pcr(rom_pcr_index)
    if rom_pcr != expected_pcr:
        raise RomLoadError(...)
    if not attestation.verify(manifest.digest(), manifest.signature):
        raise RomLoadError("manifest signature invalid")
    return LoadedWeights(...)


The lesson of the code review is that the security code is the code most likely to have a "looks right, isn't verified" placeholder, because the placeholder is invisible unless you read the function body. The code review is the act of reading the function body.

Code review: pareto_frontier

The Pareto frontier implementation is O(n²) in the number of cells. For the 48-cell fast-weight grid that's 2,304 comparisons, which is nothing. But the same function will be called on larger grids (the architecture search space will grow), and O(n²) on 10,000 cells is 100 million comparisons. The fix is a sort-and-sweep for two objectives, or a skyline algorithm for more:

python
def pareto_frontier(results, objectives):
    # Sort by the first objective, sweep, maintain the frontier
    ...


This is not a bug today. It's a scaling issue that will become a bug when the grid grows, and the code review is where you catch it before it does.
