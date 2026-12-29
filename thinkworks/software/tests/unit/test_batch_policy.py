from thinkworks.runtime.batch_policy import compute_batch_cap


def test_memory_cap_limits_batch():
    cap = compute_batch_cap(
        slot_budget_ms=20.0,
        measured_step_ms=5.0,
        kv_memory_budget_mb=400.0,
        kv_per_sequence_mb=4.0,
    )
    assert cap.max_batch == 100  # 400 / 4


def test_step_exceeds_slot():
    cap = compute_batch_cap(slot_budget_ms=20.0, measured_step_ms=30.0)
    assert cap.max_batch == 0
