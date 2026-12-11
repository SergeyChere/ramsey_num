#!/usr/bin/env python3
"""Exact repair of a stuck search state: keep most lines fixed, free some, ask SAT for zero mono K5.
Usage: bench/repair_variants.py STATE_FILE MODE [TIME_LIMIT_S]
  MODE inside: free only lines with both ends among the problem points (points of mono K5)
  MODE touch : free every line with at least one end among the problem points
Prints REPAIRED (and verifies the result independently of the solver), IMPOSSIBLE, or TIMEOUT."""
import sys, os, time, itertools, threading
from pysat.solvers import Glucose4  # supports interrupt(); Cadical153 ignored it (a 120 s limit ran > 10 min)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from analyze_stuck import load, mono5
f, mode = sys.argv[1], sys.argv[2]; limit = float(sys.argv[3]) if len(sys.argv) > 3 else 60
n, red = load(f); K = mono5(n, red); P = {v for _, k in K for v in k}
free = {}
for i, j in itertools.combinations(range(n), 2):
    if (mode == "inside" and i in P and j in P) or (mode == "touch" and (i in P or j in P)):
        free[(i, j)] = len(free) + 1
s = Glucose4(); t0 = time.time()
for S in itertools.combinations(range(n), 5):
    if not P.intersection(S): continue
    lr, lb, fr, fb = [], [], True, True
    for e in itertools.combinations(S, 2):
        if e in free: lr.append(-free[e]); lb.append(free[e])
        elif red[e[0]][e[1]]: fb = False
        else: fr = False
    if fr:
        if not lr: print(f"{os.path.basename(f)} {mode}: IMPOSSIBLE (a fixed mono K5 remains)"); sys.exit()
        s.add_clause(lr)
    if fb:
        if not lb: print(f"{os.path.basename(f)} {mode}: IMPOSSIBLE (a fixed mono K5 remains)"); sys.exit()
        s.add_clause(lb)
build = time.time() - t0; timer = threading.Timer(limit, s.interrupt); timer.start(); t1 = time.time()
r = s.solve_limited(expect_interrupt=True); timer.cancel(); dt = time.time() - t1
tag = f"{os.path.basename(f)} {mode}: {len(K)} mono K5, {len(P)} problem points, {len(free)} free lines"
if r is None: print(f"{tag} -> TIMEOUT after {dt:.0f} s"); sys.exit()
if not r: print(f"{tag} -> IMPOSSIBLE ({dt:.1f} s)"); sys.exit()
m = set(l for l in s.get_model() if l > 0)
for (i, j), v in free.items(): red[i][j] = red[j][i] = v in m
left = len(mono5(n, red))
out = f.replace(".txt", f"_repaired_{mode}.txt")
open(out, "w").write("".join("".join("-" if i == j else ("R" if red[i][j] else "B") for j in range(n)) + "\n" for i in range(n)))
print(f"{tag} -> REPAIRED in {dt:.1f} s (build {build:.0f} s); mono K5 after: {left}; saved {os.path.basename(out)}")
