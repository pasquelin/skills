# Minors and sensitive data

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| MIN-1 | Service offered directly to children + basis = consent | Parent authorisation under the national age. GDPR default 16, countries may go down to 13 | MUST; art. 8(1); [G] |
| MIN-2 | France | 15. Under 15: consent given jointly by the child and a holder of parental authority | MUST (FR); art. 45 LIL; [LIL] |
| MIN-3 | Other countries | End of 2025: 7 countries at 13, 6 at 14, 5 at 15, 9 at 16 [PAN]. Do not hard-code one age: table by country, checked in national law | MUST (local law) |
| MIN-4 | Check of the parent | Reasonable efforts with available technology, without excessive data (no systematic ID copy) | MUST / SHOULD; art. 8(2); [G][C-MIN] |
| MIN-5 | Texts for children | Words that a child understands | MUST; art. 12(1); FR art. 48 LIL; [G] |
| MIN-6 | Art. 8 is only about consent | Other bases stay possible, with stricter balance for children. Contract capacity = national law | MUST; art. 6(1)(f), 8(3); [G][E-LI] |
| SEN-1 | Health, origin, politics, religion, union, genetic data, biometrics to identify, sex life or orientation | Forbidden, unless an exception of art. 9(2) applies plus a basis of art. 6 | MUST; art. 9; [G] |
| SEN-2 | Inferred sensitive data (diet, places, app usage, free text) | Can fall under art. 9. Look at what can be deduced, not only at the column name | MUST (assess); art. 9; [G] |
| SEN-3 | Convictions, offences | Only under official authority or as authorised by law | MUST; art. 10; [G] |
| SEN-4 | National ID numbers (FR: NIR) | National rules; do not use as a key | MUST (local law); art. 87; [G] |
| SEN-5 | Hosting of health data (FR) | Special certification exists in French law. Send to a specialist (not verified here) | info |
