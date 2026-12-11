#!/usr/bin/env bash
# M1/P5: balanced start vs plain random start, same search (explore/ls_bal.c), same seeds and steps.
# Usage: bench/p5_balanced.sh STEPS "SEEDS" JOBS     e.g. bench/p5_balanced.sh 50000 "1 2 3 4 5 6 7 8" 2
cd "$(dirname "$0")/.."
STEPS=$1; SEEDS=$2; JOBS=${3:-2}
for n in 42 43; do for m in 0 1 2; do for s in $SEEDS; do echo "$n $m $s"; done; done; done |
  xargs -P "$JOBS" -n 3 sh -c 'LS_BAL=$1 bin/ls_bal $0 '"$STEPS"' 0.001 $2'
