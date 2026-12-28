# Cookies, trackers and consent

Scope: **any** read or write on the device, personal data or not: cookies, localStorage, IndexedDB, fingerprint, advertising ID, SDK, tracking pixel, tracking link; in some cases IP-only tracking [E-53]. An intranet and a logged-in area are included [C-CKF][C-CKR].

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| TRK-1 | Any script, tag, SDK that reads or writes before a choice | Prior consent, except two cases: only for the communication; or strictly necessary for the service expressly requested by the user | MUST; ePrivacy 5(3); FR art. 82 LIL; [EP][LIL] |
| TRK-2 | Network trace on first load, before a click, then after "refuse" | No non-exempt tracker in both cases. Silence, scroll, continued browsing = refusal | MUST; [E-CON][C-CKR] |
| TRK-3 | Banner | Refuse as easy as accept (MUST for free consent). Same screen, same format, e.g. "Accept all" / "Refuse all" (strongly recommended, SHOULD FR). Purposes shown before the choice, list of controllers accessible | MUST / SHOULD; art. 7; [C-CKR] |
| TRK-4 | Way back to the settings | Permanent, visible link. After withdrawal, no more reads: expire or delete the trackers | MUST (withdrawal); means SHOULD; art. 7(3); [G][C-REP] |
| TRK-5 | Memory of the choice | Keep acceptance and refusal. 6 months = good practice, not a legal limit | SHOULD (FR); [C-CKR] |
| TRK-6 | Proof | Prove that valid consent was collected (process: screenshots, versions, audits of the tool). A contract clause alone is not enough | MUST (proof); means SHOULD; art. 7(1); [C-CKR][C-REP] |
| TRK-7 | Usually exempt | Storage of the consent choice; authentication and its security; basket and invoicing; interface preference that is an expected part of the service; load balancing; metering of free content on a paid site. One tracker = one purpose. If one purpose is not exempt, consent is needed | SHOULD (FR reading of the law); [C-CKG] |
| TRK-8 | Audience measurement without consent | All conditions: only for the publisher, only its own site or app, anonymous statistics only, no cross-site tracking, no merge with other data, no reuse by the supplier. Tracker life 13 months, not renewed at each visit. Data 25 months at most. Tell users and offer an objection | SHOULD (FR). Other countries differ; [C-AUD][C-CKG] |
