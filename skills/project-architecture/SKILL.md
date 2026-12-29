---
name: project-architecture
description: Gives a project a clear and lasting structure - measures how the folders depend on each other, chooses the simplest shape, moves files in small safe steps, installs a check that refuses forbidden imports and cycles. Use it for "structure du dossier src", "architecture", "réorganise le projet", "code spaghetti", circular imports, where to put a file, or a new project. For duplicates, see quality-dead-code. For a general judgment, see project-audit.
---

# project-architecture

A person finds the code of a function in one place, changes it there, and nothing else breaks.

Fixed: a measure before an opinion, the same behaviour after each move, and agreement on the shape. The rest is a tested default, not a
ceiling. The best structure is the present one, with fewer exceptions: do not import a fashion.

## 1. Measure

`<skill>` is the folder of this file. On Windows, use `py -3`.

```bash
python3 <skill>/scripts/structure.py [project] [--src FOLDER] [--depth 2] [--all]
```

It gives the links between folders, the cycles and what is too large. It also gives the shared files that one folder alone uses, and the folders
that change together. Each line is a lead. Read the rules and the decisions of the project (`AGENTS.md`, ADR, `docs/`): a decision explains many exceptions.

Then take the last three real changes in git. For each one, how many folders did it touch? This is the cost that the structure must lower.

## 2. Judge

| Sign | Meaning | Usual correction |
|---|---|---|
| Two folders need each other | No direction | Move the few files of the rare side |
| A large cycle | No part can change or be tested alone | First write `import type` for each import that is only a type: a few lines can cut it. Then the links that start from low folders |
| Shared files that one feature uses | The feature is in two places | Move them into the feature |
| Folders that change together | One subject cut in two | Group them |
| `utils` with everything | No subject | Divide by subject, not by type |
| A file that is large **and** changes often | Several reasons to change | Divide by reason. Large alone is not a defect |
| The same files in two applications | A missing shared package | `references/shapes.md`, "Several applications" |

## 3. Choose the shape

Read `references/shapes.md`. Give the user **one** recommendation:

- the tree with the role of each folder in one line, and what each one can import;
- where three real files of the project go;
- what does not move, the number of files that move, and the risk.

Keep the names and the rules that the team already knows. Wait for agreement.

## 4. Install the check first

Read `references/enforce.md`. The present defects go in a list that only gets shorter. New code obeys at once. This step alone stops the decline:
if the time is short, stop here.

## 5. Move, in small steps

1. Start from a clean git state and green tests. Tell the user if other branches are open: moves cause conflicts.
2. Take one folder or one feature at a time. The files with the fewest links go first.
3. Use `git mv`, and let the language tool correct the imports. **Move only**: no rename, no rewrite, no correction in the same step.
4. Run the types, the build, the tests and the check. Look also for paths in text: settings, routes, dynamic imports, translations, CI, documentation.
5. Remove the corrected cases from the list. One subject for each commit.

Stop when the next move costs more than it gives. A structure at 90 % that all people understand is better than a perfect one in a branch.

## 6. Write it down

In `AGENTS.md`: where a new file goes, what a folder must not import, and the command of the check. Five lines are sufficient. Remove the old tree.

## Limits

- No change of behaviour, framework or build tool. No new layer or interface for a need that does not exist today.
- Do not move public paths of a library without agreement. Do not touch generated code.
- Commit and push only if asked. Write no notes file.

## Report

Before and after: cycles, links in two directions, misplaced files, folders touched by a typical change. What moved. What stays, and why. What was not verified.
