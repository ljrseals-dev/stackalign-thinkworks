# ADR 0002: Weight ROM

## Status
Accepted.

## Context
Modern LLM inference is memory-bandwidth-bound during decode. Base weights
are read on every token by every request. Fetching them from HBM is the
dominant cost. The 1995 machine avoided this by keeping the model on the
daughter card.

## Decision
Base weights are solidified in on-chip read-only memory (ROM) on the
TW-ROM-W module. Quantized base model lives in ROM; LoRA adapters live in
SRAM; KV cache lives in HBM. The base model is a commitment: its bit-width
is part of the machine's identity (ADR 0004) and its manifest is signed
and TPM-measured.

## Consequences
- Base weight reads do not cross the memory wall.
- The ROM is write-once; rotation is a ceremony (Recipe 08).
- The bit-width is declared and measured; no silent quantization.
