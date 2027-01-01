"""The code that the graphify skill gives to an agent is complete, and its version is the same everywhere."""
import pathlib
import re
import unittest

SKILL = pathlib.Path(__file__).parent.parent / "skills" / "graphify"
TEXTS = {p.name: p.read_text(encoding="utf-8") for p in [SKILL / "SKILL.md", *(SKILL / "references").glob("*.md")]}


class Graphify(unittest.TestCase):
    def test_python_in_double_quotes(self):
        """In `python -c "..."`, the shell reads a bare quote, a backtick and a dollar: the block then breaks."""
        seen = 0
        for name, text in TEXTS.items():
            for code in re.findall(r'-c "\n(.*?)\n"$', text, re.S | re.M):
                seen += 1
                self.assertNotRegex(code, r'(?<!\\)["`]|\$[({A-Za-z]', name)
                compile(code.replace('\\"', '"'), name, "exec")
        self.assertGreater(seen, 15)

    def test_one_version(self):
        notice = re.search(r"version (\d+\.\d+\.\d+)", (SKILL / "NOTICE").read_text(encoding="utf-8"))[1]
        build = TEXTS["build.md"]
        self.assertEqual({notice}, set(re.findall(r"graphifyy==([\d.]+\d)", build)))
        self.assertIn("(%s) <= v" % notice.replace(".", ", "), build)

    def test_not_replaced_by_the_package(self):
        """With this stamp, a newer `graphify` command writes its own skill over this one."""
        self.assertFalse((SKILL / ".graphify_version").exists())

    def test_path_is_data(self):
        """The path of the user goes in one quoted heredoc, never in a command."""
        for name, text in TEXTS.items():
            self.assertNotRegex(text, r"""['"]INPUT_PATH['"]|cd INPUT_PATH|watch INPUT_PATH""", name)


if __name__ == "__main__":
    unittest.main()
