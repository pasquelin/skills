# Design a catalog

## Names and descriptions

- `domain.object_action` or `object_action`: one order for all, one verb for one meaning (`get`, `list`, `create`, `update`, `delete`).
- Allowed in MCP: letters, digits, `_`, `-`, `.`; 128 characters at most. Some model providers refuse the dot: test the real client.
- First sentence: what the tool does, on what, and its effect. Then: when to use it, and which near tool to use instead.
- Say it once. Do not repeat the schema in the text. Words that a user says help the search.
- Order the list always in the same way: the prompt cache of the model then works.

## One tool or several

Join two tools only if purpose, permission and recovery after an error are the same. Separate reading from writing.

| Sign | Correction |
|---|---|
| Two tools with almost the same description | join them, or tell the difference in the first sentence |
| Many optional fields that exclude each other | separate tools, or a `oneOf` |
| `execute(action, params)` with a free text | keep it only behind a search that gives the exact schema, and validate |
| Always the same three calls in sequence | one tool for the task, or a batch |
| One tool for each button of the interface | tools for the tasks of the user |

## Input

Strict types, enumerations, units in the name (`timeout_ms`), limits, default values written. `additionalProperties: false`.
Clear identifiers: `mesh_id`, not `id`. Accept what the previous tool returned. Do not guess a dangerous target: ask for it.

## Discovery for a large catalog

1. **Catalog**: domains, with one line each.
2. **Search**: words of the task → 5 names with one line. Filter by permission before the search.
3. **Contract**: complete schema of the tools selected.
4. **Execution**: short result.

Keep the 3 to 5 most used tools always visible. Use the search of the model provider or of the client if it exists. Do not
change the list of tools in the middle of a conversation: it cancels the prompt cache. Add at the end, or keep one stable
`call_tool`. Start with a word search. Add vectors only if the measure of selection asks for it.

## Results

- Return what the next decision needs: identifier, revision, changed fields, state. Not the complete document.
- Lists: pages, a total, and a cursor. Large content: a link, or a file. Say when something was cut, and how to get the rest.
- An `outputSchema` lets code mode work with exact types.
- Long work: return a job identifier and its state at once. "Accepted" is not "finished".

## Errors

An error lets the agent correct itself: a stable code, what is wrong, the values permitted, what already happened, whether to try
again. Example: `REVISION_CONFLICT: mesh m_12 is at r8, you sent r7. Nothing changed. Read it again.`

## Writes

- **Repeat without danger**: the caller sends an operation key; the same key gives the same result, not a second object.
- **Conflict**: the caller sends the revision that it read.
- **Batch**: say if it is all or nothing. If not, give the result of each part. Limit its size.
- **Preview** (`dry_run`) for a large or permanent change, then confirmation by a person in the client. Undo when the product can.
- Record who, what, when and the result, without private content.

## Versions

Add an optional field: compatible. For the rest, make a new tool. Mark the old one as deprecated, with its successor and a date.
Remove it when the measure shows that nobody calls it.

Sources: https://modelcontextprotocol.io/docs/develop/clients/client-best-practices ·
https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool (more than 30 to 50 visible tools: selection degrades) ·
`tool-design` of `muratcankoylan/Agent-Skills-for-Context-Engineering` (MIT). Last check: 2026-12-27.
