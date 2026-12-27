# Suppliers and transfers outside the EEA

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| TRF-1 | Each external host in code, manifest, lockfile, env, CSP, network trace | List: supplier, data, purpose, role, country | MUST (needed for art. 13, 28, 30); [G] |
| TRF-2 | Supplier that acts for you | Written contract with all points of art. 28(3): instructions, confidentiality, security, sub-processors, help with rights and breaches, deletion or return, audits | MUST; art. 28(3)(9); [G]. Commission clauses 2021/915 or CNIL page [C-CLA] |
| TRF-3 | Sub-processors | Prior authorisation, specific or general. If general: tell changes, allow objection. The controller should have the identity of the whole chain available | MUST; identity of the chain: EDPB opinion; art. 28(2)(4); [G][E-CH] |
| TRF-4 | Supplier that reuses data (product improvement, AI training) | It becomes a controller for this use. Compatibility test + written authorisation + information. For trackers: joint controllers of the read/write | MUST; art. 6(4), 28(3)(a)(10), 26; [G][C-REU][C-REP] |
| TRF-5 | Country of storage and of remote access (support, administration) | Access from outside the EEA is a transfer | MUST; art. 44; [G][E-SUP] |
| TRF-6 | Order of tools | 1. Adequacy (45). 2. Safeguards (46), mostly SCC 2021/914 + transfer impact assessment + extra measures. 3. Derogations (49): exceptional only, never for a regular flow | MUST; art. 44-49; [G][SCC][E-SUP] |
| TRF-7 | Adequate countries (Commission page, read 27/12/2026) | Andorra, Argentina, Brazil (Decision 2026/179 of 26/1/2026), Canada (commercial organisations), Faroe Islands, Guernsey, Israel, Isle of Man, Japan, Jersey, New Zealand, Republic of Korea, Switzerland, United Kingdom (valid until 27/12/2031), Uruguay, USA only for companies certified under the Data Privacy Framework, European Patent Organisation. EEA = no transfer | MUST; art. 45; [ADQ][BR][UK] |
| TRF-8 | US supplier | Check the exact legal entity on dataprivacyframework.gov (active, and type of data: HR or not). Not listed → SCC + assessment | MUST; [DPF] |
| TRF-9 | Strength of the DPF | Valid today. The General Court rejected the challenge (T-553/23, 3/9/2025). Appeal C-703/25 P pending according to secondary sources. On 31/7/2026 the EDPB asked the Commission to examine the effect of *Trump v. Slaughter* (independence of the FTC) [E-SLA]. Keep SCC as plan B | PRACTICE |
| TRF-10 | Importer already subject to the GDPR (art. 3(2)) | SCC 2021/914 do not cover this case by their own terms. Send to a lawyer | info; [SCC] |
| TRF-11 | Transfer solved by "IP anonymisation" option | Setting alone is not enough, because the device contacts the server. Use a certified supplier, an EU tool, or a proxy that removes IP, identifiers, URL parameters, fingerprint | SHOULD (FR); [C-AXF] |
| TRF-12 | Fonts, CDN, maps loaded from a third party | The IP address goes to the third party: disclose, justify, or self-host | MUST (inform, basis) / PRACTICE (self-host); art. 5, 6, 13; [G] |
| TRF-13 | Encryption by the host | Protects against the host only if the host does not hold the keys | SHOULD; [E-SUP] |
