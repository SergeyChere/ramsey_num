#!/usr/bin/env python3
"""Exact search for 2-colorings of K_n with no monochromatic K_k that are invariant under a given
permutation sigma of the points (an automorphism of the coloring).

sigma is given by its cycle type: CYCLES like "1x1,7x6" = one fixed point and six 7-cycles.
Points are numbered cycle by cycle; sigma moves each point to the next one in its cycle.
One SAT variable per orbit of lines under sigma (true = red). One clause pair per distinct set of
orbits met by a k-set: "not all red" and "not all blue". The orbit of line (0,1) is fixed to red:
swapping the colors of a solution gives a solution, so this loses nothing.

Usage:
  sym_sat.py N K CYCLES [--degree LO HI] [--break] [--proof FILE] [--count] [--out FILE] [--dimacs FILE]
      solve; SAT answers are checked by brute force and saved to results/sym/ (or FILE); with --proof an
      UNSAT answer leaves a DRAT proof in FILE and the formula in FILE.cnf; --count enumerates all
      solutions and prints how many distinct colorings (up to relabeling and color swap) they give;
      --dimacs only writes the formula to FILE (for an external solver) and stops
  --degree LO HI   every point has between LO and HI red lines. For K = 5 this is a theorem:
                   the red and the blue neighborhood of a point are (4,5)-good, so each has at most
                   R(4,5) - 1 = 24 points; for N points LO = N - 25, HI = 24.
  --break          symmetry breaking, only for CYCLES of the form "1x1,PxM" or "PxM", P prime:
                   (a) the fixed point's line orbits are sorted, red ones first (permuting cycles);
                   (b) for every cycle j >= 2 the P colors between cycle 1 and cycle j, read by
                       difference, are lexicographically largest among their P rotations
                       (rotating cycle j);
                   (c) the colors inside cycle 1, read by difference class, are lexicographically
                       largest among their images under x -> a*x, a = 1..P-1 (same map on all cycles);
                   (d) cycles 2..M with the same fixed-point color are sorted by their inner colors,
                       lexicographically non-increasing (permuting those cycles).
                   Any solution can be moved into this form, so a solution exists with --break iff
                   it exists without it; tests/controls.py checks this on small cases by comparing
                   the isomorphism classes found with and without --break.
  sym_sat.py N K CYCLES --check-matrix M  encoder check: M (rows of R/B/-) must be invariant under
                                         sigma and satisfy every clause (after a color swap if
                                         line (0,1) is blue); prints MODEL-OK or MODEL-FAIL
"""
import sys, os, itertools, time


def make_sigma(n, cycles):
    lens = []
    for part in cycles.split(","):
        length, count = map(int, part.split("x"))
        lens += [length] * count
    if sum(lens) != n:
        raise SystemExit(f"cycle type covers {sum(lens)} points, expected {n}")
    sigma, p = [0] * n, 0
    for L in lens:
        for t in range(L):
            sigma[p + t] = p + (t + 1) % L
        p += L
    return sigma


def line_orbits(n, sigma):
    orb, nxt = {}, 0
    for a, b in itertools.combinations(range(n), 2):
        if (a, b) in orb:
            continue
        nxt += 1
        x, y = a, b
        while (min(x, y), max(x, y)) not in orb:
            orb[(min(x, y), max(x, y))] = nxt
            x, y = sigma[x], sigma[y]
    return orb, nxt


def lex_geq(X, Y, top):
    """CNF for X >= Y lexicographically (lists of literals, same length). Returns (clauses, top)."""
    cl = []
    eq = None                                   # "X and Y agree on the prefix so far"; None = true
    for i, (x, y) in enumerate(zip(X, Y)):
        pre = [] if eq is None else [-eq]
        cl.append(pre + [x, -y])                # prefix equal -> x >= y
        if i == len(X) - 1:
            break
        top += 1; nxt = top
        cl.append(pre + [-x, -y, nxt])          # prefix equal and x = y = 1 -> still equal
        cl.append(pre + [x, y, nxt])            # prefix equal and x = y = 0 -> still equal
        eq = nxt
    return cl, top


def lin(orb, a, b):
    return orb[(min(a, b), max(a, b))]


def encode(n, k, cycles, degree=None, brk=False):
    sigma = make_sigma(n, cycles)
    orb, nvars = line_orbits(n, sigma)
    seen, cnf = set(), []
    for S in itertools.combinations(range(n), k):
        vs = tuple(sorted({orb[e] for e in itertools.combinations(S, 2)}))
        if vs not in seen:
            seen.add(vs)
            cnf.append([-v for v in vs])
            cnf.append(list(vs))
    cnf.append([orb[(0, 1)]])
    top = nvars
    if degree:
        from pysat.card import CardEnc, EncType
        lo, hi = degree
        done = set()
        for x in range(n):
            rep = min(_orbit_of_point(x, sigma))
            if rep in done:
                continue
            done.add(rep)
            lits, used = [], set()
            for y in range(n):
                if y == x:
                    continue
                v = lin(orb, x, y)
                if v in used:                    # a second line of the same orbit: a copy equal to v
                    top += 1; cnf += [[-top, v], [top, -v]]; v = top
                used.add(v); lits.append(v)
            for bound, enc in ((hi, CardEnc.atmost), (lo, CardEnc.atleast)):
                if (enc is CardEnc.atmost and bound >= len(lits)) or (enc is CardEnc.atleast and bound <= 0):
                    continue
                e = enc(lits=lits, bound=bound, top_id=top, encoding=EncType.seqcounter)
                cnf += e.clauses; top = max(top, e.nv)
    if brk:
        parts = cycles.split(",")
        fixed = parts[0] == "1x1"
        if fixed:
            parts = parts[1:]
        if len(parts) != 1:
            raise SystemExit("--break needs CYCLES of the form 1x1,PxM or PxM")
        P, M = map(int, parts[0].split("x"))
        if P < 2 or any(P % q == 0 for q in range(2, P)):
            raise SystemExit("--break needs a prime cycle length")
        start = [int(fixed) + P * j for j in range(M)]        # first point of each cycle
        if fixed:                                              # (a) red first
            f = [lin(orb, 0, start[j]) for j in range(M)]
            for j in range(M - 1):
                cnf.append([f[j], -f[j + 1]])
        for j in range(1, M):                                  # (b) rotations of cycle j
            X = [lin(orb, start[0], start[j] + d) for d in range(P)]
            for r in range(1, P):
                Y = X[-r:] + X[:-r]
                c, top = lex_geq(X, Y, top); cnf += c
        if P >= 2 and not os.environ.get("SYM_NO_D"):          # (d) cycles 2..M sorted by inner colors (SYM_NO_D=1 turns it off, for tests)
            inner = [[lin(orb, start[j], start[j] + d) for d in range(1, P // 2 + 1)] for j in range(M)]
            for j in range(1, M - 1):
                c, top = lex_geq(inner[j], inner[j + 1], top)
                if fixed:                                      # only inside a group with equal f
                    f = [lin(orb, 0, start[i]) for i in range(M)]
                    top += 1; g = top                          # g = (f_j red and f_j+1 blue)
                    cnf += [[-g, f[j]], [-g, -f[j + 1]]]
                    c = [cl + [g] for cl in c]
                cnf += c
        if P > 3:                                              # (c) multipliers on cycle 1
            classes = list(range(1, P // 2 + 1))
            W = [lin(orb, start[0], start[0] + d) for d in classes]
            def cls(d):
                d %= P
                return min(d, P - d)
            for a in range(2, P):
                Y = [W[classes.index(cls(pow(a, P - 2, P) * d))] for d in classes]
                if Y != W:
                    c, top = lex_geq(W, Y, top); cnf += c
    return sigma, orb, top, cnf


def _orbit_of_point(x, sigma):
    o, y = [x], sigma[x]
    while y != x:
        o.append(y); y = sigma[y]
    return o


def check_matrix(n, k, cycles, path):
    rows = [l.strip() for l in open(path) if l.strip()]
    if len(rows) != n:
        return f"MODEL-FAIL: matrix has {len(rows)} rows, expected {n}"
    red = [[c == "R" for c in r] for r in rows]
    sigma, orb, nvars, cnf = encode(n, k, cycles)
    nvars = max(orb.values())
    for a, b in itertools.combinations(range(n), 2):
        if red[a][b] != red[sigma[a]][sigma[b]]:
            return f"MODEL-FAIL: not invariant, line ({a},{b}) vs ({sigma[a]},{sigma[b]})"
    swap = not red[0][1]
    val = {v: (red[a][b] != swap) for (a, b), v in orb.items()}
    bad = sum(1 for c in cnf if not any(val[abs(l)] == (l > 0) for l in c))
    if bad:
        return f"MODEL-FAIL: {bad} of {len(cnf)} clauses violated"
    return f"MODEL-OK: invariant, all {len(cnf)} clauses satisfied ({nvars} line orbits, colors swapped: {swap})"


def main():
    n, k, cycles = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    if "--check-matrix" in sys.argv:
        print(check_matrix(n, k, cycles, sys.argv[sys.argv.index("--check-matrix") + 1]))
        return
    proof = sys.argv[sys.argv.index("--proof") + 1] if "--proof" in sys.argv else None
    degree = None
    if "--degree" in sys.argv:
        i = sys.argv.index("--degree"); degree = (int(sys.argv[i + 1]), int(sys.argv[i + 2]))
    brk = "--break" in sys.argv
    from pysat.solvers import Cadical153
    t0 = time.time()
    sigma, orb, nvars, cnf = encode(n, k, cycles, degree, brk)
    build = time.time() - t0
    norb = max(orb.values())
    if "--count" in sys.argv:
        count_classes(n, k, orb, cnf, norb, cycles, degree, brk)
        return
    if "--dimacs" in sys.argv:
        path = sys.argv[sys.argv.index("--dimacs") + 1]
        with open(path, "w") as f:
            f.write(f"p cnf {nvars} {len(cnf)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cnf))
        print(f"wrote {path}: {nvars} variables ({norb} line orbits), {len(cnf)} clauses")
        return
    s = Cadical153(with_proof=bool(proof))
    for c in cnf:
        s.add_clause(c)
    t1 = time.time(); ok = s.solve(); dt = time.time() - t1
    opts = (f", degree {degree[0]}..{degree[1]}" if degree else "") + (", symmetry breaking" if brk else "")
    tag = f"n={n} k={k} cycles={cycles}{opts}: {norb} line orbits, {nvars} variables, {len(cnf)} clauses (build {build:.1f} s)"
    if proof:
        with open(proof + ".cnf", "w") as f:
            f.write(f"p cnf {nvars} {len(cnf)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cnf))
        if not ok:
            with open(proof, "w") as f:
                f.write("\n".join(s.get_proof()) + "\n")
    if not ok:
        print(f"{tag} -> UNSAT ({dt:.1f} s)" + (f"; DRAT proof in {proof}" if proof else ""))
        return
    model = set(l for l in s.get_model() if l > 0)
    report_solution(n, k, cycles, orb, model, f"{tag} -> SAT ({dt:.1f} s)")


def coloring_from(n, orb, model):
    red = [[False] * n for _ in range(n)]
    for (a, b), v in orb.items():
        red[a][b] = red[b][a] = v in model
    return red


def canon(n, red):
    """canonical form of a coloring up to relabeling and color swap (pynauty)"""
    import pynauty
    forms = []
    for col in (True, False):
        g = pynauty.Graph(n, adjacency_dict={i: [j for j in range(n) if j != i and red[i][j] == col] for i in range(n)})
        forms.append(pynauty.certificate(g))
    return min(forms)


def count_classes(n, k, orb, cnf, norb, cycles, degree, brk):
    from pysat.solvers import Cadical153
    s = Cadical153(bootstrap_with=cnf)
    sols, classes = 0, set()
    while s.solve():
        m = s.get_model()
        model = set(l for l in m if 0 < l <= norb)
        sols += 1
        classes.add(canon(n, coloring_from(n, orb, model)))
        s.add_clause([-l for l in m[:norb]])          # block this assignment of the line orbits
    tag = f"n={n} k={k} cycles={cycles}" + (f", degree {degree[0]}..{degree[1]}" if degree else "") + (", symmetry breaking" if brk else "")
    import hashlib
    h = hashlib.sha256(b"".join(sorted(classes))).hexdigest()[:16]
    print(f"{tag}: {sols} solutions, {len(classes)} classes up to relabeling and color swap, class-set hash {h}")


def report_solution(n, k, cycles, orb, model, tag):
    red = [[False] * n for _ in range(n)]
    for (a, b), v in orb.items():
        red[a][b] = red[b][a] = v in model
    bad = sum(1 for S in itertools.combinations(range(n), k)
              if len({red[a][b] for a, b in itertools.combinations(S, 2)}) == 1)
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else f"results/sym/n{n}_k{k}_{cycles.replace(',', '_')}.txt"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write("".join("".join("-" if i == j else ("R" if red[i][j] else "B") for j in range(n)) + "\n" for i in range(n)))
    print(f"{tag}; brute-force check: {bad} mono K{k}; saved {out}")


if __name__ == "__main__":
    main()
