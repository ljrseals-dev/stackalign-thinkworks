"""
Pareto frontier over a set of objective metrics.

The frontier is the set of cells not dominated on any objective. A cell
is dominated if there exists another cell that is at least as good on
every objective and strictly better on at least one.
"""
from __future__ import annotations

from dataclasses import dataclass

@dataclass(frozen=True)
class Objective:
    name: str
    direction: str  # "min" or "max"

def dominates(a: dict[str, float], b: dict[str, float], objectives: list[Objective]) -> bool:
    """Return True iff a dominates b."""
    strictly_better_somewhere = False
    for obj in objectives:
        av = a[obj.name]
        bv = b[obj.name]
        if obj.direction == "min":
            if av > bv:
                return False
            if av < bv:
                strictly_better_somewhere = True
        else:  # max
            if av < bv:
                return False
            if av > bv:
                strictly_better_somewhere = True
    return strictly_better_somewhere

def pareto_frontier(
    results: dict[str, dict[str, float]],
    objectives: list[Objective],
) -> list[str]:
    """Return cell IDs not dominated on any objective."""
    ids = list(results.keys())
    frontier: list[str] = []
    for i in ids:
        dominated = False
        for j in ids:
            if i == j:
                continue
            if dominates(results[j], results[i], objectives):
                dominated = True
                break
        if not dominated:
            frontier.append(i)
    return frontier
