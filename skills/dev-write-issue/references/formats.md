# Formats

Write in the language of the project's issues. Remove a section that has nothing to say. Do not fill it.
Ideas from `mattpocock/skills` (`to-spec`, `to-tickets`, MIT) and from the advice of GitHub for its agent.

## Function

```markdown
## In short
<Who has which problem today. What they will be able to do. Why it is worth it. No technical word.>

## Today
<What the product does now, and what people do instead.>

## Expected
<What the person does and sees, step by step. A screen or a diagram if it helps.>

## For the technician
- **Decided**: <decision> because <reason>
- **Contracts**: <data, address, format, right, limit>
- **To reuse**: <module, component, library that already does a part>
- **Traps**: <old data, order of release, performance, security>

## Checks of success
- [ ] Given <situation>, when <action>, then <visible result with a value>
- [ ] <refused, empty or broken case>: <what the person sees>
- [ ] <automatic test that protects it>
- [ ] <page of documentation that explains it>

## Not included
- <what a reader could expect> → <issue or reason>

## Sources
- <link>, <date>: <what it changed in the decision>
```

## Bug

Studies of bug reports find the same three things most useful: steps to reproduce, error text, and small test case. Wrong or
missing steps cost the most time (Bettenburg and others, 2008).

```markdown
## In short
<What goes wrong, for whom, how often, and how serious. No technical word.>

## To see it
1. <start: version, account type, device, data>
2. <action>

**Expected**: <…>  **Real**: <exact message or image>

## For the technician
- **Cause**: proved (`file:line`, how) | supposed (why) | unknown
- **Since**: <version or commit, if known>. **Way around**: <…>

## Checks of success
- [ ] The steps above give the expected result
- [ ] A test fails without the correction and passes with it
- [ ] <near case that must continue to work>
```

## Parent of several issues

```markdown
## In short
<The problem, the people, the result when everything is finished.>

## Why now, and how we will know that it worked
<One measure: today's value, expected value, date to look at it.>

## Decisions
- <decision> because <reason>. Refused: <other option>, because <reason>

## Parts, in order
<Use the native sub-issues. If they do not exist: a list of links, with what blocks what.>

## Not included
```

## A check, before and after

| Weak | Strong |
|---|---|
| The search is fast | With 10,000 orders, the first results appear in less than 1 s |
| Errors are handled | Without network, the text typed stays and "Try again" appears |
| The export works | The file opens in a spreadsheet, with accents, one line for each order |
| Good on mobile | At 360 px wide, nothing goes out of the screen and each button is 44 px high at least |
