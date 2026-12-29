# ADR 0003: TDM-inspired pacing

## Status
Accepted.

## Context
The 1995 appliance used TDM, which gives every channel a slot on a strict
schedule. Modern PCIe/CXL has no such guarantee. Voice conversation has a
300 ms end-to-end budget and a few-hundred-ms rhythm tolerance; variable
latency breaks the rhythm.

## Decision
The voice path runs on a 10 ms frame calendar. Each stage has a budget.
The DPU enforces a strict-priority queue for voice traffic with a bandwidth
reservation. The scheduler enforces a hard batch cap per decode slot. Late
frames are marked, not caught up. The SLO gate freezes releases when the
error budget is exhausted.

## Consequences
- Worst-case latency is bounded and inspectable.
- Some fabric bandwidth is reserved and therefore not used for best-effort
  traffic. This is the price of the promise.
- Telemetry bursts cannot delay voice frames.
