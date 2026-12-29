[All the skills](README.md) · [Français](../fr/project-security.md)

# project-security

**Find what an attacker can really do in your project, then close it.**

## Why

The most serious defects do not look dangerous: a request that forgets to verify the owner of an object. A scanner rarely sees them. A list of 200 warnings hides them.

## When to use it

- Before a release, or before you receive the data of real users.
- After a leak, or when a key was in git.
- When nobody has ever looked at the security of the project.

## What it will do

1. Asks what must be protected, and against whom.
2. Lists the entries from outside, the dangerous calls, the objects read without a visible owner check, and the probable secrets. It never shows their value.
3. Follows the paths, first the access rights on each object.
4. Tries to prove that each finding is false. Only the real ones stay.
5. Corrects after your agreement, with a test that shows the refused attack.

## The levels

| Level | Meaning |
|---|---|
| Critical | A stranger or any user obtains data, rights or code of others, today. |
| High | The same, with one probable condition. |
| Medium | It helps another attack, or it needs a rare case. |
| Low | A second protection is missing. |

## Examples

| You say | What happens |
|---|---|
| "Is my API safe?" | The entries read, the defects with their path, the most serious first. |
| "I pushed a key to GitHub" | Replace the key first, then clean the history, then a check that refuses the next one. |

## What you receive

Each defect with its place, its path, its correction and its test. Also what is well protected, and what was not read.

## What the trial shows

On a small server of ten files, the skill brings nothing: with and without it, two models found the nine planted defects.

On a server of 3,400 files with four planted defects, one session each, large model:

| | Without | With |
|---|---|---|
| Planted defects found | 1 of 4 | 3 of 4 |
| Cost | 2.07 $ | 1.48 $ |
| Time | 163 seconds | 285 seconds |

The two sessions missed a request that forgets the owner of an object. We improved the script after a first trial on the same defects, so this result is optimistic.

## Limits

- It never attacks a real service, and never prints a secret.
- It does not promise that a project is secure. It says what was checked.
- For the changes of one branch, use the security review of your agent: it is shorter.

## What it needs

Python 3.8 and git. If you have them, it also uses `gitleaks`, `osv-scanner` and `semgrep`. It installs nothing without your agreement.

[Installation](install.md) · [Instructions read by the agent](../../skills/project-security/SKILL.md)
