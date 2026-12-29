# ADR 0008: Silicon selection

## Status
Accepted.

## Context
The accelerator card is a five-year object in a ten-year chassis. Selection
must be workload-driven, not spec-sheet-driven.

## Decision
Three-budget check (capacity, bandwidth, power) plus flag report for the
seven spec-sheet failure modes. A card that passes budgets with flags is a
candidate with caveats.

## Consequences
- No selection on FLOPs alone.
- 80% usable-memory margin is a design choice.
- Software port cost is a first-class input.
