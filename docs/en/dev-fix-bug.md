[All the skills](README.md) · [Français](../fr/dev-fix-bug.md)

# dev-fix-bug

**Find the true cause of a defect, correct it, and keep it away.**

## Why

A correction made by chance hides the defect. It comes back later, and it costs more.

## When to use it

- Something crashes or gives a wrong result.
- A test fails. If it fails only sometimes, use [quality-flaky-tests](quality-flaky-tests.md).
- A first correction did not hold.

## What it will do

1. Makes the defect occur with one short command.
2. Cuts the problem in two until the cause is alone.
3. Proves the cause with one trial at a time.
4. Corrects at the cause, and looks for the same error elsewhere.
5. Leaves a test that failed before.

## Examples

| You say | What happens |
|---|---|
| "The app crashes when I open this file" | The cause in one sentence, the correction and its test. |
| "This test fails since yesterday" | Finds the change that broke it, then corrects the cause. |
| "It works on my machine, not on the server" | Compares version, settings, time zone and data. |

## What you get

The cause, the correction, the proof before and after, and what was not checked.

## Limits

- Does not say "corrected" if the defect could not be reproduced.
- Does not disable a test to obtain a green result.

## What it needs

Nothing. The tools of your project are sufficient.

[Installation](install.md) · [Instructions read by the agent](../../skills/dev-fix-bug/SKILL.md)
