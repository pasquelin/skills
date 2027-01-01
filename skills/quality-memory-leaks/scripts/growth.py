#!/usr/bin/env python3
"""growth: whether a running program's memory keeps growing, in any language.

  growth.py --pid PID [--seconds N]
  growth.py [--seconds N] -- COMMAND [ARG...]

Samples the resident memory of the process and its children while you repeat the scenario, leaves out
the first third (start-up, caches filling) and compares the two halves of the rest. It tells that
memory grows, not why: a runtime may also keep freed memory for itself. Confirm with the
language's own tool. A COMMAND still running at the end is stopped; a PID never is.
Exit status: 0 stable, 1 growing, 2 not enough samples.
"""

import argparse
import os
import signal
import subprocess
import sys
import time

# Windows has no ps. This prints the same three columns, in kilobytes.
WINDOWS = ["powershell", "-NoProfile", "-Command",
           "Get-CimInstance Win32_Process | ForEach-Object { '{0} {1} {2}' -f $_.ProcessId, $_.ParentProcessId, [int64]($_.WorkingSetSize / 1KB) }"]


def resident(root):
    """Kilobytes held by `root` and its descendants, or None once it is gone."""
    done = subprocess.run(WINDOWS if os.name == "nt" else ["ps", "-A", "-o", "pid=,ppid=,rss="], capture_output=True, text=True)
    rows = [line.split() for line in done.stdout.splitlines() if line.strip()]
    size = {int(pid): int(rss) for pid, _, rss in rows}
    children = {}
    for pid, parent, _ in rows:
        children.setdefault(int(parent), []).append(int(pid))
    if not size.get(root):
        return None
    total, todo = 0, [root]
    while todo:
        pid = todo.pop()
        total += size.get(pid, 0)
        todo += children.get(pid, [])
    return total


def stop(child):
    """Stop the command with what it started: `npm start` is only the parent of the server."""
    for hard in (False, True):
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(child.pid)], capture_output=True)
        else:
            os.killpg(child.pid, signal.SIGKILL if hard else signal.SIGTERM)
        try:
            child.wait(5)
            return
        except subprocess.TimeoutExpired:
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pid", type=int)
    parser.add_argument("--seconds", type=float, default=30)
    parser.add_argument("command", nargs="*")
    args = parser.parse_args()
    if bool(args.pid) == bool(args.command):
        parser.error("give --pid or a command")
    for name in ("SIGTERM", "SIGHUP"):  # the command has its own group: it must not stay alone if this script is stopped
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), lambda *_: sys.exit(2))
    try:
        child = subprocess.Popen(args.command, stdout=subprocess.DEVNULL, start_new_session=True) if args.command else None
    except OSError as error:
        parser.error("the command does not start: %s" % error)
    samples, end = [], time.monotonic() + args.seconds
    last_end = end + 2 * args.seconds  # a busy computer gives few samples: wait for 15 of them
    try:
        while time.monotonic() < (end if len(samples) >= 15 else last_end) and not (child and child.poll() is not None):
            now = resident(child.pid if child else args.pid)
            if now is None:
                break
            samples.append(now / 1024)
            time.sleep(max(0.1, args.seconds / 60))
    finally:
        if child and child.poll() is None:
            stop(child)
    steady = samples[len(samples) // 3:]
    if len(steady) < 10:
        print("not enough samples (%d): run the scenario for longer" % len(samples))
        sys.exit(2)
    half = len(steady) // 2
    first, last = (sorted(part)[len(part) // 2] for part in (steady[:half], steady[half:]))
    grew = last - first
    growing = grew > max(2, first * 0.05)
    print("start %.1f MB, steady %.1f MB, end %.1f MB, peak %.1f MB" % (samples[0], first, last, max(samples)))
    print("%s: %+.1f MB between the two halves" % ("GROWING" if growing else "stable", grew))
    sys.exit(1 if growing else 0)


if __name__ == "__main__":
    main()
