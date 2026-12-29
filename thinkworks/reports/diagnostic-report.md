# ThinkWorks / StackAlign diagnostic report, 2026-12-28

## Design checks (arithmetic only, nothing measured)
- Latency stages: 230 ms against a 300 ms p99 target.
- Backplane slots: 14, matches.
- Card power ceilings: 3,950 W before NVMe, fans and switch.
- PSU: 9 kW with one of four failed; bom.md quotes 9.6 kW usable. Reconcile.

## Tests (offline sandbox)
- ThinkWorks: 4 tests passed; `tests/unit/test_tdm_pacer.py` not run (pytest missing).
- StackAlign unmodified, as root: 13 suites failed. As an unprivileged user: 3 failed (repo_doctor, selfupdate, state).
- CHECK FIRST: a test reports that an archive containing a symlink was accepted (rc=0, expected 1).
  Cause not investigated. Do not rely on self-update until this is understood.
- ShellCheck not installed.
