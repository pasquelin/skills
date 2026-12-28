[All the skills](README.md) · [Français](../fr/quality-memory-leaks.md)

# quality-memory-leaks

**Find what your program takes and never gives back.**

## Why

A leak does not show in a test of ten seconds. It stops the service after three days.

## When to use it

- Memory grows, or a program slows down over days.
- There are too many open files, connections or tasks.
- The code creates listeners, timers, caches or graphics buffers.

## What it will do

1. Lists with a script all that the code takes.
2. Follows each one: who owns it, how long, and does each path release it?
3. Measures when reading is not sufficient: a leak grows with the number of repeats.
4. Corrects at the owner, and adds a test that repeats the cycle.

## Examples

| You say | What happens |
|---|---|
| "The memory of my server grows each day" | The leak, its path, and a measure before and after. |
| "Look for leaks in this module" | A list: leaks, limited cases, and doubts to measure. |

## What you get

Each leak with its place, its cause and its proof.

## Limits

- Never says that a program has no leak: it says what was checked.

## What it needs

Python 3.8. Knows JavaScript, TypeScript, Rust, Go, Python, Java, Kotlin, C, C++, C#, Swift and Dart.

[Installation](install.md) · [Instructions read by the agent](../../skills/quality-memory-leaks/SKILL.md)
