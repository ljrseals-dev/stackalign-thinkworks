# Recipe 06 — Run the SLO gate

1. `make perf` (or `thinkworks perf run --duration 3600`)
2. Gate reads report.json and returns pass/fail.
3. Fail → release pipeline blocks.
4. Pass → error budget updated.

Exit: make perf exits 0.
