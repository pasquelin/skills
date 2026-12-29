#!/usr/bin/env python3
"""checks: start the scripts of the installed skills together, and print one short summary.

  checks.py --out FOLDER [--npx] [--only SKILL]...              the whole project of the current folder
  checks.py --out FOLDER --diff FILE [--npx] [--only SKILL]...  only a diff written by quality-review

Each complete report goes to FOLDER/<skill>.md. Read a report only if its summary has leads, and open a skill only then.
With --diff, the documentation report keeps only what the diff can have caused.
FOLDER must be outside the repository. A missing skill is named and ignored. --npx lets a script download jscpd: pass
it only when the user agreed. Nothing is written in the repository.
"""

import argparse
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

SECONDS = 110
MAX_LINES = 10
# These titles describe the project. They are not leads.
FACTS = re.compile(r"^## (Shared components|Folders: files|Design tokens|The last \d+ runs|Workflow files|Real times)|\(0\)$|not checked:")
LEAD = re.compile(r"^(## |ERROR |CHECK |- CHECK |- passed only)")
# "title: advice (12)" and "CHECK code x12: what it is: advice". The report keeps the advice.
ADVICE = (re.compile(r"^([^:]+): .*?( \(\d+\))$"), re.compile(r"^((?:ERROR|CHECK) [\w-]+ x\d+: [^:,]+)[:,].*"))
SKILLS = ("quality-dead-code", "quality-design-system", "quality-flaky-tests", "quality-ci-speed", "quality-memory-leaks", "project-architecture",
          "project-security", "project-docs")
# The codes of check_docs.py that a change of code or of text can cause.
DOCS = ("dead-link,dead-anchor,dead-command,open-block,diagram-type,no-readme,new-setting,new-option,new-address,code-only,gone-name,old-path,"
        "behind,orphan,image-alt,no-title,title-jump,wall,long-sentence,diagram-large,no-visual,agent-heavy,copy")


def home(skill):
    """The folder of another skill: beside the installed link, or beside the real folder."""
    here = os.path.abspath(__file__)
    for path in (here, os.path.realpath(here)):
        folder = os.path.join(os.path.dirname(path), "..", "..", skill)
        if os.path.isdir(folder):
            return os.path.normpath(folder)
    return None


def plan(diff, npx):
    """(skill, script, arguments) for each check."""
    more = ["--npx"] if npx else []
    if not diff:
        return [("quality-dead-code", "scan.py", more), ("quality-design-system", "ui.py", []), ("quality-flaky-tests", "suspects.py", []),
                ("quality-ci-speed", "ci_times.py", []), ("quality-memory-leaks", "scan.py", []),
                ("project-architecture", "structure.py", []), ("project-security", "surface.py", []), ("project-docs", "check_docs.py", [])]
    with open(diff, encoding="utf-8", errors="replace") as file:
        text = file.read()
    base = re.search(r"^# base: (\S+)", text, re.M)
    checks = [("quality-dead-code", "scan.py", ["--diff", diff, "--no-copies", *more]), ("quality-design-system", "ui.py", ["--diff", diff]),
              ("quality-flaky-tests", "suspects.py", ["--diff", diff]), ("quality-memory-leaks", "scan.py", ["--diff", diff])]
    if base:
        checks.append(("project-docs", "check_docs.py", ["--diff", base.group(1), "--only", DOCS]))
    if re.search(r"^\+\+\+ b/\.github/workflows/", text, re.M):
        checks.append(("quality-ci-speed", "ci_times.py", ["--files"]))
    return checks


def written(diff):
    """The added lines of each file of a diff, and the words of its file names and of its removed lines."""
    added, words, name, at = {}, set(), "", 0
    old = new = 0
    with open(diff, encoding="utf-8", errors="replace") as file:
        for line in file.read().split("\n"):
            hunk = re.match(r"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
            if old > 0 or new > 0:
                if line.startswith("+"):
                    added[name].add(at)
                    new, at = new - 1, at + 1
                elif line.startswith("-"):
                    words.update(re.findall(r"[\w-]+", line[1:]))
                    old -= 1
                elif not line.startswith("\\"):
                    old, new, at = old - 1, new - 1, at + 1
            elif line.startswith(("--- ", "+++ ")):
                name = re.sub(r"^[ab]/", "", line[4:].rstrip("\t"))
                added.setdefault(name, set())
            elif hunk:
                old, at, new = int(hunk.group(1) or 1), int(hunk.group(2)), int(hunk.group(3) or 1)
    added.pop("/dev/null", None)
    return added, words


def caused(text, diff):
    """The documentation report, without what was there before the diff."""
    added, words = written(diff)
    names = {os.path.basename(name) for name in added}
    kept = []

    def ours(code, case):
        if code.startswith(("new-", "code-only", "no-readme")):
            return True
        place = re.match(r"(\S+\.mdx?):(\d+)(.*)", case)
        if place and int(place.group(2)) in added.get(place.group(1), ()):
            return True
        if code in ("wall", "long-sentence", "title-jump"):
            return False
        said = place.group(3) if place else case
        if any(os.path.basename(part.split("#")[0]) in names for part in re.findall(r"[^\s,:()]+", said)):
            return True
        return code == "gone-name" and any(part in words for part in re.findall(r"[\w-]+", said.split("(last change")[0]))

    for block in re.split(r"\n(?=\S)", text.rstrip("\n")):
        head, *cases = block.split("\n")
        match = re.match(r"((?:ERROR|CHECK|INFO) ([\w-]+)) x\d+(: .*)", head)
        if match:
            cases = [case for case in cases if ours(match.group(2), case.strip())]
            if cases:
                more = ["    and %d more" % (len(cases) - MAX_LINES)] if len(cases) > MAX_LINES else []
                kept.append("\n".join(["%s x%d%s" % (match.group(1), len(cases), match.group(3)), *cases[:MAX_LINES], *more]))
        else:
            kept.append(block)
    return "\n".join(kept) + "\n"


def short(line):
    for rule in ADVICE:
        line = rule.sub(lambda match: "".join(match.groups()), line)
    return line[:150]


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", required=True)
    parser.add_argument("--diff")
    parser.add_argument("--npx", action="store_true")
    parser.add_argument("--only", action="append", choices=SKILLS, metavar="SKILL")
    args = parser.parse_args()
    done = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True)
    if done.returncode:
        sys.exit("checks: this folder is not in a git repository")
    top, out = done.stdout.decode().strip(), os.path.abspath(args.out)
    if os.path.realpath(out).startswith(os.path.realpath(top) + os.sep):
        sys.exit("checks: --out must be outside the repository")
    os.makedirs(out, exist_ok=True)

    def run(check):
        skill, script, options = check
        folder = home(skill)
        if not folder:
            return "%s: not installed" % skill
        report = os.path.join(out, skill + ".md")
        try:
            result = subprocess.run([sys.executable, os.path.join(folder, "scripts", script), *options],
                                    cwd=top, stdin=subprocess.DEVNULL, capture_output=True, timeout=SECONDS)
        except subprocess.TimeoutExpired:
            return "%s: NOT CHECKED, more than %d s" % (skill, SECONDS)
        text = result.stdout.decode("utf-8", "replace")
        if not text.strip() or b"Traceback" in result.stderr:
            said = result.stderr.decode("utf-8", "replace").strip().split("\n")[-1]
            return "%s: %s" % (skill, "NOT CHECKED, " + said[:200] if result.returncode else "no lead")
        if diff and skill == "project-docs":
            text = caused(text, diff)
        with open(report, "w", encoding="utf-8") as file:
            file.write(text)
        lines = text.split("\n")
        leads = [short(line.lstrip("#- ")) for line in lines if LEAD.match(line) and not FACTS.search(line)]
        missed = [re.sub(r" \((not (?:checked|read): .*)\)$", r", \1", line.lstrip("# "))[:200] for line in lines if line.startswith("## ") and ("not checked:" in line or "not read:" in line)]
        head = "%s: %s" % (skill, "report of %d tokens" % (len(text) // 4) if leads else "no lead")
        shown = leads[:MAX_LINES] + (["and %d more" % (len(leads) - MAX_LINES)] if len(leads) > MAX_LINES else [])
        return "\n".join([head, *("  " + line for line in shown), *("  " + line for line in missed)])

    diff = os.path.abspath(args.diff) if args.diff else None
    checks = [check for check in plan(diff, args.npx) if not args.only or check[0] in args.only]
    print("Reports: %s" % os.path.join(out, "<skill>.md") if checks else "No check applies to this diff")
    with ThreadPoolExecutor(3) as pool:
        for summary in pool.map(run, checks):
            print(summary)


if __name__ == "__main__":
    main()
