"""Exact gluing for red degree 24 at n=42: v + A (fixed, from R(4,5,24)) + 17 free points.
SAT: is there a good coloring (no mono K5) with v red to A, blue to B?"""
import sys, itertools, time
from pysat.solvers import Cadical153
def parse_g6(line):
    data = [c - 63 for c in line.strip().encode()]; n = data[0]; bits = []
    for v in data[1:]: bits += [(v >> k) & 1 for k in range(5, -1, -1)]
    adj = [[False] * n for _ in range(n)]; k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]: adj[i][j] = adj[j][i] = True
            k += 1
    return n, adj

idxs = [int(x) for x in sys.argv[1:]]
lines = {}
with open('dl/r45_24.g6') as fh:
    for i, l in enumerate(fh):
        if i in idxs: lines[i] = l
        if len(lines) == len(idxs): break
for i in idxs:
    _, A = parse_g6(lines[i]); n = 42; v = 0
    Aidx = list(range(1, 25)); Bidx = list(range(25, 42))
    fixed = {}
    for a in Aidx: fixed[(v, a)] = True
    for b in Bidx: fixed[(v, b)] = False
    for x, y in itertools.combinations(range(24), 2): fixed[(x + 1, y + 1)] = A[x][y]
    var = {}
    for e in itertools.combinations(range(n), 2):
        if e not in fixed: var[e] = len(var) + 1
    s = Cadical153()
    for S in itertools.combinations(range(n), 5):
        lr, lb, fr, fb = [], [], True, True
        for e in itertools.combinations(S, 2):
            if e in var: lr.append(-var[e]); lb.append(var[e])
            elif fixed[e]: fb = False
            else: fr = False
        if fr and lr: s.add_clause(lr)
        if fb and lb: s.add_clause(lb)
    t0 = time.time(); ok = s.solve()
    print(f"A #{i}: {len(var)} free lines -> {'GOOD coloring exists' if ok else 'impossible'} ({time.time()-t0:.1f}s)", flush=True)
