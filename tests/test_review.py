"""Tests of the scripts of claude-full-review and memory-leak-review, on small seeded projects."""
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills")


def run(script, *args, cwd=None):
    done = subprocess.run([sys.executable, os.path.join(ROOT, script), *args], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return done.returncode, done.stdout.decode("utf-8", "replace")


class Review(unittest.TestCase):
    def test_diff_then_only_the_fixes(self):
        with tempfile.TemporaryDirectory() as top, tempfile.TemporaryDirectory() as out:
            def git(*args):
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", *args], cwd=top, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            def put(name, text):
                with open(os.path.join(top, name), "w", encoding="utf-8") as file:
                    file.write(text)
            put("été.py", "def total(rows):\n    return sum(rows)\n")
            git("init", "-q", "-b", "main")
            git("add", "-A")
            git("commit", "-qm", "one")
            put("new.py", "def total(items):\n    return sum(items)\n")
            first, second, mark, notes = (os.path.join(out, n) for n in ("1.diff", "2.diff", "mark", "notes.md"))
            code, text = run("claude-full-review/scripts/session-diff.py", "--out", first, cwd=top)
            self.assertEqual(code, 0, text)
            self.assertIn("new.py", open_text(first))
            code, text = run("claude-full-review/scripts/inventory.py", "--diff", first, "--out", notes, cwd=top)
            self.assertEqual(code, 0, text)
            self.assertIn("total", open_text(notes))
            run("claude-full-review/scripts/session-diff.py", "--mark", mark, cwd=top)
            put("fix.py", "FIXED = 'é'\n")
            code, text = run("claude-full-review/scripts/session-diff.py", "--since", mark, "--out", second, cwd=top)
            self.assertEqual(code, 0, text)
            self.assertIn("FIXED", open_text(second))
            self.assertNotIn("items", open_text(second))


class Memory(unittest.TestCase):
    GROW = "import time\nkept = []\nwhile True:\n    kept.append(bytearray(900000))\n    time.sleep(.05)"

    def test_growing_and_stable(self):
        script = "memory-leak-review/scripts/growth.py"
        self.assertEqual(run(script, "--seconds", "20" if os.name == "nt" else "4", "--", sys.executable, "-c", self.GROW)[0], 1)
        self.assertEqual(run(script, "--seconds", "20" if os.name == "nt" else "4", "--", sys.executable, "-c", "import time; time.sleep(60)")[0], 0)


def open_text(path):
    with open(path, encoding="utf-8") as file:
        return file.read()


if __name__ == "__main__":
    unittest.main()
