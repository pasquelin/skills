#!/usr/bin/env python3
"""Measure a catalog of tools for AI agents (MCP or UTCP). It calls no tool.

  audit_tools.py catalog.json                         result of tools/list, UTCP manual, or list of tools
  audit_tools.py --stdio [--timeout 20] -- COMMAND    starts a local MCP server and asks for its list, two times
  audit_tools.py ... --requests tests.json            [{"request": "words of a user", "tool": "expected name"}]
  audit_tools.py ... --against old.json               what changed, and what breaks existing agents
  audit_tools.py ... --only CODE                      all the cases of a code
  audit_tools.py ... --save catalog.json              keeps the list that the server gave

A token is counted as 4 characters. Exit code: 0, 1 if there is an ERROR, 2 for an error of use.
Python 3.8+, no dependency. macOS, Linux, Windows.
"""
import argparse
import collections
import json
import math
import queue
import re
import shutil
import subprocess
import sys
import threading

WRITE = re.compile(r"(?:^|[._\-])(?:delete|remove|drop|destroy|purge|erase|reset|overwrite|send|pay|publish|kill)(?=$|[._\-A-Z])")
SECRET = re.compile(r"\b(?:sk-[A-Za-z0-9_\-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|eyJ[\w\-]{10,}\.[\w\-]{10,}\.)")
MODERN = "2026-07-28"


def tokens(value):
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return math.ceil(len(text) / 4)


def words(text):
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    return [w[:-1] if len(w) > 3 and w.endswith("s") else w for w in re.findall(r"[^\W_]+", text.lower())]


def normal(data):
    """The tools of any known form, with the same fields."""
    if isinstance(data, dict):
        data = data.get("result", data)
        data = data.get("tools") if isinstance(data, dict) else data
    if not isinstance(data, list) or not all(isinstance(t, dict) for t in data):
        raise ValueError("no list of tools in this file")
    tools = []
    for raw in data:
        raw = raw.get("function", raw) if raw.get("type") == "function" else raw
        utcp = "tool_call_template" in raw or "inputs" in raw
        tools.append({
            "name": str(raw.get("name", "")),
            "description": raw.get("description") or "",
            "input": raw.get("inputSchema") or raw.get("inputs") or raw.get("input_schema") or raw.get("parameters") or {},
            "output": raw.get("outputSchema") or raw.get("outputs"),
            "annotations": raw.get("annotations") or {},
            "utcp": utcp,
        })
    return tools


class Server:
    """A local MCP server, for its list only."""

    def __init__(self, command, timeout):
        self.timeout, self.number, self.lines, self.meta = timeout, 0, queue.Queue(), None
        command = [shutil.which(command[0]) or command[0], *command[1:]]  # Windows: npx is npx.cmd
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        for line in self.process.stdout:
            self.lines.put(line)
        self.lines.put(None)

    def send(self, message):
        self.process.stdin.write((json.dumps({"jsonrpc": "2.0", **message}) + "\n").encode())
        self.process.stdin.flush()

    def ask(self, method, params):
        self.number += 1
        if self.meta:
            params = {**params, "_meta": self.meta}
        self.send({"id": self.number, "method": method, "params": params})
        while True:
            try:
                line = self.lines.get(timeout=self.timeout)
            except queue.Empty:
                raise ValueError(f"the server did not answer to {method} in {self.timeout} s")
            if line is None:
                raise ValueError(f"the server stopped before its answer to {method}")
            try:
                answer = json.loads(line)
            except ValueError:
                raise ValueError(f"the server writes on the standard output something that is not the protocol: {line[:80]!r}")
            if isinstance(answer, dict) and answer.get("id") == self.number and "method" not in answer:
                return answer

    def start(self):
        client = {"name": "audit-tools", "version": "1"}
        answer = self.ask("initialize", {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": client})
        if "result" in answer:
            self.send({"method": "notifications/initialized"})
            return answer["result"].get("protocolVersion", "?")
        # No start message since 2026-07-28: each request carries the version.
        prefix = "io.modelcontextprotocol/"
        self.meta = {prefix + "protocolVersion": MODERN, prefix + "clientInfo": client, prefix + "clientCapabilities": {}}
        return MODERN

    def list(self):
        found, cursor = [], None
        for _ in range(1000):
            answer = self.ask("tools/list", {"cursor": cursor} if cursor else {})
            if "error" in answer:
                raise ValueError(f"tools/list refused: {answer['error'].get('message')}")
            found += answer["result"].get("tools", [])
            cursor = answer["result"].get("nextCursor")
            if not cursor:
                return found
        raise ValueError("tools/list never ends: more than 1000 pages")

    def stop(self):
        self.process.stdin.close()
        try:
            self.process.wait(3)
        except subprocess.TimeoutExpired:
            self.process.kill()


class Findings:
    def __init__(self):
        self.found = collections.OrderedDict()

    def add(self, level, code, why, case):
        self.found.setdefault((level, code, why), []).append(case)

    def show(self, only):
        for level in ("ERROR", "CHECK", "INFO"):
            for (lv, code, why), cases in self.found.items():
                if lv != level or (only and code != only):
                    continue
                print(f"{level} {code} x{len(cases)}: {why}")
                for case in cases if only else cases[:3]:
                    print(f"    {case}")


def similar(tools):
    """Pairs of tools that an agent can mistake: almost the same words in the description."""
    sets = [set(words(t["description"])) for t in tools]
    where = collections.defaultdict(list)
    for i, s in enumerate(sets):
        for w in s:
            where[w].append(i)
    common = collections.Counter()
    for places in where.values():
        # A word that is everywhere separates nothing.
        if len(places) <= max(20, len(tools) // 10):
            for n, a in enumerate(places):
                for b in places[n + 1:]:
                    common[a, b] += 1
    for (a, b), _ in common.items():
        both, all_ = len(sets[a] & sets[b]), len(sets[a] | sets[b])
        if min(len(sets[a]), len(sets[b])) >= 4 and both / all_ >= 0.8:
            yield tools[a]["name"], tools[b]["name"]


def check(tools, out):
    names = collections.Counter(t["name"] for t in tools)
    for name, count in names.items():
        if count > 1:
            out.add("ERROR", "same-name", "two tools have the same name", name)
    for t in tools:
        name, text, schema = t["name"], t["description"], t["input"]
        if not re.fullmatch(r"[A-Za-z0-9_.\-]{1,128}", name):
            out.add("ERROR", "name", "name outside the rule of MCP (letters, digits, _ - . and 128 characters)", repr(name))
        elif not re.fullmatch(r"[A-Za-z0-9_\-]{1,64}", name):
            out.add("INFO", "name-client", "some model providers refuse a dot, or more than 64 characters", name)
        if not text.strip():
            out.add("ERROR", "no-description", "an agent cannot select it", name)
        elif len(words(text)) < 4:
            out.add("CHECK", "short-description", "does it tell the purpose and the effect?", f"{name}: {text.strip()}")
        elif tokens(text) > 300:
            out.add("CHECK", "long-description", "more than 300 tokens, paid each time the tool is loaded", f"{name}: {tokens(text)}")
        if not isinstance(schema, dict):
            out.add("ERROR", "schema", "the input is not a JSON Schema object", name)
            continue
        fields = schema.get("properties") or {}
        for field in schema.get("required") or []:
            if field not in fields:
                out.add("ERROR", "required", "a required field is not in the schema", f"{name}.{field}")
        for field, rule in fields.items():
            if isinstance(rule, dict) and not rule.get("description") and not rule.get("enum") and "$ref" not in rule:
                out.add("CHECK", "field", "field without description or list of values", f"{name}.{field}")
        if fields and schema.get("additionalProperties") is not False and not any(k in schema for k in ("oneOf", "anyOf", "allOf")):
            out.add("INFO", "open-input", "unknown fields are accepted: an error of spelling stays invisible", name)
        optional = len(fields) - len(schema.get("required") or [])
        if optional > 12:
            out.add("CHECK", "wide", "more than 12 optional fields: is it several tools?", f"{name}: {optional}")
        if not t["output"]:
            out.add("INFO", "no-output", "no output schema: code mode has no types", name)
        snake = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower()
        if WRITE.search(snake) and not t["utcp"] and t["annotations"].get("destructiveHint") is None:
            out.add("CHECK", "effect", "it seems to destroy or send, and no annotation says it", name)
        if WRITE.search(snake) and t["annotations"].get("readOnlyHint") is True:
            out.add("ERROR", "false-read-only", "annotated as read only, but the name says a write", name)
        if SECRET.search(json.dumps([text, schema])):
            out.add("ERROR", "secret", "a key is visible in the catalog", name)
    for a, b in similar(tools):
        out.add("CHECK", "similar", "almost the same description: join them, or tell the difference", f"{a} | {b}")


def compare(old, new, out):
    before, after = ({t["name"]: t for t in tools} for tools in (old, new))
    for name, was in before.items():
        if name not in after:
            out.add("ERROR", "removed", "agents that use it break", name)
            continue
        a, b = was["input"], after[name]["input"]
        fa, fb = a.get("properties") or {}, b.get("properties") or {}
        for field in set(b.get("required") or []) - set(a.get("required") or []):
            out.add("ERROR", "now-required", "older calls are refused", f"{name}.{field}")
        for field in fa:
            if field not in fb:
                out.add("ERROR", "field-removed", "older calls are refused or ignored", f"{name}.{field}")
                continue
            if fa[field].get("type") != fb[field].get("type"):
                out.add("ERROR", "type-changed", "older calls are refused", f"{name}.{field}: {fa[field].get('type')} -> {fb[field].get('type')}")
            lost = [v for v in fa[field].get("enum") or [] if fb[field].get("enum") and v not in fb[field]["enum"]]
            if lost:
                out.add("ERROR", "value-removed", "older calls are refused", f"{name}.{field}: {lost}")
    new_names = [n for n in after if n not in before]
    if new_names:
        out.add("INFO", "added", "new tools", ", ".join(new_names[:8]) + (" …" if len(new_names) > 8 else ""))


def search(tools, requests, out):
    """Word search (BM25) on name, description and fields. It shows what the words of the catalog permit, not what a model does."""
    bags = [collections.Counter(words(t["name"]) * 3 + words(t["description"]) + words(" ".join((t["input"].get("properties") or {})))) for t in tools]
    sizes = [sum(b.values()) for b in bags]
    mean = sum(sizes) / len(sizes)
    known, first, five = {t["name"] for t in tools}, 0, 0
    asked = [r for r in requests if r.get("tool")]
    for r in asked:
        if r["tool"] not in known:
            raise ValueError(f"the requests name an unknown tool: {r['tool']}")
        scores = [0.0] * len(tools)
        for w in set(words(r["request"])):
            holds = sum(1 for b in bags if w in b)
            rare = math.log(1 + (len(tools) - holds + 0.5) / (holds + 0.5))
            for i, b in enumerate(bags):
                if w in b:
                    scores[i] += rare * b[w] * 2.2 / (b[w] + 1.2 * (0.25 + 0.75 * sizes[i] / mean))
        best = [tools[i]["name"] for i in sorted(range(len(tools)), key=lambda i: -scores[i]) if scores[i] > 0][:5]
        first += best[:1] == [r["tool"]]
        five += r["tool"] in best
        if r["tool"] not in best:
            out.add("CHECK", "not-found", "a word search does not give it in the first 5", f"{r['request']!r}: expected {r['tool']}, found {best[:3]}")
    print(f"word search: {first} of {len(asked)} first, {five} of {len(asked)} in the first 5")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", nargs="?")
    parser.add_argument("--stdio", action="store_true")
    parser.add_argument("--timeout", type=float, default=20)
    parser.add_argument("--requests")
    parser.add_argument("--against")
    parser.add_argument("--only")
    parser.add_argument("--save")
    args, command = sys.argv[1:], []
    if "--" in args:
        cut = args.index("--")
        args, command = args[:cut], args[cut + 1:]
    options = parser.parse_args(args)
    if bool(options.file) == bool(options.stdio and command):
        parser.error("give a file, or --stdio -- COMMAND")

    def load(path):
        with open(path, encoding="utf-8-sig") as file:
            return json.load(file)

    out = Findings()
    if options.file:
        raw = load(options.file)
    else:
        server = Server(command, options.timeout)
        try:
            print(f"protocol: {server.start()}")
            raw = server.list()
            if [t.get("name") for t in raw] != [t.get("name") for t in server.list()]:
                out.add("ERROR", "order", "the order of the list changes: the prompt cache of the model is lost", "two calls, two orders")
        finally:
            server.stop()
        if options.save:
            with open(options.save, "w", encoding="utf-8") as file:
                json.dump({"tools": raw}, file, ensure_ascii=False, indent=1)
    tools = normal(raw)
    if not tools:
        print("0 tools")
        return 0
    costs = sorted(((tokens({k: t[k] for k in ("name", "description", "input")}), t["name"]) for t in tools), reverse=True)
    total = sum(c for c, _ in costs)
    print(f"{len(tools)} tools, about {total} tokens if the client loads all of them ({total // len(tools)} for each; names only: {tokens(' '.join(t['name'] for t in tools))})")
    print("largest: " + ", ".join(f"{name} {cost}" for cost, name in costs[:5]))
    groups = collections.Counter(re.split(r"[._\-]", t["name"])[0] for t in tools)
    if len(tools) > 20:
        print("first words: " + ", ".join(f"{g} {n}" for g, n in groups.most_common(10)))
    if len(tools) > 50 or total > 10000:
        out.add("CHECK", "size", "above 50 tools or 10,000 tokens, load on demand. Does the client do it?", f"{len(tools)} tools, {total} tokens")
    check(tools, out)
    if options.against:
        compare(normal(load(options.against)), tools, out)
    if options.requests:
        search(tools, load(options.requests), out)
    out.show(options.only)
    return 1 if any(level == "ERROR" for level, _, _ in out.found) else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        sys.exit(main())
    except (OSError, ValueError, BrokenPipeError) as error:
        print(f"audit_tools: {error}", file=sys.stderr)
        sys.exit(2)
