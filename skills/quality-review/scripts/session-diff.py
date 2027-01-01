#!/usr/bin/env python3
"""session-diff: write the diff one quality-review round reads.

  session-diff.py --out FILE [--base REF] [--max-commits N] [PATH...]
      The session's changes: commits since the base, uncommitted edits and
      untracked files, as one diff under a header saying where the code lives.
  session-diff.py --mark FILE
      Record the working tree as it stands (taken before a round's cures).
  session-diff.py --since MARK --out FILE [PATH...]
      Only what changed since that mark: the cures the next round reads.

  Lock files, minified code, source maps and files marked generated or vendored are left
  out of the diff and listed by name; --all-files keeps them.

Exit status: 0 written, 3 nothing to review, 2 refused (the message says why).
Nothing is written in the repository: some agents forbid it. --mark and --since keep
their git objects in the folder <mark>.git, next to the mark.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys

INTEGRATION = ("develop", "dev", "main", "master", "trunk")
MAX_COMMITS = 60
MAX_ASKED = 80
MAX_UNTRACKED_BYTES = 512 * 1024
GENERATED_NAMES = {
    "package-lock.json", "npm-shrinkwrap.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb",
    "deno.lock", "cargo.lock", "poetry.lock", "pdm.lock", "uv.lock", "pipfile.lock", "composer.lock",
    "gemfile.lock", "go.sum", "pubspec.lock", "podfile.lock", "package.resolved", "mix.lock",
    "gradle.lockfile", "packages.lock.json", "flake.lock",
}
GENERATED_ENDS = re.compile(r"(\.min\.(js|mjs|css)|\.(js|mjs|cjs|css)\.map|\.pb\.go|_pb2(_grpc)?\.pyi?|\.g\.dart|\.designer\.cs)$")
GENERATED_PART = re.compile(r"\.(generated|gen)\.[^.]+$")
HUNK = re.compile(rb"@@ -\d+(?:,(\d+))? \+\d+(?:,(\d+))? @@")

# The settings of the user can change the format of a diff. The scripts that read it need `a/` and `b/`.
GIT = ["git", *(word for setting in ("core.quotePath=false", "diff.noprefix=false", "diff.mnemonicPrefix=false", "diff.srcPrefix=a/", "diff.dstPrefix=b/")
                for word in ("-c", setting))]

TOP = ""
ALL_FILES = False


def fail(message, status=2):
    print("session-diff: " + message, file=sys.stderr)
    sys.exit(status)


def out(args, ok=(0,), cwd=None):
    plain = ["diff", "--no-ext-diff", "--no-color", *args[1:]] if args[0] == "diff" else args
    done = subprocess.run([*GIT, *plain], cwd=cwd or TOP or None, capture_output=True)
    if done.returncode not in ok:
        fail("git %s: %s" % (" ".join(args), done.stderr.decode(errors="replace").strip()))
    return done.stdout


def text(args, ok=(0,), cwd=None):
    return os.fsdecode(out(args, ok, cwd)).strip()


def found(ref):
    return bool(text(["rev-parse", "-q", "--verify", ref + "^{commit}"], ok=(0, 1, 128)))


def scoped(paths):
    """The caller's paths, as git reads them from the repository's top."""
    here = os.path.realpath(os.getcwd())
    return [os.path.relpath(os.path.realpath(os.path.join(here, p)), TOP) for p in paths]


def untracked(paths):
    raw = out(["ls-files", "--others", "--exclude-standard", "-z", "--", *(paths or ["."])])
    return [os.fsdecode(p) for p in raw.split(b"\0") if p]


def generated(paths):
    """Those of `paths` a tool wrote, so that no reviewer spends time on them."""
    if ALL_FILES or not paths:
        return set()
    found_here = {p for p in paths for name in [os.path.basename(p).lower()]
                  if name in GENERATED_NAMES or GENERATED_ENDS.search(name) or GENERATED_PART.search(name)}
    asked = subprocess.run(
        ["git", "check-attr", "-z", "--stdin", "linguist-generated", "linguist-vendored"],
        cwd=TOP, capture_output=True, input=b"\0".join(os.fsencode(p) for p in paths) + b"\0")
    fields = asked.stdout.split(b"\0")
    for path, _, value in zip(fields[::3], fields[1::3], fields[2::3]):
        if value in (b"set", b"true"):
            found_here.add(os.fsdecode(path))
    return found_here


def tracked_diff(base, spec):
    """The diff of the tracked files since `base`, and the generated files left out of it."""
    names = [os.fsdecode(p) for p in out(["diff", "--name-only", "--no-renames", "-z", base, "--", *spec]).split(b"\0") if p]
    skipped = generated(names)
    if names and len(skipped) == len(names):
        return b"", skipped
    outside = [":(exclude,literal)" + path for path in sorted(skipped)]
    return out(["diff", "-M", base, "--", *spec, *outside]), skipped


def readable(path):
    """A plain file small enough to be read whole by a reviewer."""
    full = os.path.join(TOP, path)
    return os.path.isfile(full) and not os.path.islink(full) and os.path.getsize(full) <= MAX_UNTRACKED_BYTES


def as_new(path):
    """An untracked file, as the diff that adds it."""
    return out(["diff", "--no-index", "--", "/dev/null", path], ok=(0, 1))


def session_base(asked, limit):
    """The commit the session's changes are read from, where it comes from, and a warning when it is a guess."""
    head = text(["rev-parse", "HEAD"])
    warning = None
    if asked:
        if not found(asked):
            fail("no commit is named %r" % asked)
        base = text(["merge-base", asked, "HEAD"], ok=(0, 1)) or fail("%r shares no history with HEAD" % asked)
        origin = "--base " + asked
    else:
        branch = text(["symbolic-ref", "-q", "--short", "HEAD"], ok=(0, 1))
        default = text(["symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD"], ok=(0, 1))
        forks = []
        if branch and branch not in INTEGRATION:
            for name in (*INTEGRATION, *("origin/" + known for known in INTEGRATION), default):
                fork = name and found(name) and text(["merge-base", name, "HEAD"], ok=(0, 1))
                if fork:
                    forks.append((int(text(["rev-list", "--count", fork + "..HEAD"])), fork, name))
        if forks:
            _, base, name = min(forks)
            origin = "fork from " + name
        else:
            base, origin = head, "HEAD"
            warning = (
                "on %s the commits of the session are not known: only uncommitted and untracked work "
                "is read. Name the commit the session started from with --base." % (branch or "a detached HEAD")
            )
    commits = int(text(["rev-list", "--count", base + "..HEAD"]))
    if commits > limit:
        fail(
            "%d commits since %s (%s): more than one session's work, the limit is %d. Name the commit "
            "the session started from with --base, or raise --max-commits." % (commits, base[:10], origin, limit)
        )
    return base, origin, commits, warning


def measure(diff):
    """Files, added and removed lines of a diff, per area (a path's first two folders)."""
    areas = {}
    area = None
    old = new = 0
    for line in diff.split(b"\n"):
        if old or new:
            if line.startswith(b"+"):
                new -= 1
                areas[area][1] += 1
            elif line.startswith(b"-"):
                old -= 1
                areas[area][2] += 1
            elif not line.startswith(b"\\"):
                old -= 1
                new -= 1
            continue
        if line.startswith(b"diff --git "):
            names = line[len(b"diff --git "):]
            half = len(names) // 2
            same = names[2:half] == names[half + 3:]  # "a/P b/P", where P may itself hold " b/"
            path = os.fsdecode(names[2:half] if same else names[2:].rsplit(b" b/", 1)[0])
            folders = path.split("/")[:-1]
            area = "/".join(folders[:2]) or "."
            areas.setdefault(area, [0, 0, 0])[0] += 1
            continue
        hunk = HUNK.match(line)
        if hunk and area:
            old = int(hunk.group(1) or 1)
            new = int(hunk.group(2) or 1)
    return areas


def counted(files):
    return "%d file%s" % (files, "" if files == 1 else "s")


def write(path, header, diff):
    with open(path, "wb") as file:
        file.write("".join("# %s\n" % line for line in header).encode())
        file.write(diff)
    areas = measure(diff)
    files, added, removed = (sum(area[i] for area in areas.values()) for i in range(3))
    print("wrote %s" % os.path.abspath(path))
    print("  %s, +%d -%d" % (counted(files), added, removed))
    for name, (count, plus, minus) in sorted(areas.items(), key=lambda item: -item[1][1] - item[1][2]):
        print("  %-40s %9s  +%d -%d" % (name, counted(count), plus, minus))


def header(what, base, left_out, skipped):
    lines = [
        "quality-review: " + what,
        "repository: " + TOP,
        "base: " + base,
        "Review ONLY the changes below. The code lives in the repository above: read its files for context.",
        "A change to any other file, whoever made it, is out of scope.",
    ]
    lines += ["not shown (too large, or not a plain file): " + path for path in left_out]
    lines += ["left out (generated): " + path for path in sorted(skipped)]
    return lines


def loose(paths, known=()):
    """The untracked files to show as additions, those left out, and the generated ones."""
    shown, left_out = [], []
    new = [path for path in untracked(paths) if path not in known]
    skipped = generated(new)
    for path in new:
        if path not in skipped:
            (shown if readable(path) else left_out).append(path)
    return shown, left_out, skipped


def tell_skipped(skipped):
    if skipped:
        names = sorted(skipped)
        more = " and %d more" % (len(names) - 8) if len(names) > 8 else ""
        print("left out, generated: " + ", ".join(names[:8]) + more)


def asked(base):
    """What the commits say that they do, so that each reviewer can compare it with the code."""
    lines = [line for line in text(["log", "--reverse", "--format=%B", base + "..HEAD"]).splitlines()
             if line.strip() and not re.match(r"[A-Z][A-Za-z-]+-[Bb]y: ", line)]
    more = ["asked: (%d more lines: read git log)" % (len(lines) - MAX_ASKED)] if len(lines) > MAX_ASKED else []
    return ["asked: " + line for line in lines[:MAX_ASKED]] + more


def session(args):
    paths = scoped(args.paths)
    base, origin, commits, warning = session_base(args.base, args.max_commits)
    tracked, skipped = tracked_diff(base, paths or ["."])
    shown, left_out, new_skipped = loose(paths)
    skipped |= new_skipped
    if not tracked and not shown and not left_out:
        tell_skipped(skipped)
        fail("nothing to review since %s (%s)" % (base[:10], origin), 3)
    what = "the session's changes, %s (%s) to the working tree: %d commits, uncommitted edits, %d untracked files" % (
        base[:10], origin, commits, len(shown))
    write(args.out, header(what, base, left_out, skipped) + asked(base), tracked + b"".join(as_new(path) for path in shown))
    tell_skipped(skipped)
    if warning:
        print("warning: " + warning)


def beside(mark):
    """Give git an index and an object store next to the mark. The repository is only read."""
    store = os.path.abspath(mark) + ".git"
    os.makedirs(os.path.join(store, "objects"), exist_ok=True)
    known = [os.path.abspath(os.path.join(TOP, text(["rev-parse", "--git-path", "objects"]))),
             os.environ.get("GIT_ALTERNATE_OBJECT_DIRECTORIES")]
    index = os.path.join(TOP, text(["rev-parse", "--git-path", "index"]))
    if os.path.exists(index):
        shutil.copyfile(index, os.path.join(store, "index"))
    os.environ.update({
        "GIT_INDEX_FILE": os.path.join(store, "index"), "GIT_OBJECT_DIRECTORY": os.path.join(store, "objects"),
        "GIT_ALTERNATE_OBJECT_DIRECTORIES": os.pathsep.join(path for path in known if path)})


def mark(args):
    beside(args.mark)
    out(["add", "-u", "--", ":/"])
    os.environ.update({"GIT_%s_%s" % (who, what): "session-diff" for who in ("AUTHOR", "COMMITTER") for what in ("NAME", "EMAIL")})
    snapshot = text(["-c", "commit.gpgSign=false", "commit-tree", text(["write-tree"]), "-p", "HEAD", "-m", "mark"])
    blobs = {path: text(["hash-object", "-w", "--", path]) if readable(path) else None for path in untracked([])}
    with open(args.mark, "w", encoding="utf-8") as file:
        json.dump({"snapshot": snapshot, "untracked": blobs}, file)
    print("marked %s (%d untracked files) in %s" % (snapshot[:10], len(blobs), os.path.abspath(args.mark)))


def retitled(diff, old, new, path):
    """A diff of two blobs, named after the file they are versions of."""
    head, cut, rest = diff.partition(b"\n@@")
    name = os.fsencode(path)
    head = head.replace(b"a/" + old.encode(), b"a/" + name).replace(b"b/" + new.encode(), b"b/" + name)
    return head + cut + rest


def since(args):
    beside(args.since)
    with open(args.since, encoding="utf-8") as file:
        saved = json.load(file)
    paths = scoped(args.paths)
    was_loose = saved["untracked"]
    # A file untracked at the mark is absent from its snapshot: it is compared blob to blob below.
    spec = [*(paths or ["."]), *(":(exclude,literal)" + path for path in was_loose)]
    first, skipped = tracked_diff(saved["snapshot"], spec)
    parts = [first]
    notes = []
    made = generated(list(was_loose))
    empty = os.path.join(os.path.abspath(args.since) + ".git", "empty")
    open(empty, "w").close()
    nothing = text(["hash-object", "-w", "--no-filters", "--", empty])
    for path, blob in was_loose.items():
        if paths and not any(path == scope or path.startswith(scope.rstrip("/") + "/") for scope in paths):
            continue
        if path in made:
            continue
        if not os.path.lexists(os.path.join(TOP, path)):
            notes.append("deleted since the mark: " + path)
            if blob:
                parts.append(retitled(out(["diff", blob, nothing]), blob, nothing, path))
        elif blob is None or not readable(path):
            notes.append("not compared (too large, or not a plain file): " + path)
        else:
            now = text(["hash-object", "-w", "--", path])
            if now != blob:
                parts.append(retitled(out(["diff", blob, now]), blob, now, path))
    shown, left_out, new_skipped = loose(paths, known=was_loose)
    skipped |= new_skipped
    diff = b"".join(parts) + b"".join(as_new(path) for path in shown)
    if not diff and not notes and not left_out:
        fail("nothing changed since the mark", 3)
    what = "only what changed since the mark %s (the cures of the last round)" % saved["snapshot"][:10]
    where = ["objects: " + os.environ["GIT_OBJECT_DIRECTORY"]]
    write(args.out, header(what, saved["snapshot"], left_out, skipped) + where + notes, diff)
    tell_skipped(skipped)


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    global TOP, ALL_FILES
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", help="the diff file to write")
    parser.add_argument("--base", help="the commit the session started from")
    parser.add_argument("--max-commits", type=int, default=MAX_COMMITS)
    parser.add_argument("--mark", metavar="FILE", help="record the working tree in FILE")
    parser.add_argument("--since", metavar="MARK", help="read only what changed since MARK")
    parser.add_argument("--all-files", action="store_true", help="keep generated files in the diff")
    parser.add_argument("paths", nargs="*")
    args = parser.parse_args()
    TOP = os.path.realpath(text(["rev-parse", "--show-toplevel"]))
    ALL_FILES = args.all_files
    if args.mark:
        mark(args)
    elif not args.out:
        parser.error("--out is needed")
    elif args.since:
        since(args)
    else:
        session(args)


if __name__ == "__main__":
    main()
