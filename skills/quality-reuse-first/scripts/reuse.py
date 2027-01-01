#!/usr/bin/env python3
"""reuse: what a project already has, found by purpose before new code is written. No model, no install.

  reuse.py <words>... [--kind component|hook|function|type]   the nearest existing code: "status label", "format date"
  reuse.py --list [--kind KIND] [--min-users 3]               the most used code of each folder, in few lines
  reuse.py --hook                                             a hook of the agent: reads the call on stdin, before a file is written

With --hook, a new component, hook or function that is near an existing one is refused ONE time, with the place of the existing one.
The same call passes the second time: the agent decides, but it has looked. Any error lets the call pass.
Python 3.8+, git. macOS, Linux, Windows.
"""
import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict

CODE = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".vue", ".svelte", ".py", ".go", ".rs", ".swift", ".kt", ".java", ".cs", ".php", ".rb", ".dart")
SCRIPTS = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".vue", ".svelte")
ONE_PER_FILE = (".vue", ".svelte")
SKIPPED = re.compile(r"(^|/)(node_modules|vendor|third_party|dist|build|target|\.venv|Pods|gql|__generated__|generated|migrations?)/|\.min\.|\.d\.ts$|[._](gen|generated|g|pb)\.", re.I)
TESTS = re.compile(r"(^|/)(tests?|__tests__|__mocks__|specs?|e2e)/|[._-](test|spec|stories|story|mock)s?\.[^/]+$|(^|/)test_[^/]+$|Tests?\.(java|cs|kt|swift)$")
SHARED = re.compile(r"(^|/)(ui|ui-kit|design-?system|atoms|molecules|organisms|primitives|shared|common|components|hooks|composables|utils|helpers|lib|services|packages)/", re.I)
WORDS = r"(?:(?:export|default|public|private|protected|internal|static|final|abstract|async|open|override|sealed|data|pub(?:\([a-z]+\))?|partial|suspend|inline|declare)\s+)*"
RULES = [(kind, re.compile(r"^(?P<in>[ \t]*)" + WORDS + tail, re.M)) for kind, tail in (
    ("function", r"(?:function\*?|def|fn|fun)\s+(?:self\.)?(?P<name>[A-Za-z_$][\w$]*)"),
    ("function", r"func\s+(?:\([^)\n]*\)\s*)?(?P<name>[A-Za-z_]\w*)"),
    ("function", r"(?:const|let|var|val)\s+(?P<name>[A-Za-z_$][\w$]*)\s*(?::[^=\n]+)?=\s*(?:async\s*)?(?:function|\([^)]*\)\s*(?::[^=\n]+)?=>|[\w$]+\s*=>|<[^>\n]*>\(|\($|(?:React\.)?(?:memo|forwardRef)\b|styled\b)"),
    ("type", r"(?:class|interface|struct|enum|trait|protocol|record|type)\s+(?P<name>[A-Za-z_$][\w$]*)"),
)]
# One idea, several words: the first one is kept.
SAME = [line.split() for line in """
modal dialog popup popin lightbox
button btn cta
badge label tag chip pill
input field textfield textbox
select dropdown combobox picker
list listing collection
table grid datagrid
card tile panel
spinner loader loading progress
toast snackbar notification alert
avatar userpic photo
get fetch load retrieve read find query
create add new insert make build generate
update edit modify change patch
delete remove erase destroy clear
format display show render stringify pretty humanize
parse decode deserialize
check validate verify is has ensure assert
date datetime day time timestamp
price money amount currency cost
user account profile member
error failure exception
text string str
image img picture
debounce throttle
""".strip().split("\n")]
ROOT = {word: group[0] for group in SAME for word in group}
EMPTY = {"use", "the", "a", "an", "of", "to", "for", "with", "by", "from", "in", "on", "and", "default", "index", "component", "view", "helper", "util", "utils", "function", "custom", "my", "app", "indicator", "bar", "box", "wrapper", "container", "element", "widget", "block", "new", "simple", "base"}
# Names that a framework or a habit gives to many files.
USUAL = {"main", "run", "init", "setup", "render", "handler", "handle", "page", "layout", "props", "state", "config", "options", "default", "loader", "action", "index", "app", "root", "get", "post", "put", "patch", "delete",
         "metadata", "constructor", "todo", "wrapper", "container", "content", "header", "footer", "item", "row", "section", "provider", "up", "down", "build", "create", "update", "test", "describe"}
MAX_BYTES = 600000


def git(top, *args):
    done = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=top, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return done.stdout.decode("utf-8", "replace") if done.returncode == 0 else ""


def words(name):
    parts = re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+", re.sub(r"[_\-./$]", " ", name))
    out = []
    for part in (p.lower() for p in parts):
        if part == "new" and out:
            continue  # LabelNew is a second Label. newLabel creates one.
        single = part[:-1] if len(part) > 3 and part.endswith("s") and not part.endswith("ss") else part
        out.append(ROOT.get(part) or ROOT.get(single) or single)
    return [w for w in out if w not in EMPTY] or out


def kind_of(kind, name, path):
    if re.match(r"use[A-Z]", name):
        return "hook"
    if kind == "function" and name[:1].isupper() and path.endswith((".tsx", ".jsx", ".js", ".kt")):
        return "component"
    return kind


def declared(path, text):
    """(kind, name, line) of what other files could use."""
    found, names = [], set()
    if path.endswith(ONE_PER_FILE):
        name = os.path.splitext(os.path.basename(path))[0]
        found.append(("component", name, 1))
        names.add(name)
    for kind, rule in RULES:
        for match in rule.finditer(text):
            name, inside = match["name"], len(match["in"].strip("\n"))
            if name in names or len(name) < 3 or (inside and path.endswith(SCRIPTS)) or (name.startswith("_") and path.endswith(".py")):
                continue
            seen = "type"
            if kind != "type":
                seen = kind_of(kind, name, path)
            elif re.search(r":\s*(some\s+)?View\b|extends\s+(Stateless|Stateful|React\.)?\w*(Widget|Component)\b", text[match.end():match.end() + 90].split("\n")[0]):
                seen = "component"
            names.add(name)
            found.append((seen, name, text.count("\n", 0, match.start("name")) + 1))
    return found


def exported(path, text, name):
    """In a script, a name that no other file can import is not something to reuse."""
    return not path.endswith(SCRIPTS) or path.endswith(ONE_PER_FILE) or re.search(
        r"^\s*export\s[^\n]*(?<![\w$])%s(?![\w$])|^export\s*\{[^}]*(?<![\w$])%s(?![\w$])" % (re.escape(name), re.escape(name)), text, re.M) is not None


class Project:
    def __init__(self, top):
        self.top, self.all, self.texts = top, [], {}
        for path in sorted(set(git(top, "ls-files", "-co", "--exclude-standard").splitlines())):
            if not path.endswith(CODE) or SKIPPED.search(path) or TESTS.search(path):
                continue
            full = os.path.join(top, path)
            try:
                if os.path.getsize(full) > MAX_BYTES:
                    continue
                with open(full, encoding="utf-8", errors="replace") as file:
                    text = file.read()
            except OSError:
                continue
            self.texts[path] = text
            self.all += [(kind, name, path, line, frozenset(words(name))) for kind, name, line in declared(path, text) if exported(path, text, name)]
        self.homes = Counter(name for _, name, _, _, _ in self.all)
        count = Counter(word for _, _, _, _, bag in self.all for word in bag)
        total = len(self.all) + 1
        self.weight = lambda word: math.log(total / (1 + count[word])) + 0.3

    def users(self, name, path):
        rule = re.compile(r"(?<![\w$])%s(?![\w$])" % re.escape(name))
        return sum(1 for other, text in self.texts.items() if other != path and name in text and rule.search(text))

    def near(self, kind, name, path, content):
        """The existing code that a new declaration probably repeats, the nearest first."""
        bag, out = frozenset(words(name)), []
        if name.lower() in USUAL or kind == "type" or self.homes[name] > 3:  # a name in many files is a habit of the project
            return out
        new = words(name)
        full = sum(map(self.weight, bag))
        named = set(re.findall(r"[\w$]+", content))
        inside = [other for old_kind, old, place, _, other in self.all if old in named and old != name and old_kind == kind and place != path]
        for old_kind, old, place, line, other in self.all:
            if place == path or old_kind != kind or old.lower() in USUAL or path.endswith(SCRIPTS) != place.endswith(SCRIPTS):
                continue
            both = bag & other
            if not both:
                continue
            score = sum(map(self.weight, both)) / sum(map(self.weight, bag | other))
            if old == name:
                score = 1.0
            elif bag == other:
                score = 0.95
            elif kind == "component" and other < bag and SHARED.search(place) and words(old)[-1] == new[-1]:
                score = max(score, 0.66)  # UserStatusBadge beside a shared Badge
            if score < 0.65 or (len(both) == 1 and old != name and (kind == "function" or (bag != other and kind != "component"))):
                continue
            if old != name and any(both <= one for one in inside):
                continue  # it is built with the existing one, or with one of the same family
            out.append((score, old_kind, old, place, line))
        out = sorted(out, key=lambda o: (-round(o[0], 1), not SHARED.search(o[3]), o[3]))[:12]
        out = [(*o, self.users(o[2], o[3])) for o in out]
        weak = [o for o in out if o[0] >= 0.95 or o[5] >= 2]
        return sorted(weak, key=lambda o: (-round(o[0], 1), -o[5]))[:3] if full else []

    def search(self, query, kind):
        wanted = {w for q in query for w in words(q)}
        full, out = sum(map(self.weight, wanted)) or 1, []
        for old_kind, old, place, line, bag in self.all:
            if kind and old_kind != kind:
                continue
            inside = sum(map(self.weight, wanted & bag))
            around = sum(map(self.weight, (wanted - bag) & set(words(place))))
            score = (inside + 0.4 * around) / full - 0.03 * len(bag - wanted)
            if inside and score > 0.25:
                out.append((score, old_kind, old, place, line))
        out = sorted(out, key=lambda o: -o[0])[:30]
        out = [(*o, self.users(o[2], o[3])) for o in out]
        return sorted(out, key=lambda o: -(o[0] + 0.06 * math.log1p(o[5]) + (0.05 if SHARED.search(o[3]) else 0)))[:12]


def told(found):
    _, kind, name, place, line, users = found
    return "%s %s  %s:%d  used by %d file%s" % (kind, name, place, line, users, "" if users == 1 else "s")


def written(call):
    """(path, new text, old text) of each file that the call writes. Claude Code: Write, Edit. Codex: apply_patch."""
    data = call.get("tool_input") or {}
    if data.get("file_path"):
        path = data["file_path"]
        if "content" in data:
            old = ""
            if os.path.isfile(path):
                with open(path, encoding="utf-8", errors="replace") as file:
                    old = file.read()
            return [(path, data["content"], old)]
        edits = data.get("edits") or [data]
        return [(path, "\n".join(e.get("new_string", "") for e in edits), "\n".join(e.get("old_string", "") for e in edits))]
    patch, out = data.get("command") or data.get("patch") or "", []
    if isinstance(patch, list):
        patch = "\n".join(map(str, patch))
    for part in re.split(r"^\*\*\* (?=(?:Add|Update) File: )", patch, flags=re.M)[1:]:
        head, _, body = part.partition("\n")
        lines = body.split("\n")
        out.append((head.split(": ", 1)[1].strip(), "\n".join(l[1:] for l in lines if l.startswith("+")), "\n".join(l[1:] for l in lines if l.startswith("-"))))
    return out


def hook():
    call = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    here, lines, names = call.get("cwd") or os.getcwd(), [], []
    project = None
    for path, new, old in written(call):
        path = os.path.join(here, path)
        folder = os.path.dirname(path)
        while not os.path.isdir(folder) and os.path.dirname(folder) != folder:
            folder = os.path.dirname(folder)
        top = git(folder, "rev-parse", "--show-toplevel").strip()
        if not top or not path.endswith(CODE):
            continue
        rel = os.path.relpath(os.path.realpath(path), os.path.realpath(top)).replace(os.sep, "/")
        if rel.startswith("..") or SKIPPED.search(rel) or TESTS.search(rel):
            continue
        gone = {name for _, name, _ in declared(rel, old)}
        fresh = [(kind, name) for kind, name, _ in declared(rel, new) if name not in gone]
        if not fresh:
            continue
        if project is None or project.top != top:
            project = Project(top)
        for kind, name in fresh:
            found = project.near(kind, name, rel, new)
            if found:
                names.append(rel + name)
                lines.append("New %s `%s` is near:" % (kind, name))
                lines += ["- " + told(one) for one in found]
    if not lines:
        return
    key = hashlib.sha256("\n".join([str(call.get("session_id")), *sorted(names)]).encode()).hexdigest()[:24]
    mark = os.path.join(tempfile.gettempdir(), "reuse-first-" + key)
    if os.path.exists(mark):
        return
    with open(mark, "w"):
        pass
    if len(lines) > 14:
        lines = lines[:14] + ["- and more"]
    reason = "\n".join(["This project already has similar code.", *lines, "Open the nearest one. Use it, or extend it with an option. If it really does not fit, "
                        "send the same call again: it will pass. Then tell the user why."])
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}))


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("words", nargs="*")
    parser.add_argument("--kind", choices=("component", "hook", "function", "type"))
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--min-users", type=int, default=3)
    parser.add_argument("--hook", action="store_true")
    options = parser.parse_args()
    if options.hook:
        try:
            hook()
        except Exception:  # a broken check must never stop the work
            pass
        return
    top = git(os.getcwd(), "rev-parse", "--show-toplevel").strip()
    if not top:
        sys.exit("reuse: this folder is not in a git repository")
    if not options.words and not options.list:
        parser.error("give words, --list or --hook")
    project = Project(top)
    if options.words:
        found = project.search(options.words, options.kind)
        print("\n".join(map(told, found)) or "nothing near: try other words, then the installed libraries")
        return
    count = Counter()
    for text in project.texts.values():
        count.update(set(re.findall(r"[A-Za-z_$][\w$]*", text)))
    folders = defaultdict(list)
    for kind, name, path, _, _ in project.all:
        if (options.kind or kind) == kind and (kind != "type" or options.kind) and (kind != "function" or len(words(name)) > 1) and count[name] - 1 >= options.min_users:
            folders[os.path.dirname(path)].append((count[name] - 1, name))
    order = sorted(folders.items(), key=lambda f: -sum(n for n, _ in f[1]))
    print("folder: name(files that name it)")
    for folder, names in order[:40]:
        names = sorted(set(names), reverse=True)
        print("%s: %s%s" % (folder, " ".join("%s(%d)" % (name, n) for n, name in names[:15]), " +%d" % (len(names) - 15) if len(names) > 15 else ""))
    if len(order) > 40:
        print("and %d folders with less use" % (len(order) - 40))


if __name__ == "__main__":
    main()
