[All the skills](README.md) · [Français](../fr/design-desktop.md)

# design-desktop

**One command, from the need to a window that a person can use for hours.**

## Why

An AI puts a web page in a window: no menu, no shortcut, giant controls, and a panel that forgets its size.

## When to use it

- You want a new window, function or application for macOS or Windows.
- A work tool is dense and hard to read.
- You want an audit of an Electron, Tauri or native application.

## What it will do

1. Reads the project, and asks three questions at most.
2. Finds the visual identity. If there is none, it starts `design-direction` alone.
3. Gives a place to each command: menu, toolbar, panel, shortcut.
4. Shows a mockup, and waits for your agreement before the code.
5. Checks the real window: keyboard, sizes, full tables, themes, states.

## Examples

| You say | What happens |
|---|---|
| "/design-desktop add the alarm history" | The regions, a mockup, then the code after your agreement. |
| "This dashboard has too much in it" | What stays visible, what moves, and why. |
| "Does my app feel native on Windows?" | The differences from the habits of the system, by gravity. |

## What you get

A mockup, then windows checked with captures. For an audit, a list with priorities.

## Limits

- You decide. It can say no to an idea, with a reason and another way.
- A capture on one system proves nothing for the other: it says which one it did not see.

## What it needs

A project for macOS or Windows, in any framework. The application must start, so that the skill can see the real windows.

[Installation](install.md) · [Instructions read by the agent](../../skills/design-desktop/SKILL.md)
