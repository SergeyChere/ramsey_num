"""Baseline for proving R(4,5)=25: subproblem d = vertex 0 has exactly d red lines
(to vertices 1..d). Every coloring of K25 falls into some d in 7..13, so if all
subproblems are UNSAT, R(4,5) <= 25. Plain SAT, no other tricks."""
import sys, time, itertools
from pysat.solvers import Cadical153
n, d = 25, int(sys.argv[1])
x = {}
for i, j in itertools.combinations(range(n), 2): x[(i, j)] = x[(j, i)] = len(x) + 1
s = Cadical153()
for S in itertools.combinations(range(n), 4): s.add_clause([-x[e] for e in itertools.combinations(S, 2)])
for T in itertools.combinations(range(n), 5): s.add_clause([x[e] for e in itertools.combinations(T, 2)])
for w in range(1, n): s.add_clause([x[(0, w)]] if w <= d else [-x[(0, w)]])
t0 = time.time(); r = s.solve()
print(f"d={d:2d}: {'coloring EXISTS' if r else 'impossible (UNSAT)'}  {time.time()-t0:.1f}s", flush=True)
