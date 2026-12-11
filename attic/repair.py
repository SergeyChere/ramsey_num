"""Exact local repair: free every line touching the points of the leftover mono 5-groups,
keep all other lines fixed, and ask SAT whether some recoloring removes every mono K5."""
import sys, itertools, time
from pysat.solvers import Cadical153
from analyze_stuck import load, mono5
f = sys.argv[1]; n, red = load(f)
K = mono5(n, red); P = sorted({v for _, k in K for v in k})
var = {}
for i, j in itertools.combinations(range(n), 2):
    if i in P or j in P: var[(i, j)] = len(var) + 1
s = Cadical153(); clauses = 0
Pset = set(P)
for S in itertools.combinations(range(n), 5):
    if not Pset & set(S): continue
    lits_red, lits_blue, fixed_r, fixed_b = [], [], True, True
    for e in itertools.combinations(S, 2):
        if e in var: lits_red.append(-var[e]); lits_blue.append(var[e])
        else:
            if red[e[0]][e[1]]: fixed_b = False
            else: fixed_r = False
    if fixed_r: s.add_clause(lits_red); clauses += 1     # not all red
    if fixed_b: s.add_clause(lits_blue); clauses += 1    # not all blue
t0 = time.time(); ok = s.solve()
print(f"{f.split('/')[-1]}: {len(P)} problem points, {len(var)} free lines, {clauses} constraints -> "
      f"{'REPAIRED: good 43-coloring!' if ok else 'cannot be repaired'} ({time.time()-t0:.1f}s)", flush=True)
if ok:
    m = set(l for l in s.get_model() if l > 0)
    for (i, j), v in var.items(): red[i][j] = red[j][i] = v in m
    open('good43_repaired.txt', 'w').write('\n'.join(''.join('-' if i == j else ('R' if red[i][j] else 'B') for j in range(n)) for i in range(n)) + '\n')
