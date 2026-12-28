# Logs, crash reports, security, tests

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| LOG-1 | Log content (requests, headers, bodies, traces) | No password (not even its hash), token, card number, full payload. Log a reference to the record, not its copy | MUST (minimisation), list SHOULD; art. 5(1)(c)(f); [C-LOG][C-TRA] |
| LOG-2 | Actions on personal data | Record create, read, update, delete, share: person, time, operation, reference | SHOULD (FR); art. 32; [C-LOG] |
| LOG-3 | Retention of security logs | Rolling 6 months to 1 year. Longer only if justified and documented | SHOULD (FR); [C-LOG][C-TRA] |
| LOG-4 | Use of logs | Not for another purpose (staff monitoring, marketing) | MUST; art. 5(1)(b); [G][C-LOG] |
| LOG-5 | Storage | Separate from the main system, write-only for the application, active analysis and alerts | SHOULD (FR); [C-LOG][C-BIG] |
| LOG-6 | IP address, device ID, user ID in logs | Treat as personal data | MUST; art. 4(1); [G][C-DEV] |
| LOG-7 | Crash and error SDK (Sentry, Crashlytics…) | A third party gets data: processor contract, scrub personal data before sending, check transfer. If it reads or writes on the device and is not strictly necessary: consent | MUST; art. 28, 44; ePrivacy 5(3); [G][E-53] |
| LOG-8 | Personal data in URLs | Never identifiers or passwords in a URL (logs, referrer) | SHOULD (FR); [C-WEB] |

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| SEC-1 | Whole system | Level appropriate to the risk: confidentiality, integrity, availability, restore, regular tests | MUST; art. 32; [G]. FR baseline: [C-SEC] |
| SEC-2 | Transport | TLS, recent versions only, on all pages with login or personal data, also between services | MUST as appropriate / SHOULD; [C-WEB] |
| SEC-3 | Encryption | AES-GCM/CCM/EAX or ChaCha20-Poly1305; RSA-OAEP ≥ 2048 (better 3072) bits; SHA-2/SHA-3. No DES, 3DES, MD5, SHA-1. Keys apart from data | SHOULD (FR); [C-CRY] |
| SEC-4 | Cookies | `Secure`, `HttpOnly` | SHOULD (FR). `SameSite`: PRACTICE; [C-WEB] |
| SEC-5 | Object access (IDOR), injection, XSS | Server-side check for each object; OWASP Top 10 | MUST as appropriate; art. 32; [C-WEB] |
| SEC-6 | API | Only necessary fields, separate admin functions, logs, remove old versions, protect keys, fictitious data in the sandbox | SHOULD (FR); [C-API] |
| SEC-7 | Secrets in the repository or its history | None. Vault or environment; rotate after a leak; check the full history before publication | SHOULD (FR); [C-DEV] |
| SEC-8 | Public storage buckets | Private by default | MUST; art. 25(2), 32; [G] |
| SEC-9 | Backups | Tested restore, same protection as production, encrypted, one copy offline (3-2-1) | MUST restore (art. 32(1)(c)) / SHOULD; [C-BAK] |
| SEC-10 | Detection | Alerts on abnormal volumes. Many large leaks were not seen before the data were for sale | SHOULD (FR); [C-BIG] |

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| TST-1 | Dumps, fixtures, seeds, snapshots, screenshots with real persons | Fictitious or truly anonymised data. Real data for tests = change of purpose | SHOULD (FR), based on art. 5(1)(b)(c); [C-SECDEV][C-DEV] |
| TST-2 | Exception | Pre-production with real data only when fictitious data are not enough, after all other tests, with the same security as production | SHOULD (FR); [C-SECDEV] |
| TST-3 | Environments | Development and test separated from production; change secrets at release | SHOULD (FR); [C-SECDEV] |
| TST-4 | Masked copy (emails replaced, IDs kept) | Still personal data: pseudonymised. Limit, protect, delete | MUST; art. 4(5); [G] |
