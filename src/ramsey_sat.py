"""Check whether K_n has a red/blue edge coloring with no red K_s and no blue K_t.

Usage: python3 ramsey_sat.py s t n [timeout_sec]
SAT  -> such a coloring exists, so R(s,t) > n
UNSAT -> none exists, so R(s,t) <= n
"""
import sys, time, itertools
from pysat.solvers import Cadical153

s, t, n = map(int, sys.argv[1:4])

var = {}
for i, j in itertools.combinations(range(n), 2):
    var[(i, j)] = len(var) + 1  # True = red edge

solver = Cadical153()
for S in itertools.combinations(range(n), s):  # not all red
    solver.add_clause([-var[e] for e in itertools.combinations(S, 2)])
for T in itertools.combinations(range(n), t):  # not all blue
    solver.add_clause([var[e] for e in itertools.combinations(T, 2)])

# Light symmetry breaking: vertex 0 has red edges to a prefix of vertices,
# i.e. the color of edge (0,j) is non-increasing in j.
for j in range(1, n - 1):
    solver.add_clause([var[(0, j)], -var[(0, j + 1)]])

t0 = time.time()
sat = solver.solve()
dt = time.time() - t0
print(f"R({s},{t}) vs n={n}: {'SAT (coloring exists)' if sat else 'UNSAT (no coloring)'}  in {dt:.2f}s")
if sat:
    model = set(l for l in solver.get_model() if l > 0)
    deg = [sum(1 for j in range(n) if j != i and var[tuple(sorted((i, j)))] in model) for i in range(n)]
    print("red degrees:", deg)
