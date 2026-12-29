"""
The two axes of the fast-weight search space.

Mechanism: what is the fast-weight mechanism? How does the model
  maintain its per-token state?

UpdateRule: given the mechanism, what is the write policy and what is
  the erase policy?

The axes are discrete and semantic. Every value comes from the literature
and is documented with a citation.
"""
from __future__ import annotations

from enum import Enum

class FastWeightMechanism(str, Enum):
    """The mechanism by which fast weights are computed and used."""

    LINEAR_ATTENTION = "linear_attention"
    """The fast-weight state is a KV matrix; the read is a linear
    attention. Ref: Katharopoulos et al., 2020."""

    HEBBIAN = "hebbian"
    """The fast-weight update is a Hebbian outer product between the
    query and the value. Ref: Schlag et al., 2021 (fast-weight
    programmers)."""

    GATED_UPDATE = "gated_update"
    """The fast-weight state is updated via a gate that interpolates
    between old and new. Ref: the gated linear attention line."""

    ERASE_THEN_WRITE = "erase_then_write"
    """The fast-weight state is explicitly erased (to zero or to a
    baseline) before being written. Ref: the delta-rule line."""

    PURE_ACCUMULATION = "pure_accumulation"
    """The fast-weight state accumulates without erasure. Unbounded
    growth; useful as a control."""

    HYBRID = "hybrid"
    """A composition of two or more of the above. The specific
    composition is part of the update rule."""

class WritePolicy(str, Enum):
    """How new information enters the fast weight."""

    OUTER_PRODUCT = "outer_product"
    """w <- w + (k outer v)"""

    DELTA_RULE = "delta_rule"
    """w <- w + (k outer (v - w k)) — the delta rule."""

    GATED = "gated"
    """w <- gate * w + (1 - gate) * (k outer v)"""

    NONE = "none"
    """No write. Used only for invalid combinations."""

class ErasePolicy(str, Enum):
    """How old information is evicted from the fast weight."""

    NONE = "none"
    """No erase. State accumulates."""

    DECAY = "decay"
    """w <- decay * w, decay in (0, 1]"""

    FORGET_GATE = "forget_gate"
    """w <- forget_gate * w, forget_gate learned per-token."""

    ZERO = "zero"
    """w <- 0 before write. Equivalent to a reset."""

class UpdateRule(str, Enum):
    """A complete update rule: the combination of write and erase."""

    OUTER_ACCUMULATE = "outer_product::none"
    OUTER_DECAY = "outer_product::decay"
    OUTER_FORGET = "outer_product::forget_gate"
    DELTA_NONE = "delta_rule::none"
    DELTA_DECAY = "delta_rule::decay"
    DELTA_FORGET = "delta_rule::forget_gate"
    GATED_NONE = "gated::none"
    GATED_DECAY = "gated::decay"

    @property
    def write(self) -> WritePolicy:
        return WritePolicy(self.value.split("::")[0])

    @property
    def erase(self) -> ErasePolicy:
        return ErasePolicy(self.value.split("::")[1])
