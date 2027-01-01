# Complete audit, or one subject

## Look for the defects

Read `references/areas.md`. For one subject, use only its line. Close the areas that do not apply, with the reason.
Choose what to read by risk: entries from outside, rights, money and data, code that changes often, then the rest. Say which part you read.

One reading misses much. With agents, start three independent readings, which only read:

1. **Behaviour**: follow the code as the users do. Limits, errors in the middle, two paths that answer differently, silent loss.
2. **Promises**: list what the README, the documentation and the rules state. Check each one in the code.
3. **Fresh look**: an experienced engineer without the list of areas. What worries them most here?

For a large project, divide the first one by module. Add a specialist only for an area that applies. Without agents, do the three readings one
after the other. If they are installed, use for their subject: `project-security`, `project-architecture`, `quality-memory-leaks`, `graphics-performance`, `publish-seo`, `project-docs`, `design-accessibility`,
`project-setup`, `agent-mcp-tools`. In audit only: no correction.

**A tool that exists is not a protection.** Check that the test, the rule or the CI refuses a defect: in a copy, break something and look.

## Try to prove yourself wrong

Models see too many defects, and too serious. For each finding, before you write it:

1. Say it in one precise sentence: who does what, what occurs, what it costs. If you cannot, remove it.
2. Look for what makes it false: check done before, code never called, value that nobody can give, decision, documented behaviour.
3. Open the lines yourself, also for the finding of an agent. "It is missing" needs a search in the whole project.
4. If it is serious, reproduce it in a copy without danger. If an agent is available, one that did not find it tries to refute it.

Mark each one: **reproduced**, **read** (the path is complete in the code) or **to check** (the missing proof is named).

| Level | Meaning |
|---|---|
| Critical | loss or leak of data, access without right, wrong money, service down, on a path that exists today |
| Important | real defect for users, or a missing protection on an important path |
| Minor | cost of maintenance, clarity, habit |

Judge the effect, then the probability. Not the ease of the correction.
