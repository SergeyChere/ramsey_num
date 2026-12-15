#!/usr/bin/env python3
"""Known-answer controls for the core tools (milestone M0).

Every control runs a tool on an instance whose answer is known in advance
(from a theorem, the literature, or by construction) and checks the tool's verdict.
Run from the repository root after ./build.sh:
    tools/run_logged.py --tag controls -- python3 tests/controls.py
Exit code 0 only if every control passes.
"""
import os, sys, random, subprocess, itertools

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(ROOT, "tests", "tmp")
os.makedirs(TMP, exist_ok=True)
os.chdir(ROOT)
results = []


def run(cmd, timeout=600, cwd=ROOT):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd)
    return p.returncode, p.stdout + p.stderr


def control(name, basis, cmd, expect, timeout=600, cwd=ROOT):
    """expect: function(exit_code, output) -> bool"""
    try:
        code, out = run(cmd, timeout, cwd)
        ok = bool(expect(code, out))
        detail = out.strip().splitlines()[-1] if out.strip() else ""
    except subprocess.TimeoutExpired:
        ok, detail = False, f"timeout after {timeout}s"
    results.append((ok, name, basis, detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name} — {detail}", flush=True)


def write_matrix(path, n, is_red):
    with open(path, "w") as f:
        for i in range(n):
            f.write("".join("-" if i == j else ("R" if is_red(i, j) else "B") for j in range(n)) + "\n")
    return path


def read_matrix(path):
    rows = [l.strip() for l in open(path) if l.strip()]
    return len(rows), [[c == "R" for c in r] for r in rows]


def circ(n, steps):
    return lambda i, j: min(abs(i - j), n - abs(i - j)) in steps


V = [sys.executable, "src/verify_coloring.py"]

# ---------------- 1. independent verifier ----------------
pent = write_matrix(f"{TMP}/pentagon.txt", 5, circ(5, {1}))
k6 = write_matrix(f"{TMP}/k6_allred.txt", 6, lambda i, j: True)
pal = write_matrix(f"{TMP}/paley17.txt", 17, circ(17, {1, 2, 4, 8}))
control("verifier: pentagon has no mono triangle", "R(3,3)=6, pentagon is the critical coloring",
        V + ["--k", "3", pent], lambda c, o: c == 0 and "GOOD" in o)
control("verifier: all-red K6 has 20 red triangles", "C(6,3)=20",
        V + ["--k", "3", k6], lambda c, o: c == 1 and "red_K3=20" in o)
control("verifier: Paley 17 has no mono K4", "R(4,4)=18, Paley(17) is critical",
        V + ["--k", "4", pal], lambda c, o: c == 0 and "GOOD" in o)
control("verifier: Paley 17 has 68 + 68 mono triangles", "Goodman bound 136 is attained by 8-regular colorings",
        V + ["--k", "3", pal], lambda c, o: "red_K3=68" in o and "blue_K3=68" in o)
control("verifier: McKay's first 3 colorings of 42 points are good", "McKay's published list",
        V + [f"{TMP}/mckay3.g6"] if os.path.exists(f"{TMP}/mckay3.g6") else V + ["data/external/r55_42some.g6"],
        lambda c, o: c == 0)

# ---------------- 2. ramsey_sat.py ----------------
for s, t, n, sat in [(3, 3, 5, True), (3, 3, 6, False), (3, 4, 8, True), (3, 4, 9, False),
                     (4, 4, 17, True), (4, 4, 18, False)]:
    control(f"ramsey_sat: R({s},{t}) on {n} points -> {'exists' if sat else 'none'}",
            f"R({s},{t}) = {n + 1 if sat else n}",
            [sys.executable, "src/ramsey_sat.py", str(s), str(t), str(n)],
            lambda c, o, sat=sat: ("SAT (coloring exists)" in o) == sat and ("UNSAT" in o) != sat)

# ---------------- 3. circulant.c (now also even n) ----------------
for n, k, cnt, basis in [(5, 3, 1, "pentagon"), (6, 3, 0, "R(3,3)=6"), (17, 4, 1, "Paley 17 is the unique critical coloring"),
                         (18, 4, 0, "R(4,4)=18 (even n, uses the diameter class)")]:
    control(f"circulant: n={n}, K{k} -> {cnt}", basis, ["bin/circulant", str(n), str(k)],
            lambda c, o, cnt=cnt: f": {cnt} good circulant" in o)

# ---------------- 4. strategies.c ----------------
for st in "AB":
    control(f"strategies {st}: R(3,3) on 6 points -> none", "R(3,3)=6",
            ["bin/strategies", "3", "3", "6", st, "100000000"], lambda c, o: "NO coloring" in o)
    control(f"strategies {st}: R(3,3) on 5 points -> exists", "pentagon",
            ["bin/strategies", "3", "3", "5", st, "100000000"], lambda c, o: "coloring found" in o)

# ---------------- 5. ext_exact.py (one-point extension) ----------------
n42, red42 = read_matrix("data/colorings42/g42_101.txt")
cut = write_matrix(f"{TMP}/g42_101_minus_last.txt", 41, lambda i, j: red42[i][j])
control("ext_exact: 42-point coloring minus a point extends back", "by construction (the removed point is an extension)",
        [sys.executable, "src/ext_exact.py", cut], lambda c, o: "EXISTS" in o)
control("ext_exact: 42-point coloring from McKay's list does not extend", "McKay-Radziszowski: none of the 656 extends",
        [sys.executable, "src/ext_exact.py", "data/colorings42/g42_101.txt"], lambda c, o: "impossible" in o)

# ---------------- 6. repair2.py (exact local repair) ----------------
bad = [row[:] for row in red42]
bad[0][17] = bad[17][0] = not bad[0][17]       # one recolored line: exactly 1 mono K5, 5 problem points
broken = write_matrix(f"{TMP}/g42_101_broken.txt", 42, lambda i, j: bad[i][j])
control("repair2: setup — the broken coloring has exactly 1 mono K5", "construction", V + [broken],
        lambda c, o: c == 1 and ("red_K5=1 " in o or "blue_K5=1 " in o))
control("repair2: broken coloring is repairable", "by construction (the original coloring is in the freed space)",
        [sys.executable, "src/repair2.py", broken, "0"], lambda c, o: "REPAIRED" in o, timeout=180)

# ---------------- 7. check_mckay.py (isomorphism-invariant membership) ----------------
def g6_first(path):
    line = open(path).readline().strip()
    data = [ch - 63 for ch in line.encode()]; n = data[0]; bits = []
    for v in data[1:]: bits += [(v >> k) & 1 for k in range(5, -1, -1)]
    adj = [[False] * n for _ in range(n)]; k = 0
    for j in range(1, n):
        for i in range(j):
            adj[i][j] = adj[j][i] = bool(bits[k]); k += 1
    return n, adj
nm, gm = g6_first("data/external/r55_42some.g6")
perm = list(range(nm)); random.Random(3).shuffle(perm)
relab = write_matrix(f"{TMP}/mckay0_relabeled.txt", nm, lambda i, j: gm[perm[i]][perm[j]])
# A recoloring of one line can land on ANOTHER list entry (6 of 861 do for entry #0),
# so the negative control uses a recoloring that creates a mono K5: a bad coloring is never in the list.
def creates_k5(adj, u, v):
    c = not adj[u][v]
    common = [w for w in range(len(adj)) if w not in (u, v) and adj[u][w] == c and adj[v][w] == c]
    return any(all(adj[x][y] == c for x, y in itertools.combinations(T, 2)) for T in itertools.combinations(common, 3))
fu, fv = next((0, w) for w in range(1, nm) if creates_k5(gm, 0, w))
flip = write_matrix(f"{TMP}/mckay0_bad_flip.txt", nm, lambda i, j: (not gm[i][j]) if {i, j} == {fu, fv} else gm[i][j])
control("check_mckay: relabeled McKay coloring is found in the list", "isomorphism invariance",
        [sys.executable, "src/check_mckay.py", "data/external/r55_42some.g6", relab], lambda c, o: "in McKay list" in o and "NOT" not in o)
control("check_mckay: setup — the recolored coloring is bad", "construction", V + [flip], lambda c, o: c == 1)
control("check_mckay: a bad coloring is not in the list", "the list holds only good colorings",
        [sys.executable, "src/check_mckay.py", "data/external/r55_42some.g6", flip], lambda c, o: "NOT in McKay list" in o)
control("flip_closure: every good one-line recoloring of the 656 is in the list", "consistency of McKay's list (regression)",
        [sys.executable, "src/flip_closure.py"], lambda c, o: "NOT in the list: 0" in o)

# ---------------- 8. nauty usage ----------------
control("nauty: Paley 17 has 136 automorphisms", "Aut(Paley(17)) has order 17*8 = 136",
        [sys.executable, "-c", "import pynauty;n=17;R={1,2,4,8};g=pynauty.Graph(n,adjacency_dict={i:[j for j in range(n) if j!=i and min(abs(i-j),n-abs(i-j)) in R] for i in range(n)});a=pynauty.autgrp(g);print(int(round(a[1]*10**a[2])))"],
        lambda c, o: o.strip() == "136")

# ---------------- 9. glue_lex.py (built-in controls) ----------------
control("glue_lex: Paley group glues on 17 points; 18 points refused", "R(4,4)=18",
        [sys.executable, "src/glue_lex.py", "paley"], lambda c, o: "coloring EXISTS (verified: 0 mono K4)" in o and "degree bound violated" in o)

# ---------------- 10. explore tools: positive controls, results checked by the verifier ----------------
control("ls_k: finds a good 17-point coloring for K4 (label fixed)", "Paley 17 exists",
        ["bin/ls_k", "17", "20000", "20", "1", "4"], lambda c, o: "GOOD coloring found" in o and "mono K4" in o)
control("ls_bal: balanced search finds a good 30-point coloring", "R(5,5) > 42",
        ["bin/ls_bal", "30", "20000", "30", "1"], lambda c, o: "GOOD coloring found" in o)
ls42dir = os.path.join(TMP, "ls42run"); os.makedirs(ls42dir, exist_ok=True)
for f in os.listdir(ls42dir): os.remove(os.path.join(ls42dir, f))
control("ls42: finds a 42-point coloring", "R(5,5) >= 43 (Exoo)",
        [os.path.join(ROOT, "bin", "ls42"), "50000", "140", "11", "0"], lambda c, o: "GOOD" in o, timeout=200, cwd=ls42dir)
found = os.path.join(ls42dir, "good42.txt")
control("ls42: its coloring passes the independent verifier", "verifier",
        V + [found] if os.path.exists(found) else ["false"], lambda c, o: c == 0)

# ---------------- 11. ext_all.py (batch one-point extension, graph6 input) ----------------
for src_file, name in [(cut, "minus.g6"), ("data/colorings42/g42_101.txt", "g42_101.g6")]:
    with open(f"{TMP}/{name}", "w") as fh:
        fh.write(subprocess.run([sys.executable, "tools/to_g6.py", src_file], capture_output=True, text=True).stdout)
control("ext_all: 41-point coloring (and its color swap) extends", "by construction",
        [sys.executable, "src/ext_all.py", f"{TMP}/minus.g6"], lambda c, o: "extendable by one more point: 2" in o)
control("ext_all: none of McKay's 656 colorings extends", "McKay-Radziszowski",
        [sys.executable, "src/ext_all.py", "data/external/r55_42some.g6"],
        lambda c, o: "colorings checked: 656" in o and "extendable by one more point: 0" in o)

# ---------------- 12. bench_search: fast bookkeeping = same trajectory; weighted self-test ----------------
def bench_json(env_extra, args):
    env = dict(os.environ, **env_extra)
    out = subprocess.run(["bin/bench_search"] + args, capture_output=True, text=True, env=env).stdout.strip().splitlines()[-1]
    import json as _j; r = _j.loads(out); return (r["start"], r["best"], r["steps_to_best"], r.get("check_fail", 0))
for seed, extra in [(5, {}), (3, {"BS_NOISE": "10"}), (7, {"BS_STALL": "3000", "BS_KICK": "2", "BS_KICKN": "4"})]:
    slow = bench_json(extra, ["p1", str(seed), "20000"]); fast = bench_json(dict(extra, BS_FAST="1", BS_CHECK="25"), ["p1", str(seed), "20000"])
    results.append((slow[:3] == fast[:3] and fast[3] == 0, f"bench_search fast mode: identical run, seed {seed} {extra}", "same algorithm, incremental counts",
                    f"slow {slow[:3]} fast {fast[:3]} invariant failures {fast[3]}"))
    print(f"[{'PASS' if results[-1][0] else 'FAIL'}] {results[-1][1]} — {results[-1][3]}", flush=True)
control("bench_search selftest: weights, ranks and bumps are consistent", "unit weights = plain counts",
        ["bin/bench_search", "selftest"], lambda c, o: c == 0 and "mismatches 0" in o)

# ---------------- 13. sym_sat.py: colorings with a given symmetry (milestone M2) ----------------
SYM = [sys.executable, "src/sym_sat.py"]
DRAT = os.environ.get("DRAT_TRIM", "/home/claude/tools_ext/drat-trim/drat-trim")   # github.com/marijnheule/drat-trim


def relabel(n, p, starts, offset=0):
    """new labels: the cycles of permutation p that start at `starts`, walked along p, one after another"""
    new, base = [None] * n, offset
    for s0 in starts:
        x, t = s0, 0
        while True:
            new[x] = base + t; t += 1; x = p[x]
            if x == s0:
                break
        base += t
    return new


def relabeled_matrix(path, n_total, n, is_red, new, extra=None):
    R = [[False] * n_total for _ in range(n_total)]
    for i in range(n):
        for j in range(n):
            if i != j:
                R[new[i]][new[j]] = is_red(i, j)
    if extra:
        extra(R)
    return write_matrix(path, n_total, lambda i, j: R[i][j])


# circulant 35 (red differences below), shift by 5 has order 7: five 7-cycles
c35 = circ(35, {1, 5, 8, 12, 13, 14, 15, 16, 17})
m35 = relabeled_matrix(f"{TMP}/c35_7x5.txt", 35, 35, c35, relabel(35, [(x + 5) % 35 for x in range(35)], range(5)))
control("sym_sat: circulant 35 is a good coloring", "independent verifier", V + [m35], lambda c, o: c == 0)
control("sym_sat encoder accepts circulant 35 under shift by 5 (7x5)", "known good invariant coloring",
        SYM + ["35", "5", "7x5", "--check-matrix", m35], lambda c, o: "MODEL-OK" in o)
# circulant 21 (shift by 3: three 7-cycles) plus a point fixed by the shift, joined by one color per cycle
c21 = circ(21, {1, 2, 3, 5, 6, 7}); lab21 = relabel(21, [(x + 3) % 21 for x in range(21)], range(3), offset=1)
m22 = None
for bits in range(8):
    def join(R, bits=bits):
        for i in range(21):
            R[0][i + 1] = R[i + 1][0] = bool(bits >> (i // 7) & 1)
    path = relabeled_matrix(f"{TMP}/c21p1_1x1_7x3.txt", 22, 21, c21, lab21, join)
    if run(V + ["--quiet", path])[0] == 0:
        m22 = path; break
results.append((m22 is not None, "sym_sat: circulant 21 + fixed point has a good joining", "found by trying all 8", f"bits {bits}"))
print(f"[{'PASS' if m22 else 'FAIL'}] {results[-1][1]}", flush=True)
if m22:
    control("sym_sat encoder accepts 21 + fixed point (1x1,7x3)", "known good invariant coloring",
            SYM + ["22", "5", "1x1,7x3", "--check-matrix", m22], lambda c, o: "MODEL-OK" in o)
# McKay's coloring #3 has an involution with 21 two-cycles
try:
    import pynauty
    sys.path.insert(0, "src"); from deg24b import parse_g6
    for idx, line in enumerate(open("data/external/r55_42some.g6")):
        if idx == 3:
            n3, a3 = parse_g6(line); break
    g3 = pynauty.Graph(n3, adjacency_dict={i: [j for j in range(n3) if j != i and a3[i][j]] for i in range(n3)})
    p3 = pynauty.autgrp(g3)[0][0]
    seen, starts = set(), []
    for x in range(n3):
        if x not in seen:
            starts.append(x); seen |= {x, p3[x]}
    mk = relabeled_matrix(f"{TMP}/mckay3_2x21.txt", 42, 42, lambda i, j: bool(a3[i][j]), relabel(42, p3, starts))
    control("sym_sat encoder accepts McKay #3 under its involution (2x21)", "McKay-Radziszowski list",
            SYM + ["42", "5", "2x21", "--check-matrix", mk], lambda c, o: "MODEL-OK" in o)
except Exception as e:
    results.append((False, "sym_sat: McKay #3 model check", "McKay-Radziszowski list", repr(e)))
# negative model checks
rows = open(m35).read().split()
flip = [list(r) for r in rows]; flip[0][1] = flip[1][0] = "B" if flip[0][1] == "R" else "R"
open(f"{TMP}/c35_flip.txt", "w").write("".join("".join(r) + "\n" for r in flip))
control("sym_sat encoder rejects a matrix with one line changed (not invariant)", "by construction",
        SYM + ["35", "5", "7x5", "--check-matrix", f"{TMP}/c35_flip.txt"], lambda c, o: "MODEL-FAIL: not invariant" in o)
allred = write_matrix(f"{TMP}/allred35.txt", 35, lambda i, j: True)
control("sym_sat encoder rejects all-red K35 (clauses violated)", "C(35,5) red K5",
        SYM + ["35", "5", "7x5", "--check-matrix", allred], lambda c, o: "MODEL-FAIL" in o and "clauses violated" in o)
# solver: known SAT and known UNSAT instances
for args, basis in [(["35", "5", "7x5"], "circulant 35 above"),
                    (["35", "5", "7x5", "--break", "--degree", "10", "24"], "circulant 35 above; degree bound from R(4,5)=25"),
                    (["22", "5", "1x1,7x3", "--break"], "21 + fixed point above")]:
    control(f"sym_sat finds a coloring: {' '.join(args)}", basis,
            SYM + args + ["--out", f"{TMP}/sym_out.txt"], lambda c, o: "-> SAT" in o and "0 mono K5" in o)
for args, basis in [(["18", "4", "18x1"], "R(4,4)=18"),
                    (["43", "5", "43x1", "--break"], "no circulant (5,5)-good coloring on 43 points (Harborth-Krause; our circulant search)")]:
    proof = f"{TMP}/sym_{args[0]}_{args[2]}.drat"
    control(f"sym_sat proves none: {' '.join(args)}", basis, SYM + args + ["--proof", proof], lambda c, o: "-> UNSAT" in o)
    if os.path.exists(DRAT):
        control(f"drat-trim verifies the proof for {' '.join(args)}", "independent proof checker",
                [DRAT, proof + ".cnf", proof, "-t", "300"], lambda c, o: "s VERIFIED" in o)
if os.path.exists(DRAT):
    control("drat-trim rejects a fake proof for a satisfiable formula", "circulant 41 exists",
            ["bash", "-c", f"{sys.executable} src/sym_sat.py 41 5 41x1 --proof {TMP}/c41 --out {TMP}/sym_out.txt >/dev/null; "
                           f"echo 0 > {TMP}/fake.drat; {DRAT} {TMP}/c41.cnf {TMP}/fake.drat -t 60"], lambda c, o: "s NOT VERIFIED" in o)
# symmetry breaking keeps every class: same isomorphism classes with and without --break
import re as _re
def classes(args, env=None):
    p = subprocess.run(SYM + args + ["--count"], capture_output=True, text=True, timeout=300, env=env)
    out = p.stdout + p.stderr
    m = _re.search(r"(\d+) solutions, (\d+) classes .* hash (\w+)", out)
    return (int(m.group(1)), int(m.group(2)), m.group(3)) if m else None
for args in [["14", "4", "7x2"], ["11", "4", "1x1,5x2"], ["13", "4", "1x1,3x4", "--degree", "4", "8"], ["15", "5", "1x1,7x2"],
             ["12", "4", "3x4"], ["10", "5", "1x1,3x3"], ["9", "4", "1x1,2x4"]]:
    a, b = classes(args), classes(args + ["--break"])
    ok = a is not None and b is not None and a[1] > 1 and a[1:] == b[1:] and b[0] < a[0]
    results.append((ok, f"--break keeps all classes: {' '.join(args)}", "enumeration + nauty", f"without {a}, with {b}"))
    print(f"[{'PASS' if ok else 'FAIL'}] {results[-1][1]} — {results[-1][3]}", flush=True)
# rule (d) of --break (sorting cycles) is active and keeps every class
for args in [["12", "4", "3x4"], ["10", "5", "1x1,3x3"]]:
    a, b = classes(args + ["--break"], env=dict(os.environ, SYM_NO_D="1")), classes(args + ["--break"])
    ok = a is not None and b is not None and a[1:] == b[1:] and b[0] < a[0]
    results.append((ok, f"--break rule (d) is active and keeps all classes: {' '.join(args)}", "enumeration + nauty", f"without (d) {a}, with (d) {b}"))
    print(f"[{'PASS' if ok else 'FAIL'}] {results[-1][1]} — {results[-1][3]}", flush=True)
# the degree bound is enforced
code, out = run(SYM + ["14", "4", "7x2", "--degree", "6", "7", "--out", f"{TMP}/deg67.txt"])
degs = [r.count("R") for r in open(f"{TMP}/deg67.txt").read().split()] if "-> SAT" in out else []
results.append((bool(degs) and min(degs) >= 6 and max(degs) <= 7, "sym_sat --degree 6 7 is enforced", "brute-force degree count", f"degrees {sorted(set(degs))}"))
print(f"[{'PASS' if results[-1][0] else 'FAIL'}] {results[-1][1]} — {results[-1][3]}", flush=True)

# ---------------- 15. min_ext.py: fewest mono K_k that one new point creates (M1/P2) ----------------
ME = [sys.executable, "src/min_ext.py"]
control("min_ext: pentagon + point, k=3: minimum 2", "Goodman 1959: every coloring of K6 has >= 2 mono triangles",
        ME + ["--k", "3", "--matrix", pent], lambda c, o: "min=2" in o)
control("min_ext --brute: pentagon + point, k=3: minimum 2", "all 32 choices",
        ME + ["--k", "3", "--brute", pent], lambda c, o: "min=2" in o)
import re as _re2
for seed, (n, p, k, rs) in enumerate([(14, 0.5, 4, 500), (16, 0.5, 4, 501), (16, 0.6, 4, 502), (15, 0.5, 4, 503),
                                       (17, 0.5, 4, 5), (20, 0.5, 5, 505)]):
    rng = random.Random(rs); R = [[False] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            R[i][j] = R[j][i] = rng.random() < p
    path = write_matrix(f"{TMP}/minext_rand{seed}.txt", n, lambda i, j: R[i][j])
    a = _re2.search(r"min=(\d+)", run(ME + ["--k", str(k), "--matrix", path])[1])
    b = _re2.search(r"min=(\d+)", run(ME + ["--k", str(k), "--brute", path])[1])
    pl = _re2.search(r"min=(\d+)", run(ME + ["--k", str(k), "--plain", "--matrix", path])[1])
    ok = a is not None and b is not None and pl is not None and a.group(1) == b.group(1) == pl.group(1)
    results.append((ok, f"min_ext SAT minimum = plain-formula minimum = brute-force minimum (n={n}, k={k})", "all 2^n choices",
                    f"SAT {a.group(1) if a else None}, plain {pl.group(1) if pl else None}, brute {b.group(1) if b else None}"))
    print(f"[{'PASS' if ok else 'FAIL'}] {results[-1][1]} — {results[-1][3]}", flush=True)
mk_lines = [l for l in open("data/external/r55_42some.g6") if l.strip()]
open(f"{TMP}/mckay_41_255.g6", "w").write(mk_lines[41] + mk_lines[255])
open(f"{TMP}/mckay_0_4.g6", "w").write("".join(mk_lines[:5]))
control("min_ext: McKay #41 and #255 (and color swaps) need exactly 2 mono K5", "the 27 stuck colorings minus a core point (E1)",
        ME + ["--max", "2", "--both", "--g6", f"{TMP}/mckay_41_255.g6"], lambda c, o: "minimum -> how many: {2: 4}" in o)
control("min_ext: McKay #0-#4 (and color swaps) need more than 2", "P2 run on all 656",
        ME + ["--max", "2", "--both", "--g6", f"{TMP}/mckay_0_4.g6"], lambda c, o: "more than 2: 10" in o)
if os.path.exists(DRAT):
    os.makedirs(f"{TMP}/p2proof", exist_ok=True)
    run(ME + ["--max", "2", "--proof", f"{TMP}/p2proof", "--g6", f"{TMP}/mckay_41_255.g6"])
    for i in (0, 1):
        control(f"drat-trim verifies 'at most 1 mono K5 is impossible' for McKay #{(41, 255)[i]}", "independent proof checker",
                [DRAT, f"{TMP}/p2proof/mckay_41_255.g6_{i}.cnf", f"{TMP}/p2proof/mckay_41_255.g6_{i}.drat", "-t", "300"],
                lambda c, o: "s VERIFIED" in o)

# ---------------- 16. M1 tools: soft center degree (P1), wide repair (P3) ----------------
cdir = f"{TMP}/p1center"; os.makedirs(cdir, exist_ok=True)
cfile = f"{cdir}/c41_21_s1.txt"
if os.path.exists(cfile): os.remove(cfile)
env1 = dict(os.environ, BS_FAST="1", BS_NOISE="10", BS_CENTER="41", BS_CTARGET="21", BS_CPEN="1")
subprocess.run(["bin/bench_search", "p1", "1", "50000", cfile], capture_output=True, text=True, env=env1)
ok = os.path.exists(cfile) and run(V + ["--quiet", cfile])[0] == 0 and \
     sum(c == "R" for c in open(cfile).read().split()[41]) == 21
results.append((ok, "bench_search soft center degree: seed 1 finds a good 42-coloring with point 41 at red degree 21",
                "found in the P1 run; verifier", "ok" if ok else "missing, bad or wrong degree"))
print(f"[{'PASS' if ok else 'FAIL'}] {results[-1][1]}", flush=True)
control("p3_wide control: scrambled McKay coloring, 12 free points, is repaired", "the original coloring is a solution",
        [sys.executable, "bench/p3_wide.py", "data/colorings42/g42_101.txt", "12", "1", "120", "--scramble"],
        lambda c, o: "REPAIRED" in o and "recount: 0 mono K5" in o, timeout=300)
control("p3_wide: 2-K5 coloring of K43 with only its 6 problem points free cannot be repaired",
        "earlier exact repair (27 of 27 impossible)",
        [sys.executable, "bench/p3_wide.py", "results/m1-p2/min2/mckay41_plus_0.txt", "6", "1", "120"],
        lambda c, o: "IMPOSSIBLE" in o, timeout=300)

# ---------------- 17. M4: counting identity ----------------
control("excess_lp: 49 points allow only degree 24", "Angeltveit-McKay: a graph in R(5,5,49) is 24-regular",
        [sys.executable, "src/excess_lp.py", "49"], lambda c, o: "d=24" in o and o.count("d=") == 1 and "possible" in o)
control("excess_lp: 42 points allow degrees 19..22 (McKay's colorings have them)", "McKay's 656 colorings",
        [sys.executable, "src/excess_lp.py", "42"],
        lambda c, o: all(f"d={d}:" in o and "EXCLUDED" not in o.split(f"d={d}:")[1].splitlines()[0] for d in (19, 20, 21, 22)))

# ---------------- 14. run_logged.py --limit stops the command and its child processes ----------------
import time as _time
_t = _time.time()
code, out = run([sys.executable, "tools/run_logged.py", "--tag", "controls", "--note", "limit self-test", "--limit", "2", "--",
                 "bash", "-c", "sleep 30 & sleep 30; wait"], timeout=60)
left = subprocess.run(["pgrep", "-f", "sleep 30"], capture_output=True, text=True).stdout.strip()
ok = code == 124 and _time.time() - _t < 10 and not left
results.append((ok, "run_logged --limit stops a command with child processes", "by construction",
                f"exit {code}, {(_time.time() - _t):.1f} s, leftover processes: {left or 'none'}"))
print(f"[{'PASS' if ok else 'FAIL'}] {results[-1][1]} — {results[-1][3]}", flush=True)

# ---------------- 18. C2: census engine for Ramsey (3,k)-graphs ----------------
MCKAY_R3K = {  # McKay's catalogue page, counts by n = 1, 2, ...
    4: [1, 2, 3, 6, 9, 15, 9, 3],
    5: [1, 2, 3, 7, 13, 32, 71, 179, 290, 313, 105, 12, 1],
    6: [1, 2, 3, 7, 14, 37, 100, 356, 1407, 6657, 30395, 116792, 275086, 263520, 64732, 2576, 7],
}


def r3k_counts(out):
    line = next(l for l in out.splitlines() if l.startswith("counts"))
    return [int(t.split(":")[1]) for t in line.split()[1:]]


for k, want in MCKAY_R3K.items():
    control(f"r3k: R(3,{k},n) for n = 1..{len(want)} equals McKay's counts", "McKay's catalogue page",
            ["bin/r3k", str(k), str(len(want)), "-q"], lambda c, o, w=want: c == 0 and r3k_counts(o) == w)
control("r3k: R(3,3,n) = 1 2 2 3 1, and brute force without nauty agrees on R(3,4,6) = 15",
        "brute force over all labelled graphs",
        ["bash", "-c", "bin/r3k 3 5 -q && python3 engine/verify_r3k.py count 4 6"],
        lambda c, o: c == 0 and r3k_counts(o) == [1, 2, 2, 3, 1] and "R(3,4,6) = 15" in o)
control("r3k: R(3,7,16) with at most 24 edges has 46514 graphs", "Angeltveit, R(3,10) <= 41, Table 1",
        ["bin/r3k", "7", "16", "-e", "24", "-q"], lambda c, o: c == 0 and r3k_counts(o)[-1] == 46514)
control("r3k: graphs of R(3,5,n), n = 1..13, are McKay's graphs (same canonical forms)", "McKay's catalogue files",
        ["engine/check_mckay_r3k.sh", "5", "13"], lambda c, o: c == 0 and o.count("same") == 13)
control("r3k: every graph of R(3,5,11) has no triangle and no independent 5-set", "brute force, no nauty",
        ["bash", "-c", f"bin/r3k 5 11 -q -o {TMP}/r35_11.g6 > /dev/null && python3 engine/verify_r3k.py check {TMP}/r35_11.g6 5 11"],
        lambda c, o: c == 0 and "105 of 105 graphs: 0 bad" in o)
control("geng baseline: geng -t with the alpha hook gives R(3,6,17) = 7", "McKay's catalogue page",
        ["bash", "-c", "R3K_K=6 bin/geng_r3k -t -u 17"], lambda c, o: c == 0 and ">Z 7 graphs" in o)

# ---------------- summary ----------------
passed = sum(ok for ok, *_ in results)
print(f"\n{passed} of {len(results)} controls passed")
for ok, name, basis, detail in results:
    if not ok: print(f"  FAILED: {name} (basis: {basis}) — {detail}")
sys.exit(0 if passed == len(results) else 1)
