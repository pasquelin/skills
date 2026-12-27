---
name: bug-fixer
description: Finds the true cause of a defect and corrects it with proof, in any language - error, crash, wrong result, failed or unstable test, regression, slowness after a change, "it works on my machine". Reproduces first, cuts the problem in two, tests one idea at a time, corrects at the cause, and leaves a test that failed before. Use it when something does not work and the cause is not proved, or when a first correction did not hold ("ça plante", "corrige ce bug", "pourquoi ça ne marche pas", "test instable"). For memory that grows, see memory-leak-review. For a wrong 3D image, see graphics-debugging.
---

# bug-fixer

The cause is proved, corrected where it is, and it cannot come back without a red test.

## What is fixed, and what is not

Fixed: proof of the cause before the correction, proof of the correction, and the limits below. The steps are a tested default, not a
ceiling. If the cause is evident, prove it at once and continue. Use your own judgment and the tools of the project.

## 1. See it fail

Read the complete message: the first error, not the last one. Then find the shortest command that shows the defect. This command is your
judge for all that follows: it must be quick, and red for the right reason.

- Write the exact difference: expected, obtained, since when, for whom.
- It does not fail here? Compare what differs: version, data, setting, system, time zone, language, rights, network, load, order.
- It fails sometimes? Repeat it 20 times and count. Then change one thing at a time: order of the tests, time, chance, parallel work, shared state.
- It is impossible to reproduce? Add a measure at the right place and say that the cause is not proved. Do not correct by chance.

## 2. Cut in two

Choose the cut that removes the most, at the lowest cost:

- **Time**: it worked before. `git bisect run <command>`, or compare with the last good version.
- **Path**: look at the value in the middle, between the place where it is right and the place where it is wrong. Continue in the wrong half.
- **Data**: remove half of the input until the smallest one that fails.
- **Context**: same code in another machine, browser, account or empty setting.

Look first at what changed, then at your own code, then at the library. Read the documentation or the source of the version **really installed**.

## 3. Prove the cause

Write one sentence: "**X** produces **Y** because **Z**". Then find a fact that would make it false, and look at it. One idea, one
trial, one change. Put back what did not help.

Ask "why" again until the answer is a place where a correction protects all the cases. A null value is a symptom: who
produced it? If three ideas are false, your picture of the system is false: take new facts, or ask for another look
without telling your theory.

## 4. Correct

1. Write the test that shows the defect, at the level where the cause lives. See it red.
2. Correct the cause with the smallest change. See it green.
3. Take the correction out one time: the test must become red again. Put it back.
4. Search who else suffers from **this cause**: each screen, report or function that uses the same wrong value. They belong to this
   correction. Correct them at the common place, not one by one, and test each one.
5. Run the judge of step 1, then the checks of the project. An unstable defect: repeat it at least as many times as necessary to see it before.

Not a correction: a longer delay, a new try, a `catch` without action, a weaker test, a disabled check. If one is necessary
to help the users now, call it temporary and give the real correction to do.

## Limits

- Look before you repair: keep the logs, the data and the state that show the defect. Do not restart, empty or reinstall first.
- On a real service: read only. Restart, rollback, repair of data or a setting only with agreement. If the users suffer now, propose to return
  to the last good version first, then look for the cause.
- Do not mix the correction with a rewrite. A defect with another cause is reported, not corrected.
- Remove your traces and debug output. No personal data in a test or a report. Commit and push only if asked. Write no notes file.

## Report

What the user saw, cause with `file:line`, since when, correction, proof (red before, green after), other places found, what was not proved.
