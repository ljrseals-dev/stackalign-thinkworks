# Chapter 9

## The Bandwidth Budget

Alright. Let's do the arithmetic out loud. This chapter is the one people skip and it's the one they shouldn't.

We're going to build a bandwidth budget for a single ThinkWorks node, doing a single workload: real-time voice conversation for a fleet of concurrent callers.

The workload. Suppose the node is serving 64 concurrent voice conversations. For each conversation, the caller speaks in turns, and we need to generate tokens fast enough to respond in under 300 milliseconds from end-of-speech. Let's say each response is 40 tokens and the generation rate target is 25 tokens per second per conversation (this is a lot — 25 tok/s is comfortably conversational and a bit fast).

The model. A base language model of 8 billion parameters, quantized to 4 bits for the weight ROM. That's 4 gigabytes of weights. (8e9 × 0.5 bytes = 4e9 bytes.) There's also a per-tenant LoRA adapter of about 50 million parameters at 8 bits = 50 megabytes, and a KV cache of about 128 kilobytes per sequence at 4K context. Let's not get into the KV cache math in detail; just note that it's small per sequence and grows with context.

The base weight read. If the 4 GB of base weights live in HBM (worst case) and the node has 8 TB/s of aggregate HBM bandwidth across its accelerator cards, then reading the whole base once takes 0.5 milliseconds. That's the floor per decode step if the weights are only read once per step, which is the batching premise.

Batching. Let's say we batch 64 sequences together (one per conversation). Every decode step reads 4 GB of weights and produces 64 tokens, one per sequence. Time per step: 0.5 ms (bandwidth) plus compute time (let's say 0.2 ms) = 0.7 ms. Tokens per second per sequence: 1 / 0.0007 ≈ 1400. Way faster than we need. We're not bandwidth-bound at all at this scale.

Wait — that can't be right. Let me check.

4 GB weights, 8 TB/s HBM = 0.5 ms. 64 tokens per step = 64 / 0.0005 = 128,000 tokens per second total throughput across the batch. Per sequence: 128000/64 = 2000 tok/s. That's way above 25 tok/s.

Right. So for an 8B model on a modern multi-card accelerator node, we are not memory-bandwidth-bound at 64 concurrent sequences. We have enormous headroom. The memory wall is a wall for large models and small accelerators. At 8B and 8 TB/s, we're fine.

So where does the wall actually bite for ThinkWorks?

Three places.

First: the weight ROM latency, if we go the ROM route. ROM is fast, but it's not free. Reading 4 GB from on-die ROM at, say, 20 TB/s (this is the kind of number the ROMA work implies for its on-die weight bandwidth) takes 0.2 ms. Fine. The point of ROM is not raw bandwidth, it's latency and energy per bit — the ROM read is much lower energy than an HBM read, which matters because the machine is running at 10 kW and every joule is heat. So the ROM isn't a throughput win at 8B. It's an efficiency win. It's the reason we can do 64 conversations on 10 kW instead of 10 kW × 2.

Second: the cross-card traffic. If the 8B model is sharded across 4 accelerator cards (each holding 1 GB of weights), then each decode step requires each card to read its 1 GB and then exchange partial results with the other cards. The partial result is small — a few megabytes of activation. But it crosses PCIe or NVLink. Let's say it's 4 MB per step over PCIe 6.0 x16 (256 GB/s per direction): 4 MB / 256 GB/s = 15 microseconds. Negligible. Over NVLink 4 (450 GB/s per direction): 9 microseconds. Also negligible. So for an 8B model, cross-card traffic is not the bottleneck.

Third: the cross-node traffic. If the model is sharded across chassis, the traffic crosses the 800G fabric (100 GB/s per port). 4 MB per step over 100 GB/s = 40 microseconds. Still small — but now we're in the tens of microseconds per step, and the switching latency of a network is also in the tens of microseconds, so it starts to matter. The rule of thumb is: shard within a chassis (NVLink or PCIe), don't shard across chassis if you can help it. Across chassis, you're better off replicating the model and load-balancing than you are sharding it.

So the bandwidth budget says something that's actually reassuring: for the ThinkWorks reference workload (8B model, 64 voice conversations, 25 tok/s target), the machine is not bandwidth-bound, and the place where bandwidth does matter is energy per bit (which is where ROM wins) and cross-chassis sharding (which we avoid by design).

Now let me do the same math for a bigger model, because the reader deserves to see where the wall actually appears.

Bigger workload: a 70B model at FP8 (70 GB), on a node with 4 accelerator cards, each with 3.35 TB/s HBM. Per decode step, each card reads 17.5 GB (its shard). Time: 17.5 GB / 3.35 TB/s = 5.2 ms. Plus cross-card exchange (small). Plus compute (~3 ms). Total ~8-10 ms per step. Per-sequence throughput at batch 16: 1/(0.01) × ... wait, per sequence it's still 1/(0.01) = 100 tok/s per sequence at batch 1, same at batch 16. Because each step produces one token per sequence in the batch.

Hmm, no — 100 tok/s per sequence at 10 ms/step. That's fine. The batching helps total throughput but per-sequence is 100 tok/s. Good enough for text chat, maybe marginal for voice (voice wants 25 tok/s minimum, and 100 is comfortable).

So a 70B model on 4 cards at FP8 is fine for voice, barely. On 8 cards it's very fine. On 1 card it does not fit. This is why "run a 70B model on one GPU" stories always involve either heavy quantization (FP4 or 2-bit) or a model that's actually much smaller than advertised (a 70B MoE that activates 10B parameters per token is a 10B workload with 70B of storage).

And that's the case where the wall bites hard: a 70B dense model on a single accelerator, at full precision, with a small batch. That's where you go from 25 tok/s to 5 tok/s to 1 tok/s. That's the wall.

The lesson for the ThinkWorks design: know your model, know its size, know its placement, and do the arithmetic before you buy the cards. The reference configuration (8B base on weight ROM, 4 accelerator cards for the decode, 2 ASR cards) is chosen precisely because the arithmetic works out with headroom. We are not building the biggest possible machine. We are building a machine whose latency and throughput are guaranteed, which is a different and more valuable thing.
