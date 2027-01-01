---
name: design-accessibility
description: Accessibility expert for websites, mobile and computer apps - does the real task with the keyboard, a screen reader tree, zoom and large text, corrects the barriers for disabled people, tests again. Use it to build, audit or fix for WCAG, RGAA, ADA or the European act ("accessibilité", "a11y", "personnes handicapées", "lecteur d'écran", "navigation au clavier", "déclaration d'accessibilité"). For attention and understanding, see design-psychology.
---

# design-accessibility

A disabled person does the same task as the others, alone, with their own tools.

Fixed: native elements first, a real test after each correction, no function lost, no false claim of conformity. The rest is a tested default, not a ceiling.

| Request | Do |
|---|---|
| Audit | Steps 1 to 3, then the report. Change nothing before agreement. |
| "Make it accessible", a known defect | Steps 1 to 5 |
| New screen or component | Step 4 while you write, then steps 2 and 5 |
| "Which law?", a declaration | `references/laws.md` only |

## 1. Choose the path

Take the tasks that count: find, sign in, fill, correct an error, pay, get help. Test the path, not the home page only.
Find the platform, its components and the tests that exist. Target: WCAG 2.2, levels A and AA, unless a law or the user says otherwise.

## 2. Do the task as they do

| Person | How they use it | What stops them |
|---|---|---|
| Blind | Screen reader: jumps by headings, lists, fields | No name, wrong role, silent change, order without sense |
| Low vision | Zoom 400 %, large text, high contrast | Cut text, two-way scroll, weak contrast, message far from the field |
| Colour-blind | Ordinary screen | Meaning given by colour alone |
| Cannot use a mouse | Keyboard, switch, voice | Clickable `div`, hidden focus, trap, drag only, name different from the visible text |
| Tremor | Finger or mouse | Small or close targets, action on press, time limit |
| Deaf or hard of hearing | Captions, text | Video without captions, telephone as the only contact |
| Vertigo, epilepsy | Reduced motion | Parallax, autoplay, more than three flashes per second |
| Attention, memory, reading | Calm, simple words | See `design-psychology`, sheet `people.md` |

- **Web**: `references/web.md`, then run `scripts/walk.mjs` without reading it. The script sees what automatic tools miss: keyboard, focus, zoom, motion.
- **Mobile or computer app**: `references/apps.md`.
- **Without a running product**: read the code, and say that nothing was tested.

Look yourself at each state: open menu, error, loading, empty, dialog, dark theme. A tool tests only what is on the screen.

## 3. Sort by barrier

| Gravity | Meaning |
|---|---|
| **Blocking** | One group of persons cannot finish the task |
| **Serious** | They finish with great effort, or with help |
| **Moderate** | Useless effort, another way exists |

One blocking defect is worth more than a score. Join the defects that have one cause: one component, one colour token.
Remove a finding if you cannot name the person and the moment. Advice above AA is an idea, not a defect.

## 4. Correct at the source

Take the first that is enough:

1. **Native element**: `button`, `a`, `label`, `dialog`, system control. It brings the role, the keyboard and the focus.
2. **Component of the project**: correct it once, for all the screens.
3. **ARIA or custom semantics**, last. A role promises a keyboard that you must write.

- The name contains the visible text, without the role: "Close", not "Close button". Do not add `aria-label` where a visible text is enough.
- An image that informs: say its purpose here. A decoration: empty alternative.
- An error: next to its field, in text, linked to it, announced, and the input stays.
- A dialog: focus enters, stays, and returns to its origin. Another change: announce it, do not move the focus.
- A drag, a swipe or a shake: give also a simple tap.
- A contrast: correct the token, and measure with `../design-direction/scripts/contrast.py`.

Never install an overlay that promises conformity: it does not repair the source.

## 5. Test again

Run again the same path, the same tool **and the functional tests**. An accessibility correction often breaks a function.
Add a check to the tests of the project, so that the defect does not return.

## Limits

- Zero defect in a tool does not mean accessible. Never write "conform": only a full audit on a sample, signed by a person, can.
- You did not hear a screen reader. Reading the tree is not a test with JAWS, NVDA, VoiceOver or TalkBack.
- Ask for a test by disabled persons before an important release. Never invent their words.
- Commit and push only if asked. No notes file.

## Report

First one sentence: who cannot do what today, and the first correction. Then by gravity:
**Where** · **Who is stopped, and when** · **Rule** (number and level) · **Correction**, in code or exact words · **Verified by**: tool, AI, or nobody yet.

End with what works, what was not tested, and five minutes of checks for a person with a real screen reader.
