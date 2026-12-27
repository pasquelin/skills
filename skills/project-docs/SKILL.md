---
name: project-docs
description: Writes, checks and updates the documentation of a project for its users and for AI agents - README, guides, reference, diagrams, AGENTS.md or CLAUDE.md. Short, visual, easy to understand from 10 to 70 years old, without loss of information. Finds dead links, commands that do not exist, walls of text, copies, old pages, and new functions that nobody documented. Use it after each new or changed function, or when the user asks for documentation, a README, a guide, a diagram, or says that the docs are old, long or hard to understand ("la doc", "documente", "mets à jour le README").
---

# project-docs

The reader finds the answer quickly, understands it at the first reading, and it is true today.
Each function that a person can see or use has its documentation.

## What is fixed, and what is not

Fixed: true text checked against the product, no information lost, understandable by the reader, and the limits below.
The steps are a tested default, not a ceiling. Use your own judgment and all your abilities. The project's own rules and
documentation tool have priority. If a better form exists for the reader, use it.

## 1. Measure

`<skill>` is the folder of this file. On Windows, use `py -3`.

```
python3 <skill>/scripts/check_docs.py [project] [--diff <commit>]    # links, commands, walls, copies, age
python3 <skill>/scripts/check_docs.py [project] --only wall          # all the cases of one code
```

`--diff` also gives the new settings, options and addresses that no document names. ERROR is a fact. CHECK needs your
judgment: a long sentence can be good. Do not correct a number only to make it disappear.

For one function, read only its code and its pages. Do not read all the documentation.

## 2. Decide what to write

Who reads, and what do they want to do? One page answers one need. Do not mix the four kinds (Diátaxis):

| The reader wants to | Page | Contains |
|---|---|---|
| start | first steps | one path that works, to a visible result |
| do a task | guide | numbered steps, for one purpose |
| know a detail | reference | tables: settings, options, errors, limits |
| understand | explanation | why, how the parts work together, a diagram |

An agent of AI has another need: read `references/for-agents.md` before you touch `AGENTS.md`, `CLAUDE.md` or a similar file.
For a page for people, read `references/for-people.md`. For a diagram, read `references/diagrams.md`.

- A new function changes the page that already speaks about the subject. Create a page only for a new need.
- One fact has one place. The other pages link to it.
- An internal change that nobody sees needs no user page. Write the reason near the code if it is not evident.

## 3. Write

- Put the answer first, then the detail. The first lines of a README tell: what it is, for whom, what it looks like, how to
  start.
- One sentence, one idea: 20 words at most for an instruction, 25 for an explanation. Active voice. Everyday words.
  Explain a technical word at its first use, and use always the same word.
- No wall: 3 to 5 lines for a paragraph. Steps in a numbered list, comparisons in a table, a flow in a diagram.
- Show and tell: an image or a diagram, and the same information in the text.
- Real examples that a person can copy, with the result that they must see.
- Tell what to do when it fails, with the exact message.
- **Lose nothing.** Before you make a page shorter, list its facts (numbers, limits, cases, warnings, reasons). After, find
  each fact again in the page or in the page that it links to. Tell the user which false facts you removed.
- All the languages of the documentation change in the same pass.

## 4. Prove

- Run each command and each example that is safe. Check names, options, default values and limits in the code.
- Do the "first steps" from an empty folder, exactly as they are written.
- Look at the diagrams and the images: a diagram that is not drawn is a wall of code.
- Read the page as a person who does not know the project, or give it to an agent that has no context, with three questions
  that a user would ask. If the answer is wrong or slow to find, correct the page, not the reader.
- Start the script again.

## Limits

- Never describe a function that does not exist. Planned is written "planned". In doubt, look in the code or ask.
- No secret, no personal data, no internal address in a public page. Use invented data.
- Do not change the code to agree with the documentation. If they differ, find which one is right and tell it.
- Do not rewrite a page that is good. Do not delete a page without agreement if it holds unique information.
- Do not translate or change a licence. Write no notes file.

## Report

Pages changed and why, facts removed as false, functions still without documentation, what was not checked.
