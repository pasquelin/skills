# Accounts and authentication

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| AUT-1 | Forced account to buy | Offer a guest purchase; a mandatory account rarely has a legal basis | SHOULD, DRAFT of 3/12/2025, no final version found; art. 6, 25; [E-ACCT] |
| AUT-2 | Password storage | Never in clear or reversible. Salted, specialised function: Argon2, scrypt, bcrypt, PBKDF2. No MD5, no SHA-1, no home-made function | MUST as "appropriate security", list = SHOULD; art. 32; [C-AUTH][C-CRY] |
| AUT-3 | Password policy | Three equivalent levels: 80 bits alone (12 characters with 4 types, or 14 with upper, lower, digits); 50 bits with access restriction (8 characters with 3 types, or 16 digits; delay, captcha or block after 10 failures); 13 bits with a device held by the person (4 digits; block after 3 failures) | SHOULD (FR); [C-AUTH][C-PW] |
| AUT-4 | Forced periodic change | None for ordinary users. Keep it for administrators | SHOULD (FR); [C-PW] |
| AUT-5 | Paste blocked, autofill blocked | Do not block: password managers need them | SHOULD (FR); [C-AUTH] |
| AUT-6 | Secret questions, password sent by email | No secret question. Send a short-lived link; a password set by an administrator must change at first login | SHOULD (FR); [C-PW][C-AUTH] |
| AUT-7 | Remote access for staff, contractors, admin panels to large data bases (millions of persons), bank data, social security numbers, sensitive data | Multi-factor authentication. CNIL considers it required in principle under art. 32 | SHOULD, strong (FR); art. 5(1)(f), 32; [C-BIG] |
| AUT-8 | One-time code by SMS | Better than a password alone, but weak and needs a phone number. Prefer an app code, a key or a passkey | SHOULD (FR); [C-MFA] |
| AUT-9 | Biometrics | Special-category data when used to identify uniquely. Explicit consent with a real alternative. Template under the sole control of the user (secure element of the phone) | MUST art. 9; storage SHOULD; [G][C-MFA] |
| AUT-10 | Phone number collected for security | Do not reuse it for marketing without a new valid basis | MUST; art. 5(1)(b); [G] |
| AUT-11 | Generic or shared accounts | One identifier per person. Rights by role, reviewed, removed at departure | SHOULD (FR); art. 32; [C-AUTH] |
| AUT-12 | Inactive accounts | Set a limit. Two years without activity is proportionate; warn before deletion. Purchased digital content: deactivate + archive + allow reactivation | MUST set a limit (art. 5(1)(e)); 2 years SHOULD (FR); [C-INA] |
