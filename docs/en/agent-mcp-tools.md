[All the skills](README.md) · [Français](../fr/agent-mcp-tools.md)

# agent-mcp-tools

**Give an AI the right tools, even when your product has a thousand actions.**

## Why

Each tool that you expose costs tokens, and too many tools make the AI choose badly. MCP and UTCP are two ways to give tools to an AI.

## When to use it

- Your project has or wants an MCP server or a UTCP manual.
- The agent selects the wrong tool, or calls it badly.
- The list of tools fills the context.

## What it will do

1. Measures the catalog: tokens, similar tools, missing descriptions, broken rules.
2. Finds where the actions are defined, and how many copies exist.
3. Removes copies and vague tools, then decides what the AI sees at once and what it searches.
4. Builds from one registry, with thin adapters for each protocol.
5. Tests with real requests: right tool, refused right, repeated write.

## Examples

| You say | What happens |
|---|---|
| "Our agents choose the wrong tool" | Names and descriptions corrected, then the selection measured again. |
| "Audit my MCP server" | Tokens of the catalog, errors, and what to correct first. |
| "Must I use MCP or UTCP?" | A choice from your clients and your needs, not from fashion. |

## What you get

Before and after: number of tools, tokens, right selections, tasks that succeed.

## Limits

- Calls no real tool that writes, pays or deletes.
- Does not make an old name fail without agreement: it can leave the list and still answer.

## What it needs

Python 3.8.

[Installation](install.md) · [Instructions read by the agent](../../skills/agent-mcp-tools/SKILL.md)
