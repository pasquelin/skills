[All the skills](README.md) · [Français](../fr/quality-dead-code.md)

# quality-dead-code

**Less code, the same behaviour.**

## Why

Each project keeps functions that nobody calls. An AI adds copies, because it writes before it searches. Each copy is one more place to correct.

## When to use it

- The same thing exists in several places.
- You do not know if a function or a file is still used.
- You take over a project that an AI wrote quickly.

## What it will do

1. Lists with a script the names without a use, the copies and the twins such as `save_v2`.
2. Searches the functions that do the same thing with other words.
3. Proves each case: a tool does not see a call by name at run time.
4. Gives you the list, then corrects in small batches, with the tests after each one.
5. Starts again, because a removal often leaves other dead code.

## Examples

| You say | What happens |
|---|---|
| "Remove the dead code of this project" | The list with its proofs, then the removal after your agreement. |
| "Do we have duplicates?" | The copies, and which version to keep. |
| "Is `exportCsv` still used?" | Yes or no, with the proof. |

## What you get

Lines and files removed, functions merged, and what was kept with the reason.

## Limits

- Never uses the automatic correction of a tool on the whole project: it can delete a file that is loaded by name.
- Keeps the code in doubt, and says what would decide.

## What it needs

git and Python 3.8. All languages. [`jscpd`](https://github.com/kucherenko/jscpd) finds more copies: it is downloaded only with your agreement.

[Installation](install.md) · [Instructions read by the agent](../../skills/quality-dead-code/SKILL.md)
