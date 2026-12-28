# MCP

Last check: 2026-12-27, specification **2026-07-28**. Index of all the pages: https://modelcontextprotocol.io/llms.txt

## Two generations

| Subject | until 2025-11-25 | 2026-07-28 |
|---|---|---|
| Start | `initialize`, then `notifications/initialized` | none. Version and capabilities in the `_meta` of each request |
| Presentation of the server | answer to `initialize` | `server/discover`, required |
| Session | `Mcp-Session-Id` | none |
| Question to the user | request from the server | result `input_required`, then the client calls again |
| Changes of the list | open connection | `subscriptions/listen` |
| Lists | — | `ttlMs` and `cacheScope` required, stable order |
| Roots, Sampling, Logging, HTTP+SSE | present | deprecated: do not start with them |

Read the version of the SDK in the project and the versions of the clients. Most need both generations for some time: let the SDK
negotiate, and test an old client and a new one. Changes: https://modelcontextprotocol.io/specification/2026-07-28/changelog

## State

The server does not know "the current connection". A tool that opens something returns an identifier (`scene_id`), and the next
calls send it. It is opaque and it expires. Its lifetime is in the description. The server checks the rights at each call: the
identifier is not a right. The list of tools can depend on the rights of the caller, not on earlier calls.

## Results and errors

- `structuredContent` that obeys `outputSchema`, and the same JSON as text for older clients.
- Error that the model can correct (value, rule, service): normal result with `isError: true`. Unknown tool or malformed request: JSON-RPC error.
- `annotations` (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`): true values. They help the client. They protect nothing.

## Transport

- **stdio** for a local program. Only the protocol goes to the standard output; logs go to the error output.
- **Streamable HTTP** for the network. Check `Origin`, listen on `127.0.0.1` if it is local, limit size, time and rate.

## Security

Official page: https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices. To check:

- the access token is made for this server; never pass the token of the client to another service;
- small permissions, and more only when an action needs them;
- addresses given by the model: refuse the internal network and the redirects to it;
- paths: resolve them, then check that they stay in the permitted folder. Commands: a list of arguments, never a shell text;
- a local server has the rights of the user: show its exact command before the installation, and fix its version;
- output of third parties: mark it as data, limit its size.

## Test

`npx @modelcontextprotocol/inspector --cli` lists and calls the tools in a script (ask before the download). Test in the real client also: names,
limits, confirmation and cut results differ. Load: test many calls at the same time, a cancellation and a lost answer.
