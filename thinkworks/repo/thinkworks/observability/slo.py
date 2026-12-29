"""The SLO gate. The SLOs are the promises in docs/ops/slo-error-budget.md."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

@dataclass(frozen=True)
class Slo:
    name: str
    target: float          # e.g. 0.99
    measured: float        # e.g. 0.987
    window: str            # "1h", "24h", "7d"

    @property
    def passing(self) -> bool:
        return self.measured >= self.target

    @property
    def error_budget_remaining(self) -> float:
        """Fraction of the error budget still unspent. Negative = burned."""
        if self.target >= 1.0:
            return 0.0 if self.measured < 1.0 else 1.0
        budget = 1.0 - self.target
        used = 1.0 - self.measured
        return (budget - used) / budget

def gate(slos: Iterable[Slo]) -> tuple[bool, list[Slo]]:
    failures = [s for s in slos if not s.passing]
    return (len(failures) == 0), failures
