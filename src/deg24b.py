r"""Counting test v2 for red degree 24 in a good coloring of K42.
For A in R(4,5,24): valid S = red neighbours of a blue-group point inside A
(no red K4 inside S, no blue K4 inside A\S); m, M = min and max |S|.
Point a in A: red degree <= 24 and blue degree <= 24 give
  16 - deg_A(a) <= r_a <= 23 - deg_A(a)   (r_a = red lines from a to the 17 blue-group points)
So  L = sum max(0,16-deg_A) <= sum r_a = sum |S_b| <= U = sum min(17, 23-deg_A),
and 17*m <= sum |S_b| <= 17*M.  A is impossible if 17*m > U or 17*M < L."""
import sys, itertools, collections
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

def opt(n, A, sign):  # sign=+1 minimise |S|, -1 maximise |S|
    w = WCNF()
    for T in itertools.combinations(range(n), 4):
        p = list(itertools.combinations(T, 2))
        if all(A[a][b] for a, b in p): w.append([-(t + 1) for t in T])
        elif not any(A[a][b] for a, b in p): w.append([t + 1 for t in T])
    for t in range(n): w.append([-(t + 1)] if sign > 0 else [t + 1], weight=1)
    r = RC2(w); mdl = r.compute(); c = r.cost; r.delete()
    if mdl is None: return None
    return c if sign > 0 else n - c

if __name__ == "__main__":
    step, limit = int(sys.argv[1]), int(sys.argv[2])
    ex = sv = 0; slack_lo = slack_hi = None; edges = collections.Counter(); degs = collections.Counter()
    with open('data/external/r45_24.g6') as fh:
        for idx, line in enumerate(fh):
            if idx % step: continue
            if ex + sv >= limit: break
            n, A = parse_g6(line); d = [sum(r) for r in A]; e = sum(d) // 2
            edges[e] += 1; degs.update(d)
            m = opt(n, A, +1); M = opt(n, A, -1)
            L = sum(max(0, 16 - x) for x in d); U = sum(min(17, 23 - x) for x in d)
            if m is None or 17 * m > U or 17 * M < L: ex += 1
            else:
                sv += 1
                a, b = U - 17 * m, 17 * M - L
                slack_lo = a if slack_lo is None else min(slack_lo, a)
                slack_hi = b if slack_hi is None else min(slack_hi, b)
    print(f"checked {ex+sv}: excluded {ex}, survived {sv}")
    print(f"smallest slack: upper side {slack_lo}, lower side {slack_hi}")
    print("edges in A:", min(edges), "..", max(edges), " degrees in A:", dict(sorted(degs.items())))
