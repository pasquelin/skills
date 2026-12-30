# iPhone and iPad

Last check: 2026-12-30. Base: https://developer.apple.com/design/human-interface-guidelines . Read the page of a component before you replace it.

| Subject | Rule |
|---|---|
| Touch zone | 44 × 44 pt by default, 28 × 28 pt at the very least. |
| Text | 17 pt by default, 11 pt minimum. Use the text styles of the system, so that Dynamic Type works. |
| Contrast | 4.5:1 up to 17 pt, 3:1 from 18 pt or in bold. |
| Tab bar | It navigates. It never does an action. It stays visible, except under a modal view. |
| Tabs | Few, with an icon and one word. Avoid the "More" tab. Do not hide or disable a tab: explain why it is empty. |
| Badge | Only for critical information. |
| Toolbar | One main action, at the trailing side. The title says where the person is, not the name of the application. |
| Back | Standard button at the leading side, and the swipe from the edge. Never block it. |
| Sheet | A short task that belongs to the screen. It closes with a swipe. Ask before a loss of data. |
| Reach | The middle and the bottom are easier to reach. Put frequent actions there. |

## Liquid Glass

Since iOS 26, bars and controls float above the content in this material. The standard components take it alone.

- Keep it for navigation and controls. Do not put it in the content, and do not put glass on glass.
- Let the content go below the bars. Do not paint a background behind them.
- Avoid a label with a colour near the content below it.
- Look at the screen with "Reduce Transparency" and "Increase Contrast".

## iPad

- A tab bar is at the top, and can become a sidebar. Use it when there are many sections. Show two levels at most in a sidebar.
- The person changes the size of the window: test narrow, half and full. The place in the application does not change.
- Keyboard and pointer: usual shortcuts, visible focus, drag and drop between zones.

## React Native and Flutter

- Take the safe areas from the system, never a fixed margin.
- Use the native navigation stack: it brings the swipe, the large title and the correct transition.
- Do not block the text scale. If a layout breaks, change the layout.
- Do not give the Android look to iOS: switches, date selection, alerts and share sheets are native.

Pages: `/accessibility`, `/layout`, `/typography`, `/tab-bars`, `/toolbars`, `/sheets`, `/sidebars`, `/materials`.
