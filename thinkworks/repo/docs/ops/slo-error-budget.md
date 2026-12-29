# SLO and error budget

## The promises

1. **End-to-end voice latency.** A caller hears the first audio of the
   response within 300 ms of finishing their sentence, 99 times out of 100
   (p99 ≤ 300 ms, measured over 1h windows).
2. **Time to first token.** The LLM produces the first token within 20 ms
   of prefill completing, 99 times out of 100.
3. **ASR accuracy.** Word error rate stays within 1.5x the baseline for the
   card and tenant, 99% of 1h windows.
4. **Voice-path jitter.** Inter-frame gap p99 under 5 ms.

## Error budget

Each SLO has a 1% error budget per 30-day window. When a budget is
exhausted, the release pipeline freezes. Unfreezing requires an incident
ticket with root cause and a remediation plan.

## Burn-rate alerting

- Page: 2x burn over 1h (i.e., 2% of the 30-day budget consumed in 1h).
- Ticket: 1x burn over 24h.

## The promise in plain language

"A caller will hear the beginning of a response within 300 milliseconds of
finishing their sentence, 99 times out of 100."

If ThinkWorks can't keep that promise, we don't ship ThinkWorks.
