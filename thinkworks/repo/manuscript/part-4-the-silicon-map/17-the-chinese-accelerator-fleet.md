# Chapter 17

## The Chinese Accelerator Fleet

Let me put the numbers in one place, because a list of prose paragraphs is not a decision tool.

Vendor Part Memory Bandwidth Compute (headline) Notes
Huawei Ascend 910C 128 GB HBM 3.2 TB/s 800 TFLOPS FP16 SIMD; CANN software stack
Huawei Ascend 950PR/DT roadmap roadmap FP8/FP4 native 950PR Q1 2026, 950DT Q4 2026
Cambricon MLU 590 96 GB HBM2e — ~345 TFLOPS FP16 inference specialist
Cambricon MLU 690 196 GB HBM3 — 700 TFLOPS FP16 dual-die; 890 Gbps interconnect
Biren BR100 — — 2048 TOPS INT8 / 1024 TFLOPS BF16 7nm, 2022 part
Biren BR166 — — dual-die BR100 current revenue driver
Biren BR20X — — FP8/FP4 Q4 2026 commercialisation
Enflame L600 144 GB 3.6 TB/s FP8 native SMIC 7nm
MetaX C600 144 GB HBM3e — FP8 native domestic supply chain
MetaX X206 — — full-precision mixed AI for Science
Iluvatar Tianyao 300 144 GB HBM — claims 1.05× H200 7nm; 144-GPU supernode
Innosilicon Fenghua 3 112 GB GDDR6 2.24 TB/s 78 TFLOPS 450 W; 72B single card
T-Head M890 144 GB HBM 800 GB/s ICN 3× previous gen FP32–FP4 native
Moore Threads S4000 48 GB — 98 TFLOPS FP16 / 196 TOPS INT8 450 W
Moore Threads S5000 80 GB 1.6 TB/s 1000 TFLOPS FP8 784 GB/s interconnect

Now the engineering reading of that table.

The first thing to notice is that memory capacity has converged on 144 GB. Huawei's 910C is the odd one out at 128 GB, and Cambricon's 690 is the outlier in the other direction at 196 GB. Everything else is 144. This is not a coincidence. 144 GB is roughly what you need to hold a 70B model at FP8 (70 GB) plus a KV cache for a decent batch size plus activations, with headroom. The industry has converged on the number that makes the model fit, which is the same dynamic that made 80 GB the standard for the H100 generation.

The second thing is that bandwidth is the number that varies most. 3.2 TB/s for the 910C, 3.6 for the L600, 1.6 for the S5000, 2.24 for the Fenghua 3. That's a 2.25× spread, and for a decode-bound workload the bandwidth is the ceiling on tokens per second. A card with 3.6 TB/s and a card with 1.6 TB/s are not the same card even if their TFLOPS are identical.

The third thing is that the power numbers are where the honesty lives. The Fenghua 3 is 450 W. The S4000 is 450 W. Hygon's DCU-4G is 3000 W — three kilowatts for a single chip, with a layer of diamond in the package to spread the heat, and it still only reaches about 60% of the B300's compute. That's the number that should make you sit up. The Chinese fleet is not uniformly more efficient than the NVIDIA fleet; in the high-end parts it is sometimes much less efficient, and the efficiency gap is the thing that determines whether a rack can be cooled and whether the power bill makes sense.

This is why ThinkWorks's power budget matters. The reference chassis is 4× 3 kW PSUs, N+1. That's 12 kW of capacity, which is enough for four accelerators at up to about 2 kW each with headroom for the host, the ASR cards, and the drives. If you put four 3000 W accelerators in the chassis, you don't have a chassis problem; you have a building problem. The design rule is: choose cards whose power fits the chassis's cooling and PSU budget, not cards whose FLOPs top the table. The 3 kW part is a different machine, and we're not building that machine.
