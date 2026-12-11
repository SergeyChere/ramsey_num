"""Exact gluing with symmetry breaking.
Point v, its red group A (fixed coloring), its blue group B (free). Forbid mono K_k.
Symmetry breaking: B points ordered so their red-neighbour vectors into A are lex non-increasing
(always possible by relabeling B, so no solution is lost).
Optional: every point's red degree within [n-1-(R-1), R-1], R = R(k-1,k)."""
import sys, itertools, time
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from deg24b import parse_g6

def glue(n, k, Aadj, use_card, Rk):
    d = len(Aadj); v = 0; Ai = list(range(1, d + 1)); Bi = list(range(d + 1, n))
    fixed = {}
    for a in Ai: fixed[(v, a)] = True
    for b in Bi: fixed[(v, b)] = False
    for x, y in itertools.combinations(range(d), 2): fixed[(x + 1, y + 1)] = Aadj[x][y]
    pool = IDPool(); var = {}
    for e in itertools.combinations(range(n), 2):
        if e not in fixed: var[e] = pool.id(e)
    s = Cadical153(); t0 = time.time()
    for S in itertools.combinations(range(n), k):
        lr, lb, fr, fb = [], [], True, True
        for e in itertools.combinations(S, 2):
            if e in var: lr.append(-var[e]); lb.append(var[e])
            elif fixed[e]: fb = False
            else: fr = False
        if fr:
            if not lr: return "fixed part already has a red K%d" % k, 0, 0
            s.add_clause(lr)
        if fb:
            if not lb: return "fixed part already has a blue K%d" % k, 0, 0
            s.add_clause(lb)
    for i in range(len(Bi) - 1):          # lex: column(B[i]) >= column(B[i+1])
        prev = None
        for kk, a in enumerate(Ai):
            x, y = var[(a, Bi[i])], var[(a, Bi[i + 1])]
            s.add_clause(([-prev] if prev else []) + [x, -y])
            if kk < d - 1:
                ek = pool.id(('lex', i, kk))
                s.add_clause(([-prev] if prev else []) + [-x, -y, ek])
                s.add_clause(([-prev] if prev else []) + [x, y, ek])
                prev = ek
    if use_card:
        lo, hi = n - 1 - (Rk - 1), Rk - 1
        for u in range(n):
            free, fr = [], 0
            for w in range(n):
                if w == u: continue
                e = (min(u, w), max(u, w))
                if e in var: free.append(var[e])
                elif fixed[e]: fr += 1
            l2, h2 = max(0, lo - fr), min(len(free), hi - fr)
            if h2 < 0 or l2 > len(free): return "degree bound violated by fixed part", 0, 0
            if h2 < len(free):
                for cl in CardEnc.atmost(free, bound=h2, vpool=pool, encoding=EncType.seqcounter).clauses: s.add_clause(cl)
            if l2 > 0:
                for cl in CardEnc.atleast(free, bound=l2, vpool=pool, encoding=EncType.seqcounter).clauses: s.add_clause(cl)
    tb = time.time() - t0; t1 = time.time(); ok = s.solve(); ts = time.time() - t1
    if ok:  # verify the full coloring independently
        mdl = set(l for l in s.get_model() if l > 0)
        red = lambda a, b: fixed[(a, b)] if (a, b) in fixed else var[(a, b)] in mdl
        bad = sum(1 for S in itertools.combinations(range(n), k)
                  if len({red(a, b) for a, b in itertools.combinations(S, 2)}) == 1)
        return f"coloring EXISTS (verified: {bad} mono K{k})", tb, ts
    return "impossible (UNSAT)", tb, ts

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "paley":        # control 1: K17, k=4, red group of a Paley vertex -> must exist
        Rs = {1, 2, 4, 8}; nb = [w for w in range(1, 17) if min(w, 17 - w) in Rs]
        A = [[min(abs(p - q), 17 - abs(p - q)) in Rs for q in nb] for p in nb]
        print("control Paley K17 (k=4):", *glue(17, 4, A, True, 9), flush=True)
        print("control K18 (k=4), same A, 9 free points:", *glue(18, 4, A, True, 9), flush=True)
    elif mode == "mckay":      # control 2: McKay graph, vertex of red degree 22 -> must exist
        line = open('data/external/r55_42some.g6').readline(); n, G = parse_g6(line)
        u = next(x for x in range(n) if sum(G[x]) == 22); nb = [w for w in range(n) if G[u][w]]
        A = [[G[p][q] for q in nb] for p in nb]
        print("control McKay 42, degree-22 vertex, 19 free points:", *glue(42, 5, A, True, 25), flush=True)
    else:                      # real: degree 24, A = catalogue graph #idx
        idx = int(mode); card = sys.argv[2] == '1'
        with open('data/external/r45_24.g6') as fh:
            for i, l in enumerate(fh):
                if i == idx: break
        _, A = parse_g6(l)
        print(f"real: n=42, degree 24, A=#{idx}, card={card}:", *glue(42, 5, A, card, 25), flush=True)
