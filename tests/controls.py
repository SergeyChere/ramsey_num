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

# ---------------- summary ----------------
passed = sum(ok for ok, *_ in results)
print(f"\n{passed} of {len(results)} controls passed")
for ok, name, basis, detail in results:
    if not ok: print(f"  FAILED: {name} (basis: {basis}) — {detail}")
sys.exit(0 if passed == len(results) else 1)
