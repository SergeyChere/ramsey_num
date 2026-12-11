#!/usr/bin/env python3
"""Run a command and record it in the run journal (logs/runs.jsonl).

Usage:  tools/run_logged.py [--tag NAME] [--note TEXT] -- COMMAND [ARGS ...]

Each record: UTC start time, tag, note, git commit (+ "dirty" if the tree has changes),
command, working directory, wall time, exit code and the last 40 lines of output.
The command's output is also printed as it runs.
"""
import json, os, subprocess, sys, time, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "logs", "runs.jsonl")


def git_version():
    try:
        rev = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", ROOT, "status", "--porcelain"],
                               capture_output=True, text=True).stdout.strip()
        return rev + ("+dirty" if dirty else "")
    except OSError:
        return "unknown"


def main(argv):
    tag, note = "", ""
    if "--" not in argv:
        print(__doc__); return 2
    split = argv.index("--")
    opts, cmd = argv[1:split], argv[split + 1:]
    i = 0
    while i < len(opts):
        if opts[i] == "--tag": tag = opts[i + 1]; i += 2
        elif opts[i] == "--note": note = opts[i + 1]; i += 2
        else: print(f"unknown option {opts[i]}"); return 2
    start = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    version = git_version()
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=os.getcwd())
    lines = []
    for line in proc.stdout:
        sys.stdout.write(line); sys.stdout.flush()
        lines.append(line.rstrip("\n"))
    code = proc.wait()
    rec = {"start_utc": start, "tag": tag, "note": note, "git": version, "cmd": cmd,
           "cwd": os.path.relpath(os.getcwd(), ROOT), "seconds": round(time.time() - t0, 2),
           "exit": code, "output_tail": lines[-40:]}
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
