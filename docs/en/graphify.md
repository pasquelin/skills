[All the skills](README.md) · [Français](../fr/graphify.md)

# graphify

**Turn a project into a map that you can question.**

## Why

In a large project, an AI opens many files to find how two parts are connected. A map gives the answer with less reading.

## When to use it

- A project already has its map (`graphify-out/`), and you ask how its parts are connected.
- The project mixes code, documents, images and videos.
- Many questions will follow on the same project.

## What it will do

1. Reads the files and finds the elements and their relations.
2. Groups them in communities, and marks what is certain or supposed.
3. Writes an interactive page, a data file and a report in `graphify-out/`.
4. Answers the next questions from the map, without building it again.

## Examples

| You say | What happens |
|---|---|
| "/graphify ." | Builds the map of the current folder. |
| "How does the payment reach the invoice?" | Follows the path in the existing map and quotes the files. |
| "What calls this function?" | Gives the exact lines, from the existing map. |
| "/graphify . --update" | Reads only what changed. |

## What you get

The folder `graphify-out/`, with a page to open in the browser.

## Limits

- Does not invent a relation: a doubt is marked as such.
- Without a map, a simple question gets a simple search. The documents and images of a project can cost many tokens.
- Installs nothing, and sends no document to Google, without your agreement.

## What it needs

The `graphifyy` Python package, version 0.9.140, with `uv` or `pipx`. The skill asks before it installs it. This skill comes from [Graphify-Labs](https://github.com/Graphify-Labs/graphify).

[Installation](install.md) · [Instructions read by the agent](../../skills/graphify/SKILL.md)
