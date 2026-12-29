# ThinkWorks engineering diagrams

## Reference system
```mermaid
flowchart LR
  SIP[SIP / TDM] <--> DPU[TW-DPU-N]
  subgraph BP[PCIe 6.0 / CXL 3.0 passive backplane]
    DPU --> ASR[TW-ASR-A] --> LLM[TW-LLM-X]
    ROM[TW-ROM-W<br/>weights + LoRA] --- LLM
    LLM --> TTS[TTS] --> DPU
    HOST[TW-HOST-C<br/>control only, BMC, TPM]
  end
```

## Voice path latency budget (ms)
```mermaid
flowchart LR
  A[Ingress 10] --> B[ASR 60] --> C[Prefill 40] --> D[Decode 20] --> E[TTS 60] --> F[Egress 40]
```

## Micro bench build
```mermaid
flowchart LR
  NIC[NIC] --> CPU[CPU + 64GB] --> GPU[one GPU: ASR + LLM + TTS]
  CPU --- SSD[NVMe 2TB]
  CPU --- TPM[TPM 2.0]
```

## StackAlign relationship
```mermaid
flowchart TD
  SA[StackAlign: read-only host diagnostics] --> REP[thinkworks/reports]
  REP --> PLAN[human review] --> BUY[order sheet]
```
