# Chapter 18

## ROMA, TOM, and the Return of Solid Weights

This is the chapter the whole book has been walking toward.

The ROMA architecture — Read-Only-Memory-based Accelerator — comes out of Shanghai Jiao Tong University, Huiyi Smart, and Microsoft Research Asia. The premise is exactly the one we've been building: the base weights of a language model are read on every decode step, they never change during inference, and therefore they belong in read-only memory on the chip, not in HBM somewhere else. The paper reports a 7nm TSMC implementation with 1.86 GB of ROM and 304 MB of SRAM, supporting a 4-bit 3B LLaMA model or a 2-bit 8B LLaMA model entirely in ROM, with a KV cache up to 4K and LoRA modules up to rank 64 in SRAM.

The performance numbers are the ones that made the field pay attention: time-to-first-token of 5.6 ms for a 256-token input, 140.2 ms for a 4K input, and decoding throughput up to 31.8K tokens per second. The headline number that gets quoted is "20,000 tokens/s" for on-device inference.

Let me put those numbers in context, because they are not magic and it's important to understand why.

The 31.8K tokens/s is decode throughput — the rate at which the model generates tokens after the prompt has been processed. The 5.6 ms TTFT is prefill latency — the time to process the prompt. These are two different numbers and they're often conflated in press coverage. The decode throughput is high because the weights are in ROM, which is fast — the read latency is much lower than an HBM read, and the energy per bit is much lower. The prefill is slower because prefill is compute-bound (it's a big matrix multiply over the whole prompt), not memory-bound, and the ROMA's compute is sized for the decode path.

This is the first thing to understand about ROM: it wins on the decode path and doesn't help much on prefill. The decode path is the memory wall. The prefill path is a compute problem. If your workload is long-context prefill, ROM won't save you. If your workload is conversational decode — which is exactly the ThinkWorks voice path — ROM is a direct hit on the bottleneck.

The second thing is the LOra/SRAM split. ROMA pairs the ROM with 304 MB of SRAM that holds the LoRA adapters. This is the "solid base, liquid edges" pattern we described in Part One. The base model is burned in; the adapters are swappable. The machine's character is fixed; its customization is fluid.

The third thing is TOM, the ternary extension. TOM takes the ROMA idea and applies it to ternary quantized models — the BitNet b1.58 family where every weight is -1, 0, or +1. The trick is that ternary weights are sparse — a large fraction of them are zero — and the zeros don't need to be stored at all. TOM synthesizes the ROM content as a combinational logic function from address to output bits, ties the zero-valued outputs to ground, and runs common sub-expression elimination over the resulting logic to share gates between weights that happen to have the same bit pattern. The paper reports 15.0 MB/mm² of memory density, which is 5.2× a same-node compiler-generated ROM and 3.3× same-node SRAM, reaching 25.3 MB/mm² at 95% zero-bit ratio.

This is the real return of the EPROM idea. The 1995 EPROM was a grid of floating gates. TOM's ROM is a synthesized logic function. But the property is the same: the weights are not stored; they are baked into the circuit. The difference is that the 1995 EPROM baked in bits and TOM bakes in logic. The density is three orders of magnitude better, and the reason is that the logic-synthesis approach exploits structure that the bit-storage approach cannot.

Here's the engineering consequence that matters for ThinkWorks. The weight ROM module (TW-ROM-W) is not a commodity part. It's a design — a specific model, at a specific bit-width, synthesized into a specific ROM. That's why the ROM is a card and not a chip on the motherboard: the card is the unit of change. You rotate the card, you re-attest, you re-measure. The chassis stays.
