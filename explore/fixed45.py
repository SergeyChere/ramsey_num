"""Speed-up 1: in the extreme subproblems one group is forced to a unique coloring.
d=13: red group (13 points) must have no red triangle and no blue 5-group -> unique: circulant, red steps {1,5}.
d=7 : blue group (17 points) must have no mono 4-group -> unique: Paley, red steps {1,2,4,8}."""
import sys, time, itertools
from pysat.solvers import Cadical153
n, d = 25, int(sys.argv[1])
x = {}
for i, j in itertools.combinations(range(n), 2): x[(i, j)] = x[(j, i)] = len(x) + 1
s = Cadical153()
for S in itertools.combinations(range(n), 4): s.add_clause([-x[e] for e in itertools.combinations(S, 2)])
for T in itertools.combinations(range(n), 5): s.add_clause([x[e] for e in itertools.combinations(T, 2)])
for w in range(1, n): s.add_clause([x[(0, w)]] if w <= d else [-x[(0, w)]])
def fix(group, m, steps):
    for a, b in itertools.combinations(range(m), 2):
        dd = min(b - a, m - (b - a)); u, v = group[a], group[b]
        s.add_clause([x[(u, v)]] if dd in steps else [-x[(u, v)]])
if d == 13: fix(list(range(1, 14)), 13, {1, 5})
if d == 7: fix(list(range(8, 25)), 17, {1, 2, 4, 8})
t0 = time.time(); r = s.solve()
print(f"d={d:2d} (group fixed): {'coloring EXISTS' if r else 'impossible (UNSAT)'}  {time.time()-t0:.1f}s", flush=True)
