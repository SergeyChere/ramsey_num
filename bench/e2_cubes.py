#!/usr/bin/env python3
"""E2 split into cubes: 43 points, automorphism of order 7 with 1 fixed point + 6 cycles of 7.

The formula is that of `src/sym_sat.py 43 5 1x1,7x6 --degree 18 24 --break`. With the degree
bound the fixed point has exactly 3 red cycles, and rule (a) makes them cycles 1-3. A cube fixes
the colors inside every cycle (3 difference classes per cycle). No cycle is all red or all blue
inside (a monochromatic K7 contains a K5), so 6 patterns per cycle; rule (c) leaves 2 for cycle 1,
rule (d) sorts cycles 2-3 and cycles 4-6 by their pattern. Every solution of the formula lies in
exactly one of the 2 * 21 * 56 = 2352 cubes listed here, so "all cubes UNSAT" = "formula UNSAT".

Usage:
  e2_cubes.py sample SAMPLES SECONDS_PER_CUBE SEED   random cubes, fresh solver each: time estimate
  e2_cubes.py all JOBS SECONDS_PER_CUBE [FIRST LAST] every cube (or cubes FIRST..LAST-1), JOBS
                                                     processes, one incremental solver per process
Results are not certified: a final claim needs the DRAT run of the whole formula (bench/run_e2.sh).
"""
import sys, os, random, time, threading, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from sym_sat import encode, lin
from pysat.solvers import Glucose4

PATS = sorted((p for p in itertools.product((0, 1), repeat=3) if 0 < sum(p) < 3), reverse=True)
FIRST = [(1, 1, 0), (1, 0, 0)]


def all_cubes():
    out = []
    for c1 in FIRST:
        for c2, c3 in itertools.combinations_with_replacement(PATS, 2):      # PATS is decreasing
            for c4, c5, c6 in itertools.combinations_with_replacement(PATS, 3):
                out.append((c1, c2, c3, c4, c5, c6))
    return out


def setup():
    sigma, orb, nv, cnf = encode(43, 5, "1x1,7x6", (18, 24), True)
    start = [1 + 7 * j for j in range(6)]
    W = [[lin(orb, s, s + d) for d in (1, 2, 3)] for s in start]
    return orb, nv, cnf, W


def assumptions(W, cube):
    return [v if b else -v for j in range(6) for v, b in zip(W[j], cube[j])]


def solve(s, assum, limit):
    timer = threading.Timer(limit, s.interrupt); timer.start()
    a = time.time(); r = s.solve_limited(assumptions=assum, expect_interrupt=True); dt = time.time() - a
    timer.cancel(); s.clear_interrupt()
    return {True: "SAT", False: "UNSAT", None: "TIMEOUT"}[r], dt


def worker(args):
    wid, jobs, limit, idxs = args
    orb, nv, cnf, W = setup()
    cubes = all_cubes()
    s = Glucose4(bootstrap_with=cnf)
    res = []
    for i in idxs:
        st, dt = solve(s, assumptions(W, cubes[i]), limit)
        res.append((i, st, dt))
        if st == "SAT":
            model = set(l for l in s.get_model() if l > 0)
            red = [[False] * 43 for _ in range(43)]
            for (a, b), v in orb.items():
                red[a][b] = red[b][a] = v in model
            os.makedirs("results/m2-e2", exist_ok=True)
            with open(f"results/m2-e2/SAT_cube{i}.txt", "w") as f:
                f.write("".join("".join("-" if x == y else ("R" if red[x][y] else "B") for y in range(43)) + "\n" for x in range(43)))
        print(f"[w{wid}] cube {i} {''.join(map(str, sum(cubes[i], ())))}: {st} {dt:.1f} s", flush=True)
    return res


def main():
    mode = sys.argv[1]
    if mode == "sample":
        samples, limit, seed = int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
        orb, nv, cnf, W = setup()
        cubes = all_cubes(); rng = random.Random(seed)
        times, stat = [], []
        for t in range(samples):
            i = rng.randrange(len(cubes))
            s = Glucose4(bootstrap_with=cnf)
            st, dt = solve(s, assumptions(W, cubes[i]), limit); s.delete()
            times.append(dt); stat.append(st)
            print(f"cube {i}: {st} in {dt:.1f} s", flush=True)
        mean = sum(times) / len(times)
        print(f"{len(cubes)} cubes; sample of {samples}: mean {mean:.1f} s (timeouts at the limit) -> "
              f"about {mean * len(cubes) / 3600:.2f} CPU-hours with a fresh solver per cube")
        return
    jobs, limit = int(sys.argv[2]), float(sys.argv[3])
    cubes = all_cubes()
    lo, hi = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, len(cubes))
    idx = list(range(lo, hi))
    from multiprocessing import Pool
    t0 = time.time()
    with Pool(jobs) as pool:
        parts = pool.map(worker, [(w, jobs, limit, idx[w::jobs]) for w in range(jobs)])
    res = sorted(r for p in parts for r in p)
    cnt = {st: sum(1 for _, x, _ in res if x == st) for st in ("UNSAT", "SAT", "TIMEOUT")}
    print(f"cubes {lo}..{hi - 1} of {len(cubes)}: UNSAT {cnt['UNSAT']}, SAT {cnt['SAT']}, TIMEOUT {cnt['TIMEOUT']}; "
          f"CPU time in solver {sum(d for _, _, d in res):.0f} s; wall {time.time() - t0:.0f} s")
    if cnt["TIMEOUT"]:
        print("unfinished cubes:", " ".join(str(i) for i, st, _ in res if st == "TIMEOUT"))


if __name__ == "__main__":
    main()
