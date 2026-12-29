# Daughter Cards

| Card       | Role                         | Interface          | Power   |
|------------|------------------------------|--------------------|---------|
| TW-ASR-A   | Streaming ASR / diarization  | PCIe ×8 + AES67    | ≤150 W  |
| TW-LLM-X   | Prefill + decode             | PCIe ×16 / CXL 3.0 | ≤600 W  |
| TW-ROM-W   | Base weights + LoRA SRAM     | CXL 3.0            | ≤150 W  |
| TW-DPU-N   | SIP/TDM + RoCE pacing        | PCIe ×8 + 2×800G   | ≤300 W  |
| TW-HOST-C  | Control plane + BMC + TPM    | PCIe ×8            | ≤500 W  |

All cards hot-swappable. Interface contract is vendor-agnostic.
