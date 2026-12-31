---
name: quality-review
description: Full review, in a loop, of the code that a session or branch changed, with correction of what it finds - duplicates, dead code, weakened tests, simplification, up to 40 % less code, bugs, leaks, documentation. Use it for /quality-review, "revue complète", "review before merging", "check I did not duplicate anything", or when repository rules ask for simplify then code-review. For a whole project, see quality-maintenance. Never pushes, never touches a pull request.
allowed-tools: Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/session-diff.py" *) Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/inventory.py" *) Bash(python3 "${CLAUDE_SKILL_DIR}/../quality-maintenance/scripts/checks.py" *)
---

# quality-review

Result: code with no real defect, no duplicate and no dead code, that looks like the rest of the project. It is as small as it can be without a loss.

Duplicates come first: the tests still pass with them. Only a real defect opens a new round: a reviewer always finds one more unlikely case.

Needs git and Python 3 (`py -3` on Windows). `${CLAUDE_SKILL_DIR}` is the folder of this file. If needed, write the real path.

**Native or not?** If you can call the skills `simplify` and `code-review` (Claude Code), use them. If not (Codex, other agents), read
`references/passes.md`: it replaces them.

Arguments: `--base <commit>` is the start of the work. `--rounds N` is the maximum number of rounds
(default 3). `paths…` limits the review.

Fixed: the result, the limits below and the proof for each finding. The rest is a tested default, not a ceiling. Look also for problems not named here.
Skip no step because code looks clean.

## Limits

- Do not push. Do not open, comment on or merge a pull request. Commit only if the repository rules
  or the user ask.
- The rules of the project (`AGENTS.md`, `CLAUDE.md` or their equivalent) have priority over this text. Read them.
- Default: 4 agents at the same time, with those of the skills. Give an agent the path of a file, not its text.
- Reviewers only read. You run the tests, once per round. Step 2d also tests each cut.
- Keep no notes. If the call of `simplify` or `code-review` is refused, tell the user and stop.

## 1. Write the diff

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/session-diff.py" --out <tmp>/round-1.diff [--base <commit>] [paths…]
```

It holds commits, uncommitted edits and new files, not generated files.

- On `main` or `develop`, the script reads only uncommitted work. Use `--base` if the session made commits.
- More than 60 commits refused: find the real start. Exit code 3: nothing to review, stop.
- Above 1,500 changed lines, write one diff per area and do them in sequence.

## 2. Duplicates and project patterns (round 1 only)

### 2a. Inventory and checks

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/inventory.py" --diff <tmp>/round-1.diff --out <tmp>/inventory.md
python3 "${CLAUDE_SKILL_DIR}/../quality-maintenance/scripts/checks.py" --diff <tmp>/round-1.diff --out <tmp>/checks
```

The first prints the size of the code: keep it for step 2d. It lists new symbols, names that already exist, copies, colours and **weakened checks**. The second runs the scripts of the
specialised skills on the diff, and prints which ones have leads.

Read each report that has leads, and look at them in the code. **Call the skill only if a lead is real**, with the diff and its report, which replaces the first run of its script.
Fix what the diff caused, also the code that it left without a use. Leaks wait for step 3, documentation for step 6. Without the second script, search the code without a use yourself.

**A weakened check is a defect until a reason proves the contrary**: a skipped or deleted test, a silenced error, a lower limit. Put the check back and
correct the cause. If the reason is good, write it in the report.

If `jscpd` is missing, ask once for permission to download it, then add `--npx`. Without it, report it.

### 2b. Reuse and fit

Start one agent that did not write the code. Tell it to follow `${CLAUDE_SKILL_DIR}/references/reuse.md`. Give it the paths of the
repository, the diff, the inventory and the checks, and the request (user, issue). Do not read this file, unless you must do the work alone.

Open each match that it returns. **Always fix a confirmed duplicate**: use the existing code, move all callers, delete the
copy. Fix the fit gaps and the missing points. If a fix goes far beyond the diff, ask first.
**Do not delete new code without a caller if a comment or a test tells its purpose**: report it. Write the diff again.

### 2c. Simplify

First run `session-diff.py --mark <tmp>/before.mark`. Step 2d compares with it.

- **Native:** call `simplify` from this session, not from an agent, with the diff path, the inventory path and "reuse is
  already checked". Up to 150 lines, add "do the passes without agents".
- **Not native:** the brief "Simplify".

Apply useful changes, only in files of the diff, with the same behaviour. Run the narrowest tests.
Write the diff again.

### 2d. The 40 % challenge

Models write more code than the work needs. Each useless line costs maintenance, and tokens at each read.
**Try to remove 40 % of the code that the work added. This is a goal, never a condition.** Lose nothing to reach it: no behaviour, speed, memory or safety.

Skip this step below 50 added lines of code. If not, follow `${CLAUDE_SKILL_DIR}/references/reduce.md`, one time only.
Then write the diff again.

## 3. Bugs and leaks

- **Native:** call `code-review` from this session, with `<level> <absolute diff path>`. The level is `medium` up to
  150 changed lines, `high` above. Always give the level. Do not use `--max-findings`, which stays set for the user, or
  `--comment`, which posts on the pull request.
- **Not native:** the brief "Bugs".

Start one more agent in parallel if the report of `quality-memory-leaks` has leads, or if the diff takes a resource or can make something
grow: listener, timer, cache, task, connection, file, graphics memory. Tell it to follow `${CLAUDE_SKILL_DIR}/references/leaks.md`.
Give it the paths of the diff and the repository.

## 4. Sort the findings

Check each finding in the code. Ask: **which real call, user action or data triggers it?**

| Finding | Sign | Action |
|---|---|---|
| Real defect | You can name the trigger. A rare one counts if it causes a crash, wrong data, a growing leak or a security hole. | Fix the cause. New round. |
| Duplicate | The project does this already. | Always fix. No new round. |
| Theoretical | Nobody can name a real path. | One line in the report. Do not add a guard. |
| Missing test | The code is correct. | Add the test. No new round. |
| Style | The behaviour is correct. | Fix if trivial. No new round. |

A lost connection is rare, not theoretical. In doubt, a serious effect is real, a harmless one is theoretical.
Report a real defect in code that the session did not touch, without a fix.

## 5. Fix, then review only the fixes

Without a real defect, go to step 6. If there is one:

1. Before the fixes, run `session-diff.py --mark <tmp>/round-1.mark`.
2. Fix each defect at its cause. Add a test if the project has tests.
3. Run the narrowest tests for the changed files.
4. Run `session-diff.py --since <tmp>/round-1.mark --out <tmp>/round-2.diff`.
5. Run the inventory on this diff. Check its new symbols yourself.
6. Do step 3 (`medium`, or one agent), then step 4. Do not simplify or reduce again. Ignore findings that you sorted before.

Stop at the first round without a real defect. At the maximum, stop, give the last findings and ask the
user whether to continue. If defects continue, find their common cause and propose to rework it.

## 6. Documentation

Do this once, on the final code. Each new or changed behaviour that a user, an operator or another developer can see must
have its documentation. An internal change needs none.

If the `project-docs` skill is available, call it for this diff only, with the start commit of the work. Give it the documentation
report of step 2a, which replaces the first run of its script. If not: find the page on the subject, correct what became false, and add what is missing, in all its languages.
No documentation at all: add the minimum to the README.
No new round for a text. Run the examples that you write.

## 7. Report

Delete the temporary files. Write in the user's language, in simple words. Remove empty lines, except "Not verified".

```
quality-review: <N> round(s), <clean | stopped at the limit, last fixes not reviewed>
Fixed
- Bugs: <what the user would have seen>
- Leaks: <…>
- Duplicates and dead code: <what was removed, what replaces it>
- Fit with the project, interface: <…>
- Cleanup: <short summary>
- Size: <-N> net lines, <-P %> of the <A> added, or "step skipped, below 50 lines". <below 40 %: what keeps the rest necessary>. <cuts refused or undone, and why>
- Documentation: <pages changed, or why none>
Weakened checks: <put back, or kept with the reason>
New on purpose: <new shared code, closest match that did not fit>
Rare cases left: <file:line, what it takes>
Outside this work: <real defects in code not touched>
Not verified: <tests not run, unproven leaks, copies not checked, files left out, or "nothing">
Reviewers: <native or passes.md>, <count> agents
```
