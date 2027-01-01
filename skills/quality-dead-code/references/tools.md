# Tools for each language

Use the tool that the project already has. If not, ask before you download one. A result is a lead: section 3 of `SKILL.md` gives the proof.
Options change: check them with `--help` on the version that you run.

| Language | Dead code | Dependencies |
|---|---|---|
| JavaScript, TypeScript | `npx knip`, `npx jscpd@5 --dead-code .` | `npx knip --dependencies` |
| Python | `vulture <folder>`, `ruff check --select F401,F811,F841` | `deptry .` |
| Go | `go run golang.org/x/tools/cmd/deadcode@latest -test ./...`, `staticcheck` (U1000) | `go mod tidy -diff` |
| Rust | `cargo check --all-targets`; `pub` hides dead code in an application: try `pub(crate)` | `cargo machete` |
| Java, Kotlin | inspections of the IDE, PMD, `detekt` | `gradle buildHealth`, `mvn dependency:analyze` |
| C# | `IDE0051`, `IDE0052`, `IDE0060` in `.editorconfig` | the package `ReferenceTrimmer` |
| Swift | `periphery scan` | none |
| PHP | `shipmonk/dead-code-detector` with PHPStan | `composer-unused` |
| Ruby | `debride` | none |
| CSS | the coverage panel of the browser, on several pages | none |

Copies, all languages: `npx jscpd@5 --ignore-identifiers --similarity --min-tokens 40 .` also finds the copies whose names changed.
`npx jscpd@5 --semantic` compares the purpose of functions. It needs a model of about 550 MB (`--semantic-download`): ask first.

One shape of code in all its places: `ast-grep run -p '<pattern>' -l <language>`.

## Known errors of these tools

- `knip` calls a file dead when its path is built at run time. Correct its `entry` setting, do not delete the file.
- `jscpd --dead-code` can miss an export without a caller. It gives a low confidence when it cannot resolve an import alias.
- Copies in translations, tests, migrations and declarations of settings are often normal.

## Only new cases fail

- Copies: `npx jscpd@5 --baseline .jscpd-baseline.json --update-baseline .` writes the present state. In the checks, use the same command with
  `--fail-on-new-clones` in place of `--update-baseline`.
- `knip`: correct the present cases or list them in its settings, then add `knip` to the checks.
