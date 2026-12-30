"""Tests of the script of design-direction."""
import os
import subprocess
import sys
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


if __name__ == "__main__":
    unittest.main()
