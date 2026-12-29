# ADR 0004: Quantization as identity

## Status
Accepted.

## Context
Quantization degrades models silently. An enterprise that claims to run a
70B model and actually runs a 4-bit quantized 70B model is making a claim
that is technically true and morally incomplete. Regulated tenants cannot
accept silent quality degradation.

## Decision
The quantization of the base model is part of the machine's identity. It is
declared in the ROM manifest, signed, TPM-measured, and exposed to tenants
through the attestation API. Quality deltas vs. the FP16 reference are
measured by the build harness and recorded in the manifest.

## Consequences
- Tenants can verify what model they are actually getting.
- ROM rotation requires measuring and publishing quality deltas.
- Changing quantization requires a ROM ceremony, not a config change.
