---
name: quality-flaky-tests
description: Finds, proves and corrects unstable tests - a test that passes then fails without a change of code, a CI that is green at the second try, tests that depend on order, time, network or chance, skipped tests. Use it for "test instable", "flaky", "ça passe en local mais pas en CI", "relance la CI", retries, or to check that new tests are stable. For a test that always fails, see dev-fix-bug. For a slow pipeline, see quality-ci-speed.
allowed-tools: Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/suspects.py" *)
---

# quality-flaky-tests

A red test means a defect, and a green test means none. When a new try is enough, nobody believes the tests.

An unstable test often shows a real defect of the product: a race, a missing wait, a shared state. Decide this first.

Fixed: a measure before and after, the true cause, and the limits. The steps are a tested default, not a ceiling.

## 1. Find them

`<skill>` is the folder of this file. On Windows, use `py -3`.

```bash
python3 <skill>/scripts/suspects.py [--diff <file>]                  # fixed waits, real time, chance, network, ports, new tries, skips
python3 <skill>/scripts/repeat.py --runs 20 --keep <tmp>/first.txt -- <test command>
gh api "repos/{owner}/{repo}/actions/runs?per_page=100" --jq '.workflow_runs[] | select(.run_attempt > 1 and .conclusion == "success") | .html_url'
```

- `gh` gives the runs that passed only after a new try, on the same commit. Read the failed attempt: it names the test.
- `repeat.py` counts the failures of each test. It stops after 60 seconds: give `--seconds` for a slow or rare case.
- Repeat the narrowest command: one file. If it is stable alone, repeat it with the others. Then the cause is between them.
- `--jobs` adds load and shows races. Use it only if two runs share no port, file or database.

20 green runs prove little: a test that fails 1 time in 20 passes them 1 time in 3. To prove a correction, do 3 times more runs than one
failure needed before.

## 2. Find the cause

Change one thing, repeat, compare the rates:

| Change | If the rate moves |
|---|---|
| alone, then with the others; another order | state that a test leaves: database, file, global, mock, environment |
| one worker, then many | shared port, file, account; or a race in the product |
| slow machine, loaded processor | fixed wait, short time limit, animation |
| fixed clock, another time zone, end of month | real time |
| fixed seed | chance, order of a set or of a map |
| no network | real service |

Write one sentence: "it fails when **X**, because **Y**". No sentence, no correction: add a trace in the test and wait for the next failure.

## 3. Correct the cause

- Wait for a state or an event, never for a time. Give the clock, the seed and the port to the code.
- Each test creates its data and gives it back, also when it fails. Two tests share nothing that they write.
- Replace a service outside the project with a local one. Keep one separate test for the real service.
- A race in the product: correct the product, and keep the test that shows it.
- A test that proves nothing, or repeats another: propose to delete it.

**Not a correction:** a longer wait, an automatic new try, a weaker check, a skip. If the team is blocked now, put the test apart with an issue,
a person and a date, and say that nothing protects this behaviour.

For each test out of service: put it back if it passes and is useful. If not, correct or delete it.

## 4. Prove

Give the rate before and after, with the same command and the same load. Break the behaviour one time: the test must become red. Then run all the
tests.

## Limits

- In a review, repeat only the tests that the diff adds or changes.
- Run no test against a real service or real data. Do not start more work than the machine can take.
- Do not start a CI run, commit or push without agreement. Write no notes file.

## Report

```
- <test>: <failures/runs before> -> <after>. Cause: <…>. <corrected in the product | corrected in the test | put apart | deleted>
Still unstable: <test, what was tried>
Not verified: <…, or "nothing">
```
