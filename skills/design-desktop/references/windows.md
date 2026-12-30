# Windows

Last check: 2026-12-30. Base: https://learn.microsoft.com/windows/apps/design/ . Sizes are in effective pixels (epx): the system applies the scale.

| Subject | Rule |
|---|---|
| Targets | 40 × 40 for touch. Many Windows computers have a touch screen. |
| Text | Segoe UI Variable. 14 for the body, 12 at the minimum, 20 of line height for the body. |
| Grid | Sizes, margins and positions in multiples of 4. 12 between zones, 16 from the edge of a surface to its text. |
| Navigation | Five sections or fewer: at the top is possible. Five to ten: at the left. |
| Width | From 1008: open pane. 641 to 1007: icons only. 640 and less: menu button. |
| Title bar | 32 high. Each empty part moves the window. Buttons of the system at the right. |
| Snap | The hover on the maximize button opens the layouts. A drawn title bar must keep this. |
| Dialog | The action at the left, the safe choice at the right. It is the opposite of macOS. |
| Error in a field | Beside the field, never in a dialog. |
| Shortcuts | `Ctrl`, `Alt`, `F2` to rename, `Del`, `Shift+F10` for the context menu. Write them in the menus and the tooltips. |
| Access keys | `Alt` shows the letters. The whole menu works with the keyboard. |

## Materials and theme

- Mica is for the background of a window that stays open. Acrylic is for what appears and disappears, such as a menu.
- With transparency off, a plain colour replaces them. Verify the contrast on this one too.
- Follow the light or dark theme and the accent colour. Contrast themes replace your colours: use the colours of the system, and look at the result.

## Habits

- Closing the main window quits. If the application continues near the clock, say it the first time and permit the choice.
- Notifications of the system for an event that arrives when the window is not in front. No sound for a normal success.
- Several screens with different scales are usual: 100, 125, 150 and 200 %. Move the window from one to the other and look at the text.
- Install, update and restart never cut a work in progress without agreement.

## Electron and Tauri

- `titleBarOverlay` keeps the real buttons of the window with a drawn title bar. Prefer it to buttons in HTML.
- A menu in the window, or a command search with the shortcuts, replaces the menu bar of macOS. Do not leave the default menu of Electron.
- Use Segoe UI Variable, then Segoe UI. Do not deliver the font of Apple.
- Web content must obey `forced-colors`: borders and focus that exist only as a shadow disappear there.
- Verify the high scale: icons in SVG, no line of half a pixel.
