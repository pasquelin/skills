<div align="center">

# Skills

### The agent skills I use every day, versioned in one place: issues, code review, documentation, cleanup, memory leaks, SEO, marketing and product images.

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-SKILL.md-2b2d30)](#the-skills)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-ready-2b2d30?logo=claude&logoColor=d97757)](https://claude.com/claude-code)
[![Python 3](https://img.shields.io/badge/Python-3-2b2d30?logo=python&logoColor=6fa8dc)](#requirements)
[![License](https://img.shields.io/badge/license-MIT-2b2d30)](#licence)

**[The skills](#the-skills)** · **[Install](#install)** · **[Writing rules](#writing-rules-asd-ste100)** · **[Add a skill](#add-a-skill)** · **[Issues](https://github.com/pasquelin/skills/issues)**

</div>

---

A skill is a folder of instructions. The agent loads it when a request matches its description.

## The skills

| Skill | What it does | When to use it | Origin |
|---|---|---|---|
| [`issue-writer`](skills/issue-writer/SKILL.md) | Asks the questions, challenges the idea, studies users and competitors, cuts the work, then writes each issue: a summary for everybody, exact words for the technician, checks of success. Publishes only after agreement. | A new idea, a bug, a large task to split | Own, with ideas from [mattpocock/skills](https://github.com/mattpocock/skills) |
| [`claude-full-review`](skills/claude-full-review/SKILL.md) | Reviews the code of a session or a branch in a loop, in any language. First, no duplicates: each new function must prove that the project does not have it already, and must follow its patterns and design system. Then cleanup, bugs, leaks and documentation. It fixes what is real and never pushes. | At the end of a feature, or before a merge. **Claude Code only** | Own |
| [`project-docs`](skills/project-docs/SKILL.md) | Writes and checks the documentation, for people and for AI agents: short, visual, understandable from 10 to 70 years old. A script finds dead links, false commands, walls of text, copies, old pages and new functions without documentation. | After each function, or when the docs are old, long or missing | Own |
| [`memory-leak-review`](skills/memory-leak-review/SKILL.md) | Finds, proves and fixes memory and resource leaks in any language: TypeScript, Rust, Go, Python, Java, Kotlin, C, C++, C#, Swift, Dart and graphics memory. A script lists everything that the code takes, then each release path is checked and measured. | Memory that keeps growing, too many open files or tasks, or a leak audit | Own |
| [`cleanup`](skills/cleanup/SKILL.md) | Deletes what no longer has a use: merged or abandoned branches (local and remote), old worktrees, build output, logs, temporary files, leftovers of AI tools. `--all` covers all projects and the machine. It deletes alone only what loses no work, and asks for the rest. | After a merge, or when the disk is full | Own |
| [`seo`](skills/seo/SKILL.md) | Audits and corrects how search engines and AI answers find a site: indexing, languages, structured data, content, speed, migration. A script checks the built site or the online one. | A new site, a loss of traffic, a change of address | Own |
| [`marketing`](skills/marketing/SKILL.md) | Writes pages, prices, store texts, emails and launches from facts proved in the product. A script finds numbers that differ, claims without proof, pressure and worn words. | A sales page, a store page, a launch, a text that does not convince | Own, with ideas from [marketingskills](https://github.com/coreyhaines31/marketingskills) |
| [`product-screenshots`](skills/product-screenshots/SKILL.md) | Takes and checks images of the real product: themes, languages, phones, store sizes. A wrong image never replaces a good one. | Site, store, documentation, old images | Own |
| [`graphify`](skills/graphify/SKILL.md) | Turns a folder (code, documents, images, videos) into a knowledge graph that can be queried. | To understand a project and how its files relate | [Graphify-Labs](https://github.com/Graphify-Labs/graphify) |

## Requirements

- Python 3.8 or later for the scripts, on macOS, Linux or Windows. They install nothing.
- git for `claude-full-review`, `cleanup` and `memory-leak-review`. `issue-writer` publishes with [`gh`](https://cli.github.com) or the tool of the project.
- A name that starts with `claude-` marks a skill that relies on Claude Code features. It does not work with other agents.
- Optional, never downloaded without your agreement: [`jscpd`](https://github.com/kucherenko/jscpd) (more copies found by `claude-full-review`), [Playwright](https://playwright.dev) and Node 18 (web captures of `product-screenshots`).
- `claude-full-review` uses `memory-leak-review` and `project-docs` when they are installed.

## Install

```sh
git clone https://github.com/pasquelin/skills.git
cd skills
mkdir -p ~/.claude/skills
ln -s "$PWD/skills/claude-full-review" ~/.claude/skills/claude-full-review
```

Move away any folder of the same name in `~/.claude/skills` first, then open a new session.
`git pull` updates every linked skill.

## Writing rules: ASD-STE100

Every skill in this repository follows **[ASD-STE100](https://www.asd-ste100.org)**, Simplified Technical
English, the writing standard of the aerospace industry. Short and exact text costs fewer tokens, and an
agent cannot read it in two ways.

- One sentence gives one idea: 20 words at most for an instruction, 25 for an explanation.
- An instruction starts with its verb. Use the active voice.
- One word has one meaning. Use the same word for the same thing.
- Do not put more than 3 nouns together. Explain each abbreviation.
- A paragraph has 6 sentences at most. Put steps in a list or a table.
- Give the result first. Remove what the agent does not need.

Every skill also obeys these rules:

- **For all projects.** No setting, path or example from one project.
- **No memory.** A skill keeps no notes between two runs.
- **English names.** A name starts with `claude-` if the skill needs Claude Code features.
- **No ceiling for the model.** Models improve. A skill fixes the result, the limits and the proof. It gives
  its method as a default that a better model can replace. Explain why, and do not dictate each gesture.
- **Low cost.** A script does what does not need a model. Test the skill before and after a change.

## Add a skill

1. Create `skills/<name>/SKILL.md`, with `name` and `description` in its header. Obey the writing rules.
2. Add a row to the table above.
3. Create the `skill: <name>` label on GitHub.

## Licence

[MIT](LICENSE), except `graphify`, which comes from another project and keeps its own licence, in the
`LICENSE` file of its folder.
