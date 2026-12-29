# Chapter 27

## SLOs, Error Budgets, and the Voice Path

We've been talking about the 300 millisecond promise since Chapter 10, and now it's time to talk about enforcing it — which is a different thing from making it.

Making the promise is an engineering problem: you build a machine whose worst case fits the budget. Enforcing the promise is an operational problem: you build a system that measures the promise continuously, alerts when it's at risk, and freezes releases when it's broken. The first is a design; the second is a discipline. Most companies design the promise and skip the discipline, and then the promise rots — the p99 drifts, the release that doesn't quite meet the budget ships anyway, and after two years the 300 ms promise is a 450 ms reality and nobody remembers when it changed.

The discipline is SRE. The tool is the error budget. The promise is written down and the budget is spent and the release is frozen when the budget is gone.

The ThinkWorks SLOs are four:

SLO 1 — End-to-end voice latency. A caller hears the first audio of the response within 300 ms of finishing their sentence, 99 times out of 100 (p99 ≤ 300 ms, measured over 1-hour windows).

SLO 2 — Time to first token. The LLM produces the first token within 20 ms of prefill completing, 99 times out of 100.

SLO 3 — ASR accuracy. Word error rate stays within 1.5× the baseline for the card and tenant, 99% of 1-hour windows.

SLO 4 — Voice-path jitter. Inter-frame gap p99 under 5 ms.

The SLOs are per-node, per-tenant, and fleet-wide. The per-tenant SLOs are published to the tenant; the per-node SLOs are internal; the fleet-wide SLOs are the ones that trigger the release freeze.

The error budget is 1% per 30-day window, per SLO. The burn rate is the rate at which the budget is consumed. A burn rate of 1× means the budget lasts 30 days. A burn rate of 2× means the budget lasts 15 days. A burn rate of 30× means the budget lasts 1 day and the SLO is effectively broken.

The alerting policy is standard SRE:

· Page on 2× burn over 1 hour (the budget is burning 2% per hour — 2% of 30 days gone in 1 hour is fast).
· Ticket on 1× burn over 24 hours (the budget is burning at the sustainable rate; someone should look but not wake anyone up).
· Dashboard on all SLOs, all tenants, all nodes.

The release freeze is automatic. When any fleet-wide SLO is failing, the release pipeline blocks. The unfreeze requires an incident ticket with a root cause and a remediation plan. The override requires a VP signature (in practice, an SRE manager approval with a written justification).

The voice path is the thing the SLOs protect. It is the product. It is the promise the customer made to their caller. It is not an internal metric; it is the customer's reputation, reflected back through the machine.

The 1995 machine had the same discipline in miniature: the telephone network had an SLO (the call must be set up within X seconds; the audio must have no more than Y ms of jitter; the call must not drop), and the network was measured and enforced by the telephone company. The appliance was in the network's SLO; it inherited the discipline. ThinkWorks inherits the discipline back.
