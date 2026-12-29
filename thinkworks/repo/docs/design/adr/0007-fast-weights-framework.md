# ADR 0007: Fast-weights framework for architecture search

## Status
Accepted.

## Context
The inference fleet needs an architecture. The architecture must be
selected, not guessed. The fast-weights framework (Schmidhuber 1991;
linear attention 2020+) defines a discrete space of architectures that
is small enough to enumerate exhaustively and structured enough that
enumeration teaches us something.

## Decision
ThinkWorks architecture search uses the fast-weights framework. The
space is the Cartesian product of {mechanism} x {update rule}, with
realizability constraints. The search is exhaustive over realizable
cells. The evaluation is approximate (early termination) and the report
records which cells were early-terminated.

## Consequences
- Every candidate architecture is a cell in the grid.
- The search report is a first-class artifact; it is versioned and
  referenced by the ADRs that adopt architectures.
- The framework's assumptions are explicit and can be criticized. If
  the assumptions are wrong, the search is right and useless — this
  is documented in the report's Limitations section.
