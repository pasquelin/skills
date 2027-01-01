[All the skills](README.md) · [Français](../fr/cleanup.md)

# cleanup

**Delete what no longer has a use, without a loss of work.**

## Why

Merged branches, forgotten copies and build files fill the disk and hide what is important.

## When to use it

- After a merge.
- The disk is full.
- Old branches make the project difficult to read.

## What it will do

1. Scans and puts each entry in a class: safe, to ask, or kept.
2. Deletes the safe class, after a second check of each entry.
3. Asks you for the rest in one short list, with sizes and advice.

## Examples

| You say | What happens |
|---|---|
| "Clean up" | Cleans the current project. |
| "/cleanup --all" | All your projects and the machine. |
| "Show me what can be deleted" | A list only. Nothing is deleted. |

## What you get

The space recovered, and what waits for your answer.

## Limits

- Never deletes work that is not saved.
- Asks before it deletes a working copy that holds its own keys or database.
- Never deletes a protected branch or one with an open pull request.

## What it needs

Python 3.8 and git. It deletes merged branches on the server also, when the merge is proved.

[Installation](install.md) · [Instructions read by the agent](../../skills/cleanup/SKILL.md)
