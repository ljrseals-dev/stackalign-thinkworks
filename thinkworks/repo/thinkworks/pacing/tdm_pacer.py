"""
TDM-inspired pacing scheduler.

The 1995 telephony appliance guaranteed every channel a slot in every
frame. ThinkWorks gives the same guarantee to the voice path on a
PCIe/CXL fabric that has no native notion of a slot.

A frame is a fixed wall-clock interval (default 10 ms). Each frame has a
calendar of stages, each with a budget. A stage must finish within its
budget. If it doesn't, or if the cumulative frame time exceeds the frame
budget, the frame is marked late and an error-budget unit is consumed.
We do not catch up; catching up creates variability.
"""
from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Awaitable, Callable


class Stage(str, Enum):
    INGRESS = "ingress"
    ASR = "asr"
    PREFILL = "prefill"
    DECODE = "decode"
    TTS = "tts"
    EGRESS = "egress"


@dataclass(frozen=True)
class Slot:
    stage: Stage
    budget_ms: float


DEFAULT_CALENDAR: tuple[Slot, ...] = (
    Slot(Stage.INGRESS, 10.0),
    Slot(Stage.ASR, 60.0),
    Slot(Stage.PREFILL, 40.0),
    Slot(Stage.DECODE, 20.0),
    Slot(Stage.TTS, 60.0),
    Slot(Stage.EGRESS, 40.0),
)


@dataclass
class FrameStats:
    index: int
    lateness: dict[Stage, float] = field(default_factory=dict)
    frame_overrun_ms: float = 0.0

    @property
    def late(self) -> bool:
        return any(v > 0.0 for v in self.lateness.values()) or self.frame_overrun_ms > 0.0


class TdmPacer:
    def __init__(
        self,
        calendar: tuple[Slot, ...] = DEFAULT_CALENDAR,
        frame_ms: float = 10.0,
        on_late: Callable[[FrameStats], None] | None = None,
    ) -> None:
        self._calendar = calendar
        self._frame_s = frame_ms / 1000.0
        self._frame_budget_s = sum(s.budget_ms for s in calendar) / 1000.0
        self._on_late = on_late
        self._frame_index = 0
        self._cumulative_late = 0
        self._frame_elapsed = 0.0

    def _budget_s(self, stage: Stage) -> float:
        for slot in self._calendar:
            if slot.stage is stage:
                return slot.budget_ms / 1000.0
        raise KeyError(f"stage {stage} not in calendar")

    async def run_slot(self, stage: Stage, coro: Awaitable[object]) -> object:
        """Run `coro` inside `stage`'s slot. Returns the coro's result."""
        budget = self._budget_s(stage)
        t0 = time.perf_counter()
        result = await coro
        elapsed = time.perf_counter() - t0
        self._frame_elapsed += elapsed
        late = False
        stats = FrameStats(index=self._frame_index)
        if elapsed > budget:
            stats.lateness[stage] = (elapsed - budget) * 1000.0
            late = True
        if self._frame_elapsed > self._frame_budget_s:
            stats.frame_overrun_ms = (self._frame_elapsed - self._frame_budget_s) * 1000.0
            late = True
        if late:
            self._cumulative_late += 1
            if self._on_late is not None:
                self._on_late(stats)
        return result

    @property
    def late_frames(self) -> int:
        return self._cumulative_late

    def next_frame(self) -> None:
        self._frame_index += 1
        self._frame_elapsed = 0.0
