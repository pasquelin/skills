"""Tests of the scripts of design-direction and design-accessibility.

The walk needs a browser: PLAYWRIGHT_FOLDER=<folder that has playwright>. Without it, its test is skipped.
"""
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "design-direction", "scripts", "contrast.py")


def run(*pairs):
    done = subprocess.run([sys.executable, SCRIPT, *pairs], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return done.returncode, done.stdout.decode("utf-8")


class Contrast(unittest.TestCase):
    def test_known_values(self):
        code, out = run("#000/#fff", "#767676/#ffffff", "#949494/#fff:ui")
        self.assertEqual(code, 0, out)
        self.assertIn("21.00:1", out)
        self.assertIn("4.54:1", out)

    def test_too_low(self):
        code, out = run("#000/#fff", "#777777/#fff")
        self.assertEqual(code, 1)
        self.assertIn("FAIL  4.47:1  #777777/#fff", out, "4.478 is not rounded up")

    def test_not_a_pair(self):
        for bad in ("#fff", "red/#fff", "#fffc/#000", "#000/#fff:other"):
            with self.subTest(bad):
                self.assertEqual(run(bad)[0], 2)


FOLDER = os.environ.get("PLAYWRIGHT_FOLDER")
WALK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "design-accessibility", "scripts", "walk.mjs")
LOOP = "<script>b.onkeydown = e => { if (e.key == 'Tab') { e.preventDefault(); a.focus(); } }</script>"


@unittest.skipUnless(FOLDER, "PLAYWRIGHT_FOLDER is not set")
class Walk(unittest.TestCase):
    def walk(self, body):
        with tempfile.TemporaryDirectory() as top:
            page = pathlib.Path(top, "page.html")
            page.write_text("<!doctype html><html lang=en><title>T</title>" + body, encoding="utf-8")
            done = subprocess.run(["node", WALK, page.as_uri()], cwd=FOLDER, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            return done.stdout.decode("utf-8")

    def test_loop_of_two_elements_is_a_trap(self):
        self.assertIn('trap, back to button#a "A"', self.walk("<button id=a>A</button><button id=b>B</button><button>C</button>" + LOOP))

    def test_loop_of_a_dialog_is_correct(self):
        self.assertIn("focus: none", self.walk("<div role=dialog aria-modal=true><button id=a>A</button><button id=b>B</button></div>" + LOOP))

    def test_focus_shown_by_a_parent_or_a_pseudo_element(self):
        out = self.walk("<style>button,input{outline:none}.p{position:relative}.p:focus::after{content:'';position:absolute;inset:0;border:3px solid red}"
                        "span:focus-within{outline:3px solid blue}</style><button class=p>Ring</button><span><input title=In></span><button>None</button>")
        self.assertIn('focus: 1\n  invisible button "None"', out)


if __name__ == "__main__":
    unittest.main()
