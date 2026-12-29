# Runbook — top alerts

## ThinkWorksVoiceLatencyP99High

**Symptom:** p99 end-to-end voice latency > 300 ms for 10 minutes.

**Likely cause, in order:**
1. A stage is over budget. Check `thinkworks pacing stats` — it lists
   which stage is late.
2. Batch cap was raised (it must not be). Check `thinkworks runtime config`.
3. A card is thermal throttling. Check `thinkworks cards temp` and BMC
   inlet temperature.
4. Fabric congestion. Check DPU queue depth and the voice traffic class
   reservation.

**First three commands:**
    thinkworks pacing stats --window 10m
    thinkworks cards temp
    thinkworks fabric queue --class voice

**Mitigation:** drain the affected node; sessions re-home. Add capacity if
the fleet is at the session cap.

**Rollback:** revert the last Helm values change; re-apply.

## ThinkWorksCardDown

See Recipe 07.

## ThinkWorksAttestationFailed

**Symptom:** a node fails attestation; new sessions cannot schedule onto it.

**Likely cause:** ROM manifest changed without re-recording the PCR, or a
card firmware was updated without re-measuring.

**Commands:**
    thinkworks attestation verify --node <id>
    thinkworks weights status --node <id>
    thinkworks cards firmware --node <id>

**Mitigation:** do not force-attest. Fix the measurement. If the ROM was
rotated, follow Recipe 08.

## ThinkWorksErrorBudgetExhausted

**Symptom:** release pipeline is frozen.

**Action:** open an incident. Root cause the budget burn from the Grafana
dashboard. Do not override the gate.
