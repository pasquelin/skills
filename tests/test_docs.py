"""The writing rules (docs/en/writing-rules.md), checked on each skill and page: size, sentences, links, languages."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = sorted(p.parent for p in ROOT.glob("skills/*/SKILL.md"))
# Written by others: its words stay as they are.
FOREIGN = {"graphify"}
LANGUAGES = sorted(p for p in (ROOT / "docs").iterdir() if p.is_dir())
READMES = {"en": ROOT / "README.md", **{p.name: ROOT / f"README.{p.name}.md" for p in LANGUAGES if p.name != "en"}}
PAGES = [*READMES.values(), *sorted(ROOT.glob("docs/**/*.md"))]


def parts(path):
    """The header and the body of a Markdown file."""
    text = path.read_text(encoding="utf-8")
    found = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return (found[1], text[found.end():]) if found else ("", text)


def sentences(body):
    text = re.sub(r"```.*?```", "", body, flags=re.S)
    text = "\n".join(line for line in text.split("\n") if not line.startswith(("|", "#")))
    text = re.sub(r"\n\s*(?=[a-zA-Z(`*])", " ", text)
    return [s for line in text.split("\n") for s in re.split(r"(?<=[.!?:;])\**\s", line) if s.strip()]


class Docs(unittest.TestCase):
    def test_header(self):
        for skill in SKILLS:
            with self.subTest(skill.name):
                header, _ = parts(skill / "SKILL.md")
                self.assertIn(f"name: {skill.name}\n", header)
                description = re.search(r"^description: (.*)$", header, re.M)[1]
                self.assertLess(len(description), 1024, "limit of the format")

    def test_size(self):
        """A token is about 4 characters. A skill loads whole, a reference only when it is necessary."""
        for skill in SKILLS:
            for path in [skill / "SKILL.md", *skill.glob("references/*.md")]:
                if path.name != "SKILL.md" and skill.name in FOREIGN:
                    continue
                with self.subTest(str(path.relative_to(ROOT))):
                    limit = 2500 if path.name == "SKILL.md" else 1000
                    self.assertLessEqual(len(path.read_text(encoding="utf-8")) // 4, limit)

    def test_sentences(self):
        for path in [*PAGES, *(p for s in SKILLS if s.name not in FOREIGN for p in s.rglob("*.md"))]:
            with self.subTest(str(path.relative_to(ROOT))):
                long = [s for s in sentences(parts(path)[1]) if len(s.split()) > 25]
                self.assertEqual(long, [])

    def test_links(self):
        for path in [*PAGES, *ROOT.glob("skills/**/*.md")]:
            text = path.read_text(encoding="utf-8")
            base = path.parent if path.parent.name != "references" else path.parent.parent
            for link in re.findall(r"\]\((?!http|#)([^)#\s]+)", text):
                with self.subTest(f"{path.relative_to(ROOT)}: {link}"):
                    self.assertTrue((path.parent / link).exists())
            for name in re.findall(r"(?<![\w/.])((?:references|scripts)/[\w-]+\.\w+)", text):
                with self.subTest(f"{path.relative_to(ROOT)}: {name}"):
                    self.assertTrue((base / name).exists())

    def test_each_reference_is_named(self):
        for skill in SKILLS:
            text = "".join(p.read_text(encoding="utf-8") for p in skill.rglob("*.md"))
            for path in skill.glob("references/*.md"):
                with self.subTest(str(path.relative_to(ROOT))):
                    self.assertTrue(path.name in text or "references/<language>.md" in text)

    def test_each_skill_has_its_page(self):
        """In each language: one page with all its parts, one row in the index and one in the README."""
        parts_of = {}
        for language in LANGUAGES:
            index = (language / "README.md").read_text(encoding="utf-8")
            readme = READMES[language.name].read_text(encoding="utf-8")
            for skill in SKILLS:
                with self.subTest(f"{language.name}/{skill.name}"):
                    page = (language / f"{skill.name}.md").read_text(encoding="utf-8")
                    self.assertIn(f"](../../skills/{skill.name}/SKILL.md)", page)
                    shape = (page.count("\n## "), page.count("\n- "), page.count("\n| "), len(re.findall(r"\n\d\. ", page)))
                    self.assertEqual(shape, parts_of.setdefault(skill.name, shape), "same content in each language")
                    self.assertIn(f"]({skill.name}.md)", index)
                    self.assertIn(f"](docs/{language.name}/{skill.name}.md)", readme)

    def test_no_page_without_skill(self):
        known = {s.name for s in SKILLS} | {"README", "install", "writing-rules", "resources"}
        self.assertEqual([str(p) for p in ROOT.glob("docs/*/*.md") if p.stem not in known], [])


if __name__ == "__main__":
    unittest.main()
