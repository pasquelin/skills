---
name: quality-maintenance
description: Regular maintenance of a whole project in one pass - dead code, duplicates, design system, unstable tests, CI speed, leaks, architecture, security, documentation - with one list of priorities, then corrects what you accept. Use it for "maintenance du projet", "grand ménage du code", "check-up", "remets le projet en état", a monthly check, or several of these subjects. For one subject, use its own skill. For the changes of a branch, see quality-review. For disk space, see cleanup.
allowed-tools: Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/checks.py" *)
---

# quality-maintenance

The project stays healthy: less code, one design, tests that people believe, quick answers, true documentation.

This skill groups the others. A script does all the checks for the price of a short summary. Open a skill **only** when its subject has work to do.

Fixed: agreement before the corrections, one subject at a time, and the limits. The rest is a tested default, not a ceiling.

## 1. Check all

`<skill>` is the folder of this file. On Windows, use `py -3`. Work in the project.

```bash
python3 <skill>/scripts/checks.py --out <tmp> [--only <skill>]…
```

If it says that `jscpd` is missing, ask once for permission to download it, then add `--npx`. Do not read the reports yet.

| Subject | Skill |
|---|---|
| Dead code, duplicates | `quality-dead-code` |
| Components, tokens, custom interface | `quality-design-system` |
| Unstable tests | `quality-flaky-tests` |
| Time and cost of the CI | `quality-ci-speed` |
| Memory and resources | `quality-memory-leaks` |
| Folders, cycles, imports | `project-architecture` |
| Security | `project-security` |
| Documentation | `project-docs` |

## 2. Choose

A number of leads is not a number of defects. Open each report that has leads at its first lines, and check 2 or 3 leads of each kind in the code.
Then give one table and wait:

| Priority | Subject | What is proved, with one example | Gain | Work | Risk |
|---|---|---|---|---|---|

Order: what can break or lie to a user, then what slows the team each day, then what costs at each change. Give at most 7 lines. Say which
subjects are healthy. If the user already asked you to correct all, start with the first line.

## 3. Correct, one subject at a time

1. Start from a clean git state and green tests. Unstable tests come first: they judge all that follows.
2. Call the skill of the subject with its report, which replaces the first run of its script. The skill decides how to prove and correct.
   If it is not installed, say so.
3. Usual order: a serious security defect, tests, dead code, duplicates, architecture, design, leaks, CI, documentation. Do not repair what will be deleted.
4. Finish each subject with green checks and a separate change, so that a person can read it or put it back.

Work alone by default. Give a subject to another agent only if it touches no file of the others. Send it the path of the report, not its text.

## 4. Finish

Start `checks.py` again, and compare the summaries. Then run all the checks of the project once.

## Limits

- Do not correct everything: stop when the next gain is smaller than its risk.
- Do not commit, push, install a tool or change the CI without agreement. Write no notes file.

## Report

```
Subject          Before -> after   Corrected
<…>
Healthy: <subjects without work>
Left: <what, why, gain>
Not verified: <checks not done, or "nothing">
Next time: <a check to install, so that this work does not come back: guard of `quality-reuse-first`, import check>
```
