# Copyright (c) 2026 Lewis James Seals Jr.
# SPDX-License-Identifier: MIT
# Author: Lewis James Seals Jr.
# Repository: https://github.com/ljrseals-dev/StackAlign
# lib/thinkworks.sh -- read-only views of the bundled ThinkWorks documents.
# shellcheck shell=bash

sa_thinkworks() {
  local dir="$SA_ROOT/thinkworks" file
  case $1 in
    report)   file=$dir/reports/diagnostic-report.md ;;
    diagrams) file=$dir/diagrams/engineering.md ;;
    order)    file=$dir/order/micro-order.csv ;;
    *) return 64 ;;
  esac
  [ -f "$file" ] && [ ! -L "$file" ] || { echo "thinkworks: missing $file" >&2; return 1; }
  printf '%s\n' "$(<"$file")"
}
