# US privacy: California, then the other states

Applies when: an organisation has users in the US and passes a state threshold. California covers for-profit businesses; one is enough:
- yearly revenue above $28,488,750 since 1/1/2027 ($26,625,000 before) [US-CPI];
- it buys, sells or shares data of 100,000 persons or households a year;
- half of its revenue comes from selling or sharing data.

No general federal privacy law exists. "Share" = give data to a third party for cross-context ads, even free. "Sell" = for any value.

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| USP-1 | Ad pixels, SDK, audience upload | Usually a sale or a share: link "Do Not Sell or Share My Personal Information". GDPR: consent first. Here: opt-out | MUST; CIV 1798.120, .135; [US-CCPA] |
| USP-2 | `Sec-GPC` header, `navigator.globalPrivacyControl` | Treat as an opt-out for the browser and the known account. Show that it is processed. A cookie banner alone is not enough | MUST; 11 CCR 7025, 7026(a)(4); [US-REG] |
| USP-3 | Delay after opt-out | Stop as soon as feasible, 15 business days at most. Pixels: at once. No account, no identity check. Ask again after 12 months | MUST; 7026; [US-REG] |
| USP-4 | Forms, app settings | Notice at or before collection: categories, purposes, sold or shared, retention for each category, links | MUST; 7012; [US-REG] |
| USP-5 | Know, delete, correct | Confirm in 10 business days. Answer in 45 calendar days from receipt, +45 with notice. GDPR: one month | MUST; 7021; [US-REG] |
| USP-6 | Delete job | Also tell suppliers and buyers. From 1/1/2027: also data from other sources, and an online-only business needs a web form too | MUST; 1798.105, .130; [US-CCPA27] |
| USP-7 | Request log | Keep requests and answers 24 months | MUST; 7101; [US-REG] |
| USP-8 | Health, precise location, neural data, message content, known under 16 | If used beyond the expected service: link "Limit the Use of My Sensitive Personal Information" | MUST; 1798.121; 7001, 7027; [US-REG] |
| USP-9 | Age field | Under 16: no sale or share without opt-in (13-15: the minor; under 13: the parent) | MUST; 1798.120(c); [US-CCPA] |
| USP-10 | Suppliers | Contract with specific purposes, no sale, no combining. Without it, the transfer may be a sale or share | MUST; 7050(e), 7051, 7053; [US-REG] |
| USP-11 | Code decides alone on credit, housing, school, job, care | Notice before use, opt-out or human appeal, access. By 1/1/2027 | MUST; 7200-7222; [US-REG] |
| USP-12 | Sale, share, sensitive data, USP-11 | Risk assessment before start. Older processing: by 31/12/2027 | MUST; 7150, 7155; [US-REG] |
| USP-13 | Large or data-selling business | Yearly cybersecurity audit. First report 1/4/2028, 2029 or 2030, by revenue | MUST; 7120-7121; [US-REG] |
| USP-14 | Sells data of persons it does not know | Data broker: register, read DROP every 30 days since 1/1/2027 (45 before) | MUST; 1798.99.86; [US-DEL26][US-DEL] |

## Other states

21 states have a general law in force, California included, Florida not counted [US-FPF]. The last two are Oklahoma and Louisiana, since 1 January 2027 [US-OK][US-LA]. Next: Alabama 1 May 2027 [US-AL], Vermont 1 January 2028 [US-VT].

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| USP-20 | Common core, e.g. Virginia | Access, correct, delete, export; opt-out of sale, targeted ads, profiling. 45 days +45, and an appeal. Sensitive data: consent first | MUST; VA 59.1-577, -578; [US-VA] |
| USP-21 | GPC | Also CO, CT, DE, MD, MN, MT, NE, NH, NJ, OR, TX. LA from 2027 | MUST; [US-GPC] |
| USP-22 | Maryland | Collect only what the requested service needs. Sensitive data: strictly necessary, never sold | MUST; 14-4607; [US-MD] |
| USP-23 | Texas | No revenue threshold. Even a small business needs consent to sell sensitive data | MUST; 541.002, .107; [US-TX] |
