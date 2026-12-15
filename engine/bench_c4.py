#!/usr/bin/env python3
"""C4 benchmark: versions of bin/r3k against the geng baseline on the same censuses, same machine.

Every run must give the known count; CPU seconds are the minimum over the repeats.
Instances marked "tune" were used to choose changes; "held-out" ones were not looked at before.
Usage: python3 tools/run_logged.py --tag c4-bench -- python3 engine/bench_c4.py
"""
import re
import subprocess
import sys

VERSIONS = [("v0", ["-I", "0", "-G"]), ("group reuse", ["-I", "0"]), ("+ invariant", ["-I", "1"])]
INSTANCES = [  # name, k, n, emax, role, known count at n, repeats
    ("R(3,6,17)", 6, 17, None, "tune", 7, 3),
    ("R(3,7,16), e <= 24", 7, 16, 24, "tune", 46514, 3),
    ("R(3,6,15)", 6, 15, None, "held-out", 64732, 3),
    ("R(3,6,14)", 6, 14, None, "held-out", 263520, 3),
    ("R(3,7,17), e <= 30", 7, 17, 30, "held-out", 3131580, 1),
]


def r3k(k, n, emax, opts):
    cmd = ["bin/r3k", str(k), str(n), "-q"] + (["-e", str(emax)] if emax is not None else []) + opts
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    counts = re.search(r"^counts (.*)$", out, re.M).group(1).split()
    return int(counts[-1].split(":")[1]), float(re.search(r"cpu_seconds ([\d.]+)", out).group(1))


def geng(k, n, emax):
    cmd = ["bin/geng_r3k", "-t", "-u", str(n)] + ([f"0:{emax}"] if emax is not None else [])
    p = subprocess.run(cmd, capture_output=True, text=True, env={"R3K_K": str(k)}, check=True)
    m = re.search(r">Z (\d+) graphs generated in ([\d.]+) sec", p.stderr)
    return int(m.group(1)), float(m.group(2))


def main():
    head = ["Instance", "Role"] + [v for v, _ in VERSIONS] + ["geng + hook", "best / v0", "best / geng"]
    print("| " + " | ".join(head) + " |")
    print("|" + " --- |" * len(head))
    bad = 0
    for name, k, n, emax, role, known, rep in INSTANCES:
        times = []
        for _, opts in VERSIONS:
            runs = [r3k(k, n, emax, opts) for _ in range(rep)]
            bad += sum(c != known for c, _ in runs)
            times.append(min(t for _, t in runs))
        g = [geng(k, n, emax) for _ in range(rep)]
        bad += sum(c != known for c, _ in g)
        tg = min(t for _, t in g)
        row = [name, role] + ["%.2f" % t for t in times] + ["%.2f" % tg,
               "%.2f" % (times[-1] / times[0]), ("%.2f" % (times[-1] / tg)) if tg > 0 else "-"]
        print("| " + " | ".join(row) + " |", flush=True)
    print("all counts as known" if bad == 0 else f"{bad} runs with a wrong count")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
