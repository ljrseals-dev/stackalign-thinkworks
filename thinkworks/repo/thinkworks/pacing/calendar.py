"""Load the calendar from config so it can be tuned without a code change."""
from __future__ import annotations

import json
from pathlib import Path

from .tdm_pacer import Slot, Stage

def load_calendar(path: str | Path) -> tuple[Slot, ...]:
    data = json.loads(Path(path).read_text())
    return tuple(Slot(Stage(s["stage"]), float(s["budget_ms"])) for s in data["slots"])

def check_calendar(calendar: tuple[Slot, ...], total_budget_ms: float) -> None:
    total = sum(s.budget_ms for s in calendar)
    if total > total_budget_ms:
        raise ValueError(
            f"calendar sums to {total}ms, exceeds end-to-end budget {total_budget_ms}ms"
        )
