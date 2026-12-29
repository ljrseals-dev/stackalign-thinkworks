# Chapter 29

## The Upgrade Without Replacement

The daughter-card promise is that the machine can be upgraded without being replaced. The chassis is a ten-year object; the cards are five-year objects; the machine changes one card at a time.

The practice is more complicated than the promise, and I want to be honest about the complications.

Complication 1 — The software has to support the new card. A new LLM card with a new ISA requires a new compiler backend, a new runtime adapter, a new attestation measurement. The hardware is hot-swappable; the software is not. The compiler layer is the mitigation — the MLIR lowering hides the ISA difference — but the lowering is not free, and the first time a new card is added it takes weeks, not minutes.

The practice: the card swap is a recipe (Recipe 05), and the recipe includes a software compatibility check. A card that is not in the compiler's supported target list is rejected at bring-up, not at production.

Complication 2 — The fleet has to be consistent. A heterogeneous fleet is a nightmare for SLOs. If node A has a faster card than node B, the p99 latency of the fleet is dominated by node B. The SLO is fleet-wide, not per-node; a single slow node can burn the whole fleet's budget.

The practice: the fleet is upgraded in waves. Wave 1 is 10% of the nodes, wave 2 is 30%, wave 3 is the rest. Each wave runs the SLO gate before the next wave starts. A node that fails the gate is rolled back to the old card — the old card is retained until the new card has been in production for 30 days.

Complication 3 — The weight ROM is the machine's identity, and identity changes are ceremonies. The base weights are burned in. Rotating them is Recipe 08: build the new ROM, sign the manifest, measure the quality delta, publish the delta to the tenants, drain the node, swap the card, update the PCR, reboot, re-attest, undrain. It is not a config change. It is a decision, and the decision is documented.

The practice: ROM rotation is scheduled quarterly, not on demand. Emergency rotations (security fix, critical model bug) follow the same recipe with a shorter tenant notice period. The old ROM card is retained for 30 days as a rollback option.

Complication 4 — The backplane is a ten-year object, and its firmware is measured. A backplane firmware update is a node-wide event — the measurement changes, the attestation changes, the node must be re-attested. The practice: backplane firmware updates are rare and planned. The new firmware's hash is recorded in the node's manifest and in docs/ops/backplane-hashes.md. A node with the new firmware cannot join the fleet until the fleet control plane accepts the new hash.

The complications are the cost of the promise. The promise is real — the chassis does outlive the cards, the cards do change one at a time, the machine is not replaced every three years like a hyperscaler server. But the promise is not free. The practice is what makes the promise real.
