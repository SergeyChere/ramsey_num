#!/usr/bin/env python3
"""Run one search benchmark over seeds 1..20 on 2 parallel workers and summarise it.

Usage: bench/run_baseline.py MODE BUDGET OUTDIR [--seeds A-B] [--jobs J]
  MODE: p1 | p2 | p4 (see bench/bench_search.c)
Writes OUTDIR/MODE.jsonl (one line per seed), OUTDIR/MODE_colorings/seedS.txt for every
run that reaches 0 mono K5, and prints a summary. Run it through tools/run_logged.py.
"""
import json, os, subprocess, sys, statistics
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
mode, budget, outdir = sys.argv[1], int(sys.argv[2]), sys.argv[3]
seeds, jobs = range(1, 21), 2
args = sys.argv[4:]
for i, a in enumerate(args):
    if a == "--seeds":
        lo, hi = map(int, args[i + 1].split("-")); seeds = range(lo, hi + 1)
    if a == "--jobs":
        jobs = int(args[i + 1])
os.makedirs(outdir, exist_ok=True)
coldir = os.path.join(outdir, f"{mode}_colorings")
os.makedirs(coldir, exist_ok=True)
top = os.path.join(outdir, "circ43_top30.txt")
if mode == "p4" and not os.path.exists(top):
    with open(top, "w") as f:
        f.write(subprocess.run([os.path.join(ROOT, "bin", "bench_search"), "rank43"],
                               capture_output=True, text=True, check=True).stdout)


def one(seed):
    out = os.path.join(coldir, f"seed{seed}.txt")
    cmd = [os.path.join(ROOT, "bin", "bench_search"), mode, str(seed), str(budget)]
    cmd += [top, out] if mode == "p4" else [out]
    r = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(r.stdout.strip().splitlines()[-1])


with ThreadPoolExecutor(max_workers=jobs) as ex:
    rows = sorted(ex.map(one, seeds), key=lambda r: r["seed"])
with open(os.path.join(outdir, f"{mode}.jsonl"), "w") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")

ok = [r for r in rows if r["best"] == 0]
cpu = sum(r["cpu_secs"] for r in rows)
bests = [r["best"] for r in rows]
print(f"mode={mode} budget={budget} seeds={seeds.start}-{seeds.stop - 1} runs={len(rows)}")
print(f"success (0 mono K5): {len(ok)} of {len(rows)}")
if ok:
    st = [r["steps_to_best"] for r in ok]
    print(f"steps to solution: median {statistics.median(st):.0f}, min {min(st)}, max {max(st)}")
print(f"best reached: median {statistics.median(bests)}, min {min(bests)}, max {max(bests)}; "
      f"distribution {dict(sorted({b: bests.count(b) for b in set(bests)}.items()))}")
print(f"cpu seconds: total {cpu:.1f}, per run {cpu / len(rows):.1f}")
