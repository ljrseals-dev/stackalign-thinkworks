# Chapter 20

## Reading the Spec Sheet Honestly

I want to end the descriptive part of this book with a chapter that is essentially a warning label.

Every number in the tables above is a vendor number, or a press number, or a leaked number. None of them is a measurement on your workload. The gap between a vendor number and a measurement on your workload is the single largest source of error in hardware selection, and it is almost never discussed honestly.

Here are the seven ways a spec sheet lies to you, in rough order of how much they cost.

One: the FLOPs number is not the number you care about. FP16 TFLOPS is a peak number measured on a dense matrix multiply with no memory traffic. Your workload is a decode step that reads weights from memory and does a small matrix multiply. The FLOPs number is the ceiling on a workload you don't run. The number you care about is achieved tokens per second on your model at your batch size.

Two: the memory bandwidth number is a peak, not a sustained. HBM bandwidth is quoted at the maximum the interface can do with a perfectly streaming access pattern. Real decode access patterns are not perfectly streaming. The achieved bandwidth is typically 60–80% of peak, and the variance is as important as the mean.

Three: "supports FP8" does not mean "fast at FP8." A card can support FP8 in the sense that the instruction exists, and still have a tensor core that is sized for FP16 and runs FP8 at the same rate as FP16. The FP8 speedup is a separate claim from the FP8 support claim, and the two are routinely conflated.

Four: the interconnect bandwidth is per-card, and the topology matters more than the number. 784 GB/s of NVLink-class interconnect sounds like a lot until you realize that a ring topology with 8 cards has an all-reduce cost that scales with the number of hops. The effective bandwidth for a collective operation is not the link bandwidth.

Five: the memory capacity is total, not usable. 144 GB of HBM is 144 GB before the KV cache, before the activations, before the framework's workspace, before the fragmentation. The usable capacity for weights is typically 70–80% of the total. A 70B model at FP8 is 70 GB; on a 144 GB card you have maybe 100 GB usable, so you have 30 GB for KV and activations. That's tight, and "tight" is the word that means "your batch size will be smaller than you hoped."

Six: the power number is TDP, not actual. TDP is a design point, not a measurement. A card rated at 450 W may draw 300 W on your workload and 550 W on a burst. The cooling has to be sized for the burst; the power bill is sized for the average. They are different numbers and the spec sheet gives you one of them.

Seven: the software is not in the spec sheet at all, and it is the number that matters most. A card with 800 TFLOPS and a half-finished compiler is slower than a card with 400 TFLOPS and a mature one. The software maturity is invisible on a data sheet and decisive in production. The only way to know is to run your workload, and the only way to run your workload is to have already chosen the card. This is the fundamental circularity of hardware selection, and the only honest response is to insist on a measured trial before purchase.

This is why the ThinkWorks engineering package has a hardware selection module and a spec sheet parser that flags exactly these claims. The parser doesn't make the decision. It makes the claims explicit so the decision can be made with the claims in front of you.
