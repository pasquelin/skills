#!/usr/bin/env python3
"""suspects: lines of tests that can make a result change from one run to the next.

  suspects.py [--diff FILE]

It reads the test files and the settings of the test tools of the repository; --diff keeps the lines that a diff adds.
A suspect is not a proof: repeat the test. Nothing is modified.
"""

import argparse
import os
import re
import subprocess
import sys
from collections import defaultdict

MAX_BYTES = 1000000
MAX_LEADS = 25
TESTS = re.compile(r"(^|/)(tests?|__tests__|specs?)/|[._-](test|spec)s?\.[^/]+$|(^|/)test_[^/]+$|Tests?\.(java|cs|kt|swift)$")
SKIPPED = re.compile(r"(^|/)(node_modules|vendor|third_party|dist|build|target|\.venv)/|\.min\.|\.map$|\.svg$|\.lock$|(^|/)(package-lock\.json|pnpm-lock\.yaml)$|[._](generated|g|pb)\.")
HUNK = re.compile(r"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
WORD = re.compile(r"[A-Za-z_$][\w$]*")
SETTINGS = re.compile(r"(^|/)(playwright|vitest|jest|cypress|karma|wdio)[\w.-]*\.(ts|js|mjs|cjs|json)$|(^|/)(pytest\.ini|pyproject\.toml|setup\.cfg|tox\.ini|nextest\.toml)$|^\.github/workflows/")
CODE = re.compile(r"\.(jsx?|tsx?|mjs|cjs|mts|cts|py|rb|go|rs|java|kt|swift|php|cs|dart|exs?|scala)$")
SUSPECTS = [(title, re.compile(rule)) for title, rule in (
    ("fixed wait: wait for the event or the state", r"\bsleep\(|waitForTimeout\(|\bdelay\(\s*\d|setTimeout\([^,]*,\s*\d{2,}|Thread\.sleep|time\.Sleep|cy\.wait\(\s*\d|Task\.sleep"),
    ("real time: give the clock to the code, or stop it", r"\bDate\.now\(\)|new Date\(\)|datetime\.(?:now|utcnow|today)\(|date\.today\(|time\.time\(\)|time\.Now\(\)|Instant::now|SystemTime::now|LocalDate(?:Time)?\.now\(\)|DateTime\.(?:Now|UtcNow)|\bDate\(\)|performance\.now\("),
    ("chance: fix the seed", r"Math\.random\(|\brandom\.(?:random|randint|choice|shuffle|sample|uniform)\(|rand\.(?:Int|Float|Intn)|thread_rng|\brand\(\)|uuid4\(\)|randomUUID\(|faker\."),
    ("real network: use a local server or a recorded answer", r"(?:fetch|get|post|request|goto|urlopen|open)\(\s*[\"'`]https?://(?!localhost|127\.|\[::1\]|example\.|[\w.-]*\.(?:test|local|invalid)\b)"),
    ("fixed port: ask for port 0", r"\.listen\(\s*[1-9]\d{3}|localhost:[1-9]\d{3}|127\.0\.0\.1:[1-9]\d{3}|\bport\s*[:=]\s*[1-9]\d{3}\b"),
    ("shared place on the disk: one temporary folder for each test", r"[\"'`]/tmp/[\w.-]"),
    ("limit of time in an assertion: it depends on the load of the machine", r"(?:elapsed|duration|took|\bms\b)[^\n]{0,30}(?:toBeLessThan|assertLess|<\s*\d)|toBeLessThan\([^)]*\)[^\n]*\bms\b"),
    ("new try: it hides an unstable test", r"\bretries\s*[:=]\s*(?:[1-9]|[^,\n]*[?:]\s*[1-9])|retryTimes\(|--reruns|--retries|@flaky|flaky\(|nick-fields/retry|\bretry\s*[:=]\s*[1-9]"),
    ("test out of service", r"\b(?:it|test|describe|context)\.(?:skip|only|fixme|todo)\b|\bx(?:it|describe)\(|@(?:unittest|pytest\.mark)\.skip|@(?:Disabled|Ignore)\b|#\[ignore|\bt\.Skip\("),
)]


def listed(top, everything=False):
    done = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=top, capture_output=True, check=True)
    return sorted({name for name in done.stdout.decode("utf-8", "surrogateescape").split("\0") if name and (everything or not SKIPPED.search(name))})


def text_of(top, name):
    path = os.path.join(top, name)
    try:
        if os.path.islink(path) or os.path.getsize(path) > MAX_BYTES:
            return None
        with open(path, "rb") as file:
            data = file.read()
    except OSError:
        return None
    return None if b"\0" in data[:8000] else data.decode("utf-8", "replace")


def read_diff(path):
    """The repository, the added lines of each file, and the words of the removed lines."""
    top, name, added, removed = None, None, defaultdict(set), set()
    old = new = at = 0
    with open(path, encoding="utf-8", errors="replace") as file:
        for line in file.read().split("\n"):
            if old > 0 or new > 0:
                if line.startswith("+"):
                    added[name].add(at)
                    new, at = new - 1, at + 1
                elif line.startswith("-"):
                    removed.update(WORD.findall(line[1:]))
                    old -= 1
                elif not line.startswith("\\"):
                    old, new, at = old - 1, new - 1, at + 1
            elif line.startswith("# repository: "):
                top = line[len("# repository: "):]
            elif line.startswith("+++ "):
                name = line[4:].rstrip("\t")
                name = name[2:] if name.startswith("b/") else name
            else:
                hunk = HUNK.match(line)
                if hunk:
                    old, at, new = int(hunk.group(1) or 1), int(hunk.group(2)), int(hunk.group(3) or 1)
    return top, added, removed


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--diff")
    args = parser.parse_args()
    top, added, _ = read_diff(args.diff) if args.diff else (None, {}, set())
    if not top:
        done = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True)
        if done.returncode:
            sys.exit("suspects: this folder is not in a git repository")
        top = done.stdout.decode().strip()
    found, tests = defaultdict(list), 0
    for name in listed(top):
        test = bool(TESTS.search(name) and CODE.search(name))
        tests += test
        if not test and not SETTINGS.search(name) or args.diff and name not in added:
            continue
        for at, line in enumerate((text_of(top, name) or "").split("\n"), 1):
            if args.diff and at not in added[name] or line.lstrip().startswith(("//", "* ", "# ")):
                continue
            for title, rule in SUSPECTS if test else [suspect for suspect in SUSPECTS if suspect[0].startswith("new try")]:
                if rule.search(line):
                    found[title].append("%s:%d  %s" % (name, at, line.strip()[:110]))
    print("%d test files. A suspect is not a proof." % tests)
    for title, _ in SUSPECTS:
        if found[title]:
            print("\n## %s (%d)" % (title, len(found[title])))
            print("\n".join("- " + lead for lead in found[title][:MAX_LEADS]))
            if len(found[title]) > MAX_LEADS:
                print("- and %d more" % (len(found[title]) - MAX_LEADS))
    if not any(found.values()):
        print("No suspect line found.")


if __name__ == "__main__":
    main()
