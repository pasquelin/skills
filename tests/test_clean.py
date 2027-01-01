"""Tests of cleanup on throwaway projects. Run: python3 -m unittest discover tests

Each test works in its own temporary folder. apply() checks this before each deletion.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = str(Path(__file__).resolve().parent.parent / "skills" / "cleanup" / "scripts" / "clean.py")
OLD = time.time() - 40 * 86400


def age(path, when=OLD):
    path = Path(path)
    for one in [*path.rglob("*"), path] if path.is_dir() else [path]:
        os.utime(one, (when, when))


class Clean(unittest.TestCase):
    def setUp(self):
        self.top = Path(os.path.realpath(tempfile.mkdtemp(prefix="cleantest")))
        self.home, self.temp, self.repo, self.server = (self.top / n for n in ("home", "temp", "home/été app", "server.git"))
        self.home.mkdir()
        self.temp.mkdir()
        self.env = {**os.environ, "HOME": str(self.home), "USERPROFILE": str(self.home), "TMPDIR": str(self.temp),
                    "TEMP": str(self.temp), "TMP": str(self.temp), "LOCALAPPDATA": str(self.home / "local"),
                    "GIT_CONFIG_GLOBAL": str(self.home / "gitconfig"), "GIT_CONFIG_NOSYSTEM": "1"}
        for name in ("XDG_CACHE_HOME", "CLAUDE_CONFIG_DIR", "CODEX_HOME"):
            self.env.pop(name, None)
        self.git(self.top, "init", "-q", "--bare", "-b", "main", str(self.server))
        self.git(self.top, "init", "-q", "-b", "main", str(self.repo))
        for key, value in (("user.email", "test@example.com"), ("user.name", "Test"), ("commit.gpgsign", "false")):
            self.git(self.repo, "config", key, value)
        self.git(self.repo, "remote", "add", "origin", str(self.server))
        self.write(".gitignore", "dist/\nnode_modules/\n*.log\n.env\nbig/\n.worktrees/\n")
        self.commit("first")

    def tearDown(self):
        def force(action, name, _):
            os.chmod(name, 0o700)
            action(name)
        shutil.rmtree(self.top, onerror=force)

    def git(self, folder, *args, date=None):
        env = {**self.env, **({"GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date} if date else {})}
        done = subprocess.run(["git", *args], cwd=folder, env=env, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def write(self, name, text, folder=None):
        path = (folder or self.repo) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def commit(self, name, folder=None):
        self.write(f"{name}.txt", name, folder)
        self.git(folder or self.repo, "add", "-A")
        self.git(folder or self.repo, "commit", "-qm", name, date=f"{int(OLD)} +0000")

    def branch(self, name, merge=None):
        self.git(self.repo, "checkout", "-q", "-b", name)
        self.commit(name.replace("/", "-"))
        self.git(self.repo, "checkout", "-q", "main")
        if merge == "merge":
            self.git(self.repo, "merge", "-q", "--no-ff", "--no-edit", name)
        elif merge == "squash":
            self.git(self.repo, "merge", "-q", "--squash", name)
            self.git(self.repo, "commit", "-qm", f"squash {name}")

    def scan(self, *args):
        plan = self.top / "plan.json"
        done = subprocess.run([sys.executable, SCRIPT, "scan", *args, "--temp", str(self.temp), "--plan", str(plan)], cwd=self.repo,
                              env=self.env, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.report, self.items = done.stdout, json.loads(plan.read_text(encoding="utf-8"))
        return self.items

    def apply(self, wanted):
        """Delete the entries that wanted accepts, only if all of them are in the folder of this test."""
        chosen = [i for i in self.items if wanted(i)]
        self.assertTrue(chosen, self.report)
        for item in chosen:
            do = item["do"]
            self.assertNotEqual(do["act"], "tool")
            places = [p for p, _ in do.get("paths", [])] + ([do["path"]] if "path" in do else []) or [item["repo"]]
            for place in places:
                self.assertTrue(os.path.realpath(place).startswith(str(self.top) + os.sep), place)
        ids = ",".join(str(i["id"]) for i in chosen)
        done = subprocess.run([sys.executable, SCRIPT, "apply", str(self.top / "plan.json"), "--ids", ids], cwd=self.top, env=self.env,
                              capture_output=True, text=True, encoding="utf-8")
        self.assertNotIn("Traceback", done.stderr)
        return done.returncode

    @staticmethod
    def safe(item):
        return item["level"] == "safe"

    def levels(self, kind):
        return {os.path.basename(i["name"]): i["level"] for i in self.items if i["kind"] == kind}

    def branches(self):
        return set(self.git(self.repo, "for-each-ref", "--format=%(refname:short)", "refs/heads").split())

    def test_local_branches(self):
        self.branch("done", "merge")
        self.branch("squashed", "squash")
        self.branch("only-here")
        self.branch("pushed")
        self.branch("release/1.0", "merge")
        self.git(self.repo, "push", "-q", "origin", "main", "pushed")
        self.git(self.repo, "branch", "fresh")
        age(self.repo / ".git" / "logs")
        self.git(self.repo, "branch", "just-made")
        self.scan("--offline")
        # Without the server, nobody knows if its copy still exists.
        self.assertEqual(self.levels("local branch")["pushed"], "ask")
        self.scan()
        self.assertEqual(self.levels("local branch"),
                         {"done": "safe", "squashed": "safe", "pushed": "safe", "fresh": "safe", "only-here": "ask"})
        self.assertEqual(self.apply(self.safe), 0)
        self.assertEqual(self.branches(), {"main", "only-here", "release/1.0", "just-made"})

    def test_branch_that_moved_stays(self):
        self.branch("done", "merge")
        age(self.repo / ".git" / "logs")
        self.scan("--offline")
        self.git(self.repo, "checkout", "-q", "done")
        self.commit("new-work")
        self.git(self.repo, "checkout", "-q", "main")
        self.assertEqual(self.apply(self.safe), 1)
        self.assertIn("done", self.branches())

    def test_worktrees(self):
        places = {}
        for name in ("clean", "dirty", "detached-work", "gone"):
            places[name] = self.repo / ".worktrees" / name
            self.git(self.repo, "worktree", "add", "-q", "-b", name, str(places[name]))
            self.commit(f"in-{name}", places[name])
            if name != "detached-work":
                self.git(self.repo, "merge", "-q", "--no-ff", "--no-edit", name)
        self.git(places["detached-work"], "checkout", "-q", "--detach")
        self.git(self.repo, "branch", "-D", "detached-work")
        self.write("draft.txt", "not saved", places["dirty"])
        shutil.rmtree(places["gone"])
        for path in (self.repo / ".git" / "worktrees", self.repo / ".git" / "logs", places["clean"], places["detached-work"]):
            age(path)
        self.scan("--offline")
        self.assertEqual(self.levels("worktree"), {"clean": "safe", "detached-work": "ask"})
        self.assertEqual(self.levels("local branch"), {"gone": "safe"})
        self.assertIn("kept dirty", self.report)
        self.apply(self.safe)
        self.assertFalse(places["clean"].exists())
        self.assertTrue((places["dirty"] / "draft.txt").exists())
        self.assertTrue(places["detached-work"].exists())
        self.assertEqual(self.branches(), {"main", "dirty"})

    def test_worktree_with_new_work_stays(self):
        place = self.repo / ".worktrees" / "clean"
        self.git(self.repo, "worktree", "add", "-q", "-b", "clean", str(place))
        self.commit("in-clean", place)
        self.git(self.repo, "merge", "-q", "--no-ff", "--no-edit", "clean")
        for path in (self.repo / ".git" / "worktrees", self.repo / ".git" / "logs", place):
            age(path)
        self.scan("--offline")
        self.assertEqual(self.levels("worktree"), {"clean": "safe"})
        self.write("late.txt", "new", place)
        self.assertEqual(self.apply(self.safe), 1)
        self.assertTrue((place / "late.txt").exists())

    def test_worktree_with_its_own_secret_asks(self):
        """git removes a worktree with its ignored files. A setting of git must not hide the files that are not ignored."""
        self.write(".env", "KEY=same")
        for name, text in (("own", "KEY=other"), ("same", "KEY=same"), ("draft", None)):
            place = self.repo / ".worktrees" / name
            self.git(self.repo, "worktree", "add", "-q", "-b", name, str(place))
            self.commit(f"in-{name}", place)
            self.git(self.repo, "merge", "-q", "--no-ff", "--no-edit", name)
            self.write(".env" if text else "draft.txt", text or "not saved", place)
            age(place)
        age(self.repo / ".git" / "worktrees")
        age(self.repo / ".git" / "logs")
        self.git(self.repo, "config", "status.showUntrackedFiles", "no")
        self.scan("--offline")
        self.assertEqual(self.levels("worktree"), {"own": "ask", "same": "safe"})
        self.assertIn("kept draft", self.report)

    def test_remote_branch_merged_only_here_is_not_merged(self):
        self.branch("done")
        self.git(self.repo, "push", "-q", "origin", "main", "done")
        self.git(self.repo, "merge", "-q", "--no-ff", "--no-edit", "done")
        self.git(self.repo, "branch", "-D", "done")
        self.scan()
        self.assertIn("1 commit(s) not merged", [i["why"] for i in self.items if i["kind"] == "remote branch"][0])

    def test_remote_branches(self):
        self.branch("done", "merge")
        self.branch("work")
        self.git(self.repo, "push", "-q", "origin", "main", "done", "work")
        self.git(self.repo, "branch", "-D", "done", "work")
        self.scan()
        # The pull requests of this server are unknown: the user decides.
        self.assertEqual(self.levels("remote branch"), {"done": "ask", "work": "ask"})
        self.assertEqual(self.apply(lambda i: i["name"] == "done"), 0)
        self.assertEqual(set(self.git(self.server, "for-each-ref", "--format=%(refname:short)").split()), {"main", "work"})

    def test_remote_branch_that_moved_stays(self):
        self.branch("done", "merge")
        self.git(self.repo, "push", "-q", "origin", "main", "done")
        self.git(self.repo, "branch", "-D", "done")
        self.scan()
        other = self.top / "other"
        self.git(self.top, "clone", "-q", "-b", "done", str(self.server), str(other))
        self.git(other, "-c", "user.name=O", "-c", "user.email=o@example.com", "commit", "-q", "--allow-empty", "-m", "new")
        self.git(other, "push", "-q", "origin", "done")
        self.assertEqual(self.apply(lambda i: i["kind"] == "remote branch"), 1)
        self.assertIn("done", self.git(self.server, "branch"))

    def test_ignored_files(self):
        for name in ("dist/a.js", "node_modules/x/a.js", "old.log", "new.log", ".env", "note-not-ignored.md", "big/film.bin"):
            self.write(name, "x" * 3000)
        self.write("package-lock.json", "{}")
        for name in ("dist", "node_modules", "old.log", ".env", "big"):
            age(self.repo / name)
        for name in ("index", "HEAD", "logs"):
            age(self.repo / ".git" / name)
        self.scan("--offline", "--min-mb", "0")
        self.apply(self.safe)
        left = {p.name for p in self.repo.iterdir()}
        self.assertFalse(left & {"dist", "node_modules", "old.log"}, left)
        self.assertLessEqual({"new.log", ".env", "note-not-ignored.md", "big"}, left)

    def test_machine(self):
        for name in ("tmp.Ab12Cd34/a", "mine/a", "jest_x/old", "jest_x/new", "npm-copy/.git/HEAD", "npm-live/a", "pnpm-store-locks/a"):
            self.write(name, "x" * 3000, self.temp)
        self.write(".claude/projects/p/old.jsonl", "x" * 3000, self.home)
        memory = self.write(".claude/projects/p/memory/keep.md", "x" * 3000, self.home)
        for name in ("tmp.Ab12Cd34", "mine", "jest_x/old", "npm-copy", "pnpm-store-locks"):
            age(self.temp / name)
        age(self.home / ".claude")
        self.scan("--all", "--offline", "--min-mb", "0")
        self.apply(lambda i: self.safe(i) and i["kind"].startswith("temporary"))
        self.assertFalse((self.temp / "tmp.Ab12Cd34").exists())
        self.assertFalse((self.temp / "jest_x" / "old").exists())
        for name in ("jest_x/new", "mine", "npm-copy", "npm-live", "pnpm-store-locks"):
            self.assertTrue((self.temp / name).exists(), name)
        self.apply(lambda i: i["kind"] == "AI tool")
        self.assertFalse((self.home / ".claude/projects/p/old.jsonl").exists())
        self.assertTrue(memory.exists())


if __name__ == "__main__":
    unittest.main()
