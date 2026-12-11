#!/usr/bin/env python3
"""M2/E1: remove each problem point from every stuck 43-point coloring (exactly 2 mono K5) and save the
42-point colorings; core points (in both K5) and apex points (in one) are labelled in the file name.
Usage: bench/e1_neighbors.py OUTDIR"""
import sys, os, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from analyze_stuck import load, mono5
out = sys.argv[1]; os.makedirs(out, exist_ok=True); counts = {"core": 0, "apex": 0}
for f in sorted(glob.glob("data/stuck43/*.txt")):
    n, red = load(f); K = mono5(n, red)
    A, B = set(K[0][1]), set(K[1][1])
    for x in sorted(A | B):
        kind = "core" if (x in A and x in B) else "apex"
        keep = [w for w in range(n) if w != x]
        name = f"{os.path.basename(f)[:-4]}_minus{x}_{kind}.txt"
        open(os.path.join(out, name), "w").write("".join("".join("-" if i == j else ("R" if red[i][j] else "B") for j in keep) + "\n" for i in keep))
        counts[kind] += 1
print("written:", counts)
