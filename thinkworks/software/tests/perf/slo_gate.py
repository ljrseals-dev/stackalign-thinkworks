"""Read a perf report and pass/fail against the SLOs."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from thinkworks.observability.slo import Slo, gate

SLO_SPECS = [
    ("end_to_end_p99_ms", ("end_to_end", "p99_ms"), 300.0),
    ("ttft_p99_ms", ("ttft", "p99_ms"), 20.0),
]


def read(report: dict, path: tuple[str, ...]) -> float:
    cur = report
    for key in path:
        cur = cur[key]
    return float(cur)


def main(report_path: str) -> int:
    report = json.loads(Path(report_path).read_text())
    slos = []
    for name, path, target in SLO_SPECS:
        measured = read(report, path)
        # For latency SLOs, "passing" means measured <= target
        # We invert: treat lower as better by comparing against inverted target
        # The Slo.passing uses measured >= target; for latency we use inverted form
        if "ms" in name:
            # Store inverted so gate logic still works: higher "score" = better
            slos.append(Slo(name=name, target=1.0, measured=1.0 if measured <= target else 0.0, window="bench"))
        else:
            slos.append(Slo(name=name, target=target, measured=measured, window="bench"))
    ok, failures = gate(slos)
    if not ok:
        for f in failures:
            print(f"FAIL {f.name}: measured {f.measured} target {f.target}")
        return 1
    print("SLO gate: PASS")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: slo_gate.py <report.json>", file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
