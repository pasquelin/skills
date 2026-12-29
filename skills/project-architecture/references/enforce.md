# A check that refuses a bad import

Last check: 2026-12-29. Ask before you install. First the present state in a list, then only new defects fail.

## JavaScript, TypeScript, Vue, Svelte

`dependency-cruiser` (tested with 18.9, Node 22, 24 or 26). Rules: https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md

```bash
npm install -D dependency-cruiser
```

`.dependency-cruiser.cjs`. Adapt the folders to the shape that the user accepted:

```js
module.exports = {
  forbidden: [
    { name: "no-cycle", severity: "error", comment: "Move the common part to a third file.",
      from: {}, to: { circular: true } },
    { name: "feature-by-its-entry", severity: "error", comment: "Import the index of the feature, or move the code to shared.",
      from: { path: "^src/features/([^/]+)/" },
      to: { path: "^src/features/[^/]+/.+", pathNot: ["^src/features/$1/", "^src/features/[^/]+/index[.]tsx?$"] } },
    { name: "shared-knows-no-feature", severity: "error", comment: "Give the value as a parameter, or move the file to the feature.",
      from: { path: "^src/shared/" }, to: { path: "^src/(features|app)/" } },
  ],
  options: { doNotFollow: { path: "node_modules" }, tsPreCompilationDeps: true, tsConfig: { fileName: "tsconfig.json" } },
};
```

```bash
npx depcruise src --config .dependency-cruiser.cjs --baseline       # writes the present defects, one time
npx depcruise src --config .dependency-cruiser.cjs --ignore-known   # the check: only a new defect fails
```

- `fileName` must be the `tsconfig` that contains `paths`. If not, the aliases such as `@/` are not followed, and the check sees nothing.
- The option `comment` tells the agent what to do. Write it for each rule.
- Write the baseline again only after a correction, never to make a new defect pass.
- An answer in the editor: `eslint-plugin-boundaries`. A monorepo with Nx: `@nx/enforce-module-boundaries`. Use only one of them.

## Other languages

| Language | Tool |
|---|---|
| Python | `import-linter`: contracts `layers`, `forbidden`, `independence` |
| Java, Kotlin | ArchUnit, with `FreezingArchRule` for the present defects |
| C# | ArchUnitNET or NetArchTest, and one project for each layer |
| Go | `internal/` folders: the compiler refuses. Cycles are already impossible |
| Rust | one crate for each part, `pub(crate)` |
| PHP | `deptrac`, with its baseline |
| Swift | one local package for each part |
| Nothing fits | a test that reads the imports of a folder, and names the correct one |

## Prove it

Write one forbidden import: the check must fail, with a message that tells what to do. Remove it. Then add the command to the checks that the
project already runs before a merge.
