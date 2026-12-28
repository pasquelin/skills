# Rights of persons

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| RGT-1 | Channel for requests | Easy for the person. Electronic request → electronic answer where possible. Free of charge | MUST; art. 12(2)(3)(5); [G] |
| RGT-2 | Identity check | Extra information only with reasonable doubt. A logged-in user needs no ID card. If a copy was needed, delete it after the check | MUST; ID details SHOULD; art. 12(6); [G][E-ACC][C-ACC] |
| RGT-3 | Access | Confirmation + copy of all data (also logs, notes, scores, files) + purposes, categories, recipients, retention, rights, source, automated decisions | MUST; art. 15; [G] |
| RGT-4 | Recipients | Give the actual identity if the person asks, not only categories, unless impossible or request manifestly abusive (CJEU C-154/21, 12/1/2023) | MUST; [J-REC] |
| RGT-5 | Abusive request | Even a first request can be excessive, but the controller must prove abusive intent (CJEU C-526/24, 19/3/2026). Do not automate a refusal | MUST; art. 12(5); [J-BRI] |
| RGT-6 | Third-party data in the export | Protect the rights of others (redact), do not refuse everything | MUST; art. 15(4); [G][E-ACC] |
| RGT-7 | Portability export | Only data provided by the person (also observed data), basis = consent or contract, automated. Structured, common, machine-readable: JSON, CSV, XML. This is not the same as access | MUST; art. 20; [G][C-DEV] |
| RGT-8 | Rectification | Editable, and propagated | MUST; art. 16, 19; [G] |
| RGT-9 | Erasure | All stores: main base, files, search, cache, analytics, CRM, processors, vector store. Not absolute: legal duty, legal claims, free expression. Then keep only what is needed, isolated | MUST; art. 17; [G] |
| RGT-10 | Tell recipients | Send erasure, rectification, restriction to each recipient, unless impossible or disproportionate | MUST; art. 19; [G] |
| RGT-11 | Backups | The GDPR gives no backup exemption and no fixed number of days. The EDPB (report of February 2026) says that rewriting backups is not always advisable, sees very different practices, and may give more guidance. Reasonable design: short, written backup retention; list of erased IDs replayed after each restore; tell the person | Outcome MUST; design SHOULD/PRACTICE; art. 5, 17, 32; [E-ERA][C-DEV] |
| RGT-12 | Access and backups | If the backup holds more data than the live system, be transparent and give access where technically feasible | SHOULD; [E-ACC] |
| RGT-13 | Objection | Legitimate interest or public task: stop, unless compelling grounds are proved. Marketing: always stop. Shown clearly and separately at first contact | MUST; art. 21; [G] |
| RGT-14 | Restriction | A state "stored but not used" exists | MUST; art. 18; [G] |
| RGT-15 | Register of requests | Date received, limit, extension, answer | PRACTICE (proof, art. 5(2)) |
| RGT-16 | Death (FR) | The person may give directives on data after death. The notice must mention this right | MUST (FR); art. 48, 85 LIL; [LIL][C-DTH] |
