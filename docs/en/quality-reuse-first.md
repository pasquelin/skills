[All the skills](README.md) · [Français](../fr/quality-reuse-first.md)

# quality-reuse-first

**The AI looks at what exists before it writes something new.**

## Why

An AI writes from the files that it has open. It does not see that a `Badge` exists in another folder, so it makes a second one. Each copy must
then be corrected two times.

## When to use it

- Before you ask for a new component, hook, function or service.
- When the AI often creates components in double.
- One time in each project, to install the guard.

## What it will do

1. Searches by purpose: "status label" finds `BadgeStatus`, also with another name.
2. Decides: use it, extend it, move it to the shared folder, or write a new one with a reason.
3. Installs a guard, if you agree.

## How the guard works

```mermaid
flowchart LR
  A[The AI wants to write StatusTag] --> B{Is something near?}
  B -- no --> C[The file is written]
  B -- yes --> D[Refused one time: see BadgeStatus]
  D --> E[The AI opens BadgeStatus]
  E --> F[It uses or extends it]
  E --> G[It does not fit: second call, with the reason]
```

The guard is a small script. It uses no tokens when nothing is near. If it fails, the work continues.

## Examples

| You say | What happens |
|---|---|
| "Does a date format already exist?" | The existing functions, their place and their number of users. |
| "Install the guard against duplicates" | The hook, a trial that shows a refusal, then your agreement to commit. |

## What you receive

What was used, what was extended, and the reason for each new element.

## What the trial shows

A real interface of 1,000 files, without its written rules. The same requests in new sessions, one time each, with and without the skill (December 2026).

| Request | Without | With |
|---|---|---|
| A button that copies a phone number, small model | 84 lines, all by hand | 45 lines, with the button and the hook of the project |
| A card with initials, small model | New circle by hand | The `Avatar` of the project |
| A card with initials, large model | `Avatar`, but a new time format | `Avatar` and the time format of the project |
| A confirmation dialog, and a complete screen | Reuse already good | No clear difference |

The help is large for a small model and for small requests. A session takes about two times longer. On 300 existing files, the guard refuses 7 %, one time each.

## Limits

- It compares names and purposes, not the code. `quality-review` finds the other copies after the work.
- It does not clean the present duplicates: this is the work of `quality-dead-code`.

## What it needs

Python 3.8 and git. The guard works with Claude Code. The Codex format is supported, but was not tried in a real session.

[Installation](install.md) · [Instructions read by the agent](../../skills/quality-reuse-first/SKILL.md)
