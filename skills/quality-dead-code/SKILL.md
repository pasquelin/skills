---
name: quality-dead-code
description: Finds, proves and removes dead code and duplicates in a project or in one change, in any language - unused functions, files, exports and dependencies, copies, a function written again under another name. Use it for "code mort", "doublons", "unused", "duplicate code", "is this still used?", or a project where an AI wrote the same thing several times. For branches and disk space, see cleanup. For interface components, see quality-design-system.
allowed-tools: Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/scan.py" *)
---

# quality-dead-code

Less code, the same behaviour. Each removal has a proof, and each kind of logic has one home.

A tool sees code that nobody names. It does not see a call by name at run time, or two functions with different words and the same
purpose. The script gives the leads. You give the proof and the judgment.

Fixed: the proof before each removal, the limits, and an honest report. The rest is a tested default, not a ceiling.

## 1. Collect the leads

`<skill>` is the folder of this file. On Windows, use `py -3`.

```bash
python3 <skill>/scripts/scan.py [paths…]        # the whole project, or the leads of some folders
python3 <skill>/scripts/scan.py --diff <file>   # a diff of quality-review: what it adds, and what it leaves without a use
```

- If `jscpd` is missing, ask once for permission to download it, then add `--npx`. Without it, the script finds fewer copies.
- If the project has its own tool (`knip`, `vulture`, a compiler warning), run it too, with its settings. Read `references/tools.md` for
  the exact tool of a language, and for unused dependencies.
- For a large project, work folder by folder. Start with the largest copies and the complete files.

## 2. Search what no tool sees

An AI often writes again what exists, with other words. Choose the 5 to 10 subjects that the project repeats the most: dates,
money, names, paths, errors, requests, permissions, storage. For each one, search the verbs and the library calls, and list all
the implementations. If `graphify-out/graph.json` exists, start with it.

Look also for a hand-written version of what the language, the framework or an installed library already does.

## 3. Prove

**Dead?** Search the name in the whole repository, then ask who can call it without writing its name:

| Hidden caller | Look for |
|---|---|
| name built at run time | dynamic `import`, reflection, `getattr`, a registry, a folder that is read |
| framework | route files, decorators, dependency injection, hooks, tests, serialization, migrations |
| another language | IPC, FFI, templates, SQL, shell scripts, CI, `package.json` |
| somebody outside | public package, API, plugin, another repository, a scheduled task |

| Verdict | Sign | Action |
|---|---|---|
| Dead | No caller, and each line of the table above is excluded. | Remove. |
| Only tests use it | The product does not need it. | Remove it with its tests, unless it is a public API. |
| Prepared | A comment, an issue or a flag tells its purpose. | Keep. Report it. |
| Doubt | One hidden caller stays possible. | Keep. Say what would decide. |

`git log -S <name>` tells when the last caller left, and why. Less than some weeks: somebody may be working on it.

**Duplicate?** Ask: if the rule changes, must the two change together?

- Yes: merge. Two versions that already differ hide a bug. Find which one is right before you choose.
- No: keep both. Similar code for two different reasons is not a duplicate.
- Two or three simple lines: keep them. A wrong abstraction costs more than a copy.

## 4. Correct

In a whole project, first give the list with the number of lines won, and wait for agreement. In a review, correct what the diff caused, and
only report the rest.

1. Start from a clean git state and green tests. If no test covers a merge, write one on the present behaviour first.
2. Work in small batches of one kind, in this order: unused imports and symbols, files, dependencies, then merges.
3. For a merge, keep the version with the most users and the best tests. Move **all** the callers, delete the other. No alias, no `_v2`, no
   parameter that only chooses between two old behaviours.
4. After each batch, run the types, the build and the tests. If one is red, put the batch back.
5. Run the script again: a removal often leaves other code without a use. Stop when it gives nothing new.

## 5. Keep it clean

Propose, and install only with agreement:

- the guard of `quality-reuse-first`, which refuses a new copy before it is written;
- without it, one line in the rules of the agents: "Before you create a function, a type or a component, search for it by purpose. Extend it if it exists.";
- the tool of the language in the checks, with the present state as the base, so that only new cases fail. See `references/tools.md`.

## Limits

- Never use an automatic correction (`--fix`) on the whole project: these tools also delete files that are loaded by name.
- Do not touch generated or vendored code, and do not mix a removal with a change of behaviour.
- Do not remove a public API without agreement. Commit and push only if asked. Write no notes file.

## Report

```
Removed: <N lines, N files, N dependencies>
- <what, file:line>: <proof that nobody uses it>
Merged: <what, the version kept, callers moved, differences found>
Kept: <file:line, why>
Not verified: <languages, folders or hidden callers not checked, or "nothing">
```
