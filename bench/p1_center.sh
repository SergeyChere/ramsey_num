#!/usr/bin/env bash
# M1/P1: the 1+21+21 split as a soft constraint (penalty on one point's red degree), not frozen lines.
# A (control, 42 points, P-1 start, V2 settings): no penalty vs center = the new point 41 with target 20 / 21.
# B (43 points, P-4 start, baseline settings): no penalty vs center 0 with target 21.
# Usage: bench/p1_center.sh "SEEDS" JOBS      output: results/m1-p1/*.jsonl
cd "$(dirname "$0")/.."
SEEDS=$1; JOBS=${2:-2}; OUT=results/m1-p1; mkdir -p "$OUT"
[[ -f results/baseline/2026-12-11/circ43_top30.txt ]] || bin/bench_search rank43 > results/baseline/2026-12-11/circ43_top30.txt
run() {  # name, env..., then mode args with SEED placeholder
  local name=$1; shift; local envs=$1; shift
  for s in $SEEDS; do echo "$s"; done | xargs -P "$JOBS" -I{} sh -c "env $envs bin/bench_search $* " > "$OUT/$name.jsonl"
}
run A_none   "BS_FAST=1 BS_NOISE=10"                                      p1 {} 50000
run A_c41_20 "BS_FAST=1 BS_NOISE=10 BS_CENTER=41 BS_CTARGET=20 BS_CPEN=1" p1 {} 50000
run A_c41_21 "BS_FAST=1 BS_NOISE=10 BS_CENTER=41 BS_CTARGET=21 BS_CPEN=1" p1 {} 50000
run B_none   "BS_FAST=1"                                                   p4 {} 150000 results/baseline/2026-12-11/circ43_top30.txt
run B_c0_21  "BS_FAST=1 BS_CENTER=0 BS_CTARGET=21 BS_CPEN=1"               p4 {} 150000 results/baseline/2026-12-11/circ43_top30.txt
