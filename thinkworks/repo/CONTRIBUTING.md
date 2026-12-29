# Contributing to ThinkWorks

## Design changes require an ADR

Every change that alters a design decision (pacing calendar, weight hierarchy,
batch policy, attestation, silicon selection) must reference or introduce an
Architecture Decision Record in `docs/design/adr/`.

## Development

```bash
make bootstrap
make test
make lint
make run
```

## Code of conduct

Be kind. Prefer the simpler design and write down why (see MP-14 hard rules).

Hard rules for contributors and agents:

- Never increase the batch cap to meet throughput. Add a node.
- Never skip attestation to save latency.
- Never change a ROM manifest without the ceremony flag.
- Never claim an SLO is met without a perf report.
