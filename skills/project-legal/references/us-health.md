# US health data

Applies when: the product stores or sends health data of persons in the US (symptoms, cycle, sleep, medication, appointments).

HIPAA follows **who** holds the data, not its subject. Ask first: do you work for a health provider, a health plan or a clearinghouse?

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| USH-1 | Customer type | HIPAA covers plans, clearinghouses, providers with electronic standard transactions, and their suppliers (business associates), storage included. An app sold directly to people is usually outside: go to USH-10 | MUST; 45 CFR 160.103; [US-160] |
| USH-2 | Host, error tool, email, AI service that gets patient data (PHI) | A signed business associate agreement (BAA) first, down the chain | MUST; 164.502(e), 164.504(e), 164.314; [US-164] |
| USH-3 | Roles, API answers | Minimum necessary for each role. Not for treatment | MUST; 164.502(b), 164.514(d); [US-164] |
| USH-4 | Shared accounts, audit trail, login | Required: unique user ID, emergency access, audit controls, authentication | MUST; 164.312; [US-164] |
| USH-5 | Encryption at rest and in transit, auto logoff | "Addressable": do it, or document why not and use an equivalent if reasonable. Not "optional" | MUST; 164.306(d), 164.312; [US-164] |
| USH-6 | "De-identified" data | Two ways only: an expert documents a very small risk; or remove 18 identifiers (IP, device ID, URL, dates except year, most ZIP) with no actual knowledge. No code derived from the person: a hashed email fails | MUST; 164.514(a)-(c); [US-164] |
| USH-7 | Breach | Persons: without delay, 60 calendar days at most. 500 or more: HHS at the same time. More than 500 in a state: media. Supplier tells its customer in 60 days at most. GDPR: 72 hours to the authority | MUST; 164.404-410; [US-164] |
| USH-8 | Patient access, export | 30 days today, +30. New rule: 15 calendar days, +30; free by app or portal. Comply by 19/7/2027 | MUST; 164.524; [US-164][US-HPR] |
| USH-9 | Pixels, analytics | PHI to a tracker supplier needs a BAA or an authorization. A court removed one part of the HHS guidance: IP address + visit to a public health page is not PHI by itself | MUST; 164.502(e), 164.508; [US-164][US-AHA] |

The Security Rule proposal of 6/1/2025 is **not** law. The agenda plans a final text for July 2027 [US-SEC].

## Outside HIPAA

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| USH-10 | Health or fitness app that can draw data from several sources (sensor, API, user) | FTC breach rule. Sharing **without authorization** is also a breach, e.g. an ad SDK. Persons: 60 days at most. FTC at the same time if 500 or more | MUST; 16 CFR 318.2-318.5; [US-HBN] |
| USH-11 | Washington users or processing. No size threshold | Collect: consent, or needed for the requested service. Share: a second, separate consent, or the same need. Inferred health data counts | MUST; RCW 19.373.010, .030; [US-WA] |
| USH-12 | Home page, app settings | Link to a separate health data policy | MUST; .020; [US-WA] |
| USH-13 | Sale of health data | Signed authorization that names the buyer, valid one year | MUST; .070; [US-WA] |
| USH-14 | Delete job | Every copy, and tell each recipient. Backups: 6 months at most. 45 days, +45 | MUST; .040; [US-WA] |
| USH-15 | Geofence of 2,000 feet or less around a care site | Do not track, collect or advertise with it | MUST; .010, .080; [US-WA] |

Other states add health rules: check each state of the users.
