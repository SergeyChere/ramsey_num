#!/usr/bin/env python3
"""M1/P2: the fewest monochromatic K_k that one new point must create.

Take a coloring of K_n and add a point whose n lines are free. A monochromatic K_k through the new
point is a red K_(k-1) among its red neighbours or a blue K_(k-1) among its blue neighbours. For a
good base coloring these are all the monochromatic K_k of the larger coloring.
min_ext finds the exact minimum over all 2^n choices: SAT with one relaxation variable per
(k-1)-clique and "at most B relaxed" (totalizer, incremental), for B = 0, 1, 2, ... until satisfiable.
The witness is recounted directly and must give exactly the minimum.

Usage:
  min_ext.py [--k K] [--both] [--proof DIR] [--max B] --g6 FILE     graph6: each line is a red graph;
             --both also takes its color swap (McKay's r55_42some.g6: 328 graphs, 656 colorings)
  min_ext.py [--k K] --matrix FILE ...                               rows of R/B/- characters
  min_ext.py [--k K] --brute FILE ...                                exact minimum by trying all 2^n
                                                                     (n <= 22; independent check)
  --plain    find the minimum with the plain formulas of --proof (fresh solver per bound) instead of
             the incremental totalizer; used by the controls to check the formulas behind the proofs
One output line per coloring: name, red and blue (k-1)-cliques, minimum, witness (red neighbours).
--proof DIR: for each coloring, the largest bound without a solution (min-1, or --max when the
             minimum is larger) is solved again as a plain formula with a DRAT proof
             (DIR/NAME.cnf, DIR/NAME.drat) for checking with drat-trim.
"""
import sys, os, time


def parse_g6(line):
    data = [c - 63 for c in line.strip().encode()]; n = data[0]; bits = []
    for v in data[1:]:
        bits += [(v >> k) & 1 for k in range(5, -1, -1)]
    a = [[False] * n for _ in range(n)]; k = 0
    for j in range(1, n):
        for i in range(j):
            a[i][j] = a[j][i] = bool(bits[k]); k += 1
    return n, a


def read_matrix(path):
    rows = [l.strip() for l in open(path) if l.strip()]
    return len(rows), [[c == "R" for c in r] for r in rows]


def cliques(n, nbm, t):
    """all t-cliques of the graph with neighbour bitmasks nbm, as bitmasks"""
    out = []
    def rec(cand, mask, size):
        if size == t:
            out.append(mask); return
        while cand:
            v = (cand & -cand).bit_length() - 1; cand &= cand - 1
            rec(cand & nbm[v], mask | (1 << v), size + 1)
    rec((1 << n) - 1, 0, 0)
    return out


def masks(n, red):
    rm = [sum(1 << j for j in range(n) if j != i and red[i][j]) for i in range(n)]
    bm = [sum(1 << j for j in range(n) if j != i and not red[i][j]) for i in range(n)]
    return rm, bm


def count(S, rq, bq):
    return sum(1 for m in rq if S & m == m) + sum(1 for m in bq if S & m == 0)


def bits(m):
    return [i for i in range(m.bit_length()) if m >> i & 1]


def minimum(n, red, k, maxb=12):
    from pysat.solvers import Cadical153
    from pysat.card import ITotalizer
    rm, bm = masks(n, red)
    rq, bq = cliques(n, rm, k - 1), cliques(n, bm, k - 1)
    nq = len(rq) + len(bq)
    s = Cadical153()
    relax = []
    for idx, m in enumerate(rq + bq):
        r = n + 1 + idx; relax.append(r)
        lits = [-(i + 1) for i in bits(m)] if idx < len(rq) else [i + 1 for i in bits(m)]
        s.add_clause(lits + [r])                 # not all red / not all blue, unless relaxed
    tot = ITotalizer(lits=relax, ubound=maxb + 1, top_id=n + nq)
    for c in tot.cnf.clauses:
        s.add_clause(c)
    for B in range(0, maxb + 1):
        if s.solve(assumptions=[-tot.rhs[B]]):   # rhs[B] true iff more than B relaxations are true
            model = s.get_model()
            S = sum(1 << i for i in range(n) if model[i] > 0)
            got = count(S, rq, bq)
            assert got == B, f"witness has {got} cliques, bound {B}"
            return len(rq), len(bq), B, S
    return len(rq), len(bq), None, None


def plain_formula(n, red, k, B):
    """the bound B as a plain CNF (sequential counter), for a DRAT proof"""
    from pysat.card import CardEnc, EncType
    rm, bm = masks(n, red)
    rq, bq = cliques(n, rm, k - 1), cliques(n, bm, k - 1)
    cnf, relax = [], []
    for idx, m in enumerate(rq + bq):
        lits = [-(i + 1) for i in bits(m)] if idx < len(rq) else [i + 1 for i in bits(m)]
        if B == 0:
            cnf.append(lits)
        else:
            r = n + 1 + idx; relax.append(r); cnf.append(lits + [r])
    top = n + len(rq) + len(bq)
    if B > 0:
        e = CardEnc.atmost(lits=relax, bound=B, top_id=top, encoding=EncType.seqcounter)
        cnf += e.clauses; top = max(top, e.nv)
    return top, cnf


def minimum_plain(n, red, k, maxb=12):
    """the same minimum with the plain formulas used for the proofs (fresh solver per bound)"""
    from pysat.solvers import Cadical153
    rm, bm = masks(n, red)
    rq, bq = cliques(n, rm, k - 1), cliques(n, bm, k - 1)
    for B in range(0, maxb + 1):
        nv, cnf = plain_formula(n, red, k, B)
        s = Cadical153(bootstrap_with=cnf)
        if s.solve():
            model = s.get_model()
            S = sum(1 << i for i in range(n) if model[i] > 0)
            assert count(S, rq, bq) == B
            return len(rq), len(bq), B, S
    return len(rq), len(bq), None, None


def prove(n, red, k, B, path):
    from pysat.solvers import Cadical153
    nv, cnf = plain_formula(n, red, k, B)
    s = Cadical153(bootstrap_with=cnf, with_proof=True)
    ok = s.solve()
    with open(path + ".cnf", "w") as f:
        f.write(f"p cnf {nv} {len(cnf)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cnf))
    if not ok:
        with open(path + ".drat", "w") as f:
            f.write("\n".join(s.get_proof()) + "\n")
    return not ok


def brute(n, red, k):
    import numpy as np
    if n > 22:
        raise SystemExit("--brute is for n <= 22")
    rm, bm = masks(n, red)
    rq, bq = cliques(n, rm, k - 1), cliques(n, bm, k - 1)
    S = np.arange(1 << n, dtype=np.int64)
    tot = np.zeros(1 << n, dtype=np.int32)
    for m in rq:
        tot += (S & m) == m
    for m in bq:
        tot += (S & m) == 0
    best = int(tot.min())
    return len(rq), len(bq), best, int(np.argmax(tot == best))


def main():
    a = sys.argv[1:]
    k = int(a[a.index("--k") + 1]) if "--k" in a else 5
    maxb = int(a[a.index("--max") + 1]) if "--max" in a else 12
    proof = a[a.index("--proof") + 1] if "--proof" in a else None
    items = []
    if "--g6" in a:
        path = a[a.index("--g6") + 1]
        for idx, line in enumerate(l for l in open(path) if l.strip()):
            n, g = parse_g6(line)
            items.append((f"{os.path.basename(path)}#{idx}", n, [[i != j and g[i][j] for j in range(n)] for i in range(n)]))
            if "--both" in a:
                items.append((f"{os.path.basename(path)}#{idx}swap", n, [[i != j and not g[i][j] for j in range(n)] for i in range(n)]))
    else:
        flag = "--brute" if "--brute" in a else "--matrix"
        for path in a[a.index(flag) + 1:]:
            if path.startswith("--"):
                break
            n, red = read_matrix(path)
            items.append((path, n, red))
    if proof:
        os.makedirs(proof, exist_ok=True)
    t0 = time.time(); hist = {}
    for name, n, red in items:
        if "--brute" in a:
            nr, nb, best, S = brute(n, red, k)
        elif "--plain" in a:
            nr, nb, best, S = minimum_plain(n, red, k, maxb)
        else:
            nr, nb, best, S = minimum(n, red, k, maxb)
        hist[best] = hist.get(best, 0) + 1
        extra = ""
        if proof and best != 0:                  # prove the largest bound that has no solution
            B = best - 1 if best is not None else maxb
            base = os.path.join(proof, name.replace("#", "_").replace("/", "_"))
            extra = f"; bound {B} " + ("UNSAT, proof written" if prove(n, red, k, B, base) else "SAT?!")
        shown = best if best is not None else f">{maxb}"
        print(f"{name}: n={n} red K{k-1}={nr} blue K{k-1}={nb} min={shown} red_neighbours={bits(S) if S is not None else '-'}{extra}", flush=True)
    print(f"colorings: {len(items)}; minimum -> how many: {dict(sorted((x, y) for x, y in hist.items() if x is not None))}"
          f"{f'; more than {maxb}: ' + str(hist[None]) if None in hist else ''}; {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
