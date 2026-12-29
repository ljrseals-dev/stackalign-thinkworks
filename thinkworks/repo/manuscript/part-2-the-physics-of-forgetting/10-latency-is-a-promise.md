# Chapter 10

## Latency Is a Promise

We've done throughput. Throughput is the easy part because throughput is an average. You can average over time and the number comes out fine.

Latency is not an average. Latency is a distribution, and the only part of the distribution that matters is the tail.

Here's what I mean. Suppose your system has a median latency of 100 milliseconds and a 99th-percentile latency of 10 seconds. The median looks great. Users would say the system is fast. But one in a hundred requests takes ten seconds, and the user who gets that request doesn't experience "a fast system with some outliers." They experience "the system is broken." And in a voice conversation, one in a hundred is terrible — it means every couple of minutes of conversation, the system goes silent for ten seconds and the caller hangs up.

So the first rule of latency work is: the tail is the product.

The second rule is: variability is worse than slowness. A system that always takes 500 milliseconds is easier to use than a system that takes 100 milliseconds most of the time and 2 seconds occasionally, even though the average of the first is worse. Human beings handle predictability beautifully and handle unpredictability terribly. This is the deep reason why the 1995 machine was built around TDM: TDM is not fast, TDM is predictable. The slot is always the same size, always comes at the same time. The caller never gets a surprise.

A modern inference stack is almost the opposite of TDM. It is a pile of queues: the HTTP queue, the batch queue, the scheduler queue, the KV cache allocation queue, the CUDA kernel queue, the PCIe transaction queue. Every queue adds latency and, worse, every queue adds variability, because the wait time at a queue depends on what else is in the queue, and what else is in the queue depends on load, and load is unpredictable.

Queueing theory has the ugly math on this. The wait time at a queue with utilization ρ is roughly proportional to ρ/(1−ρ). When ρ = 0.5, the wait is 1 unit. When ρ = 0.8, the wait is 4 units. When ρ = 0.95, the wait is 19 units. The latency explodes as you approach full utilization, and the explosion is nonlinear. This is why "the GPU is 95% utilized" is a red flag for latency, not a victory. A 95% utilized queue has wait times 19 times the service time.

The way the 1995 machine dealt with this was to not have queues. TDM has no queue. Every channel has a slot. The slot is the queue, and the slot is empty if there's nothing to put in it. Wasted slots are the price of zero variability. The machine is "inefficient" — some percentage of slots go unused — and it is predictable, which is what the telephone company needs.

We are not going to rebuild ThinkWorks on TDM. That would be insane. But we are going to rebuild ThinkWorks with TDM as the analogy, because the analogy tells us what to do:

Reserve capacity. Bound queues. Schedule the hot path. Let the cold path take the leftovers.

Concretely, the ThinkWorks latency design has five commitments:

Commitment one: the voice path has a slot-based calendar. Every voice frame is 10 milliseconds (100 frames per second, matching a common telephony cadence). Within each frame, each stage of the voice path — ASR, prefill, decode, TTS — has a budget. If a stage misses its budget, the frame is marked late and an error-budget unit is consumed. The scheduler does not try to catch up by running faster later; catching up creates variability. It just marks the frame late and moves on.

Commitment two: the hot path does not share a queue with the cold path. Telemetry, checkpointing, model loading, adapter swapping — all of these are physically separated from the voice path. They use different queues, different bandwidth reservations, different CPU cores. The voice path's worst-case latency is a property of the voice path alone.

Commitment three: batch size is bounded per slot, not per throughput target. A batching scheduler that increases batch size when load increases will increase tail latency. Our scheduler has a hard cap on batch size per decode step, chosen so the worst-case decode time fits in its slot. Throughput is managed by adding nodes, not by increasing batch size. (This is the SRE principle of "scale out, not up" applied to latency engineering.)

Commitment four: the tail is measured continuously and published. p50, p95, p99, p999 of time-to-first-token, per-stage and end-to-end, are first-class metrics. The error budget policy freezes releases when the p99 budget is exhausted. This is straight out of the Google SRE playbook, which is where the "Google project documentation" flavor of this design comes from.

Commitment five: the latency budget is written down and defended. The reference budget for a voice response is:

Stage Budget (ms) Notes
End-of-speech detection 60 Streaming, so most of it overlaps with ASR
Final ASR of last words 80 Card-local, bounded
Prefill 40 First token's attention
First token decode 20 The wall
TTS first audio 60 Card-local, streaming
Egress to caller 40 DPU pacing
Total 300 End-to-end target

Each stage's budget is a worst-case budget, not a median. A stage that has a 5 ms median and a 200 ms p99 violates the budget, even if the median is great. The scheduler treats budget violations as errors, and the error budget is what triggers a release freeze.

The 1995 machine understood this. Its whole architecture was a written-down latency budget enforced at the interface. We are doing the same thing at a larger scale, with more stages, on faster fabric. The shape is the same. The shape is always the same.

The last thing to say about latency is the thing that's hard for engineers to accept: latency is a product decision, not a technical one. When a product says "the assistant responds in under a second," that is a promise made to a human being. It is not a tuning target. It is not a stretch goal. It is a promise. And a promise you can't keep is worse than no promise at all, because the user built a habit around it, and then you broke the habit, and habits are how humans trust machines.

This is why the ThinkWorks SLO is written in plain language first and technical metrics second. The plain language is: "A caller will hear the beginning of a response within 300 milliseconds of finishing their sentence, 99 times out of 100." The technical metrics are the p99 of each stage, and they exist to make that sentence true.

If the machine can't keep that promise, we don't ship the machine. It's that simple. It's also that hard.
