# EU AI Act: high risk and general-purpose models

Applies when: AI scores, ranks, selects or watches people (jobs, school, credit, benefits, biometrics), is a safety part, or you train or fine-tune a model.

**Dates.** Annex III: 2/12/2027. Annex I products: 2/8/2028. Report these gaps as "to prepare", never as a breach today.

## Is it high-risk?

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| AIA-20 | CV ranking, job-ad targeting, task allocation by behaviour, staff monitoring | High-risk | LATER 2/12/2027; Annex III(4); [AIA-G] |
| AIA-21 | Admission, grading, level, exam proctoring | High-risk | LATER 2/12/2027; Annex III(3); [AIA-G] |
| AIA-22 | Credit score of a person (not fraud detection); life or health insurance price; public benefits; emergency triage | High-risk | LATER 2/12/2027; Annex III(5); [AIA-G] |
| AIA-23 | Face search at a distance, sensitive categories, emotion | High-risk if not prohibited. One-to-one identity check: out | LATER 2/12/2027; Annex III(1); [AIA-G] |
| AIA-24 | Safety part of critical infrastructure; police, migration, justice, election influence | High-risk: read the exact point | LATER 2/12/2027; Annex III(2)(6)(7)(8); [AIA-G] |
| AIA-25 | Medical device, toy, lift, radio equipment | High-risk if product or safety component **and** third-party assessment required. Machinery: sector law | LATER 2/8/2028; art. 6(1), 2(2), Annex I; [AIA-G] |
| AIA-26 | Tool that only sorts files, polishes finished work or prepares | Not high-risk if a case of art. 6(3) fits. **Profiling of people: always high-risk.** Write the assessment and register | LATER 2/12/2027; art. 6(3)(4), 49(2); [AIA-G] |
| AIA-27 | "A human decides"; terms that forbid high-risk use | Alone, neither removes the class. Docs, ads and terms must agree | SHOULD, DRAFT; [AIA-H] |

## Duties

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| AIA-28 | Provider: repo, docs, tests | Risk management, data governance and bias, technical file, automatic logs, instructions, accuracy, security | LATER; art. 9-15; [AIA-G] |
| AIA-29 | Review screen | A person can understand, refuse, override and stop | LATER; art. 14; [AIA-G] |
| AIA-30 | Release | Quality system, conformity assessment, CE mark, EU database (Annex III; infrastructure: national) | LATER; art. 16, 17, 43, 47-49; [AIA-G]. EN 18286 covers quality; [AIA-S] |
| AIA-31 | Deployer | Follow instructions, competent overseer, tell workers and people concerned | LATER; art. 26; [AIA-G] |
| AIA-32 | Log retention | At least 6 months, provider and deployer, unless other law says otherwise | LATER; art. 19, 26(6); [AIA-G] |
| AIA-33 | Public body or service; credit; life or health insurance | Fundamental rights impact assessment before first use | LATER 2/12/2027; art. 27; [AIA-G] |
| AIA-34 | Rebrand, substantial change, new high-risk purpose | You become the provider | LATER; art. 25(1); [AIA-G] |
| AIA-35 | System on the market before the date | Covered only after a significant design change. For public authorities: by 2/8/2030 | art. 111(2); [AIA-G] |

## General-purpose models

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| AIA-36 | You release a model: text, or text-to-image/video, over 10^23 FLOP | Technical file, information for integrators, copyright policy, training summary. Open licence with public weights: last two only, unless systemic risk | MUST; art. 53; [AIA-G]. Threshold SHOULD; [AIA-GP] |
| AIA-37 | Over 10^25 FLOP | Presumed systemic risk: notify, evaluate, report incidents, secure | MUST; art. 51, 52, 55; [AIA-G] |
| AIA-38 | Fine-tuning job | Model provider only above 1/3 of the original compute. API call, RAG, prompt: no | SHOULD; [AIA-GP] |
