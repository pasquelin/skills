[All the skills](README.md) · [Français](../fr/quality-ci-speed.md)

# quality-ci-speed

**Know quickly if a change is right, without losing a check.**

## Why

A CI of 15 minutes stops the person who waits. Often one step takes most of the time, and nobody measured it.

## When to use it

- The CI is slow or expensive.
- The checks before a push take too long.
- You do maintenance of the project.

## What it will do

1. Measures the last real runs: the wait, the queue, each job and each step.
2. Finds the longest path, the only one that decides the wait.
3. Proposes changes with their gain in seconds.
4. Makes one change at a time and measures again.
5. Proves that each check still exists and can still fail.

## Examples

| You say | What happens |
|---|---|
| "Our CI takes 12 minutes" | Where the time goes, and the largest gain first. |
| "Reduce our GitHub Actions bill" | The work that is useless or done twice. |
| "Did my change make the CI slower?" | The median before and after. |

## What you get

The time and the cost before and after, and the gain of each change.

## Limits

- Never removes a check to win time.
- Pushes and starts runs only with your agreement.

## What it needs

Python 3.8 and [`gh`](https://cli.github.com) for GitHub Actions. For another CI, the agent takes the numbers itself.

[Installation](install.md) · [Instructions read by the agent](../../skills/quality-ci-speed/SKILL.md)
