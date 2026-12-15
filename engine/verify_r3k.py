#!/usr/bin/env python3
"""Independent checks of Ramsey (3,k)-graphs, with no code shared with engine/r3k.c and no nauty.

  verify_r3k.py check FILE.g6 K N [--sample M] [--seed S]
      decodes graph6 itself and checks by brute force that every graph (or a random sample of M)
      has order N, no triangle and no independent set of size K.
  verify_r3k.py count K N
      counts the isomorphism classes of R(3,K,N) by brute force: all labelled graphs on N vertices,
      canonical form = the smallest adjacency string over all N! orderings. Practical for N <= 6.
"""
import argparse
import itertools
import random
import sys


def decode_g6(line):
    s = line.strip()
    if s.startswith('>>graph6<<'):
        s = s[10:]
    data = [ord(c) - 63 for c in s]
    if data[0] == 63:
        n = (data[1] << 12) | (data[2] << 6) | data[3]
        data = data[4:]
    else:
        n = data[0]
        data = data[1:]
    bits = [(x >> b) & 1 for x in data for b in range(5, -1, -1)]
    adj = [[False] * n for _ in range(n)]
    k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]:
                adj[i][j] = adj[j][i] = True
            k += 1
    return n, adj


def violation(n, adj, K):
    for a, b, c in itertools.combinations(range(n), 3):
        if adj[a][b] and adj[b][c] and adj[a][c]:
            return 'triangle %s' % ((a, b, c),)
    for S in itertools.combinations(range(n), K):
        if all(not adj[x][y] for x, y in itertools.combinations(S, 2)):
            return 'independent %d-set %s' % (K, S)
    return None


def cmd_check(a):
    lines = [l for l in open(a.file) if l.strip()]
    idx = list(range(len(lines)))
    if a.sample and a.sample < len(idx):
        idx = sorted(random.Random(a.seed).sample(idx, a.sample))
    bad = 0
    edges = {}
    for i in idx:
        n, adj = decode_g6(lines[i])
        e = sum(adj[x][y] for x, y in itertools.combinations(range(n), 2))
        edges[e] = edges.get(e, 0) + 1
        why = 'order %d' % n if n != a.n else violation(n, adj, a.k)
        if why:
            bad += 1
            print('BAD line %d: %s' % (i + 1, why))
    print('checked %d of %d graphs: %d bad; edges %s' % (len(idx), len(lines), bad,
          ' '.join('%d:%d' % kv for kv in sorted(edges.items()))))
    return 1 if bad else 0


def cmd_count(a):
    n, K = a.n, a.k
    pairs = list(itertools.combinations(range(n), 2))
    perms = list(itertools.permutations(range(n)))
    classes = set()
    for mask in range(1 << len(pairs)):
        adj = [[False] * n for _ in range(n)]
        for t, (x, y) in enumerate(pairs):
            if mask >> t & 1:
                adj[x][y] = adj[y][x] = True
        if violation(n, adj, K):
            continue
        best = min(tuple(adj[p[x]][p[y]] for x, y in pairs) for p in perms)
        classes.add(best)
    print('R(3,%d,%d) = %d (brute force)' % (K, n, len(classes)))
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('check')
    c.add_argument('file')
    c.add_argument('k', type=int)
    c.add_argument('n', type=int)
    c.add_argument('--sample', type=int, default=0)
    c.add_argument('--seed', type=int, default=1)
    d = sub.add_parser('count')
    d.add_argument('k', type=int)
    d.add_argument('n', type=int)
    a = ap.parse_args()
    sys.exit(cmd_check(a) if a.cmd == 'check' else cmd_count(a))


if __name__ == '__main__':
    main()
