# Time limits and how to count them

| Event | Limit | Status, source |
|---|---|---|
| Answer to a right request (art. 15-22) | Without undue delay, at the latest **one month** from receipt | MUST, art. 12(3) [G] |
| Extension (complex or many requests) | **+ two months** (three in total from receipt). Tell the person, with the reasons, **within the first month** | MUST, art. 12(3) [G][C-ACC] |
| Refusal | Reasons + right to complain + judicial remedy, within one month | MUST, art. 12(4) [G] |
| Breach → authority | Without undue delay, where feasible within **72 hours** after awareness. Later: give the reasons. Phased information is allowed | MUST, art. 33(1)(4) [G] |
| Breach, processor → controller | Without undue delay. The law sets **no** number of hours; the contract can | MUST, art. 33(2) [G] |
| Breach → persons (high risk) | Without undue delay. No number of hours | MUST, art. 34 [G] |
| Data not collected from the person | Reasonable period, at the latest **one month**; or first communication; or first disclosure | MUST, art. 14(3) [G] |

**Count (Regulation 1182/71, art. 3 [R])**
1. Months: the day of receipt does not count. The limit ends at the end of the day with the **same date** in the next month.
2. If this date does not exist, it ends on the last day of that month. Received 31 August → 30 September [E-ACC].
3. If the last day is a Saturday, Sunday or public holiday → end of the next working day. This applies to months and days, **not to hours**. Received 31 January 2027 → 28 February is a Sunday → Monday 1 March 2027.
4. Hours: the hour of the event does not count. Weekends and holidays **do** count. Aware on Friday 18:20 → target Monday 18:20.
5. Art. 3(5) ("two days or more include two working days") is a legal argument for a late notice. Do not build a process on it.
6. "Aware" = reasonable degree of certainty that a security incident has compromised personal data. A short investigation may come first [E-BR][C-BR].
7. In code: use calendar-month arithmetic (`addMonths` with clamp to month end), never `+30 days`. As an internal alarm, 25 days is safe (PRACTICE).
