#!/usr/bin/env python3
"""find_skills: measure your skills, and find public skills on the same subject. Reads only, runs nothing that it finds.

  find_skills.py mine <skills folder>
  find_skills.py rules <skills folder> [skill...]      files with a "Last check: YYYY-MM-DD", oldest first, and their pages
  find_skills.py sources <skills folder> [skill...]    public projects named in each NOTICE, and what moved since our last change
  find_skills.py search "<words>" ["<words>"...] [--match REGEX] [--min-stars 50] [--exclude owner/repo]
  find_skills.py get <owner/repo> <commit> <path> --out <folder>

GitHub is read with `gh` if it is signed in. If not, with Python and GITHUB_TOKEN; without a token, the limits are low.
"""
import argparse, json, os, re, shutil, subprocess, sys
import urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

API = "https://api.github.com"
GH = None


def run(*command, cwd=None):
    try:
        done = subprocess.run(command, cwd=cwd, capture_output=True, text=True, encoding="utf-8", timeout=30)
        return done.stdout.strip() if done.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def api(path, raw=False):
    """Read GitHub with `gh` if it is there and signed in, if not with Python alone."""
    accept = "application/vnd.github.raw" if raw else "application/vnd.github+json"
    if GH:
        done = subprocess.run([GH, "api", path.lstrip("/"), "-H", "Accept: " + accept], capture_output=True, timeout=60)
        if done.returncode:
            raise OSError(done.stderr.decode("utf-8", "replace").strip()[:200])
        data = done.stdout
    else:
        headers = {"User-Agent": "find-skills", "Accept": accept}
        if os.environ.get("GITHUB_TOKEN"):
            headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
        with urllib.request.urlopen(urllib.request.Request(API + path, headers=headers), timeout=30) as answer:
            data = answer.read()
    return data if raw else json.loads(data)


def header(text, key):
    found = re.search(rf"^{key}:[ \t]*(.*(?:\n[ \t]+.*)*)", text, re.M)
    return re.sub(r"\s+", " ", re.sub(r"^[|>][+-]?\s", "", found[1])).strip().strip("\"'") if found else ""


def mine(folder):
    print("skill | description | SKILL.md | references | last change  (sizes: characters / 4)")
    for path in sorted(Path(folder).glob("*/SKILL.md")):
        text = path.read_text(encoding="utf-8")
        others = sum(len(p.read_text(encoding="utf-8", errors="replace")) for p in path.parent.rglob("*.md") if p != path)
        date = run("git", "log", "-1", "--format=%cs", "--", str(path.parent.resolve()), cwd=path.parent) or "unknown"
        print(f"{path.parent.name} | {len(header(text, 'description')) // 4} | {len(text) // 4} | {others // 4} | {date}")


def rules(folder, names):
    """The dated files and their addresses, then the commits of the files copied from other projects."""
    dated, copied = [], []
    for skill in sorted(p.parent for p in Path(folder).glob("*/SKILL.md")):
        if names and skill.name not in names:
            continue
        for path in sorted(skill.rglob("*.md")):
            text = path.read_text(encoding="utf-8", errors="replace")
            date = re.search(r"Last check[^:\n]*:\s*(\d{4}-\d\d-\d\d)", text)
            if date:
                links = sorted(set(re.findall(r"https://[^\s)>`|\"]+", text)))
                dated.append((date[1], f"{skill.name}/{path.relative_to(skill).as_posix()}", [u.rstrip(".,;:") for u in links]))
        notice = skill / "NOTICE"
        if notice.exists():
            for repo, commit in re.findall(r"github\.com/([\w.-]+/[\w.-]+)\s+\(commit ([0-9a-f]{7,40})", notice.read_text(encoding="utf-8")):
                copied.append(f"{skill.name} | {repo} | {commit}")
    print("last check | file | official pages")
    for date, name, links in sorted(dated):
        print(f"{date} | {name} | {' '.join(links) or 'none in this file: look in the other references of the skill'}")
    if copied:
        print("\ncopied files: skill | repository | our commit")
        print("\n".join(copied))


def sources(folder, names):
    """The public projects that each NOTICE names. One line for each project, the most changed first."""
    users, since = {}, {}
    for notice in sorted(Path(folder).glob("*/NOTICE")):
        skill = notice.parent
        if names and skill.name not in names:
            continue
        date = run("git", "log", "-1", "--format=%cI", "--", str(skill.resolve()), cwd=skill)
        for repo in re.findall(r"https://github\.com/([\w.-]+/[\w.-]*\w)", notice.read_text(encoding="utf-8")):
            users.setdefault(repo, set()).add(skill.name)
            since[repo] = min(filter(None, (since.get(repo), date)), default="")
    failed = []

    def look(repo):
        try:
            facts, after = api(f"/repos/{repo}"), since[repo]
            query = f"&since={urllib.parse.quote(after)}" if after else ""
            commits = api(f"/repos/{repo}/commits?per_page=100{query}") if after else []
            return len(commits), facts, repo
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            failed.append(f"{repo}: {error}")

    with ThreadPoolExecutor(4) as pool:
        rows = [row for row in pool.map(look, sorted(users)) if row]
    print("commits since our change | stars | licence | pushed | repository | our skills")
    for count, facts, repo in sorted(rows, key=lambda row: (-row[0], row[2])):
        licence = (facts.get("license") or {}).get("spdx_id") or "NONE"
        number = "?" if not since[repo] else "100+" if count == 100 else count
        archived = " (archived)" if facts.get("archived") else ""
        print(f"{number} | {facts['stargazers_count']} | {licence} | {facts['pushed_at'][:10]} | {repo}{archived} | {', '.join(sorted(users[repo]))}")
    for line in failed:
        print("NOT READ " + line, file=sys.stderr)
    return 1 if failed and not rows else 0


def search(options):
    failed = []

    def ask(path):
        try:
            return api(path)
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            failed.append(f"{path.split('?')[0]}: {error}")
            return {}

    repos = {}
    for words in options.words:
        query = urllib.parse.quote(f"{words} stars:>={options.min_stars} archived:false")
        for item in ask(f"/search/repositories?q={query}&sort=stars&per_page=15").get("items", []):
            repos[item["full_name"]] = item
    excluded = {name.lower() for name in options.exclude}
    repos = [r for r in repos.values() if r["full_name"].lower() not in excluded]
    repos.sort(key=lambda r: -r["stargazers_count"])
    pattern = re.compile(options.match, re.I)

    def skills(repo):
        name = repo["full_name"]
        commit = ask(f"/repos/{name}/commits/{urllib.parse.quote(repo['default_branch'], safe='')}").get("sha")
        tree = ask(f"/repos/{name}/git/trees/{commit}?recursive=1") if commit else {}
        if tree.get("truncated"):
            failed.append(f"{name}: list of files incomplete")
        once = {}  # a repository often holds the same skill for each agent and in each language: the shortest path stays
        for item in sorted(tree.get("tree", []), key=lambda item: (len(item["path"]), item["path"])):
            folder, _, last = ("/" + item["path"]).rpartition("/")
            label = folder.rpartition("/")[2] or name
            if last == "SKILL.md" and pattern.search(label):
                once.setdefault(label, (repo, commit, item["path"], item.get("size", 0)))
        return list(once.values())

    with ThreadPoolExecutor(4) as pool:
        rows = [row for found in pool.map(skills, repos[:options.repos]) for row in found]
    print("stars | licence | pushed | size/4 | repository | commit | path")
    for repo, commit, path, size in rows[:options.limit]:
        licence = (repo.get("license") or {}).get("spdx_id") or "NONE"
        print(f"{repo['stargazers_count']} | {licence} | {repo['pushed_at'][:10]} | {size // 4} | {repo['full_name']} | {commit[:12]} | {path}")
    print(f"{len(rows)} skills in {min(len(repos), options.repos)} repositories" + (f", {options.limit} shown" if len(rows) > options.limit else ""))
    for line in failed:
        print("NOT READ " + line, file=sys.stderr)
    return 1 if failed and not rows else 0


def get(options):
    data = api(f"/repos/{options.repo}/contents/{urllib.parse.quote(options.path)}?ref={options.commit}", raw=True)
    out = Path(options.out)
    out.mkdir(parents=True, exist_ok=True)
    # Never the name SKILL.md: a skill found on the internet must not be loaded by an agent.
    target = out / (re.sub(r"[^\w.-]+", "_", f"{options.repo}_{options.path}") + ".txt")
    target.write_bytes(data)
    print(target)


def main():
    global GH
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("mine").add_argument("folder")
    for name in ("rules", "sources"):
        one = actions.add_parser(name)
        one.add_argument("folder")
        one.add_argument("names", nargs="*")
    find = actions.add_parser("search")
    find.add_argument("words", nargs="+")
    find.add_argument("--match", default=".", help="keep the skills whose name matches this")
    find.add_argument("--min-stars", type=int, default=50)
    find.add_argument("--exclude", action="append", default=[])
    find.add_argument("--repos", type=int, default=15)
    find.add_argument("--limit", type=int, default=30)
    one = actions.add_parser("get")
    for name in ("repo", "commit", "path"):
        one.add_argument(name)
    one.add_argument("--out", required=True)
    options = parser.parse_args()
    if options.action in ("search", "get", "sources") and run("gh", "auth", "token"):
        GH = shutil.which("gh")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        return {"mine": lambda: mine(options.folder), "rules": lambda: rules(options.folder, options.names), "sources": lambda: sources(options.folder, options.names), "search": lambda: search(options), "get": lambda: get(options)}[options.action]()
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        sys.exit(f"cannot read: {error}")


if __name__ == "__main__":
    sys.exit(main())
