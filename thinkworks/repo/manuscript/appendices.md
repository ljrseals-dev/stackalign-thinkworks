# Appendices

───

APPENDICES

Appendix A — Glossary

Appliance — A machine that does one job and knows it. The opposite of a general-purpose computer. The 1995 telephony/ASR machine was an appliance. ThinkWorks is an appliance.

ADR — Architecture Decision Record. A short document that records a design decision, the context, the consequences, and the status (proposed/accepted/rejected). Every design change in ThinkWorks requires an ADR.

ASR — Automatic Speech Recognition. The task of converting audio to text. The 1995 machine did ASR. ThinkWorks does ASR on the TW-ASR-A card.

Attestation — The process by which a node proves to the control plane that it is running the expected software, firmware, and weights. ThinkWorks attestation uses TPM 2.0 PCRs and a signed manifest.

Backplane — The board in a chassis that connects the cards. ThinkWorks's backplane is "passive" in the 2026 sense: the switch fabric is on the backplane, its configuration is in the backplane firmware, and the configuration is measured.

Batch cap — The maximum batch size per decode slot. In ThinkWorks, the batch cap is a function of the latency budget and the KV memory budget, not the throughput target. Raising the batch cap to meet throughput is forbidden (MP-14 hard rule).

CXL — Compute Express Link. A coherent interconnect standard. ThinkWorks uses CXL 3.0 for the weight ROM card's memory exposure.

Daughter card — A card that plugs into a backplane. The 1995 machine had speech-recognition daughter cards. ThinkWorks has ASR, LLM, ROM, DPU, and host cards.

DPU — Data Processing Unit. A network/telephony accelerator. ThinkWorks's DPU card handles SIP/TDM ingress, RoCE fabric, and TDM-inspired pacing.

EPROM — Erasable Programmable Read-Only Memory. The 1995 firmware storage. The ancestor of ThinkWorks's secure-boot ROM and weight ROM.

Error budget — The allowed amount of SLO violation per window. ThinkWorks's error budget is 1% per 30-day window per SLO. When the budget is exhausted, the release pipeline freezes.

Fast weights — Weights that are updated on every input, as opposed to slow weights that are trained once. Schmidhuber 1991. The framework that Brute Genius searches over.

LoRA — Low-Rank Adaptation. A small set of adapter weights that customize a base model. ThinkWorks stores LoRA adapters in the SRAM adapter cache.

Memory wall — The gap between compute speed and memory bandwidth that limits LLM inference. The base weights are read on every decode step, and the read is the bottleneck.

MLIR — Multi-Level Intermediate Representation. The compiler framework ThinkWorks uses to lower the model IR to the card ISAs.

MRAM / RRAM — Magnetic RAM / Resistive RAM. Non-volatile memory technologies that ThinkWorks's weight ROM card may use instead of or alongside ROM.

Pacing — The enforcement of TDM-like timing guarantees on a non-TDM fabric. ThinkWorks's pacing is enforced by the backplane switch (traffic classes) and by the pacer software (frame calendar).

PCR — Platform Configuration Register. A TPM register that holds a measurement. ThinkWorks uses PCRs for the boot chain, the backplane firmware, the card firmware, and the weight ROM.

RoCE — RDMA over Converged Ethernet. The fabric protocol. ThinkWorks uses 800G RoCE with deterministic queueing.

ROMA / TOM — Read-Only-Memory-based Accelerator / Ternary ROM. The ROMA architecture stores base model weights in on-chip ROM; TOM extends it to ternary-quantized models.

SBC — Session Border Controller. The telephony boundary. ThinkWorks's SIP/TDM ingress is behind an SBC; there is no direct TDM exposure.

SLO — Service Level Objective. A target for a service-level indicator (e.g., p99 latency ≤ 300 ms). ThinkWorks's SLOs are the promises in docs/ops/slo-error-budget.md.

SMMU / IOMMU — System Memory Management Unit / Input-Output Memory Management Unit. The hardware that isolates tenant memory. ThinkWorks's tenant isolation is enforced by the SMMU/IOMMU, not by the host OS.

TDM — Time-Division Multiplexing. A scheduling discipline where every channel gets a slot on a strict schedule. The 1995 machine used TDM. ThinkWorks uses TDM-inspired pacing.

TPM — Trusted Platform Module. The hardware root of trust for measured boot and attestation. ThinkWorks uses TPM 2.0.

Weight ROM — The on-chip read-only memory that holds the base model weights. The direct descendant of the 1995 EPROM. The TW-ROM-W card.

Appendix B — The Reference BOM in Full

Subsystem Part Qty Power (W) Notes
Chassis 4U 19" passive backplane 1 — Ten-year object
Backplane PCIe 6.0 / CXL 3.0 switch 1 200 Measured at boot
Host card 2× x86-64/ARM + BMC + TPM 2.0 1 500 Control plane only
LLM card Reference: 4× HBM3e ≥80 GB 4 2400 Swappable per fleet
ASR card TW-ASR-A, ≥100 TOPS INT8 2 300 AES67/TDM bridge
ROM card TW-ROM-W, CXL 3.0 1 150 Base weights + LoRA SRAM
DPU card TW-DPU-N, 2× 800G RoCE 2 600 SIP/TDM + pacing
NVMe Gen5 U.2 ≥30 TB total 8 80 Checkpoints + telemetry
PSU 3 kW N+1 4 — 12 kW total, 9.6 kW usable
Fans Hot-swap modules 8 400 N+1, front-to-back
Total 4,430 Within 9.6 kW usable

Appendix C — ADR Index

ADR Title Status
0001 Passive backplane Accepted
0002 Weight ROM Accepted
0003 TDM-inspired pacing Accepted
0004 Quantization as identity Accepted
0005 No cross-chassis sharding Accepted
0006 Measured boot Accepted
0007 Fast-weights framework for architecture search Accepted
0008 Silicon selection Accepted
0009 Chassis ten-year horizon Accepted

Appendix D — Patent and Citation Notes

The 1995 patent. The book describes a 1995 patent for a 486-based server with an ISA bus, speech-recognition daughter cards, and TDM telephone interfaces. The exact patent number is not cited in this draft; the description follows the record as quoted in the book's brief. The final edition will cite the patent number and the claims verbatim.

The Google documentation. The repository layout, the SRE conventions (SLOs, error budgets, burn-rate alerting), and the docs tree follow Google-style open-source project documentation conventions. The specific Google project referenced in the book's brief is not identified; the conventions are standard.

The 1991 paper. Schmidhuber, J. "Learning to control fast-weight memories: An alternative to dynamic recurrent networks." The paper that introduces the fast-weight framework.

The ROMA/TOM work. The ROMA and TOM papers from the Shanghai Jiao Tong University / Huiyi Smart / Microsoft Research Asia line. The specific citations are in the papers; the book cites the results as reported.

The GateGPT project. A 6502-based retrocomputing project that burns model weights into 27C512/27C1024 EPROMs. Cited as a proof of principle for the "weights in non-volatile memory" idea.

The EXO Labs Pentium II experiment. A 260,000-parameter Llama2.c model on a 350 MHz Pentium II. Cited as a scaling datum.

Appendix E — The 1995-to-2026 Mapping (Full)

1995 ThinkWorks Chapter
486 host CPU 2× x86-64/ARM host, control plane only 21, 25
ISA bus (8 MB/s) PCIe 6.0 / CXL 3.0 passive backplane 22
Speech-recognition daughter card TW-ASR-A NPU card 23
TDM telephone interfaces SIP/TDM gateway + RoCE pacing 22, 23
27C512 EPROM firmware SPI secure-boot ROM + TPM 2.0 24, 28
Weight storage (implicit) TW-ROM-W: ROM + SRAM + HBM hierarchy 24
128 MB RAM DDR5 + HBM3e + SRAM adapter cache 24
Serial console BMC + Redfish + IPMI 21, 22
19" rack appliance 4U chassis, 10-year horizon 21
Daughter-card modularity Hot-swap cards on the backplane 23
TDM determinism TDM-inspired pacing on the fabric 22, 27
Burned-in firmware Burned-in weights + measured boot 24, 28

Appendix F — Reading List

The book draws on five literatures:

Telephony and real-time systems. The history of TDM, the telephone network's timing guarantees, and the appliance pattern. The 1995 patent is the entry point; the rest is the discipline of real-time systems.

The memory wall and inference optimization. The arithmetic of bandwidth, quantization, batching, and the decode path. The papers on LLM inference (paged attention, continuous batching, speculative decoding) are the technical background for Part Two.

The fast-weights literature. Schmidhuber 1991, the linear attention papers, the fast-weight programmer papers, and the architecture search literature. Part Three's search space is built on this line.

Non-volatile memory and weight storage. The ROMA/TOM work, the eMRAM and RRAM lines, the compute-in-memory literature. Part Four's silicon map is built on this.

SRE and the appliance discipline. The Google SRE book, the error-budget practice, and the long history of appliances that keep their promises. Part Six is built on this.

The book's own repository is the working artifact. stackalign/thinkworks is the reference implementation; the masterprompts, code, recipes, and ADRs in this book are its documentation.

───

THINKWORKS: A New Appliance for Machine Thought
Lewis James Seals Jr. and Laila Star Seals
StackAlign Press

End of the book. Approximately 61,000 words.
