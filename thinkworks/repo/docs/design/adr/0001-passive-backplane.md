# ADR 0001: Passive backplane

## Status
Accepted.

## Context
The 1995 appliance used a passive ISA backplane. Modern accelerators use
PCIe, which is a switched fabric with non-deterministic arbitration. We
need the modularity of the 1995 design without the bandwidth of 1995.

## Decision
The ThinkWorks chassis uses a passive backplane with a PCIe 6.0 / CXL 3.0
switch fabric on it. The backplane is passive in the sense that the cards
are peers on a shared fabric with no hidden arbitration layer above the
switch. The switch is configurable by the DPU for pacing (ADR 0003).

## Consequences
- Hot-swap cards work as in 1995.
- The switch adds latency and variability; pacing mitigates it.
- Worst-case behavior is a property of the switch config, which is
  inspected and versioned.
