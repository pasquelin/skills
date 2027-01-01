"""Tests of the scripts of quality-review and quality-memory-leaks, on small seeded projects."""
import os
import subprocess
import sys
import tempfile
import time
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
            git("config", "diff.noprefix", "true")  # a setting of the user must not change the format
            git("add", "-A")
            git("commit", "-qm", "one")
            put("new.py", "def total(items):\n    return sum(items)\n")
            first, second, mark, notes = (os.path.join(out, n) for n in ("1.diff", "2.diff", "mark", "notes.md"))
            git("commit", "-q", "--allow-empty", "-m", "two\n\n- the total is never negative\n\nSigned-off-by: t <t@example.com>")
            code, text = run("quality-review/scripts/session-diff.py", "--out", first, "--base", "HEAD~1", cwd=top)
            self.assertEqual(code, 0, text)
            self.assertIn("+++ b/new.py", open_text(first))
            self.assertIn("# asked: - the total is never negative\n", open_text(first))
            self.assertNotIn("Signed-off", open_text(first))
            code, text = run("quality-review/scripts/inventory.py", "--diff", first, "--out", notes, cwd=top)
            self.assertEqual(code, 0, text)
            self.assertIn("total", open_text(notes))
            put("été.py", "def total(rows):\n    return sum(rows) + 1  # before the mark\n")
            put("gone.py", "LOST = 1\n")
            stored = lambda: sorted(os.path.join(at, n) for at, _, names in os.walk(os.path.join(top, ".git")) for n in names)
            before = stored()
            if os.name != "nt":  # Codex forbids each write in .git
                subprocess.run(["chmod", "-R", "a-w", os.path.join(top, ".git")], check=True)
            code, text = run("quality-review/scripts/session-diff.py", "--mark", mark, cwd=top)
            self.assertEqual(code, 0, text)
            put("fix.py", "FIXED = 'é'\n")
            os.remove(os.path.join(top, "gone.py"))
            put("été.py", "def total(rows):\n    return sum(rows) + 2  # after\n\n\ndef brand_new():\n    return 1\n")
            code, text = run("quality-review/scripts/session-diff.py", "--since", mark, "--out", second, cwd=top)
            self.assertEqual(code, 0, text)
            self.assertIn("FIXED", open_text(second))
            self.assertNotIn("items", open_text(second))
            self.assertIn("--- a/gone.py", open_text(second))
            self.assertIn("-LOST = 1", open_text(second))
            self.assertIn("-    return sum(rows) + 1  # before the mark", open_text(second))
            code, text = run("quality-review/scripts/inventory.py", "--diff", second, "--out", notes, cwd=top)
            self.assertEqual(code, 0, text)
            self.assertIn("brand_new", open_text(notes))
            self.assertNotIn("ALREADY", [line for line in open_text(notes).splitlines() if "brand_new" in line][0])
            self.assertEqual(before, stored(), "nothing is written in the repository")
            if os.name != "nt":
                subprocess.run(["chmod", "-R", "u+w", os.path.join(top, ".git")], check=True)

    def test_size_counts_only_code(self):
        with tempfile.TemporaryDirectory() as out:
            diff = os.path.join(out, "1.diff")
            with open(diff, "w", encoding="utf-8") as file:
                file.write("# repository: %s\n# base: HEAD\n" % out)
                for name, lines in (("src/a.js", ["// why", "", "/* long", " * text", " */", "  run(1)", "*ptr = 2", "#include <a>"]),
                                    ("tests/a.js", ["check()"]), ("README.md", ["text"])):
                    file.write("--- /dev/null\n+++ b/%s\n@@ -0,0 +1,%d @@\n" % (name, len(lines)))
                    file.write("".join("+%s\n" % line for line in lines))
            code, text = run("quality-review/scripts/inventory.py", "--diff", diff, "--size")
            self.assertEqual((code, text.strip()), (0, "code: +3 -0 lines, net +3 lines, +26 characters"))


class Memory(unittest.TestCase):
    GROW = "import time\nkept = []\nwhile True:\n    kept.append(bytearray(900000))\n    time.sleep(.05)"

    def test_growing_and_stable(self):
        script = "quality-memory-leaks/scripts/growth.py"
        self.assertEqual(run(script, "--seconds", "20" if os.name == "nt" else "8", "--", sys.executable, "-c", self.GROW)[0], 1)
        self.assertEqual(run(script, "--seconds", "20" if os.name == "nt" else "8", "--", sys.executable, "-c", "import time; time.sleep(60)")[0], 0)

    @unittest.skipIf(os.name == "nt", "the signals of POSIX")
    def test_stops_what_the_command_started(self):
        script = os.path.join(ROOT, "quality-memory-leaks/scripts/growth.py")
        start = "import subprocess, sys, time; p = subprocess.Popen(['sleep', '60']); print(p.pid, file=open(sys.argv[1], 'w'), flush=True); time.sleep(60)"
        for stopped in (False, True):
            with tempfile.TemporaryDirectory() as folder:
                note = os.path.join(folder, "pid")
                growth = subprocess.Popen([sys.executable, script, "--seconds", "60" if stopped else "4", "--", sys.executable, "-c", start, note], stdout=subprocess.DEVNULL)
                while stopped and not (os.path.exists(note) and open_text(note).strip()):
                    time.sleep(.1)
                if stopped:
                    growth.terminate()
                growth.wait(30)
                time.sleep(.5)
                with self.assertRaises(ProcessLookupError):
                    os.kill(int(open_text(note)), 0)


def open_text(path):
    with open(path, encoding="utf-8") as file:
        return file.read()


if __name__ == "__main__":
    unittest.main()
