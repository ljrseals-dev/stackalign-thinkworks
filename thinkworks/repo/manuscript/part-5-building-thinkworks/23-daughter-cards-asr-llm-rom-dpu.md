# Chapter 23

## Daughter Cards: ASR, LLM, ROM, DPU

The daughter cards are where the change lives. The chassis is a ten-year object. The cards are five-year objects. The backplane is a ten-year object. The cards are the modular part, and the modularity is the strategy for adapting to the fast-moving part of the field.

There are five card types, and each one has a role, an interface, and a contract. The role is what it does. The interface is how it talks to the backplane and the other cards. The contract is what it guarantees. A card that meets the contract can be replaced by any other card that meets the same contract, regardless of vendor or silicon.

Let's do them one at a time.

TW-ASR-A — Speech recognition NPU

The ASR card is the direct descendant of the 1995 speech-recognition daughter card. It is a dedicated speech front-end, with its own NPU, its own memory, its own firmware, and its own latency budget. It does not run on the LLM cards. It does not run on the host. It runs on itself.

Role. Streaming speech recognition, diarization, and end-of-speech detection. The card consumes an audio stream (from the DPU) and produces a transcript (partial and final). It is the component that knows when the caller has finished speaking, which is the trigger for the LLM to start generating.

Interface. PCIe 6.0 ×8 to the backplane. AES67 / TDM bridge on the card, for the audio ingress from the DPU. The audio is not on the PCIe lanes — it's on a separate AES67 stream that the DPU delivers. The card has a dedicated audio interface, not a PCIe one. This is the 1995 TDM interface, reincarnated as AES67 — the modern standard for audio over IP, which still has TDM-like timing guarantees.

Contract. The card guarantees:

· End-of-speech detection within 60 ms of the caller finishing.
· Final transcript within 80 ms of end-of-speech.
· Word error rate within 1.5× the baseline for the card and tenant (measured continuously; a drift above 1.5× is a failure and the session is shed to another card).
· Hot-swap: a card can be removed and replaced while the chassis is running.
· Attestation: the card's firmware is measured at boot, and the measurement is recorded in TPM PCRs.

Silicon. The NPU is a modern speech accelerator — Huawei's Ascend edge parts, or Cambricon's edge MLUs, or an NVIDIA Jetson class module, or an ARM Ethos-U class part. The choice is vendor-agnostic. The contract is the interface and the guarantees; the silicon is the implementation.

Power. 75 W typical, 150 W max (the PCIe 6.0 slot envelope for a full-length ×8 slot).

TW-LLM-X — LLM inference accelerator

The LLM card is the data-plane workhorse. It is the component that runs the language model. It is where the base weights are read, where the LoRA adapters are applied, and where the KV cache is held.

Role. Prefill and decode for the language model. Streaming token generation. Batch management (the batch cap from Part Two is enforced here).

Interface. PCIe 6.0 ×16 or CXL 3.0 to the backplane. The CXL variant allows the card to expose its memory to other cards (for cross-card sharding), but ThinkWorks does not use cross-card sharding in the reference configuration (ADR 0005 — no cross-chassis sharding; and the in-chassis sharding is avoided by keeping the model on one card when possible). The PCIe variant is the default.

Contract. The card guarantees:

· Time-to-first-token within 20 ms of prefill completing (the 20 ms is the decode slot budget).
· Tokens/s per sequence at the declared batch cap (the cap is enforced by the runtime, not the card; the card guarantees the step time at the cap).
· Hot-swap.
· Attestation.
· Power within the slot envelope (600 W max for full-length ×16).

Silicon. One of the cards from Part Four: Huawei Ascend 910C, Cambricon MLU 690, Enflame L600, MetaX C600, Iluvatar Tianyao 300, or an NVIDIA H100/H200 if the export situation allows. The card is the unit of vendor choice — the fleet can have mixed vendors as long as the runtime can target each.

Power. Up to 600 W (the PCIe 6.0 high-power tier).

TW-ROM-W — Weight ROM + SRAM adapter module

The weight ROM card is the most distinctive part of ThinkWorks, and it is the direct descendant of the 1995 EPROM. It is a card that holds the base model weights in non-volatile memory, close to the compute.

Role. Storage and delivery of the base model weights to the LLM cards. Holds the LoRA adapter cache in SRAM. Provides the weight hierarchy tiers ROM → SRAM → HBM as described in Part Two Chapter 7.

Interface. CXL 3.0 to the backplane. The CXL variant is required — the card exposes its memory to the LLM cards as a coherent memory region. The LLM card reads the ROM through CXL with the ROM read latency, not an HBM read latency.

Contract. The card guarantees:

· Base weights are non-volatile and write-once (the ROM is burned once; rotation is a ceremony, Recipe 08).
· The manifest is signed, and the ROM measurement is recorded in a TPM PCR. The manifest is part of the machine's identity (ADR 0004 — quantization as identity).
· The SRAM adapter cache is tenant-isolated (the SMMU enforces isolation between tenants in SRAM).
· Hot-swap for the ROM card itself (the ROM is a card, not a chip on the motherboard; the card is swapped, the chassis stays).
· Attestation.

Silicon. A combination of the technologies from Part Four Chapters 18-19:

· ROM: on-chip read-only memory, ROMA/TOM style. The base model at the declared quantization (4-bit 3B or 2-bit 8B in the reference SKU).
· SRAM: 304 MB to 1 GB, for the adapter cache and the hot KV state.
· Optional eMRAM: for the base model that needs to be rotated more often than the ROM ceremony allows.
· Optional RRAM: for the base model that wants to be compute-in-memory in the crossbar.

Power. 75 W typical, 150 W max (the card is mostly memory, not compute).

TW-DPU-N — Networking, telephony, and pacing

The DPU card is the front door. It is where the SIP/TDM telephony arrives, where the RoCE fabric attaches, and where the TDM-inspired pacing is enforced.

Role. SIP/TDM termination behind the SBC (Session Border Controller). RoCE fabric endpoint (2× 800G). Traffic-class pacing for the voice path. Jitter measurement and reporting.

Interface. PCIe 6.0 ×8 to the backplane (for the control plane and the sideband). 2× 800G RoCE ports on the faceplate (for the fabric). 2× SIP trunk ports on the faceplate (for the telephony).

Contract. The card guarantees:

· Voice traffic is strict-priority with a bandwidth reservation on the fabric.
· Jitter p99 under 5 ms on the voice path.
· Telemetry bursts cannot delay voice frames.
· The SIP/TDM gateway terminates into the internal media plane; there is no direct TDM exposure to the host.
· Attestation.

Silicon. A modern DPU — NVIDIA BlueField-3 or later, AMD Pensando, Intel IPU, or a Chinese equivalent. The DPU is a standard part in 2026; the interesting part is the pacing configuration, not the silicon.

Power. 150 W typical, 300 W max (the DPU is a full card).

TW-HOST-C — Host CPU, BMC, and management

The host card is the control plane. It is the 1995 486, reincarnated as a modern x86 or ARM host. It coordinates the machine. It does not do the hot path.

Role. Control plane: tenant CRUD, model registration, adapter upload, node registration, health checks. The inference engine's wrapper runs here. The BMC runs here. The TPM 2.0 is on the SPI bus here.

Interface. PCIe 6.0 ×8 to the backplane (for the control plane to talk to the cards). The BMC is on the card, with its own Redfish and IPMI interfaces and its own network port (the management port on the faceplate).

Contract. The card guarantees:

· The control plane is never in the hot path. A control-plane outage does not interrupt in-flight voice conversations.
· The BMC owns the sideband: reset, temperature, power, presence, attestation.
· The TPM 2.0 is the root of the measured boot chain.
· Hot-swap for the host card (the control plane can be replaced without replacing the chassis).

Silicon. 2× x86-64 or ARM Neoverse CPUs, ≥ 64 cores each. The BMC is a standard AST2600 or later (or a Chinese equivalent). The TPM is a standard TCG-compliant part.

Power. 300 W typical, 500 W max (the host card is the biggest non-accelerator power draw).

The five cards as a system

The five cards are not independent. They form a pipeline, and the pipeline is the machine.

The voice path is: SIP/TDM → DPU → ASR → LLM → TTS → DPU → SIP. Every stage is a card. Every card has a budget. Every budget sums to 300 ms.

The control plane is: host → backplane → all cards. The host does not touch the voice path. The host only coordinates.

The weight path is: ROM → SRAM → HBM. The ROM card holds the base weights. The LLM card holds the KV cache. The SRAM holds the LoRA adapters. The three are separate cards or separate regions of the ROM card, and the CXL fabric connects them with the latency of a coherent memory read.

This is the architecture. It is a pipeline of cards on a passive backplane, with a control plane that is not in the hot path, and a weight hierarchy that puts the base weights in non-volatile memory close to the compute. It is the 1995 machine, rebuilt at modern scale.
