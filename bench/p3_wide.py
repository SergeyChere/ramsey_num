#!/usr/bin/env python3
"""M1/P3: wide exact repair. Free every line that touches a set F of points, keep all other lines,
ask SAT (Glucose4, time limit) whether some recoloring has no monochromatic K5 at all.
F = the points of the mono K5 of the state, plus random other points (seeded) up to SIZE.

Usage: p3_wide.py STATE SIZE SEED LIMIT_S [--scramble] [--dimacs FILE]
  --scramble: positive control. STATE must be a good coloring; the free lines are first recolored at
              random, so a repair is known to exist (the original coloring). F is SIZE random points.
  --dimacs FILE: only write the formula (for CaDiCaL with a DRAT proof, see bench/run_p3.sh) and stop.
  --decode LOG: read the model ("v ..." lines) of a SATISFIABLE CaDiCaL run on that formula, apply it,
                recount by brute force and save the coloring.
Prints REPAIRED (the result is checked by brute force and saved), IMPOSSIBLE or TIMEOUT.
"""
import sys, os, time, random, itertools, threading
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from analyze_stuck import load, mono5
from pysat.solvers import Glucose4

f, size, seed, limit = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
scramble = "--scramble" in sys.argv
rng = random.Random(seed)
n, red = load(f)
K = mono5(n, red)
P = set() if scramble else {v for _, k in K for v in k}
others = [v for v in range(n) if v not in P]
P |= set(rng.sample(others, size - len(P)))
if scramble:
    for i, j in itertools.combinations(range(n), 2):
        if i in P or j in P:
            red[i][j] = red[j][i] = rng.random() < 0.5
free = {}
for i, j in itertools.combinations(range(n), 2):
    if i in P or j in P:
        free[(i, j)] = len(free) + 1
if "--decode" in sys.argv:
    lits = [int(x) for l in open(sys.argv[sys.argv.index("--decode") + 1]) if l.startswith("v ") for x in l.split()[1:]]
    m = set(l for l in lits if l > 0)
    for (i, j), v in free.items():
        red[i][j] = red[j][i] = v in m
    out = f"results/m1-p3/decoded_{os.path.basename(f)[:-4]}_F{size}_s{seed}.txt"
    with open(out, "w") as fh:
        fh.write("".join("".join("-" if i == j else ("R" if red[i][j] else "B") for j in range(n)) + "\n" for i in range(n)))
    print(f"decoded model: {len(mono5(n, red))} mono K5 by brute force; saved {out}")
    sys.exit(0)
dimacs = sys.argv[sys.argv.index("--dimacs") + 1] if "--dimacs" in sys.argv else None
cnf = [] if dimacs else None
s = Glucose4(); t0 = time.time(); ncl = 0
for S in itertools.combinations(range(n), 5):
    if not P.intersection(S):
        continue
    lr, lb, fr, fb = [], [], True, True
    for e in itertools.combinations(S, 2):
        if e in free: lr.append(-free[e]); lb.append(free[e])
        elif red[e[0]][e[1]]: fb = False
        else: fr = False
    for ok, cl in ((fr, lr), (fb, lb)):
        if ok:
            ncl += 1
            if dimacs is not None: cnf.append(cl)
            else: s.add_clause(cl)
build = time.time() - t0
if dimacs:
    with open(dimacs, "w") as fh:
        fh.write(f"p cnf {len(free)} {len(cnf)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cnf))
    print(f"wrote {dimacs}: {len(free)} variables, {len(cnf)} clauses (free points {sorted(P)})")
    sys.exit(0)
timer = threading.Timer(limit, s.interrupt); timer.start()
t1 = time.time(); r = s.solve_limited(expect_interrupt=True); dt = time.time() - t1; timer.cancel()
tag = (f"{os.path.basename(f)}: {'control, scrambled ' if scramble else ''}{len(K)} mono K5, {len(P)} free points, "
       f"{len(free)} free lines, {ncl} clauses (build {build:.0f} s)")
if r is None:
    print(f"{tag} -> TIMEOUT after {limit:g} s")
elif not r:
    print(f"{tag} -> IMPOSSIBLE ({dt:.1f} s)")
else:
    m = set(l for l in s.get_model() if l > 0)
    for (i, j), v in free.items():
        red[i][j] = red[j][i] = v in m
    left = len(mono5(n, red))
    os.makedirs("results/m1-p3", exist_ok=True)
    out = f"results/m1-p3/repaired_{os.path.basename(f)[:-4]}_F{size}_s{seed}.txt"
    with open(out, "w") as fh:
        fh.write("".join("".join("-" if i == j else ("R" if red[i][j] else "B") for j in range(n)) + "\n" for i in range(n)))
    print(f"{tag} -> REPAIRED ({dt:.1f} s); brute-force recount: {left} mono K5; saved {out}")
