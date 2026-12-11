#!/usr/bin/env python3
"""Describe the mono K5 left in saved search states: colors, points, overlaps, symmetry, classes.
Usage: bench/analyze_states.py RESULTS_DIR  (expects RESULTS_DIR/seedS.json and RESULTS_DIR/best/seedS.txt)"""
import sys, os, json, glob, collections, itertools, pynauty
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from analyze_stuck import load, mono5
d = sys.argv[1]
def cert(n, red): return pynauty.certificate(pynauty.Graph(n, adjacency_dict={i: [j for j in range(n) if j != i and red[i][j]] for i in range(n)}))
classes = collections.defaultdict(list)
for f in sorted(glob.glob(f"{d}/best/seed*.txt"), key=lambda x: int(x.split("seed")[-1][:-4])):
    seed = int(f.split("seed")[-1][:-4]); info = json.load(open(f"{d}/seed{seed}.json"))
    n, red = load(f); K = mono5(n, red)
    if not K: continue
    P = sorted({v for _, k in K for v in k})
    cols = collections.Counter('R' if c else 'B' for c, _ in K)
    inter = collections.Counter(len(set(a[1]) & set(b[1])) for a, b in itertools.combinations(K, 2))
    core = set(K[0][1]).intersection(*[set(k) for _, k in K])
    blue = [[i != j and not red[i][j] for j in range(n)] for i in range(n)]
    g = pynauty.Graph(n, adjacency_dict={i: [j for j in range(n) if j != i and red[i][j]] for i in range(n)})
    _, s1, s2, _, _ = pynauty.autgrp(g)
    key = min(cert(n, red), cert(n, blue)); classes[key].append(seed)
    deg = [sum(red[v][w] for w in range(n) if w != v) for v in range(n)]
    print(f"seed {seed:2d} (start circulant #{info['start_choice']}): {len(K)} mono K5 {dict(cols)}, problem points {len(P)}, "
          f"points in all of them {len(core)}, pairwise overlaps {dict(sorted(inter.items()))}, symmetries {int(round(s1 * 10 ** s2))}, "
          f"new point 41 in {sum(41 in k for _, k in K)} of them, red degrees {min(deg)}..{max(deg)}")
print("distinct states up to relabeling and color swap:", len(classes), "sizes", sorted((len(v) for v in classes.values()), reverse=True))
