[All the skills](README.md) · [Français](../fr/project-setup.md)

# project-setup

**Give your AI agents good bases, without a waste of tokens.**

## Why

At each session, the agent loads your rule files. Long, copied or false rules cost tokens each time, and the agent makes the same errors again.

## When to use it

- You start a project, or you open an old one to AI agents.
- Agents forget the rules, or use commands that do not exist.
- The rule files became long.

## What it will do

1. Measures what each session loads before the first word.
2. Runs the commands and notes the true ones, with their time.
3. Puts each rule in its place: an automatic check, a short rule, or the documentation.
4. Writes one source, `AGENTS.md`, that the other files import.
5. Compares a small task before and after, when it is possible.

## Examples

| You say | What happens |
|---|---|
| "Optimize my AGENTS.md" | A shorter file, and a table that says where each old rule went. |
| "Prepare this project for AI" | True commands, limits, a quick check, and what waits for your decision. |
| "My agents always make the same error" | Looks for an automatic check in place of one more rule. |

## What you get

Shorter rules, and the number of tokens before and after.

## Limits

- Removes no rule without telling you.
- Installs no hook and changes no permission without your agreement.

## What it needs

Python 3.8.

[Installation](install.md) · [Instructions read by the agent](../../skills/project-setup/SKILL.md)
