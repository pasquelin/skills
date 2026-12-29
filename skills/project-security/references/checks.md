# What to verify

Last check: 2026-12-29. Bases: https://owasp.org/Top10/ , https://github.com/OWASP/ASVS , https://cheatsheetseries.owasp.org
Read the sheet of a subject before you correct it.

| Part | Questions that find real defects |
|---|---|
| **Rights** | Is the owner or the company verified for **each object**, on the server? Also in lists, exports, files, counters, search, messages in real time? Can a user send `role`, `ownerId` or `price`? Does a removed right act at once? |
| **Accounts** | Same answer and same time for an unknown account? Limit of trials by account **and** by address? Reset link: one use, short, random? Second factor asked also on the other paths (API, reset, old client)? |
| **Sessions, tokens** | Signature, issuer, audience and end verified? Cookie `HttpOnly`, `Secure`, `SameSite`? Closed everywhere after a new password? Is a decoded token trusted without verification? |
| **Input** | Parameters in each query, also `ORDER BY` and column names? Type, size and list of values verified on the server? What if an object arrives where a text is expected? Size of lists and depth of GraphQL limited? |
| **Output** | HTML of a user cleaned? Error without stack, query or path? Does an object give more fields than the screen shows? |
| **Files** | Real type read, size limited, new name, outside the web folder? Short signed link for private files? `../` and archives refused? |
| **Addresses** | The server opens an address given by a user: allowed hosts, internal networks refused, also after a redirect? |
| **Money, limits** | Two requests at the same time? Same request two times? Negative number? Price calculated on the server? |
| **Webhooks, queues** | Signature verified on the raw body, old messages refused, second delivery without effect? |
| **Secrets** | None in the code, the image, the logs or the client? Different for each environment? Who can replace one, in how long? |
| **Settings** | CORS with a list, no `*` with cookies? Debug, introspection and example accounts off in production? Database and admin closed to the internet? |
| **Dependencies** | Known defect on a path that is used? Lock file respected in the CI? Install scripts? Package that nobody maintains? |
| **CI** | `pull_request_target` with code of a stranger? Text of an issue in a command? Rights of the token? Actions fixed to a commit? |
| **Mobile, desktop** | Tokens in the system store, not in plain files? No secret in the binary? Deep links and messages between windows verified? Signed updates? |
| **AI** | Text from outside is data: can it start a tool? Rights of the tools equal to those of the user? Output cleaned? Cost limited? |
| **Traces** | Who did what, on which object, without passwords or tokens? Does somebody see 1,000 refused logins? |

## False friends

- An identifier that cannot be guessed is not a right.
- Hidden in the interface is not refused by the server.
- `md5` for a cache key, `Math.random` for a colour: no defect.
- A public key of a map or an analytics service is public. Verify only its limits of domain and use.
- A constant inside a query is not an injection. Follow the value to its source.
- A defect in a development tool does not reach the users. Say it, with a low level.
