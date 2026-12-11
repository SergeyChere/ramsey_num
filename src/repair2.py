import sys, itertools, time, random
from pysat.solvers import Cadical153
from analyze_stuck import load, mono5
f = sys.argv[1]; extra = int(sys.argv[2]); random.seed(int(sys.argv[3]) if len(sys.argv) > 3 else 0)
n, red = load(f); assert n == 43, n
K = mono5(n, red); P = {v for _, k in K for v in k}
P |= set(random.sample([v for v in range(n) if v not in P], extra))
var = {}
for i, j in itertools.combinations(range(n), 2):
    if i in P or j in P: var[(i, j)] = len(var) + 1
s = Cadical153()
for S in itertools.combinations(range(n), 5):
    if not P & set(S): continue
    lr, lb, fr, fb = [], [], True, True
    for e in itertools.combinations(S, 2):
        if e in var: lr.append(-var[e]); lb.append(var[e])
        elif red[e[0]][e[1]]: fb = False
        else: fr = False
    if fr: s.add_clause(lr)
    if fb: s.add_clause(lb)
t0 = time.time(); ok = s.solve()
print(f"{f.split('/')[-1]}: {len(K)} mono K5, {len(P)} free points, {len(var)} free lines -> {'REPAIRED' if ok else 'cannot be repaired'} ({time.time()-t0:.1f}s)", flush=True)
