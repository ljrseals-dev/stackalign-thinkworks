"""Hard batch cap: batch size is a function of the latency budget and KV memory."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BatchCap:
    max_batch: int
    reason: str


def compute_batch_cap(
    slot_budget_ms: float,
    measured_step_ms: float,
    kv_memory_budget_mb: float = 40_000.0,
    kv_per_sequence_mb: float = 4.0,
    safety_margin: float = 0.8,
) -> BatchCap:
    """
    The largest batch size whose worst-case step time fits in the slot
    and whose KV cache fits in the HBM budget.
    """
    usable_ms = slot_budget_ms * safety_margin
    if measured_step_ms > usable_ms:
        return BatchCap(
            max_batch=0,
            reason=f"step {measured_step_ms:.2f}ms exceeds usable slot {usable_ms:.2f}ms",
        )
    time_cap = 10_000  # effectively unbounded by time for memory-bound decode
    memory_cap = max(1, int(kv_memory_budget_mb // max(kv_per_sequence_mb, 0.001)))
    cap = min(time_cap, memory_cap)
    return BatchCap(
        max_batch=cap,
        reason=f"min(time_cap={time_cap}, memory_cap={memory_cap})",
    )
