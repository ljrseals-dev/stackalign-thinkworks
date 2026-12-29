"""Power, bandwidth, and capacity budgets for a candidate accelerator."""
from __future__ import annotations

from dataclasses import dataclass

@dataclass
class Card:
    name: str
    memory_gb: float
    bandwidth_tb_s: float | None
    tdp_w: float | None
    fp16_tflops: float | None

def power_budget(cards: list[Card], chassis_psu_kw: float = 12.0,
                 overhead_kw: float = 2.0, safety: float = 0.8) -> tuple[bool, float]:
    total_w = sum((c.tdp_w or 0.0) for c in cards) + overhead_kw * 1000.0
    limit_w = chassis_psu_kw * 1000.0 * safety
    return total_w <= limit_w, total_w

def capacity_budget(card: Card, model_gb: float, kv_per_seq_gb: float,
                    target_batch: int, usable_fraction: float = 0.8) -> dict:
    usable = card.memory_gb * usable_fraction
    kv = kv_per_seq_gb * target_batch
    headroom = usable - model_gb - kv
    return {
        "usable_gb": usable,
        "weights_gb": model_gb,
        "kv_gb": kv,
        "headroom_gb": headroom,
        "fits": headroom >= 0,
    }

def bandwidth_budget(card: Card, model_gb: float,
                     target_tokens_per_sec: float) -> float | None:
    """Fraction of peak bandwidth used by the decode read."""
    if card.bandwidth_tb_s is None:
        return None
    bytes_per_token = model_gb * 1e9
    required_bw = bytes_per_token * target_tokens_per_sec
    return required_bw / (card.bandwidth_tb_s * 1e12)
