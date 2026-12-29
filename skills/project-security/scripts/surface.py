#!/usr/bin/env python3
"""surface: where a project can be attacked. Leads for a security review. No model, no install, no network, reads only.

  surface.py [project] [--only NAME] [--detail]     --only entries|secrets|<name of a group>   --detail: no limit

It gives the entries from outside and those without a visible guard, the dangerous calls, the weak settings, the places of probable
secrets and the security tools that are installed. It never prints the value of a secret. A lead is not a defect: follow the data.
Python 3.8+, git. macOS, Linux, Windows.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from collections import defaultdict

SKIPPED = re.compile(r"(^|/)(node_modules|vendor|third_party|dist|build|target|\.venv|Pods|__generated__|gql)/|\.min\.|\.map$|\.svg$|\.d\.ts$|(^|/)(package-lock\.json|pnpm-lock\.yaml|yarn\.lock|[\w-]+\.lock)$", re.I)
TESTS = re.compile(r"(^|/)(tests?|__tests__|__mocks__|specs?|e2e|fixtures?|testing)/|[._-](test|spec|stories|mock)s?\.[^/]+$|(^|/)test_[^/]+$|Tests?\.(java|cs|kt|swift)$")
CODE = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte", ".py", ".go", ".rs", ".swift", ".kt", ".java", ".cs", ".php", ".rb", ".dart", ".sh")
SETTINGS = (".yml", ".yaml", ".json", ".toml", ".ini", ".conf", ".xml", ".env", ".properties", ".tf", "Dockerfile", ".plist")
MAX_BYTES, LIMIT = 800000, 8
SCRIPT = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte")
ENTRY = [  # (kind, files, rule)
    ("GraphQL", SCRIPT, r"^\s*@(?:Query|Mutation|Subscription)\("),
    ("HTTP", SCRIPT, r"^\s*(?:\w+\.)*(?:app|router|server|api|fastify|\w+Router)\.(?:get|post|put|patch|delete|all)\(\s*['\"`/]"),
    ("HTTP", SCRIPT, r"^\s*@(?:Get|Post|Put|Patch|Delete|All|MessagePattern|SubscribeMessage)\("),
    ("HTTP", ("route.ts", "route.js", "+server.ts", "+server.js"), r"^export\s+(?:async\s+)?(?:function|const)\s+(?:GET|POST|PUT|PATCH|DELETE)\b"),
    ("action", SCRIPT, r"^\s*['\"]use server['\"]"),
    ("HTTP", (".py",), r"^\s*@\w+(?:\.\w+)*\.(?:route|get|post|put|patch|delete|websocket)\("),
    ("HTTP", (".java", ".kt"), r"^\s*@(?:Get|Post|Put|Patch|Delete|Request)Mapping\b"),
    ("HTTP", (".cs",), r"^\s*\[Http(?:Get|Post|Put|Patch|Delete)|\.Map(?:Get|Post|Put|Patch|Delete)\("),
    ("HTTP", (".go",), r"\.(?:HandleFunc|Handle|GET|POST|PUT|PATCH|DELETE)\(\s*\""),
    ("HTTP", (".php",), r"\bRoute::(?:get|post|put|patch|delete|any)\("),
    ("message", SCRIPT, r"\b(?:socket|io|ws|channel|queue)\.(?:on|consume|subscribe)\(\s*(?!['\"](?:error|close|return|open|connect\w*|disconnect|drain|end|ready|ping|pong)['\"])['\"`\w]"),
]
GUARD = re.compile(r"auth|guard|permission|role|login_required|current_user|currentUser|session|signature|verify|policy|protect|acl|secured|preauthorize|middleware|public|captcha|rate.?limit", re.I)
GROUPS = [  # (name, files or None, rule, what to prove)
    ("value inside the text of a query", CODE, r"\b(?:SELECT|WHERE|LIKE|AND|OR|SET|VALUES|IN)\b[^`\n;]{0,160}'%?\$\{(?![A-Z])|\b(?:LIKE|ORDER BY|LIMIT)\s+'?%?\$\{(?![A-Z])|f[\"'][^\n]*\b(?:SELECT|WHERE|LIKE)\b[^\n]*'%?\{", "the most probable injections: read them all"),
    ("object found by its identifier alone", SCRIPT, r"\b(?:findOne|findOneOrFail|findUnique|findFirst|findByPk|findById|findOneBy|delete|update|remove)\w*\((?:[^()\n]{0,40},)?\s*\{?\s*(?:where\s*:\s*)?\{\s*_?(?:id|uuid)\s*(?::[^,{}\n]*)?,?\s*\}", "who verifies the owner? compare with the neighbours"),
    ("injection in a query", CODE, r"\b(?:query|execute|raw|where|andWhere|orWhere|createQueryBuilder)\(\s*(?:`[^`\n]*\$\{(?![A-Z_]+\}|[\w.]*(?:alias|table|column|placeholders)\w*\})|f['\"][^'\"\n]*\{|['\"][^'\"\n]*['\"]\s*(?:\+|%|\.format)\s*[\w(])", "is the value from a user? use parameters"),
    ("command or code executed", CODE, r"(?<![.\w])(?:exec|execSync|spawnSync?|system|popen|shell_exec|passthru)\(\s*(?:`[^`\n]*\$\{|f['\"]|[\w.]+\s*[+,)])|\beval\(|\bnew Function\(|shell\s*=\s*True|\bpickle\.loads?\(|\byaml\.load\((?![^)\n]*Safe)|\bunserialize\(", "can a user choose a part of it?"),
    ("HTML without escape", CODE, r"dangerouslySetInnerHTML|\.innerHTML\s*=|\bv-html\b|\{@html\b|insertAdjacentHTML|\|\s*safe\b|document\.write\(|html_safe|WebView[^\n]*loadData", "cleaned by a library, on which side?"),
    ("address given by a user", CODE, r"\b(?:fetch|axios(?:\.\w+)?|got|request|requests\.\w+|urlopen|http\.Get)\(\s*(?:req|request|input|args|params|body|query|ctx|dto|payload)\b|\bredirect\(\s*(?:req|request|input|params|query)\b", "SSRF or open redirect: a list of allowed hosts"),
    ("file path given by a user", CODE, r"\b(?:readFile|createReadStream|writeFile|sendFile|unlink|open|join|resolve)(?:Sync)?\([^)\n]*\b(?:req|request|input|params|query|filename|originalname)\b", "can `../` leave the folder?"),
    ("weak secret or hash", CODE, r"\bmd5\b|\bsha1\b|createHash\(\s*['\"](?:md5|sha1)|Math\.random\(\)[^\n]*(?:token|secret|code|password|id)|(?:token|secret|code|password|otp)\w*\s*=[^\n]*(?:Math\.random|random\.(?:random|randint))", "used for security, or only for a cache key?"),
    ("token not verified", CODE, r"jwt\.decode\(|jwtDecode\(|decodeJwt\(|algorithms?['\"]?\s*[:=]\s*\[?\s*['\"]none|verify_signature['\"]?\s*[:=]\s*False|ignoreExpiration\s*:\s*true", "is the result trusted on a server?"),
    ("protection switched off", None, r"rejectUnauthorized\s*:\s*false|NODE_TLS_REJECT_UNAUTHORIZED|verify\s*=\s*False|InsecureSkipVerify\s*:\s*true|csrf_exempt|csrf\s*:\s*false|Access-Control-Allow-Origin['\"]?\s*[,:]\s*['\"]\*|\borigin\s*:\s*(?:true|['\"]\*['\"])|webSecurity\s*:\s*false|nodeIntegration\s*:\s*true|contextIsolation\s*:\s*false|DEBUG\s*=\s*True|introspection\s*:\s*true|usesCleartextTraffic=\"true\"", "in production too?"),
    ("whole input saved", CODE, r"\b(?:create|update|save|assign|merge|insert)\(\s*(?:\{\s*\.\.\.)?(?:req\.body|request\.(?:json|data|POST)|body|input|args)\s*[,)}]", "can a user write a field such as `role` or `ownerId`?"),
    ("private data in a log", CODE, r"\b(?:console|logger?|log|logging)\.\w+\([^)\n]*(?:password|passwd|token|secret|authorization|cookie|otp|req\.body|request\.body)", "is the value written, or only its name?"),
    ("secret given to the browser or the app", None, r"\b(?:VITE|NEXT_PUBLIC|EXPO_PUBLIC|REACT_APP|NUXT_PUBLIC)_\w*(?:SECRET|PRIVATE|PASSWORD|ADMIN)\w*|localStorage\.setItem\([^)\n]*(?:token|jwt|session)|AsyncStorage\.setItem\([^)\n]*(?:token|jwt|password)", "all users can read it"),
    ("CI that trusts a stranger", (".yml", ".yaml"), r"pull_request_target|\$\{\{\s*github\.(?:event\.(?:issue|pull_request|comment|review)[\w.]*(?:title|body|ref|label)|head_ref)", "untrusted text or code with secrets"),
]
ENTRANCE = re.compile(r"resolver|controller|route|handler|webhook|/api/|views?\.py|middleware", re.I)
SECRET = [(name, re.compile(rule)) for name, rule in (
    ("private key", r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY"),
    ("cloud key", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b|\bAIza[\w-]{35}\b"),
    ("service token", r"\bgh[pousr]_\w{36,}|\bgithub_pat_\w{60,}|\bsk_live_\w{20,}|\brk_live_\w{20,}|\bxox[abpr]-[\w-]{20,}|\bsk-(?:ant-|proj-)[\w-]{30,}|\bglpat-[\w-]{20}|\bnpm_\w{36}\b"),
    ("address with a password", r"\b[a-z][a-z+]{2,12}://[^\s:/@'\"${}<>]+:(?!password|pass|secret|xxx|\*|\$|<|\{|%)[^\s:/@'\"${}<>]{6,}@(?!localhost|127\.|example)"),
    ("fixed value", r"(?i)\b\w*(?:secret|passwd|password|api_?key|private_?key|access_?token)\w*['\"]?\s*[:=]\s*['\"](?=(?:[^'\"]*\d){3})(?=[^'\"]*[A-Za-z])(?!.*(?:example|changeme|placeholder|dummy|\$\{|<))[A-Za-z0-9+/_=.!@#%^&*-]{16,}['\"]"),
)]
TOOLS = (("gitleaks", "secrets, also in the history"), ("osv-scanner", "known defects of the dependencies"), ("semgrep", "dangerous code"), ("trivy", "images and dependencies"))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", nargs="?", default=".")
    parser.add_argument("--only")
    parser.add_argument("--detail", action="store_true")
    options = parser.parse_args()
    top = os.path.abspath(options.project)
    done = subprocess.run(["git", "-c", "core.quotepath=off", "ls-files", "-co", "--exclude-standard"], cwd=top, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    names = done.stdout.decode("utf-8", "replace").splitlines()
    if not names:
        sys.exit("surface: no file of git here")
    limit = 10 ** 6 if options.detail else LIMIT
    entries, bare, found, secrets = defaultdict(list), [], defaultdict(list), []
    rules = [(name, files, re.compile(rule, re.M)) for name, files, rule, _ in GROUPS]
    doors = [(kind, files, re.compile(rule, re.M)) for kind, files, rule in ENTRY]
    read = 0
    for name in names:
        path = os.path.join(top, name)
        if SKIPPED.search(name) or not name.endswith((*CODE, *SETTINGS)) and "/.env" not in "/" + name:
            continue
        try:
            if os.path.getsize(path) > MAX_BYTES:
                continue
            with open(path, encoding="utf-8", errors="replace") as file:
                text = file.read()
        except OSError:
            continue
        read += 1
        test = bool(TESTS.search(name))
        lines = text.split("\n")
        for kind, rule in SECRET:
            for match in rule.finditer(text):
                if not (test and kind == "fixed value"):
                    secrets.append("%s:%d  %s%s" % (name, text.count("\n", 0, match.start()) + 1, kind, " (test)" if test else ""))
        if test:
            continue
        for kind, files, rule in doors:
            if name.endswith(files):
                for match in rule.finditer(text):
                    at = text.count("\n", 0, match.start() + len(match[0]) - len(match[0].lstrip()))
                    entries[kind].append("%s:%d" % (name, at + 1))
                    if not GUARD.search("\n".join(lines[max(0, at - 4):at + 9])):
                        bare.append("%s:%d  %s" % (name, at + 1, lines[at].strip()[:80]))
        if re.search(r"(^|/)(migrations?|seeds?|seeders)/", name):
            continue
        for group, files, rule in rules:
            if files is None or name.endswith(files):
                for match in rule.finditer(text):
                    at = text.count("\n", 0, match.start())
                    line = lines[at].strip()
                    if not line.startswith(("//", "#", "*", "/*")):
                        found[group].append("%s:%d%s" % (name, at + 1, "  " + line[:110] if group == GROUPS[0][0] else ""))

    def show(title, places, why=""):
        if places:
            print("\n## %s (%d)%s" % (title, len(places), ": " + why if why else ""))
            places = sorted(places, key=lambda p: not ENTRANCE.search(p))  # the files that a stranger reaches first
            print("\n".join("- " + p for p in places[:limit]) + ("\n- and %d more: --detail" % (len(places) - limit) if len(places) > limit else ""))

    print("# Surface: %d files read" % read)
    only = options.only
    if only in (None, "secrets"):
        show("Probable secrets, value not shown", sorted(set(secrets)))
        show("Files of settings that git follows", [n for n in names if re.search(r"(^|/)\.env(\.(?!example|sample|template|dist)[\w.-]+)?$|\.(pem|p12|pfx|jks|keystore|p8)$|(^|/)(id_rsa|id_ed25519)$", n)])
    if only in (None, "entries"):
        print("Entries: " + (", ".join("%s %d" % (k, len(v)) for k, v in entries.items()) or "none recognised: list them yourself"))
        show("Entries without a visible guard", bare, "a guard can be global: check it first")
    for group, _, _, why in GROUPS:
        if only in (None, group):
            show(group, found[group], why)
    if not only:
        print("\nNo lead: " + (", ".join(g for g, _, _, _ in GROUPS if not found[g]) or "none"))
        print("Tools: " + "; ".join("%s (%s): %s" % (t, what, "installed" if shutil.which(t) else "missing") for t, what in TOOLS))


if __name__ == "__main__":
    main()
