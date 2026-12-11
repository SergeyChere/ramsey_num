#!/usr/bin/env python3
"""M4: which degrees can a good 2-coloring of K_n (no mono K5) have, by the counting identity alone?

For a point v of red degree d, let a(v) = red lines among its red neighbours and b(v) = red lines among
its blue neighbours (m = n - 1 - d points). Counting red triangles gives the identity
    sum_v [ b(v) - a(v) - d(v) (n/2 - d(v)) ] = 0                       (McKay-Radziszowski 1997, m = 2)
The red neighbourhood is a (4,5)-good coloring, so e(4,5,d) <= a <= E(4,5,d); the blue neighbourhood is
(5,4)-good, so C(m,2) - E(4,5,m) <= b <= C(m,2) - e(4,5,m). e, E: Angeltveit-McKay, arXiv 2409.15709,
Table 1. A degree distribution is possible only if 0 lies between the smallest and largest sum.
Usage: excess_lp.py N            prints, for each degree d, whether some distribution with a point of
                                 degree d passes this test, and the extreme values per degree
"""
import sys
from fractions import Fraction
from math import comb
e45 = [0, 0, 0, 0, 0, 1, 2, 3, 4, 6, 8, 10, 12, 17, 22, 27, 32, 41, 50, 57, 68, 77, 88, 101, 116]
E45 = [0, 0, 1, 3, 5, 8, 12, 16, 21, 27, 33, 40, 48, 53, 60, 66, 72, 79, 85, 92, 100, 107, 114, 122, 132]


def bounds(n, d):
    m = n - 1 - d
    if not (0 <= d <= 24 and 0 <= m <= 24):
        return None
    c = Fraction(d) * (Fraction(n, 2) - d)
    lo = comb(m, 2) - E45[m] - E45[d] - c
    hi = comb(m, 2) - e45[m] - e45[d] - c
    return lo, hi


def feasible_with(n, d0):
    """is there a degree multiset with at least one point of degree d0 passing the test?
    exact search over counts with pruning by interval arithmetic (only the extreme sums matter)"""
    degs = [d for d in range(n) if bounds(n, d)]
    B = {d: bounds(n, d) for d in degs}
    # with the extremes only, a multiset passes iff sum lo <= 0 <= sum hi; parity: sum of degrees even
    best = None
    def rec(i, left, slo, shi, sdeg, used):
        nonlocal best
        if best: return
        if i == len(degs):
            if left == 0 and slo <= 0 <= shi and sdeg % 2 == 0 and used.get(d0, 0) >= 1:
                best = dict(used)
            return
        d = degs[i]; lo, hi = B[d]
        # remaining degrees can push the sums at most this far
        rest = degs[i + 1:]
        for k in range(left, -1, -1):
            if d == d0 and k == 0: continue
            nlo, nhi = slo + k * lo, shi + k * hi
            r = left - k
            if r and rest:
                if nlo + r * min(B[x][0] for x in rest) > 0: continue
                if nhi + r * max(B[x][1] for x in rest) < 0: continue
            elif r and not rest:
                continue
            used[d] = k; rec(i + 1, r, nlo, nhi, sdeg + k * d, used); used.pop(d)
            if best: return
    rec(0, n, Fraction(0), Fraction(0), 0, {})
    return best


n = int(sys.argv[1])
print(f"n = {n}: degree d -> range of b - a - d(n/2 - d) for one point; can a point have this degree?")
for d in range(n):
    b = bounds(n, d)
    if not b:
        continue
    w = feasible_with(n, d)
    print(f"  d={d:2d}: [{float(b[0]):7.1f}, {float(b[1]):7.1f}]  {'possible, e.g. ' + str(w) if w else 'EXCLUDED by the identity'}")
