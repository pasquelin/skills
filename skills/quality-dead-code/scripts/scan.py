#!/usr/bin/env python3
"""scan: leads on dead code and duplicates, found without a model, in any language.

  scan.py [--out FILE] [--npx] [paths...]    the whole repository; paths limit the leads, not the search for uses
  scan.py --diff FILE [--out FILE] [--npx]   only what a diff adds or leaves without a use

It counts who names each declaration: nobody, only import lines, only tests, only documentation. It also lists
names declared in several files, and twins such as `save` and `save_v2`. If jscpd is installed, in the project or on
the PATH, it adds the copies (many languages) and the dead code of JavaScript, TypeScript and Python. --npx downloads
and runs it: pass it only when the user agreed. A lead is not a proof. Nothing is written in the repository.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

MAX_LEADS = 40
MAX_BYTES = 1000000
JSCPD_SECONDS = 100
# Under this confidence, jscpd often did not resolve an import alias.
SURE = 80
# The block up to NOT_NAMES is the same as in quality-review/scripts/inventory.py. A test compares them.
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
CONSTANT = re.compile(r"^(?:export\s+|pub(?:\([a-z]+\))?\s+)?(?:const|static|let|var|val)\s+(?:mut\s+)?([A-Za-z_$][\w$]*)\s*[:=]")
SCRIPTS = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts")
CODE = (*SCRIPTS, *TYPED_FILES, ".vue", ".svelte", ".astro", ".py", ".go", ".rs", ".swift", ".kt", ".kts", ".php", ".rb", ".scala", ".lua", ".ex", ".exs", ".gd")
STYLES = (".css", ".scss", ".sass", ".less", ".styl", ".html")
PROSE = (".md", ".mdx", ".txt", ".rst", ".adoc")
# The languages where jscpd looks for dead code.
JSCPD = (*SCRIPTS, ".vue", ".svelte", ".py")
SKIPPED = re.compile(r"(^|/)(node_modules|vendor|third_party|dist|build|target|\.venv)/|\.min\.|\.map$|\.svg$|\.lock$|(^|/)(package-lock\.json|pnpm-lock\.yaml)$|[._](generated|g|pb)\.")
TESTS = re.compile(r"(^|/)(tests?|__tests__|specs?)/|[._-](test|spec)s?\.[^/]+$|(^|/)test_[^/]+$|Tests?\.(java|cs|kt|swift)$")
WORD = re.compile(r"[A-Za-z_$][\w$]*")
KEBAB = re.compile(r"\b[a-z][a-z0-9]*(?:-[a-z0-9]+)+\b")
# An import or a re-export passes a name on. It does not use it. With `as`, the name changes: the line is kept.
PASSED = re.compile(r"^[ \t]*(?:import|export)\s+(?:type\s+)?(?:[\w$]+\s*,\s*)?\{[^}]*\}(?:\s*from\s*['\"][^'\"]+['\"])?|^[ \t]*from\s+[\w.]+\s+import\s+(?:\([^)]*\)|[^\n]*)", re.M)
TWIN = re.compile(r"^(.{3,}?)_?(?:v\d+|new|old|copy|bak|backup|legacy|deprecated|orig|tmp|impl|fixed|improved|enhanced)$", re.I)
COMMON = {"run", "init", "setup", "index", "handler", "render", "default", "props", "Props", "State", "Config", "Options", "config", "options", "loader", "action", "meta", "metadata", "GET", "POST", "PUT", "PATCH", "DELETE", "load", "log", "logger", "router", "app", "App", "tests"}
# Names that a framework calls: Next.js, Nuxt, Remix, SvelteKit.
CALLED = {"metadata", "generateMetadata", "generateStaticParams", "generateImageMetadata", "generateSitemaps", "viewport", "generateViewport", "revalidate", "dynamic", "dynamicParams", "fetchCache", "runtime", "preferredRegion", "maxDuration", "middleware", "proxy", "getServerSideProps", "getStaticProps", "getStaticPaths", "ErrorBoundary", "prerender", "actions", *COMMON}
# `const Page = lazy(() => import(...))` gives a second access to a thing. It is not a second version of it.
LAZY = re.compile(r"=\s*(?:[\w.]+\(\s*)?(?:lazy|dynamic|defineAsyncComponent|loadable|import|require)\(")
HUNK = re.compile(r"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def spelled(name):
    """The same key for getUser, get_user, GetUser and get-user."""
    return re.sub(r"[_$-]", "", name).lower()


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


def declared(name, text):
    for rule in (*DECLARED, *([TYPED] if name.endswith(TYPED_FILES) else []), CONSTANT):
        match = rule.match(text)
        if match and match.group(1) not in NOT_NAMES and len(match.group(1)) > 2:
            return match.group(1)
    return None


def declarations(name, text):
    """(symbol, line, at the top level, annotated) for each declaration of a file."""
    before = ""
    for at, line in enumerate(text.split("\n"), 1):
        inside = line[:1].isspace()
        if not (inside and name.endswith(SCRIPTS)):
            symbol = declared(name, line)
            # The name of a default export, or of a global type, is free: its file is the lead.
            if symbol and not symbol.startswith("__") and not line.startswith("export default ") and not name.endswith(".d.ts"):
                yield symbol, at, not inside and not LAZY.search(line), before.startswith(("@", "#[", "[")) and "derive(" not in before
        before = line.strip() or before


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


class Uses:
    """Who names each word: code, import lines, tests or documentation."""

    def __init__(self, top, names):
        self.found = []
        self.counts = {kind: Counter() for kind in ("code", "passed", "tests", "prose")}
        self.spellings = defaultdict(set)
        self.files = 0
        self.vendored = set()
        for name in names:
            # Vendored and generated code is not judged, but it can call the code of the project.
            other = bool(SKIPPED.search(name))
            if other and (not name.endswith(CODE) or ".min." in name):
                continue
            text = text_of(top, name)
            if text is None:
                continue
            self.files += 1
            test = bool(TESTS.search(name))
            if name.endswith(CODE) and not test and not other:
                self.found += [(name, *found) for found in declarations(name, text)]
            kind = "prose" if name.endswith(PROSE) else "tests" if test else "code"
            if kind == "code":
                for match in PASSED.finditer(text):
                    if not re.search(r"\bas\b", match.group()):
                        self.counts["passed"].update(WORD.findall(match.group()))
            words = Counter(WORD.findall(text))
            if other and name.endswith(JSCPD):
                self.vendored.update(words)
            self.counts[kind].update(words)
            if kind != "prose":
                for word in [*words, *set(KEBAB.findall(text))]:
                    self.spellings[spelled(word)].add(word)
        self.times = Counter(found[1] for found in self.found)

    def lead(self, symbol, annotated):
        """Why this declaration looks dead, or None."""
        passed = self.counts["passed"][symbol]
        if self.counts["code"][symbol] - self.times[symbol] - passed > 0:
            return None
        why = "only tests use it" if self.counts["tests"][symbol] else "only imported or re-exported" if passed else "no other mention"
        others = sorted(self.spellings[spelled(symbol)] - {symbol})
        why += "; also written " + ", ".join(others[:3]) if others else ""
        why += "; annotated, a framework can call it" if annotated else ""
        return why + ("; named in the documentation" if self.counts["prose"][symbol] else "")


def jscpd_command(top, npx):
    for local in (os.path.join(top, "node_modules", ".bin", "jscpd"), shutil.which("jscpd")):
        if local and os.path.exists(local):
            return [local]
    npx = npx and shutil.which("npx")
    return [npx, "--yes", "jscpd@5"] if npx else None


def jscpd(top, command, options):
    """The report of one analysis, or the reason why there is none."""
    with tempfile.TemporaryDirectory() as folder:
        try:
            done = subprocess.run([*command, *options, "--reporters", "json", "--output", folder, "."],
                                  cwd=top, capture_output=True, timeout=JSCPD_SECONDS)
        except subprocess.TimeoutExpired:
            return "jscpd took over %d s" % JSCPD_SECONDS
        for name in os.listdir(folder):
            if name.endswith(".json"):
                with open(os.path.join(folder, name), encoding="utf-8") as file:
                    return json.load(file)
        said = (done.stderr or done.stdout).decode(errors="replace").strip().split("\n")[0]
        return "jscpd gave no report: " + said[:200]


def section(title, leads, unknown=None):
    lines = ["", "## %s (%s)" % (title, "not checked: " + unknown if unknown else len(leads))]
    lines += ["- " + lead for lead in leads[:MAX_LEADS]]
    if len(leads) > MAX_LEADS:
        lines.append("- and %d more: run again with a folder" % (len(leads) - MAX_LEADS))
    return lines


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="*")
    parser.add_argument("--diff")
    parser.add_argument("--out")
    parser.add_argument("--npx", action="store_true", help="download jscpd if it is not installed")
    parser.add_argument("--no-copies", action="store_true", help="do not search copies: another tool did it")
    args = parser.parse_args()
    top, added, removed = read_diff(args.diff) if args.diff else (None, {}, set())
    if not top:
        done = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True)
        if done.returncode:
            sys.exit("scan: this folder is not in a git repository")
        top = done.stdout.decode().strip()
    limits = [os.path.relpath(os.path.realpath(path), os.path.realpath(top)).replace(os.sep, "/") for path in args.paths]

    def wanted(name):
        return not limits or any(limit == "." or name == limit or name.startswith(limit + "/") for limit in limits)

    def touched(name, start, end, symbol=""):
        """In a review: written by the diff, or named by a line that the diff removed."""
        if not args.diff:
            return True
        stem = os.path.splitext(os.path.basename(name))[0]
        return any(start <= at <= end for at in added.get(name, ())) or (symbol or stem) in removed

    command = jscpd_command(top, args.npx)
    with ThreadPoolExecutor(2) as pool:
        dead = copies = "jscpd is not installed"
        if command:
            dead = pool.submit(jscpd, top, command, ["--dead-code", "--dead-code-categories", "all"])
        if command and not args.no_copies:
            copies = pool.submit(jscpd, top, command, ["--ignore-identifiers", "--similarity", "--min-tokens", "40", "--min-lines", "5", "--workers", "2"])
        uses = Uses(top, listed(top, everything=True))
        if command:
            dead = dead.result()
        copies = copies if isinstance(copies, str) else copies.result()

    unused, places, keys = [], defaultdict(list), defaultdict(set)
    for name, symbol, at, outer, annotated in uses.found:
        if outer:
            places[symbol].append((name, at))
            keys[spelled(symbol)].add(symbol)
        why = uses.lead(symbol, annotated)
        if why and symbol not in CALLED and wanted(name) and touched(name, at, at, symbol):
            unused.append("%s:%d  %s: %s" % (name, at, symbol, why))

    same, twins = [], []
    for symbol, where in sorted(places.items()):
        if not any(wanted(name) and touched(name, at, at, symbol="\0") for name, at in where):
            continue
        shown = ", ".join("%s:%d" % place for place in where[:5])
        if len({name for name, _ in where}) > 1 and symbol not in CALLED and not symbol.isupper() and re.search(r"[a-z_][A-Z]|^[A-Z]|_|.{8}", symbol):
            # Two authors rarely find the same long name by chance: the longest first.
            same.append("%s: %s%s" % (symbol, shown, " and %d more" % (len(where) - 5) if len(where) > 5 else ""))
        match = TWIN.match(symbol)
        folders = {os.path.dirname(name) for name, _ in where}
        for base in sorted(keys.get(spelled(match.group(1)), ())) if match else []:
            near = [place for place in places[base] if os.path.dirname(place[0]) in folders]
            if near and base[0] == symbol[0]:
                twins.append("%s (%s) beside %s (%s:%d)" % (symbol, shown, base, *near[0]))

    same.sort(key=lambda lead: -lead.index(":"))
    unsure, in_tests, by_vendor = 0, 0, 0
    tool, tool_error = [], dead if isinstance(dead, str) else None
    for found in [] if tool_error else dead.get("findings", []):
        name, start, end = os.path.normpath(found["path"]).replace(os.sep, "/"), found["start"]["line"], found["end"]["line"]
        if SKIPPED.search(name) or not wanted(name) or not touched(name, start, end, found.get("name")):
            continue
        if found.get("name") in uses.vendored:
            # jscpd does not read vendored and generated code.
            by_vendor += 1
        elif found["confidence"] < SURE:
            unsure += 1
        else:
            tool.append("%s:%d  %s, confidence %s: %s" % (name, start, found["category"], found["confidence"], found["message"]))
    pairs, pairs_error = [], copies if isinstance(copies, str) else None
    for clone in [] if pairs_error else copies.get("duplicates", []):
        ends = [(os.path.normpath(end["name"]).replace(os.sep, "/"), end["start"], end["end"]) for end in (clone["firstFile"], clone["secondFile"])]
        if all(end[0].endswith((*CODE, *STYLES)) and not SKIPPED.search(end[0]) for end in ends) and any(wanted(end[0]) and touched(*end, symbol="\0") for end in ends):
            if any(TESTS.search(end[0]) for end in ends):
                in_tests += 1
                continue
            pairs.append((clone.get("lines", 0), " ~ ".join("%s:%s-%s" % end for end in ends)))

    lines = ["# Leads in %s" % top, "%d files read. A lead is not a proof." % uses.files]
    lines += section("Declarations without a use", unused)
    lines += section("Dead code found by jscpd (JavaScript, TypeScript, Python)", tool, tool_error)
    lines += ["- not listed: %d with a confidence under %d" % (unsure, SURE)] if unsure else []
    lines += ["- not listed: %d that vendored or generated code names" % by_vendor] if by_vendor else []
    lines += [] if args.no_copies else section("Copies", ["%d lines: %s" % pair for pair in sorted(pairs, reverse=True)], pairs_error)
    lines += ["- not listed: %d in tests" % in_tests] if in_tests else []
    lines += section("Same name in several files", same)
    lines += section("Twins", twins)
    text = "\n".join(lines) + "\n"
    if not args.out:
        print(text, end="")
        return
    with open(args.out, "w", encoding="utf-8") as file:
        file.write(text)
    print("wrote %s" % os.path.abspath(args.out))
    print("\n".join("  " + line[3:] for line in lines if line.startswith("## ")))


if __name__ == "__main__":
    main()
