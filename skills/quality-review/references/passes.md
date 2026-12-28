# The two passes, without native skills

Give each brief to a new agent that did not write the code. Replace `<diff>` and `<repository>`. If you cannot start
an agent, do the passes yourself, one after the other, and read the diff again from its start each time.

## Simplify

Up to 150 changed lines, do it yourself, without an agent.

> Read `<diff>` and enough of the code around it in `<repository>`. Return only changes that keep the behaviour, including
> errors, order and side effects. Look for:
>
> - dead code, values computed twice, state that can be derived, a parameter or a layer that nobody needs;
> - deep nesting, nested ternaries, a name that hides what the code does, a comment that repeats the code;
> - work done too often: a call or a search inside a loop, reads one after the other that can be parallel, data loaded and not used;
> - a special case added on top, where a small change at the right level removes the need for it.
>
> Fewer lines is not the goal: the next reader must understand faster. Before you remove a thing, find why it exists. Do not
> merge two rules that are equal today but can change apart.
> Do not edit. Return `file:line`, the change, the gain.

## Bugs

One agent. In round 1, above 150 changed lines: two agents that do not see each other's findings.

> Review `<diff>`. The code is in `<repository>`. Read the rules of the project, then the complete diff and the callers of each
> changed function. Continue after the first defect, to the end of the diff.
>
> Check each changed path with: empty, zero, absent, many, twice, at the same time, late, cancelled, refused. Check also
> what the diff **removed**: a guard, an error, a test. Check input that comes from outside, access rights and secrets.
>
> Report a defect only if the diff causes it. Name the input or the action that triggers it, and the wrong result.
> Not a defect: a guess, an intended change, a question of style. Do not edit.
> Return for each one: `file:line`, trigger, wrong result, fix. Put the most serious first. If there is none, say so.
