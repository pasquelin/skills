# Databases and retention

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| RET-1 | Tables with personal data without end date, TTL, or purge job | A limit or a criterion for each category and purpose, applied for real, and told to the person | MUST; art. 5(1)(e), 13(2)(a), 30(1)(f); [G][C-RET] |
| RET-2 | `deleted_at`, soft delete | Acceptable only as a short step. Soft delete alone is not erasure | MUST; art. 5(1)(e), 17; [G] |
| RET-3 | Closed files still needed for law or disputes | Three phases: active base → separate archive with restricted rights → deletion or anonymisation. Separation can be logical | SHOULD (FR); [C-RET][C-DEV] |
| RET-4 | Durations in code or policy | Never invent one. Source = law, authority reference, or decision of the controller. Known FR references (SHOULD): prospects 3 years from collection or last contact by the prospect (opening an email is not a contact); customers for marketing 3 years after the end of the relation; rejected job candidates 2 years at most; inactive accounts 2 years; security logs 6 to 12 months; opposition list at least 3 years | SHOULD (FR); [C-GES][C-RET][C-INA][C-LOG][C-OPP] |
| RET-5 | Card data | Delete the visual code (CVV) as soon as the payment is done, always. Card number kept for later purchases: consent of the customer | SHOULD, strong; art. 5, 6; [C-GES][C-CARD] |
| RET-6 | "Anonymous" data | Hash, UUID, truncated name = pseudonymous = still personal data for the controller. Anonymous only if no one can single out, link or infer by reasonable means | MUST (definition art. 4(5), recital 26); [G][C-ANO][C-DEV]; new EDPB texts are DRAFT [E-ANO][E-PSE] |
| RET-7 | Pseudonymised data given to a third party | May be non-personal for the receiver if it cannot identify. The controller must still inform about this recipient (CJEU C-413/23 P, 4/9/2025) | MUST; [J-SRB] |
| RET-8 | Caches, search indexes, data lakes, exports, queues, vector stores | Same purposes, limits and erasure as the main base | MUST; art. 5, 17; [G] |
| RET-9 | Mass export functions | Limit volume by user and globally, detect abnormal flows | SHOULD (FR); art. 32; [C-BIG] |
