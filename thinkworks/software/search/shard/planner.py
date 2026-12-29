"""
Shard the grid across accelerators.

A shard is a contiguous slice of the realizable cells. We balance by
*estimated cost*: cells with heavier mechanisms (more parameters, longer
sequences) are estimated more expensive, so fewer of them go in a shard.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..space.axes import FastWeightMechanism
from ..space.grid import Cell, Grid

# Rough cost weights per mechanism. These are heuristics; the *actual*
# cost is measured by the evaluator and reported. The planner only needs
# a rough balance.
_COST_WEIGHT: dict[FastWeightMechanism, float] = {
    FastWeightMechanism.LINEAR_ATTENTION: 1.0,
    FastWeightMechanism.HEBBIAN: 1.0,
    FastWeightMechanism.GATED_UPDATE: 1.2,
    FastWeightMechanism.ERASE_THEN_WRITE: 1.2,
    FastWeightMechanism.PURE_ACCUMULATION: 0.8,
    FastWeightMechanism.HYBRID: 1.5,
}

@dataclass
class Shard:
    shard_id: int
    accelerator_id: str
    cells: list[Cell]

def _cost(cell: Cell) -> float:
    return _COST_WEIGHT.get(cell.mechanism, 1.0)

def plan_shards(grid: Grid, accelerators: list[str]) -> list[Shard]:
    """Assign realizable cells to accelerators, balancing by rough cost."""
    realizable = sorted(grid.realizable, key=lambda c: -_cost(c))
    n = len(accelerators)
    if n == 0:
        raise ValueError("no accelerators available")
    shards: list[Shard] = [Shard(shard_id=i, accelerator_id=a, cells=[]) for i, a in enumerate(accelerators)]
    # Greedy: assign the highest-cost remaining cell to the shard with the
    # lowest total cost so far.
    for cell in realizable:
        target = min(shards, key=lambda s: sum(_cost(c) for c in s.cells))
        target.cells.append(cell)
    return shards
