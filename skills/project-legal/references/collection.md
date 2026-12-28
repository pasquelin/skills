# Forms and collection

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| COL-1 | Each field, DTO, column, event property | Only data adequate, relevant and necessary for a stated purpose. Ask "which function fails without it?" | MUST; art. 5(1)(c), 25; [G][C-DEV] |
| COL-2 | Form, sign-up, checkout, contact | Information at the time of collection: controller + contact, DPO if any, purposes + legal basis for each, legitimate interest pursued, recipients, transfers + safeguard, retention or criteria, rights, withdrawal of consent, complaint to an authority, mandatory or optional + consequence, automated decisions | MUST; art. 13; [G] |
| COL-3 | Data imported, bought, scraped, received by API | Same information + categories + source, within the time limits (`time-limits.md`). Exceptions are narrow and must be documented | MUST; art. 14; [G][C-AIINF] |
| COL-4 | Required fields | Show which fields are mandatory and what happens without them | MUST; art. 13(2)(e); [G] |
| COL-5 | Code path or config that has no known legal basis | One of six bases per purpose, chosen before processing. The code cannot choose it: ask a person | MUST; art. 5(2), 6; [G] |
| COL-6 | Consent checkbox | Free, specific, informed, unambiguous, by a positive act. No pre-ticked box, no consent inside terms of use, one choice per purpose | MUST; art. 4(11), 7; [G][E-CON] |
| COL-7 | Consent storage | Prove who, when, what text/version, how | MUST (be able to prove); the format is free; art. 7(1); [G][E-CON] |
| COL-8 | Withdrawal | As easy as giving, at any time; the processing really stops | MUST; art. 7(3); [G] |
| COL-9 | Service blocked without consent to unnecessary data | Consent is probably not free. Assess | MUST (assess); art. 7(4); [G] |
| COL-10 | Legitimate interest | Written three-step test: legitimate interest, necessity, balance. Not a "last resort", not an automatic choice | MUST do the assessment (art. 5(2), 6(1)(f)); [E-LI] final 10/11/2026 |
| COL-11 | Free-text fields (notes, comments, tickets) | Warn users: objective, relevant facts only. The person can read them through access | SHOULD (FR); art. 5(1)(c); [C-TXT] |
| COL-12 | Default settings, public profiles | Most protective setting by default. Never visible to an indefinite number of people without an action of the person | MUST; art. 25(2); [G][E-DES] |
| COL-13 | Colours, wording, nagging, hidden refusal | No deceptive pattern. It breaks fairness and can void consent | MUST (fairness), details SHOULD; art. 5(1)(a), 7, 25; [E-DP] |
| COL-14 | New use of existing data (analytics, AI, resale) | Compatibility test or new consent. Inform before the new use | MUST; art. 5(1)(b), 6(4), 13(3); [G] |
