# The report

A person who does not code understands the first page. A technician can act with the rest. Short sentences. Remove an empty section.

```markdown
# Audit of <project>
<date> · commit <short> · <quick | complete | subject> · about <N> % of the code read

## Conclusion
Five lines: what it is, its state, the most serious risk, the best strength, what to do first.

## The project in one page
For whom, what it does, stage, technologies, size. A diagram of the parts and the flow of data.

## Strengths
3 to 6, each with its evidence. What must be kept in a future change.

## Findings
| # | Level | What occurs, for whom | Where | Proof | Correction | Effort |
|---|---|---|---|---|---|---|
| 1 | Critical | A client can read the bills of another one | `api/bill.ts:42` | reproduced | check the owner | small |

For each critical one: how to see it, why it occurs, the smallest correction, the test that will protect it.

## Risks to check
Supposition, why it matters, the exact check that decides.

## Debt and possible improvements
What costs each week, with a sign (changes, time, defects). Not a list of preferences.

## Plan
| When | Action | Findings closed | How to know that it is finished |
|---|---|---|---|
| Now | | | |
| Before the next release | | | |
| Later, if a need appears | | | |

## Examined, refused, not examined
Areas closed with their reason. Number of findings refuted, with the most surprising ones. What was not read or tested, and why.
```

- Order: level, then effect. Ten true findings are better than fifty weak ones. Join those that have the same cause.
- Effort: small (hours), medium (days), large (weeks). It is an opinion: say so.
- Do not use the words "best practice" as a reason. Give the effect.
