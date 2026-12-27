---
name: graphics-testing
description: Proves that a 3D engine, a renderer, a shader or a scene draws correctly, still and in motion, on the web or on the desktop (WebGPU, WebGL, wgpu, Metal, Vulkan, Direct3D, Unity, Unreal, Three.js, Babylon…). Selects the tests from the change, captures repeatable sequences, compares them as an eye does, and finds ghosting, flicker, unstable shadows, late reflections, LOD jumps and black frames. Shares the graphics card between agents with a queue. Use it after each change of rendering code, before a merge, or when the user asks to test, validate or compare a render ("teste le rendu", "vérifie les ombres"). To find a cause, see graphics-debugging. For speed, see graphics-performance.
---

# graphics-testing

The image is proved correct, still and in motion. A compilation, a unit test or one beautiful image does not prove it.

## What is fixed, and what is not

Fixed: evidence for each result, the four states, the limits below. The steps, tools and numbers are a tested default, not
a ceiling. Use your own judgment. If the project has test scenes, captures or a comparison tool, use them first: they know the
engine. Use the tools of this skill for what is missing.

`<tools>` is the `scripts` folder of this skill. Node 18+, no dependency, all systems. They read PNG files and commands: the
engine can be written in any language.

## 1. Select

Read the diff. List the mechanisms that it touches, and those that use their result. Read `references/matrix.md` for the
tests of each mechanism. Start with the least expensive level, and stop at the first failure:

1. **Without the card**: mathematics, culling, structures, shader compilation (`naga`, `tint`, `glslang`, `dxc`…).
2. **Still image**, then **motion**. Each mechanism that keeps a history, a cache or a level of detail needs motion.
3. **Time and memory**: skills `graphics-performance` and `memory-leak-review`.

No scene shows the mechanism? Make the smallest one that shows it, with a purpose that a number can judge.

## 2. Capture

Read `references/capture.md` for the web and the desktop. In all cases:

- Same time, random seed, camera path, size, quality and frame step. Time comes from the frame number, not from the clock.
- One path contains: reset, movement, an object that hides then uncovers another, a stop, 20 frames of rest, a restart.
- Three sequences: **reference**, **noise** (the reference a second time), **test**. The reference is a slow and exact render, or
  the code before the change, on the same machine and backend.
- Write down the adapter that you really got. A browser without a window often draws on the processor.

**The graphics card has one queue for the whole machine.** Start each job that uses the card through it:

```
node <tools>/gpu.mjs run --label "shadows, agent A" [--urgent] -- <command>
```

Code 75: the turn did not come. Do work without the card, then try again. While you wait, compile, read, write the tests:
start the queue in the background. If the project has its own lock, use that lock inside the job. Capture all that you need in
one job: do not start the engine for each image. Compare after the job: the comparison does not use the card.

## 3. Compare

```
node <tools>/compare.mjs sequence <reference> <test> --noise <noise> --stop <frame> --out <folder>
node <tools>/compare.mjs image <a.png> <b.png> --max 0.02
node <tools>/compare.mjs motion <folder>      # no reference: jumps, frozen and black frames only
node <tools>/compare.mjs still <folder>       # nothing moves: flicker
```

It uses LDR-FLIP, the difference that a person sees, and judges the worst tile of 32 pixels: a small defect disappears in a
mean. The noise gives the limit. **Open the sheet** (reference | test | error): the number says where, the image says what. Look
at three frames, not at the sequence: images cost many tokens.

Without a reference, do not write PASS for ghosting, reflections or shadows. Make one, or write INCONCLUSIVE.

## 4. Prove the test

A test that never failed proves nothing. For a new test, put the defect in on purpose, see FAIL, and take the defect out.
Examples: remove the rejection of the history, shift the shadow grid, delay a buffer by one frame. Do it one time for each new test.

An intended change also gives FAIL. Show the sheet, explain the difference, and ask before you replace a reference.

## Limits

- Never replace a reference to obtain PASS. Never widen a limit without a reason in the report.
- Do not compare two backends or two cards with one reference. Each one has its own.
- Do not stop a job of another agent or a program of the user. Close what you started.
- An off-screen render still uses the card. A software render does not prove the behaviour of a real card.
- Keep no notes file. Images go to a temporary folder, except references that the project keeps.

## Report

One line for each mechanism: **PASS**, **FAIL**, **INCONCLUSIVE** or **NOT RUN**, with the evidence (numbers, frame, sheet).
Then: adapter, backend, size, commit; what the tests do not cover.
