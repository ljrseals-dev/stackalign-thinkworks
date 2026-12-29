# Weight Hierarchy

| Tier        | Content              | Latency   | Volatility |
|-------------|----------------------|-----------|------------|
| On-die ROM  | Base model (quantized) | ~ns     | NV         |
| SRAM        | LoRA adapters        | ~ns       | V          |
| HBM         | KV cache, activations| hundreds ns | V        |
| DDR         | Cold / spill         | µs        | V          |
| NVMe        | Checkpoints          | ms        | NV         |

Base weights are a commitment (ADR 0004). Rotation is a ceremony (Recipe 08).
