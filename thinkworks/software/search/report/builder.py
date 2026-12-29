"""Build the search report."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

from ..evaluator.pareto import Objective, pareto_frontier
from ..evaluator.scorer import TrainingResult, score
from ..space.grid import Grid

@dataclass
class CellResult:
    cell_id: str
    realizable: bool
    status: str  # "scored" | "failed" | "early_terminated" | "invalid"
    metrics: dict[str, float] = field(default_factory=dict)
    steps_trained: int = 0
    steps_budget: int = 0
    shard_id: int = -1
    error: str = ""

@dataclass
class SearchReport:
    search_id: str
    timestamp: str
    grid_n_total: int
    grid_n_realizable: int
    cells: list[CellResult]
    pareto_frontier: list[str]
    objective_set: list[dict[str, str]]
    hardware: list[dict[str, Any]]
    search_budget_per_cell: int
    wall_clock_s: float
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

def build_report(
    search_id: str,
    grid: Grid,
    results: list[TrainingResult],
    objectives: list[Objective],
    hardware: list[dict[str, Any]],
    search_budget_per_cell: int,
    wall_clock_s: float,
    shard_ids: dict[str, int] | None = None,
    failed: dict[str, str] | None = None,
) -> SearchReport:
    shard_ids = shard_ids or {}
    failed = failed or {}

    by_id = {r.cell_id: r for r in results}
    cells: list[CellResult] = []
    for cell in grid.cells:
        if not cell.realizable:
            cells.append(CellResult(
                cell_id=cell.cell_id,
                realizable=False,
                status="invalid",
                error=cell.reason,
            ))
            continue
        if cell.cell_id in failed:
            cells.append(CellResult(
                cell_id=cell.cell_id,
                realizable=True,
                status="failed",
                error=failed[cell.cell_id],
                shard_id=shard_ids.get(cell.cell_id, -1),
            ))
            continue
        if cell.cell_id not in by_id:
            cells.append(CellResult(
                cell_id=cell.cell_id,
                realizable=True,
                status="failed",
                error="no result reported",
                shard_id=shard_ids.get(cell.cell_id, -1),
            ))
            continue
        r = by_id[cell.cell_id]
        status = "early_terminated" if r.early_terminated else "scored"
        cells.append(CellResult(
            cell_id=cell.cell_id,
            realizable=True,
            status=status,
            metrics=score(r),
            steps_trained=r.steps_trained,
            steps_budget=r.steps_budget,
            shard_id=shard_ids.get(cell.cell_id, -1),
        ))

    scored = {c.cell_id: c.metrics for c in cells if c.status in ("scored", "early_terminated") and c.metrics}
    frontier = pareto_frontier(scored, objectives)

    return SearchReport(
        search_id=search_id,
        timestamp=datetime.now(timezone.utc).isoformat(),
        grid_n_total=grid.n_total,
        grid_n_realizable=grid.n_realizable,
        cells=cells,
        pareto_frontier=frontier,
        objective_set=[{"name": o.name, "direction": o.direction} for o in objectives],
        hardware=hardware,
        search_budget_per_cell=search_budget_per_cell,
        wall_clock_s=wall_clock_s,
    )
