"""Recommend an accelerator card given a workload and a chassis."""
from __future__ import annotations

from .budget import Card, bandwidth_budget, capacity_budget, power_budget


def select(
    cards: list[Card],
    model_gb: float,
    kv_per_seq_gb: float,
    target_batch: int,
    target_tps: float,
    chassis_psu_kw: float = 12.0,
) -> list[dict]:
    out: list[dict] = []
    for card in cards:
        cap = capacity_budget(card, model_gb, kv_per_seq_gb, target_batch)
        if not cap["fits"]:
            out.append({"card": card.name, "verdict": "capacity", "detail": cap})
            continue
        bw = bandwidth_budget(card, model_gb, target_tps)
        if bw is not None and bw > 0.8:
            out.append(
                {"card": card.name, "verdict": "bandwidth", "detail": {"fraction": bw}}
            )
            continue
        share = chassis_psu_kw * 1000.0 / max(len(cards), 1)
        if card.tdp_w is not None and card.tdp_w > share:
            out.append(
                {
                    "card": card.name,
                    "verdict": "power",
                    "detail": {"tdp_w": card.tdp_w, "share_w": share},
                }
            )
            continue
        out.append(
            {
                "card": card.name,
                "verdict": "ok",
                "detail": {**cap, "bandwidth_fraction": bw},
            }
        )
    return out
