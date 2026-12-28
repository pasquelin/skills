#!/usr/bin/env python3
"""repeat: run the same test command many times, and count what changes.

  repeat.py [--runs 20] [--seconds 60] [--jobs 1] [--junit FILE] [--keep FILE] -- COMMAND...

It stops at --runs, or when --seconds are over: the run in progress ends first. It names the tests that fail, from a
JUnit file that the command writes, or from the output. --jobs repeats in parallel: use it only if the tests share no
port, file or database. --junit needs --jobs 1. --keep writes the output of the first failure to a file.
Each run gets the variable REPEAT_RUN (1, 2, ...), useful as a seed. Exit code: 0 always passes, 1 unstable, 2 always
fails, 3 no complete run.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as xml
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from statistics import median

ANSI = re.compile(r"\x1b\[[0-9;]*m")
FAILED = [re.compile(rule, re.M) for rule in (
    r"^FAILED (\S+::[^\n]*?)(?: - .*)?$",                              # pytest
    r"^\s*--- FAIL: (\S+)",                                            # go
    r"^test (\S+) \.\.\. FAILED$",                                     # cargo
    r"^(?:FAIL|ERROR): (\S+ \([^)]*\))",                               # unittest
    r"^\s*(?:FAIL|×)\s+(\S[^\n]*? > [^\n]+?)(?:\s+\d+\s*ms)?$",        # vitest
    r"^\s*● ((?!Console|Test suite)[^\n]+ › [^\n]+)$",                 # jest
    r"^\s*\d+\) (\[[^\]]+\] › [^\n]+?)\s*─*$",                         # playwright
    r"^\s*not ok \d+ -? ?([^\n#]+)",                                   # tap
    r"^✖ ((?!failing tests)[^\n(]+) \(",                               # node --test
)]


def names(output, junit, started):
    """The names of the tests that failed in one run."""
    if junit and os.path.exists(junit) and os.path.getmtime(junit) >= started - 1:
        found = set()
        for case in xml.parse(junit).getroot().iter("testcase"):
            if case.find("failure") is not None or case.find("error") is not None:
                found.add(" ".join(filter(None, (case.get("classname"), case.get("name")))))
        return found
    text = ANSI.sub("", output)
    return {match.strip() for rule in FAILED for match in rule.findall(text)}


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=int, default=20)
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--junit")
    parser.add_argument("--keep")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("give the command after --")
    if args.junit and args.jobs > 1:
        parser.error("--junit needs --jobs 1: two runs would write the same file")
    program = shutil.which(command[0])
    if not program:
        sys.exit("repeat: command not found: %s" % command[0])
    limit = time.monotonic() + args.seconds

    def once(number):
        if number > 1 and time.monotonic() > limit:
            return None
        started, clock = time.time(), time.monotonic()
        done = subprocess.run([program, *command[1:]], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              env={**os.environ, "REPEAT_RUN": str(number)})
        output = done.stdout.decode("utf-8", "replace")
        return done.returncode, time.monotonic() - clock, output, names(output, args.junit, started) if done.returncode else set()

    with ThreadPoolExecutor(max(1, args.jobs)) as pool:
        results = [result for result in pool.map(once, range(1, args.runs + 1)) if result]
    if not results:
        print("no complete run")
        return 3
    failed = [result for result in results if result[0]]
    times = [result[1] for result in results]
    print("%d runs, %d failed (%d %%). Time: %.1f s median, %.1f to %.1f s." % (
        len(results), len(failed), round(100 * len(failed) / len(results)), median(times), min(times), max(times)))
    if len(results) < args.runs:
        print("Stopped by --seconds: %d runs of %d." % (len(results), args.runs))
    for name, count in Counter(name for result in failed for name in result[3]).most_common(30):
        print("- %d of %d: %s" % (count, len(results), name))
    unnamed = sum(not result[3] for result in failed)
    if unnamed:
        print("- %d failed runs without a test name: read the output" % unnamed)
    if failed and args.keep:
        with open(args.keep, "w", encoding="utf-8") as file:
            file.write(failed[0][2])
        print("first failure: %s" % os.path.abspath(args.keep))
    if not failed:
        print("No failure. A test that fails less than about 1 time in %d can still hide." % max(1, len(results) // 3))
        return 0
    return 1 if len(failed) < len(results) else 2


if __name__ == "__main__":
    sys.exit(main())
