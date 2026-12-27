---
name: compliance-audit
description: Finds which privacy and AI laws apply to a software project, proves in the code what breaks them, then corrects what you accept - GDPR and ePrivacy (RGPD, CNIL), CCPA and other US states, HIPAA, COPPA, EU AI Act, UK, Switzerland, Canada, Brazil. Use it for each question "is it legal, are we allowed" on user data, cookies, tracking, marketing emails or an AI that scores persons; to know if a deleted account is really erased; before a launch in a new country; for consent, retention, export, privacy policy, record, impact assessment (DPIA), data breach ("RGPD", "conformité", "données personnelles", "bandeau cookies", "est-ce légal", "vraiment effacé"). For a general audit, see project-audit.
---

# compliance-audit

Show which laws apply, where personal data goes, and what to correct first. This is not legal advice.

## What is fixed, and what is not

Fixed: the limits, a proof for each finding, an article and an official source for each legal statement.

The steps are a tested default, not a ceiling. Look also for flows that no text here names. A small question
("is this banner correct?") gets a small answer: read only the reference that it needs.

## Limits

- Never say "compliant" or "certified", and give no score. Code cannot prove a contract, a legal basis or a real server.
- Never invent a legal basis, a duration or a supplier contract. Write "to decide by: …".
- Do not open dumps, keys, real records or `.env` files. Count and name them. The audit must not become a leak.
- Do not send project data to an external service. A web search holds only general words.
- An audit changes nothing in the project, except the report that the user asked for. Corrections come after agreement.
- Ask before you delete data, change a schema, or remove a purge or a security rule.

## 1. Frame

Find the product, its users, their countries, minors or not, and the role of the owner: does it decide, or work for a client?
Look at languages, currencies, delivery countries, stores and terms. Ask only for what the files do not tell.

Then choose the laws. In doubt, print only the condition of a file: `grep "^Applies when" references/<file>` (add `-A3` for `us-privacy.md`).
Read only the files of the laws that apply:

| Users or function | File in `references/` |
|---|---|
| Persons in the EU or EEA | the table of step 4 |
| AI in the product, and users in the EU | `eu-ai-act.md`; it scores or selects persons, or you train a model: `eu-ai-act-high-risk.md` |
| United States | `us-privacy.md`; health: `us-health.md`; children, email, SMS, calls: `us-children-messages.md` |
| United Kingdom, Switzerland | `uk-switzerland.md` |
| Canada, Brazil | `canada-brazil.md` |
| Asia and Pacific | `asia-pacific.md` |

Where several laws apply, propose the strictest rule once, and name the laws that it satisfies. If a law applies but no file
covers it (bank, telecom, payment cards, employment), say so and read its official text.

Read the project's own privacy, debt and "known limits" documents first.
Verify each statement: a comment "to do" can be old, and a comment "purged each day" can be false.

## 2. Find the data

`<skill>` is the folder of this file. On Windows, use `py -3`. Run the script, do not open it.

```
python3 <skill>/scripts/find_data.py <project>                  # summary: signals, services, documents
python3 <skill>/scripts/find_data.py <folder> --detail <name>   # all the places of a signal, without a limit
```

The summary counts the places of each signal. Above 100, use `--detail` on one folder at a time.
The script prints places and names of fields, never a value. A signal is a lead. "Not found" is not "missing":
a purge can live in the database, in a queue or on the server.

Then follow each group of data, from the form to the last copy: write, copy, send, keep, erase.
The script sees no meaning: read the free texts, the uploads, the audit log and the generic code yourself.

## 3. Compare five sources

One row for each group of data. One column for each source: **code, privacy notice, record of processing, store
declaration, text in the product**. They change at different times, so the defects are in the differences.
A supplier that left the code but stays in the notice is a finding too.

## 4. Judge

Ask these questions, which a quick reading misses:

- **Erasure**: which tables stay? An anonymisation is an UPDATE: `ON DELETE CASCADE` does not run. A soft delete is not erasure.
- **Copies**: files, search, cache, queues, email, chat, error tool, vectors. Is there a delete call for each one? If it fails, is it tried again?
- **Restore**: does a backup bring erased persons back? A list outside the database must be replayed.
- **Retention**: does each announced duration reach a job that really deletes? Is the start date always filled? Who sees a job that fails?
- **Consent**: what runs before the choice, after "refuse", and after a withdrawal? "No answer" is not "yes". Read the default of each column.
- **Logs**: the audit log copies whole profiles. A failed login keeps what the person typed. An error tool can send requests, users and screens.
- **Export**: complete, without tokens and without the data of other persons.
- **Update**: does a partial update put a privacy setting back to its default?
- **Statistics**: a count of zero or one shows a person. A hashed e-mail stays personal data.
- **Suppliers**: take them from the code. Which region is the default? Which one is no longer in use, with a key still valid?

Do not report false friends: a "consent" that approves an action, a necessary session cookie, totals of a company.

Read the code first, then only the references of your findings, three files at most in one command: a longer output can be cut.
For the EU, read the reference before a legal statement. The other laws have their file in step 1:

| Subject | File in `references/` |
|---|---|
| Forms, legal basis, consent box, default settings | `collection.md` |
| Passwords, accounts, inactive accounts | `accounts.md` |
| Cookies, banner, choice, proof | `trackers.md` |
| Audience tools, session replay, video, maps, CAPTCHA | `trackers-tools.md` |
| Durations, soft delete, anonymous or not | `retention.md` |
| Logs, error tools, encryption, API, copies of production | `logs-security-tests.md` |
| Emails, SMS, calls, open tracking | `marketing.md` |
| Processors, countries, transfers | `suppliers-transfers.md` |
| Prompts, models, automated decisions | `ai.md` |
| Permissions, SDK, stores | `mobile.md` |
| Access, export, erasure, objection | `rights.md` |
| Children, health and other sensitive data | `minors-sensitive.md` |
| Notice, record, impact assessment, breach | `documents.md`, then `models.md` to write one |
| Dates, one month, 72 hours | `time-limits.md` |
| What is in force in the EU, differences by country | `law-now.md` |

**MUST** is law in force. **LATER** is adopted, with its date: "to prepare", not a defect. **SHOULD** is the position of an authority: another choice needs a reason. **PRACTICE** is technical advice.
**FR** is France: elsewhere, find the local rule. The law moves: these files were checked on 27 December 2026. For a decision
that costs, read the official page again. For the address of a `[KEY]`, use `grep "^KEY" references/sources.tsv`, never the whole file.
Before you send the report, read the false statements of each law used: `frequent-errors.md` (GDPR), `frequent-errors-ai.md`,
`frequent-errors-us.md`, `frequent-errors-world.md`.

## 5. Report

Give each finding one state:

- **Proven**: the code shows the fact. Give `file:line`.
- **Risk**: probable, and you say what would prove it.
- **Missing information**: a question for a named role. Take it from `references/questions.md`.

First check that each question of step 4 has its answer: a finding, "correct", or "not checked". A question without an answer hides
a defect. Order by effect on the persons, then by effort. For each finding: fact, proof, article and its status, effect, correction.
Keep law and good practice apart. End with **"Not checked"**: contracts, real servers, network traces, backups, supplier consoles.

```
RESULT: 2 to correct now, 5 next, 4 questions
1. [Proven] Account deletion keeps the addresses - src/account.ts:41
   art. 17, MUST. The user row is anonymised, so the cascade does not run.
   Correct: delete `address` in the same transaction. Test: an erased account has no row left.
```

## 6. Correct

After agreement, correct one flow at a time, with a test that failed before. Write each duration once, as data that the job,
the notice and the record can share. Add a test that fails when a new table with personal fields has no erasure rule.
Change the notice only with facts of the code. Then run the script and the tests again, and say what a person must still do:
sign, decide, change a key, clean the git history.
