"""TDM-inspired pacing (ADR 0003)."""
from .tdm_pacer import Stage, Slot, TdmPacer, DEFAULT_CALENDAR, FrameStats
from .calendar import load_calendar, check_calendar

__all__ = [
    "Stage", "Slot", "TdmPacer", "DEFAULT_CALENDAR", "FrameStats",
    "load_calendar", "check_calendar",
]
