---
name: quality-design-system
description: Makes each screen use the shared components and design tokens of the project, never custom code beside them - finds or creates the component before the page, removes hand-written buttons, cards, colours and spacings, installs a lint that refuses them. Use it before and after each work on an interface, in any framework, for "design system", "atomic design", "composants réutilisables", "trop de custom", "les pages ne se ressemblent pas", a theme or Storybook. For copies of logic, see quality-dead-code.
allowed-tools: Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/ui.py" *)
---

# quality-design-system

A page arranges components. It does not draw them. One need has one component, and one value has one token.

**The usual error of an AI is custom markup in the page**: it is quick, it looks right, and it makes one more button. So the order is fixed:
the inventory first, then the component, then the page.

Fixed: this order, the proof on the screen, and the limits. The steps are a tested default, not a ceiling. The
project's own design rules have priority over this text.

## 1. Inventory

`<skill>` is the folder of this file. On Windows, use `py -3`.

```bash
python3 <skill>/scripts/ui.py [paths…]         # components, tokens, and what is written by hand
python3 <skill>/scripts/ui.py --diff <file>    # only the lines that a diff of quality-review adds
```

Give `--layer <folder>` if it does not find the shared folder. Read also the rules, the catalogue (Storybook) and the theme of the project.
Then open the components that are near your need: their variants, sizes, slots and states.

## 2. Decide, for each element of the screen

Take the first line that is true:

| Case | Action |
|---|---|
| A shared component does it | Use it, with its props. No class or style that changes its look. |
| A variant, a size or a slot is missing | Add it **in the component**, with a name that tells its purpose. |
| Several components together do it | Compose them. Used in two places: give the composition a name and share it. |
| The library of the project has it (shadcn/ui, Radix, MUI, native platform) | Add it to the shared folder, with the project's tokens. |
| Nothing does it | Create a shared component. Say which one is nearest and why it does not fit. |

- Layout belongs to the page: position, grid, gap between components. Look belongs to the component: colour, inner space, border, text, states.
- A pattern that you write for the second time becomes a component **now**, not later.
- A component of one feature stays in this feature, but it is made of shared ones.
- Do not make a component with ten options for two needs. Two clear components are better.

**A new component** has: a name from the project's vocabulary, only tokens, its states (hover, focus, disabled, loading, error, empty),
keyboard and screen reader, both themes, and long texts. Put it at the project's level: atom, molecule, organism, or the names that it uses.
Add it to the catalogue if there is one.

## 3. No design system yet

Do not invent a new look. Extract the one that exists: take the most frequent values and elements of the inventory, propose a short list (colours by
role, spaces, text sizes, radii; then Button, Input, Card, Dialog), and agree on it with the user. Then create, in this order: tokens, simple
components, compositions.

## 4. Correct what exists

The leads of the script are not proofs: a dynamic position needs an inline style, a chart needs its own colours. In a whole project, first give
the list and propose an order: the most repeated pattern first. After agreement, replace one pattern in **all** its places, look at the
screens, then take the next one. If two versions differ, ask which one is right: do not average them.

## 5. Make it an obligation

A text asks. A check obliges. Read `references/enforce.md` to install a lint that refuses custom code and tells the agent
what to use instead. Propose it when the project has none, and install it only with agreement.

## 6. Prove

- Start the script again on the diff: no lead without a reason.
- Look at the real screen: each state, both themes, narrow and wide, beside a similar page. If you cannot see it, say so.
- A changed shared component changes all its pages: look at its most used ones.

## Limits

- Do not redesign: same look, unless the user asks for a new one.
- No new interface library, font or icon set without agreement.
- Never remove a rule or add an exception to make a check pass. Commit and push only if asked. Write no notes file.

## Report

Components used, extended and created, with the reason for each new one. Custom code removed: places, what replaces it. Exceptions
kept, and why. What was not looked at on a screen.
