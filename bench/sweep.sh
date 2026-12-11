#!/usr/bin/env bash
# Runs P-1 (seeds 1-20, 50 000 steps) for each named configuration of search parameters.
# Usage: bench/sweep.sh OUTROOT "name1 VAR=val VAR=val" "name2 ..." ...
set -euo pipefail
cd "$(dirname "$0")/.."; root=$1; shift
for cfg in "$@"; do
  name=${cfg%% *}; vars=${cfg#* }; [ "$vars" = "$cfg" ] && vars=""
  echo "== $name: $vars"
  env $vars python3 tools/run_logged.py --tag "p1-$name" --note "P-1 variant: $vars" -- \
      python3 bench/run_baseline.py p1 50000 "$root/$name" | grep -E "success|steps to|best reached"
done
