#!/usr/bin/env python3
"""Independent verifier for 2-colorings of complete graphs.

Deliberately shares no code with the rest of the project: its own parsers and a plain
brute-force check over every k-subset of points, so a bug elsewhere cannot hide here.

Input formats (detected per file):
  * matrix: n lines of n characters, '-' on the diagonal, 'R' (red) or 'B' (blue) elsewhere
  * graph6: one graph per line; an edge means red, a non-edge blue (several graphs allowed)

Usage:
  verify_coloring.py FILE [FILE ...] [--red S] [--blue T] [--k K] [--quiet]
    --k K      forbid a monochromatic K_K in both colors (default 5)
    --red S    forbid a red K_S   (overrides --k for red)
    --blue T   forbid a blue K_T  (overrides --k for blue)
Exit code 0 if every coloring is good, 1 if any is bad or malformed.
"""
import sys
import itertools


def parse_matrix(lines):
    rows = [l.strip() for l in lines if l.strip()]
    n = len(rows)
    for i, r in enumerate(rows):
        if len(r) != n:
            raise ValueError(f"row {i} has length {len(r)}, expected {n}")
        if r[i] != '-':
            raise ValueError(f"diagonal at row {i} is {r[i]!r}, expected '-'")
        for j, ch in enumerate(r):
            if j != i and ch not in 'RB':
                raise ValueError(f"bad symbol {ch!r} at ({i},{j})")
            if rows[j][i] != ch:
                raise ValueError(f"not symmetric at ({i},{j})")
    return n, [[rows[i][j] == 'R' for j in range(n)] for i in range(n)]


def parse_graph6(line):
    data = [c - 63 for c in line.strip().encode()]
    if not data or data[0] > 62:
        raise ValueError("only graph6 with n <= 62 is supported")
    n = data[0]
    bits = []
    for v in data[1:]:
        bits.extend((v >> k) & 1 for k in range(5, -1, -1))
    need = n * (n - 1) // 2
    if len(bits) < need:
        raise ValueError("graph6 string too short")
    red = [[False] * n for _ in range(n)]
    k = 0
    for j in range(1, n):
        for i in range(j):
            red[i][j] = red[j][i] = bool(bits[k])
            k += 1
    return n, red


def count_mono(n, red, size, want_red):
    """Plain brute force: every size-subset, every pair inside it."""
    count = 0
    first = None
    for S in itertools.combinations(range(n), size):
        if all(red[a][b] == want_red for a, b in itertools.combinations(S, 2)):
            count += 1
            if first is None:
                first = S
    return count, first


def check(name, n, red, s, t, quiet):
    degs = [sum(red[i][j] for j in range(n) if j != i) for i in range(n)]
    e = sum(degs) // 2
    cr, fr = count_mono(n, red, s, True)
    cb, fb = count_mono(n, red, t, False)
    good = cr == 0 and cb == 0
    if not quiet or not good:
        msg = (f"{name}: n={n} red_lines={e} red_degree={min(degs)}..{max(degs)} "
               f"red_K{s}={cr} blue_K{t}={cb} -> {'GOOD' if good else 'BAD'}")
        if not good:
            msg += f" (first red: {fr}, first blue: {fb})"
        print(msg)
    return good


def main(argv):
    args, files = argv[1:], []
    k, s, t, quiet = 5, None, None, False
    i = 0
    while i < len(args):
        a = args[i]
        if a == '--k': k = int(args[i + 1]); i += 2
        elif a == '--red': s = int(args[i + 1]); i += 2
        elif a == '--blue': t = int(args[i + 1]); i += 2
        elif a == '--quiet': quiet = True; i += 1
        else: files.append(a); i += 1
    s = s or k
    t = t or k
    if not files:
        print(__doc__)
        return 2
    all_good = True
    for f in files:
        lines = open(f).read().splitlines()
        nonempty = [l for l in lines if l.strip()]
        try:
            if nonempty and set(nonempty[0].strip()) <= set('-RB'):
                n, red = parse_matrix(nonempty)
                all_good &= check(f, n, red, s, t, quiet)
            else:
                for idx, l in enumerate(nonempty):
                    n, red = parse_graph6(l)
                    all_good &= check(f"{f}#{idx}", n, red, s, t, quiet)
        except ValueError as ex:
            print(f"{f}: MALFORMED ({ex})")
            all_good = False
    return 0 if all_good else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
