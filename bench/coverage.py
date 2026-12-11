#!/usr/bin/env python3
"""P-3: which of McKay's 328 colorings (up to relabeling and color swap) our searches found.

Usage: bench/coverage.py MCKAY_G6 RUNS_JSONL COLORING_FILE [COLORING_FILE ...]
Every file is first checked by the independent verifier; then matched against the list.
RUNS_JSONL (the benchmark's per-seed results) supplies the CPU time for the rate.
"""
import sys, os, json, subprocess, pynauty

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
g6, runs, files = sys.argv[1], sys.argv[2], sys.argv[3:]


def parse_g6(line):
    data = [c - 63 for c in line.strip().encode()]; n = data[0]; bits = []
    for v in data[1:]: bits += [(v >> k) & 1 for k in range(5, -1, -1)]
    a = [[False] * n for _ in range(n)]; k = 0
    for j in range(1, n):
        for i in range(j):
            a[i][j] = a[j][i] = bool(bits[k]); k += 1
    return n, a


def cert(n, a):
    return pynauty.certificate(pynauty.Graph(n, adjacency_dict={i: [j for j in range(n) if j != i and a[i][j]] for i in range(n)}))


def class_key(n, a):  # same key for a coloring and its color swap
    comp = [[i != j and not a[i][j] for j in range(n)] for i in range(n)]
    return min(cert(n, a), cert(n, comp))


index = {}
for k, line in enumerate(l for l in open(g6) if l.strip()):
    n, a = parse_g6(line); index[class_key(n, a)] = k
found, bad, outside = {}, [], []
for f in files:
    if subprocess.run([sys.executable, os.path.join(ROOT, "src", "verify_coloring.py"), "--quiet", f]).returncode != 0:
        bad.append(f); continue
    rows = [l.strip() for l in open(f) if l.strip()]
    n = len(rows); a = [[c == "R" for c in r] for r in rows]
    key = class_key(n, a)
    if key in index: found.setdefault(index[key], []).append(os.path.basename(f))
    else: outside.append(f)
cpu = sum(json.loads(l)["cpu_secs"] for l in open(runs)) if os.path.exists(runs) else 0
print(f"colorings checked: {len(files)}; failed the verifier: {len(bad)}")
print(f"distinct McKay classes found: {len(found)} of {len(index)}: entries {sorted(found)}")
print(f"OUTSIDE McKay's list: {len(outside)} {outside}")
if cpu:
    print(f"benchmark CPU time: {cpu:.1f} s -> {len(found) / (cpu / 3600):.1f} distinct classes per CPU-hour (before repeats set in)")
