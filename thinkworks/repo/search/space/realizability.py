"""
Which (mechanism, update_rule) combinations are realizable.

The Cartesian product has 6 * 8 = 48 cells. Not all are realizable.
This module encodes the framework's constraints as a predicate, with
a reason for every False.
"""
from __future__ import annotations

from .axes import FastWeightMechanism, UpdateRule, WritePolicy, ErasePolicy

def is_realizable(mechanism: FastWeightMechanism, rule: UpdateRule) -> tuple[bool, str]:
    """Return (realizable, reason). Reason is empty if realizable."""

    write = rule.write
    erase = rule.erase

    # Gated write requires a mechanism that exposes a gate.
    if write is WritePolicy.GATED and mechanism not in (
        FastWeightMechanism.GATED_UPDATE,
        FastWeightMechanism.HYBRID,
    ):
        return False, f"gated write requires a gated mechanism; {mechanism.value} has no gate"

    # Delta rule requires a read before write (to compute the error term).
    # Pure accumulation has no read, so delta is meaningless.
    if write is WritePolicy.DELTA_RULE and mechanism is FastWeightMechanism.PURE_ACCUMULATION:
        return False, "delta rule requires a read-before-write; pure accumulation has no read"

    # Zero erase with no write is a degenerate no-op. We allow it as a
    # control (state is always zero) but flag it.
    if erase is ErasePolicy.ZERO and write is WritePolicy.NONE:
        return True, "degenerate: state is always zero; allowed as a control"

    # Linear attention exposes a KV matrix; it supports outer product and
    # delta rule, both with decay or forget gating.
    if mechanism is FastWeightMechanism.LINEAR_ATTENTION:
        if write is WritePolicy.NONE:
            return False, "linear attention has no meaningful no-write variant"
        return True, ""

    # Hebbian: outer product write; erase is optional.
    if mechanism is FastWeightMechanism.HEBBIAN:
        if write is not WritePolicy.OUTER_PRODUCT:
            return False, f"hebbian requires outer-product write, got {write.value}"
        return True, ""

    # Gated update: gated write; erase is embedded in the gate.
    if mechanism is FastWeightMechanism.GATED_UPDATE:
        if write is not WritePolicy.GATED:
            return False, f"gated update requires gated write, got {write.value}"
        if erase is not ErasePolicy.NONE:
            return False, "gated update embeds erase in the gate; separate erase is redundant"
        return True, ""

    # Erase-then-write: requires an erase, and the write is outer product.
    if mechanism is FastWeightMechanism.ERASE_THEN_WRITE:
        if erase is ErasePolicy.NONE:
            return False, "erase-then-write requires an erase policy"
        if write is WritePolicy.NONE:
            return False, "erase-then-write requires a write"
        return True, ""

    # Pure accumulation: outer product write, no erase.
    if mechanism is FastWeightMechanism.PURE_ACCUMULATION:
        if erase is not ErasePolicy.NONE:
            return False, "pure accumulation has no erase"
        if write is WritePolicy.GATED:
            return False, "pure accumulation has no gate"
        return True, ""

    # Hybrid: any write/erase, but it must be a composition of at least two.
    if mechanism is FastWeightMechanism.HYBRID:
        return True, ""

    return False, f"unknown mechanism {mechanism}"
