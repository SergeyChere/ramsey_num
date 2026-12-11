"""Can a good 2-coloring of K_42 (no mono K5) be extended by one new point?

Variable x_w = True means the line (w, new point) is red.
A new red K5 appears iff the new point's red neighbours contain a red K4,
a new blue K5 iff its blue neighbours contain a blue K4. Old lines stay as they are.
Exact SAT check, plus MaxSAT: the fewest mono K5 any choice of new lines can leave.
Usage: python3 extend_check.py coloring.txt
"""
import sys, itertools
from pysat.solvers import Cadical153
from pysat.formula import WCNF
from pysat.examples.rc2 import RC2

M = [l.strip() for l in open(sys.argv[1])]
n = len(M)
red = [[M[i][j] == 'R' for j in range(n)] for i in range(n)]

red4, blue4 = [], []
for S in itertools.combinations(range(n), 4):
    cols = {red[a][b] for a, b in itertools.combinations(S, 2)}
    if cols == {True}: red4.append(S)
    elif cols == {False}: blue4.append(S)
print(f"{n} points: {len(red4)} red 4-groups, {len(blue4)} blue 4-groups")

var = lambda w: w + 1
s = Cadical153()
for S in red4: s.add_clause([-var(w) for w in S])   # not all four red to the new point
for S in blue4: s.add_clause([var(w) for w in S])   # not all four blue to the new point
ok = s.solve()
print("EXACT: a good extension to", n + 1, "points", "EXISTS" if ok else "does NOT exist")

w = WCNF()
for S in red4: w.append([-var(x) for x in S], weight=1)
for S in blue4: w.append([var(x) for x in S], weight=1)
rc2 = RC2(w)
model = rc2.compute()
nr = sum(1 for x in model if x > 0 and x <= n)
print(f"MaxSAT: best possible new point leaves {rc2.cost} mono K5 (with {nr} red / {n - nr} blue new lines)")
