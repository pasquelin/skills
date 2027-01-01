# Web

Last check: 2027-01-01. Rules: [WCAG 2.2](https://www.w3.org/TR/WCAG22/). Patterns and keys: [ARIA APG](https://www.w3.org/WAI/ARIA/apg/patterns/).

## Tool

`node <skill>/scripts/walk.mjs <url> [--state login.json] [--tree]`, from a folder that has `playwright` and `@axe-core/playwright`. `<skill>` is the folder of `SKILL.md`.
If they are absent, ask, then install them in a temporary folder. In the project, only if the user wants a test that stays.
It changes nothing, but it opens the page: use a test account. For a menu, a dialog or an error, write the same checks after the action.

| Line | Then |
|---|---|
| `axe` | True defects, almost always. `review`: decide with a capture. |
| `mouse only` | Clickable, but no keyboard: use `button` or `a`. |
| `focus` | `invisible`, `covered` or `trap`: confirm with a capture. |
| `zoom` | Overflow at 320 px, which is 400 %. Maps and data tables are exempt. |
| `motion` | Runs although the person asked for less. |

With `--tree`, read the page as a blind person: does each name have a sense alone? Are headings a correct summary?

## Values

| Subject | AA | Rule |
|---|---|---|
| Text | 4.5:1. Large (24 px, or 18.66 px bold): 3:1 | 1.4.3 |
| Border of a field, icon, state | 3:1 | 1.4.11 |
| Target | 24 × 24 px, or enough space. Aim at 44. | 2.5.8 |
| Text at 200 %, then larger spaces | Nothing cut or covered | 1.4.4, 1.4.12 |
| Focus | Visible, and not fully hidden by a fixed bar | 2.4.7, 2.4.11 |
| Motion that starts alone, over 5 s | Pause, stop or hide | 2.2.2 |
| Content on hover | Closes with Escape, stays under the pointer | 1.4.13 |
| Drag | Another way with a simple press | 2.5.7 |

## Where AI is often wrong

- `outline: none` without a replacement. Use `:focus-visible`.
- `placeholder` as the only label.
- `role="menu"` for site links: use `nav`, a list, and `aria-expanded` on the button.
- `aria-hidden` on a parent of an element that receives the focus.
- `tabindex` above 0. Order in CSS different from the DOM.
- `aria-live` region created together with its message: it must exist before.
- Page change without a new `title` or focus, in an application with one page.
- `user-scalable=no`, `lang` absent or wrong, heading chosen for its size.
- `autocomplete` absent on name, email, address, password (1.3.5).
- Custom list or date picker, when `select` or `input type="date"` is enough.

## Stay correct

Put axe in the end-to-end tests with the tags `wcag2a wcag2aa wcag21a wcag21aa wcag22aa`. Without the last one, it ignores the target size.
In the code: `eslint-plugin-jsx-a11y`, or the equal for the framework.
