#!/usr/bin/env python3
"""claims: the statements of a product's texts that need a proof or a look.

  claims.py PATH ...                    signals in the texts below PATH (pages, locales, store texts, code)
  claims.py PATH ... --only number      all the cases of a signal
  claims.py PATH ... --find "9 years" …  each place that still has a fact (spaces and case are ignored)
  claims.py --compare en.json fr.json   numbers that differ between two languages

A signal is not a defect: the reader of the list decides. Nothing is modified, nothing is sent.
Languages of the word lists: English, French, Spanish, German. Python 3.8+, no dependency.
"""
import argparse
import json
import os
import re
import sys

TEXT = {".md", ".mdx", ".txt", ".html", ".htm", ".json", ".yml", ".yaml", ".strings", ".xcstrings", ".arb", ".po", ".csv", ".toml", ".xml"}
CODE = {".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".astro", ".php", ".py", ".rb", ".twig", ".liquid", ".erb", ".swift", ".kt", ".dart"}
SKIP = {"node_modules", ".git", "dist", "build", "out", "vendor", "target", "coverage", "__pycache__", ".next", ".worktrees", "Pods"}
SKIP_FILE = re.compile(r"(lock|\.min\.|\.map$|tsconfig|\.test\.|\.spec\.|CHANGELOG)", re.I)

SIGNALS = {
    "placeholder": r"\b(TODO|FIXME|TBD|lorem ipsum|xxx+)\b|\[(need|à compléter|insert|your)[^\]]*\]|\{\{\s*(todo|name)\s*\}\}",
    "superlative": r"\b(best|fastest|easiest|safest|leading|world[- ]class|revolutionary|number one|only (?:app|tool|solution|platform)|"
                   r"le meilleur|la meilleure|les meilleurs|le plus (?:rapide|sûr|simple)|la plus (?:rapide|sûre|simple)|leader|révolutionnaire|le seul|la seule|"
                   r"el mejor|la mejor|líder|der beste|die beste|das beste|führend\w*|einzigartig\w*)\b|(?:#|n° ?|no\. ?)1\b",
    "absolute": r"\b(always|never|guaranteed?|instantly|everywhere|risk[- ]free|toujours|jamais|garanti\w*|instantané\w*|partout|sans risque|"
                r"siempre|nunca|garantizad\w*|immer|niemals|garantiert\w*)\b|\b100 ?%",
    "certified": r"\b(certifi\w+|zertifizi\w+|complian\w+|conforme\w*|konform\w*|approved by|homologu\w+|ISO ?\d+|SOC ?2|HIPAA|GDPR|RGPD|DSGVO|HDS|awards?|patent\w*|breveté\w*)\b",
    "ageing": r"\b\d+ ?(?:years?|ans|années|años|jahre)\b|\b(?:currently|recently|brand new|actuellement|récemment|bientôt|coming soon|"
              r"próximamente|demnächst|beta|bêta|alpha)\b",
    "pressure": r"\b(only \d+ (?:[a-z]+ )?left|last chance|hurry|limited time|offer ends|act now|plus que \d+|dernière chance|dépêchez|offre limitée|se termine dans|"
                r"countdown|compte à rebours|última oportunidad|letzte chance)\b",
    "review": r"\b(trusted by|loved by|testimonials?|reviews?|témoignages?|avis (?:clients?|vérifiés?)|ils nous font confiance|reseñas|kundenstimmen)\b|[★⭐]|\b[45][.,]\d ?/ ?5",
    "number": r"(?<![\w.#/-])[+~]?\d[\d   .,]*(?: ?(?:%|k|M|x|€|\$|£|\+))?(?= ?[^\W\d_]{2,}|\b ?%)",
    "worn": r"\b(seamless\w*|unlock|unleash|elevate|empower\w*|game[- ]chang\w+|cutting[- ]edge|supercharge|in today's|delve|robust|leverag\w+|effortless\w*|"
            r"à l'ère d\w+|solution innovante|clé en main|sans couture|n'a jamais été aussi|libérez|boostez|révolutionnez|nahtlos\w*|innovador\w*)\b|"
            r"\b(?:it's|this is) not (?:just )?[^.]{3,40}[,;—–-] ?it's\b|\bce n'est pas [^.]{3,40}[,;—–-] ?c'est\b",
    "prechecked": r"type=[\"']checkbox[\"'][^>]*\b(?:default)?checked\b(?!=\{)",
}
NOTES = {
    "placeholder": "text that is not finished", "superlative": "needs a proof that a third party can check", "absolute": "one counter-example makes it false",
    "certified": "needs the document, its date and its scope", "ageing": "becomes false with time: write a date, or check the state today",
    "pressure": "must be true: a real end, a real stock", "review": "needs a real author and their agreement",
    "number": "needs a source", "worn": "worn wording: replace it with a fact", "prechecked": "a box must not be checked in advance for a consent",
}
# Longest text that the store or the ad accepts. Check again: these limits change.
LIMITS = {"name.txt": 30, "subtitle.txt": 30, "keywords.txt": 100, "promotional_text.txt": 170, "description.txt": 4000,
          "title.txt": 30, "short_description.txt": 80, "full_description.txt": 4000}


def files(paths):
    for path in paths:
        if os.path.isfile(path):
            yield path
        for folder, dirs, names in os.walk(path):
            dirs[:] = sorted(d for d in dirs if d not in SKIP and not d.startswith("."))
            for name in sorted(names):
                if os.path.splitext(name)[1].lower() in TEXT | CODE and not SKIP_FILE.search(name):
                    yield os.path.join(folder, name)


def read(path):
    if os.path.getsize(path) > 2_000_000:
        return []
    with open(path, encoding="utf-8", errors="replace") as file:
        return file.read().splitlines()


def visible(line, code):
    """The part of a line that a visitor can read."""
    if not code:
        return re.sub(r"<[^>]+>", " ", line)
    if re.match(r"\s*(//|\*|/\*|#|import |export \* |from )", line):
        return ""
    parts = [m.group(2) for m in re.finditer(r"([\"'`])((?:(?!\1).){8,}?)\1", line) if " " in m.group(2) and not re.search(r"[{};]|^\s*[\w-]+(?:[: ][\w\[\]/.:-]+){3,}$", m.group(2))]
    parts += re.findall(r">([^<>{}]{3,})<", line)
    if not parts and re.match(r"\s*[A-ZÀ-Ý«“][^<>{}=;()]{15,}$", line):
        parts = [line]
    return " ".join(parts)


def scan(paths, only):
    found, count = {}, 0
    patterns = {name: re.compile(rule, re.I) for name, rule in SIGNALS.items() if not only or name in only}
    for path in files(paths):
        count += 1
        lines, name = read(path), os.path.basename(path)
        code = os.path.splitext(path)[1].lower() in CODE
        if name in LIMITS and (not only or "too-long" in only):
            size = len("\n".join(lines).strip())
            if size > LIMITS[name]:
                found.setdefault("too-long", []).append(f"{path}: {size} characters, limit {LIMITS[name]}")
        fence = False
        for number, line in enumerate(lines, 1):
            if line.lstrip().startswith(("```", "~~~")):
                fence = not fence
            if fence:
                continue
            text = visible(line, code)
            for signal, pattern in patterns.items():
                source = line if signal == "prechecked" else text
                if signal == "number" and len(source.split()) < 3:
                    continue
                match = pattern.search(source)
                if match:
                    start = max(0, match.start() - 45)
                    found.setdefault(signal, []).append(f"{path}:{number} …{' '.join(source[start:match.end() + 45].split())}…")
    print(f"# {count} files read")
    for signal in ["too-long", *SIGNALS]:
        rows = found.get(signal)
        if rows:
            print(f"{signal} x{len(rows)}: {NOTES.get(signal, 'refused or cut by the store')}")
            for row in rows if only else rows[:4]:
                print(f"    {row[:190]}")
    return 0


def find(paths, facts):
    total = 0
    for fact in facts:
        pattern = re.compile(r"[\s\u00a0\u202f]*".join(re.escape(w) for w in fact.split()), re.I)
        rows = [f"{path}:{n} {' '.join(line.split())[:140]}" for path in files(paths) for n, line in enumerate(read(path), 1) if pattern.search(line)]
        total += len(rows)
        print(f'"{fact}" x{len(rows)}')
        for row in rows:
            print(f"    {row}")
    return 1 if total else 0


def flat(value, name=""):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from flat(v, f"{name}.{k}" if name else str(k))
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from flat(v, f"{name}[{i}]")
    elif isinstance(value, str):
        yield name, value


def load(path):
    if path.endswith(".json"):
        with open(path, encoding="utf-8") as file:
            return dict(flat(json.load(file)))
    blocks = [b for b in re.split(r"\n\s*\n", "\n".join(read(path))) if b.strip()]
    return {f"block {i}": b for i, b in enumerate(blocks, 1)}


def numbers(text):
    text = re.sub(r"\{[^}]*\}|<[^>]+>|https?://\S+", " ", text)
    text = re.sub(r"(?<=\d)[ \u00a0\u202f.,](?=\d{3}(?!\d))", "", text)
    return sorted(n.replace(",", ".").rstrip(".") for n in re.findall(r"\d+(?:[.,]\d+)?", text))


def compare(first, second):
    a, b, bad = load(first), load(second), 0
    if first.endswith(".json"):
        for name in [*(k for k in a if k not in b), *(k for k in b if k not in a)]:
            bad += 1
            print(f"missing in {second if name in a else first}: {name}")
    elif len(a) != len(b):
        print(f"different structure: {len(a)} and {len(b)} blocks. Compare by hand after the first difference")
        bad += 1
    for name in a:
        if name in b and numbers(a[name]) != numbers(b[name]):
            bad += 1
            print(f"{name}: {', '.join(numbers(a[name])) or 'none'} / {', '.join(numbers(b[name])) or 'none'}")
            print(f"    {' '.join(a[name].split())[:90]}\n    {' '.join(b[name].split())[:90]}")
    print(f"# {len(a)} texts, {bad} difference(s)")
    return 1 if bad else 0


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="*")
    parser.add_argument("--only", help="signals, separated by commas: too-long, " + ", ".join(SIGNALS))
    parser.add_argument("--find", action="extend", nargs="+", metavar="FACT")
    parser.add_argument("--compare", nargs=2, metavar=("FILE", "FILE"))
    args = parser.parse_args()
    if args.compare:
        return compare(*args.compare)
    missing = [p for p in args.paths if not os.path.exists(p)]
    if missing or not args.paths:
        parser.error(f"path not found: {', '.join(missing)}" if missing else "give a path")
    return find(args.paths, args.find) if args.find else scan(args.paths, set(args.only.split(",")) if args.only else None)


if __name__ == "__main__":
    sys.exit(main())
