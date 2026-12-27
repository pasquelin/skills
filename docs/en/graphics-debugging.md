[All the skills](README.md) · [Français](../fr/graphics-debugging.md)

# graphics-debugging

**Go from a wrong 3D image to its true cause.**

## Why

A blur or a larger margin can hide a 3D defect. It comes back later, elsewhere.

## When to use it

- Black screen, trails, flicker, missing shadows, wrong colours.
- The image is right on one card and wrong on another.

## What it will do

1. Makes the defect come back in the smallest scene.
2. Finds the first wrong step of the frame.
3. Proves the cause before the correction.
4. Corrects there, and keeps the scene as a test.

## Examples

| You say | What happens |
|---|---|
| "The shadows jump when the camera moves" | The first wrong step, the cause and the correction. |
| "The screen is black" | The errors of the graphics card first, then the frame cut in two. |

## What you get

The cause with its place in the code, and the proof before and after.

## Limits

- Does not accuse the driver without a minimal case.
- Does not hide a defect with a filter.

## What it needs

Node 18, and the `graphics-testing` skill installed next to it.

[Installation](install.md) · [Instructions read by the agent](../../skills/graphics-debugging/SKILL.md)
