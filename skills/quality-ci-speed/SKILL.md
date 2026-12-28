---
name: quality-ci-speed
description: Measures a CI pipeline and makes it faster and cheaper without removing a check - the job that decides the time, caches, parallel work, work done twice, useless runs, slow tests. For GitHub Actions, GitLab CI and others. Use it for "CI trop lente", "la CI prend 15 minutes", "accélère le pipeline", the cost of CI minutes, or slow checks before a push. For tests that pass only at the second try, see quality-flaky-tests. Not for the speed of the product.
allowed-tools: Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/ci_times.py" *)
---

# quality-ci-speed

A person who pushes knows quickly if it is right. The pipeline finds as many defects as before.

Fixed: a measure before and after, no check lost, and the limits. The steps are a tested default, not a ceiling.

## 1. Measure

`<skill>` is the folder of this file. On Windows, use `py -3`.

```bash
python3 <skill>/scripts/ci_times.py [--runs 15] [--branch <name>] [--workflow <file>]   # needs gh, reads only
python3 <skill>/scripts/ci_times.py --files                                             # the files only
```

It gives the time to wait, the machine time, the job that ends last, and the slowest steps. For another service, take the same numbers from its API
or its pages. If one step hides many commands, time each command: run them once on your machine, or read the log with its times.

**Only the longest path counts.** To make another job faster saves money, not waiting. Name the target: time, or cost.

## 2. Choose

Estimate the gain of each idea in seconds, from the measure. Take the largest gain for the smallest change:

| Sign | Action |
|---|---|
| One long job does independent things | Cut it into jobs that run together, if each part is longer than its own start. |
| Tests take the most | Look at the slowest ones first. Then more workers, then several machines (`--shard`). |
| Each run downloads or compiles the same things | Cache with the lock file as its key. Check that it is found again, and that reading it is quicker than the work. |
| The same work in several jobs | Do it once and pass the result. Compare with the time of the transfer. |
| A small change starts everything | Paths, or only the packages that the change touches. All on main or before the merge. |
| An old run continues after a new push | `concurrency` with `cancel-in-progress`, except on a release or a deployment. |
| The quick check comes last | Format, types and lint first: a red answer in one minute. |
| Three systems for each push | One for each push, the others before the merge, if the code depends little on the system. |
| Waiting for a machine | Fewer jobs, or a larger machine: compare the price. |

- A required check that a path filter skips can block the merge for ever. Keep one final job that always runs and reads the others.
- If the project has one command for all its checks, the CI calls its parts by the same script. Two lists of checks will differ.
- An improvement of the local command helps the CI and each person: look there first.

## 3. Change and prove

1. Write the list of checks that run today. It must be complete at the end, each one at least before the merge.
2. Make one change at a time. Test the workflow file (`actionlint`) and the commands on your machine first.
3. After agreement, push a branch and measure 3 runs or more: the first without cache, the next ones with it. Compare medians.
4. Break one check on purpose in the branch, in a part that you moved: the pipeline must become red. Take it out.
5. Remove a change that gains less than about 5 %: it costs more to maintain.

## Limits

- Never remove, weaken or hide a check to win time. If a check has no value, propose it apart.
- No secret in a cache, and no cache that a pull request of a stranger can write for main. Give jobs the smallest permissions.
- Do not push, start runs, or buy a larger machine without agreement. Write no notes file.

## Report

```
To wait: <before> -> <after>   Machine: <before> -> <after>   (median of <N> runs)
- <change>: <gain>
Checks: <the same | moved to …>
Next idea: <gain, cost>
Not verified: <…, or "nothing">
```
