#!/usr/bin/env python3
"""What an AI agent finds when it starts in a project. It reads only.

  check_setup.py [project] [--json]

A token is counted as 4 characters. Exit code: 0, 1 if there is an ERROR, 2 for an error of use.
Python 3.8+, no dependency. macOS, Linux, Windows.
"""
import argparse
import json
import os
import re
import subprocess
import sys

ROOTS = ("AGENTS.md", "CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md", ".cursorrules", ".windsurfrules")
NAMES = {"AGENTS.md", "CLAUDE.md", "GEMINI.md"}
SKIP = {".git", "node_modules", "target", "dist", "build", "vendor", ".venv", "venv", "worktrees", ".worktrees", "__pycache__", "Pods"}
SECRET = re.compile(r"\b(?:sk-[A-Za-z0-9_\-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY)")
VAGUE = re.compile(r"clean code|best practices?|high[- ]quality|be careful|code propre|bonnes pratiques|sois prudent|senior (?:engineer|developer)", re.I)


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as file:
            return file.read()
    except OSError:
        return ""


def git(top, *args):
    try:
        done = subprocess.run(["git", "-C", top, *args], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout.decode("utf-8", "replace") if done.returncode == 0 else None


def whole(path, top, seen, missing):
    """The text with its imports (@file), as the agent loads it."""
    real = os.path.realpath(path)
    if real in seen or len(seen) > 40:
        return ""
    seen.add(real)
    text = read(path)
    parts = [text]
    for name in re.findall(r"(?m)(?:^|\s)@((?:~/|\.{0,2}/)?[\w./\-]+\.\w+)", re.sub(r"```.*?```|`[^`\n]*`", "", text, flags=re.S)):
        target = os.path.expanduser(name) if name.startswith("~") else os.path.join(os.path.dirname(path), name)
        if os.path.isfile(target):
            parts.append(whole(target, top, seen, missing))
        elif name.endswith((".md", ".txt")):
            missing.append(f"{os.path.relpath(path, top)} -> @{name}")
    return "\n".join(parts)


def commands(top):
    found = {}
    try:
        scripts = json.loads(read(os.path.join(top, "package.json")) or "{}").get("scripts") or {}
    except ValueError:
        scripts = {}
    lock = next((tool for file, tool in (("pnpm-lock.yaml", "pnpm"), ("yarn.lock", "yarn"), ("bun.lock", "bun"), ("bun.lockb", "bun")) if os.path.exists(os.path.join(top, file))), "npm")
    if scripts:
        found[f"{lock} run"] = list(scripts)
    for name in ("Makefile", "makefile", "justfile", "Justfile"):
        targets = re.findall(r"(?m)^([A-Za-z][\w\-]*)\s*:(?!=)", read(os.path.join(top, name)))
        if targets:
            found["just" if name.lower() == "justfile" else "make"] = targets
    for file, tool in (("Cargo.toml", "cargo"), ("go.mod", "go"), ("pyproject.toml", "python"), ("build.gradle", "gradle"), ("build.gradle.kts", "gradle"),
                       ("pom.xml", "maven"), ("Package.swift", "swift"), ("composer.json", "composer"), ("Gemfile", "bundle"), ("pubspec.yaml", "dart")):
        if os.path.exists(os.path.join(top, file)):
            found[tool] = ["standard commands"]
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    options = parser.parse_args()
    top = os.path.abspath(options.project)
    if not os.path.isdir(top):
        parser.error(f"{top} is not a folder")
    findings = []

    def add(level, code, text):
        findings.append((level, code, text))

    # 1. What each session loads.
    rules, missing, texts, inside = {}, [], {}, set()
    for name in ROOTS:
        path = os.path.join(top, *name.split("/"))
        if os.path.isfile(path):
            seen = set()
            texts[name] = whole(path, top, seen, missing)
            inside |= seen - {os.path.realpath(path)}
            rules[name] = len(texts[name]) // 4
    for item in missing:
        add("ERROR", "dead-import", f"{item} does not exist")
    if not rules:
        add("CHECK", "no-rules", "no rule file. The agent must guess the commands and the limits")
    for name, size in rules.items():
        # A file that another one imports is counted there.
        if size > 2500 and os.path.realpath(os.path.join(top, *name.split("/"))) not in inside:
            add("CHECK", "heavy", f"{name}: {size} tokens in each session. Which lines change a decision?")
        if SECRET.search(texts[name]):
            add("ERROR", "secret", f"{name} contains a key")
        for line in dict.fromkeys(m.group(0).lower() for m in VAGUE.finditer(texts[name])):
            add("CHECK", "vague", f"{name}: \"{line}\" changes no decision, unless a precise rule follows")
    if "CLAUDE.md" not in rules and ".claude/CLAUDE.md" not in rules and "AGENTS.md" in rules:
        add("INFO", "claude", "AGENTS.md exists alone. If Claude Code does not read it here, a CLAUDE.md with the line @AGENTS.md is sufficient")

    # 2. The same rule in two files.
    def lines(text):
        return {re.sub(r"\W+", " ", s).strip().lower() for s in text.split("\n") if len(s.split()) > 6}
    own = {name: lines(read(os.path.join(top, *name.split("/")))) for name in rules}
    real = {name: os.path.realpath(os.path.join(top, *name.split("/"))) for name in rules}
    names = list(own)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            same = own[a] & own[b]
            if len(same) >= 3 and real[a] != real[b]:
                add("CHECK", "copy", f"{a} and {b} have {len(same)} equal lines. Keep one source, and import it")

    # 3. Rules of folders, skills, automatic checks.
    folders, skills = [], []
    for here, dirs, files in os.walk(top):
        dirs[:] = [d for d in dirs if d not in SKIP and (not d.startswith(".") or d in (".claude", ".agents", ".codex", ".cursor"))]
        rel = os.path.relpath(here, top)
        if rel != "." and rel != ".claude":
            folders += [os.path.join(rel, f) for f in files if f in NAMES]
        if "SKILL.md" in files and rel.startswith((".claude", ".agents", ".codex")):
            head = re.match(r"---\n(.*?)\n---", read(os.path.join(here, "SKILL.md")), re.S)
            skills.append((rel, len(head[1]) // 4 if head else 0))
        if rel.count(os.sep) >= 6:
            dirs[:] = []
    found = commands(top)
    everything = " ".join(c for group in found.values() for c in group).lower()
    text = " ".join(texts.values())
    if found and rules and not re.search(r"`[^`\n]*\b(?:npm|pnpm|yarn|bun|make|just|cargo|go|pytest|python3?|py|gradlew?|mvn|swift|dart|flutter|composer|php|bundle|rake|dotnet|node|deno)\b[^`\n]*`|```", text):
        add("CHECK", "no-command", "the rules give no exact command")
    if "package.json" in os.listdir(top) and "test" not in everything:
        add("CHECK", "no-test", "package.json has no test script")
    checks = [n for n in (".github/workflows", ".gitlab-ci.yml", ".circleci", "azure-pipelines.yml", "Jenkinsfile", "bitbucket-pipelines.yml") if os.path.exists(os.path.join(top, *n.split("/")))]
    hooks = [n for n in (".husky", "lefthook.yml", ".pre-commit-config.yaml", ".githooks") if os.path.exists(os.path.join(top, n))]
    path = git(top, "config", "core.hooksPath")
    if path and path.strip() and not hooks:
        hooks.append(path.strip())
    try:
        settings = json.loads(read(os.path.join(top, ".claude", "settings.json")) or "{}")
    except ValueError:
        settings = {}
        add("ERROR", "settings", ".claude/settings.json is not valid JSON")
    agent = [k for k in ("hooks", "permissions") if settings.get(k)]
    if not checks and not hooks and not settings.get("hooks"):
        add("CHECK", "no-automatic-check", "nothing checks the work alone (CI, git hook or agent hook)")

    # 4. What fills the context, or must not be there.
    tracked = git(top, "ls-files", "-z")
    big, private = [], []
    if tracked is None:
        add("INFO", "no-git", "not a git repository")
    else:
        for name in filter(None, tracked.split("\0")):
            base = os.path.basename(name)
            if re.fullmatch(r"\.env(\.(?!example|sample|template|dist|test)[\w.]+)?|id_rsa|.*\.(?:pem|p12|keystore)", base):
                private.append(name)
            if re.search(r"\.(?:json|csv|log|sql|txt|xml|svg|js|css|map)$", base) and not re.search(r"lock|schema", base):
                try:
                    size = os.path.getsize(os.path.join(top, name))
                except OSError:
                    continue
                if size > 500_000:
                    big.append((size, name))
        for name in private[:5]:
            add("CHECK", "private-file", f"{name} is in git. Does it hold a secret?")
        for size, name in sorted(big, reverse=True)[:3]:
            add("INFO", "large-file", f"{name}: {size // 1000} kB. One search that prints it fills the context")

    state = {"rules": rules, "folder_rules": folders, "skills": len(skills), "skill_tokens": sum(n for _, n in skills), "commands": found, "ci": checks, "git_hooks": hooks, "agent_settings": agent}
    if options.json:
        print(json.dumps({**state, "findings": findings}, ensure_ascii=False, indent=1))
    else:
        print("loaded at the start, tokens: " + (", ".join(f"{n} {s}" for n, s in rules.items()) or "no rule file"))
        if skills:
            print(f"skills of the project: {len(skills)}, descriptions {state['skill_tokens']} tokens")
        if folders:
            print(f"rules of folders: {len(folders)} ({', '.join(folders[:5])}{' …' if len(folders) > 5 else ''})")
        for tool, group in found.items():
            print(f"commands, {tool}: {', '.join(group[:14])}{' …' if len(group) > 14 else ''}")
        print(f"automatic checks: CI {checks or 'none'}, git hooks {hooks or 'none'}, agent {agent or 'none'}")
        for level in ("ERROR", "CHECK", "INFO"):
            for lv, code, message in findings:
                if lv == level:
                    print(f"{level} {code}: {message}")
    return 1 if any(level == "ERROR" for level, _, _ in findings) else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
