[All the skills](README.md) · [Français](../fr/quality-flaky-tests.md)

# quality-flaky-tests

**A red test means a defect. A green test means none.**

## Why

When a new try is enough to pass, nobody believes the tests. The real defects then pass too.

## When to use it

- A test passes, then fails, without a change.
- The CI is green only at the second try.
- Tests are skipped, and nobody knows why.

## What it will do

1. Finds the suspect lines and the CI runs that passed only at the second try.
2. Repeats the test and counts the failures.
3. Changes one thing at a time to find the cause: order, time, chance, network, load.
4. Corrects the test, or the product if the defect is there.
5. Repeats again, and gives the rate before and after.

## Examples

| You say | What happens |
|---|---|
| "This test fails sometimes" | Its rate, its cause and the correction. |
| "The CI passes when I start it again" | The tests that change, and why. |
| "Are my new tests stable?" | Each new test, repeated many times. |

## What you get

For each test: failures before and after, and the cause.

## Limits

- Does not hide the problem with a longer wait or a new try.
- A rare failure can still hide: it gives the number of runs.

## What it needs

git and Python 3.8. All test tools. [`gh`](https://cli.github.com) to read the history of GitHub Actions.

[Installation](install.md) · [Instructions read by the agent](../../skills/quality-flaky-tests/SKILL.md)
