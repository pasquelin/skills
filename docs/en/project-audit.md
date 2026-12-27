[All the skills](README.md) · [Français](../fr/project-audit.md)

# project-audit

**Understand a project quickly, then know what is really wrong.**

## Why

You take over a project, or you come back to it after months. Reading everything takes days. An AI that audits without method gives fifty weak remarks, and some are false.

## When to use it

- You discover a project and want a clear picture.
- You must decide: buy, continue, rewrite, release.
- You know that something is wrong, but not where to start.

## What it will do

1. Maps the project with a script: languages, entry points, tests, files that change the most.
2. Reads the decisions already taken. A choice that is explained is not a defect.
3. Quick size: stops here, with one page and 5 risks to check.
4. Complete size: looks for defects in several independent readings.
5. Tries to refute each finding, and reproduces the serious ones in a copy.
6. Writes one report: conclusion, strengths, findings, plan, and what was not examined.

## Examples

| You say | What happens |
|---|---|
| "Explain this project to me quickly" | One page: purpose, diagram, strengths, 5 risks to check. |
| "Do a complete audit with a report" | A report file. Each finding has its place in the code, its proof and its correction. |
| "Audit only the security" | The map, then this area only. |

## What you get

One page, or one report file in your language.

## Limits

- Changes nothing in the code.
- Gives no global score and no invented cost.
- Never copies a secret into the report.

## What it needs

Python 3.8. git is useful for the history.

[Installation](install.md) · [Instructions read by the agent](../../skills/project-audit/SKILL.md)
