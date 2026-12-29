# Latency Budget

End-to-end voice path target: **p99 ≤ 300 ms**.

| Stage   | Budget (ms) | Notes                          |
|---------|-------------|--------------------------------|
| Ingress | 10          | DPU / media plane              |
| ASR     | 60          | End-of-speech + final words    |
| Prefill | 40          | First-token attention          |
| Decode  | 20          | Time-to-first-token slot       |
| TTS     | 60          | First audio                    |
| Egress  | 40          | DPU pacing                     |

Budgets are worst-case, not median. Late frames are marked; we do not catch up.
