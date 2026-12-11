#!/usr/bin/env bash
# M1/P2 certificate: for each of McKay's 656 colorings, a DRAT proof that adding one point gives
# more than 1 mono K5 (#41, #255 and their color swaps) or more than 2 (all others), each proof
# checked by drat-trim. Proofs go to results/m1-p2/proofs (not in git); the summary to
# results/m1-p2/certificates.txt.  Usage: bench/p2_certify.sh [prove|check|all] [DRAT_TRIM]
# (prove takes about 8 minutes on 2 cloud cores, check about 2 minutes)
set -uo pipefail
cd "$(dirname "$0")/.."
WHAT=${1:-all}
DRAT=${2:-${DRAT_TRIM:-/home/claude/tools_ext/drat-trim/drat-trim}}
DIR=results/m1-p2/proofs; mkdir -p "$DIR"
if [[ $WHAT == prove || $WHAT == all ]]; then
  rm -f "$DIR"/*
  python3 src/min_ext.py --k 5 --max 2 --both --proof "$DIR" --g6 data/external/r55_42some.g6 > results/m1-p2/min_ext_656_proofs.txt
  tail -1 results/m1-p2/min_ext_656_proofs.txt
fi
[[ $WHAT == prove ]] && exit 0
OUT=results/m1-p2/certificates.txt; : > "$OUT"
for cnf in "$DIR"/*.cnf; do
  base=${cnf%.cnf}
  if [[ -f $base.drat ]]; then
    res=$("$DRAT" "$cnf" "$base.drat" -t 600 2>&1 | grep -oE "s (NOT )?VERIFIED" | head -1)
  else
    res="s NO PROOF FILE"
  fi
  echo "$(basename "$base") $(head -1 "$cnf") ${res}" >> "$OUT"
done
echo "proofs: $(wc -l < "$OUT"); verified: $(grep -c "s VERIFIED" "$OUT"); other: $(grep -vc "s VERIFIED" "$OUT")"
