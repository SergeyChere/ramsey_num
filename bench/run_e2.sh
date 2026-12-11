#!/usr/bin/env bash
# M2/E2 on a real machine (CLAUDE.md rule 8: runs over 10 minutes do not belong in a cloud chat).
# Question: is there a 2-coloring of K43 with no monochromatic K5 that has an automorphism of
# order 7 with 1 fixed point and 6 cycles of 7?
#   step 1: all 2352 cubes in parallel (bench/e2_cubes.py) - quick answer, not certified;
#           about 1 CPU-hour measured in the cloud session (786 cubes in 10 minutes on 2 cores)
#   step 2: the whole formula with CaDiCaL writing a DRAT proof, checked by drat-trim - the
#           certified answer (CLAUDE.md rule 2); the proof can take many GB of disk
# Usage: bench/run_e2.sh [cubes|drat|all]      JOBS=N to set the number of processes
set -uo pipefail
cd "$(dirname "$0")/.."
JOBS=${JOBS:-$(nproc)}
WHAT=${1:-all}
OUT=results/m2-e2
mkdir -p "$OUT" ext
if [[ $WHAT == cubes || $WHAT == all ]]; then
  python3 tools/run_logged.py --tag m2-e2-cubes --note "E2 all cubes, $JOBS processes, $(hostname)" -- \
    python3 bench/e2_cubes.py all "$JOBS" 36000 | tee "$OUT/cubes_all_$(hostname).log" | tail -3
fi
if [[ $WHAT == drat || $WHAT == all ]]; then
  [[ -x ext/cadical/build/cadical ]] || (git clone -q --depth 1 https://github.com/arminbiere/cadical ext/cadical && cd ext/cadical && ./configure >/dev/null && make -j"$JOBS" >/dev/null)
  [[ -x ext/drat-trim/drat-trim ]] || (git clone -q --depth 1 https://github.com/marijnheule/drat-trim ext/drat-trim && cd ext/drat-trim && make >/dev/null)
  python3 src/sym_sat.py 43 5 1x1,7x6 --degree 18 24 --break --dimacs "$OUT/e2.cnf"
  python3 tools/run_logged.py --tag m2-e2-drat --note "E2 whole formula, CaDiCaL with DRAT proof, $(hostname)" -- \
    ext/cadical/build/cadical "$OUT/e2.cnf" "$OUT/e2.drat" | grep -E "^s |^c total process time"
  python3 tools/run_logged.py --tag m2-e2-drat-check --note "drat-trim on the E2 proof, $(hostname)" -- \
    ext/drat-trim/drat-trim "$OUT/e2.cnf" "$OUT/e2.drat" -t 1000000 2>&1 | grep -oE "s (NOT )?VERIFIED|verification time.*"
fi
echo "Commit results/m2-e2/*.log and logs/runs.jsonl (not the .cnf/.drat files) and push."
