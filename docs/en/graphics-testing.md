[All the skills](README.md) · [Français](../fr/graphics-testing.md)

# graphics-testing

**Prove that a 3D image is right, also when it moves.**

## Why

Many 3D defects are invisible on a fixed image: trails, shadows that tremble, late reflections. A beautiful capture proves nothing.

## When to use it

- After each change of rendering code.
- Before a merge or a release of a 3D engine.

## What it will do

1. Selects the tests from your change.
2. Captures the same path of the camera: reference, second reference, test.
3. Compares as an eye does, and shows the three worst images.
4. Shares the graphics card between agents with a queue.
5. Gives PASS, FAIL, INCONCLUSIVE or NOT RUN for each mechanism.

## Examples

| You say | What happens |
|---|---|
| "Is the render still correct?" | One line for each mechanism, with its evidence. |
| "Check the shadows in motion" | The first wrong frame, the place and an image of the difference. |

## What you get

A verdict for each mechanism, and a sheet: reference, test, difference.

## Limits

- Never replaces a reference to obtain PASS.
- Never stops the job of another agent.

## What it needs

Node 18. Web and desktop engines: the tools read PNG images.

[Installation](install.md) · [Instructions read by the agent](../../skills/graphics-testing/SKILL.md)
