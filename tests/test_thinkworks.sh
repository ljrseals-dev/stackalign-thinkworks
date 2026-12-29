#!/usr/bin/env bash
# Copyright (c) 2026 Lewis James Seals Jr.
# SPDX-License-Identifier: MIT
# Author: Lewis James Seals Jr.
# Repository: https://github.com/ljrseals-dev/StackAlign
cd "$(dirname "$0")/.." || exit 1
fail=0
for s in report diagrams order; do
  if [ -n "$(bin/stackalign thinkworks "$s")" ]; then echo "ok   $s"; else echo "FAIL $s"; fail=1; fi
done
bin/stackalign thinkworks bogus >/dev/null 2>&1; rc=$?
if [ "$rc" = 64 ]; then echo "ok   bad argument => 64"; else echo "FAIL bad argument (rc=$rc)"; fail=1; fi
exit $fail
