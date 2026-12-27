# UTCP and code mode

Last check: 2026-12-27, UTCP 1.x. Specification: https://github.com/universal-tool-calling-protocol/utcp-specification

UTCP describes how to call a tool directly with its own transport (HTTP, command line, WebSocket, file, MCP). A **manual** is a JSON
file: `utcp_version`, `manual_version`, `tools`. Each tool has `name`, `description`, `inputs`, `outputs`, `tags` and
`tool_call_template`. There is no server between the agent and the service.

## MCP, UTCP or both

| Need | Usual choice |
|---|---|
| To be used by known AI applications | MCP: many more clients |
| An HTTP API or a command line that exists already, and an agent that you control | UTCP, without a new server |
| State, confirmation, local application, notifications | MCP |
| Both types of clients | one registry, two adapters generated from it |

UTCP is younger, with fewer users. Compare on the same tasks before you replace something that works.

## Check a manual

- The client calls the service itself: the **service** validates and authorizes. Nothing stands in the middle to refuse.
- Secrets are names of variables, never values. A public manual shows all its addresses.
- A manual that comes from another person can start a command or call an internal address. Permit only the transports that you need.
  Load only the sources that you trust.
- Versions: `manual_version` changes with the content. The manual comes from the build, so that it cannot differ from the code.
- Licences: the reference libraries and `code-mode` are under MPL-2.0. Check that the project accepts it.

## Code mode

The model writes a short program that calls the tools. Only its final result returns to the model. It is useful for many calls
in sequence, loops, and large results to filter. It is useless for one call.

- Sources: the client documentation of MCP, `@utcp/code-mode`, or the function of the model provider. Prefer what exists.
- **Isolated sandbox**: no network, no file, no secret. Its only way out is the typed functions. Limit time, memory, output and number of calls.
  The `vm` module of Node is not a security limit.
- **Each call passes through the same permissions** and the same confirmation as a direct call. To accept the program is not to accept all.
- An error in the middle: tell what was already done. Give the writes an operation key.
- Announced gains (up to 98 %) come from examples of vendors. Measure on your tasks: tokens, time and success.
