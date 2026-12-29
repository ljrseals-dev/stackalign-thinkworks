# Threat model (STRIDE, abbreviated)

| Asset | Threat | Mitigation |
|---|---|---|
| Secure-boot ROM | Tampering | OTP/mask ROM, TPM measured boot, attestation |
| Weight ROM | Substitution | PCR measurement vs. manifest; ceremony for rotation |
| LoRA adapters (SRAM) | Cross-tenant read | SMMU isolation; per-tenant SRAM regions |
| KV cache (HBM) | Cross-tenant read | Per-session HBM pages; zero on eviction |
| Voice path | Eavesdrop | DTLS-SRTP on the SBC; no plaintext RTP on the fabric |
| BMC | Lateral movement | BMC on a separate management VLAN; no BMC→tenant path |
| Host OS | Compromise | Treated as untrusted; security boundary is card + TPM + SMMU |
| Fabric | DoS | Voice traffic class reservation; telemetry rate-limited |
| ROM manifest | Forged quality delta | Signed by build host TPM key; verified on load |
