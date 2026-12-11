"""Degrees of McKay's Ramsey(5,5,42) graphs, and whether our found colorings are among them.
Usage: python3 check_mckay.py r55_42some.g6 g42_*.txt good42.txt
The file holds 328 graphs; their complements are the other 328 (656 total)."""
import sys, glob, collections
import pynauty

def parse_g6(line):
    data = [c - 63 for c in line.strip().encode()]
    n = data[0]; bits = []
    for v in data[1:]:
        bits += [(v >> k) & 1 for k in range(5, -1, -1)]
    adj = [[False] * n for _ in range(n)]
    k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]: adj[i][j] = adj[j][i] = True
            k += 1
    return n, adj

def cert(n, adj):
    g = pynauty.Graph(n, adjacency_dict={i: [j for j in range(n) if j != i and adj[i][j]] for i in range(n)})
    return pynauty.certificate(g)

graphs = []
for line in open(sys.argv[1]):
    if line.strip():
        n, a = parse_g6(line)
        graphs.append(a)
        graphs.append([[i != j and not a[i][j] for j in range(n)] for i in range(n)])  # complement
print("graphs (with complements):", len(graphs))

ranges = collections.Counter(); alldeg = collections.Counter()
for a in graphs:
    deg = [sum(r) for r in a]
    ranges[(min(deg), max(deg))] += 1
    alldeg.update(deg)
print("degree window (min, max) -> how many graphs:", dict(sorted(ranges.items())))
print("all degrees over all graphs:", dict(sorted(alldeg.items())))

known = {cert(42, a) for a in graphs}
for f in sorted(set(sum((glob.glob(p) for p in sys.argv[2:]), []))):
    M = [l.strip() for l in open(f)]
    if len(M) != 42: continue
    red = [[M[i][j] == 'R' for j in range(42)] for i in range(42)]
    print(f"{f}: {'in McKay list' if cert(42, red) in known else 'NOT in McKay list (new?)'}")
