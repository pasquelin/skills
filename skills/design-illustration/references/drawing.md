# Drawing in SVG

An AI places the whole well, but fails on complex shapes and on what hides what ([Chat2SVG](https://arxiv.org/html/2411.16602v2), [LLM4SVG](https://arxiv.org/html/2412.11102v3)).
So: few shapes, a strict order, and eyes on the result.

## Construct

1. Axes first: write the line of the ground, the line of the eyes, and the curve of the pose. Keep their numbers.
2. Large volumes: circle, box, drop. Turn them into **one** closed path with `C` and `S` curves. Few points, placed at the extremes.
3. Joints: a limb starts **inside** the body, under it in the order, never at its edge.
4. Overlap at least twice: it gives depth without perspective. Two edges never just touch: cross clearly or leave space.
5. Small irregularity: angle of 2 to 5 degrees, unequal sizes, no copied pair. Real symmetry looks dead.

## Bodies

| Part | Safe way |
|---|---|
| Proportions | Adult: 7 heads. Friendly character: 3 to 4. Mascot: 2. Keep the number for the set. |
| Pose | One curve from head to foot. Shoulders and hips lean in opposite ways. |
| Hand | A mitten and a thumb, a hand that holds, or a pocket. Five fingers only when the hand is the subject. |
| Face | Eyes at half height of the head. Two dots and a brow say almost all emotions. |
| Animal | Find the two signs that name it: ear and tail of a fox. Exaggerate these. |
| Shape | Round looks soft, square solid, pointed dangerous: a habit, not a law. |

Perspective: one vanishing point, written as a number, or none at all. A flat view is better than a false perspective.

## Recipes

| Effect | SVG |
|---|---|
| Grain | `feTurbulence type="fractalNoise" baseFrequency=".8"`, then `feColorMatrix` to low alpha, over all |
| Trembling line, torn edge | `feTurbulence baseFrequency=".03"`, then `feDisplacementMap scale="4"` |
| Watercolour | Three copies of a shape, opacity 0.35, each with another `seed` in the displacement |
| Hatching, dots | `<pattern>` turned with `patternTransform`, cut by `clipPath` with the shape |
| Printed inks | `style="mix-blend-mode:multiply"`, second ink moved by 4 px |
| Thick and thin | A closed filled path, not a stroke |
| Shadow on a body | The same shape, moved, cut by `clipPath` with the body |
| Glow | `radialGradient` to zero opacity. Avoid a large blur: it is slow. |

- Give `id` a prefix for each file: two SVG in one page share their names.
- Filters change with size and engine. Look at the final size, in a browser. ImageMagick lost inherited lines here, without an error.
- Keep the file light: one decimal, no invisible shape. `svgo` at the end if the project has it, then look again.
