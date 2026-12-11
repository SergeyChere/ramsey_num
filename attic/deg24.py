"""Rule out red degree 24 in a good 2-coloring of K42 (no mono K5).
For each A in R(4,5,24): m = min |S| over S ⊆ A with no red K4 inside S and no blue K4 inside A\S.
The 17 blue neighbours of v each need such an S, and the red lines from A to them total at most
sum_a (23 - deg_A(a)) = 552 - 2 e(A).  If 17*m > 552 - 2e(A), A is impossible."""
import sys, itertools
from pysat.formula import WCNF
from pysat.examples.rc2 import RC2

def parse_g6(line):
    data = [c - 63 for c in line.strip().encode()]; n = data[0]; bits = []
    for v in data[1:]: bits += [(v >> k) & 1 for k in range(5, -1, -1)]
    adj = [[False] * n for _ in range(n)]; k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]: adj[i][j] = adj[j][i] = True
            k += 1
    return n, adj

start, step, limit = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
excluded = survived = 0; worst = None
with open('dl/r45_24.g6') as fh:
    for idx, line in enumerate(fh):
        if idx < start or (idx - start) % step: continue
        if survived + excluded >= limit: break
        n, A = parse_g6(line)
        e = sum(A[i][j] for i in range(n) for j in range(i + 1, n))
        w = WCNF()
        for T in itertools.combinations(range(n), 4):
            pairs = list(itertools.combinations(T, 2))
            if all(A[a][b] for a, b in pairs): w.append([-(t + 1) for t in T])      # red K4 not inside S
            elif not any(A[a][b] for a, b in pairs): w.append([t + 1 for t in T])   # blue K4 must be hit by S
        for t in range(n): w.append([-(t + 1)], weight=1)
        r = RC2(w); model = r.compute()
        m = r.cost if model is not None else None
        r.delete()
        cap = 552 - 2 * e
        if m is None or 17 * m > cap: excluded += 1
        else:
            survived += 1
            if worst is None or cap - 17 * m > worst[0]: worst = (cap - 17 * m, idx, e, m)
print(f"checked {excluded + survived}: excluded {excluded}, survived {survived}; most slack survivor: {worst}")
