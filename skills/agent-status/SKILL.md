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
git status -sb; git log -10 --date=iso --format="%h %cd %s"; git diff --stat HEAD; git stash list
(cd "$(git rev-parse --show-toplevel)"; { git diff --name-only -z HEAD; git ls-files -oz --exclude-standard; } |
  perl -0ne 'chomp; print +(stat $_)[9], " ", scalar localtime((stat _)[9]), " $_\n" if -e $_' | sort -rn | head); date
```

The second command gives the ten files not committed that changed last, with the time. Another agent, or the user, can have changed the code after your tests.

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
| Review done | `/quality-review` ran to its end, and the code did not change after. The proof is its final report in this conversation, or a note that the project keeps. A quick reading by you is not a review. |
| Pushed, merged, online | The server says it. A commit is not a push, and a merge is not a release. |

If the code changed after a test or a review, or if you cannot tell which came last, write "to do again". If you do not know, write "I do not know". Never guess to look better.
A step that you skipped, a failure and a decision that you took alone are the first things that the user wants to know.

## 3. Report

Write in the user's language, in simple words, 20 lines at most. One line for each point. Remove empty parts, except "Checks" and "For you".

```
<Mission in one sentence>: <finished | in progress | blocked>, <what is missing to finish>
Done: <result, with its proof: commit, PR, test>
Now: <what you do, what runs in the background>
Left: <steps in order, up to the end of the mission>
Checks: tests <passed | failed | to do again | not run | unknown> · /quality-review <done, N rounds | stopped at the limit | to do again | not run | unknown> · documentation <…> · cleanup <…>
Code: <branch>, <not committed | committed | pushed | PR and its state | merged>
Problems: <failure, skipped step, decision that you took alone>
For you: <the question or the action that you wait for, or "nothing">
```

Give no percentage and no time that you cannot justify. If the user asks about one point only ("did you do the review?"), answer this point first, in one sentence.
If something is missing in "Checks", propose to do it. Do not start it.
