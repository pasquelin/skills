[All the skills](README.md) · [Français](../fr/agent-status.md)

# agent-status

**Know in 20 seconds what your agent did, does now, and still has to do.**

## Why

You often ask the same questions to each agent. It answers from memory, forgets a request, or says "done" without a proof.

## When to use it

- You come back to a session and you no longer know where it is.
- Several agents work at the same time.
- You want to know if the tests and `/quality-review` really passed.

## What it will do

1. Reads the real state: files, commits, pull request, tasks that run.
2. Compares it with each request that you made in the session.
3. Gives a report of 20 lines at most, then continues its work.

## Examples

| You say | What happens |
|---|---|
| "/agent-status" | The complete report. |
| "What is left to do?" | The remaining steps first. |
| "Did you do the /quality-review?" | A clear answer: done, to do again, not run, or unknown. |

## What you get

The mission, what is done, in progress and left, the checks, the state of the code, the problems, and what waits for you.

## Limits

- Changes nothing, and runs no test and no review.
- It speaks for the session where you call it. Call it in each session to follow several agents.
- A review done before the last change of code counts as "to do again".

## What it needs

Nothing. With git, the report is more exact.

[Installation](install.md) · [Instructions read by the agent](../../skills/agent-status/SKILL.md)
