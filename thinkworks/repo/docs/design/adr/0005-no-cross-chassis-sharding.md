# ADR 0005: No cross-chassis sharding

## Status
Accepted

## Context
Voice path latency budgets do not allow network hops between chassis for a single conversation.

## Decision
A conversation stays on one chassis. No cross-chassis sharding of the hot path.

## Consequences
Capacity planning is per-chassis. Horizontal scale is more chassis, not bigger shards.

