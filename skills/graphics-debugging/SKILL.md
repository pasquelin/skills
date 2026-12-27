---
name: graphics-debugging
description: Finds and corrects the cause of a visible defect in a 3D engine, a shader or a scene, on the web or on the desktop - black screen, ghosting, trails, flicker, unstable or missing shadows, late reflections, LOD jumps, wrong colours, holes, z-fighting, NaN, difference between two cards. Use it when a render is wrong, or after a FAIL of graphics-testing ("écran noir", "ça scintille", "traînées", "les ombres sautent").
---

# graphics-debugging

The first pass that gives a wrong result is found, the cause is corrected there, and a test protects it.

## What is fixed, and what is not

Fixed: proof of the cause before the correction, correction at the cause, proof after. The order below is a tested default, not a
ceiling: if you see the cause at once, prove it at once. The debugging views of the project have priority.

`<tools>` is the `scripts` folder of the skill `graphics-testing`, installed next to this one.

## 1. Make it come back

Smallest scene, fixed frame number, fixed camera. Note the first wrong frame, the place and the adapter. Start each job that
uses the card with `node <tools>/gpu.mjs run --urgent --label "…" -- <command>`. Look at the image yourself, and say what is wrong
in one sentence. Read the errors of validation **first**: they often give the cause.

If it does not come back: time, chance, size, first start, card or driver is a part of the cause. Change one at a time.

## 2. Cut in two

Read `references/symptoms.md` for the probable causes and the quickest test of each one. Then cut:

- **In the frame**: show the output of each pass (depth, normals, motion, shadow, light, before and after the filter). The first
  wrong buffer names the pass. Its inputs are right, its output is wrong.
- **In time**: turn off the history. The defect disappears: it is in the reuse, the rejection or the motion vectors.
  The defect stays: it is in the frame itself.
- **In the code**: `git bisect run` in a separate worktree. The judge is `compare.mjs image` or `sequence`, with `--max` or `--noise`
  (code 0 good, 1 bad). Return 125 if the build
  fails or if the comparison gives another code.
- **In the data**: a constant in place of a texture, of a matrix, of a light.
- **In the machine**: other backend or software render. Correct only there: precision, undefined behaviour, limits, driver.

One change for each test. Put it back after. Write what you expect before you look: a surprise is information.

## 3. Prove the cause

Say: "X makes Y because Z". Then predict a second effect of X and see it, or remove X and see Y disappear. A constant that
hides the defect (larger bias, more blur, stronger rejection) is not a cause.

## 4. Correct and protect

- Correct at the first wrong place, not in the final filter. Look for the same error in the other passes.
- Prove with `graphics-testing`: the path that failed is PASS, the other mechanisms that use this result too. A correction of a
  trail often brings grain or flicker: test both.
- Keep the small scene as a test. It must fail without the correction.
- If the correction costs time, measure it with `graphics-performance`.

## Limits

- Do not replace a reference to hide a defect. Do not leave debugging code or a disabled pass.
- Do not accuse the driver without a minimal case that fails there and passes elsewhere.
- After three corrections that fail, stop: the cause is not the one that you believe. Go back to step 2.
- Do not stop the jobs of others. Write no notes file.

## Report

What was visible, first wrong pass, cause with `file:line`, correction, proof before and after, what was not tested.
