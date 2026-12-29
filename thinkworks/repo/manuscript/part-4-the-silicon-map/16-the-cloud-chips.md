# Chapter 16

## The Cloud Chips

We've spent three parts talking about what the machine needs. Now we have to talk about what actually exists to put inside it.

This is the part of the book that dates fastest, and I want to say that up front so nobody mistakes it for a buying guide. The numbers below are the public numbers as of the mid-2020s. They will be wrong by the time you read this in a way that matters less than you'd think — the architecture is what we're after, and the architecture changes slower than the FLOPs.

The cloud chip landscape in China, as of this writing, has a shape. It's not a flat list of interchangeable parts. It's a stack: one dominant vendor, a handful of credible challengers, and a long tail of specialty parts. The dominant vendor is Huawei. The challengers are Cambricon, Biren, Enflame, MetaX, Iluvatar, Innosilicon, and T-Head. The specialty parts are the non-volatile memory chips we'll get to in Chapters 18 and 19.

Huawei Ascend

The Ascend 910C is the part that matters for the reference machine. It's a SIMD architecture, 800 TFLOPS FP16, 128 GB of HBM at 3.2 TB/s, and 784 GB/s of interconnect bandwidth. Those are the numbers the vendor publishes, and they're the numbers that get quoted in the trade press. The 950PR and 950DT are the roadmap parts: the 950PR lands in Q1 2026 with Huawei's own HBM, and the 950DT follows in Q4 2026. The 950 series is where FP8 and FP4 arrive natively.

Here's the thing about the 910C that the spec sheet doesn't tell you. It is not an H100. It's in the same conversation — the interconnect bandwidth is in the right ballpark, the memory capacity is in the right ballpark, the FP16 throughput is in the right ballpark — but the software is a different animal. The Ascend stack is CANN, not CUDA. The kernels are different, the libraries are different, and the amount of code that has to be rewritten to move a workload from CUDA to CANN is the number that actually determines whether the 910C is a drop-in replacement or a six-month port. For ThinkWorks this matters less than it would for a generic inference vendor, because we're writing the runtime ourselves and we can target whatever the card exposes. For a company trying to move an existing PyTorch stack over, it matters enormously.

Cambricon

Cambricon's MLU 590 and 690 are the inference-specialist parts. The 590 is around 345 TFLOPS FP16 with 96 GB of HBM2e. The 690 is a dual-die package with more than 700 TFLOPS FP16, 196 GB of HBM3, and measured interconnect above 890 Gbps. The 690 is the part that competes with the 910C on paper, and it's the part that's been ramping in 2026.

Cambricon's story is the inference story. They were profitable before it was fashionable, they sold into the CSPs, and their chips are optimized for the decode workload that ThinkWorks's inference nodes actually run. The 690's 196 GB of HBM3 is a lot of memory per card, which is exactly what you want for a machine that's trying to keep the base weights and the KV cache resident at the same time.

Biren

Biren is the cautionary tale and the success story in one. The BR100 is the 2022 flagship: 7nm, CoWoS-S packaging, INT8 2048 TOPS, BF16 1024 TFLOPS, FP32 256 TFLOPS, PCIe 5.0 and CXL. Those numbers were genuinely competitive when they launched. By 2026 the BR100 is a 2022 part being compared to parts that have moved on, and the honest assessment in the trade press is that Biren's product strength is "slightly insufficient" relative to the newer Chinese parts.

What happened to Biren is what happens to a lot of chip companies: the flagship got export-controlled, the follow-on got delayed, and the company had to ship what it could. The current revenue driver is the BR166, a dual-die variant of the BR100 architecture. The BR20X is the next flagship, planned for commercialisation in Q4 2026, with FP8 and FP4 support and a 1024-card optical supernode.

For ThinkWorks, Biren is a lesson more than a choice. The lesson is: the accelerator card is the five-year object, and you should be able to swap it when the vendor's roadmap slips. That's exactly what the passive backplane is for.

Enflame, MetaX, Iluvatar, Innosilicon, T-Head

The rest of the field is where the diversity lives, and diversity is what a modular machine wants.

Enflame's L600 carries 144 GB of on-package memory at 3.6 TB/s and native FP8, on SMIC 7nm. The memory bandwidth is the headline; 3.6 TB/s is in the same conversation as the H200's 4.8 TB/s, and for a decode-bound workload that's the number that matters.

MetaX's C600 is 144 GB of HBM3e with native FP8 and a fully domestic supply chain, risk-produced at the end of 2025 and ramping in H1 2026. The X206 is the AI-for-Science part with full-precision mixed compute.

Iluvatar's Tianyao 300 is the one that makes the strongest claim: third-party measured throughput at 1.05× the H200 on a single card, 144 GB of HBM, 7nm, native FP4/FP8/FP16/BF16, and a 144-GPU supernode in a single rack with about 10.1 TB of aggregate memory. The caveat is in the same sentence: the test methodology and workload conditions haven't been published, so the 1.05× is a claim, not a measurement.

Innosilicon's Fenghua 3 is the memory-capacity play: up to 112 GB of GDDR6 at 2.24 TB/s per card, 78 TFLOPS, 450 W, and a single card rated for 72B-parameter models with eight cards scaling to 685B. It's GDDR6, not HBM, which is why the bandwidth is lower — but the capacity per dollar is the point.

T-Head's M890 is the cloud-vendor custom part: 144 GB of HBM, 800 GB/s of inter-chip interconnect, native FP32 through FP4, and 3× the performance of the previous generation.

The pattern across all of them is the same. 144 GB of memory is becoming the default. FP8 is table stakes. FP4 is arriving. Interconnect is 784–890 GB/s. And the software is the differentiator, not the silicon.
