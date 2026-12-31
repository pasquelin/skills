#!/usr/bin/env python3
"""inventory: what a diff adds, and what it copies, found without a model.

  inventory.py --diff FILE --out FILE [--npx]
  inventory.py --diff FILE --size      print only the size of the code

Reads a diff written by session-diff.py and writes:
  - each function, type or component it adds, with the files that already declare that name;
  - the copies it brings, renamed ones included, found by jscpd over the whole repository;
  - the colours written by hand in its added lines;
  - the checks that it weakens: skipped or deleted tests, fewer assertions, silenced errors, lower limits.
It prints the size of the code: lines and characters, without tests, comments, blank lines, documents and settings.
Text inside a code file counts.
Characters show when lines were only packed together.
jscpd is used when installed, in the project or on the PATH. --npx downloads and runs it:
pass it only when the user agreed. Nothing is written in the repository.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

MAX_SYMBOLS = 120
MAX_CLONES = 40
MAX_COLOURS = 20
MAX_WEAK = 30
JSCPD_SECONDS = 180
HUNK = re.compile(r"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
WORDS = r"(?:(?:export|default|public|private|protected|internal|static|final|abstract|async|open|override|sealed|data|pub(?:\([a-z]+\))?|unsafe|partial|virtual|suspend|inline|readonly|declare|extern)\s+)*"
DECLARED = [re.compile(r"^\s*" + WORDS + tail) for tail in (
    r"(?:function\*?|def|fn|fun|class|interface|struct|enum|trait|protocol|record|module|mixin)\s+(?:self\.)?([A-Za-z_$][\w$]*)",
    r"func\s+(?:\([^)]*\)\s*)?([A-Za-z_]\w*)",
    r"type\s+([A-Za-z_$][\w$]*)\s*(?:<[^=]*>)?\s*(?:=|struct|interface)",
    r"(?:const|let|var|val)\s+([A-Za-z_$][\w$]*)\s*(?::[^=]+)?=\s*(?:async\s*)?(?:function|\([^)]*\)\s*(?::[^=]+)?=>|[\w$]+\s*=>|(?:React\.)?(?:memo|forwardRef)\b|styled\b)",
    r"(?:const|let|var|val)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:<[^>]*>)?\($",
)]
# A typed method or function (Java, C#, C, C++, Dart): `type name(...) {`.
TYPED = re.compile(r"^\s*" + WORDS + r"[A-Za-z_][\w:<>,\[\]*&?. ]*\s[*&]?([A-Za-z_]\w*)\s*\([^;]*\)\s*(?:const\s*)?(?:throws [\w., ]+)?\{?\s*$")
TYPED_FILES = (".java", ".cs", ".c", ".h", ".cc", ".cpp", ".hpp", ".m", ".mm", ".dart")
NOT_NAMES = {"if", "for", "while", "switch", "catch", "return", "else", "new", "do", "try", "constructor", "main"}
COLOUR = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b(?!-)|\b(?:rgb|hsl)a?\(\s*[\d.]")
STYLED = (".css", ".scss", ".sass", ".less", ".styl", ".tsx", ".jsx", ".vue", ".svelte", ".html", ".swift", ".kt", ".dart", ".xaml")
SCRIPTS = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts", ".vue", ".svelte")
TESTS = re.compile(r"(^|/)(tests?|__tests__|specs?)/|[._-](test|spec)s?\.[^/]+$|(^|/)test_[^/]+$|Tests?\.(java|cs|kt|swift)$")
SILENCED = re.compile(r"eslint-disable|oxlint-disable|biome-ignore|@ts-(?:ignore|expect-error|nocheck)|\bas any\b|#\s*(?:noqa|type:\s*ignore|nosec|pragma: no cover)|//\s*nolint|#!?\[allow\(|@SuppressWarnings|@Suppress\(|rubocop:disable|swiftlint:disable|istanbul ignore|v8 ignore")
SKIPPED_TEST = re.compile(r"\b(?:it|test|describe|suite)\.(?:skip|only|todo|fixme)\b|\bx(?:it|describe|test)\(|@pytest\.mark\.(?:skip|xfail)|@unittest\.skip|@Disabled\b|@Ignore\b|\bt\.Skip\(|#\[ignore")
SOFT_COMMAND = re.compile(r"--no-verify|\|\|\s*true\b|continue-on-error:\s*true|--passWithNoTests|--max-warnings[ =]+[1-9]")
ASSERTED = re.compile(r"\bexpect\w*\(|\bassert\w*[!.( ]|\.should\b|XCTAssert\w*\(")
CHECK_FILES = re.compile(r"(^|/)(\.?(?:eslint|oxlint|jest|vitest|playwright|stylelint|prettier|biome|codecov|sonar|dependency-cruiser)[^/]*|tsconfig[^/]*|pyproject\.toml|setup\.cfg|tox\.ini|knip[^/]*)$")
LIMIT = re.compile(r"^\s*['\"]?([\w/@.-]+)['\"]?\s*[:=]\s*\[?\s*['\"]?(error|warn|off|true|false|\d+(?:\.\d+)?)\b")
PROSE = (".md", ".mdx", ".txt", ".rst", ".json", ".yaml", ".yml", ".toml", ".svg", ".xml")

COMMENT = re.compile(r"\s*(?://|/\*|\*[\s/]|\*$|#\s|#$|#!|--\s|<!--)")


def read(path):
    """The diff's repository and base, and its added and removed lines as (file, line, text)."""
    with open(path, encoding="utf-8", errors="replace") as file:
        lines = file.read().split("\n")
    top = base = name = before = None
    added, removed = [], []
    old = new = at = 0
    for line in lines:
        if old or new:
            if line.startswith("+"):
                added.append((name, at, line[1:]))
                new, at = new - 1, at + 1
            elif line.startswith("-"):
                removed.append((name, at, line[1:]))
                old -= 1
            elif not line.startswith("\\"):
                old, new, at = old - 1, new - 1, at + 1
            continue
        if line.startswith("# repository: "):
            top = line[len("# repository: "):]
        elif line.startswith("# base: "):
            base = line[len("# base: "):]
        elif line.startswith("# objects: "):
            os.environ["GIT_ALTERNATE_OBJECT_DIRECTORIES"] = line[len("# objects: "):]
        elif line.startswith("--- "):
            before = re.sub(r"^a/", "", line[4:].rstrip("\t"))
        elif line.startswith("+++ "):
            name = re.sub(r"^b/", "", line[4:].rstrip("\t"))
            name = before if name == "/dev/null" else name
        else:
            hunk = HUNK.match(line)
            if hunk:
                old, at, new = int(hunk.group(1) or 1), int(hunk.group(2)), int(hunk.group(3) or 1)
    if not top or not base:
        sys.exit("inventory: %s was not written by session-diff.py" % path)
    return top, base, added, removed


def declared(name, text):
    for rule in (*DECLARED, *([TYPED] if name.endswith(TYPED_FILES) else [])):
        match = rule.match(text)
        if match and match.group(1) not in NOT_NAMES and len(match.group(1)) > 2:
            return match.group(1)
    return None


def symbols(added, removed):
    """The declarations added, without those only moved or edited."""
    gone = {declared(name, text) for name, _, text in removed}
    seen = {}
    for name, at, text in added:
        if name.endswith(PROSE):
            continue
        if name.endswith(SCRIPTS[:8]) and text[:1].isspace():
            continue  # local to a function: nobody else could have reused it
        found = declared(name, text)
        if found and found not in gone:
            seen.setdefault((name, found), at)
    return [(name, at, found) for (name, found), at in seen.items()]


def weakened(top, added, removed):
    """What the diff does to the checks that protect the project."""
    out = []
    for name, at, text in added:
        if name.endswith((".md", ".mdx", ".txt", ".rst")):
            continue
        for title, rule in (("silences a check", SILENCED), ("skips tests", SKIPPED_TEST), ("hides a failure", SOFT_COMMAND)):
            if rule.search(text):
                out.append("- %s: %s:%d  %s" % (title, name, at, text.strip()[:90]))
    tests = sorted({name for name, _, _ in removed if TESTS.search(name)})
    for name in tests:
        less = sum(1 for n, _, t in removed if n == name and ASSERTED.search(t)) - sum(1 for n, _, t in added if n == name and ASSERTED.search(t))
        if not os.path.exists(os.path.join(top, name)):
            out.append("- deletes a test file: %s" % name)
        elif less > 0:
            out.append("- %d fewer assertions: %s" % (less, name))
    order = {"off": 0, "false": 0, "warn": 1, "error": 2, "true": 2}
    value = lambda word: order.get(word, None) if word in order else float(word)
    old = {}
    for name, _, text in removed:
        match = LIMIT.match(text) if CHECK_FILES.search(name) else None
        if match:
            old[(name, match.group(1))] = match.group(2)
    for name, at, text in added:
        match = LIMIT.match(text) if CHECK_FILES.search(name) else None
        was = old.get((name, match.group(1))) if match else None
        if was and (was in order) == (match.group(2) in order) and value(match.group(2)) < value(was):
            out.append("- lowers a limit: %s:%d  %s: %s -> %s" % (name, at, match.group(1), was, match.group(2)))
    return out


def size(lines):
    """The lines and characters of code among `lines`."""
    code = [text.strip() for name, _, text in lines
            if text.strip() and not name.endswith(PROSE) and not TESTS.search(name) and not COMMENT.match(text)]
    return len(code), sum(map(len, code))


def elsewhere(top, base, symbol):
    """The files that declared this name before the work started."""
    done = subprocess.run(["git", "grep", "-n", "-w", "-F", "-I", "-e", symbol, base], cwd=top, capture_output=True)
    files = []
    for line in done.stdout.decode(errors="replace").split("\n"):
        parts = line.split(":", 3)
        if len(parts) == 4 and declared(parts[1], parts[3]) == symbol:
            files.append("%s:%s" % (parts[1], parts[2]))
    return files


def jscpd_command(top, npx):
    for local in (os.path.join(top, "node_modules", ".bin", "jscpd"), shutil.which("jscpd")):
        if local and os.path.exists(local):
            return [local]
    return ["npx", "--yes", "jscpd@5"] if npx and shutil.which("npx") else None


def clones(top, base, added, npx):
    """The copies the diff brings, or None and the reason they are not known."""
    command = jscpd_command(top, npx)
    if not command:
        return None, "jscpd is not installed"
    with tempfile.TemporaryDirectory() as folder:
        report = os.path.join(folder, "jscpd-report.json")
        # The baseline makes a worktree. Some agents forbid it: then all the copies are read, and filtered below.
        for baseline in (["--baseline-from-ref", base, "--new-only"], []):
            try:
                done = subprocess.run(
                    [*command, *baseline, "--ignore-identifiers", "--similarity",
                     "--min-tokens", "40", "--min-lines", "5", "--workers", "2", "--reporters", "json",
                     "--output", folder, "."],
                    cwd=top, capture_output=True, timeout=JSCPD_SECONDS)
            except subprocess.TimeoutExpired:
                return None, "jscpd took over %d s" % JSCPD_SECONDS
            if os.path.exists(report):
                break
        if not os.path.exists(report):
            why = (done.stderr or done.stdout).decode(errors="replace").strip().split("\n")[0]
            return None, "jscpd failed: " + why[:200]
        with open(report, encoding="utf-8") as file:
            found = json.load(file).get("duplicates", [])
    written = {}
    for name, at, _ in added:
        written.setdefault(name, []).append(at)
    pairs = []
    for clone in found:
        ends = [(os.path.normpath(end["name"]), end["start"], end["end"]) for end in (clone["firstFile"], clone["secondFile"])]
        # Kept when the diff wrote most of one side: a clone only brushed by an edit was there before.
        if any(2 * sum(start <= at <= end for at in written.get(name, ())) > end - start for name, start, end in ends):
            pairs.append((clone.get("lines", 0), " ~ ".join("%s:%s-%s" % end for end in ends)))
    return sorted(pairs, reverse=True), None


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--diff", required=True)
    parser.add_argument("--out")
    parser.add_argument("--size", action="store_true", help="print only the size of the code")
    parser.add_argument("--npx", action="store_true", help="download jscpd if it is not installed")
    args = parser.parse_args()
    if not args.out and not args.size:
        parser.error("--out or --size is needed")
    top, base, added, removed = read(args.diff)
    (more, wide), (less, narrow) = size(added), size(removed)
    print("code: +%d -%d lines, net %+d lines, %+d characters" % (more, less, more - less, wide - narrow))
    if args.size:
        return
    every = symbols(added, removed)
    new = [symbol for symbol in every if not TESTS.search(symbol[0])]
    helpers = [symbol for symbol in every if TESTS.search(symbol[0])]
    copies, unknown = clones(top, base, added, args.npx)
    colours = [(name, at, text.strip()[:100]) for name, at, text in added if name.endswith(STYLED) and COLOUR.search(text)]

    lines = ["# Inventory of %s" % os.path.abspath(args.diff), "", "## New symbols (%d)" % len(new)]
    files = {}
    for name, at, symbol in new[:MAX_SYMBOLS]:
        known = elsewhere(top, base, symbol)
        if known:
            lines.append("- %s  %s:%d  ALREADY DECLARED in %s" % (symbol, name, at, ", ".join(known[:4])))
        else:
            files.setdefault(name, []).append("%s:%d" % (symbol, at))
    lines += ["- %s  %s" % (name, ", ".join(found)) for name, found in files.items()]
    if len(new) > MAX_SYMBOLS:
        lines.append("- and %d more, not listed: read the diff" % (len(new) - MAX_SYMBOLS))
    if helpers:
        lines += ["", "## New test helpers (%d)" % len(helpers),
                  ", ".join("%s (%s:%d)" % (symbol, name, at) for name, at, symbol in helpers[:MAX_SYMBOLS])]
    lines += ["", "## Copies (%s)" % ("not checked: " + unknown if unknown else len(copies))]
    lines += ["- %d lines: %s" % pair for pair in (copies or [])[:MAX_CLONES]]
    if copies and len(copies) > MAX_CLONES:
        lines.append("- and %d smaller ones" % (len(copies) - MAX_CLONES))
    lines += ["", "## Colours written by hand (%d)" % len(colours)]
    lines += ["- %s:%d  %s" % colour for colour in colours[:MAX_COLOURS]]
    weak = weakened(top, added, removed)
    lines += ["", "## Weakened checks (%d)" % len(weak), *weak[:MAX_WEAK]]
    if len(weak) > MAX_WEAK:
        lines.append("- and %d more" % (len(weak) - MAX_WEAK))
    with open(args.out, "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")
    print("wrote %s" % os.path.abspath(args.out))
    print("  %d new symbols, %s, %d hand-written colours, %d weakened checks" % (
        len(new), "copies not checked (%s)" % unknown if unknown else "%d copies" % len(copies), len(colours), len(weak)))


if __name__ == "__main__":
    main()
