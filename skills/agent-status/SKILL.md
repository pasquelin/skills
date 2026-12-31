---
name: agent-status
description: Tells in a few lines where the agent is - its mission, what is done and proved, what runs now, what is left, what blocks, and whether the tests and /quality-review really passed on the present code. Use it for /agent-status, "où en es-tu", "tu as fait quoi", "tu bosses sur quoi", "il te reste quoi", "rapport d'activité", "status report", "did you do the review?". Changes nothing. For the state of a whole project, see project-audit.
---

# agent-status

The user knows in 20 seconds where you are, and if they must do something. The report is short, true and proved.

Fixed: the limits, the order of the report, and a proof for each "done". The rest is a tested default, not a ceiling.

## Limits

- Change nothing: no edit, commit, push, test run, review or new agent. The report must be fast.
- Do not stop the work that runs. After the report, continue the mission if you were in the middle of it.
- Write no file. The report is your answer.

## 1. Look

Your memory can be wrong, above all after a summary of the conversation. In each repository that you touched, read the real state in one call:

```bash
git status -sb; git log --oneline -10; git diff --stat HEAD; git stash list
```

Add only what applies:

- the pull request and its checks (`gh pr view`, `gh pr checks`, or the tool of the server);
- the task list, the issue, and the agents or commands that still run;
- the end of the work asked by the rules of the project (`AGENTS.md`, `CLAUDE.md`): review, cleanup, documentation.

## 2. Judge

Read all the requests of the user in this session, also the small ones made in the middle. Give each one a state: done, in progress, to do, dropped.

| You want to write | You need |
|---|---|
| Done | The result exists in the files or on the server, and you saw it work. If not: "written, not verified". |
| Tests pass | A run in this session, after the last change of code. |
| Review done | `/quality-review` ran to its end, and the code did not change after. A quick reading by you is not a review. |
| Pushed, merged, online | The server says it. A commit is not a push, and a merge is not a release. |

If the code changed after a test or a review, write "to do again". If you do not know, write "I do not know". Never guess to look better.
A step that you skipped, a failure and a decision that you took alone are the first things that the user wants to know.

## 3. Report

Write in the user's language, in simple words, 20 lines at most. One line for each point. Remove empty parts, except "Checks" and "For you".

```
<Mission in one sentence>: <finished | in progress | blocked>, <what is missing to finish>
Done: <result, with its proof: commit, PR, test>
Now: <what you do, what runs in the background>
Left: <steps in order, up to the end of the mission>
Checks: tests <passed | failed | to do again | not run> · /quality-review <done, N rounds | to do again | not run> · documentation <…> · cleanup <…>
Code: <branch>, <not committed | committed | pushed | PR and its state | merged>
Problems: <failure, skipped step, decision that you took alone>
For you: <the question or the action that you wait for, or "nothing">
```

Give no percentage and no time that you cannot justify. If the user asks about one point only ("did you do the review?"), answer this point first, in one sentence.
If something is missing in "Checks", propose to do it. Do not start it.
