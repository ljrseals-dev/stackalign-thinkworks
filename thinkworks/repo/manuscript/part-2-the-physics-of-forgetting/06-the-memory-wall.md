# Chapter 6

## The Memory Wall

Here's a thing that trips people up. They hear "GPU" and they think fast computer. And it is a fast computer. An H100 will do something like a thousand trillion half-precision floating-point operations per second. That's a number so large it stops meaning anything. A thousand trillion. Per second.

And then you ask it to generate a token of text and it sits there like a dog waiting for you to throw the ball.

Why? Because the GPU isn't slow. The GPU is starving. It's a jet engine bolted to a fuel line the width of a drinking straw. The arithmetic is fine. The arithmetic was never the problem. The problem is that before the GPU can multiply two numbers, it has to go get the numbers, and going to get the numbers takes longer than the multiply. Much longer. Like, a hundred times longer.

This is the memory wall, and it is the single most important fact about modern AI hardware, and almost nobody who talks about AI on television has any idea it exists.

Let me put it in numbers, because the numbers are where you stop being able to hand-wave.

A modern transformer model, in the middle of generating a token, has to read every weight it owns. Every single one. Not most of them. Every one. The matrix multiply that drives the model touches the whole parameter set on every decode step. That's the fundamental operation: you have a giant matrix of numbers and you're multiplying it against a small vector, and the small vector changes but the giant matrix doesn't. So you read the giant matrix. Over and over. Once per token.

So: a 70-billion-parameter model stored at FP16 is 140 gigabytes. (Two bytes per parameter. 70 billion times 2. Yes.) An H100 SXM has 3.35 terabytes per second of memory bandwidth. Divide 140 gigabytes by 3.35 terabytes per second and you get about 42 milliseconds. That's the absolute floor — the fastest that machine can possibly produce one token, assuming the arithmetic took zero time, which it doesn't, but pretend it does.

42 milliseconds per token is 24 tokens per second. That's it. That's the ceiling. You cannot beat it with better code, better kernels, better anything. You can only beat it by changing one of the two numbers: make the model smaller in bytes, or get more bandwidth.

This is why every interesting thing in inference optimization is really just an attack on one of those two numbers. Quantization attacks the first. Batching partially attacks the second by amortizing the read. Cache tricks attack the first. Speculative decoding attacks neither directly but produces more tokens per read — which is the same thing as amortizing. And weight-on-chip architectures like the ROMA work we'll get to in Part Four eliminate the read entirely by putting the weights where the arithmetic is.

The industry has gotten very good at the first attack. You can run a 70B model at 4-bit and it's 35 gigabytes instead of 140, so your floor drops to 10 milliseconds, so your ceiling rises to 96 tokens per second. That's a 4x improvement from a change that sounds like "we used smaller numbers." And it is a real improvement. It is also, and this is important, a lie you are telling the model. More on that in Chapter 8.

The batching trick deserves a plain explanation because it confuses people. Suppose you have 32 users asking questions at the same time. The naive thing is to answer them one at a time, which means 32 separate weight reads. The smart thing is to stack their 32 vectors into one big vector and do one matrix multiply against the weights. You read the weights once and you get 32 tokens out of it, one per user. So your total throughput goes up 32x. But here's the part that people miss: each individual user's tokens-per-second does not improve. They still wait 42 milliseconds between their tokens. All 32 of them wait 42 milliseconds, in parallel. Batching is a throughput win, not a latency win. The user experience is unchanged.

This is why you can have a GPU that is "95% utilized" and still have users complaining about latency. The GPU is busy. The GPU is always busy when a request is in flight, because it's always reading weights. Busyness is not the same as responsiveness.

Now, the wall has a second face, which is the one that matters most for ThinkWorks.

The numbers I just gave assume the model fits. 140 gigabytes fits in an H100's 80 gigabytes? No. It doesn't. So in practice you shard the model across 4 cards, each holding 35 gigabytes, and now every token requires each card to do its slice of the multiply and then exchange partial results with the other cards. That exchange goes over NVLink, which is fast, or over PCIe, which is slower, or over Ethernet, which is slower still.

On NVLink, the exchange is fast enough to be mostly hidden. On PCIe, it's not. And on a network fabric — which is what you need if you want to shard across more than the 8 GPUs in one chassis — it absolutely is not. The memory wall has a sub-wall called the interconnect wall, and it hits you the moment you cross the boundary of a single accelerator's memory.

Here's the punchline, and it's the reason this book exists.

Everything we just did was about moving weights. Fetching them from HBM, sharding them across cards, exchanging partial results. Every single one of those operations exists only because the weights are not where the compute is. If the weights were already inside the chip, none of those operations would happen. The 42 milliseconds would collapse to whatever the ROM read time is, which is much, much less than HBM read time, and the interconnect traffic would collapse to whatever the tiny partial sums need, which is kilobytes not gigabytes.

The 1995 machine did not have this problem. Its recognizer was small enough that the whole model lived in the daughter card's local memory. The read was local. The memory wall was a low fence you could step over. We built the wall ourselves, over thirty years, by making models bigger and memories not-bigger-enough, and now we're standing on the wrong side of it looking confused.

The way back is not to make models small again. That's not going to happen and it shouldn't. The way back is to put the weights where the compute is, using modern non-volatile density. That's the whole thesis of Part Four.

But before we get there, we need to talk about where weights live, because that's the next thing people get wrong.
