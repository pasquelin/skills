#!/usr/bin/env python3
"""First map of a project: size, entry points, tests, files that change the most. It reads only.

  map_project.py [project] [--months 6] [--top 10] [--json]

It gives no names of persons. Exit code: 0, 2 for an error of use.
Python 3.8+, no dependency. macOS, Linux, Windows.
"""
import argparse
import collections
import json
import os
import re
import subprocess
import sys

LANGUAGES = {
    ".ts": "TypeScript", ".tsx": "TypeScript", ".mts": "TypeScript", ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".vue": "Vue", ".svelte": "Svelte", ".py": "Python", ".rs": "Rust", ".go": "Go", ".java": "Java", ".kt": "Kotlin", ".swift": "Swift", ".m": "Objective-C",
    ".c": "C", ".h": "C/C++ header", ".cc": "C++", ".cpp": "C++", ".hpp": "C++", ".cs": "C#", ".rb": "Ruby", ".php": "PHP", ".dart": "Dart", ".scala": "Scala",
    ".ex": "Elixir", ".exs": "Elixir", ".lua": "Lua", ".sh": "Shell", ".ps1": "PowerShell", ".sql": "SQL", ".wgsl": "Shader", ".glsl": "Shader", ".hlsl": "Shader",
    ".metal": "Shader", ".css": "CSS", ".scss": "CSS", ".html": "HTML", ".tf": "Terraform", ".zig": "Zig",
}
MANIFESTS = {"package.json", "Cargo.toml", "pyproject.toml", "requirements.txt", "go.mod", "pom.xml", "build.gradle", "build.gradle.kts", "Gemfile", "composer.json",
             "pubspec.yaml", "Package.swift", "CMakeLists.txt", "Dockerfile", "docker-compose.yml", "compose.yaml", "compose.yml", "mix.exs", "deno.json"}
SKIP = re.compile(r"(^|/)(node_modules|vendor|vendors|third_party|dist|build|target|out|\.git|\.venv|venv|Pods|graphify-out|worktrees|\.worktrees|__pycache__|generated|\.next)/")
MADE = re.compile(r"\.min\.|\.d\.ts$|\.generated\.|\.g\.dart$|_pb2?\.|\.lock$|-lock\.")
TEST = re.compile(r"(^|/)(tests?|__tests__|spec|e2e|bench|benches)/|(\.|_|-)(test|spec)s?\.|(^|/)test_|Tests?\.(java|kt|cs|swift)$")
ENTRY = re.compile(r"(^|/)(main|index|server|app|cli|lib|mod|manage|wsgi|asgi|worker|program)\.(ts|tsx|js|mjs|py|rs|go|java|kt|swift|cs|rb|php|dart|c|cpp)$|(^|/)src/bin/", re.I)
MARKS = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b")


def git(top, *args):
    try:
        done = subprocess.run(["git", "-C", top, "-c", "core.quotepath=off", *args], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=50)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout.decode("utf-8", "replace") if done.returncode == 0 else None


def files_of(top):
    listed = git(top, "ls-files", "-z")
    if listed is not None:
        return [f for f in listed.split("\0") if f]
    found = []
    for here, dirs, files in os.walk(top):
        dirs[:] = [d for d in dirs if not SKIP.search(d + "/")]
        found += [os.path.relpath(os.path.join(here, f), top).replace(os.sep, "/") for f in files]
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", nargs="?", default=".")
    parser.add_argument("--months", type=int, default=6)
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--json", action="store_true")
    options = parser.parse_args()
    top = os.path.abspath(options.project)
    if not os.path.isdir(top):
        parser.error(f"{top} is not a folder")

    everything = files_of(top)
    lines, code, tests, marks, off = {}, collections.Counter(), collections.Counter(), collections.Counter(), []
    folders = collections.Counter()
    for name in everything:
        language = LANGUAGES.get(os.path.splitext(name)[1].lower())
        if not language or SKIP.search(name) or MADE.search(name):
            continue
        try:
            path = os.path.join(top, name)
            if os.path.islink(path) or os.path.getsize(path) > 3_000_000:
                continue
            with open(path, encoding="utf-8", errors="replace") as file:
                text = file.read()
        except OSError:
            continue
        size = text.count("\n") + 1
        lines[name] = size
        is_test = bool(TEST.search(name))
        (tests if is_test else code)[language] += size
        parts = name.split("/")
        folders["/".join(parts[:2]) if len(parts) > 2 else parts[0] if len(parts) > 1 else "."] += size
        for mark in MARKS.findall(text):
            marks[mark] += 1
        if is_test:
            count = len(re.findall(r"\b(?:it|test|describe)\.(?:skip|only|todo)\b|\bx(?:it|describe)\(|@(?:unittest\.|pytest\.mark\.)?skip\b|#\[ignore|@Disabled|t\.Skip\(", text))
            if count:
                off.append((count, name))

    manifests = [f for f in everything if os.path.basename(f) in MANIFESTS and not SKIP.search(f)]
    entries = sorted((f for f in lines if ENTRY.search(f) and not TEST.search(f)), key=lambda f: (f.count("/"), f))
    ci = [f for f in everything if f.startswith(".github/workflows/") or os.path.basename(f) in (".gitlab-ci.yml", "Jenkinsfile", "azure-pipelines.yml")]
    decisions = [f for f in everything if re.search(r"(^|/)(adrs?|decisions?|rfcs?)(/|\.md$)|(^|/)(ARCHITECTURE|DECISIONS)\.md$", f, re.I) and f.endswith(".md")]

    changes, fixes, pairs, state = collections.Counter(), collections.Counter(), collections.Counter(), {}
    log = git(top, "log", f"--since={options.months}.months", "--no-merges", "--format=%x01%ae%x02%s", "--relative", "--name-only")
    if log:
        commits = log.split("\x01")[1:]
        authors = collections.Counter()
        for commit in commits:
            head, _, body = commit.partition("\n")
            author, _, subject = head.partition("\x02")
            authors[author] += 1
            touched = [f for f in body.split("\n") if f in lines]
            changes.update(touched)
            if re.search(r"\b(fix|bug|hotfix|regression|revert|corrig\w*|correcti\w*)", subject, re.I):
                fixes.update(touched)
            own = [f for f in touched if not TEST.search(f)]
            if 2 <= len(own) <= 12:
                pairs.update((a, b) for i, a in enumerate(sorted(own)) for b in sorted(own)[i + 1:] if os.path.dirname(a) != os.path.dirname(b))
        first = (git(top, "log", "--reverse", "--format=%cs") or "").split("\n")[0]
        state = {"commits": len(commits), "authors": len(authors), "largest_share": round(100 * max(authors.values()) / len(commits)) if commits else 0, "first_commit": first}
    # Changes and size together: where a defect is the most probable, and the most expensive.
    hot = sorted(((n * lines[f], n, fixes[f], f) for f, n in changes.items() if not TEST.search(f)), reverse=True)[:options.top]
    large = sorted(((n, f) for f, n in lines.items() if n > 800 and not TEST.search(f)), reverse=True)[:options.top]
    together = [(n, a, b) for (a, b), n in pairs.most_common(5) if n >= 5]

    result = {
        "files": len(everything), "code": dict(code.most_common()), "tests": dict(tests.most_common()), "folders": dict(folders.most_common(12)), "manifests": manifests, "entries": entries,
        "ci": ci, "decisions": decisions, "history": state, "hot": [{"file": f, "changes": n, "fixes": x, "lines": lines[f]} for _, n, x, f in hot],
        "large": [{"file": f, "lines": n} for n, f in large], "together": together, "marks": dict(marks), "disabled_tests": sum(n for n, _ in off),
    }
    if options.json:
        print(json.dumps(result, ensure_ascii=False, indent=1))
        return 0

    def short(items, most=8):
        items = list(items)
        return ", ".join(items[:most]) + (f" … ({len(items)})" if len(items) > most else "") if items else "none"
    total, tested = sum(code.values()), sum(tests.values())
    print(f"{len(everything)} files, {total} lines of code, {tested} lines of tests ({tested / total if total else 0:.1f} for each line of code). Copied and generated code left out")
    print("languages: " + short((f"{k} {v}" for k, v in code.most_common()), 8))
    print("folders: " + short((f"{k} {v}" for k, v in folders.most_common()), 12))
    print("manifests: " + short(manifests))
    print("possible entry points: " + short(entries, 12))
    print(f"CI: {short(ci, 5)}")
    print(f"decisions: {short(decisions, 5)}")
    if state:
        print(f"history: since {state['first_commit']}; in {options.months} months {state['commits']} commits, {state['authors']} authors, the first one made {state['largest_share']} %")
    else:
        print(f"history: no commit in {options.months} months, or no git")
    if hot:
        print("change the most x size (changes, corrections, lines):")
        for _, n, x, f in hot:
            print(f"    {n:4} {x:4} {lines[f]:6}  {f}")
    if large:
        print("very large: " + short((f"{f} {n}" for n, f in large), 6))
    if together:
        print("often changed together, in two folders: " + "; ".join(f"{a} + {b} ({n})" for n, a, b in together))
    print("marks: " + short(f"{k} {v}" for k, v in marks.items()) + f"; tests disabled: {result['disabled_tests']}" + (f" (first: {max(off)[1]})" if off else ""))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
