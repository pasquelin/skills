---
name: claude-full-review
description: Full review of the code that a session or branch changed, in a loop. Removes duplicates of existing code, checks project patterns and design system, runs Claude Code's `simplify`, then finds bugs and leaks with `code-review`, fixes them and reviews the fixes. Any language, any git repository. Use it for /claude-full-review, a full or complete review, "clean up and review before merging", "check I did not duplicate anything", or when repository rules ask for simplify then code-review. For one quick review pass, use code-review. Never pushes, never touches a pull request.
argument-hint: "[--base <commit>] [--rounds N] [paths…]"
allowed-tools: Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/session-diff.py" *) Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/inventory.py" *)
---

# claude-full-review

Result: code with no real defect, no duplicate and no dead code, that looks like the rest of the project.

Duplicates come first. An AI often writes a helper that already exists, and the tests still pass.
Reviewers always find one more unlikely case. Thus only a real defect opens a new round, and nobody
reads the same code twice for the same purpose.

Needs Claude Code, git and Python 3. Optional: `jscpd`, the skills `memory-leak-review` and `project-docs`, a `graphify` graph.

Arguments: `--base <commit>` is the start of the work. `--rounds N` is the maximum number of rounds
(default 3). `paths…` limits the review.

## What is fixed, and what is not

Fixed: the result, the limits below and the proof for each finding.

The steps are a tested default, not a ceiling. Use your own judgment and all your abilities. If you know a
better or cheaper way to get the same proof, use it. Look also for problems that this text does not name.
Numbers of lines, agents and levels are starting points. If a tool named here has a successor, use the
successor. Do not skip a step only because the code looks clean. In the report, tell what you did differently.

## Limits

- Do not push. Do not open, comment on or merge a pull request. Commit only if the repository rules
  or the user ask for it.
- Read `CLAUDE.md` and `AGENTS.md`. They have priority over this text.
- Keep the cost and the machine load low. Default: 4 agents at the same time, with those of the skills.
- Reviewers only read. You run the tests, once per round.
- Keep no notes between runs. Put everything in the report.
- If a skill call is refused, tell the user and stop. A review by hand finds less.

## 1. Write the diff

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/session-diff.py" --out <tmp>/round-1.diff [--base <commit>] [paths…]
```

Give this file to the reviewers, not "the current diff", which can contain the work of others. It
contains commits, uncommitted edits and new files, without generated files.

- On `main` or `develop`, the script reads only uncommitted work. Use `--base` if the session made commits.
- If it refuses more than 60 commits, find the real start.
- Exit code 3: there is nothing to review. Tell the user and stop.
- Above 1,500 changed lines, write one diff per area and do the areas in sequence. Group small areas.

## 2. Duplicates and project patterns (round 1 only)

### 2a. Inventory

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/inventory.py" --diff <tmp>/round-1.diff --out <tmp>/inventory.md
```

It lists new symbols, names that already exist, copies and hand-written colours. If `jscpd` is
missing, ask the user once for permission to download it, then add `--npx`. Without permission, continue
and tell it in the report.

### 2b. Reuse and fit

Start one agent that did not write the code. Give it this brief, and add what you know of the project:

> Check that new code repeats nothing and fits its project. Repository: `<repository>`. Read `<diff>` and
> `<inventory>`. Do not edit. Do not run tests or builds.
>
> **Reuse.** Give a verdict for each new symbol. Look also for new logic inside existing functions.
> Search by purpose: synonyms, library or platform calls, words in comments, shared folders, installed
> libraries. If `graphify-out/graph.json` exists, start with `graphify query "<purpose>"`, then check the
> code, because the graph can be old. Open the closest match before you decide.
> - `REUSE path:line`: it does this already. Show the call.
> - `EXTEND path:line`: a small change covers both, without many options.
> - `MERGE`: the diff contains it twice.
> - `NEW`: give your searches, the closest match and why it does not fit.
>
> Similar code that changes for different reasons is not a duplicate. Tests can repeat, but must not
> rebuild a helper of the test kit.
>
> **Fit.** Read the project rules and the 2 or 3 closest existing files. Report differences in placement,
> layers, names, errors, state, data access, types and tests. For an interface, check shared
> components, design tokens, states (loading, empty, error, disabled), accessibility and translations.
> Compare with the project, not with your preference.
>
> Return a table: symbol, verdict, evidence. Put obvious `NEW` symbols on one line. Then list the fit
> gaps: `file:line` and the example to follow. Add any other serious problem that you see.

Open each match. **Always fix a confirmed duplicate**: use the existing code, move all callers, delete the
copy. Fix the fit gaps. If a fix goes far beyond the diff, ask the user first. Write the diff again.

### 2c. `simplify`

Call the Skill tool with `simplify` from this session, not from an agent. Give it the diff path, the
inventory path and "reuse is already checked". Up to 150 changed lines, add "do the passes without agents".

Apply useful changes, only in files of the diff, with the same behaviour. Run the narrowest tests.
Write the diff again.

## 3. Bugs and leaks

Call the Skill tool with `code-review` from this session, with `<level> <absolute diff path>`. The level is
`medium` up to 150 changed lines, `high` above. Always give the level. Do not use `--max-findings`, which
stays set for the user, or `--comment`, which posts on the pull request.

If the diff takes a resource or can make something grow, start one more agent in parallel. Examples:
listener, subscription, timer, cache, global collection, task, thread, connection, file, native or
graphics memory. Brief:

> Read `<diff>`. The code is in `<repository>`. If the `memory-leak-review` skill is available, call it with
> `--diff <diff>` and stop before its steps 3 and 4. If not, find the owner and the release line of each
> resource. Check each path to it: error, early return, cancellation, late arrival. Find collections
> that only grow. Do not edit or measure. Return `file:line`, the path, what repeats it, the fix.

## 4. Sort the findings

Check each finding in the code. Ask: **which real call, user action or data triggers it?**

| Finding | Sign | Action |
|---|---|---|
| Real defect | You can name the trigger. A rare one counts if it causes a crash, wrong data, a growing leak or a security hole. | Fix the cause. New round. |
| Duplicate | The project does this already. | Always fix. No new round. |
| Theoretical | Nobody can name a real path. | One line in the report. Do not add a guard. |
| Missing test | The code is correct. | Add the test. No new round. |
| Style | The behaviour is correct. | Fix if trivial. No new round. |

A missing file, a lost connection or a cancelled request is rare, not theoretical. In doubt, a serious
effect is real and a harmless effect is theoretical.
Report a real defect in code that the session did not touch. Do not fix it.

## 5. Fix, then review only the fixes

Without a real defect, go to step 6. If there is one:

1. Run `session-diff.py --mark <tmp>/round-1.mark`.
2. Fix each defect at its cause. Add a test if the project has tests.
3. Run the narrowest tests for the changed files.
4. Run `session-diff.py --since <tmp>/round-1.mark --out <tmp>/round-2.diff`.
5. Run the inventory on this diff. Check its new symbols yourself.
6. Do step 3 with `medium`, then step 4. Do not run `simplify`. Ignore findings that you sorted before.

Stop at the first round without a real defect. At the maximum, stop, give the last findings and ask the
user whether to continue. If defects continue to appear, find their common cause and propose to rework it.

## 6. Documentation

Do this once, on the final code. Each new or changed behaviour that a user, an operator or another developer can see must
have its documentation: function, screen, setting, option, address, error, limit.

If the `project-docs` skill is available, call it for this diff only, with the start commit of the work. If not: find the page
that speaks about the subject, correct what became false, and add what is missing, in all its languages. Keep it short.
If the project has no documentation, add the minimum to the README. An internal change needs none: say it in the report.
Do not open a new round for a text. Run the examples that you write.

## 7. Report

Delete the temporary files. Write in the user's language, in simple words. Remove empty lines, but keep
"Not verified".

```
claude-full-review: <N> round(s), <clean | stopped at the limit, last fixes not reviewed>
Fixed
- Bugs: <what the user would have seen>
- Leaks: <…>
- Duplicates: <what was removed, what replaces it>
- Fit with the project: <…>
- Cleanup: <short summary>
- Documentation: <pages changed, or why none>
New on purpose: <new shared code, closest match that did not fit>
Rare cases left: <file:line, what it takes>
Outside this work: <real defects in code not touched>
Not verified: <tests not run, unproven leaks, copies not checked, files left out, or "nothing">
Agents used: <count>
```
