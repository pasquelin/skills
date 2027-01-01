#!/usr/bin/env python3
"""clean: find and delete what no longer has a use, in git projects and on the machine.

  clean.py scan [PATH ...]        the project of the current folder, or the projects under PATH
  clean.py scan --all             all projects under the home folder, and the machine
                                  (temporary files, leftovers of AI tools, caches)
  clean.py apply PLAN --safe      delete the "safe" entries of the plan
  clean.py apply PLAN --ids 4,7-9 delete the entries that the user chose

scan deletes nothing. It prints a short summary and writes the full list in a plan file.
apply checks each entry again before it deletes it. Python 3.8+, no dependency.
Works on macOS, Linux and Windows.
"""
import argparse
import filecmp
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

DAY = 86400
NOW = time.time()
HOME = os.path.realpath(os.path.expanduser("~"))
WINDOWS = os.name == "nt"
WORKERS = min(8, os.cpu_count() or 2)

PROTECTED = re.compile(
    r"^(main|master|trunk|develop|development|dev|next|stag(e|ing)|pre-?prod|prod(uction)?|gh-pages|pages|"
    r"(release|support|stable)([/-].*)?|v?\d+([.-](\d+|x))+)$", re.I)
BASES = ("main", "master", "trunk", "develop", "development", "dev")
BUILD = re.compile(
    r"^(target|dist|build|out|obj|DerivedData|coverage|__pycache__|cmake-build-.*|\.(next|nuxt|output|turbo|vite|"
    r"parcel-cache|cache|gradle|pytest_cache|mypy_cache|ruff_cache|tox|nyc_output|angular|svelte-kit|expo|dart_tool|"
    r"eslintcache|build))$")
DEPS = re.compile(r"^(node_modules|\.?venv|Pods|vendor)$")
LOCKS = ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb", "uv.lock", "poetry.lock",
         "Pipfile.lock", "requirements.txt", "Podfile.lock", "composer.lock", "Gemfile.lock", "go.sum")
LOGS = re.compile(r"(^(logs?|test-results|playwright-report|traces?)$|\.(log|log\.\d+|heapsnapshot|cpuprofile|tmp|stackdump)$)", re.I)
WORK = re.compile(r"^\.?(tmp|temp|scratch|screenshots?|captures?|recordings?|measures?|bench(marks?|-results)?)$", re.I)
SECRET = re.compile(r"(^\.env|\.(pem|key|p12|pfx|jks|keystore|sqlite3?|db|kdbx|tfstate)$|credential|secret)", re.I)
# Temporary caches that stay in use for ever: only their old files go.
TEMP_CACHE = re.compile(r"^(.*[._-]?cache([._-].*)?|jest[_-].*|haste-map.*|metro-file-map.*|tsx-.*|ts-node.*)$", re.I)
# Names that developer and AI tools give to their one-time leftovers.
TEMP_TOOL = re.compile(
    r"^(tmp[._-]?[A-Za-z0-9_]{6,}|\.?(org\.chromium|com\.google\.chrome)\..*|puppeteer.*|playwright.*|"
    r"(npm|npx|yarn|pnpm|bunx|pip|uv|cargo|rustc|go-build|esbuild|vite|vitest|webpack|electron|xcodedistpipeline|"
    r"react|metro|gradle|codex|claude|gemini|cursor|copilot|aider|opencode|chrome-devtools-mcp)[-_.].*)$", re.I)
TEMP_SYSTEM = re.compile(r"^(com\.apple\..*|temporaryitems|\.(x11|ice|xim|font|test)-?unix|systemd-.*|snap[.-].*|"
                         r".*[._-]locks?([._-].*)?|powerlog|\.x\d+-lock|dbus-.*|ssh-.*|tmux-.*|\.ds_store)$", re.I)


def run(argv, cwd=None, wait=60):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0", LC_ALL="C", GH_PROMPT_DISABLED="1")
    env.setdefault("GIT_SSH_COMMAND", "ssh -o BatchMode=yes -o ConnectTimeout=10")
    try:
        done = subprocess.run(argv, cwd=cwd, env=env, timeout=wait, stdin=subprocess.DEVNULL, capture_output=True)
    except (OSError, subprocess.TimeoutExpired) as error:
        return 127, "", str(error)
    return done.returncode, done.stdout.decode("utf-8", "replace"), done.stderr.decode("utf-8", "replace")


def git(repo, *args, wait=60):
    code, out, _ = run(["git", "-c", "core.quotePath=false", *args], repo, wait)
    return out.rstrip("\n") if code == 0 else None


def walk(top):
    """Each file below top, links not followed."""
    todo = [top]
    while todo:
        try:
            with os.scandir(todo.pop()) as found:
                for entry in found:
                    try:
                        if entry.is_dir(follow_symlinks=False):
                            todo.append(entry.path)
                        else:
                            yield entry.path, entry.stat(follow_symlinks=False)
                    except OSError:
                        pass
        except OSError:
            pass


def used(info):
    blocks = getattr(info, "st_blocks", None)
    size = info.st_size if blocks is None else blocks * 512
    return size // max(1, info.st_nlink)


def weigh(path):
    """(bytes, date of the newest file) of a file or folder."""
    try:
        info = os.lstat(path)
    except OSError:
        return 0, 0
    if not stat.S_ISDIR(info.st_mode):
        return used(info), info.st_mtime
    total, newest = 0, info.st_mtime
    for _, one in walk(path):
        total += used(one)
        newest = max(newest, one.st_mtime)
    return total, newest


def probe(path, idle, budget):
    """(bytes, idle?, holds a git copy?) of an entry. Stops at the first recent file: the entry is in use."""
    total, copy, end = 0, False, time.time() + budget
    try:
        info = os.lstat(path)
    except OSError:
        return 0, False, False  # gone since the listing
    if NOW - info.st_mtime < idle:
        return 0, False, False
    for count, (name, one) in enumerate(walk(path) if stat.S_ISDIR(info.st_mode) else [(path, info)]):
        if NOW - one.st_mtime < idle or count % 1000 == 999 and time.time() > end:
            return 0, False, copy  # not proved idle: it stays
        total += used(one)
        copy = copy or name.endswith((f"{os.sep}.git", f"{os.sep}.git{os.sep}HEAD"))
    return total, True, copy


def holds_git(top, depth=4):
    todo = [(top, 0)]
    while todo:
        folder, level = todo.pop()
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    if entry.name == ".git":
                        return True
                    if level < depth and entry.name != "node_modules" and entry.is_dir(follow_symlinks=False):
                        todo.append((entry.path, level + 1))
        except OSError:
            pass
    return False


def old_part(path, days, budget, keep=()):
    """(bytes of the files older than days, bytes of all, complete?). Stops after budget seconds."""
    total, everything, end = 0, 0, time.time() + budget
    for count, (name, one) in enumerate(walk(path)):
        everything += used(one)
        if NOW - one.st_mtime > days * DAY and not (keep and set(keep) & set(Path(name).parts)):
            total += used(one)
        if count % 1000 == 999 and time.time() > end:
            return total, everything, False
    return total, everything, True


def big_files(top, floor, skip):
    """Files above floor below top, 5 levels down."""
    found, todo = [], [(top, 0)]
    while todo:
        folder, level = todo.pop()
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    if entry.is_dir(follow_symlinks=False):
                        if level < 5 and entry.path not in skip and entry.name not in (".git", "node_modules"):
                            todo.append((entry.path, level + 1))
                    elif entry.is_file(follow_symlinks=False) and entry.stat(follow_symlinks=False).st_size > floor:
                        found.append((entry.path, used(entry.stat(follow_symlinks=False))))
        except OSError:
            pass
    return found


def size(path):
    if not WINDOWS:
        _, out, _ = run(["du", "-sk", path], wait=120)
        if out[:1].isdigit():
            return int(out.split()[0]) * 1024
    return weigh(path)[0]


def mtime(path):
    try:
        return os.lstat(path).st_mtime
    except OSError:
        return 0


def busy_folders():
    """The folders in which a process runs: another session, a server, a build."""
    found = set()
    if os.path.isdir("/proc/self"):
        for pid in filter(str.isdigit, os.listdir("/proc")):
            try:
                found.add(os.readlink(f"/proc/{pid}/cwd"))
            except OSError:
                pass
    elif not WINDOWS:
        out = run(["lsof", "-a", "-d", "cwd", "-Fn"])[1]
        found = {line[1:] for line in out.splitlines() if line.startswith("n/")}
    return {real(p) for p in found}  # Windows itself refuses to delete a folder in use


def under(path, parent):
    """Same as inside, for paths that real() already made absolute."""
    return path == parent or path.startswith(parent.rstrip(os.sep) + os.sep)


def real(path):
    return os.path.normcase(os.path.realpath(path))


def inside(path, parent):
    return under(real(path), real(parent))


def is_busy(path, busy):
    path = real(path)
    return any(under(folder, path) for folder in busy)


def human(count):
    return f"{count / 1e9:.1f} GB" if count >= 1e9 else f"{count / 1e6:.0f} MB"


# ---------------------------------------------------------------- git projects

def find_projects(roots, depth=6):
    found, skip = [], {"node_modules", "Library", "AppData"}
    todo = [(os.path.realpath(r), 0) for r in roots]
    while todo:
        folder, level = todo.pop()
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    if entry.name == ".git":
                        if entry.is_dir(follow_symlinks=False):
                            found.append(folder)
                    elif (level < depth and entry.is_dir(follow_symlinks=False) and entry.name not in skip
                          and not entry.name.startswith(".") and not BUILD.match(entry.name)):
                        todo.append((entry.path, level + 1))
        except OSError:
            pass
    return sorted(set(found))


def worktrees(repo):
    trees, tree = [], {}
    for line in (git(repo, "worktree", "list", "--porcelain") or "").splitlines() + [""]:
        if not line:
            if tree:
                trees.append(tree)
            tree = {}
        else:
            key, _, value = line.partition(" ")
            tree[key] = value or True
    return trees


def pull_requests(repo):
    """(open names, {name: merged tips}, names closed without merge, may push), or None when unknown."""
    if not shutil.which("gh"):
        return None
    code, out, _ = run(["gh", "repo", "view", "--json", "viewerPermission,isArchived"], repo, 20)
    if code:
        return None
    rights = json.loads(out)
    push = rights["viewerPermission"] in ("ADMIN", "MAINTAIN", "WRITE") and not rights["isArchived"]
    code, out, _ = run(["gh", "pr", "list", "--state", "all", "--limit", "500", "--json",
                        "headRefName,headRefOid,state"], repo, 40)
    if code:
        return None
    opened, merged, closed = set(), {}, set()
    for pr in json.loads(out):
        name = pr["headRefName"]
        if pr["state"] == "OPEN":
            opened.add(name)
        elif pr["state"] == "MERGED":
            merged.setdefault(name, set()).add(pr["headRefOid"])
        else:
            closed.add(name)
    return opened, merged, closed, push


class Project:
    def __init__(self, repo, args, busy):
        self.repo, self.args, self.busy = repo, args, busy
        self.items, self.notes = [], []
        self.limit = args.days * DAY

    def add(self, level, kind, name, why, do, weight=0):
        self.items.append(dict(level=level, repo=self.repo, kind=kind, name=name, why=why, size=weight, do=do))

    def scan(self):
        repo = self.repo
        remote = "origin" if "origin" in (git(repo, "remote") or "").split() else None
        online = bool(remote) and not self.args.offline
        if online and run(["git", "fetch", "--prune", "--quiet", "--no-tags", remote], repo, 60)[0]:
            online = False
            self.notes.append("remote not reachable")
        prs = pull_requests(repo) if online else None
        opened, pr_merged, pr_closed, may_push = prs or (set(), {}, set(), True)

        refs = []
        form = "%(refname)%09%(objectname)%09%(committerdate:unix)"
        for line in (git(repo, "for-each-ref", f"--format={form}", "refs/heads", "refs/remotes") or "").splitlines():
            ref, tip, date = line.split("\t")
            if not ref.endswith("/HEAD"):
                refs.append((ref, tip, int(date or 0)))
        names = {ref for ref, _, _ in refs}
        head = git(repo, "symbolic-ref", "-q", f"refs/remotes/{remote}/HEAD") if remote else None
        main = head.split("/", 3)[3] if head else None
        bases = [r for b in dict.fromkeys(filter(None, (main, *BASES)))
                 for r in (f"refs/remotes/{remote}/{b}", f"refs/heads/{b}") if r in names]
        contained, trunk = {}, set()
        for base in bases:
            for ref in (git(repo, "for-each-ref", "--format=%(refname)", f"--merged={base}") or "").splitlines():
                contained.setdefault(ref, []).append(base)
            trunk.update((git(repo, "rev-list", "--first-parent", base) or "").split())

        def state(ref, tip, name, bases):
            """merged: its work is in a base. empty: it never had work. open: it has work of its own."""
            if tip in pr_merged.get(name, ()):
                return "merged", "pull request merged"
            held_by = [b for b in contained.get(ref, ()) if b in bases]
            if held_by:
                where = held_by[0].split("/", 2)[2]
                return ("empty", f"no commit of its own on {where}") if tip in trunk else ("merged", f"merged in {where}")
            for base in bases:
                tree = git(repo, "merge-tree", "--write-tree", base, tip, wait=20)  # finds a squash merge
                if tree and tree == git(repo, "rev-parse", f"{base}^{{tree}}"):
                    return "merged", f"same content in {base.split('/', 2)[2]}"
            return "open", ""

        trees = worktrees(repo)
        held = {t["branch"]: t for t in trees if t.get("branch")}
        kept = set()
        for ref, tip, date in refs:
            if not ref.startswith("refs/heads/"):
                continue
            name, tree = ref[11:], held.get(ref)
            if PROTECTED.match(name) or name == main:
                continue
            if tree is trees[0] or name in opened:
                kept.add(name)
                continue
            log = os.path.join(repo, ".git", "logs", "refs", "heads", *name.split("/"))
            idle = NOW - max(date if not os.path.exists(log) else 0, mtime(log))
            kind, why = state(ref, tip, name, bases)
            if tree and not os.path.isdir(tree["worktree"]):
                tree = None  # only the record is left: apply prunes it, then the branch is free
            block = self.tree_state(tree) if tree else None
            if tree:
                idle = min(idle, tree["idle"])
            if block:
                kept.add(name)
                self.notes.append(f"kept {name}: {block}")
                continue
            if idle < (DAY if kind == "merged" and tree else 0 if kind == "merged" else self.limit):
                kept.add(name)
                continue
            level = "safe"
            if kind == "open":
                alone = int(git(repo, "rev-list", "--count", tip, "--not", "--remotes", *bases) or 1)
                why = f"idle {idle / DAY:.0f} d, "
                why += f"{alone} commits ONLY HERE" if alone else "complete copy on the remote" + ("" if online else ", NOT CHECKED now")
                level = "safe" if online and not alone else "ask"
            if tree:
                level, why = self.with_secrets(tree, trees[0], level, why)
                self.add(level, "worktree", name, why, dict(act="worktree", path=tree["worktree"], tip=tip, branch=name),
                         size(tree["worktree"]))
            else:
                self.add(level, "local branch", name, why, dict(act="branch", branch=name, tip=tip))

        for tree in trees[1:]:
            path = tree["worktree"]
            if tree.get("prunable") or not os.path.isdir(path):
                self.add("safe", "worktree record", path, "its folder is gone", dict(act="prune"))
            elif not tree.get("branch"):
                block = self.tree_state(tree)
                if block or tree["idle"] < self.limit:
                    if block:
                        self.notes.append(f"kept {path}: {block}")
                    continue
                saved = git(repo, "for-each-ref", "--count=1", f"--contains={tree['HEAD']}", "refs/heads", "refs/remotes")
                level, why = self.with_secrets(tree, trees[0], "safe" if saved else "ask", f"no branch, idle {tree['idle'] / DAY:.0f} d"
                                               + ("" if saved else ", commits ONLY HERE"))
                self.add(level, "worktree", path, why,
                         dict(act="worktree", path=path, tip=tree["HEAD"], branch=None), size(path))

        prefix = f"refs/remotes/{remote}/"
        pushed = [b for b in bases if b.startswith(prefix)]  # a merge that is only on this machine proves nothing for the server
        for ref, tip, date in refs if online and may_push else ():
            name = ref[len(prefix):]
            if not ref.startswith(prefix) or PROTECTED.match(name) or name == main or name in opened | kept:
                continue
            kind, why = state(ref, tip, name, pushed)
            idle = (NOW - date) / DAY
            if kind == "open":
                if idle < self.args.remote_days and name not in pr_closed:
                    continue
                alone = git(repo, "rev-list", "--count", tip, "--not", *pushed)
                why = f"idle {idle:.0f} d, {alone} commit(s) not merged"
                why += ", pull request closed" if name in pr_closed else ""
            sure = kind == "merged" and prs is not None
            if kind == "merged" and not sure:
                why += ", pull requests not checked"
            self.add("safe" if sure else "ask", "remote branch", name, why, dict(act="remote", branch=name, tip=tip))

        active = max(mtime(os.path.join(repo, ".git", f)) for f in ("index", "HEAD", os.path.join("logs", "HEAD")))
        going = {i["do"].get("path") for i in self.items}
        for tree in trees:
            if tree["worktree"] not in going and os.path.isdir(tree["worktree"]) and not tree.get("bare"):
                self.ignored(tree["worktree"], trees, NOW - active)
        return self

    def tree_state(self, tree):
        """Why this worktree must stay, or None. Also fills its idle time."""
        path = tree["worktree"]
        tree["idle"] = 0
        if not os.path.isdir(path):
            tree["idle"] = NOW
            return None
        own = git(path, "rev-parse", "--absolute-git-dir") or path
        tree["idle"] = NOW - max(mtime(path), *(mtime(os.path.join(own, *f)) for f in (("index",), ("HEAD",), ("logs", "HEAD"))))
        if is_busy(path, self.busy):
            return "a process runs in its worktree"
        dirty = git(path, "status", "--porcelain", "--untracked-files=normal")
        if dirty is None or dirty:
            return f"worktree with {len((dirty or '?').splitlines())} file(s) not committed, idle {tree['idle'] / DAY:.0f} d"
        if tree.get("locked") and tree["idle"] < self.limit:
            return "worktree locked"
        return None

    @staticmethod
    def with_secrets(tree, main, level, why):
        """git deletes the ignored files of a worktree without a word: its own keys or databases need an answer."""
        path, found = tree["worktree"], []
        for rel in filter(None, (git(path, "ls-files", "-o", "-i", "--exclude-standard", "--directory", "-z") or "").split("\0")):
            one, other = os.path.join(path, rel), os.path.join(main["worktree"], rel)
            if SECRET.search(rel.rstrip("/").rsplit("/", 1)[-1]) and not (
                    os.path.isfile(one) and os.path.isfile(other) and filecmp.cmp(one, other, shallow=False)):
                found.append(rel)
        return ("ask", f"{why}, holds {', '.join(found[:3])}: NO EQUAL COPY in the main folder") if found else (level, why)

    def ignored(self, top, trees, idle_repo):
        """Files that git ignores: build output, dependencies, logs, work files."""
        out = git(top, "ls-files", "-o", "-i", "--exclude-standard", "--directory", "-z", wait=60) or ""
        old, nested = [], [real(t["worktree"]) for t in trees if t["worktree"] != top]
        for rel in filter(None, out.split("\0")):
            path, name = os.path.join(top, *rel.rstrip("/").split("/")), rel.rstrip("/").rsplit("/", 1)[-1]
            if SECRET.search(name) or os.path.islink(path) or is_busy(path, self.busy):
                continue
            if is_busy(path, nested) or os.path.exists(os.path.join(path, ".git")):
                continue
            shown, do = os.path.relpath(path, self.repo), dict(act="path", path=path, seen=mtime(path))
            if LOGS.search(name):
                weight, newest = weigh(path)
                if NOW - newest > self.limit:
                    old.append((path, weight))
                elif os.path.isdir(path):
                    old_part = sum(used(i) for _, i in walk(path) if NOW - i.st_mtime > self.limit)
                    if old_part:
                        self.add("safe", "old logs", shown, f"files older than {self.args.days} d",
                                 dict(act="old-files", path=path, days=self.args.days), old_part)
                continue
            floor = self.args.min_mb * 1e6
            # Decide before the measure: a measure of a large folder is slow.
            if BUILD.match(name):
                idle, weight = min(idle_repo, NOW - mtime(path)), size(path)
                if idle > self.limit and weight > floor:
                    self.add("safe", "build output", shown, f"project idle {idle / DAY:.0f} d, a build makes it again", do, weight)
                elif weight > 5e9:
                    self.add("ask", "build output", shown, "project in use, a full build makes it again", do, weight)
            elif DEPS.match(name):
                if idle_repo > self.args.deps_days * DAY:
                    weight = size(path)
                    lock = any(os.path.exists(os.path.join(d, f)) for d in (os.path.dirname(path), top) for f in LOCKS)
                    if weight > floor:
                        self.add("safe" if lock else "ask", "dependencies", shown,
                                 f"project idle {idle_repo / DAY:.0f} d, " + ("an install brings them back" if lock else "no lock file"), do, weight)
            else:
                weight, idle, copy = probe(path, self.limit, self.args.budget)
                if idle and weight > (floor if WORK.match(name) else 200e6):
                    self.add("ask", "work files", shown, f"ignored by git, idle more than {self.args.days} d" + (", HOLDS A GIT COPY" if copy else ""), do, weight)
        if old:
            self.add("safe", "old logs", f"{len(old)} in {os.path.relpath(top, self.repo)}", f"older than {self.args.days} d",
                     dict(act="paths", paths=[[p, mtime(p)] for p, _ in old]), sum(w for _, w in old))


# --------------------------------------------------------------------- machine

def machine(args, busy, pool, cores):
    items, floor = [], args.min_mb * 1e6

    def add(level, kind, name, why, do, weight):
        if weight >= floor:
            items.append(dict(level=level, repo="machine", kind=kind, name=name, why=why, size=int(weight), do=do))

    def group(level, kind, name, why, rows):
        rows = sorted(rows, key=lambda r: -r[1])
        if rows:
            top = ", ".join(os.path.basename(p) for p, _ in rows[:4])
            add(level, kind, f"{len(rows)} {name} ({top}…)", why, dict(act="paths", paths=[[p, mtime(p)] for p, _ in rows]),
                sum(w for _, w in rows))

    # Temporary files
    places = args.temp or (tempfile.gettempdir(), "/tmp", os.environ.get("TMPDIR") or "")
    temps = {os.path.realpath(p) for p in places if p and os.path.isdir(p)}
    caches, todo = [], []
    for temp in temps:
        for entry in os.scandir(temp):
            try:
                info = entry.stat(follow_symlinks=False)
            except OSError:
                continue
            if (TEMP_SYSTEM.match(entry.name) or entry.path in temps or not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode))
                    or hasattr(os, "getuid") and info.st_uid != os.getuid()):
                continue
            if TEMP_CACHE.match(entry.name) and entry.is_dir():
                caches.append(entry.path)
            elif re.match(r"^claude(-\d+)?$", entry.name) and entry.is_dir():
                # <temp>/claude-<uid>/<project>/<session>: each session is one entry
                for project in filter(os.path.isdir, map(str, Path(entry.path).iterdir())):
                    todo += [("session", str(p)) for p in Path(project).iterdir()]
            else:
                todo.append(("tool" if TEMP_TOOL.match(entry.name) else "other", entry.path))
    measured = [cores.submit(old_part, p, args.temp_days, args.budget) for p in caches]
    rows = {"tool": [], "session": [], "other": [], "copy": []}
    limits = [(args.temp_days if sort == "tool" else args.days) * DAY for sort, _ in todo]
    for (sort, path), (weight, idle, copy) in zip(todo, cores.map(probe, [p for _, p in todo], limits, [args.budget] * len(todo), chunksize=50)):
        if idle and not is_busy(path, busy):
            rows["copy" if copy else sort].append((path, weight))
    for path, job in zip(caches, measured):
        weight, everything, complete = job.result()
        add("safe", "temporary cache", path, f"files older than {args.temp_days} d, the tool makes them again"
            + ("" if complete else ", AT LEAST this size"), dict(act="old-files", path=path, days=args.temp_days), weight)
        if everything - weight > 2e9 or not complete:
            add("ask", "temporary cache", path, "the recent part too, except the last hour. The next builds or tests are slower once"
                + ("" if complete else ". MUCH LARGER than this size"), dict(act="old-files", path=path, days=1 / 24), everything)
    group("safe", "temporary files", "leftovers of tools", f"idle more than {args.temp_days} d", rows["tool"])
    group("safe", "AI session files", "session folders in the temporary folder", f"idle more than {args.days} d", rows["session"])
    group("ask", "temporary files", "folders that HOLD A GIT COPY", f"idle more than {args.temp_days} d", rows["copy"])
    group("ask", "temporary files", "entries of unknown origin", f"idle more than {args.days} d", rows["other"])

    # AI tools. True: made again or useless after the session. False: the user may want to read it again.
    env = os.environ.get
    claude, codex = env("CLAUDE_CONFIG_DIR") or f"{HOME}/.claude", env("CODEX_HOME") or f"{HOME}/.codex"
    for tool, base, folders in (
        ("Claude", claude, {"debug": True, "shell-snapshots": True, "image-cache": True, "paste-cache": True,
                            "file-history": False, "projects": False}),
        ("Codex", codex, {"log": True, "shell_snapshots": True, "sessions": False, "archived_sessions": False}),
        ("Gemini", f"{HOME}/.gemini", {"tmp": False, "antigravity/browser_recordings": False, "antigravity/scratch": False}),
        ("Copilot", f"{HOME}/.copilot", {"logs": True, "session-state": False}),
        ("OpenCode", f"{HOME}/.local/share/opencode", {"log": True, "snapshot": False}),
    ):
        for folder, free in folders.items():
            path = os.path.join(base, *folder.split("/"))
            if os.path.isdir(path):
                keep = ["memory"]  # what the user asked the AI to remember is not waste
                weight = old_part(path, args.days, args.budget, keep)[0]
                add("safe" if free else "ask", "AI tool", path,
                    f"{tool}: files older than {args.days} d" + ("" if free else ", old conversations or undo data"),
                    dict(act="old-files", path=path, days=args.days, keep=keep), weight)
    # Caches. They come back by themselves, but a download costs time: the user decides.
    local = env("LOCALAPPDATA") or ""
    places = [str(p) for d in (f"{HOME}/Library/Caches", env("XDG_CACHE_HOME") or f"{HOME}/.cache")
              if os.path.isdir(d) for p in Path(d).iterdir() if not p.is_symlink()]
    places += [f"{HOME}/{p}" for p in (".npm/_cacache", ".gradle/caches", ".cargo/registry", "go/pkg/mod", ".nuget/packages",
                                       "Library/Developer/Xcode/DerivedData", "Library/Developer/Xcode/iOS DeviceSupport", ".expo", ".bun/install/cache")]
    places += [os.path.join(local, p) for p in ("npm-cache", "pip/Cache", "Yarn/Cache", "ms-playwright", "NuGet/v3-cache")] if local else []
    places = [os.path.realpath(p) for p in dict.fromkeys(places) if os.path.isdir(p)]
    for path, weight in zip(places, pool.map(size, places)):
        if weight >= 500e6:
            busy_now = " - A PROCESS USES IT NOW" if is_busy(path, busy) else ""
            busy_now += " - HOLDS A GIT COPY" if holds_git(path) else ""
            add("ask", "cache", path, f"last change {(NOW - mtime(path)) / DAY:.0f} d ago{busy_now}",
                dict(act="path", path=path, seen=mtime(path)), weight)

    # Hidden folders of tools: indexes, databases, models and records that grow in silence.
    hidden = [e.path for e in os.scandir(HOME) if e.name.startswith(".") and e.is_dir(follow_symlinks=False) and e.name not in (".Trash", ".ssh", ".gnupg")]
    for found in cores.map(big_files, hidden, [1e9] * len(hidden), [set(places)] * len(hidden)):
        for path, weight in found:
            add("ask", "large file", path, f"last change {(NOW - mtime(path)) / DAY:.0f} d ago, find its owner first",
                dict(act="path", path=path, seen=mtime(path)), weight)

    # Tools that clean their own store better than a deletion does.
    if shutil.which("pnpm"):
        items.append(tool_item("safe", "pnpm", "packages that no project uses"))
    if shutil.which("uv"):
        items.append(tool_item("safe", "uv", "unused cache entries"))
    if shutil.which("xcrun") and "(" in run(["xcrun", "simctl", "list", "devices", "unavailable"], wait=20)[1]:
        items.append(tool_item("safe", "simulators", "simulators whose system is gone"))
    if shutil.which("docker"):
        code, out, _ = run(["docker", "system", "df", "--format", "{{.Type}} {{.Reclaimable}}"], wait=15)
        if code == 0:
            items.append(tool_item("ask", "docker", "stopped containers, unused networks, untagged images, build cache. Reclaimable: "
                                   + "; ".join(out.splitlines())))
    return items


TOOLS = {"pnpm": ["pnpm", "store", "prune"], "uv": ["uv", "cache", "prune"],
         "simulators": ["xcrun", "simctl", "delete", "unavailable"], "docker": ["docker", "system", "prune", "-f"]}


def tool_item(level, key, why):
    return dict(level=level, repo="machine", kind="tool command", name=" ".join(TOOLS[key]), why=why, size=0, do=dict(act="tool", key=key))


# ------------------------------------------------------------------------ scan

def scan(args):
    busy = busy_folders()
    roots = args.paths or ([HOME] if args.all else ["."])
    if args.all or args.paths:
        repos = find_projects(roots)
    else:
        common = git(".", "rev-parse", "--path-format=absolute", "--git-common-dir")
        repos = [os.path.dirname(common)] if common else []
    repos = [r for r in repos if not any(inside(r, e) for e in args.exclude)]
    items, notes = [], []
    with ThreadPoolExecutor(WORKERS) as pool, ThreadPoolExecutor(WORKERS) as other, \
            ProcessPoolExecutor(WORKERS) as cores:
        side = other.submit(machine, args, busy, pool, cores) if args.all else None

        def one(repo):
            try:
                return Project(repo, args, busy).scan()
            except Exception as error:  # one broken project must not stop the others
                failed = Project(repo, args, busy)
                failed.notes.append(f"not scanned: {type(error).__name__} {error}")
                return failed
        for project in other.map(one, repos):
            items += project.items
            notes += [(project.repo, n) for n in project.notes]
        items += side.result() if side else []
    items = [i for i in items if not any(inside(i["do"].get("path") or i["repo"], e) for e in args.exclude if i["repo"] != "machine" or i["do"].get("path"))]
    items.sort(key=lambda i: (i["level"] != "safe", i["repo"] == "machine", i["repo"], i["kind"], i["why"], -i["size"]))
    for number, item in enumerate(items, 1):
        item["id"] = number
    if args.plan:
        plan = args.plan
        handle = os.open(plan, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    else:
        handle, plan = tempfile.mkstemp(prefix="tmp-cleanup-", suffix=".json")
    with os.fdopen(handle, "w", encoding="utf-8") as file:
        json.dump(items, file)

    def short(path):
        return "~" + path[len(HOME):] if path.startswith(HOME) else path
    free = shutil.disk_usage(HOME).free
    print(f"# plan: {plan}\n# {len(repos)} project(s), {human(free)} free, {time.time() - NOW:.0f} s")
    for level, title in (("safe", "SAFE: no work is lost"), ("ask", "ASK: the user decides")):
        part = [i for i in items if i["level"] == level]
        print(f"\n## {title} - {len(part)} entries, {human(sum(i['size'] for i in part))}")
        groups = {}
        for i in part:
            groups.setdefault((i["repo"], i["kind"]) if level == "safe" or "branch" in i["kind"] else (i["repo"], i["kind"], i["id"]), []).append(i)
        last = None
        for (repo, kind, *_), rows in groups.items():
            if repo != last:
                print(f"{short(repo)}")
                last = repo
            ids = f"{rows[0]['id']}-{rows[-1]['id']}" if len(rows) > 1 else str(rows[0]["id"])
            weight = sum(r["size"] for r in rows)
            weight = f" {human(weight)}" if weight else ""
            if len(rows) == 1:
                print(f"  {ids} {kind}{weight}: {short(rows[0]['name'])} ({rows[0]['why']})")
            else:
                if level == "ask":
                    shown = "; ".join(f"{r['id']} {r['name']} ({r['why']})" for r in rows)
                else:
                    shown = ", ".join(short(r["name"]) for r in rows[:6]) + (f", +{len(rows) - 6}" if len(rows) > 6 else "")
                print(f"  {ids} {kind} x{len(rows)}{weight}: {shown}")
    if notes:
        print("\n## KEPT, to know")
        for repo, note in notes[:25]:
            print(f"  {short(repo)}: {note[:170]}")
        if len(notes) > 25:
            print(f"  +{len(notes) - 25} more")


# ----------------------------------------------------------------------- apply

def delete(path):
    """Delete a file or a folder. Links are removed, not followed."""
    if (len(Path(real(path)).parts) < 3 or inside(HOME, path) or inside(os.getcwd(), path)
            or os.path.isdir(os.path.join(path, ".git"))):
        raise RuntimeError("refused: this folder is not waste")
    if os.path.islink(path) or not os.path.isdir(path):
        os.unlink(path)
        return

    def force(action, name, _):
        try:
            os.chmod(os.path.dirname(name), stat.S_IRWXU)
            os.chmod(name, stat.S_IRWXU)
            action(name)
        except OSError:
            pass
    shutil.rmtree(path, **({"onexc": force} if sys.version_info >= (3, 12) else {"onerror": force}))
    if os.path.exists(path):
        raise RuntimeError("some files are in use or not yours")


def delete_seen(path, seen, busy):
    if not os.path.lexists(path):
        return
    if abs(mtime(path) - seen) > 1 or is_busy(path, busy):
        raise RuntimeError("changed or in use since the scan")
    delete(path)


def do_item(item, busy):
    do, repo = item["do"], item["repo"]
    act = do["act"]
    if act == "path":
        delete_seen(do["path"], do["seen"], busy)
    elif act == "paths":
        failed = 0
        for path, seen in do["paths"]:
            try:
                delete_seen(path, seen, busy)
            except (OSError, RuntimeError):
                failed += 1
        if failed:
            raise RuntimeError(f"{failed} of {len(do['paths'])} stay: changed, in use or not yours")
    elif act == "old-files":
        limit, keep = time.time() - do["days"] * DAY, set(do.get("keep", ()))
        for path, info in list(walk(do["path"])):
            if info.st_mtime < limit and not keep & set(Path(path).parts):
                try:
                    os.unlink(path)
                except OSError:
                    pass
        for folder, _, _ in os.walk(do["path"], topdown=False):
            if folder != do["path"] and mtime(folder) and not keep & set(Path(folder).parts):
                try:
                    os.rmdir(folder)  # only an empty folder goes
                except OSError:
                    pass
    elif act == "tool":
        code, _, error = run(TOOLS[do["key"]], wait=900)
        if code:
            raise RuntimeError(error.strip()[-200:])
    elif act == "prune":
        git(repo, "worktree", "prune")
    elif act == "worktree":
        path = do["path"]
        if git(path, "rev-parse", "HEAD") != do["tip"] or git(path, "status", "--porcelain", "--untracked-files=normal") != "" or is_busy(path, busy):
            raise RuntimeError("changed or in use since the scan")
        run(["git", "worktree", "unlock", path], repo)
        code, _, error = run(["git", "worktree", "remove", path], repo, 600)
        if code:
            raise RuntimeError(error.strip()[-200:])
        if do["branch"]:
            drop_branch(repo, do)
    elif act == "branch":
        drop_branch(repo, do)


def drop_branch(repo, do):
    if git(repo, "rev-parse", f"refs/heads/{do['branch']}") != do["tip"]:
        raise RuntimeError("the branch moved since the scan")
    git(repo, "worktree", "prune")
    code, _, error = run(["git", "branch", "-D", "--", do["branch"]], repo)
    if code:
        raise RuntimeError(error.strip()[-200:])


def drop_remote(repo, rows):
    """One push for all the branches. A branch that moved since the scan is refused by the server."""
    def push(part):
        lease = [f"--force-with-lease=refs/heads/{i['do']['branch']}:{i['do']['tip']}" for i in part]
        # --no-verify: a deletion sends no code, thus the test hooks have nothing to check
        return run(["git", "push", "--no-verify", "--quiet", *lease, "origin", *(f":refs/heads/{i['do']['branch']}" for i in part)], repo, 120)
    if push(rows)[0] == 0:
        return []
    return [(i, error.strip()[-200:]) for i in rows for code, _, error in [push([i])] if code]


def apply(args):
    with open(args.plan, encoding="utf-8") as file:
        items = json.load(file)
    chosen = {i["id"] for i in items if args.safe and i["level"] == "safe"}

    def numbers(text):
        for part in filter(None, (text or "").split(",")):
            first, _, last = part.partition("-")
            yield from range(int(first), int(last or first) + 1)
    chosen |= set(numbers(args.ids))
    chosen -= set(numbers(args.skip))
    items = [i for i in items if i["id"] in chosen]
    busy, before = busy_folders(), shutil.disk_usage(HOME).free
    done, failed, remote = [], [], {}

    def attempt(rows):
        good, bad = [], []
        for item in rows:
            try:
                do_item(item, busy)
                good.append(item)
            except (OSError, RuntimeError) as error:
                bad.append((item, str(error)))
        return good, bad
    lanes = {}
    for item in items:
        if item["do"]["act"] == "remote":
            remote.setdefault(item["repo"], []).append(item)
        else:  # git locks a project: one lane for each project. Folders of the machine are independent.
            lanes.setdefault(item["repo"] if item["repo"] != "machine" else item["id"], []).append(item)
    with ThreadPoolExecutor(min(4, WORKERS)) as pool:
        for good, bad in pool.map(attempt, lanes.values()):
            done += good
            failed += bad
        for rows, bad in zip(remote.values(), pool.map(lambda r: drop_remote(*r), remote.items())):
            failed += bad
            done += [i for i in rows if i["id"] not in {b["id"] for b, _ in bad}]
    count = {}
    for item in done:
        count[item["kind"]] = count.get(item["kind"], 0) + 1
    print("deleted: " + (", ".join(f"{n} {k}" for k, n in sorted(count.items())) or "nothing"))
    after = shutil.disk_usage(HOME).free
    print(f"disk: {human(before)} free -> {human(after)} free")
    for item, why in failed:
        print(f"NOT deleted {item['id']} {item['kind']} {item['name'][:90]}: {why}")
    lost = [i for i in done if i["do"].get("branch")]
    if lost:
        print("to bring a branch back (git branch <name> <commit>): "
              + ", ".join(f"{i['do']['branch']} {i['do']['tip'][:10]}" for i in lost[:40]) + (f", +{len(lost) - 40} in the plan" if len(lost) > 40 else ""))
    return 1 if failed else 0


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("scan")
    p.add_argument("paths", nargs="*")
    p.add_argument("--all", action="store_true", help="all projects and the machine")
    p.add_argument("--offline", action="store_true", help="do not contact the remotes")
    p.add_argument("--days", type=float, default=7, help="idle time of branches, worktrees, logs, build output (7)")
    p.add_argument("--temp-days", type=float, default=2, help="idle time of temporary files (2)")
    p.add_argument("--deps-days", type=float, default=30, help="idle time of a project before its dependencies go (30)")
    p.add_argument("--remote-days", type=float, default=30, help="idle time of a remote branch that is not merged (30)")
    p.add_argument("--min-mb", type=float, default=20, help="smaller folders are not listed (20)")
    p.add_argument("--budget", type=float, default=20, help="most seconds to measure one temporary folder (20)")
    p.add_argument("--temp", action="append", metavar="PATH", help="temporary folders to look at, in place of those of the system")
    p.add_argument("--exclude", action="append", default=[], metavar="PATH")
    p.add_argument("--plan", help="where to write the plan")
    p = sub.add_parser("apply")
    p.add_argument("plan")
    p.add_argument("--safe", action="store_true")
    p.add_argument("--ids")
    p.add_argument("--skip")
    args = parser.parse_args()
    if hasattr(os, "nice"):
        os.nice(10)  # the work of the user comes first
    return scan(args) if args.command == "scan" else apply(args)


if __name__ == "__main__":
    sys.exit(main())
