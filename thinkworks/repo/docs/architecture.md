# ThinkWorks Architecture (v0.1)

ThinkWorks is a StackAlign AI inference server derived from the 1995
telephony/ASR appliance pattern.

## Heritage mapping

| 1995 | ThinkWorks |
|------|------------|
| 486 host | 2× host CPU, control plane only |
| ISA passive bus | PCIe 6.0 / CXL 3.0 passive backplane |
| ASR daughter card | TW-ASR-A NPU cards |
| TDM interfaces | SIP/TDM + RoCE TDM-inspired pacing |
| 27C512 EPROM | SPI secure-boot ROM + weight ROM + TPM 2.0 |
| 19" rack appliance | 4U chassis, 10-year horizon |

## Data flow (voice path)

```
SIP/TDM → DPU → ASR card → LLM card → TTS → DPU → SIP
                    │
              weight ROM (base) + SRAM (LoRA) + HBM (KV)
```

Audio never touches the host CPU in the hot path.

## Latency budget (p99 end-to-end ≤ 300 ms)

| Stage   | Budget |
|---------|--------|
| Ingress | 10 ms  |
| ASR     | 60 ms  |
| Prefill | 40 ms  |
| Decode  | 20 ms  |
| TTS     | 60 ms  |
| Egress  | 40 ms  |

## Node roles

- **inference** — voice path, weight ROM, TDM pacing (this package)
- **search** — exhaustive architecture search (Brute Genius class)

See `docs/design/adr/` for decisions and `docs/ops/slo-error-budget.md` for promises.
