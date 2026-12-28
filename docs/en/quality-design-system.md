[All the skills](README.md) · [Français](../fr/quality-design-system.md)

# quality-design-system

**Pages arrange components. They do not draw them.**

## Why

An AI likes to draw a new button in each page. It is quick, it looks right, and after a month no page looks like another.

## When to use it

- You build or change a screen.
- The pages do not look like each other.
- The code has too much custom style.

## What it will do

1. Lists the shared components, the tokens, and what is written by hand.
2. Chooses for each element: use, extend, compose, or create a shared component.
3. Builds the component first, then the page.
4. Replaces custom code, one pattern at a time, in all its places.
5. Proposes a lint that refuses custom code and names the component to use.

## Examples

| You say | What happens |
|---|---|
| "Add a settings page" | A page made of the shared components. |
| "Our pages do not look like each other" | The differences, the most repeated first, then the correction. |
| "Stop the AI from writing custom buttons" | A lint that gives an error with the right component. |

## What you get

The components used, extended and created, and the custom code removed.

## Limits

- Does not change the look of your product, unless you ask.
- A lint does not see everything: two names can hide the same need. The skill compares them.

## What it needs

git and Python 3.8. React, Vue, Svelte, HTML, SwiftUI, Compose and Flutter. The lint is installed only with your agreement.

[Installation](install.md) · [Instructions read by the agent](../../skills/quality-design-system/SKILL.md)
