[All the skills](README.md) · [Français](../fr/project-architecture.md)

# project-architecture

**A clear `src` folder, and a check that keeps it clear.**

## Why

Without a rule, each file can import each other file. After some months, one change touches ten folders, and nobody knows where a file goes.
A person or an AI then adds a copy, because this is easier.

## When to use it

- The `src` folder is hard to understand, or `utils` contains everything.
- One change breaks another function, or there are circular imports.
- You start a project and want a good structure from the first day.

## What it will do

1. Measures the real links between folders. It does not judge by taste.
2. Proposes one shape, with examples of your files. You decide.
3. Installs a check that refuses new forbidden imports. The present defects wait in a list.
4. Moves the files in small steps, with green tests after each one.
5. Writes five lines in `AGENTS.md`: where a new file goes.

## The words

| Word | Meaning |
|---|---|
| Cycle | File A needs B, and B needs A. You cannot change one alone. |
| Feature | All the code of one subject, for example the orders: screens, requests, types. |
| Shared | Code that at least two features use. |
| Baseline | The list of the present defects. It only gets shorter. |

## The law of all the shapes

```mermaid
flowchart TD
  app[app: start and routes] --> features[features: one folder for each subject]
  app --> shared[shared: common components and tools]
  features --> shared
```

The arrows go in one direction only. `shared` never knows a feature.

## Examples

| You say | What happens |
|---|---|
| "Reorganise my src folder" | The measure, one proposal, then the moves after your agreement. |
| "Why do I have circular imports?" | The files of the cycle, and the link to cut first. |
| "Where do I put this file?" | One place, with the reason. |

## What you receive

The state before and after: cycles, misplaced files, folders touched by a typical change. And what stays to do.

## What the trial shows

The same question on a real project of 1,000 files, one time with and one time without the skill. The two answers were good. With the skill, the answer took 75 seconds and not 106, and cost 30 % less. The largest cycle, 124 files, came from four type imports.

## Limits

- It changes no behaviour and adds no useless layer.
- The links are read in JavaScript, TypeScript, Vue, Svelte and Python. For the other languages, it gives the sizes and the history only.
- Moves cause conflicts with the open branches: it tells you before.

## What it needs

Python 3.8 and git. For the check in JavaScript or TypeScript: `dependency-cruiser`, installed with your agreement.

[Installation](install.md) · [Instructions read by the agent](../../skills/project-architecture/SKILL.md)
