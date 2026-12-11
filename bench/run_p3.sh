#!/usr/bin/env bash
# M1/P3 on a real machine (CLAUDE.md rule 8). Wide exact repair of the two 43-point colorings with
# exactly 2 mono K5 (results/m1-p2/min2/mckay41_plus_0.txt and _1.txt): every line touching F free,
# F = the 6 points of the two K5 + random points up to 12, 18, 24 (seeds 1-3). In the cloud the
# 12-point case did not finish in 470 s, while the control (scrambled McKay coloring, 12 free points)
# took 3 s. Each case: CaDiCaL with a DRAT proof, checked by drat-trim when the answer is UNSAT.
# Usage: bench/run_p3.sh [SIZES] [SEEDS]      default "12 18 24" "1 2 3"; JOBS=N in parallel
set -uo pipefail
cd "$(dirname "$0")/.."
SIZES=${1:-"12 18 24"}; SEEDS=${2:-"1 2 3"}; JOBS=${JOBS:-$(nproc)}; OUT=results/m1-p3
mkdir -p "$OUT" ext
[[ -x ext/cadical/build/cadical ]] || (git clone -q --depth 1 https://github.com/arminbiere/cadical ext/cadical && cd ext/cadical && ./configure >/dev/null && make -j"$JOBS" >/dev/null)
[[ -x ext/drat-trim/drat-trim ]] || (git clone -q --depth 1 https://github.com/marijnheule/drat-trim ext/drat-trim && cd ext/drat-trim && make >/dev/null)
one() {
  local cls=$1 size=$2 seed=$3; local base=$OUT/wide_${cls}_F${size}_s${seed}
  python3 bench/p3_wide.py "results/m1-p2/min2/mckay41_plus_${cls}.txt" "$size" "$seed" 0 --dimacs "$base.cnf"
  python3 tools/run_logged.py --tag m1-p3 --note "P3 wide repair class $cls, $size points, seed $seed, CaDiCaL" -- \
    ext/cadical/build/cadical "$base.cnf" "$base.drat" > "$base.log" 2>&1
  if grep -q "^s UNSATISFIABLE" "$base.log"; then
    python3 tools/run_logged.py --tag m1-p3 --note "P3 drat-trim class $cls, $size points, seed $seed" -- \
      ext/drat-trim/drat-trim "$base.cnf" "$base.drat" -t 1000000 2>&1 | grep -oE "s (NOT )?VERIFIED" >> "$base.log"
  fi
  echo "class $cls, $size points, seed $seed: $(grep -oE '^s [A-Z]+' "$base.log" | head -1) $(grep -oE 's (NOT )?VERIFIED' "$base.log")"
}
export -f one; export OUT
for size in $SIZES; do for seed in $SEEDS; do for cls in 0 1; do echo "$cls $size $seed"; done; done; done |
  xargs -P "$JOBS" -L 1 bash -c 'one "$0" "$1" "$2"'
echo "A SATISFIABLE answer would be a good coloring of K43: decode it with"
echo "  python3 bench/p3_wide.py results/m1-p2/min2/mckay41_plus_CLASS.txt SIZE SEED 0 --decode results/m1-p3/wide_CLASS_FSIZE_sSEED.log"
echo "and check it with src/verify_coloring.py before anything else."
echo "Commit results/m1-p3/*.log and logs/runs.jsonl (not .cnf/.drat) and push."
