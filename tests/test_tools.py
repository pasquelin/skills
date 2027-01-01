"""Tests of the scripts of agent-mcp-tools, project-setup and agent-skills-update, on small seeded cases."""
import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills")
AUDIT = "agent-mcp-tools/scripts/audit_tools.py"
SETUP = "project-setup/scripts/check_setup.py"


def run(script, *args):
    done = subprocess.run([sys.executable, os.path.join(ROOT, script), *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return done.returncode, done.stdout.decode("utf-8", "replace")


def tool(name, description, fields=(), required=(), **more):
    return {"name": name, "description": description, "inputSchema": {
        "type": "object", "properties": {f: {"type": "string", "description": "a value"} for f in fields}, "required": list(required), "additionalProperties": False}, **more}


# A local MCP server. "old" starts with initialize; "new" refuses it, as since 2026-07-28; "noisy" writes a log on the wrong output.
SERVER = r'''
import json, sys
kind, turn = sys.argv[1], 0
tools = [{"name": n, "description": "Reads one thing of the kind " + n, "inputSchema": {"type": "object"}} for n in ("a", "b", "c")]
if kind == "noisy": print("server started", flush=True)
for line in sys.stdin:
    m = json.loads(line)
    if "id" not in m: continue
    if m["method"] == "initialize":
        r = {"error": {"code": -32601, "message": "unknown"}} if kind == "new" else {"result": {"protocolVersion": "2025-11-25"}}
    elif kind == "new" and "io.modelcontextprotocol/protocolVersion" not in m["params"].get("_meta", {}):
        r = {"error": {"code": -32602, "message": "no version"}}
    else:
        turn += 1
        at = int(m["params"].get("cursor", 0))
        page = {"tools": (tools[::-1] if kind == "old" and turn > 2 else tools)[at:at + 2]}
        if at == 0: page["nextCursor"] = "2"
        r = {"result": page}
    print(json.dumps({"jsonrpc": "2.0", "id": m["id"], **r}), flush=True)
'''


class Tools(unittest.TestCase):
    def setUp(self):
        self.box = tempfile.TemporaryDirectory()
        self.addCleanup(self.box.cleanup)

    def file(self, name, data):
        path = os.path.join(self.box.name, name)
        with open(path, "w", encoding="utf-8") as file:
            file.write(data if isinstance(data, str) else json.dumps(data))
        return path

    def test_defects(self):
        fake = "gh" + "p_" + "a" * 24
        code, out = run(AUDIT, self.file("bad.json", {"result": {"tools": [
            tool("mesh.create", "Creates a new mesh in the scene from a list of points", ["scene_id"], ["scene_id"]),
            tool("mesh.create", "Copies something", []),
            tool("bad name", ""),
            tool("mesh.delete", "Deletes a mesh of the scene for ever", ["mesh_id"], ["mesh_id", "ghost"]),
            tool("scene_read", "Gives the complete state of one scene with its objects", ["scene_id"], ["scene_id"]),
            tool("scene_get", "Gives the complete state of one scene with all its objects", ["scene_id"], ["scene_id"]),
            tool("key", "Use the key " + fake),
        ]}}))
        self.assertEqual(code, 1, out)
        for wanted in ("same-name x1", "name x1", "no-description x1", "required x1", "similar x1", "effect x1", "secret x1"):
            self.assertIn(wanted, out)
        self.assertNotIn(fake, out)

    def test_clean_and_utcp(self):
        code, out = run(AUDIT, self.file("good.json", [tool("mesh_create", "Creates a new mesh in the scene", ["scene_id"], ["scene_id"], outputSchema={"type": "object"})]))
        self.assertEqual((code, "CHECK" in out), (0, False), out)
        code, out = run(AUDIT, self.file("manual.json", {"utcp_version": "1.0.1", "manual_version": "1.0.0", "tools": [
            {"name": "get_weather", "description": "Gives the weather of one city", "inputs": {"type": "object", "properties": {"city": {"type": "string"}}}, "tool_call_template": {"call_template_type": "http"}}]}))
        self.assertEqual(code, 0, out)
        self.assertIn("get_weather.city", out)

    def test_find_and_compare(self):
        old = [tool("mesh_create", "Creates a new mesh in the scene", ["name"]), tool("light_add", "Adds a lamp to the scene", ["name"])]
        new = [tool("mesh_create", "Creates a new mesh in the scene", ["name", "unit"], ["unit"])]
        asked = self.file("asked.json", [{"request": "put a lamp here", "tool": "light_add"}, {"request": "illuminate", "tool": "light_add"}])
        code, out = run(AUDIT, self.file("old.json", old), "--requests", asked)
        self.assertIn("1 of 2 in the first 5", out)
        code, out = run(AUDIT, self.file("new.json", new), "--against", os.path.join(self.box.name, "old.json"))
        self.assertEqual(code, 1, out)
        self.assertIn("removed x1", out)
        self.assertIn("mesh_create.unit", out)

    def test_servers(self):
        server = self.file("server.py", SERVER)
        code, out = run(AUDIT, "--stdio", "--", sys.executable, server, "new")
        self.assertEqual(code, 0, out)
        self.assertIn("protocol: 2026-07-28\n3 tools", out.replace("\r", ""))
        code, out = run(AUDIT, "--stdio", "--", sys.executable, server, "old")
        self.assertIn("ERROR order", out)
        code, out = run(AUDIT, "--stdio", "--", sys.executable, server, "noisy")
        self.assertEqual(code, 2, out)
        self.assertIn("standard output", out)


class Setup(unittest.TestCase):
    def test_project(self):
        with tempfile.TemporaryDirectory() as top:
            def put(name, text):
                path = os.path.join(top, *name.split("/"))
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as file:
                    file.write(text)
            self.assertIn("no-rules", run(SETUP, top)[1])
            same = "".join(f"- The rule number {i} is the same in the two files.\n" for i in range(4))
            put("AGENTS.md", same + "Write clean code.\n" + "word " * 3000)
            put("GEMINI.md", same)
            put("CLAUDE.md", "@AGENTS.md\n@docs/gone.md\n")
            put("package.json", '{"scripts": {"build": "tsc"}}')
            code, out = run(SETUP, top)
            self.assertEqual(code, 1, out)
            for wanted in ("dead-import", "vague", "copy: AGENTS.md and GEMINI.md", "no-test", "no-command", "no-automatic-check"):
                self.assertIn(wanted, out)
            self.assertEqual(out.count("CHECK heavy"), 1, out)
            put("AGENTS.md", "A small shop. Test: `npm test` (3 s).\n")
            put("CLAUDE.md", "@AGENTS.md\n")
            put("GEMINI.md", "@AGENTS.md\n")
            put("package.json", '{"scripts": {"test": "node --test"}}')
            put(".github/workflows/ci.yml", "on: push\n")
            code, out = run(SETUP, top)
            self.assertEqual((code, "CHECK" in out), (0, False), out)


class MapProject(unittest.TestCase):
    """The map of project-audit: what it counts, what it leaves out, and that it writes nothing."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name)
        for name, text in {"src/main.py": "# TODO: later\nx = 1\n", "src/store.py": "y = 2\n" * 40, "tests/test_store.py": "@unittest.skip('later')\ndef test(): pass\n",
                           "node_modules/a/index.js": "z\n" * 500, "docs/adr/001-store.md": "# Why\n", "package.json": "{}\n"}.items():
            path = self.top / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.top), "-c", "user.name=T", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", *args], check=True, stdout=subprocess.DEVNULL)

    def map(self, *args):
        script = Path(__file__).resolve().parent.parent / "skills/project-audit/scripts/map_project.py"
        done = subprocess.run([sys.executable, str(script), str(self.top), *args], stdout=subprocess.PIPE, encoding="utf-8")
        self.assertEqual(done.returncode, 0)
        return done.stdout

    def test_without_git(self):
        found = json.loads(self.map("--json"))
        self.assertEqual(found["code"], {"Python": 44})
        self.assertEqual((found["entries"], found["disabled_tests"], found["marks"]), (["src/main.py"], 1, {"TODO": 1}))
        self.assertEqual((found["decisions"], found["history"]), (["docs/adr/001-store.md"], {}))

    def test_history(self):
        self.git("init", "-q")
        self.git("add", "src", "tests", "package.json")
        self.git("commit", "-qm", "start")
        (self.top / "src/store.py").write_text("y = 3\n" * 40, encoding="utf-8")
        self.git("commit", "-qam", "fix: wrong value")
        first = json.loads(self.map("--json"))["hot"][0]
        self.assertEqual((first["file"], first["changes"], first["fixes"]), ("src/store.py", 2, 1))
        self.top /= "src"
        self.assertEqual(json.loads(self.map("--json"))["hot"][0]["file"], "store.py", "a folder of a repository keeps its history")
        self.top = self.top.parent
        text = self.map()
        self.assertNotIn("example.com", text)
        status = subprocess.run(["git", "-C", str(self.top), "status", "--short"], stdout=subprocess.PIPE, encoding="utf-8").stdout
        self.assertNotIn("graphify", status)
        self.assertEqual(status.split(), ["??", "docs/", "??", "node_modules/"])


class FindData(unittest.TestCase):
    """project-legal: each line is found, or not, by the detector that it names."""

    FOUND = [
        ("personal data in a log", 'console.log("signup", user.email)'),
        ("personal data in a log", 'logger.info(f"sent to {user.email}")'),
        ("personal data in a log", 'log.Printf("user %s", u.Email)'),
        ("personal data in a log", 'Rails.logger.info "login #{user.email}"'),
        ("personal data in a log", '_logger.LogInformation("Login {Email}", user.Email);'),
        ("personal data in a log", 'log.info("user {} logged", user.getEmail());'),
        ("personal data in a log", "console.log(req.body)"),
        ("personal data in a log", "logger.info(\n  'payload',\n  { user },\n)"),
        ("personal data in URL", "fetch(`/confirm?email=${user.email}`)"),
        ("personal data in a token", "jwt.sign({ id, email, name }, secret)"),
        ("error tool with personal data", "Sentry.init({ dsn, sendDefaultPii: true })"),
        ("error tool with personal data", "Sentry.setUser({ email: user.email })"),
        ("sensitive field, to read", "blood_type VARCHAR(3)"),
        ("personal field in a schema", 'public string FirstName { get; set; }'),
        ("personal field in a schema", 't.inet "current_sign_in_ip"'),
        ("consent on by default", "allow_marketing boolean NOT NULL DEFAULT true"),
        ("erasure of a person", "export async function deleteAccount(id) {"),
        ("soft delete", "deleted_at timestamptz"),
        ("US opt-out signal or link", 'if (req.headers["sec-gpc"] === "1") optOut(user);'),
        ("US opt-out signal or link", '<a href="/choices">Do Not Sell or Share My Personal Information</a>'),
        ("tags allowed by default", 'gtag("consent", "default", { ad_storage: "granted" })'),
        ("health record", "patient_mrn text"),
        ("AI content mark", 'import { sign } from "c2pa-node"'),
        ("service: Sentry (errors)", 'import * as Sentry from "@sentry/node"'),
    ]
    SILENT = ['console.error("Failed to build email templates:", err);', 'logger.info("user created", { userId: user.id })',
              'const url = "/search?q=" + q', 'print("doublespacing, emails, long")', "catalog.info(email)",
              "jwt.sign({ sub: id }, secret)", "file_name text", "health_check_url text", "mobile_breakpoint int",
              "// console.log(user.email)", "current text"]

    def scan(self, line, name="models/a.ts"):
        spec = importlib.util.spec_from_file_location("find_data", os.path.join(ROOT, "project-legal/scripts/find_data.py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as stream:
                stream.write(line + "\n")
            result = module.scan(folder)
            return result, module.report(result, 3)

    def test_found(self):
        for signal, line in self.FOUND:
            with self.subTest(line):
                self.assertIn(signal, self.scan(line)[0]["signals"])

    def test_silent(self):
        for line in self.SILENT:
            with self.subTest(line):
                name = "src/a.ts" if "(" in line else "models/a.ts"
                self.assertEqual(dict(self.scan(line, name)[0]["signals"]), {})

    def test_tags_refused_by_default(self):
        signals = self.scan('gtag("consent", "default", { ad_storage: "denied" })')[0]["signals"]
        self.assertNotIn("tags allowed by default", signals)

    def test_env_file_is_never_opened(self):
        self.assertEqual(list(self.scan("KEY=sentry.io", "distribution/.env")[0]["signals"]), ["env file, not opened"])

    def test_no_value_is_printed(self):
        rows = "INSERT INTO users VALUES ('jeanne.martin@mail-perso.fr', '0612345678');"
        result, text = self.scan(rows, "seeds/people.sql")
        self.assertEqual(result["data files"][0]["e-mails not of a test domain"], 1)
        self.assertNotIn("jeanne", text)
        self.assertNotIn("0612345678", text)


class FindSkills(unittest.TestCase):
    """Without the network: GitHub is replaced by a small answer."""

    def setUp(self):
        spec = importlib.util.spec_from_file_location("find_skills", os.path.join(ROOT, "agent-skills-update/scripts/find_skills.py"))
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)

    def call(self, api, *args):
        self.module.api, self.module.run = api, lambda *command, **more: ""
        out, errors, sys.argv = io.StringIO(), io.StringIO(), ["find_skills.py", *args]
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(errors):
            code = self.module.main()
        return code, out.getvalue(), errors.getvalue()

    def test_search(self):
        repo = lambda name, stars: {"full_name": name, "stargazers_count": stars, "default_branch": "main", "pushed_at": "2026-01-02T00:00:00Z", "license": None}
        tree = ["a/review/SKILL.md", "docs/fr/review/SKILL.md", "a/cooking/SKILL.md", "review/README.md"]

        def api(path, raw=False):
            if path.startswith("/search"):
                return {"items": [repo("small/one", 60), repo("big/one", 900), repo("me/mine", 5000), repo("broken/one", 70)]}
            if "broken" in path:
                raise OSError("refused")
            return {"sha": "0123456789abcdef"} if "/commits/" in path else {"tree": [{"path": p, "size": 400} for p in tree]}

        code, text, errors = self.call(api, "search", "review", "--match", "review", "--exclude", "Me/Mine")
        rows = [line for line in text.splitlines() if "SKILL.md" in line]
        self.assertEqual(code or 0, 0)
        self.assertEqual([r.split(" | ")[4] for r in rows], ["big/one", "small/one"], "most stars first, one copy for each repository")
        self.assertTrue(all("NONE" in r and r.endswith("a/review/SKILL.md") for r in rows))
        self.assertIn("broken/one", errors)

    def test_get_is_not_a_skill(self):
        with tempfile.TemporaryDirectory() as top:
            _, text, _ = self.call(lambda path, raw=False: b"---\nname: x\n---\n", "get", "a/b", "main", "../../x/SKILL.md", "--out", top)
            self.assertEqual(Path(text.strip()).parent, Path(top), "stays in the folder")
            self.assertTrue(text.strip().endswith(".txt"), "an agent must not load it")

    def test_mine(self):
        with tempfile.TemporaryDirectory() as top:
            Path(top, "one").mkdir()
            Path(top, "one", "SKILL.md").write_text("---\nname: one\ndescription: >\n  Twelve chars\n  and more\n---\nBody\n", encoding="utf-8")
            _, text, _ = self.call(None, "mine", top)
            self.assertRegex(text, r"one \| 5 \| \d+ \| 0 \| unknown")

    def test_rules(self):
        with tempfile.TemporaryDirectory() as top:
            for name, date in (("new", "2026-12-29"), ("old", "2025-01-02"), ("undated", "")):
                Path(top, name, "references").mkdir(parents=True)
                Path(top, name, "SKILL.md").write_text(f"---\nname: {name}\n---\nBody\n", encoding="utf-8")
                Path(top, name, "references", "a.md").write_text(f"Last check: {date}\nSee https://example.com/{name}.\n", encoding="utf-8")
            Path(top, "new", "NOTICE").write_text("https://github.com/a/b (commit 0123abc, 2026)\n", encoding="utf-8")
            _, text, _ = self.call(None, "rules", top)
            self.assertLess(text.index("2025-01-02 | old/references/a.md | https://example.com/old\n"), text.index("2026-12-29 | new/"))
            self.assertIn("new | a/b | 0123abc", text)
            self.assertNotIn("undated", text)
            self.assertNotIn("old/", self.call(None, "rules", top, "new")[1])

    def test_sources(self):
        """Each project one time, the most changed first. A project that cannot be read is named."""
        def api(path, raw=False):
            if "gone" in path:
                raise OSError("404")
            if "/commits?" in path:
                self.assertIn("since=2026-01-02T03%3A04%3A05%2B01%3A00", path)
                return [{}] * (7 if "busy" in path else 0)
            return {"stargazers_count": 9, "pushed_at": "2026-05-06T00:00:00Z", "license": {"spdx_id": "MIT"}}

        with tempfile.TemporaryDirectory() as top:
            for name, repos in (("one", ("a/quiet", "b/busy")), ("two", ("b/busy", "c/gone"))):
                Path(top, name).mkdir()
                Path(top, name, "NOTICE").write_text("".join(f"- idea, https://github.com/{r} (MIT);\n" for r in repos), encoding="utf-8")
            self.module.api, self.module.run = api, lambda *command, **more: "2026-01-02T03:04:05+01:00" if command[0] == "git" else ""
            out, errors, sys.argv = io.StringIO(), io.StringIO(), ["find_skills.py", "sources", top]
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(errors):
                self.module.main()
        self.assertEqual(out.getvalue().splitlines()[1:], ["7 | 9 | MIT | 2026-05-06 | b/busy | one, two", "0 | 9 | MIT | 2026-05-06 | a/quiet | one"])
        self.assertIn("c/gone", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
