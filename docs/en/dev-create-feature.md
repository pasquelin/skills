[All the skills](README.md) · [Français](../fr/dev-create-feature.md)

# dev-create-feature

**From a request to a function that works, and nothing more.**

## Why

An AI likes to add too much, to write again what exists, and to say "finished" without a trial. This skill asks for a proof.

## When to use it

- An issue is ready to build.
- You ask for a function in one sentence.
- A work was started and must be finished.

## What it will do

1. Reads the request, the rules and the nearest similar function.
2. Looks for what exists already, to use it again.
3. Makes a short plan if the work has several steps.
4. Builds the thinnest path that works, then the other cases.
5. Tries it for real, and checks each condition of success.

## Examples

| You say | What happens |
|---|---|
| "Do issue 42" | The function, its tests, and the state of each condition. |
| "Add a CSV export for the accountant" | Uses the existing CSV code, tries a real download, and tells you its choices. |
| "Continue the work on this branch" | Reads what is done, then finishes what is missing. |

## What you get

Code ready for review, the proofs, and the choices made for you.

## Limits

- Adds nothing that you did not ask for.
- Adds no dependency and does not push without agreement.

## What it needs

Nothing. The tools of your project are sufficient.

[Installation](install.md) · [Instructions read by the agent](../../skills/dev-create-feature/SKILL.md)
