# Pages for AI agents

Last check: 2026-12-27.

An agent reads `AGENTS.md` (or `CLAUDE.md`, `GEMINI.md`…) at the start of each session. Each line costs each time. A study of
2026 measured it: these files raise the cost by about 20 %, a text made automatically helps little or harms, and a general
view of the repository does not help. Clear instructions are obeyed. https://arxiv.org/abs/2602.11988

## Put in it

- Commands that the agent cannot guess: build, one single test, check of types, start.
- Rules that differ from the habit, each one with its reason in some words.
- Traps that already cost time, and what must never be touched.
- Links with their condition: "Before you change the payment, read `docs/payment.md`". The condition decides if the agent
  opens the page.

## Do not put in it

- What the code, the file names or a tool already tell: tree of folders, list of libraries, style that a linter checks.
- A copy of the documentation. Link to it.
- General advice ("write clean code"), history, praise.
- A method imposed on the smallest detail. Fix the result, the limits and the proof. Models improve: leave them room.

For each line, ask: "without it, would the agent make an error?" If not, remove it. Try to stay under 100 lines.

## One source

- If several tools read the project, keep `AGENTS.md` as the only text. In `CLAUDE.md`, one line is sufficient: `@AGENTS.md`.
- In a large repository, put a small file in the folder that has special rules. The nearest one wins (https://agents.md).
- An instruction that must always be obeyed is safer in a test, a linter or a hook than in a text.

## Make the other pages easy for an agent

The same qualities help people: one subject for each page, precise titles, exact names, complete examples, stable words, text
in addition to images. Do not write "see above" or "as usual": an agent can read only one part. Do not write a second
documentation for AI.
