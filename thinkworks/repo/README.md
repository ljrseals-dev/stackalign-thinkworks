# ThinkWorks

**StackAlign AI inference server** — a modern re-issue of the 1995 telephony/ASR
appliance pattern for the age of language models.

ThinkWorks serves real-time voice conversation at a **bounded latency**
(p99 ≤ 300 ms), using:

- a **passive backplane** with hot-swap daughter cards
- a **weight hierarchy** that puts base weights in on-chip ROM
- a **TDM-inspired pacing** scheduler that gives the voice path a slot calendar

```
SIP/TDM → DPU → ASR card → LLM card → TTS → DPU → SIP
                    │
              weight ROM (base) + SRAM (LoRA) + HBM (KV)
```

Audio never touches the host CPU in the hot path.

## Quickstart

```bash
git clone https://github.com/stackalign/thinkworks
cd thinkworks
make bootstrap
make test
make run
```

Then open http://localhost:8080/docs for the control-plane API.

## Repository layout

```
thinkworks/          # inference runtime (pacing, weights, voice, SLO)
search/              # exhaustive architecture search (Brute Genius class)
silicon/             # catalog, budgets, card selector
docs/                # architecture, ADRs, ops, security
deploy/              # Helm, Terraform, k8s
recipes/             # operational procedures
masterprompts/       # AI-assisted development prompts
manuscript/          # full book source (Parts 1–6)
tests/               # unit + perf
```

## Status

v0.1 — design complete, reference implementation in progress.

- ADRs: `docs/design/adr/`
- SLOs: `docs/ops/slo-error-budget.md`
- Manuscript: `manuscript/`

## License

Apache-2.0. See [LICENSE](LICENSE).

## Authors

Lewis James Seals Jr. and Laila Star Seals — *ThinkWorks: A New Appliance for Machine Thought* (StackAlign Press).
