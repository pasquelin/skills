# Android phones, tablets, foldables

Last check: 2026-12-30. Bases: https://developer.android.com/design/ui/mobile , https://m3.material.io , https://developer.android.com/docs/quality-guidelines

| Subject | Rule |
|---|---|
| Touch zone | 48 × 48 dp, also when the drawing is smaller. |
| Text | In `sp`, with the roles of the theme. Test at 200 %. |
| Contrast | 4.5:1 for text, 3:1 for icons and surfaces. |
| Navigation bar | Three to five sections of equal importance, the same on each screen. |
| Main action | One floating button at most, and only if the screen has one clear main action. |
| Back | The gesture of the system closes the keyboard, the sheet, then the screen. Do not take it for something else. |
| Predictive back | The person sees the destination during the gesture. Apps that target Android 16 have it by default: test it. |
| Edge to edge | From target API 35, the content goes behind the bars. Use the insets: bars, gestures, camera, keyboard. |
| Edges | No touch or drag control in the zones of the system gestures. |
| Short message | A snackbar for a result, with "Undo" if possible. Never for an error that needs a decision. |

## Width of the window, not name of the device

| Class | Width | Layout |
|---|---|---|
| Compact | under 600 dp | Navigation bar, one pane. |
| Medium | 600 to 839 dp | Navigation rail, one pane or two. |
| Expanded | 840 dp and more | Rail or drawer, list and detail. |

There are also a large class (1200 dp) and an extra-large class (1600 dp). A phone in landscape is wide but low: look at the height too.

For an application that targets Android 16, the system ignores a fixed orientation or size on screens of 600 dp and more. So each screen must accept all
sizes. A fold or a rotation keeps the scroll, the text and the selection. Nothing important is on the hinge.

## Look

- Material 3 gives roles for colours, types and shapes. Give them your identity: it is a base, not a costume.
- Dynamic colour takes the colours of the wallpaper. Use it only if the brand accepts it. Never for a colour that has a meaning.
- Themed icon, light and dark theme, and the animation scale of the system.

## React Native and Flutter

- Do not give the iOS look to Android: back arrow, switches, date selection and alerts follow the platform.
- Verify the ripple or another visible answer at each touch.
- Test on an inexpensive phone too: slow lists and late keyboards show there first.
