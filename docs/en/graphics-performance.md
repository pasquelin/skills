[All the skills](README.md) · [Français](../fr/graphics-performance.md)

# graphics-performance

**Make a 3D engine faster, with a measure that proves it.**

## Why

Frames per second hide the short stops. And a gain of 3 % is often only noise.

## When to use it

- The animation is slow or not regular.
- You want to know if an optimization is real.

## What it will do

1. Defines the scene, the target and the machine.
2. Measures alone on the graphics card, several times, before and after in turn.
3. Finds the limit: processor, geometry, pixels or one pass.
4. Accepts a gain only above the noise, with the same image.

## Examples

| You say | What happens |
|---|---|
| "My scene is slow" | What limits it, then one correction at a time, measured. |
| "Is this branch faster?" | The difference, the noise and a verdict. |

## What you get

Before, after, noise, and the state of the image.

## Limits

- Does not reduce the quality without agreement.
- Does not call processor time "GPU time".

## What it needs

Node 18, and the `graphics-testing` skill installed next to it.

[Installation](install.md) · [Instructions read by the agent](../../skills/graphics-performance/SKILL.md)
