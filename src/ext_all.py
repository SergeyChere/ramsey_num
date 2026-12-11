#!/usr/bin/env python3
"""T-3: can any of McKay's 656 good 42-point colorings be extended by one point?

For each coloring (each graph of the file and its color swap): the new point's lines are
variables x_w (red = True). A red K5 appears iff a red K4 lies inside its red neighbours,
a blue K5 iff a blue K4 lies inside its blue neighbours. Old lines stay fixed. Exact SAT.
Usage: src/ext_all.py MCKAY_G6
"""
import sys, time
from pysat.solvers import Cadical153


def parse_g6(line):
    data = [c - 63 for c in line.strip().encode()]; n = data[0]; bits = []
    for v in data[1:]: bits += [(v >> k) & 1 for k in range(5, -1, -1)]
    a = [[False] * n for _ in range(n)]; k = 0
    for j in range(1, n):
        for i in range(j):
            a[i][j] = a[j][i] = bool(bits[k]); k += 1
    return n, a


def k4s(n, nbm):
    """All 4-cliques of the graph given by neighbour bitmasks."""
    out = []
    for a in range(n):
        ma = nbm[a] >> (a + 1) << (a + 1)
        while ma:
            b = (ma & -ma).bit_length() - 1; ma &= ma - 1
            mb = ma & nbm[b]
            while mb:
                c = (mb & -mb).bit_length() - 1; mb &= mb - 1
                mc = mb & nbm[c]
                while mc:
                    d = (mc & -mc).bit_length() - 1; mc &= mc - 1
                    out.append((a, b, c, d))
    return out


t0 = time.time(); results = []
for line in (l for l in open(sys.argv[1]) if l.strip()):
    n, g = parse_g6(line)
    for swapped in (False, True):
        red = [[(i != j) and (g[i][j] != swapped) for j in range(n)] for i in range(n)]
        rm = [sum(1 << j for j in range(n) if red[i][j]) for i in range(n)]
        bm = [sum(1 << j for j in range(n) if j != i and not red[i][j]) for i in range(n)]
        s = Cadical153()
        for T in k4s(n, rm): s.add_clause([-(w + 1) for w in T])   # not all red to the new point
        for T in k4s(n, bm): s.add_clause([w + 1 for w in T])      # not all blue to the new point
        results.append(s.solve()); s.delete()
dt = time.time() - t0
print(f"colorings checked: {len(results)}; extendable by one more point: {sum(results)}; total {dt:.1f} s, {dt / len(results):.2f} s each")
