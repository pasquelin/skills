[All the skills](README.md) · [Français](../fr/writing-rules.md)

# Writing rules

Every skill written here follows the principles of **[ASD-STE100](https://www.asd-ste100.org)**, Simplified Technical English. It is the
writing standard of the aerospace industry. Short and exact text costs fewer tokens, and an agent cannot read it in two ways.
`graphify` comes from another project and keeps the words of its authors.

## The text

- One sentence gives one idea: 20 words at most for an instruction, 25 for an explanation.
- An instruction starts with its verb. Use the active voice.
- One word has one meaning. Use the same word for the same thing.
- Do not put more than 3 nouns together. Explain each abbreviation.
- A paragraph has 6 sentences at most. Put steps in a list or a table.
- Give the result first. Remove what the reader does not need.

## The skill

- **For all projects.** No setting, path or example from one project.
- **For all machines.** macOS, Linux and Windows.
- **No memory.** A skill keeps no notes between two runs.
- **For all agents.** Use a native function when the agent has it, and supply a short replacement when it does not. Never use `claude` in a
  name: the format refuses it. Names are in English.
- **No ceiling for the model.** Models improve. A skill fixes the result, the limits and the proof. Its method is a default that a better model can replace.
- **A clear name.** `<trade>-<subject>`: `project-`, `dev-`, `design-`, `quality-`, `publish-`, `graphics-` or `agent-`. Only `cleanup` and `graphify` have no prefix. In `dev-`, a verb says the action.
- **Dated facts.** A file with rules that change (stores, laws, sizes) contains `Last check: YYYY-MM-DD` and its official pages. `agent-skills-update --rules` reads them again.
- **Low cost.** A script does what does not need a model. The description costs tokens in each session, `SKILL.md` at each use, a reference when it is read. The output of a script costs too: a summary first, the detail on request.
- **Useful.** Test the skill with and without, on a project with planted defects. If it brings nothing, do not keep it.

## Add a skill

1. Create `skills/<name>/SKILL.md`, with `name` and `description` in its header.
2. Write its page in each language: `docs/<language>/<name>.md`. Add its row in the index of each language, and in each `README`.
3. If you copy a file, add a `NOTICE`: its address, `(commit <number>, <date>)` and its licence.
4. Create the `skill: <name>` label on GitHub.
5. Run the tests. They also check the sizes, the length of the sentences, the links and the pages:

```sh
python3 -m unittest discover tests
node --test tests/graphics.test.mjs
```

## Add a language

Copy `docs/en` to `docs/<code>` and translate it. Add a link to it in the `README`. The tests then ask for each page in this language.
