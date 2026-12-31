[All the skills](README.md) · [Français](../fr/quality-review.md)

# quality-review

**Finish a work: no duplicate, no real defect, less code without a loss, documentation up to date.**

## Why

An AI often writes a helper that already exists, and the tests still pass. One quick review does not see it.

## When to use it

- You finish a function or a work session.
- You want to be sure before a merge.

## What it will do

1. Writes the exact difference of your work.
2. Checks dead code, design, tests and CI, and opens only the skills that have work. Looks for duplicates: each new function must prove that it is necessary. Finds also the weakened checks: a skipped test, a silenced error, a lower limit.
3. Checks that the code follows the habits and the design of the project, and does what you asked.
4. Simplifies, then tries to remove 40 % of the code that the work added. Less code costs less maintenance and fewer tokens.
5. Looks for bugs and leaks, also in the reduced code.
6. Corrects what is real, then reviews only the corrections.
7. Updates the documentation.

## Examples

| You say | What happens |
|---|---|
| "/quality-review" | Reviews the work of the session, in a loop. |
| "Review everything before the merge" | The same for the branch. |
| "/quality-review --rounds 1" | One round only, to spend less. |

## What you get

A report: bugs, leaks, duplicates removed, size of the code before and after, and what was not verified.

## Limits

- Never pushes and never touches a pull request.
- Adds no protection against a case that cannot happen.
- 40 % is a goal, never a condition. A cut that can lose behaviour, speed, memory or safety is refused or undone.
- Does not try the 40 % below 50 added lines of code. On code that is already small, it makes the clear cuts and starts no agent.

## What it needs

git and Python 3.8. It works with any agent. Claude Code uses its native skills `simplify` and `code-review`. Codex and the
other agents use two short passes, supplied with the skill. It uses `quality-memory-leaks` and `project-docs` if they are installed.

[Installation](install.md) · [Instructions read by the agent](../../skills/quality-review/SKILL.md)
