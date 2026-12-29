# Chapter 8

## Why Quantization Is a Moral Question

I'm going to say something that will sound weird and then defend it.

Quantization is a moral question.

Not in the "AI safety is important" hand-wringing sense. In the literal sense that quantization is a choice about what the model will forget, and choices about what a system forgets have consequences, and the people who make those choices have a responsibility to say what they did.

Let me start with the mechanics because the mechanics are clean and the ethics are messy and you need the clean part first.

A transformer's weights are, in training, 16-bit floating-point numbers. Occasionally 32-bit for some parts. Each weight is a real number that came out of gradient descent. In inference, you rarely need 16 bits of precision for every weight. You can round them down. You can round them hard. And the model still works, because the model is redundant — a billion parameters can afford to lose some precision, the same way a photograph can afford to lose some resolution.

The common quantization levels, from gentlest to most aggressive:

· FP8. One byte per weight. Half of FP16. Almost free in quality. NVIDIA's H100, Blackwell, and the modern Chinese accelerators all have native FP8 math. This is the default for serious inference today.
· INT8. One byte, integer. Roughly equivalent quality to FP8 for most purposes. Older, well-understood.
· FP4 / INT4. Half a byte per weight. Four bits. This is where it starts to hurt — quality loss becomes visible on hard tasks, invisible on easy ones. This is where most of the "I can run a 70B model on one card" claims come from.
· 2-bit. Quarter of a byte. Getting aggressive. Quality is genuinely reduced. Some models tolerate it better than others (the BitNet line of work is interesting here — ternary and 1.58-bit models are trained to be quantized, not trained-then-quantized).
· 1-bit. One bit per weight. Only works if you trained for it from the start. Otherwise the model is garbage.
· Ternary (-1, 0, +1). The BitNet b1.58 work. Genuinely interesting because the multiplication becomes an addition, and that changes the hardware picture dramatically.

Now the moral part.

When you quantize a model from FP16 to INT4, you are not compressing it. Compression is lossless. You're degrading it. You're throwing away precision the model was trained to depend on. The model's outputs will still be fluent, still be confident, still be plausible — and they will be, in a hard-to-measure way, worse. They will get more facts wrong. They will follow complex instructions less reliably. They will fail on the long tail of hard reasoning.

And here's the thing that makes this a moral question and not just an engineering trade-off: the failure mode is silent. A quantized model doesn't say "I'm not sure, my precision was reduced." It says the same confident nonsense as a full-precision model. The user can't tell. The operator might not be able to tell. The benchmark might not catch it, because benchmarks over-weight the easy cases where quantization doesn't hurt.

So when an enterprise deploys a quantized model and says "we use a 70B model for customer service," they are making a statement that is technically true and morally incomplete. They are using a 70B model that has been degraded in a specific, undocumented, unmeasured way. And if a customer is harmed by a hallucinated fact or a misparsed instruction, the question of whether that failure was caused by the quantization is a question nobody has the data to answer, because the degradation was never measured.

This matters more than it sounds like for regulated industries. If you're serving a bank or a hospital or a law firm and you say "we use GPT-4 class models," and you actually mean "we use a 4-bit quantized version," you have made a claim that is hard to defend in an audit. The auditor will ask: what is the quality delta between the model you claim and the model you run? And most operators don't know.

ThinkWorks's answer to this is one of the more opinionated parts of the design, and it's the part that fits most naturally with the "burned-in truth" theme of the EPROM.

The quantization decision is made once, by the manufacturer, and it is documented, versioned, and measured. When we burn a base model into the weight ROM, we burn a specific model at a specific bit-width, and that bit-width is part of the machine's identity. It shows up in the TPM measurement, in the attestation, in the inventory, in the SLO. You cannot silently swap in a more-quantized model. You cannot silently swap in a less-quantized model either. The ROM is the machine's commitment, and commitments are visible.

This is the 1995 machine's posture applied to an idea that didn't exist in 1995. The firmware was burned in, so the firmware was what it was, no ambiguity. The weight ROM is burned in, so the base model is what it is, no ambiguity. The adapters are swappable, so the per-tenant customization is fluid, but the floor is solid.

There's a second, deeper point, and it's the one the BitNet people have been making for years: quantization is not purely a compression technique; it's an architectural technique. A ternary model where every weight is -1, 0, or +1 does not need multipliers. It needs adders and sign logic. Which means the silicon is smaller, faster, lower-power, and — crucially — the weights fit in less space, which means more of them fit on-die, which means the memory wall gets pushed back by the architecture itself.

This is the direction the whole field is eventually going to go. Train the model to be quantized. Build the silicon for the quantized model. Put it all on-die. The weight ROM stops being a compromise and becomes the native form.

That's a five-to-ten-year story, not a next-quarter story. But ThinkWorks is designed for a ten-year chassis life, so it's a story we're allowed to care about.

For today, the design rule is simpler and it's the moral one: declare your quantization. Put the bit-width in the machine's identity. Measure the quality delta. Publish it to the tenants who depend on the model. If the quality delta is zero on your workload, great, say so. If it's not, say that too. The failure mode of undeclared quantization is not that the model gets worse — models are allowed to get worse. The failure mode is that nobody knows the model got worse, and the harm lands on a user who was promised something else.
