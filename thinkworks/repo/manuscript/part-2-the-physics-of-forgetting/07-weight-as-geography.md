# Chapter 7

## Weight as Geography

I want to kill a metaphor. The metaphor is "weights are data." Weights are not data. Data sits in a database and you go get it when you need it. Weights are terrain. They are the shape of the machine's thinking. They are always there, always being read, always defining what the machine can do.

Once you start thinking of weights as terrain, the whole question changes from "how do I store them" to "where do they live." And the answer to that question is a geography.

A modern AI server has, give or take, four places a weight can live:

Place one: on the accelerator's die. The absolute closest spot. This is ROM, or dedicated on-chip SRAM, or a tightly-coupled non-volatile technology. Latency is on the order of nanoseconds. Bandwidth is whatever the chip's internal fabric can do, which is enormous. Capacity, though, is the tiny problem. On-die storage is expensive and limited. You cannot put a 70B model on-die.

Place two: in HBM attached to the accelerator. This is where weights actually live today. HBM is stacked DRAM, very high bandwidth (3-8 TB/s on modern parts), very expensive per byte, and critically volatile. Latency is on the order of hundreds of nanoseconds. Capacity per accelerator is tens of gigabytes.

Place three: in host DDR. Slower than HBM (hundreds of GB/s), much larger (up to terabytes), cheaper, still volatile. Used for checkpointing and for the increasingly popular practice of keeping a "cold" copy of the model in host memory and streaming it to the accelerator on demand.

Place four: in storage or across the network. NVMe is gigabytes per second, terabytes of capacity. The network is tens of gigabytes per second per link and everything else is in the switching. Latency is milliseconds to tens of milliseconds. This is where checkpoints go, and this is where you never want a weight to live if the machine is actually trying to think.

So the geography looks like this:

Tier Latency Bandwidth Capacity Volatility
On-die ROM/SRAM ~ns ~TB/s (internal) MB NV / V
HBM ~hundreds ns 3–8 TB/s tens of GB V
Host DDR ~hundreds ns to µs hundreds GB/s TB V
NVMe ~µs–ms GB/s tens of TB NV
Network ~ms per-link effectively infinite —

The whole game of designing a thinking machine is: assign each type of weight to the right tier, and make sure the tier can keep up with the compute it feeds.

Let's do the assignment for a ThinkWorks-class machine. It's simpler than you'd think once you say it out loud.

Base model weights. Read on every token, by every request, forever. This is the most-fetched thing in the machine. It wants to be as close to the compute as physically possible. That means: as much of it as we can possibly fit goes on-die in ROM. The ROMA/TOM work is exactly this: quantized base weights solidified in read-only memory, with the arithmetic happening against the ROM directly. Whatever doesn't fit goes to HBM. But the goal is to make as much as possible fit in ROM, because every weight that lives in ROM is a weight that isn't crossing the memory wall.

LoRA adapters. These are small — millions of parameters, not billions. They're per-tenant, per-task. They change often. They are read on every token for their tenant's requests, but not by every request. They belong in a fast, writable, swappable tier. SRAM on the accelerator, or in the ROM module's companion SRAM, or in a dedicated adapter cache. Small enough to fit, fast enough to serve, writable enough to swap.

KV cache. This is the per-request state of attention, and it's written and read every token. It's big — for a long-context request it can be tens or hundreds of megabytes per sequence. It wants high bandwidth and high capacity. HBM. Always HBM. It's also the thing that makes batching hurt sometimes, because the KV cache grows with the batch size and the batch size is how you amortize the weights.

Checkpoints. Cold. Rarely read. Storage. NVMe.

Activations. Per-token, per-layer scratch. HBM or on-die SRAM. Doesn't matter much, they're small.

The insight that falls out of doing this exercise is that most of the memory-wall problem is a placement problem. The base weights are the fetchee. The KV cache is the fetcher. They compete for the same HBM. Every byte of KV cache you allocate is a byte of HBM you cannot give to base weights, which pushes more of the base weights to a slower tier, which moves the wall.

And here's the thing: the 1995 machine had already done this placement correctly in miniature, and we didn't learn from it. The 1995 machine's recognizer was the base weights — it lived on the daughter card, in local ROM or local memory, right next to the arithmetic. Its per-call state was in volatile RAM. It put the fetchee where the compute was and the changing bits somewhere cheaper. That's the whole placement decision. It's the same decision we're making thirty years later at a scale a million times bigger.

Laila's counterpoint, which I'm obligated to include because she's right: the modern model is big enough that "put it all in ROM" isn't feasible for the largest models, and you need the hierarchy. Fine. The design isn't "everything on-die." The design is "the base as much on-die as possible, with the hierarchy descending from there in the right order." That's what the weight hierarchy in the ThinkWorks spec is: ROM → SRAM → HBM → NVMe, each tier assigned to a specific kind of weight, each tier documented, each tier monitored.

The geography is the machine. Get it wrong and you have a slow machine that looks fast on a spec sheet. Get it right and you have a fast machine that stays fast.
