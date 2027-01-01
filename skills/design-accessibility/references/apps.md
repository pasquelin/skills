# Mobile and computer apps

Last check: 2027-01-01. WCAG applies by screen: [WCAG2ICT](https://www.w3.org/TR/wcag2ict-22/), a note, and [WCAG2Mobile](https://www.w3.org/TR/wcag2mobile-22/), a draft.
Sizes, contrasts and large text are already in step 7 of `design-mobile` and `design-desktop`. Here: semantics, tools, traps.

## On each screen

1. Each control says its name, role, value and state, in the order of the eyes.
2. One card with five texts is one stop, if it has one action. Its second actions become custom actions.
3. A title is a heading. A new screen announces its title.
4. A change that matters is announced: error, result, end of loading.
5. Text at 200 % and the largest system size: nothing cut, all reachable by scroll.
6. An external keyboard reaches all, with a visible focus.
7. Reduced motion, bold text and high contrast are followed. Both screen directions work.

## Tools

| Platform | Check | Semantics |
|---|---|---|
| iOS 17, macOS 14 | `try app.performAccessibilityAudit()` in a UI test | `accessibilityLabel`, `.accessibilityElement(children: .combine)`, `.accessibilityAddTraits(.isHeader)` |
| Simulator | `xcrun simctl ui booted content_size accessibility-extra-extra-extra-large`, `increase_contrast enabled` | |
| Compose 1.8 | `enableAccessibilityChecks()`, then `onRoot().tryPerformAccessibilityChecks()`, with `ui-test-junit4-accessibility` | `contentDescription`, `Modifier.semantics(mergeDescendants = true)`, `heading()` |
| Android Views | `AccessibilityChecks.enable().setRunChecksFromRootView(true)` | `labelFor`, `accessibilityHeading` |
| Android device | `adb shell settings put system font_scale 2.0`, `adb shell uiautomator dump` | Put back `1.0` at the end |
| Flutter | `tester.ensureSemantics()`, then `meetsGuideline(...)` for targets, labels and contrast | `Semantics`, `MergeSemantics`, `ExcludeSemantics` |
| React Native | `getByRole('button', {name})`, then the native audits | `accessibilityRole`, `accessibilityLabel`, `accessibilityState` |
| Windows | `AxeWindowsCLI.exe --processname <name>`, not for Chromium content | `AutomationProperties.Name` |
| Electron, Tauri | `references/web.md`. Electron: Playwright opens the real window. | HTML |

These commands come from the official documentation. Check the options in the installed version.

## Traps

- A touchable zone without a role: `Pressable`, `GestureDetector`, `onTapGesture`, `Modifier.clickable` on a raw element.
- React Native: `accessibilityLiveRegion` is for Android only, `accessibilityViewIsModal` for iOS only. Do both.
- A layer on top: the screen reader still reads what is behind. Mark it as modal.
- Fixed height around a text. Font size in `dp` or without Dynamic Type.
- A swipe to delete without a custom action or a button.
- An icon drawn as an image, with its file name read aloud.
- Computer: a function without a menu, a shortcut that blocks the screen reader, a custom title bar without names.

## Stores

Apple publishes accessibility labels for each app, and plans to make them compulsory. Declare only what a person tested on a whole task.
[Rules](https://developer.apple.com/help/app-store-connect/manage-app-accessibility/overview-of-accessibility-nutrition-labels).
