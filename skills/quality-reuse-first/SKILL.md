---
name: quality-reuse-first
description: Stops duplicates before they are written - searches by purpose the components, hooks, functions and services that a project already has, then installs a guard that refuses a new one near an existing one. Use it before you create one, or for "l'IA recrée toujours des composants", "réutilise l'existant", "évite les doublons", "does this already exist?". For duplicates already in the code, see quality-dead-code.
---

# quality-reuse-first

New code starts with a search. An agent writes again what it did not see, so it must look before it writes.

Fixed: the search before each new shared name, and the reason for each new one. The rest is a tested default, not a ceiling.

## 1. Search

`<skill>` is the folder of this file. On Windows, use `py -3`. Work in the project.

```bash
python3 <skill>/scripts/reuse.py "status label"                    # by purpose, in English words
python3 <skill>/scripts/reuse.py "status label" --kind component   # component, hook, function or type
python3 <skill>/scripts/reuse.py --list                            # what each folder shares, the most used first
```

- Describe the **purpose**, not the name that you want to give. The script knows usual synonyms (modal, dialog), not those of the trade.
- "Nothing near" is not a proof. Try the words of the project, then its installed libraries, then the language itself.
- If `graphify-out/graph.json` exists, ask it too.
- For several needs, search them all before you write the first one.

## 2. Decide

Open the nearest result: its options, its callers, its tests. Take the first line that is true.

| Case | Action |
|---|---|
| It does the work | Use it |
| One option is missing, and the purpose is the same | Add the option **in it**. The present callers do not change |
| It is private to a file or a feature | Move it to the shared folder, then use it in the two places |
| Two existing ones do the work | Use the one with the most users. Report the other |
| It looks similar, but changes for another reason | Write a new one. Similar code is not always a duplicate |
| Nothing | Write a new one, beside the nearest one, with a name that says its purpose |

Do not wrap an existing one only to change its name. Do not add an option that no caller needs.

## 3. Install the guard

A text asks. A check obliges. The script is also a hook of Claude Code and of Codex. Before a file is written, it refuses **one time** a
new component, hook or function that is near an existing one, and gives its place. The second call passes: the agent decides, but it has looked.

Propose it when agents work often in the project. With agreement, follow `references/guard.md`.

## Limits

- The guard compares names, not the code. After the work, `quality-review` finds the copies with other names.
- Ask before you install the guard: it acts on the whole team. Never use the second call to pass without a look.
- Commit and push only if asked. Write no notes file.

## Report

```
Used: <existing code, place>
Extended: <existing code, option added, callers checked>
New: <name, nearest existing one, why it does not fit>
```
