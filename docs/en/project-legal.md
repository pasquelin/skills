[All the skills](README.md) · [Français](../fr/project-legal.md)

# project-legal

**Find which laws on data and AI apply, and where the code breaks them.**

## Why

A privacy notice says "deleted after 12 months". The code often has no job that deletes. Nobody compares the two.

## When to use it

- Before the release of a function that collects data, or that uses AI.
- You open your product to a new country.
- You must write or check a privacy notice, a record of processing or a cookie banner.
- A person asks for their data, or for its erasure.
- Data leaked, and you must know what to do now.

## What it will do

1. Finds which laws apply, from your users, their countries and your functions.
2. Lists personal fields, trackers, suppliers, logs, purges and documents with a script.
3. Follows each group of data, from the form to the last copy.
4. Compares the code, the notice, the record, the store declaration and the text in the product.
5. Reads only the rules of these laws: the article, its official source, its date.
6. Reports what is proven, what is a risk, and what only a person can answer.
7. Corrects after your agreement, with a test.

## Examples

| You say | What happens |
|---|---|
| "Is my application ready for the GDPR?" | An audit with proofs, in order of effect on the persons. |
| "Check my cookie banner" | What runs before the choice, after a refusal and after a withdrawal. |
| "We open in California" | What the code must do more than for the GDPR. |
| "Does the AI Act apply to our CV sorting?" | The class, the duties and their real dates. |
| "Write the record of processing" | One row for each purpose, with the proof and the open questions. |
| "Does account deletion really delete everything?" | The list of the tables, files and suppliers that keep a copy. |

## Laws covered

| Region | Laws |
|---|---|
| European Union | GDPR, ePrivacy (cookies, emails), AI Act |
| United States | CCPA and other state laws, HIPAA, COPPA, CAN-SPAM, TCPA |
| Europe outside the EU | United Kingdom, Switzerland |
| Americas | Canada, Quebec, Brazil |
| Asia and Pacific | Main points only |

## What you get

Findings with `file:line`, the article, its status (law, recommendation or practice) and the correction. Then a list of what was not checked.

## Limits

- Never says "compliant", and gives no score. It does not replace a lawyer or a DPO.
- Never invents a legal basis or a duration.
- Does not cover the accessibility laws: see [design-accessibility](design-accessibility.md).
- Never opens real records, dumps or keys.
- The rules were checked on 27 December 2026, each with its source. For the EU, the national details are those of France (CNIL).

## What it needs

Python 3.8.

[Installation](install.md) · [Instructions read by the agent](../../skills/project-legal/SKILL.md)
