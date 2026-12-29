# Passive Backplane

PCIe 6.0 / CXL 3.0 switch fabric on the backplane. "Passive" in the 2026
sense: switch configuration is in backplane firmware, measured at boot,
not controlled by the host OS.

- 14 slots: 6× full-length ×16, 4× full-length ×8, 2× full-length ×4, 2× half-length ×8
- Voice traffic class: strict priority + bandwidth reservation (ADR 0003)
- Sideband: SMBus, presence detect, PERST#, power good
- Measured boot: backplane firmware PCR in TPM
