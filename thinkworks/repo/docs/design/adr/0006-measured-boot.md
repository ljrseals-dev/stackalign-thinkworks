# ADR 0006: Measured boot

## Status
Accepted.

## Context
The 1995 firmware was in EPROM, which could not be remotely rewritten.
Modern nodes boot from flash, which can be.

## Decision
The secure-boot ROM is immutable (OTP or mask ROM). Every boot stage is
measured into TPM PCRs. The weight ROM's PCR is compared to the manifest
at load time. Tenant workloads cannot schedule onto a node whose
attestation fails.

## Consequences
- A compromised host OS cannot silently change the boot chain.
- Node provisioning must record the expected PCR; an empty PCR fails
  attestation.
- Boot is slightly slower; the delay is measured and in budget.
