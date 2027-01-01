---
name: graphify
description: "Builds, updates and questions a knowledge graph of a project (code, docs, papers, images, videos). Use it for /graphify, to build or update a graph, or for a question about a project that already has graphify-out/. Without a graph, search the code directly for a simple question. For a report on a project, see project-audit."
---

# /graphify

Turn any folder of files into a navigable knowledge graph with community detection, an honest audit trail, and three outputs: interactive HTML, GraphRAG-ready JSON, and a plain-language GRAPH_REPORT.md.

## What You Must Do When Invoked

If the user invoked `/graphify --help` or `/graphify -h` (with no other arguments), print the code block of the `## Usage` section of `references/usage.md` verbatim and stop. Do nothing else.

**Fast path — existing graph:** first check whether `graphify-out/graph.json` exists in the **current working directory**. If it exists AND the request is a question about the project, NOT an explicit rebuild (`--update`, `--cluster-only`, `--force`, or a bare path/URL): jump straight to `## For /graphify query`. Do not run detect. Do not ask the user to narrow.

**No graph, and the user did not type `/graphify`:** answer one targeted lookup with a plain text search, and mention that a graph can be built. Propose a graph for many questions, a large or unfamiliar corpus, or links that a text search cannot see. Code costs no model tokens; docs, papers and images can cost tens of thousands.

If no path was given, use `.` (current directory). Do not ask the user for a path.

**To build a graph** (`/graphify`, a path or URL, `--force`): read `references/build.md` and follow it. It contains Steps 0 to 9 and Parts A to C that the other files name. It says when to read `references/semantic.md`. A GitHub URL starts at Step 0.

## For /graphify query

For a precise structural lookup, use the terse commands. Each prints a few `file:line` lines:

- `graphify def NAME` — where NAME is defined (`Class.method` or `FILE:NAME` picks one of several)
- `graphify callers NAME` / `graphify callees NAME` — call sites into / out of NAME
- `graphify callers NAME --depth 3` — callers of callers ("what breaks if X changes")
- `graphify chain FROM TO` — the call path from FROM down to TO
- `graphify importers FILE_OR_MODULE` — files that import it
- `graphify tests NAME` — test files that exercise NAME
- `graphify outline FILE` — a file's symbols with line numbers, instead of reading the whole file

`callers` ends with "rg agrees" or lists the call lines the graph has no edge for, so do not grep again to confirm, except if it says that rg is not installed. Use a text search for literal strings, config values and comments.

For a broad question about how a feature spans many files, and for `/graphify path` and `/graphify explain`, read `references/query.md`: it expands the question with the words of the graph, then runs `graphify query`. Answer using only what the graph output contains, and quote `source_location` when citing a specific fact.

If a command is unknown or `graphify` is missing, the package is absent or older than this skill. Do Step 1 of `references/build.md` (it asks before it installs). If the user refuses, use `references/query-fallback.md`.

## Other commands

Before a block that reads `graphify-out/.graphify_python` or `graphify-out/.graphify_root`, do Step 1 of `references/build.md` if this file is missing, or if the block fails on an import.

| Request | Read |
|---|---|
| `--update`: re-extract only new or changed files | `references/update.md` |
| `--cluster-only`: rerun clustering on the existing graph | `references/cluster-only.md` |
| `/graphify add <url>`, `--watch` | `references/add-watch.md` |
| commit hook, or graphify in the project's CLAUDE.md, only if the user asks | `references/hooks.md` |

## Honesty Rules

- Never invent an edge. If unsure, use AMBIGUOUS.
- Never skip the corpus check warning.
- Always show token cost in the report.
- Never hide cohesion scores behind symbols - show the raw number.
- Never run HTML viz on a graph with more than 5,000 nodes without warning the user.
