#!/usr/bin/env python3
"""check_docs: what is wrong, old or missing in the documentation of a project.

  check_docs.py [PROJECT]               all its Markdown files
  check_docs.py [PROJECT] --diff REF    also what the code since REF adds and no document names
  check_docs.py [PROJECT] --only wall   all the cases of a code

ERROR is a fact (dead link, command that does not exist). CHECK needs a look. INFO is a help.
Exit code 1 if there is an ERROR. Python 3.8+, no dependency. Nothing is modified.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import unquote

SKIP = {"node_modules", ".git", "dist", "build", "out", "vendor", "target", "coverage", "__pycache__", ".next", ".worktrees", "Pods", ".venv", "venv"}
AGENT = re.compile(r"(^|/)(AGENTS|CLAUDE|GEMINI|SKILL)\.md$|(^|/)\.(claude|cursor|github/instructions)/")
PLAIN = re.compile(r"(^|/)(CHANGELOG|LICENSE|NOTICE|CODE_OF_CONDUCT|THIRD[-_]PARTY)[^/]*\.md$", re.I)
CODE = re.compile(r"\.(jsx?|tsx?|mjs|cjs|vue|svelte|py|rb|go|rs|java|kt|swift|php|cs|dart|sh)$")
TEST = re.compile(r"(^|/)(tests?|__tests__|spec|fixtures|examples?)/|[._](test|spec)\.")
# What a user or an operator must know: settings, options, commands, addresses.
PUBLIC = [
    ("setting", re.compile(r"(?:process\.env|import\.meta\.env)\.([A-Z][A-Z0-9_]{2,})|(?:environ(?:\.get)?|getenv|env::var|Getenv|ENV)[(\[]+[\"']([A-Z][A-Z0-9_]{2,})")),
    ("option", re.compile(r"(?:add_argument|\.option|\.addOption|Option)\([^)\n]*?[\"'](--[a-z][\w-]+)")),
    ("address", re.compile(r"\b(?:app|router|server|api)\.(?:get|post|put|patch|delete)\(\s*[\"'`](/[^\"'`]{2,})")),
]
COMMON = {"NODE_ENV", "HOME", "PATH", "PWD", "TMPDIR", "TEMP", "TMP", "USER", "SHELL", "LANG", "DEBUG", "MODE", "DEV", "PROD", "SSR", "NEXT_RUNTIME"}


def git(top, *args):
    try:
        done = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=top, capture_output=True)
    except OSError:
        return None
    return done.stdout.decode("utf-8", "replace") if done.returncode == 0 else None


def files(top):
    listed = git(top, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    if listed is not None:
        return sorted(f for f in set(listed.split("\0")) if f and not SKIP & set(f.split("/")[:-1]) and os.path.isfile(os.path.join(top, f)))
    found = []
    for folder, dirs, names in os.walk(top):
        dirs[:] = [d for d in dirs if d not in SKIP]
        found += [os.path.relpath(os.path.join(folder, n), top).replace(os.sep, "/") for n in names]
    return sorted(found)


def read(path):
    with open(path, encoding="utf-8", errors="replace") as file:
        return file.read()


def slug(title):
    """The anchor that GitHub gives to a heading."""
    title = re.sub(r"!?\[([^\]]*)\]\([^)]*\)|<[^>]+>|[`*]", r"\1", title).strip().lower()
    return re.sub(r"[^\w\- ]", "", title).replace(" ", "-")


class Doc:
    def __init__(self, name, text):
        self.name, self.lines, self.anchors, self.headings = name, text.splitlines(), set(), []
        self.links, self.images, self.fences, self.paragraphs, self.ticks = [], [], [], [], []
        fence, count, block, start = None, defaultdict(int), [], 0
        front = bool(self.lines) and self.lines[0] == "---"
        for number, line in enumerate(self.lines, 1):
            if front:
                front = not (number > 1 and line.strip() == "---")
                continue
            mark = re.match(r"\s*(?:>\s*)?(```+|~~~+)\s*([\w+-]*)", line)
            if mark and fence is None:
                fence = [number, mark.group(1), mark.group(2).lower(), []]
            elif fence is not None:
                if mark and mark.group(1)[0] == fence[1][0] and len(mark.group(1)) >= len(fence[1]) and not mark.group(2):
                    self.fences.append((fence[0], fence[2], fence[3]))
                    fence = None
                else:
                    fence[3].append(line)
                continue
            head = re.match(r"(#{1,6})\s+(.+?)\s*#*$", line)
            if head:
                anchor = slug(head.group(2))
                self.anchors.add(anchor if not count[anchor] else f"{anchor}-{count[anchor]}")
                count[anchor] += 1
                self.headings.append((number, len(head.group(1)), head.group(2)))
            self.anchors.update(re.findall(r"(?:id|name)=[\"']([^\"']+)", line))
            if re.search(r"<h1[ >]", line):
                self.headings.append((number, 1, ""))
            clean = re.sub(r"(`+).+?\1", " ", line)
            for bang, text_, target in re.findall(r"(!?)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(\s*<?([^)\s>]+)", clean):
                (self.images if bang else self.links).append((number, target, text_))
                for _, inner in re.findall(r"!\[([^\]]*)\]\(([^)\s]+)", text_):
                    self.images.append((number, inner, _))
            self.links += [(number, t, "") for t in re.findall(r"<a [^>]*href=[\"']([^\"']+)", clean)]
            self.links += [(number, t, "") for t in re.findall(r"^\s*\[[^\]]+\]:\s*(\S+)", clean)]
            for tag in re.findall(r"<img [^>]*>", clean):
                source, alt = re.search(r"src=[\"']([^\"']+)", tag), re.search(r"alt=[\"']([^\"']*)", tag)
                if source:
                    self.images.append((number, source.group(1), alt.group(1) if alt else ""))
            self.ticks += [(number, t) for t in re.findall(r"`([^`\n]+)`", line)]
            if line.strip() and not re.match(r"\s*([#|>]|<|[-*+] |\d+[.)] |\[[^\]]+\]:)", line):
                start = start or number
                block.append(line.strip())
            elif block:
                self.paragraphs.append((start, " ".join(block)))
                block, start = [], 0
            item = re.match(r"\s*(?:[-*+]|\d+[.)])\s+(.+)", line)
            if item:
                block, start = [item.group(1)], number
        if block:
            self.paragraphs.append((start, " ".join(block)))
        self.open_fence = fence[0] if fence else None


class Check:
    def __init__(self, top):
        self.top, self.found = top, {}
        self.files = files(top)
        self.known = set(self.files) | {"/".join(f.split("/")[:i]) for f in self.files for i in range(1, f.count("/") + 1)}
        self.names = {f.rsplit("/", 1)[-1] for f in self.files}
        self.docs = {f: Doc(f, read(os.path.join(top, f))) for f in self.files if re.search(r"\.mdx?$", f)}
        self.scripts = {}
        for f in self.files:
            if f.rsplit("/", 1)[-1] == "package.json":
                try:
                    self.scripts[os.path.dirname(f)] = set(json.loads(read(os.path.join(top, f))).get("scripts", {}))
                except (ValueError, AttributeError):
                    pass

    def add(self, level, code, message, example):
        self.found.setdefault((level, code, message), []).append(example)

    def exists(self, path):
        return path in ("", ".") or path in self.known or os.path.exists(os.path.join(self.top, path))

    def run(self, ref):
        linked = set()
        for name, doc in self.docs.items():
            folder, plain, agent = os.path.dirname(name), PLAIN.search(name), AGENT.search(name)
            for number, target, text in doc.links + doc.images:
                image = (number, target, text) in doc.images
                if image and not text.strip() and "shields.io" not in target:
                    self.add("CHECK", "image-alt", "image without a text for the people who do not see it", f"{name}:{number} {target[:80]}")
                if re.match(r"[a-z][a-z0-9+.-]*:|//|\{|<", target, re.I):
                    continue
                path, _, anchor = target.partition("#")
                path = unquote(path.split("?")[0])
                full = os.path.normpath(os.path.join("" if path.startswith("/") else folder, path.lstrip("/"))).replace(os.sep, "/") if path else name
                if full.startswith(".."):
                    continue
                site = path.startswith("/") or not re.search(r"\.\w+$", path)  # a documentation tool can add the extension
                if path and not self.exists(full):
                    twins = [full + e for e in (".md", ".mdx", "/index.md", "/index.mdx", "/README.md")]
                    twin = next((t for t in twins if self.exists(t)), None)
                    if not twin:
                        self.add("CHECK" if site else "ERROR", "dead-link", "this file does not exist", f"{name}:{number} {target[:100]}")
                        continue
                    full = twin
                linked.add(full)
                page = self.docs.get(full) or self.docs.get(full + "/README.md")
                if anchor and page and unquote(anchor).lower() not in {a.lower() for a in page.anchors} and not re.match(r"L\d", anchor):
                    self.add("ERROR", "dead-anchor", "this title does not exist in the target", f"{name}:{number} {target[:100]}")
            if doc.open_fence:
                self.add("ERROR", "open-block", "a code block is never closed", f"{name}:{doc.open_fence}")
            if plain:
                continue
            self.old_names(name, folder, doc)
            self.shape(name, doc, agent)
        self.orphans(linked)
        self.copies()
        self.age()
        self.gone()
        if ref:
            self.new_things(ref)

    def old_names(self, name, folder, doc):
        """Paths and commands that the text names and the project does not have."""
        shell = [(n + i, line) for n, kind, lines in doc.fences if kind in ("", "sh", "bash", "shell", "console", "zsh", "powershell") for i, line in enumerate(lines, 1)]
        for number, text in doc.ticks + shell:
            for tool, script in re.findall(r"\b(npm run|pnpm run|yarn run|bun run|pnpm|yarn) ([a-z][\w:.-]*)", text):
                near = [s for d, s in self.scripts.items() if folder == d or folder.startswith(d + "/") or d == "" or d.startswith(folder)]
                if near and tool.endswith("run") and not any(script in s for s in self.scripts.values()):
                    # The text can speak of another project: "cd ../mobile && pnpm run x", "in `mobile/`".
                    line = doc.lines[number - 1]
                    other = "../" in line or any(t.endswith("/") and t.strip("./") not in self.known for t in re.findall(r"`([^`\s]+)`", line))
                    if other:
                        self.add("INFO", "other-command", "a command of another project: not checked", f"{name}:{number} {tool} {script}")
                    else:
                        self.add("ERROR", "dead-command", "no package.json has this script", f"{name}:{number} {tool} {script}")
        for number, text in doc.ticks:
            if re.match(r"^[\w.@-]+(/[\w.@\[\]-]+)+\.[a-z]{1,5}$", text) and not re.search(r"^(https?|www|example|path|my|your)|\.(com|org|io|dev|fr|net)$", text):
                here = os.path.normpath(os.path.join(folder, text)).replace(os.sep, "/")
                if not self.exists(text) and not self.exists(here) and not any(f.endswith("/" + text) for f in self.files):
                    moved = text.rsplit("/", 1)[-1] in self.names
                    if not moved and text.split("/")[0] not in self.known and here.split("/")[0] not in self.known:
                        continue  # a path of another project
                    self.add("CHECK", "old-path", "the text names a file that the project does not have", f"{name}:{number} {text}" + (" (a file with this name is elsewhere)" if moved else ""))

    def shape(self, name, doc, agent):
        tops = [h for h in doc.headings if h[1] == 1]
        if len(doc.lines) > 5 and not tops and not (doc.lines and doc.lines[0] == "---"):
            self.add("CHECK", "no-title", "no main title", name)
        for (_, before, _), (number, level, title) in zip(doc.headings, doc.headings[1:]):
            if level > before + 1:
                self.add("CHECK", "title-jump", "a level of title is missing", f"{name}:{number} {title[:60]}")
        words = 0
        for number, text in doc.paragraphs:
            text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
            words += len(text.split())
            parts = [p for p in re.split(r"(?<=[.!?:;])\s+", text) if p]
            sentences = re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ý«\"'(`*])", text)
            if len(text.split()) > 90 or len(sentences) > 6:
                self.add("CHECK", "wall", "a block of text: cut it, or use a list, a table or a diagram", f"{name}:{number} {len(text.split())} words")
            for part in parts:
                count = len(re.sub(r"`[^`]*`", "x", part).split())
                if count > 30:
                    self.add("CHECK", "long-sentence", "sentence of more than 30 words", f"{name}:{number} {count} words: {part[:70]}…")
        drawn = any(kind in ("mermaid", "plantuml", "dot", "d2") for _, kind, _ in doc.fences) or doc.images or any(re.match(r"\s*\|", l) for l in doc.lines)
        if words > 700 and not drawn and not agent:
            self.add("CHECK", "no-visual", "a long page without a diagram, an image or a table", f"{name} ({words} words)")
        if agent and not name.endswith("SKILL.md") and len(doc.lines) > 200:
            self.add("CHECK", "agent-heavy", "an agent reads this file at each session: keep what it cannot find alone", f"{name} ({len(doc.lines)} lines)")
        for number, kind, lines in doc.fences:
            if not kind and lines:
                self.add("INFO", "block-language", "code block without a language", f"{name}:{number}")
            if kind == "mermaid":
                body = "\n".join(lines)
                if not re.search(r"^\s*(flowchart|graph|sequenceDiagram|classDiagram|stateDiagram|erDiagram|journey|gantt|pie|timeline|mindmap|gitGraph|C4|quadrantChart|xychart|block|architecture|kanban|sankey|packet|requirementDiagram|radar|treemap|zenuml)", body, re.M):
                    self.add("ERROR", "diagram-type", "unknown type of diagram", f"{name}:{number}")
                if "accDescr" not in body:
                    self.add("INFO", "diagram-text", "no accTitle and accDescr: the diagram is silent for a person who does not see it", f"{name}:{number}")
                nodes = set(re.findall(r"(?:^|[\s;>])([A-Za-z_]\w*)\s*(?=[\[({>])", body))
                if len(nodes) > 15:
                    self.add("CHECK", "diagram-large", "more than 15 boxes: make two diagrams", f"{name}:{number} ({len(nodes)})")

    def orphans(self, linked):
        entry = [d for d in self.docs if d.count("/") == 0 and d.lower().startswith("readme")]
        if not entry:
            self.add("ERROR", "no-readme", "the project has no README.md at its root", ".")
        if any(re.search(r"(^|/)(mkdocs\.ya?ml|docusaurus\.config\.\w+|_sidebar\.md|sidebars?\.\w+|astro\.config\.\w+|book\.toml|SUMMARY\.md)$|/\.vitepress/", f) for f in self.files):
            return  # a tool makes the menu
        for name in self.docs:
            if name.startswith(("docs/", "doc/", "documentation/")) and name not in linked and not re.search(r"(^|/)(README|index)\.mdx?$", name) and os.path.dirname(name) not in linked:
                self.add("CHECK", "orphan", "no other document links to it: nobody finds it", name)

    def copies(self):
        where = defaultdict(set)
        for name, doc in self.docs.items():
            if not PLAIN.search(name):
                for _, text in doc.paragraphs:
                    if len(text.split()) >= 20:
                        where[re.sub(r"\W+", " ", text.lower()).strip()].add(name)
        for text, names in where.items():
            if len(names) > 1:
                self.add("CHECK", "copy", "the same text in several files: one of them will become false. Keep one, link the others", f"{', '.join(sorted(names)[:3])}: {text[:60]}…")

    def age(self):
        """Documents that name a source file which changed a lot since the document."""
        log = git(self.top, "log", "-n", "3000", "--format=@%ct", "--relative", "--name-only", "--no-renames", "--no-merges")
        if not log:
            return
        dates, now = defaultdict(list), 0
        for line in log.splitlines():
            if line.startswith("@"):
                now = int(line[1:])
            elif line:
                dates[line].append(now)
        for name, doc in self.docs.items():
            if PLAIN.search(name) or name not in dates:
                continue
            for path in sorted({t for _, t in doc.ticks} | {os.path.normpath(os.path.join(os.path.dirname(name), t.split("#")[0])).replace(os.sep, "/") for _, t, _ in doc.links}):
                changes = [d for d in dates.get(path, []) if d > dates[name][0]]
                if CODE.search(path) and len(changes) >= 3:
                    self.add("CHECK", "behind", "the file changed 3 times or more since the document that explains it", f"{name}: {path} ({len(changes)} changes)")

    def gone(self):
        """Settings, options and functions that a text names, that the code had and does not have now."""
        named = defaultdict(list)
        for name, doc in self.docs.items():
            if not PLAIN.search(name):
                for number, text in doc.ticks:
                    for found in re.findall(r"(?<![\w-])(--[a-z][\w-]{2,}|[A-Z][A-Z0-9]*_[A-Z0-9_]+)(?![\w-])|^([A-Za-z_]\w{3,})\([^)]*\)$", text):
                        named[found[0] or found[1]].append(f"{name}:{number}")
        words = set()
        for path in self.files if named else []:
            full = os.path.join(self.top, path)
            if path not in self.docs and not re.search(r"\.(md|mdx|lock)$", path) and os.path.getsize(full) < 1000000:
                words.update(re.findall(r"--[a-z][\w-]+|[A-Za-z_]\w+", read(full)))
        # `parser.option("quiet")` declares --quiet: the bare word is enough.
        lost = [n for n in sorted(named) if n not in words and n.lstrip("-") not in words and n.lstrip("-").replace("-", "_") not in words][:60]
        def had(name):
            try:
                done = subprocess.run(["git", "log", "-n", "1", "--format=%h %cs", "-S" + name, "--", ".", ":(exclude,glob)**/*.md", ":(exclude,glob)**/*.mdx"],
                                      cwd=self.top, capture_output=True, timeout=10)
            except (OSError, subprocess.TimeoutExpired):
                return ""
            return done.stdout.decode("utf-8", "replace").strip() if done.returncode == 0 else ""
        with ThreadPoolExecutor(6) as pool:
            for name, commit in zip(lost, pool.map(had, lost)):
                if commit:
                    self.add("CHECK", "gone-name", "the code had this name and does not have it now", f"{', '.join(named[name][:3])} {name} (last change: {commit})")

    def new_things(self, ref):
        diff = git(self.top, "diff", "--relative", "--unified=0", "--no-color", "--no-ext-diff", ref, "--")
        if diff is None:
            sys.exit(f"check_docs: unknown reference {ref}")
        added, path = defaultdict(list), ""
        for line in diff.splitlines():
            if line.startswith("+++ "):
                path = line[6:] if line[4:6] == "b/" else ""
            elif line.startswith("+") and path:
                added[path].append(line[1:])
        for name in (git(self.top, "ls-files", "--others", "--exclude-standard") or "").splitlines():
            if CODE.search(name) or name.endswith((".md", ".mdx")):
                added[name] = read(os.path.join(self.top, name)).splitlines()
        text = "\n".join("\n".join(d.lines) for d in self.docs.values())
        text += "".join(read(os.path.join(self.top, f)) for f in self.files if re.search(r"\.env\.(example|sample|dist)$|openapi\.\w+$", f))
        code = [p for p in added if CODE.search(p) and not TEST.search(p)]
        for path in code:
            for line in added[path]:
                for kind, pattern in PUBLIC:
                    for groups in pattern.findall(line):
                        found = next((g for g in (groups if isinstance(groups, tuple) else (groups,)) if g), "")
                        if found and found not in COMMON and found not in text:
                            self.add("ERROR", f"new-{kind}", f"new {kind} that no document names", f"{found} ({path})")
        docs = [p for p in added if p in self.docs]
        size = sum(len(added[p]) for p in code)
        if code and not docs and size > 20:
            self.add("CHECK", "code-only", "the code changed and no document did. Does a user see a difference?", f"{size} lines in {len(code)} files: {', '.join(code[:4])}")

    def report(self, only):
        rows = sorted(self.found.items(), key=lambda r: ({"ERROR": 0, "CHECK": 1, "INFO": 2}[r[0][0]], -len(r[1])))
        print(f"# {len(self.docs)} documents, {sum(len(d.lines) for d in self.docs.values())} lines")
        for (level, code, message), where in rows:
            if not only or code in only.split(","):
                print(f"{level} {code} x{len(where)}: {message}" + "".join(f"\n    {w[:190]}" for w in (where if only else where[:4])))
        return 1 if any(k[0] == "ERROR" for k in self.found) else 0


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", nargs="?", default=".")
    parser.add_argument("--diff", metavar="REF")
    parser.add_argument("--only")
    args = parser.parse_args()
    if not os.path.isdir(args.project):
        parser.error(f"folder not found: {args.project}")
    check = Check(os.path.abspath(args.project))
    check.run(args.diff)
    return check.report(args.only)


if __name__ == "__main__":
    sys.exit(main())
