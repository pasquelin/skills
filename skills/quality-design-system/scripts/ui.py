#!/usr/bin/env python3
"""ui: the shared components of a project, and the interface written by hand beside them. No model, no install.

  ui.py [--out FILE] [--layer FOLDER]... [paths...]     the whole repository; paths limit the leads
  ui.py --diff FILE [--out FILE] [--layer FOLDER]...    only the lines that a diff adds

It lists the shared components with their number of users, the files of design tokens, then the leads: native elements
that a shared component replaces, components that look like a shared one and do not use it, colours, sizes and styles
written by hand, and groups of classes that repeat. --layer names the folder of the shared components if the script
does not find it. A lead is not a proof. Nothing is written in the repository.
"""

import argparse
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

MAX_LEADS = 25
MAX_COMPONENTS = 60
MAX_IN_REVIEW = 20
MAX_BYTES = 1000000
MARKUP = (".tsx", ".jsx", ".vue", ".svelte", ".astro", ".html", ".erb", ".twig", ".hbs", ".cshtml", ".razor", ".blade.php")
NATIVE = (".swift", ".kt", ".dart")
STYLES = (".css", ".scss", ".sass", ".less", ".styl")
ONE_PER_FILE = (".vue", ".svelte", ".astro", ".razor")
LAYER = re.compile(r"(^|/)(ui|ui-kit|uikit|design-?system|atoms|molecules|organisms|primitives|shared/components|components/(shared|common|base|core))/", re.I)
TOKENS = re.compile(r"(^|/)[^/]*(tokens?|theme|colou?rs|palette|typography|tailwind\.config|variables)[^/]*$", re.I)
TESTS = re.compile(r"(^|/)(tests?|__tests__|specs?)/|[._-](test|spec)s?\.[^/]+$|(^|/)test_[^/]+$|Tests?\.(java|cs|kt|swift)$")
SKIPPED = re.compile(r"(^|/)(node_modules|vendor|third_party|dist|build|target|\.venv)/|\.min\.|\.map$|\.svg$|\.lock$|(^|/)(package-lock\.json|pnpm-lock\.yaml)$|[._](generated|g|pb)\.")
HUNK = re.compile(r"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
WORD = re.compile(r"[A-Za-z_$][\w$]*")
COMPONENT = re.compile(r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function|const|class)\s+([A-Z][A-Za-z0-9]*[a-z][A-Za-z0-9]*)\b(?!\s*(?::\s*\w+(?:<[^=]*>)?\s*)?=\s*(?:[\[{'\"\d]|new\b|createContext|React\.createContext))")
COMPONENT_NATIVE = re.compile(r"\bstruct\s+([A-Z]\w*)\s*(?:<[^>]*>)?\s*:\s*(?:some\s+)?View\b|\bfun\s+([A-Z]\w*)\s*\(|\bclass\s+([A-Z]\w*)\s+extends\s+(?:Stateless|Stateful|Hook|Consumer)\w*Widget\b")
# The native element, and the names that a shared component for it usually has.
ELEMENTS = {"button": ("Button",), "input": ("Input", "TextField", "TextInput", "Checkbox", "Field"), "select": ("Select", "Dropdown"),
            "textarea": ("Textarea", "TextArea"), "dialog": ("Dialog", "Modal"), "table": ("Table", "DataTable"), "label": ("Label",),
            "progress": ("Progress", "ProgressBar"), "details": ("Accordion", "Disclosure", "Collapsible")}
ELEMENT = re.compile(r"<(%s)(?=[\s>/]|$)" % "|".join(ELEMENTS))
COLOUR = re.compile(r"(?<![\w&/])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b(?!-)|\b(?:rgb|hsl)a?\(\s*[\d.][^)]*\)|\boklch\([^)]*\)|\bColor\(0x\w+\)|\b(?:UI|NS)?Color\(\s*(?:red|\.sRGB|hex)[^)]*\)")
PALETTE = re.compile(r"(?<![\w-])(?:bg|text|border|ring|fill|stroke|from|via|to|shadow|outline|divide|accent|caret|decoration)-(?:slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-\d{2,3}\b")
ARBITRARY = re.compile(r"(?<![\w-])-?[a-z][a-z-]*-\[(?!var\(|--|&|@)[^\]\s]+\]")
INLINE = re.compile(r"\bstyle=(?:\{\{[^}]*\}?\}?|\"[^\"]*\")")
CLASSES = re.compile(r"\bclass(?:Name)?=(?:\{\s*)?[\"'`]([^\"'`${}]+)[\"'`]")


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


def section(title, leads, unknown=None):
    lines = ["", "## %s (%s)" % (title, "not checked: " + unknown if unknown else len(leads))]
    lines += ["- " + lead for lead in leads[:MAX_LEADS]]
    if len(leads) > MAX_LEADS:
        lines.append("- and %d more: run again with a folder" % (len(leads) - MAX_LEADS))
    return lines


def components(name, text):
    """(component, line) for each component that a file declares."""
    if name.endswith(ONE_PER_FILE):
        stem = os.path.splitext(os.path.basename(name))[0]
        return [("".join(part[:1].upper() + part[1:] for part in re.split(r"[-_.+]", stem)), 1)]
    rule = COMPONENT if name.endswith((".tsx", ".jsx")) else COMPONENT_NATIVE if name.endswith(NATIVE) else None
    found = []
    for at, line in enumerate(text.split("\n") if rule else [], 1):
        match = None if line.startswith((" ", "\t")) and rule is COMPONENT else rule.search(line)
        if match:
            found.append((next(group for group in match.groups() if group), at))
    return found


def family(name):
    """Two files of one family can use the same components."""
    end = os.path.splitext(name)[1]
    return ".tsx" if end == ".jsx" else end


def grouped(leads):
    """The most repeated values first, each with some of its places."""
    places = defaultdict(list)
    for value, place in leads:
        places[value].append(place)
    ranked = sorted(places.items(), key=lambda item: (-len(item[1]), item[0]))
    return ["%s  %d x: %s%s" % (value, len(where), ", ".join(where[:4]), ", ..." if len(where) > 4 else "") for value, where in ranked]


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="*")
    parser.add_argument("--diff")
    parser.add_argument("--out")
    parser.add_argument("--layer", action="append", default=[], help="folder of the shared components, from the root of the repository")
    args = parser.parse_args()
    top, added, _ = read_diff(args.diff) if args.diff else (None, {}, set())
    if not top:
        done = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True)
        if done.returncode:
            sys.exit("ui: this folder is not in a git repository")
        top = done.stdout.decode().strip()
    limits = [os.path.relpath(os.path.realpath(path), os.path.realpath(top)).replace(os.sep, "/") for path in args.paths]
    layers = [layer.strip("/").replace(os.sep, "/") + "/" for layer in args.layer]

    def wanted(name, at):
        inside = not limits or any(limit == "." or name == limit or name.startswith(limit + "/") for limit in limits)
        return inside and (not args.diff or at in added.get(name, ()))

    def in_layer(name):
        return any(name.startswith(layer) for layer in layers) if layers else bool(LAYER.search(name))

    texts = {}
    for name in listed(top):
        if name.endswith((*MARKUP, *NATIVE, *STYLES)) or TOKENS.search(name):
            text = None if TESTS.search(name) or ".stories." in name else text_of(top, name)
            if text is not None:
                texts[name] = text
    declared = [(symbol, name, at) for name, text in texts.items() for symbol, at in components(name, text)]
    users = defaultdict(set)
    for name, text in texts.items():
        if name.endswith((*MARKUP, *NATIVE)):
            for word in set(re.findall(r"\b([A-Z]\w*)\s*[({]" if name.endswith(NATIVE) else r"<([A-Za-z][\w-]*)", text)):
                users["".join(part[:1].upper() + part[1:] for part in word.split("-"))].add(name)
    shared = {symbol: (name, at) for symbol, name, at in declared if in_layer(name)}
    guessed = not shared
    if guessed:
        shared = {symbol: (name, at) for symbol, name, at in declared if len(users[symbol] - {name}) > 2}

    homes = {name for name, _ in shared.values()}
    tokens = []
    for name, text in texts.items():
        variables = len(set(re.findall(r"(?<![\w-])(--[\w-]+)\s*:", text))) if name.endswith(STYLES) else 0
        if variables > 4 or "@theme" in text or TOKENS.search(name) and name.endswith((*STYLES, ".ts", ".js", ".mjs", ".cjs", ".json", *NATIVE)):
            tokens.append("%s%s" % (name, ": %d variables" % variables if variables else ""))

    elements, alike, fresh = [], [], []
    values = {kind: [] for kind in ("colour", "palette", "arbitrary", "inline")}
    groups, group_new = defaultdict(list), set()
    for symbol, name, at in declared:
        if shared.get(symbol) == (name, at) or in_layer(name) and not guessed:
            continue
        base = max((other for other in shared if len(other) > 3 and symbol.endswith(other) and shared[other][0] != name), key=len, default=None)
        if wanted(name, at):
            fresh.append("%s:%d  %s" % (name, at, symbol))
            if base and name not in users[base]:
                alike.append("%s:%d  %s looks like %s (%s), and its file does not use it" % (name, at, symbol, base, shared[base][0]))
    for name, text in texts.items():
        own = in_layer(name) or name in homes
        token_file = bool(TOKENS.search(name))
        for at, line in enumerate(text.split("\n"), 1):
            place = "%s:%d" % (name, at)
            if name.endswith(MARKUP):
                for classes in CLASSES.findall(line):
                    if len(set(classes.split())) > 3:
                        key = " ".join(sorted(set(classes.split())))
                        groups[key].append(place)
                        if wanted(name, at):
                            group_new.add(key)
            if not wanted(name, at):
                continue
            if not token_file and not re.search(r"--[\w-]+\s*:", line):
                values["colour"] += [(value, place) for value in COLOUR.findall(line)]
            if name.endswith(MARKUP):
                values["palette"] += [(value, place) for value in PALETTE.findall(line)]
                values["arbitrary"] += [(value, place) for value in ARBITRARY.findall(line)]
                values["inline"] += [(value[:70], place) for value in INLINE.findall(line)]
                for element in [] if own else ELEMENT.findall(line):
                    better = next((other for other in ELEMENTS[element] if other in shared), None)
                    if better and family(shared[better][0]) == family(name):
                        elements.append("%s  <%s>: %s exists (%s)" % (place, element, better, shared[better][0]))
    repeated = sorted(((len(where), key, where) for key, where in groups.items() if len(where) > 2 and key in group_new), reverse=True)

    lines = ["# Interface of %s" % top, "%d files read. A lead is not a proof." % len(texts), ""]
    lines.append("## Shared components (%d%s)" % (len(shared), ", guessed: no shared folder found, these have 3 users or more" if guessed else ""))
    ranked = sorted(shared.items(), key=lambda item: (-len(users[item[0]] - {item[1][0]}), item[0]))
    limit = MAX_IN_REVIEW if args.diff else MAX_COMPONENTS
    lines += ["- %s  %s  used by %d files" % (symbol, name, len(users[symbol] - {name})) for symbol, (name, _) in ranked[:limit]]
    if len(ranked) > limit:
        lines.append("- and %d more, with fewer users%s" % (len(ranked) - limit, ": run without --diff" if args.diff else ""))
    lines += section("Design tokens", tokens)
    if args.diff:
        lines += section("New components outside the shared folder", fresh)
    lines += section("Native elements that a shared component replaces", elements)
    lines += section("Components that look like a shared one", alike)
    lines += section("Same classes in 3 places or more: a component or a variant is missing", ["%d x `%s`: %s" % (count, key[:160], ", ".join(where[:4])) for count, key, where in repeated])
    lines += section("Colours written by hand", grouped(values["colour"]))
    lines += section("Colours of the raw Tailwind palette", grouped(values["palette"]))
    lines += section("Arbitrary Tailwind values", grouped(values["arbitrary"]))
    lines += section("Inline styles", grouped(values["inline"]))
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
