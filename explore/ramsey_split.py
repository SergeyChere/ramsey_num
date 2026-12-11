"""Degree-split SAT search for 2-colorings of K_n with no red K_s and no blue K_t.

Subproblem d: vertex 0 has exactly d red lines (to vertices 1..d, WLOG by relabeling),
and vertex 0 has the MOST red lines, so every vertex has at most d red lines.
Usage: python3 ramsey_split.py s t n d       (d = -1 runs the plain search, no split)
"""
import sys, time, itertools
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

KNOWN = {(3, 3): 6, (3, 4): 9, (3, 5): 14, (4, 4): 18, (4, 5): 25}
def R(a, b):
    return KNOWN.get((min(a, b), max(a, b)))

s, t, n, d = map(int, sys.argv[1:5])
pool = IDPool()
x = {}
for i, j in itertools.combinations(range(n), 2):
    x[(i, j)] = x[(j, i)] = pool.id(("e", i, j))  # True = red

solver = Cadical153()
for S in itertools.combinations(range(n), s):
    solver.add_clause([-x[e] for e in itertools.combinations(S, 2)])
for T in itertools.combinations(range(n), t):
    solver.add_clause([x[e] for e in itertools.combinations(T, 2)])

# Degree window valid for EVERY vertex: red neighbours <= R(s-1,t)-1, blue <= R(s,t-1)-1
max_red = R(s - 1, t) - 1
max_blue = R(s, t - 1) - 1
lo, hi = n - 1 - max_blue, max_red
if d >= 0:
    hi = min(hi, d)
for v in range(n):
    lits = [x[(v, w)] for w in range(n) if w != v]
    for enc in (CardEnc.atmost(lits, bound=hi, vpool=pool, encoding=EncType.seqcounter),
                CardEnc.atleast(lits, bound=lo, vpool=pool, encoding=EncType.seqcounter)):
        for cl in enc.clauses:
            solver.add_clause(cl)

if d >= 0:
    for w in range(1, n):  # vertex 0: red to 1..d, blue to the rest
        solver.add_clause([x[(0, w)]] if w <= d else [-x[(0, w)]])

t0 = time.time()
sat = solver.solve()
label = f"d={d:2d}" if d >= 0 else "plain"
print(f"R({s},{t}) n={n} {label}: {'coloring found' if sat else 'NO coloring'}  {time.time()-t0:.1f}s", flush=True)
