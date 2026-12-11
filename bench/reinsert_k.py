#!/usr/bin/env python3
"""Exact re-insertion of a SET Q of points: lines with at least one end in Q are free, the rest fixed;
SAT asks for no mono K5 touching Q (mono K5 avoiding Q stay). Tries all sets of size K among the
problem points of each state. Usage: bench/reinsert_k.py K STATE_FILE [STATE_FILE ...]"""
import sys, os, itertools, time
from pysat.solvers import Cadical153
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from analyze_stuck import load, mono5

def cliques(pts, nbm, size):
    """All cliques of the given size (0..4) among pts in the graph nbm (bitmasks)."""
    if size == 0: return [()]
    out = []
    def rec(cl, cand):
        if len(cl) == size: out.append(tuple(cl)); return
        while cand:
            v = (cand & -cand).bit_length() - 1; cand &= cand - 1
            rec(cl + [v], cand & nbm[v])
    rec([], sum(1 << p for p in pts))
    return out

def reinsert_set(n, red, Q):
    Q = sorted(Q); O = [w for w in range(n) if w not in Q]; Omask = sum(1 << w for w in O)
    nbm = [[0] * n, [0] * n]   # [blue, red] masks restricted to O
    for i in O:
        for j in O:
            if i != j: nbm[1 if red[i][j] else 0][i] |= 1 << j
    var = {}
    def v(i, j):
        e = (min(i, j), max(i, j))
        if e not in var: var[e] = len(var) + 1
        return var[e]
    s = Cadical153()
    for r in range(1, min(5, len(Q)) + 1):
        for Qs in itertools.combinations(Q, r):
            for col in (0, 1):
                for T in cliques(O, nbm[col], 5 - r):
                    lits = [v(a, b) for a, b in itertools.combinations(Qs, 2)] + [v(a, t) for a in Qs for t in T]
                    s.add_clause([-l for l in lits] if col == 1 else lits)   # not all red / not all blue
    ok = s.solve()
    model = set(l for l in s.get_model() if l > 0) if ok else None
    s.delete()
    if not ok: return None
    return {e: (k in model) for e, k in var.items()}

K = int(sys.argv[1])
for f in sys.argv[2:]:
    n, red = load(f); M = mono5(n, red); P = sorted({v for _, k in M for v in k})
    t0 = time.time(); hits = []
    for Q in itertools.combinations(P, K):
        new = reinsert_set(n, red, Q)
        if new is not None:
            hits.append((sum(any(q in k for q in Q) for _, k in M), Q))
    hits.sort(reverse=True)
    best = hits[0] if hits else None
    print(f"{os.path.basename(f)}: {len(M)} mono K5, {len(P)} problem points; sets of {K} tried {len(list(itertools.combinations(P, K)))}, "
          f"re-insertable {len(hits)}; best kills {best[0] if best else 0} {best[1] if best else ''} ({time.time() - t0:.1f} s)")
