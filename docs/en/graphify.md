[All the skills](README.md) · [Français](../fr/graphify.md)

# graphify

**Turn a project into a map that you can question.**

## Why

In a large project, an AI opens many files to find how two parts are connected. A map gives the answer with less reading.

## When to use it

- You ask how the parts of a project are connected.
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
| "/graphify . --update" | Reads only what changed. |

## What you get

The folder `graphify-out/`, with a page to open in the browser.

## Limits

- Does not invent a relation: a doubt is marked as such.

## What it needs

The `graphifyy` Python package. It is installed at the first use. This skill comes from [Graphify-Labs](https://github.com/Graphify-Labs/graphify).

[Installation](install.md) · [Instructions read by the agent](../../skills/graphify/SKILL.md)
