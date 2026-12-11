#!/usr/bin/env python3
"""M1/P4: does the degree bound help or slow the solver? Same symmetry breaking, same instances.

Two formulas of src/sym_sat.py for 43 points, automorphism of order 7 (1 fixed point + 6 cycles of 7),
both with --break: with --degree 18 24 and without it. The same random sample of E2 cubes (colors
inside the cycles fixed by assumptions) is solved with both, a fresh Glucose4 per cube, one time limit.
Every cube refuted so far has no solution; the degree bound is a theorem (R(4,5) = 25), so both
formulas must give the same answer on every cube: any difference is a bug.

Usage: p4_degree.py SAMPLES SECONDS_PER_CUBE SEED
"""
import sys, os, random, time, threading
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from sym_sat import encode, lin
from pysat.solvers import Glucose4
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2_cubes import all_cubes

samples, limit, seed = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
forms = {}
for name, deg in (("degree", (18, 24)), ("no-degree", None)):
    t0 = time.time()
    sigma, orb, nv, cnf = encode(43, 5, "1x1,7x6", deg, True)
    start = [1 + 7 * j for j in range(6)]
    W = [[lin(orb, s, s + d) for d in (1, 2, 3)] for s in start]
    forms[name] = (cnf, W)
    print(f"{name}: {nv} variables, {len(cnf)} clauses ({time.time() - t0:.1f} s)", flush=True)
cubes = all_cubes()
rng = random.Random(seed)
picks = rng.sample(range(len(cubes)), samples)
tot = {"degree": 0.0, "no-degree": 0.0}; timeouts = {"degree": 0, "no-degree": 0}; mismatch = 0
for i in picks:
    row = []
    answers = []
    for name in ("degree", "no-degree"):
        cnf, W = forms[name]
        assum = [v if b else -v for j in range(6) for v, b in zip(W[j], cubes[i][j])]
        s = Glucose4(bootstrap_with=cnf)
        timer = threading.Timer(limit, s.interrupt); timer.start()
        a = time.time(); r = s.solve_limited(assumptions=assum, expect_interrupt=True); dt = time.time() - a
        timer.cancel(); s.delete()
        st = {True: "SAT", False: "UNSAT", None: "TIMEOUT"}[r]
        tot[name] += dt; timeouts[name] += st == "TIMEOUT"; answers.append(st)
        row.append(f"{name} {st} {dt:.2f} s")
    if "TIMEOUT" not in answers and answers[0] != answers[1]:
        mismatch += 1
    print(f"cube {i}: " + "; ".join(row), flush=True)
print(f"{samples} cubes, limit {limit:g} s: total time with degree {tot['degree']:.1f} s "
      f"({timeouts['degree']} timeouts), without {tot['no-degree']:.1f} s ({timeouts['no-degree']} timeouts); "
      f"answer mismatches: {mismatch}")
