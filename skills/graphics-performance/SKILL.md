---
name: graphics-performance
description: Measures and improves the speed of a 3D engine, a game, a renderer or a shader, on the web or on the desktop - FPS, CPU and GPU time, stutter, hitches, shader compilation, loading, memory. Use it for slow rendering, its optimization, a performance regression, or to compare the speed of two versions ("ça rame", "optimise le rendu", "mesure le GPU").
---

# graphics-performance

A gain is a number measured on a real card, larger than the noise, with the same image.

## What is fixed, and what is not

Fixed: the measure before and after, the same image, an honest name for each number. The method is a tested default, not a
ceiling: use your own ideas for the cause and for the correction. The benches of the project have priority.

`<tools>` is the `scripts` folder of the skill `graphics-testing`, installed next to this one. Node 18+, all systems.

## 1. Define

Scene, camera path, size, quality, target (for example 8.3 ms at 120 Hz), machine. Use the production build. The scene must show
the problem of the user: an empty scene proves nothing. Ask for the target only if the project does not give one.

## 2. Measure

Export the time of each frame, one number on each line, for each source that you have. Read `references/sources.md` to
obtain GPU times on the web and on the desktop.

```
node <tools>/gpu.mjs run --measure --label "bench reflections" -- <bench that writes the times>
node <tools>/frames.mjs --before a1.txt a2.txt a3.txt --after b1.txt b2.txt b3.txt [--hz 120]
```

- `--measure` waits to be alone on the card. DISTURBED: another program uses the card. Tell the user, and do not conclude.
  Start it in the background: the turn can take 30 minutes. Code 75: no turn, try again later.
- Three runs or more of each version, **alternately** (A B A B A B): heat and frequency then disturb both. Put all the runs in one
  job of the queue.
- Give 60 frames or more for each run: `frames.mjs` leaves out the first 30 (`--skip`). Measure the start separately, because the user feels it.
- No limit of the screen (vsync) for the capacity. With it for the regularity.
- FPS hide the hitches. Read the median, p95, p99 and hitches.

## 3. Find the limit before you optimize

| Test | If the time decreases, the limit is |
|---|---|
| half of the width and height | pixels: shading, overdraw, bandwidth |
| no draw of small or far objects | geometry |
| same frame without the submission to the card | the processor is free: look at the card |
| one pass removed, one at a time | that pass, or what it makes the others wait for |

CPU and GPU work at the same time: a pass that takes 2 ms does not always make the frame 2 ms longer. Correct what is on the
longest path. Do the largest cost first.

## 4. Correct and prove

One change, one measure. Do the measure again after the change, and `compare.mjs sequence` of `graphics-testing` for the image.
Faster with a worse image is a different quality level, not an optimization: tell it, and let the user decide. If the gain is
smaller than the noise, take the change out: complexity without gain is a loss. `PASS` of `frames.mjs` means only "no loss". The word
`faster` proves a gain above 5 % (`--max` changes this limit).

Frequent causes: pipeline or shader created during the play; buffer or texture created at each frame; reading back that waits for
the card; too many passes at full size; format larger than necessary; no culling; same work done two times; state sorted badly.

## Limits

- Never call "GPU time" the time around a submission, or the wait for its end: it contains the processor and the queue.
- No number from a software render. No comparison between two machines.
- Do not stop the programs of the user to have a quiet card. Ask.
- Do not reduce the quality without agreement. Write no notes file. Memory that grows: skill `memory-leak-review`.

## Report

Before, after, noise, runs, machine, backend, commit. The limit found. The image: same or different. What was not measured.
