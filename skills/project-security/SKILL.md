---
name: project-security
description: Security audit of a whole project you own, with proof, then correction after agreement - access rights on each object, injection, secrets, sessions, uploads, dependencies, CI, AI features, mobile storage. Use it for "audit de sécurité", "est-ce que mon app est sûre", "failles", "OWASP", "secure my API", a leaked key, or before a release. For the changes of one branch, use the security review of your agent. For privacy laws, see project-legal.
---

# project-security

Show what an attacker can really do, on which path, and close it. A list of warnings without a path is noise.

Fixed: the limits, and a complete path for each finding. The rest is a tested default, not a ceiling.

## Limits

- Audit only a project of the user. The audit changes nothing. Correct after agreement.
- **Never attack a real service.** Prove by reading, or by a test on the local machine with invented data.
- Never print a secret: file, line, type. A secret that was in git is public: replace it first, clean the history after.
- Do not send code or results to an outside service. Ask before you install a tool.
- Do not write a working attack for others. A test that fails before the correction and passes after is sufficient.
- Never say "secure". Say what was checked.

## 1. Know what must be protected

In five lines: who uses it, which data or actions would hurt if a stranger had them, who can call what without an account, and which roles exist.
The rest of the audit starts from the worst of these cases.

## 2. Map the surface

`<skill>` is the folder of this file. On Windows, use `py -3`.

```bash
python3 <skill>/scripts/surface.py [project]
python3 <skill>/scripts/surface.py [project] --only "object found by its identifier alone" --detail
```

It gives the probable secrets, the entries, those without a visible guard, the dangerous calls and the weak settings. Each line is a lead.
Read **all** the lines of three groups, with `--only … --detail`: the secrets, the values inside a query, the objects found by their identifier alone.
It does not see a wrong rule in a correct guard: this is step 3, and most serious defects are there.

If they are installed, run them too. They see the history and the known defects of the dependencies:

```bash
gitleaks git --redact .
osv-scanner scan source -r .
semgrep scan --config p/default --metrics off
```

Without them, use the audit of the package manager (`npm audit`, `pip-audit`, `cargo audit`).

## 3. Follow the paths

Read `references/checks.md`: only the parts that exist in the project. Start with **access rights**. For each entry that reads or changes an
object by its identifier, answer: who verifies that this object belongs to this user, on the server, and in which line?

With more than 50 entries, take first those that write, those that give private data, and those that differ from their neighbours. In a list of similar entries, the
one without the common line is often the defect. Say how many you read.

## 4. Refute each finding

1. Who sends what, to which entry, with which account, and what do they obtain? If one part is missing, it is not a finding.
2. Look for the protection elsewhere: global guard, framework, database rule, proxy.
3. Reproduce the serious ones with a local test. Mark each one: **reproduced**, **read** or **to check**.

| Level | Meaning |
|---|---|
| Critical | A stranger or any user obtains data, rights or code of others, today |
| High | The same, with one condition that is probable |
| Medium | It helps another attack, or it needs a rare case |
| Low | A missing second protection |

## 5. Correct

After agreement, from the most serious. Correct the **cause in one shared place** (guard, helper, setting), then search all the entries with the
same defect. Write the test that shows the refused attack. Do not write your own encryption or session: use those of the framework.

Then propose one check for each family of defect: secret scan before the commit, dependency audit in the CI, a test that fails when an entry has no guard.

## Report

    RESULT: 1 critical, 2 high, 4 to check. 62 of 180 entries read.
    1. [Critical, reproduced] Any user can read the invoice of another - src/invoices.ts:41
       Path: a signed-in user calls `invoice(id)` with another id. No line compares the owner.
       Correct: filter by the company of the session in the repository. Test: the other account receives "not found".

Then: what is well protected, what was not read, and the questions for a person: hosting, backups, who has the keys.
