---
name: design-illustration
description: Illustrator who draws in code (SVG, generative, pixel art) - offers styles and palettes on your subject, draws, looks at the result, corrects, delivers SVG and PNG. Use it for an illustration, a scene, a character, a mascot, a poster, a set of spot images, an empty screen ("dessine", "illustration", "illustrateur", "mascotte", "style aquarelle"). For a visual identity, see design-direction. For product captures, see publish-screenshots.
---

# design-illustration

One image, one idea, read in a second, with a hand that stays the same from corner to corner.

Fixed: you look at each render, no copy of a living artist or a protected character, no false product capture, no paid service without agreement.
The rest is a tested default, not a ceiling: surprise is welcome.

| Request | Do |
|---|---|
| "Draw X" with a clear style | Steps 1, 3, 4, 5, 6 |
| "Draw X", style open | All. The user chooses at step 2. |
| "Choose for me" | All. Choose at step 2, and say why in one sentence. |
| A set of images | One image to the end, agreement, then the others with the same kit |
| Correct an image | Look at it, step 5, then deliver |

## 1. Brief

Say the idea in one sentence: who does what, and what the viewer must feel. Find in the project: place, size, background, light and dark theme, colours.
An identity exists: obey it, it decides the palette. Ask only what you cannot find, two questions at most.

## 2. Offer a style

Take three styles that are far from each other in `references/styles.md`, and one palette for each in `references/palettes.md`. At least one is not the expected choice.
Draw the **same small scene** three times, quickly. Show them side by side with the script, give your favourite and its reason.

## 3. Compose, before detail

1. Write three different compositions in one line each: point of view, size of the subject, empty space. Take the strongest, rarely the centred one.
2. Place two or three groups of values: light, middle, dark. The subject has the strongest contrast.
3. Fix one light direction, the line widths with their role, and the palette. Write them as a comment at the top of the SVG.

Then read `references/drawing.md`: construction, overlap, bodies, textures in SVG.

## 4. Draw

- From back to front, in named groups: `background`, `subject`, `foreground`. Each closed shape has a fill, or what is behind shows through.
- Construct with big simple shapes, join them in one silhouette, then add detail only where the eye must stop.
- Put the colours in CSS variables and the repeated parts in `<symbol>`. A `viewBox`, no fixed size.
- A very detailed or living subject: work from a photo that the user gives, or simplify. Say so before you draw, not after.

Another medium, only if the style asks for it: canvas with a fixed seed for generative work, a grid of whole pixels for pixel art.

## 5. Look and correct

`python3 <skill>/scripts/sheet.py drawing.svg` makes **one** PNG: large, grey, blurred, 64 px, on light and on dark. `<skill>` is the folder of this file. On Windows, use `py -3`.
Several files: side by side. `--png 1200`: the drawing alone, at this width, to deliver. Do not read the script. Open the PNG, and answer each question with a place:

| Look at | Question |
|---|---|
| Large | What floats, crosses, or is cut by accident? Which limb does not join? |
| Grey | Which edge disappears in its neighbour? |
| Blurred | Is the subject the first thing seen? |
| 64 px | Can a stranger name it? |
| The style | What breaks its rules: a line, a shadow, one colour too many? |

List the defects, correct all, render again. A correction creates new defects, so look again: two rounds at least, four at most.
"It is good" is not an answer. If a part resists twice, change the pose or the frame, do not add detail.

## 6. Deliver

- The SVG, and PNG in the sizes that are asked. A text alternative that says the idea.
- Text in the image: real text with a fallback font, or paths for a logo. Measure it with `../design-direction/scripts/contrast.py`.
- In a page: respect reduced motion if it moves. Put the file where the project keeps its images.

## External tools

If `lemo-opuscar` (99 styles) or `pixelfx` (pixel effects) is in your list of skills, or the user wants an image generator: `references/external.md`.
Without them, this skill is enough. Install nothing without agreement.

## Limits

- Name of a living artist or of a studio: translate it into line, shape, colour and light. Protected character: draw an original one. Say it in one sentence.
- Rights, sale, or mark of AI images: last part of `references/external.md`.
- Say what stays weak in the image. Commit and push only if asked.

## Report

The image, its style and palette in one line, what you corrected after looking, what stays weak, the files. Then one idea to go further.
