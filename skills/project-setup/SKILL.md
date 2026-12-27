---
name: project-setup
description: Prepares a project so that AI agents work well in it from the first minute with few tokens - short rules (AGENTS.md, CLAUDE.md), exact commands, fast tests, automatic checks, permissions, limits for several agents. Measures what each session loads before the first word, finds copied, false or missing rules, and replaces text with a check when a machine can do it. Use it for a new project, a project where agents make the same errors, forget the rules or use too many tokens, or when the user asks to frame, configure or optimize a project for AI ("prépare le projet pour l'IA", "optimise mon AGENTS.md", "cadre mes agents"). For the documentation of people, see project-docs.
---

# project-setup

An agent that knows nothing starts, finds the command, changes the code, and learns in less than one minute if it is wrong.

## What is fixed, and what is not

Fixed: only facts proved in the project, no useful rule lost, agreement before a change that affects the whole team, and the
limits below. The steps are a tested default, not a ceiling. Models improve: a rule that corrects a habit of an old model is now
a cost. Prefer the functions that the tool of the agent already has.

## 1. Measure

`<skill>` is the folder of this file. On Windows, use `py -3`.

```
python3 <skill>/scripts/check_setup.py [project]
```

It gives the tokens loaded at each start, copies between rule files, commands found, checks that run alone, and files that
fill the context. `ERROR` is a fact. `CHECK` needs your decision. Then read the rule files, and the last corrections in the git history: a
same error corrected two times needs a check.

**Run the commands**: install, build, one test, all the tests, format, types. Write down the time and the result. A command that you did not
run is not proved. Ask before a command that uses a paid service, a real account or a lot of the machine.

## 2. Put each thing in its place

| Need | Place | Cost |
|---|---|---|
| A machine can check it (format, types, forbidden import, size) | formatter, linter, test, git hook, CI | none |
| True for all the work, and impossible to guess | `AGENTS.md` at the root | each session |
| True for one folder | rule file of this folder | when the agent works there |
| Long method, sometimes necessary | skill | when it is called |
| Explanation for people | documentation, with a link | when it is read |
| Forbidden or dangerous action | permissions or a hook of the agent tool | none |

A text asks. A check obliges. If a rule has a check, remove the text, or keep one line with the command.

## 3. Write the rules

Keep, in this order:

1. what the project is, in one or two lines;
2. exact commands with their time;
3. limits that must never be crossed;
4. choices that surprise, with their reason;
5. definition of "finished".

Remove what the agent sees alone: list of folders, general advice ("write clean
code"), copy of the README, history.

- One source: `AGENTS.md`. The other files import it (`CLAUDE.md` with one line, `@AGENTS.md`). Two copies become different.
- One rule, one line, one reason if it surprises. Say what to do, not only what is forbidden.
- Aim at less than 1,000 tokens at the root. More is possible if each line changes a decision: remove a line, and ask
  which error comes back.
- **Lose nothing**: list the rules before. After, show for each one its new place, or why it was removed. The user agrees.

Studies: general or automatic rule files raise the cost and do not raise the success (https://arxiv.org/abs/2602.11988). Exact ones are obeyed.

## 4. Make the answer fast

The best rule is a test that answers quickly:

- one command that checks the changed part in some seconds, and one that checks all before the merge;
- a short output: the errors, not 2,000 lines of success. The detail goes to a file;
- a clear error: what, where, how to correct it;
- the same commands for people, agents and the CI. A start from zero with one command.

If the project has no test, propose the smallest one on the path that costs the most when it breaks.

## 5. Several agents

Only if the user works that way: one worktree for each agent, separate ports and data, a limit of heavy jobs, a lock for what is unique
(device, graphics card, database). Say who merges. More agents cost more: use them for independent parts or for a new
look, not for one small task.

## 6. Prove

Give a small real task to an agent without context, before and after: same task, separate copies. Compare success, corrections, tokens,
time. If nothing improves, take the change out. If no trial is possible, say "not proved".

## Limits

- Ask before you install a hook, change the CI, the permissions or a tool version: it affects everybody.
- Do not open the permissions to go faster. No secret in a rule file.
- Do not install a list of skills, plugins or servers "in case". Each one costs at each session. Name those that nobody uses.
- Write no notes file and no diary for the agent.

## Report

Before and after: tokens at the start, time of the quick check, trial. Table of the rules moved or removed. What waits for a decision.
