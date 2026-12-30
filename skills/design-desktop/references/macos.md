# macOS

Last check: 2026-12-30. Base: https://developer.apple.com/design/human-interface-guidelines . Read the page of a component before you replace it.

| Subject | Rule |
|---|---|
| Targets | 28 × 28 pt by default, 20 × 20 pt at the very least. |
| Text | 13 pt by default, 10 pt minimum, font of the system. |
| Menu bar | All the commands are there, in the usual order: App, File, Edit, View, your menus, Window, Help. |
| Impossible command | Disabled in the menu bar, never removed. In a context menu, it is hidden. |
| Shortcuts | Keep the standard ones. Create one only for a frequent command. Never give another meaning to `Cmd+Z`. |
| Settings | `Cmd+,`, in the App menu. |
| Window | The frame and the buttons of the system. Full screen and free size. The title names the content, not the application. |
| Bottom edge | No critical action there, also in a sidebar: people push windows below the screen. |
| Sidebar | Two levels at most. The person can hide it. It closes alone when the window becomes narrow. |
| Toolbar | One main action, at the trailing side. The person can change its content. |
| Dialog | The main action is at the trailing side, Cancel is before it. `Return` accepts, `Esc` cancels. An action that destroys is never the default. |
| Close | Closing the last window does not quit an application that has documents or work in progress. |

## Touch screen

Since October 2026, the guide of Apple covers a Mac with a touch display. Touch is a second input, for short actions.
Keep the same layout, size and density. Give controls a larger invisible zone. What appears on hover must also have an access by touch.

## Materials

The standard bars and sidebars take Liquid Glass alone. Do not imitate it in the content. Look at the window with "Reduce Transparency" and "Increase
Contrast". Respect the accent colour of the person for selection and focus, unless the brand has a strong reason.

## Electron and Tauri

- Make a native menu with the standard roles. Without the Edit menu, copy and paste can stop working.
- Hidden title bar: keep the three buttons of the system, and leave their place free. Keep an empty zone to move the window.
- `Cmd` on macOS, `Ctrl` on Windows: write the shortcut of the current system in the interface.
- Give the native context menu to text fields. Follow the theme of the system during the use, not only at the start.
- Do not copy the pointer of the web: buttons keep the arrow. The hand is for links.
- Show the window when its first image is ready, with the correct background colour.

Pages: `/the-menu-bar`, `/windows`, `/toolbars`, `/sidebars`, `/keyboards`, `/designing-for-macos`, `/accessibility`.
