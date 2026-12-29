# Chapter 14

## What a Search Server Needs From Its Silicon

We've talked about what an inference server needs. Now we have to talk about what a search server needs, because they are not the same thing, and the difference is exactly what makes Brute Genius a modern-accelerator workload and not a 1990s workload.

An inference server is a decode-bound workload. It generates tokens one at a time, in a chain, and each token depends on the previous one. The bottleneck is memory bandwidth: the weights have to be read every token, and the read is the cost. We spent Chapter 6 on this and I won't repeat it.

A search server is a train-bound workload. It evaluates candidate architectures by training them — gradient descent, forward and backward passes, over a dataset, for a number of steps. The bottleneck is floating-point operations, not memory bandwidth. It's a completely different computational profile.

This difference matters enormously for the hardware.

For inference, the accelerator's memory bandwidth is the number you care about. HBM3e, high bandwidth, large capacity, low latency. The FLOPs are almost irrelevant — you have plenty of FLOPs and you're never FLOP-bound. The inference machine is a memory machine with a calculator attached.

For search, the accelerator's compute throughput is the number you care about. The FLOPs are the bottleneck; the memory bandwidth is mostly fine because the working set of a training run is smaller relative to the compute than the working set of a decode is. The search machine is a calculator with memory attached.

This is why Brute Genius's xpu_probe wants H100/A100/L40S class hardware. Those are training-class accelerators. They have a lot of compute, a lot of fast memory, and — critically — a lot of interconnect for the multi-accelerator training that a search requires. The inference machine wants a fast memory; the search machine wants fast math.

There's a second difference that's less obvious but just as important. Inference is stateless between requests, mostly — each request is independent, and the server can batch requests freely because there's no dependency between them. Search is stateful within an evaluation — a candidate architecture's training run has a state (the optimizer's momentum, the learning rate schedule, the data iterator's position) that must be preserved across steps. You can't batch different candidates together the way you can batch different requests, because each candidate has its own state and its own gradient history.

This means the search server's batching pattern is different. Inference batches across requests; search batches within a request (gradient accumulation, multi-GPU training). The inference server's fabric is about serving many small requests; the search server's fabric is about synchronizing a few large training runs. Different fabrics, different latencies, different bandwidth patterns.

Now, Brute Genius's sharding — the thing that makes it a distributed search — is a third pattern, distinct from both. The search space is sharded across accelerators, and each accelerator evaluates a slice of the space independently. The accelerators don't share state; they share results. Each accelerator reports its slice's scores; the coordinator aggregates them into the Pareto frontier.

This is embarrassingly parallel work. The slices don't need to talk to each other during evaluation. They only need to report at the end. This is the best kind of parallel work for a search server, because it means the fabric can be slow without hurting throughput. The evaluation is compute-bound, and the compute is local to each accelerator; the communication is rare and small.

So the search server's fabric requirements are lower than the inference server's — which is a nice inversion. The inference server needs a fast fabric because every token crosses it; the search server needs a wide fabric because the evaluations are large, but not a fast fabric because the evaluations are independent. Different optimal designs.

Now, the memory requirements. Search needs a lot of memory for two reasons. First, the training state — the optimizer state, the gradients, the activations — is much larger than the inference state. Second, the search itself generates a lot of intermediate data — every candidate's training curve, every candidate's checkpoints, every candidate's evaluation metrics. The search server is a data factory; it produces more data than it consumes.

This means the search server wants a lot of storage, not just a lot of memory. NVMe, with a fast local filesystem, is not optional — it's the thing that makes the search useful, because the data the search produces is the thing the human researcher actually needs. The winner is one cell; the landscape is every cell, and the landscape is data.

This is a point that gets lost in the "search server" discussion. People think of a search as a compute workload, and it is, but the output of a search is not a model; it's a report. The report is the thing the researcher reads and uses. So the search server's storage and observability are as important as its compute.

Brute Genius, from what I can tell, handles this correctly. It doesn't just return "the winner." It returns the Pareto frontier, the per-cell scores, the per-cell training curves, the per-cell configurations. It's a report generator as much as a search engine. The report is the product.

Now, the hardware seam. Brute Genius expects modern accelerators. Let me be precise about what that means.

It needs, at minimum:

· A CUDA-capable (or ROCm-capable) GPU with enough memory to hold the training state of a candidate architecture. For a small candidate, this is a few gigabytes. For a large candidate, it's tens of gigabytes.
· A modern compute API — CUDA 12 or later, or ROCm, or one of the Chinese accelerator APIs (CANN, the Huawei stack; MXMACA, the Moore Threads stack; etc.). The tool doesn't care which accelerator; it cares that the accelerator has a usable programming model.
· Enough FLOPs to train a candidate architecture in a reasonable time. This is where the "modern" part is load-bearing. A 1990s GPU has maybe a few gigaflops; a modern accelerator has hundreds of teraflops. The search takes minutes on a modern accelerator and centuries on a 1990s GPU. The difference between "minutes" and "centuries" is the difference between a research method and a thought experiment.

So the answer to the question "what does Brute Genius need from its silicon" is: it needs a modern accelerator because it needs to train, and training is FLOP-bound, and FLOPs are the thing that modern accelerators have and 1990s hardware doesn't.

This is the same answer as the rest of the book, stated for the search workload instead of the inference workload. The 1990s machine could do its speech recognition because the recognition was small and the work was memory-bound and the memory was close. The 1990s machine could not do an exhaustive architecture search because the search is large and the work is compute-bound and the compute is far away — and "far away" in 1990s terms means "nonexistent." A 1990s GPU has about 10^9 FLOPs per second; a modern accelerator has about 10^15. The gap is six orders of magnitude, and six orders of magnitude is the difference between a search that takes weeks and a search that takes seconds.

So: Brute Genius is a tool for the modern accelerator era, and it cannot be backported. I want this to be crystal clear, because the earlier chapters of this book have been somewhat friendly to 1990s hardware, and this chapter is the corrective. The 1990s machine is a design pattern, not a compute platform. We borrow its architecture — passive backplane, daughter cards, weight ROM, TDM pacing — and we run it on modern silicon. We do not try to run modern silicon on 1990s hardware. That's not a limitation; that's the whole point.
