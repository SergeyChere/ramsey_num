#!/usr/bin/env python3
"""M1/P2 follow-up: all ways to add a point to McKay colorings #41 and #255 with exactly 2 mono K5.

For each of the two colorings (and its color swap) every set S of red neighbours of the new point
with exactly 2 monochromatic K5 is enumerated (SAT, at most 2 relaxed cliques, blocking clauses).
Each 43-point coloring is written to results/m1-p2/min2/ and classified up to relabeling and color
swap (nauty); the classes are compared with the 27 stuck colorings in data/stuck43/.
Usage: bench/p2_min2.py
"""
import sys, os, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from min_ext import parse_g6, masks, cliques, bits, count, plain_formula
from pysat.solvers import Cadical153
import pynauty

OUT = "results/m1-p2/min2"; os.makedirs(OUT, exist_ok=True)


def canon(n, red):
    forms = []
    for col in (True, False):
        g = pynauty.Graph(n, adjacency_dict={i: [j for j in range(n) if j != i and red[i][j] == col] for i in range(n)})
        forms.append(pynauty.certificate(g))
    return min(forms)


def read_matrix(path):
    rows = [l.strip() for l in open(path) if l.strip()]
    return len(rows), [[c == "R" for c in r] for r in rows]


lines = [l for l in open("data/external/r55_42some.g6") if l.strip()]
classes = {}
for idx in (41, 255):
    n, g = parse_g6(lines[idx])
    for swap in (False, True):
        red = [[i != j and (g[i][j] != swap) for j in range(n)] for i in range(n)]
        rm, bm = masks(n, red); rq, bq = cliques(n, rm, 4), cliques(n, bm, 4)
        nv, cnf = plain_formula(n, red, 5, 2)
        s = Cadical153(bootstrap_with=cnf); sols = 0
        while s.solve():
            m = s.get_model(); S = sum(1 << i for i in range(n) if m[i] > 0)
            c = count(S, rq, bq); assert c == 2, c
            big = [[False] * 43 for _ in range(43)]
            for i in range(n):
                for j in range(n):
                    big[i][j] = red[i][j]
                big[i][42] = big[42][i] = bool(S >> i & 1)
            name = f"{OUT}/mckay{idx}{'swap' if swap else ''}_plus_{sols}.txt"
            open(name, "w").write("".join("".join("-" if i == j else ("R" if big[i][j] else "B") for j in range(43)) + "\n" for i in range(43)))
            classes.setdefault(canon(43, big), []).append(os.path.basename(name))
            sols += 1
            s.add_clause([-(i + 1) if S >> i & 1 else (i + 1) for i in range(n)])
        print(f"McKay #{idx}{' color swap' if swap else ''}: {sols} ways to add a point with exactly 2 mono K5", flush=True)
stuck = {}
for f in sorted(glob.glob("data/stuck43/*.txt")):
    n, red = read_matrix(f)
    stuck.setdefault(canon(n, red), []).append(os.path.basename(f))
print(f"distinct 43-point colorings (up to relabeling and color swap): {len(classes)}")
print(f"stuck colorings: {sum(len(v) for v in stuck.values())} in {len(stuck)} classes")
for key, names in classes.items():
    print(f"  class of {names[0]} (+{len(names) - 1} more): {'same as ' + str(len(stuck.get(key, []))) + ' stuck colorings' if key in stuck else 'not among the stuck colorings'}")
print("stuck classes not reached:", [v[0] for k, v in stuck.items() if k not in classes])
