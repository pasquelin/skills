# The 40 % challenge

Purpose: less code to maintain, and fewer tokens at each read.
A result of 10 % without a loss is a success. A result of 40 % with one loss is a failure. **In doubt, keep the code.**

## 1. Find the cuts

Start one agent that did not write the code. Up to 150 added lines of code (the size of step 2a), do it yourself. Give the paths of the repository and the diff, the
request, the size, and this brief:

> Read the diff, its callers and its tests. The work must do exactly the same with 40 % less added code. Do not edit.
> Start with the design, where the large gains are: how would you write it from zero today?
>
> 1. A simpler design: fewer layers, states, files or steps. Data in a table in place of repeated branches.
> 2. What the project, the language or an installed library does already.
> 3. What nobody asked for: an option, a parameter with one value, an abstraction with one use, a compatibility with nothing.
> 4. A guard against a case that cannot happen. Prove it with the callers. Input from outside can always be wrong.
> 5. Repetition, needless variables, comments that repeat the code.
>
> Return each cut: `file:line`, the replacement, the lines saved, what proves that nothing is lost, the risk. Put the largest gain first.
> Then name the largest blocks that stay, and why.

## 2. Refuse these cuts

| Never lose | Examples |
|---|---|
| Behaviour | a result, an error, a message, an order, a side effect, a public interface, a function that was asked for |
| Speed | a cache, a memo, an index, a batch, parallel calls, lazy loading, an early exit, a stream replaced by a full load |
| Memory | a release, a close, an unsubscribe, a cancel, a limit on a cache or a queue |
| Safety | access rights, a check of outside input, a retry, a timeout, a transaction, a lock, a log that operations use |
| Quality | tests, types, accessibility, translations, a comment that tells why |

Not cuts either: packed lines, short names, dense expressions, a new dependency, code moved elsewhere.
**One exception:** an option or a function can go if this work added it, nobody asked for it, nothing calls it, and it is not published yet.
Name each one in the report, so that the user can ask for it back. In doubt, keep it.

If lines fall and characters do not, the code was only packed: undo it.

## 3. Apply, one cut at a time

1. Find the test that covers the behaviour. If there is none, write it and see it pass on the code **before** the cut. If you cannot, refuse the cut.
2. Make the cut. Do not change an existing test.
3. Run the narrowest tests. If one fails, undo this cut only.
4. If the cut touches a loop, a query, a render, a load or a hot path, compare before and after: calls, queries, renders, copies, complexity. Measure if the project has a way. Slower, or not known: undo.

## 4. Look for losses

The diff of the work does not show what a cut removed from new code. This one does:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/session-diff.py" --since <tmp>/before.mark --out <tmp>/reduction.diff
python3 "${CLAUDE_SKILL_DIR}/scripts/inventory.py" --diff <tmp>/reduction.diff --out <tmp>/reduction.md
```

Exit code 3: nothing changed, stop here. Put back each weakened check.

Start one new agent, which did not propose the cuts. Give it the paths of the repository and `reduction.diff`, the request, step 2 of this file, and this order:
"For each removed line, find what it did and where the new code does it. Return each loss of behaviour, speed, memory or safety, with
`file:line` and the trigger. Do not edit." Put back the old code of each loss that
a real call, user or input can meet, also a rare one. Report the others in one line.

Then run all the tests of the project one time. Write the diff of the work again, and run `inventory.py --diff <diff> --size` for the final size.
The gain is the fall of the added lines, compared with the size of step 2a. The size does not count tests: tell how many lines of tests you added.
