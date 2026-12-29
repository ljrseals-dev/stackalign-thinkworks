# Chapter 28

## Security by Construction

There is a kind of security that is a patch, and there is a kind that is a construction. The patch fixes a hole after it's found. The construction makes the hole impossible to dig.

ThinkWorks is built by construction in four places.

Place 1 — The measured boot chain. The secure-boot ROM is immutable. Every stage of the boot is measured into a TPM PCR. The backplane firmware is measured. The card firmware is measured. The weight ROM is measured. The expected measurements are in the node's manifest. A node whose measurements do not match cannot serve. This is the 1995 EPROM trust model, extended to a whole machine.

The construction is: the node does not decide whether to trust itself. The attestation service decides. The node presents its quotes; the service compares them to the expected values; the service grants or denies the node's ability to accept sessions. The node cannot lie about its own measurements, because the measurements are in the TPM, and the TPM is not under the node's control.

Place 2 — The tenant isolation. Tenants are isolated at three levels: the SMMU isolates SRAM adapter regions; the IOMMU isolates HBM KV cache pages; the fabric isolates CXL memory regions. A tenant cannot read another tenant's adapter or KV cache because the SMMU/IOMMU/fabric will not route the access.

The construction is: the isolation is in the hardware, not in the software. A compromised host OS cannot read another tenant's data, because the host OS is not in the path between the tenant's workload and the tenant's data. The path is card-to-card via CXL, and the CXL isolation is in the switch, not in the OS. This is the security boundary that the threat model assumes: the host OS is untrusted; the security boundary is the card firmware, the TPM, and the SMMU.

Place 3 — The weight ROM as identity. The base model is burned in. Its quantization is declared. Its manifest is signed. Its PCR is measured. A tenant can verify what model it is actually getting — not just the name of the model, but the quantization and the measured quality delta. This is ADR 0004 as a security property: the machine cannot silently degrade the model, because the degradation is part of the identity that the tenant can verify.

The construction is: the tenant does not have to trust the operator's claim about the model. The tenant can read the attestation and verify the claim. This is the 1995 EPROM model applied to the model weights: if the weights are burned in and measured, the claim about them is verifiable.

Place 4 — The telephony ingress. The SIP/TDM ingress is behind an SBC (Session Border Controller). There is no direct TDM exposure to the host or the cards. The SBC terminates the telephony signaling and media, and presents a sanitized SIP stream to the DPU. The DPU terminates the SIP into the internal media plane and forwards the audio to the ASR cards via AES67.

The construction is: the telephony network is untrusted; the SBC is the trust boundary; the appliance never sees raw TDM or raw SIP from the telephone network. The 1995 machine had a TDM interface directly to the telephone network, which was fine for 1995 and is not fine for 2026.

The four constructions together are the threat model. The threat model assumes:

· The telephone network is untrusted and the SBC is the boundary.
· The host OS is untrusted and the card firmware is the boundary.
· The tenant is untrusted and the SMMU/IOMMU/fabric are the boundary.
· The operator is trusted but the operator's claims are verifiable.

This is what security by construction means: the boundaries are in the hardware, the hardware is measured, and the measurements are verifiable by the tenant. It is not a patch. It is a construction.
