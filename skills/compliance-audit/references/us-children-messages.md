# US children, email, calls and texts

Applies when: children under 13 in the US can use the product, or the product sends marketing emails, calls or texts to US persons.

## Children under 13 (COPPA)

COPPA covers a service directed to children, or one that **knows** a user is under 13. GDPR: age 13 to 16 by country, and only for consent.

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| USC-1 | Sign-up, SDK, cookies on a child service | Parent notice and verifiable parental consent **before** collection. Cookie ID, IP, photo, voice, biometrics count | MUST; 16 CFR 312.2, 312.5; [US-COP] |
| USC-2 | Ad or analytics supplier | A separate parental consent to disclose to third parties, unless integral to the service | MUST; 312.5(a)(2); [US-COP] |
| USC-3 | Persistent ID without consent | Only for internal operations (security, login, contextual ads), with a notice. No profile, no behavioural ads | MUST; 312.2, 312.5(c)(7); [US-COP] |
| USC-4 | Age screen of a mixed audience | Ask before any collection. Neutral: no default age, no hint. "I am over 13" is a hint | MUST; 312.2; [US-COP] |
| USC-5 | Child tables without end date | Never keep forever. Written retention policy with a deletion time, shown in the online notice | MUST; 312.10; [US-COP] |
| USC-6 | Security of child data | Written security programme, yearly review, written assurances from suppliers | MUST; 312.8; [US-COP] |
| USC-7 | Parent request | Let the parent review, delete and stop | MUST; 312.6; [US-COP] |
| USC-8 | App for California users | From 1/1/2027, ask the system or store for the age signal. It gives actual knowledge of the age range. Amended in 2026: read the current text | MUST; CIV 1798.501; [US-AGE] |

The amended COPPA rule has applied in full since 22/4/2026 [US-COPF]. COPPA 2.0 (teens) is not law [US-CO2].

## Email (CAN-SPAM)

GDPR and ePrivacy: consent first. US: no prior consent, but these rules, for business addresses too.

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| USC-10 | Commercial template | True sender and subject, says that it is an ad (not needed with prior consent), postal address, visible opt-out | MUST; 15 USC 7704(a); [US-CAN] |
| USC-11 | Unsubscribe | Works 30 days after sending. One reply or one page: no login, no fee, no reason | MUST; 7704(a)(3); 16 CFR 316.5; [US-CAN][US-316] |
| USC-12 | Queue, second email tool | Stop in 10 business days. Do not sell or pass on the address | MUST; 7704(a)(4); [US-CAN] |

## Calls and texts (TCPA)

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| USC-20 | Marketing by autodialer or artificial voice | Prior express **written** consent, not a condition of purchase. Autodialer = random or sequential number generator | MUST; 47 CFR 64.1200(a), (f)(9); [US-TCP] |
| USC-21 | Reply handler | Accept stop, quit, end, revoke, opt out, cancel, unsubscribe. Stop in 10 business days | MUST; 64.1200(a)(10); [US-TCP] |
| USC-22 | Other ways to stop | Since 25/11/2026 you may name one exclusive way, shown in each text. If not, accept any reasonable way | MUST; (a)(10)-(11); [US-TCPF] |
| USC-23 | Scheduler | Marketing: 8 a.m. to 9 p.m., local time of the person. Remove numbers of the do-not-call registry and your own list | MUST; 64.1200(c)-(d); courts disagree on texts; [US-TCP] |
