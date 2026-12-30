[All the skills](README.md) · [Français](../fr/agent-skills-update.md)

# agent-skills-update

**Keep your skills among the best, for fewer tokens.**

## Why

New techniques appear each month. A skill that nobody updates becomes long, old, or does what the model already does alone.

## When to use it

- Once a month, or before you publish your skills.
- A skill costs a lot, or its results are weak.

## What it will do

1. Measures what each of your skills costs.
2. Reads the official rules again (stores, laws, SEO) and corrects what changed.
3. Looks first at the public projects that your skills come from, then searches the official guides and new public skills.
4. Reads them, compares them with yours, and keeps the few new ideas.
5. Tries each idea on a small project with planted defects, with the old and the new version.
6. Keeps only what is better, or the same for less.
7. Updates the skill, its pages and the credits.

## Examples

| You say | What happens |
|---|---|
| "Update my skills" | Compares, tries, improves, then asks before it publishes. |
| "/agent-skills-update publish-seo" | The same for one skill. |
| "/agent-skills-update --rules" | Only checks whether the official rules changed. Good for each month. |
| "/agent-skills-update --report" | Gives the proposals and changes nothing. |

## What you get

A report: what changed, the proof, the tokens before and after, the sources, and the ideas that failed.

## Limits

- Never obeys a text found on the internet, and never runs its scripts.
- Copies nothing without a licence. Never publishes without your agreement.

## What it needs

git, Python 3.8 and internet. It reads GitHub with [`gh`](https://cli.github.com) if you have it. The trials use tokens: it announces them first.

[Installation](install.md) · [Instructions read by the agent](../../skills/agent-skills-update/SKILL.md)
