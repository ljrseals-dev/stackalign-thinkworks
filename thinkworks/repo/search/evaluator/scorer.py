"""Compute the objective vector for a trained candidate."""
from __future__ import annotations

from dataclasses import dataclass, field

@dataclass
class TrainingResult:
    cell_id: str
    final_loss: float
    train_loss: float
    steps_trained: int
    steps_budget: int
    early_terminated: bool
    throughput_tokens_per_sec: float
    memory_peak_mb: float
    params_count: int
    flops_per_token: int
    loss_curve: list[float] = field(default_factory=list)

def score(result: TrainingResult) -> dict[str, float]:
    """Return the objective vector. Absent metrics are absent, not zero."""
    metrics: dict[str, float] = {
        "val_loss": result.final_loss,
        "train_loss": result.train_loss,
        "throughput_tokens_per_sec": result.throughput_tokens_per_sec,
        "memory_peak_mb": result.memory_peak_mb,
        "params_count": float(result.params_count),
        "flops_per_token": float(result.flops_per_token),
    }
    if result.early_terminated:
        # Early-terminated cells report their *measured* loss but we also
        # report the step at which they were terminated, so the reader can
        # judge whether the loss is meaningful.
        metrics["steps_trained"] = float(result.steps_trained)
    return metrics
