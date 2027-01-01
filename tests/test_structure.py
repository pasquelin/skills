"""Tests of the scripts of quality-reuse-first, project-architecture and project-security, on small seeded projects."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
import uuid

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills")


class Seeded(unittest.TestCase):
    def setUp(self):
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.top = os.path.realpath(box.name)
        subprocess.run(["git", "init", "-q"], cwd=self.top, check=True)

    def put(self, name, text):
        path = os.path.join(self.top, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            file.write(text)

    def run_script(self, script, *args, stdin=None):
        done = subprocess.run([sys.executable, os.path.join(ROOT, script), *args], cwd=self.top, input=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.decode("utf-8").replace("\r", "")


class Reuse(Seeded):
    SCRIPT = "quality-reuse-first/scripts/reuse.py"

    def setUp(self):
        super().setUp()
        self.put("src/components/Badge.tsx", "export function Badge() { return null }\n")
        self.put("src/components/BadgeStatus.tsx", "import { Badge } from './Badge'\nexport function BadgeStatus() { return <Badge/> }\n")
        self.put("src/utils/time.ts", "export const formatDuration = (s: number) => `${s}`\nconst secretHelper = () => 1\n")
        for n in range(5):
            self.put("src/views/v%d/ViewForm.tsx" % n, "import { formatDuration } from '@/utils/time'\nimport { BadgeStatus } from '@/components/BadgeStatus'\nexport function ViewForm() { return <BadgeStatus/> }\n")
        self.session = uuid.uuid4().hex

    def hook(self, name, content, **more):
        call = {"session_id": self.session, "cwd": self.top, "tool_name": "Write", "tool_input": {"file_path": os.path.join(self.top, name), "content": content}}
        call.update(more)
        out = self.run_script(self.SCRIPT, "--hook", stdin=json.dumps(call).encode())
        return json.loads(out)["hookSpecificOutput"] if out.strip() else None

    def test_search_by_purpose(self):
        out = self.run_script(self.SCRIPT, "state label").split("\n")
        self.assertIn("Badge", out[0])
        self.assertTrue(self.run_script(self.SCRIPT, "status label").startswith("component BadgeStatus  src/components/BadgeStatus.tsx:2  used by 5 files"))
        self.assertIn("nothing near", self.run_script(self.SCRIPT, "carbon score"))
        self.assertIn("src/components: BadgeStatus(5)", self.run_script(self.SCRIPT, "--list"))

    def test_guard_refuses_one_time(self):
        answer = self.hook("src/views/new/StatusTag.tsx", "export function StatusTag() { return null }\n")
        self.assertEqual(answer["permissionDecision"], "deny")
        self.assertIn("src/components/BadgeStatus.tsx:2", answer["permissionDecisionReason"])
        self.assertIsNone(self.hook("src/views/new/StatusTag.tsx", "export function StatusTag() { return null }\n"), "the second call passes")

    def test_trial_of_the_guard_page(self):
        answer = self.hook("src/LabelNew.tsx", "export function LabelNew() {}")
        self.assertIn("src/components/Badge", answer["permissionDecisionReason"])

    def test_guard_reads_a_patch_and_an_edit(self):
        patch = "*** Begin Patch\n*** Add File: src/x.ts\n+export const displayDuration = (s: number) => s\n*** End Patch"
        self.assertIn("formatDuration", self.hook("", "", tool_input={"command": patch})["permissionDecisionReason"])
        edit = {"file_path": os.path.join(self.top, "src/views/v1/ViewForm.tsx"), "old_string": "a", "new_string": "const showDuration = (s: number) => s\n"}
        self.assertIn("formatDuration", self.hook("", "", tool_input=edit)["permissionDecisionReason"])

    def test_guard_lets_pass(self):
        for name, content in (
            ("src/views/new/TeamBadge.tsx", "import { Badge } from '@/components/Badge'\nexport function TeamBadge() { return <Badge/> }\n"),
            ("src/views/new/RemoveBadge.tsx", "import { BadgeStatus } from '@/components/BadgeStatus'\nexport function RemoveBadge() { return <BadgeStatus/> }\n"),
            ("src/views/v9/ViewForm.tsx", "export function ViewForm() { return null }\n"),
            ("src/views/new/StatusTag.test.tsx", "export function StatusTag() { return null }\n"),
            ("src/utils/invoice.ts", "export const totalInvoice = () => 1\n"),
            ("src/utils/helper.ts", "export const secretHelper = () => 1\n"),
            ("notes.md", "function Badge() {}\n"),
        ):
            with self.subTest(name):
                self.assertIsNone(self.hook(name, content))
        self.assertEqual(self.run_script(self.SCRIPT, "--hook", stdin=b"not json"), "", "an error never stops the work")


class Architecture(Seeded):
    def test_links_cycles_and_misplaced(self):
        self.put("tsconfig.json", '{ // comment\n "compilerOptions": {"paths": {"@/*": ["./src/*"]},}\n}')
        self.put("src/shared/a.ts", "import { b } from './b'\nexport const a = b\n")
        self.put("src/shared/b.ts", "import { a } from '@/shared/a'\nexport const b = a\n")
        self.put("src/shared/t.ts", "import type { U } from './u'\nexport type T = U\n")
        self.put("src/shared/u.ts", "import { type T } from './t'\nexport type U = T\n")
        self.put("src/shared/price.ts", "import { order } from '../orders'\nexport const price = order\n")
        self.put("src/orders/index.ts", "import {\n  a,\n} from '@/shared/a'\nimport { price } from '@/shared/price'\nexport const order = () => import('./late')\n")
        self.put("src/orders/late.ts", "\n" * 450)
        out = self.run_script("project-architecture/scripts/structure.py")
        self.assertIn("## Cycles of files (2)", out)
        self.assertIn("2 files: src/shared/a.ts, src/shared/b.ts", out)
        self.assertNotIn("src/shared/t.ts, src/shared/u.ts", out, "types do not make a cycle at run time")
        self.assertIn("The rare side: src/shared/price.ts -> src/orders/index.ts", out)
        self.assertIn("- orders: src/shared/price.ts\n", out)
        self.assertIn("src/orders/late.ts: 451", out)

    def test_python(self):
        self.put("app/__init__.py", "")
        self.put("app/one.py", "from . import two\n")
        self.put("app/two.py", "from app.one import x\n")
        self.assertIn("2 files: app/one.py, app/two.py", self.run_script("project-architecture/scripts/structure.py"))

    @unittest.skipUnless(hasattr(sys, "stdlib_module_names"), "the list of the standard modules needs Python 3.10")
    def test_standard_module_is_not_a_file_of_the_project(self):
        self.put("app/logging.py", "from app import config\n")
        self.put("app/config.py", "import logging\n")
        self.assertIn("## Cycles of files (0)", self.run_script("project-architecture/scripts/structure.py"))

    def test_history_of_a_folder_of_a_repository(self):
        for number in range(5):
            self.put("pkg/a/x.py", "x = %d\n" % number)
            self.put("pkg/b/y.py", "y = %d\n" % number)
            subprocess.run(["git", "add", "-A"], cwd=self.top, check=True)
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", "commit", "-qm", "x"], cwd=self.top, check=True)
        self.assertIn("- a + b: 5 commits", self.run_script("project-architecture/scripts/structure.py", "pkg"))


class Security(Seeded):
    def test_leads_and_no_secret_shown(self):
        key = "AKIA" + "ABCDEFGHIJKLMNOP"
        self.put("src/api.ts", "app.get('/open', (req, res) => {\n  res.send(1)\n})\n" + "\n" * 12 + "app.get('/mine', requireAuth, handler)\n"
                 "db.query(`select * from t where id = ${req.query.id}`)\ndb.query(`select * from ${TABLE}`)\n/x/.exec(name)\n// eval(x)\nfetch(req.query.url)\n"
                 "db.query(`select * from t WHERE name LIKE '%${q}%'`)\ndb.query(`select * from t WHERE kind = '${Kind.A}'`)\nrepo.findOne({ where: { id } })\nrepo.findOne({ where: { id, owner } })\n")
        self.put("src/key.ts", "export const k = '%s'\n" % key)
        self.put("src/migrations/1.ts", "db.query(`drop ${name}`)\n")
        self.put(".env", "A=1\n")
        self.put(".env.example", "A=\n")
        out = self.run_script("project-security/scripts/surface.py")
        self.assertIn("Entries without a visible guard (1)", out)
        self.assertIn("src/api.ts:1  app.get('/open'", out)
        self.assertRegex(out, r"injection in a query \(3\)[^\n]*\n- src/api\.ts:17")
        self.assertRegex(out, r"value inside the text of a query \(1\)[^\n]*\n- src/api\.ts:22  db\.query")
        self.assertRegex(out, r"object found by its identifier alone \(1\)[^\n]*\n- src/api\.ts:24")
        self.assertIn("address given by a user (1)", out)
        self.assertRegex(out, r"No lead: .*command or code executed")
        self.assertIn("src/key.ts:1  cloud key", out)
        self.assertNotIn(key, out)
        self.assertIn("- .env\n", out)
        self.assertNotIn(".env.example", out)


class Weakened(Seeded):
    def test_a_diff_that_lowers_the_checks(self):
        self.put("a.test.ts", "it('one', () => {\n  expect(1).toBe(1)\n  expect(2).toBe(2)\n})\n")
        self.put("gone.test.ts", "it('two', () => { expect(1).toBe(1) })\n")
        self.put("jest.config.js", "module.exports = {\n  branches: 80,\n  lines: 70,\n}\n")
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]
        subprocess.run([*git, "add", "-A"], cwd=self.top, check=True)
        subprocess.run([*git, "commit", "-qm", "one"], cwd=self.top, check=True)
        self.put("a.test.ts", "it.skip('one', () => {\n  expect(1).toBe(1)\n})\n")
        os.remove(os.path.join(self.top, "gone.test.ts"))
        self.put("jest.config.js", "module.exports = {\n  branches: 40,\n  lines: 75,\n}\n")
        self.put("b.ts", "// eslint-disable-next-line\nexport const b = 1\n")
        with tempfile.TemporaryDirectory() as out:
            diff, notes = os.path.join(out, "d.diff"), os.path.join(out, "n.md")
            self.run_script("quality-review/scripts/session-diff.py", "--out", diff, "--base", "HEAD")
            self.run_script("quality-review/scripts/inventory.py", "--diff", diff, "--out", notes)
            with open(notes, encoding="utf-8") as file:
                text = file.read()
        self.assertIn("## Weakened checks (5)", text)
        for line in ("skips tests: a.test.ts:1", "1 fewer assertions: a.test.ts", "deletes a test file: gone.test.ts", "branches: 80 -> 40", "silences a check: b.ts:1"):
            self.assertIn(line, text)


if __name__ == "__main__":
    unittest.main()
