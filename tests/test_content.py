"""Tests of the scripts of publish-marketing, publish-screenshots and project-docs, on small seeded projects."""
import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from unittest import mock

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills")


def run(script, *args, cwd=None):
    done = subprocess.run([sys.executable, os.path.join(ROOT, script), *args], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return done.returncode, done.stdout.decode("utf-8", "replace")


def png(width, height, colour):
    """An RGB image. colour(x, y) gives the three values."""
    raw = b"".join(b"\0" + b"".join(bytes(colour(x, y)) for x in range(width)) for y in range(height))
    part = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(raw)) + part(b"IEND", b"")


class Seeded(unittest.TestCase):
    def setUp(self):
        self.box = tempfile.TemporaryDirectory()
        self.addCleanup(self.box.cleanup)
        self.top = self.box.name

    def put(self, name, content):
        path = os.path.join(self.top, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as file:
            file.write(content if isinstance(content, bytes) else content.encode("utf-8"))


class Marketing(Seeded):
    def test_signals_and_quiet_text(self):
        self.put("bad.md", "The best tool in the world.\n\nOnly 3 places left!\n\nLorem ipsum dolor.\n")
        self.put("good.md", "Lamp keeps your notes in one file. Open it with any editor.\n")
        _, out = run("publish-marketing/scripts/claims.py", self.top)
        for code in ("superlative", "pressure", "placeholder"):
            self.assertIn(code, out)
        self.assertNotIn("good.md", out)

    def test_find_every_form_of_a_fact(self):
        self.put("en.md", "9 years of experience\n")
        self.put("fr/page.md", "9 ans d'expérience\n")
        _, out = run("publish-marketing/scripts/claims.py", self.top, "--find", "9 years", "9 ans")
        self.assertIn("en.md", out)
        self.assertIn("page.md", out)

    def test_languages_with_different_numbers(self):
        self.put("en.json", '{"price": "From 9 euros", "same": "24 hours"}')
        self.put("fr.json", '{"price": "Dès 12 euros", "same": "24 heures"}')
        _, out = run("publish-marketing/scripts/claims.py", "--compare", os.path.join(self.top, "en.json"), os.path.join(self.top, "fr.json"))
        self.assertIn("price", out)
        self.assertNotIn("same", out)


class Images(Seeded):
    def test_defects(self):
        full = lambda x, y: (x * 5 % 256, y * 7 % 256, (x * y) % 256)
        self.put("home-light.png", png(60, 80, full))
        self.put("home-dark.png", png(60, 80, lambda x, y: full(y, x)))
        self.put("list-light.png", png(60, 80, lambda x, y: (255, 255, 255)))
        self.put("cut-light.png", png(60, 80, lambda x, y: full(x, y) if y < 30 else (255, 255, 255)))
        self.put("cut-dark.png", png(60, 80, lambda x, y: full(x, y) if y < 30 else (255, 255, 255)))
        code, out = run("publish-screenshots/scripts/check_images.py", self.top, "--store", "play")
        self.assertEqual(code, 1)
        self.assertRegex(out, r"list-light\.png: almost one colour")
        self.assertRegex(out, r"cut-light\.png: the last \d+ %")
        self.assertRegex(out, r"list-\*: no dark")
        self.assertIn("identical files", out)
        self.assertIn("store-size x5", out)
        self.assertNotRegex(out, r"home-light\.png: (almost|the last)")


class Docs(Seeded):
    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", *args], cwd=self.top, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def test_defects_and_traps(self):
        self.put("package.json", '{"scripts": {"build": "x"}}')
        self.put("src/app.js", "start()\n")
        self.put("README.md", "# Lamp\n\nSee [guide](docs/guide.md#first-steps) and [none](docs/none.md).\n\n```sh\nnpm run build\nnpm run gone\ncd ../other && npm run theirs\n```\n\n`src/app.js` and `src/old.js`\n")
        self.put("docs/guide.md", "# Guide\n\n## First steps\n\n" + "word " * 120 + "\n\n[bad](#nothing)\n\n```md\n[not a link](nowhere.md)\n```\n\n![](x.png)\n")
        self.put("docs/lost.md", "# Lost\n\nNobody links here.\n")
        self.put("x.png", png(2, 2, lambda x, y: (0, 0, 0)))
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("commit", "-qm", "one")
        self.put("src/app.js", "start(process.env.LAMP_COLOUR, process.env.LAMP_SIZE)\n")
        self.put("docs/lost.md", "# Lost\n\n`LAMP_SIZE` sets the size.\n")
        code, out = run("project-docs/scripts/check_docs.py", self.top, "--diff", "HEAD")
        self.assertEqual(code, 1)
        for text in ("dead-link x2", "docs/none.md", "npm run gone", "#nothing", "src/old.js", "wall x1", "image-alt x1", "docs/lost.md", "LAMP_COLOUR"):
            self.assertIn(text, out)
        self.assertIn("ERROR dead-command x1", out)
        for text in ("run build", "nowhere.md", "#first-steps", "LAMP_SIZE (", "`src/app.js`"):
            self.assertNotIn(text, out)

    def test_folder_of_a_repository(self):
        self.put("pkg/README.md", "# Lamp\n\n`src/app.js`\n")
        self.git("init", "-q")
        for number in range(4):
            self.put("pkg/src/app.js", "start(%d)\n" % number)
            self.git("add", "-A")
            with mock.patch.dict(os.environ, {"GIT_COMMITTER_DATE": "@%d +0000" % (1700000000 + number)}):
                self.git("commit", "-qm", "one")
        self.assertIn("README.md: src/app.js (3 changes)", run("project-docs/scripts/check_docs.py", os.path.join(self.top, "pkg"))[1])

    def test_clean_project(self):
        self.put("README.md", "# Lamp\n\nA lamp for your desk.\n")
        self.assertEqual(run("project-docs/scripts/check_docs.py", self.top)[0], 0)


if __name__ == "__main__":
    unittest.main()
