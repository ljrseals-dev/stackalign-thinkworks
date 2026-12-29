# Chapter 24

## The Weight Hierarchy

We've talked about the weight hierarchy conceptually in Part Two Chapter 7 and technologically in Part Four Chapters 18-19. Now we have to talk about it operationally: what tiers exist, what goes in each, how the tiers are connected, how a load works, how an eviction works, and how the whole thing is measured.

The hierarchy has five tiers. Let's name them in order of increasing latency.

Tier 0 — Secure-boot ROM. The firmware root of trust. Not weights — the code that boots the card. Immutable (OTP or mask ROM). Measured into TPM PCRs. This is the 1995 EPROM, reborn as the boot chain.

Tier 1 — Weight ROM. The base model weights. On-chip read-only memory on the TW-ROM-W card (or on the LLM card if the card integrates the ROM directly). Read on every decode step. Never written during inference. The manifest is signed and the ROM is TPM-measured.

Tier 2 — SRAM adapter cache. The LoRA adapters. Per-tenant, per-task. Swappable at runtime. On the TW-ROM-W card or on the LLM card (depending on the vendor design). Read on every decode step for the tenant's requests. Tenant-isolated via SMMU.

Tier 3 — HBM3e. The KV cache, activations, and the weights that don't fit in ROM. On the LLM card. Volatile. Read and written on every decode step. This is the tier that the memory wall lives in — and the tier we are trying to avoid for the base weights.

Tier 4 — NVMe. Checkpoints, long-context spill, telemetry. Cold. On the host card or a dedicated storage card. Volatile writes are flushed to the NVMe on session end; the NVMe is not in the hot path.

The connection between tiers is the CXL fabric. Tier 1 and Tier 2 are on the TW-ROM-W card, exposed as a CXL memory region to the LLM cards. Tier 3 is on the LLM card, local HBM. Tier 4 is on the host, accessed via the host's PCIe or CXL.

The load path is: on card boot, the ROM is measured and the manifest is verified. The runtime loads the base weights into the LLM card's address space via CXL. The first decode step reads the base weights from the ROM card through CXL — the read latency is the ROM read latency plus the CXL hop, which is still much lower than an HBM read.

The eviction path is: when a tenant is idle, the adapter is evicted from SRAM to NVMe using LRU per tenant with a per-tenant quota. When a tenant returns, the adapter is reloaded into SRAM. The eviction is hot — no restart, no drain.

The measurement is: every tier has a latency histogram and a bandwidth histogram. The SLO gate reads the histograms and computes the p99 per tier. The tier that is over budget is the tier that needs attention.

This operational hierarchy is the thing that makes ThinkWorks a machine rather than a pile of cards. The tiers are not independent — they are a hierarchy with a load path, an eviction path, and a measurement path. The 1995 machine had the same hierarchy in miniature: firmware in EPROM, state in RAM, checkpoint on the host disk. We are scaling it to models with billions of parameters.

The Laila point, which I have to include because she is right: the hierarchy is fragile. If the CXL fabric is slow, the ROM tier is slow and the whole thing collapses back to HBM latency. The hierarchy is only as good as its weakest link, and the weakest link is the CXL hop between the ROM card and the LLM card. This is why ADR 0005 says no cross-chassis sharding — the intra-chassis CXL is fast enough, the inter-chassis fabric is not.
