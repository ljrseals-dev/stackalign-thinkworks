# ADR 0009: Chassis ten-year horizon

## Status
Accepted.

## Context
Accelerators are five-year objects. The chassis must outlive them.

## Decision
4U chassis with over-provisioned power, cooling, and lane count. Cards are
the unit of change; the chassis is the constant.

## Consequences
- PSU and fan wall sized for the highest card class of the decade.
- Backplane has more lanes than current cards need.
