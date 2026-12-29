import asyncio
import pytest
from thinkworks.pacing.tdm_pacer import TdmPacer, Stage

def test_slot_within_budget_does_not_mark_late():
    late_events = []
    pacer = TdmPacer(on_late=late_events.append)

    async def fast():
        await asyncio.sleep(0.001)
        return "ok"

    result = asyncio.run(pacer.run_slot(Stage.ASR, fast()))
    assert result == "ok"
    assert pacer.late_frames == 0
    assert late_events == []

def test_slot_exceeding_budget_marks_late():
    late_events = []
    pacer = TdmPacer(on_late=late_events.append)

    async def slow():
        await asyncio.sleep(0.1)  # 100ms > 60ms ASR budget
        return "ok"

    asyncio.run(pacer.run_slot(Stage.ASR, slow()))
    assert pacer.late_frames == 1
    assert len(late_events) == 1
    assert late_events[0].lateness[Stage.ASR] > 0
