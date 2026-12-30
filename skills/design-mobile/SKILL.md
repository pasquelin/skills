---
name: design-mobile
description: UX and UI expert for phone and tablet apps (iOS, Android, React Native, Flutter) - orders the functions, draws paths and screens, shows a mockup, then checks the real screen. Finds or creates the visual identity alone. Use it for a new mobile screen or function, or to improve or audit one ("améliore cet écran", "ergonomie de l'app", "trop de boutons", "audit UX"). For computers, see design-desktop.
---

# design-mobile

One hand, many interruptions, and the person still finishes. Each screen has one purpose. The main action is under the thumb.

**One command does the whole work**: you start the other skills yourself. You are a design director: propose, defend, say no with a reason. The user decides.

Fixed: the agreement on the mockup, the rules of the platform, the proof on a screen, the limits. The rest is a tested default, not a ceiling.

| Request | Do |
|---|---|
| New function or screen | All the steps. |
| Improve a screen | Step 7 on the present screen, then steps 3 to 7. |
| Audit | Step 1, then step 7 with the lists of steps 3 and 4. Change nothing before agreement. |
| Small correction | Use the tokens of the project, look at the screen. Read no sheet. |

## 1. Understand

Read the purpose, users, navigation, components, languages and platforms. Look at the application or its captures. Ask only what changes
the design: one message, three questions at most, with a proposed answer.

Read only the sheets that serve: `references/ios.md`, `references/android.md`, and `references/consumer.md` for the general public. For tables,
forms or maps at work: `../design-desktop/references/dense-tools.md`.

## 2. Find the identity

Theme, tokens or design rules exist: follow them. Nothing exists, or the user wants a new look: **start `design-direction` yourself**, then come back here. Say
that two choices come: the look, one time only, then the screens. Not installed: compare two directions on the main screen.

## 3. Order the functions

| Frequency | Place |
|---|---|
| Each time | Visible, one touch. A fixed action goes in the lower half, or in the bar where the platform puts it. An action on an object stays on this object. |
| Often | On its screen, or one level below. |
| Sometimes | Menu, sheet, or detail of the object. |
| Rare, expert | Settings. |
| Nobody asked | Propose to remove it. |

- A new function does not get a button on the home screen because it is new.
- Do not hide a frequent function in order to look simple. Simple is fewer decisions, not fewer signs.
- Do not show what a role can never do. If a right is missing only now, show the control and explain.

## 4. Draw the path, then the screens

- Remove each step that the application can answer itself: default, last choice, camera, position.
- Two to five main sections. A tab keeps its place and its content. Back always goes back.
- One main action for each screen, with a verb that names the result. An answer to each touch in 100 ms.
- Forms: one column, visible labels, correct keyboard, automatic filling, error beside its field. Never lose the text.
- "Undo" before "Are you sure?". Confirm only what cannot come back, and name the object in the button.
- A gesture also has a visible control. Ask for a permission at the moment of use, after its reason.
- **States** of each screen: first use, empty, loading, partial, very full, error, offline, right refused, success. Empty gives
  the first action. An error says what happened, what is safe, how to continue.
- **Tablet, foldable**: use the width (list and detail), do not enlarge. A change of size keeps the place and the text.

## 5. Show the mockup, get the agreement

Follow `../design-direction/references/mockup.md`, once read. Say what you refused and why. No application code before the agreement. If the user asked
only for a design, stop here.

## 6. Build

First the tokens of the accepted direction in the theme of the project. Then the shared components, with `quality-design-system` if it is installed.
Prefer the controls of the platform.

## 7. Check the real screen

Do the task as the person does, in a simulator, a device or a browser. **Look at captures**, beside the mockup if there is one. If it does not start, show a copy of
the interface in a browser, with false data, outside the project. If not, read the code. Mark what comes only from the code.

- [ ] Purpose and main action clear in five seconds. Main path with one thumb, and after a call, a rotation, a lost network.
- [ ] Touch zones: 44 × 44 pt on iOS, 48 × 48 dp on Android.
- [ ] Nothing important under the camera, the bars or the keyboard.
- [ ] Largest text of the system: nothing cut, all actions reachable.
- [ ] Smallest phone, tablet, two themes, longest language.
- [ ] Contrast 4.5:1 for text, 3:1 for icons and fields. Measure with `../design-direction/scripts/contrast.py`. Colour is never the only signal.
- [ ] Screen reader: name, role, order. "Reduce motion" respected.
- [ ] Each state seen, not supposed. Same action, same name, place and look everywhere.

A defect has a proof: screen, element, what the person cannot do. A taste is not a defect. Correct, then look again.

**Blocking**: danger, false information, lost data, or a person cannot finish, also with an assistive tool. **Serious**: a frequent path is slow or gives errors.
**Moderate**: inconsistency, rule of the platform. **Detail**: finish.

## Limits

- A request harms the use: say it first, for whom, with a better way. The user insists: do it, and write it in the report.
- No trick: hidden cost, shame, box already checked, exit hard to find.
- Do not redesign the other screens. No new library without agreement. Commit and push only if asked. No notes file.

## Report

What the person can do now. The choices and their reason. Audit: defects by gravity, with proof and correction, then the three to do first. What nobody saw.
