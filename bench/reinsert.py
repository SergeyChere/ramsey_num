#!/usr/bin/env python3
"""Exact re-insertion of one point: keep all lines between the other points, recolor the
point's own lines by SAT so that no mono K5 passes through it. Mono K5 avoiding the point stay;
none through it can appear, so the count drops by the number of mono K5 containing it.
Usage: bench/reinsert.py STATE_FILE [STATE_FILE ...]  -> per state: which problem points can be re-inserted,
and the result of applying re-insertions greedily until none helps."""
import sys, os
from pysat.solvers import Cadical153
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from analyze_stuck import load, mono5

def k4s(pts, nbm):
    out = []
    for a in pts:
        ma = nbm[a] & ~((2 << a) - 1)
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

def reinsert(n, red, x):
    """Return new colors for x's lines (dict w -> bool red) or None if impossible."""
    others = [w for w in range(n) if w != x]; mask = sum(1 << w for w in others)
    rm = [0] * n; bm = [0] * n
    for i in others:
        for j in others:
            if i != j:
                if red[i][j]: rm[i] |= 1 << j
                else: bm[i] |= 1 << j
    for i in others: rm[i] &= mask; bm[i] &= mask
    s = Cadical153(); var = {w: k + 1 for k, w in enumerate(others)}
    for T in k4s(others, rm): s.add_clause([-var[w] for w in T])
    for T in k4s(others, bm): s.add_clause([var[w] for w in T])
    if not s.solve(): s.delete(); return None
    m = set(l for l in s.get_model() if l > 0); s.delete()
    return {w: (var[w] in m) for w in others}

for f in sys.argv[1:]:
    n, red = load(f); K = mono5(n, red); start = len(K)
    P = sorted({v for _, k in K for v in k})
    ok = [x for x in P if reinsert(n, red, x) is not None]
    gain = {x: sum(x in k for _, k in K) for x in ok}
    # greedy: repeatedly re-insert the point that kills the most mono K5
    steps = 0
    while True:
        K = mono5(n, red)
        if not K: break
        P = sorted({v for _, k in K for v in k}, key=lambda x: -sum(x in k for _, k in K))
        done = False
        for x in P:
            new = reinsert(n, red, x)
            if new is not None:
                for w, c in new.items(): red[x][w] = red[w][x] = c
                steps += 1; done = True; break
        if not done: break
    left = len(mono5(n, red))
    tag = "SOLVED" if left == 0 else f"stuck at {left}"
    print(f"{os.path.basename(f)}: {start} mono K5; re-insertable problem points {len(ok)} of {len(set(v for _, k in mono5(*load(f)) for v in k))} "
          f"(kill {sorted(gain.values(), reverse=True)[:6]}); greedy re-insertion: {steps} moves -> {tag}")
    if left == 0:
        out = f.replace(".txt", "_reinserted.txt")
        open(out, "w").write("".join("".join("-" if i == j else ("R" if red[i][j] else "B") for j in range(n)) + "\n" for i in range(n)))
