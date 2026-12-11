#!/usr/bin/env python3
"""For a 43-point state with 2 mono K5: (a) check the K6-minus-an-edge structure; (b) exact repair
around the problem points where ONE chosen mono K5 may stay, every other mono K5 touching them must go.
SAT -> a coloring with at most 1 mono K5 (checked independently afterwards)."""
import sys, os, itertools, glob
from pysat.solvers import Cadical153
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from analyze_stuck import load, mono5
found = 0
for f in sorted(glob.glob("data/stuck43/*.txt")):
    n, red = load(f); K = mono5(n, red); assert len(K) == 2
    (c1, A), (c2, B) = K; common = set(A) & set(B); x = (set(A) - common).pop(); y = (set(B) - common).pop()
    structure = (c1 == c2 and len(common) == 4 and red[x][y] != c1)   # the missing line xy has the other color
    P = set(A) | set(B)
    results = []
    for keep in (A, B):
        free = {}
        for i, j in itertools.combinations(range(n), 2):
            if i in P or j in P: free[(i, j)] = len(free) + 1
        s = Cadical153()
        for S in itertools.combinations(range(n), 5):
            if not P.intersection(S) or S == tuple(keep): continue
            lr, lb, fr, fb = [], [], True, True
            for e in itertools.combinations(S, 2):
                if e in free: lr.append(-free[e]); lb.append(free[e])
                elif red[e[0]][e[1]]: fb = False
                else: fr = False
            if fr: s.add_clause(lr)
            if fb: s.add_clause(lb)
        ok = s.solve()
        if ok:
            m = set(l for l in s.get_model() if l > 0); r2 = [row[:] for row in red]
            for (i, j), v in free.items(): r2[i][j] = r2[j][i] = v in m
            left = len(mono5(n, r2)); results.append(left)
            out = f"results/keep-one/{os.path.basename(f)[:-4]}_keep{'AB'[keep is B]}.txt"
            os.makedirs("results/keep-one", exist_ok=True)
            open(out, "w").write("".join("".join("-" if i == j else ("R" if r2[i][j] else "B") for j in range(n)) + "\n" for i in range(n)))
            found += 1
        else: results.append(None)
        s.delete()
    print(f"{os.path.basename(f)}: K6-minus-edge structure: {structure}; keep first K5 -> {results[0]}, keep second -> {results[1]}")
print("states where one K5 can be kept and the other removed:", found)
