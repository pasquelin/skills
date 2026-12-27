# Areas of an audit

For each one: does it apply? Then answer with evidence. The questions are a start: the project can have its own risks. Rules and versions change:
read the official source today, and give its date.

| Area | Questions that find real defects |
|---|---|
| **Purpose** | Does the product do what it says? Which functions are partial, hidden or never finished? |
| **Architecture** | Can you name the parts and what each one must not do? Do dependencies go in one direction? Where does one change touch ten files? The same rule written in two places? |
| **Behaviour** | Empty, zero, very large, special characters, time zones, two requests at the same time, stop in the middle, second attempt? Errors swallowed? |
| **Data** | Who validates? Transactions? Migrations that go back? Backup **restored one time**? Data deleted when it must be, and kept when it must be? |
| **Security** | Each entry from outside: who can call it, with which data? Rights checked on the server **for each object**? Secrets in the code or the history? Injection, files, addresses given by a user? What does an error show? |
| **Private data** | Which ones, why, how long, who sees them, in which logs? |
| **Tests** | Do they fail when the behaviour breaks? Which important path has none? Unstable or disabled ones? How long do they take? |
| **Delivery** | Can a new person build and start it with the text only? Does the CI refuse a defect? Return to the previous version? Same result two times? |
| **Operation** | How do you know that it is broken before a user tells it? Limits, timeouts, retries, full disk, service of a third party that stops? |
| **Performance** | Which measure exists? Work that grows with the data (query in a loop, complete list, everything in memory)? Without a measure: write what to measure, not "it is slow". |
| **Dependencies** | Known vulnerabilities (tool of the ecosystem), abandoned, two for the same use, licence that forbids the use, no lock file? |
| **Debt** | Dead code, copies, old temporary solutions, files that everybody fears, two ways to do the same thing? |
| **Interface** | Keyboard, contrast, screen reader, small screen, waiting, empty and error states, languages? |
| **Documentation and agents** | False commands, missing decisions, rules too long? |
| **People** | Does one person alone know an important part? (Give numbers, no names.) |

By type, look also at:

- **Library**: public interface, compatible versions, small size, examples that work.
- **Desktop or mobile**: update, signature, stored secrets, offline, data of an older version.
- **3D engine or game**: frame time, memory of the graphics card, loss of the device, still image and motion.
- **AI product**: hostile text in the data, rights of the tools, cost, evaluation, what occurs when the model is wrong.
- **Infrastructure**: open ports, rights too large, state not in the code, cost without limit.

## Signs that a finding is false

The check exists higher in the path. The code is never called. The value comes only from the team. The framework does it already. A decision explains it.
A test proves the contrary. The tool only recognized a word.

Ideas from `MatiDegli/engineering-skills` (CC-BY-4.0), `kevinpatrickrobbins/codebase-audit`, `GuidanceStudio/tech-audit-skill` (MIT) and
`trailofbits/skills`. No text copied.
