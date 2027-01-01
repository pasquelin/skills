#!/usr/bin/env python3
"""structure: how the source folders of a project really depend on each other. No model, no install, reads only.

  structure.py [project] [--src FOLDER] [--depth 1] [--months 6] [--all]

It reads the imports (JavaScript, TypeScript, Vue, Svelte, Python) and git, then gives: the folders with their size and their links,
the cycles, the links in two directions, the shared files that one folder alone uses, the folders that change together,
and the very large files and folders. A lead is not a defect. --all: no limit of lines.
Python 3.8+, git. macOS, Linux, Windows.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

SCRIPTS = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".vue", ".svelte")
CODE = (*SCRIPTS, ".py", ".go", ".rs", ".swift", ".kt", ".java", ".cs", ".php", ".rb", ".dart")
SKIPPED = re.compile(r"(^|/)(node_modules|vendor|third_party|dist|build|target|\.venv|Pods|gql|__generated__|generated|migrations?)/|\.min\.|\.d\.ts$|[._](gen|generated|g|pb)\.", re.I)
TESTS = re.compile(r"(^|/)(tests?|__tests__|__mocks__|specs?|e2e|testing)/|[._-](test|spec|stories|story|mock)s?\.[^/]+$|(^|/)(test_[^/]+|conftest\.py)$")
IMPORT = re.compile(r"(?:^|[;\s])(?:import|export)\s+(type\s+|\{(?:\s*type\s+[\w$]+(?:\s+as\s+[\w$]+)?\s*,?)+\s*\}(?=\s*from))?(?:[^'\";]*?\sfrom\s+)?['\"]([^'\"]+)['\"]|\b(?:import|require)\(\s*['\"]([^'\"]+)['\"]\s*\)", re.M)
PYTHON = re.compile(r"^[ \t]*(?:from\s+([.\w]+)\s+import\s+([\w, ()]+)|import\s+([\w., ]+))", re.M)
SHARED = re.compile(r"^(shared|common|components|ui|hooks|utils|helpers|lib|services|core|composables)$", re.I)
LARGE_FILE, LARGE_FOLDER = 400, 25
STANDARD = getattr(sys, "stdlib_module_names", ())  # Python 3.10+


def git(top, *args):
    done = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=top, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return done.stdout.decode("utf-8", "replace") if done.returncode == 0 else ""


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as file:
            return file.read()
    except OSError:
        return ""


def loose_json(text):
    """tsconfig.json accepts comments and final commas."""
    text = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', lambda m: m[1] or "", text, flags=re.S)
    try:
        return json.loads(re.sub(r",(\s*[}\]])", r"\1", text))
    except ValueError:
        return {}


def aliases(top, files):
    """[(folder of the config, prefix, target)] from the `paths` of each tsconfig."""
    out = []
    for name in files:
        if re.search(r"(^|/)(tsconfig[\w.-]*|jsconfig)\.json$", name):
            options = loose_json(read(os.path.join(top, name))).get("compilerOptions") or {}
            here = os.path.dirname(name)
            base = os.path.normpath(os.path.join(here, options.get("baseUrl", ".")))
            for prefix, targets in (options.get("paths") or {}).items():
                for target in targets[:1]:
                    out.append((here, prefix.rstrip("*"), os.path.normpath(os.path.join(base, target.rstrip("*"))).replace(os.sep, "/")))
    if not any(prefix == "@/" for _, prefix, _ in out):
        out += [(os.path.dirname(os.path.dirname(f)), "@/", os.path.dirname(f)) for f in {re.sub(r"(^|.*/)src/.*", r"\1src/x", f) for f in files if re.search(r"(^|/)src/", f)}]
    return sorted(out, key=lambda a: -len(a[0]))


def resolve(path, known):
    path = os.path.normpath(path).replace(os.sep, "/")
    if path in known:
        return path
    stem = re.sub(r"\.(js|jsx|mjs)$", "", path)
    for tail in (*SCRIPTS, *("/index" + e for e in SCRIPTS)):
        for start in (path, stem):
            if start + tail in known:
                return start + tail
    return None


def links(top, files, known, paths):
    """{file: {file it needs: True if only for types}}, and the imports not understood."""
    out, lost = defaultdict(dict), Counter()
    modules = {}
    for name in known:
        if name.endswith(".py"):
            parts = re.sub(r"(/__init__)?\.py$", "", name).split("/")
            for i in range(len(parts)):
                modules.setdefault(".".join(parts[i:]), name)
    for name in files:
        text = read(os.path.join(top, name))
        if name.endswith(SCRIPTS):
            for only_type, first, second in IMPORT.findall(text):
                wanted, found = first or second, None
                if wanted.startswith("."):
                    found = resolve(os.path.join(os.path.dirname(name), wanted), known)
                else:
                    for here, prefix, target in paths:
                        if prefix and wanted.startswith(prefix) and (not here or name.startswith(here + "/")):
                            found = resolve(target + "/" + wanted[len(prefix):], known)
                            if found:
                                break
                    else:
                        continue
                if found and found != name:
                    out[name][found] = bool(only_type) and out[name].get(found, True)
                elif not found and not re.search(r"\.(css|scss|svg|png|jpe?g|webp|json|graphql|glsl|wgsl|md|html)(\?|$)", wanted):
                    lost[wanted] += 1
        elif name.endswith(".py"):
            for source, names, plain in PYTHON.findall(text):
                wanted, near = [], source.startswith(".")
                if near:
                    up = len(source) - len(source.lstrip("."))
                    folder = name.split("/")[:-up]
                    source = ".".join([*folder, source.lstrip(".")]).rstrip(".")
                if source:
                    wanted = [source + "." + n.strip(" ()") for n in names.split(",")] + [source]
                wanted += [p.split(" as ")[0].strip() for p in plain.split(",") if p.strip()]
                for one in wanted:
                    if not near and one.split(".")[0] in STANDARD and "/" in modules.get(one, ""):
                        continue  # `import logging` is not app/logging.py
                    if modules.get(one, name) != name:
                        out[name][modules[one]] = False
    return out, lost


def cycles(graph):
    """Groups of files that need each other (Tarjan, without recursion)."""
    order, low, stack, on, out, count = {}, {}, [], set(), [], 0
    for root in list(graph):
        if root in order:
            continue
        work = [(root, iter(graph[root]))]
        order[root] = low[root] = count = count + 1
        stack.append(root)
        on.add(root)
        while work:
            node, rest = work[-1]
            for child in rest:
                if child not in order:
                    order[child] = low[child] = count = count + 1
                    stack.append(child)
                    on.add(child)
                    work.append((child, iter(graph.get(child, ()))))
                    break
                if child in on:
                    low[node] = min(low[node], order[child])
            else:
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[node])
                if low[node] == order[node]:
                    group = []
                    while True:
                        last = stack.pop()
                        on.discard(last)
                        group.append(last)
                        if last == node:
                            break
                    if len(group) > 1:
                        out.append(sorted(group))
    return sorted(out, key=len)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", nargs="?", default=".")
    parser.add_argument("--src", help="the source folder, if it is not src/")
    parser.add_argument("--depth", type=int, default=1, help="levels of folders under the source folder")
    parser.add_argument("--months", type=int, default=6)
    parser.add_argument("--all", action="store_true")
    options = parser.parse_args()
    top = os.path.abspath(options.project)
    names = git(top, "ls-files", "-co", "--exclude-standard").splitlines()
    if not names:
        sys.exit("structure: no file of git here")
    names = [n for n in names if not re.search(r"(^|/)node_modules/", n)]
    code = [n for n in names if n.endswith(CODE) and not SKIPPED.search(n)]
    src = (options.src or ("src" if any(n.startswith("src/") for n in code) else "")).strip("/")
    known = set(code)
    product = [n for n in code if not TESTS.search(n) and (not src or n.startswith(src + "/"))]
    if not product:
        sys.exit("structure: no code in %s. Use --src" % (src or top))
    graph, lost = links(top, product, known, aliases(top, names))
    limit = 10 ** 6 if options.all else 12

    def part(name):
        inside = name[len(src) + 1:] if src else name
        folders = inside.split("/")[:-1]
        return "/".join(folders[:options.depth]) or "(root)"

    def show(title, rows):
        print("\n## %s (%d)" % (title, len(rows)))
        print("\n".join(rows[:limit]) + ("\n- and %d more: --all" % (len(rows) - limit) if len(rows) > limit else "")) if rows else None

    lines = {n: read(os.path.join(top, n)).count("\n") + 1 for n in product}
    count, size = Counter(map(part, product)), Counter()
    for name in product:
        size[part(name)] += lines[name]
    between, examples = Counter(), {}
    for name, needs in graph.items():
        for other in needs:
            if other in lines and part(other) != part(name):
                between[(part(name), part(other))] += 1
                examples.setdefault((part(name), part(other)), "%s -> %s" % (name, other))
    print("# Structure of %s: %d files, %d lines, %d links" % (src or os.path.basename(top), len(product), sum(size.values()), sum(map(len, graph.values()))))
    if not any(n.endswith((*SCRIPTS, ".py")) for n in product):
        print("The imports of this language are not read: only the sizes and git are true. Use the tool of the language.")
    print("\n## Folders: files, lines, what they need")
    for folder, files in count.most_common(10 ** 6 if options.all else 25):
        needs = sorted(((n, b) for (a, b), n in between.items() if a == folder), reverse=True)
        print("- %s: %d, %d -> %s" % (folder, files, size[folder], " ".join("%s(%d)" % (b, n) for n, b in needs[:7]) or "nothing"))
    both = [(min(n, between[(b, a)]), a, b, n) for (a, b), n in between.items() if (b, a) in between and a < b]
    show("Folders that need each other", ["- %s -> %s: %d, %s -> %s: %d. The rare side: %s" % (
        a, b, n, b, a, between[(b, a)], examples[(a, b) if n <= between[(b, a)] else (b, a)]) for _, a, b, n in sorted(both, reverse=True)])
    real = {n: [o for o, only_type in needs.items() if not only_type] for n, needs in graph.items()}
    show("Cycles of files", ["- %d files: %s" % (len(g), ", ".join(g[:4]) + (" ..." if len(g) > 4 else "")) for g in cycles(real)])
    users = defaultdict(set)
    for name, needs in graph.items():
        for other in needs:
            users[other].add(name)
    alone = defaultdict(list)
    for name in product:
        if SHARED.match(part(name).split("/")[0]) and users[name]:
            homes = {"/".join((n[len(src) + 1:] if src else n).split("/")[:-1][:options.depth + 1]) for n in users[name]}
            home = next(iter(homes))
            if len(homes) == 1 and not SHARED.match(home.split("/")[0]):
                alone[home].append(name)
    show("Shared files that one folder alone uses", ["- %s: %s" % (home, ", ".join(found[:4]) + (" +%d" % (len(found) - 4) if len(found) > 4 else ""))
                                                     for home, found in sorted(alone.items(), key=lambda a: -len(a[1]))])
    together, changes = Counter(), Counter()
    for commit in git(top, "log", "--since=%d.months" % options.months, "--no-merges", "--relative", "--name-only", "--format=%x00", "--", src or ".").split("\0"):
        touched = {part(n) for n in commit.split("\n") if n in lines}
        if 1 <= len(touched) <= 6:
            changes.update(touched)
            together.update((a, b) for a in touched for b in touched if a < b)
    rows = [(n / min(changes[a], changes[b]), a, b, n) for (a, b), n in together.items() if n >= 5]
    show("Folders that change together", ["- %s + %s: %d commits, %d %% of the smaller one" % (a, b, n, 100 * r) for r, a, b, n in sorted(rows, reverse=True) if r >= 0.5])
    show("Files over %d lines" % LARGE_FILE, ["- %s: %d" % (n, c) for n, c in sorted(lines.items(), key=lambda l: -l[1]) if c > LARGE_FILE])
    flat = Counter(os.path.dirname(n) for n in product)
    show("Folders with more than %d files side by side" % LARGE_FOLDER, ["- %s: %d" % f for f in flat.most_common() if f[1] > LARGE_FOLDER])
    if lost:
        print("\nNot understood: %d imports, for example %s" % (sum(lost.values()), ", ".join(n for n, _ in lost.most_common(3))))


if __name__ == "__main__":
    main()
