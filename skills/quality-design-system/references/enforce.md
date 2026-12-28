# A lint that refuses custom code

Ask before you install. Start with the present state: correct it, or put the old files in an exception list that only gets shorter. New
code obeys at once. Then add the command to the checks of the project and one line to its agent rules: "After each change of the interface, run
`<command>` and correct all the errors."

## React, with Tailwind 4

`@shadcn/lint` reads the components and the theme of the project. Its messages name the variant or the token to use. shadcn/ui is not
necessary. It needs Node 20.19 and Oxlint 1.80, or ESLint 9.30.

```bash
npm install -D @shadcn/lint oxlint
```

`.oxlintrc.json` (tested with `@shadcn/lint` 0.2 and Oxlint 1.100). Adapt the folder and the list of elements:

```json
{
  "plugins": ["react"],
  "jsPlugins": ["@shadcn/lint"],
  "rules": {
    "shadcn/no-restyle": ["error", { "allow": ["layout"] }],
    "shadcn/no-raw-colors": "error",
    "shadcn/no-arbitrary-values": "error",
    "shadcn/no-inline-styles": "error",
    "react/forbid-elements": ["error", { "forbid": ["button", "input", "select", "textarea"] }]
  },
  "overrides": [{
    "files": ["components/ui/**"],
    "rules": { "shadcn/no-restyle": "off", "react/forbid-elements": "off" }
  }]
}
```

Check that it works: write a `<button>` and a `<Button className="p-7">` in a page. The two must fail. Then remove them.

If a component lets the page choose one part of its look, give it a contract: `contracts` in `no-restyle`. See
https://github.com/shadcn-ui/lint/blob/main/docs/design-systems.md

**Vue and Svelte:** use ESLint with the parser of the framework. Oxlint reads only the script of these files.

## Other projects

| Project | Check |
|---|---|
| CSS, SCSS, CSS modules | Stylelint: `color-no-hex`, and `stylelint-declaration-strict-value` for colours, spaces and text sizes |
| React without Tailwind | ESLint: `react/forbid-elements`, `react/forbid-component-props` (`className`, `style`) |
| Vue | ESLint: `vue/no-restricted-html-elements`, `vue/no-static-inline-styles` |
| Swift | SwiftLint: `custom_rules` for `Color(red:` and `.font(.system(size:` outside the theme |
| Kotlin Compose | `detekt` or Android Lint, with a rule for `Color(0x` outside the theme |
| Flutter | `custom_lint`, with a rule for `Color(0x` and `TextStyle(` outside the theme |
| Nothing fits | a test that searches the forbidden text outside the shared folder, and names the component to use |

A lint does not see that `CustomPanel` does the work of `Card`. The script gives the similar names, and the review compares the purposes.

## See a change of look

If the project has Storybook or Playwright, compare images of the shared components before and after. Do not add these tools only for one correction.
