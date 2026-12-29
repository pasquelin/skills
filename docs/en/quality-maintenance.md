[All the skills](README.md) · [Français](../fr/quality-maintenance.md)

# quality-maintenance

**All the maintenance of a project in one pass.**

## Why

Dead code, unstable tests, a slow CI and old documentation grow slowly. Nobody has the time to look at each one.

## When to use it

- You want a regular check, for example each month.
- You want to correct several subjects together.
- You do not know where to start.

## What it will do

1. Starts all the checks together, with scripts.
2. Reads the short summary, and opens only the skills that have work.
3. Gives one table of priorities, and waits for your choice.
4. Corrects one subject at a time, with the tests after each one.
5. Starts the checks again and compares.

## Examples

| You say | What happens |
|---|---|
| "Do the maintenance of the project" | The table of priorities, then the corrections that you accept. |
| "Check-up, without correction" | The table only. |
| "Maintenance: dead code and docs only" | The two subjects. |

## What you get

For each subject: before, after, what was corrected and what is left.

## Limits

- Corrects nothing before your agreement.
- Each subject also has its own skill, for one case.

## What it needs

git and Python 3.8. It uses `quality-dead-code`, `quality-design-system`, `quality-flaky-tests`, `quality-ci-speed`, `quality-memory-leaks`, `project-architecture`, `project-security` and `project-docs`, if they are installed.

[Installation](install.md) · [Instructions read by the agent](../../skills/quality-maintenance/SKILL.md)
