#!/usr/bin/env python3
"""Run a command and record it in the run journal (logs/runs.jsonl).

Usage:  tools/run_logged.py [--tag NAME] [--note TEXT] [--limit SECONDS] -- COMMAND [ARGS ...]

Each record: UTC start time, tag, note, git commit (+ "dirty" if the tree has changes),
command, working directory, wall time, exit code and the last 40 lines of output.
With --limit the command is stopped after that many seconds; the record then has
"exit": "timeout" and "limit_seconds", so unfinished runs are journaled too.
The command's output is also printed as it runs.
"""
import json, os, signal, subprocess, sys, time, datetime, threading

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
    tag, note, limit = "", "", None
    if "--" not in argv:
        print(__doc__); return 2
    split = argv.index("--")
    opts, cmd = argv[1:split], argv[split + 1:]
    i = 0
    while i < len(opts):
        if opts[i] == "--tag": tag = opts[i + 1]; i += 2
        elif opts[i] == "--note": note = opts[i + 1]; i += 2
        elif opts[i] == "--limit": limit = float(opts[i + 1]); i += 2
        else: print(f"unknown option {opts[i]}"); return 2
    start = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    version = git_version()
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=os.getcwd(),
                            start_new_session=True)       # own process group, so the limit stops child processes too
    stopped = threading.Event()
    def stop():
        stopped.set()
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    timer = threading.Timer(limit, stop) if limit else None
    if timer: timer.start()
    lines = []
    for line in proc.stdout:
        sys.stdout.write(line); sys.stdout.flush()
        lines.append(line.rstrip("\n"))
    code = proc.wait()
    if timer: timer.cancel()
    if stopped.is_set():
        code = "timeout"
        print(f"[run_logged] stopped after the limit of {limit:g} s", flush=True)
    rec = {"start_utc": start, "tag": tag, "note": note, "git": version, "cmd": cmd,
           "cwd": os.path.relpath(os.getcwd(), ROOT), "seconds": round(time.time() - t0, 2),
           "exit": code, "output_tail": lines[-40:]}
    if limit: rec["limit_seconds"] = limit
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return 124 if code == "timeout" else code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
