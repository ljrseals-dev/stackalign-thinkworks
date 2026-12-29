"""
The Cartesian product of the axes, with invalid cells marked.

The grid is a list, not a generator. We want to report on every cell,
including the invalid ones, because the *pattern* of invalidity is
information about the framework.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .axes import FastWeightMechanism, UpdateRule
from .realizability import is_realizable

@dataclass(frozen=True)
class Cell:
    cell_id: str
    mechanism: FastWeightMechanism
    rule: UpdateRule
    realizable: bool
    reason: str = ""

@dataclass
class Grid:
    cells: list[Cell] = field(default_factory=list)

    @property
    def realizable(self) -> list[Cell]:
        return [c for c in self.cells if c.realizable]

    @property
    def invalid(self) -> list[Cell]:
        return [c for c in self.cells if not c.realizable]

    @property
    def n_total(self) -> int:
        return len(self.cells)

    @property
    def n_realizable(self) -> int:
        return len(self.realizable)

def cell_id(mechanism: FastWeightMechanism, rule: UpdateRule) -> str:
    return f"{mechanism.value}::{rule.value}"

def enumerate_grid() -> Grid:
    cells: list[Cell] = []
    for mechanism in FastWeightMechanism:
        for rule in UpdateRule:
            realizable, reason = is_realizable(mechanism, rule)
            cells.append(
                Cell(
                    cell_id=cell_id(mechanism, rule),
                    mechanism=mechanism,
                    rule=rule,
                    realizable=realizable,
                    reason=reason,
                )
            )
    return Grid(cells=cells)
