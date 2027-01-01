"""Tests of the maintenance scripts, on a small project with planted defects. No network, no jscpd."""
import ast
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills")
SCAN, UI, SUSPECTS = "quality-dead-code/scripts/scan.py", "quality-design-system/scripts/ui.py", "quality-flaky-tests/scripts/suspects.py"
FILES = {
    "package.json": '{"name": "x"}\n',
    "README.md": "# X\n\nSet `OLD_LIMIT` first.\n",
    "src/limit.ts": "export const limit = process.env.OLD_LIMIT\nconsole.log(limit)\n",
    "src/price.ts": "export function formatPrice(v: number) { return v }\nexport function neverCalled() { return 1 }\nexport function onlyTested() { return 2 }\n"
                    "export function onlyImported() { return 3 }\nexport function formatPrice_v2(v: number) { return v }\nexport function byVendor() { return 4 }\n",
    "src/main.ts": "import { formatPrice, onlyImported } from './price'\nconsole.log(formatPrice(1))\n",
    "src/other.ts": "export function formatPrice(v: number) { return v + 0 }\n",
    "src/price.test.ts": "import { onlyTested } from './price'\nit('x', async () => { await sleep(500); onlyTested() })\nit.skip('y', () => {})\n",
    "vendor/lib.ts": "import { byVendor } from '../src/price'\nbyVendor()\n",
    "lib/tool.go": "package lib\n\nfunc deadGo() {}\n",
    "components/ui/Button.tsx": "export function Button(p: any) { return <button {...p} /> }\n",
    "app/page.tsx": "export default function Page() {\n  return <main>\n    <button className=\"p-4 m-2 flex gap-1\">a</button>\n    <div className=\"flex gap-1 p-4 m-2\" />\n"
                    "    <div className=\"m-2 flex p-4 gap-1\" style={{ color: '#ff0000' }} />\n  </main>\n}\n",
    "app/save.tsx": "export function SaveButton() { return <a className=\"bg-red-500 w-[13px]\">Save</a> }\n",
}


def run(script, *args, cwd):
    done = subprocess.run([sys.executable, os.path.join(ROOT, script), *args], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return done.returncode, done.stdout.decode("utf-8", "replace")


class Maintenance(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top, self.out = os.path.join(folder.name, "project"), os.path.join(folder.name, "out")
        os.mkdir(self.top)
        for name, text in FILES.items():
            self.put(name, text)
        self.git("init", "-q", "-b", "main")
        self.commit()

    def put(self, name, text):
        path = os.path.join(self.top, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as file:
            file.write(text)

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *args],
                       cwd=self.top, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "x")

    def diff(self):
        path = os.path.join(os.path.dirname(self.out), "work.diff")
        code, text = run("quality-review/scripts/session-diff.py", "--out", path, cwd=self.top)
        self.assertEqual(code, 0, text)
        return path

    def test_dead_code(self):
        code, text = run(SCAN, cwd=self.top)
        self.assertEqual(code, 0, text)
        for lead in ("neverCalled: no other mention", "onlyTested: only tests use it", "onlyImported: only imported", "deadGo: no other mention",
                     "formatPrice: src/", "formatPrice_v2 (src/price.ts:5) beside formatPrice"):
            self.assertIn(lead, text)
        self.assertNotIn("byVendor", text, "vendored code can call the project")
        self.assertNotIn("  Page:", text, "the name of a default export is free")

    def test_what_a_diff_leaves(self):
        self.put("src/main.ts", "console.log(1)\n")
        self.put("src/other.ts", "export {}\n")
        _, text = run(SCAN, "--diff", self.diff(), "--no-copies", cwd=self.top)
        self.assertIn("formatPrice: no other mention", text)
        self.assertNotIn("neverCalled", text, "it was dead before")

    def test_interface(self):
        code, text = run(UI, cwd=self.top)
        self.assertEqual(code, 0, text)
        for lead in ("app/page.tsx:3  <button>: Button exists", "SaveButton looks like Button", "3 x `flex gap-1 m-2 p-4`", "#ff0000", "bg-red-500", "w-[13px]"):
            self.assertIn(lead, text)
        self.assertNotIn("components/ui/Button.tsx:1  <button>", text)

    def test_unstable(self):
        _, text = run(SUSPECTS, cwd=self.top)
        self.assertIn("fixed wait", text)
        self.assertIn("test out of service", text)
        self.put("playwright.config.ts", "export default { retries: process.env.CI ? 2 : 0 }\n")
        self.assertIn("playwright.config.ts:1", run(SUSPECTS, cwd=self.top)[1])
        repeat = "quality-flaky-tests/scripts/repeat.py"
        change = "import os, sys; print('FAILED a.py::b'); sys.exit(int(os.environ['REPEAT_RUN']) % 2)"
        code, text = run(repeat, "--runs", "4", "--", sys.executable, "-c", change, cwd=self.top)
        self.assertEqual(code, 1, text)
        self.assertIn("4 runs, 2 failed", text)
        self.assertIn("2 of 4: a.py::b", text)
        self.assertEqual(run(repeat, "--runs", "2", "--", sys.executable, "-c", "", cwd=self.top)[0], 0)
        self.assertEqual(run(repeat, "--runs", "2", "--", sys.executable, "-c", "raise SystemExit(1)", cwd=self.top)[0], 2)

    def test_ci_files(self):
        self.put(".github/workflows/a.yml", "on: pull_request\njobs:\n  a:\n    runs-on: ubuntu-latest\n    steps:\n      - run: npm ci\n")
        code, text = run("quality-ci-speed/scripts/ci_times.py", "--files", cwd=self.top)
        self.assertEqual(code, 0, text)
        for lead in ("no cache", "`concurrency`", "`timeout-minutes`"):
            self.assertIn(lead, text)

    def test_name_lost_by_the_code(self):
        self.put("src/limit.ts", "export const limit = 1\nconsole.log(limit)\n")
        self.commit()
        _, text = run("project-docs/scripts/check_docs.py", cwd=self.top)
        self.assertIn("README.md:3 OLD_LIMIT", text)

    def test_all_together(self):
        self.put("app/new.tsx", "export default function New() {\n  return <button>x</button>\n}\n")
        checks = "quality-maintenance/scripts/checks.py"
        code, text = run(checks, "--out", self.out, "--diff", self.diff(), cwd=self.top)
        self.assertEqual(code, 0, text)
        self.assertIn("quality-design-system: report", text)
        self.assertIn("quality-flaky-tests: no lead", text)
        self.assertNotIn(": not installed", text)
        self.assertLess(len(text), 3000, "the summary stays short")
        self.assertNotEqual(run(checks, "--out", os.path.join(self.top, "out"), cwd=self.top)[0], 0, "never in the repository")
        self.assertNotEqual(run(checks, "--out", self.out, "--only", "dead-code", cwd=self.top)[0], 0, "an unknown skill is an error, not an empty answer")

    def test_a_review_shows_only_its_own_leads(self):
        self.put("docs/a.md", "# A\n\nRead [the guide](gone.md).\n\nSee `src/lost.ts`.\n")
        self.put("src/other.ts", "export function formatPrice(v: number) { return v + 0 }\nexport const old = 'main price'\n")
        self.commit()
        self.put("src/other.ts", "export function formatPrice(v: number) { return v + 0 }\n")
        self.put("docs/b.md", "# B\n\nRead [the guide](lost.md).\n")
        diff = self.diff()
        _, text = run(SCAN, "--diff", diff, "--no-copies", cwd=self.top)
        self.assertNotIn("- formatPrice: src/", text, "the diff only removed a word that is the name of a file")
        code, text = run("quality-maintenance/scripts/checks.py", "--out", self.out, "--diff", diff, "--only", "project-docs", cwd=self.top)
        self.assertEqual(code, 0, text)
        self.assertIn("ERROR dead-link x1", text)
        with open(os.path.join(self.out, "project-docs.md"), encoding="utf-8") as file:
            report = file.read()
        self.assertIn("docs/b.md:3", report)
        self.assertNotIn("docs/a.md:3", report, "it was dead before")

    def test_deleted_file_that_a_page_names(self):
        self.put("docs/a.md", "# A\n\nRead [the limit](../src/limit.ts).\n")
        self.commit()
        os.remove(os.path.join(self.top, "src/limit.ts"))
        run("quality-maintenance/scripts/checks.py", "--out", self.out, "--diff", self.diff(), "--only", "project-docs", cwd=self.top)
        with open(os.path.join(self.out, "project-docs.md"), encoding="utf-8") as file:
            report = file.read()
        self.assertIn("docs/a.md:3 ../src/limit.ts", report)
        self.assertIn("OLD_LIMIT", report)

    def test_second_access_and_repeated_leads(self):
        self.put("src/Panel.tsx", "export function PanelView() { return null }\n")
        self.put("src/menu.tsx", "const PanelView = lazy(async () => ({ default: (await import('./Panel')).PanelView }))\nconsole.log(PanelView)\n")
        self.put("src/events.ts", "".join("bus.on('e%d', run)\n" % number for number in range(5)))
        _, text = run(SCAN, cwd=self.top)
        self.assertNotIn("PanelView: src/", text)
        _, text = run("quality-memory-leaks/scripts/scan.py", cwd=self.top)
        self.assertIn("src/events.ts:1,2,3,4,5  [subscription]", text)
        self.assertIn("## No release seen in the file (5)", text)


class SameCode(unittest.TestCase):
    """Each skill installs alone, so some code exists several times. It must stay the same."""

    def parts(self, script):
        with open(os.path.join(ROOT, script), encoding="utf-8") as file:
            text = file.read()
        found = {}
        for node in ast.parse(text).body:
            if isinstance(node, ast.FunctionDef):
                found[node.name] = ast.get_source_segment(text, node)
            elif isinstance(node, ast.Assign):
                found[node.targets[0].id] = ast.get_source_segment(text, node)
        return found

    def test_same(self):
        scan = self.parts(SCAN)
        for script, names in ((UI, ("listed", "text_of", "read_diff", "section", "TESTS", "SKIPPED", "HUNK")),
                              (SUSPECTS, ("listed", "text_of", "read_diff", "TESTS", "SKIPPED", "HUNK")),
                              ("quality-review/scripts/inventory.py", ("WORDS", "DECLARED", "TYPED", "TYPED_FILES", "NOT_NAMES", "TESTS"))):
            other = self.parts(script)
            for name in names:
                with self.subTest("%s: %s" % (script, name)):
                    self.assertEqual(scan[name], other[name])


if __name__ == "__main__":
    unittest.main()
