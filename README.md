<div align="center">

# Skills

### The agent skills I use every day: understand a project, build, correct, check, publish. Few tokens, proved results.

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-SKILL.md-2b2d30)](#the-skills)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-ready-2b2d30?logo=claude&logoColor=d97757)](https://claude.com/claude-code)
[![Python 3](https://img.shields.io/badge/Python-3-2b2d30?logo=python&logoColor=6fa8dc)](docs/en/install.md)
[![License](https://img.shields.io/badge/license-MIT-2b2d30)](#licence)

**English** · **[Français](README.fr.md)**

**[Documentation](docs/en/README.md)** · **[Install](#install)** · **[Writing rules](docs/en/writing-rules.md)** · **[External resources](docs/en/resources.md)** · **[Issues](https://github.com/pasquelin/skills/issues)**

</div>

---

A skill is a folder of instructions for an AI agent. It gives the agent a tested method, limits and tools, only when a request needs them.
You ask in your own words. **Open a skill to read why it exists, when to use it, what it will do, and examples.**

## The skills

### `project-` Understand and set up a project

| Skill | What it gives you | You say |
|---|---|---|
| [`project-audit`](docs/en/project-audit.md) | Understand a project quickly, then know what is really wrong. | "Explain this project to me quickly" |
| [`project-legal`](docs/en/project-legal.md) | Find which laws on data and AI apply, and where the code breaks them. | "Is my application ready for the GDPR?" |
| [`project-setup`](docs/en/project-setup.md) | Give your AI agents good bases, without a waste of tokens. | "Optimize my AGENTS.md" |
| [`project-architecture`](docs/en/project-architecture.md) | A clear `src` folder, and a check that keeps it clear. | "Reorganise my src folder" |
| [`project-security`](docs/en/project-security.md) | Find what an attacker can really do, then close it. | "Is my API safe?" |
| [`project-docs`](docs/en/project-docs.md) | Documentation that is short, true and easy to read. | "Update the documentation" |
| [`graphify`](docs/en/graphify.md) | Turn a project into a map that you can question. | "/graphify ." |

### `dev-` Write the need, build, correct

| Skill | What it gives you | You say |
|---|---|---|
| [`dev-write-issue`](docs/en/dev-write-issue.md) | Turn an idea into tasks that are ready to build. | "I want users to receive reminders at the right time" |
| [`dev-create-feature`](docs/en/dev-create-feature.md) | From a request to a function that works, and nothing more. | "Do issue 42" |
| [`dev-fix-bug`](docs/en/dev-fix-bug.md) | Find the true cause of a defect, correct it, and keep it away. | "The app crashes when I open this file" |

### `design-` Design the screens

| Skill | What it gives you | You say |
|---|---|---|
| [`design-mobile`](docs/en/design-mobile.md) | One command: order the functions, mockup, code and check for phone and tablet. | "/design-mobile add the reminders" |
| [`design-desktop`](docs/en/design-desktop.md) | One command: order the functions, mockup, code and check for macOS and Windows. | "/design-desktop add the alarm history" |
| [`design-direction`](docs/en/design-direction.md) | Give the application a look of its own, chosen on real screens. | "It looks like AI" |
| [`design-psychology`](docs/en/design-psychology.md) | Find why people do not understand, trust or finish, with proved science and no tricks. | "Why do people leave my sign-up page?" |
| [`design-accessibility`](docs/en/design-accessibility.md) | Do the real tasks as disabled people do them, correct the barriers, test again. WCAG, RGAA, ADA, European act. | "Is my site usable by a blind person?" |
| [`design-illustration`](docs/en/design-illustration.md) | Draw an illustration, a character or a set of images in the style and colours that you choose, then look and correct. | "Draw a fox under the moon, show me three styles." |

### `quality-` Review a change, maintain a project

| Skill | What it gives you | You say |
|---|---|---|
| [`quality-review`](docs/en/quality-review.md) | Group: finish a work, no duplicate, no real defect, less code without a loss, documentation up to date. | "/quality-review" |
| [`quality-reuse-first`](docs/en/quality-reuse-first.md) | The AI looks at what exists before it writes something new. | "Stop creating duplicate components" |
| [`quality-maintenance`](docs/en/quality-maintenance.md) | Group: check the whole project, and open only the skills that have work. | "Do the maintenance of the project" |
| [`quality-dead-code`](docs/en/quality-dead-code.md) | Remove dead code and duplicates, with a proof for each one. | "Remove the dead code" |
| [`quality-design-system`](docs/en/quality-design-system.md) | Use shared components in each page, and refuse custom code. | "The pages do not look like each other" |
| [`quality-flaky-tests`](docs/en/quality-flaky-tests.md) | Find why a test passes then fails, and correct the cause. | "This test fails sometimes" |
| [`quality-ci-speed`](docs/en/quality-ci-speed.md) | Make the CI faster, with a measure and without losing a check. | "Our CI takes 12 minutes" |
| [`quality-memory-leaks`](docs/en/quality-memory-leaks.md) | Find what your program takes and never gives back. | "The memory of my server grows each day" |

### `publish-` Make the product known

| Skill | What it gives you | You say |
|---|---|---|
| [`publish-marketing`](docs/en/publish-marketing.md) | Texts that people understand, believe and act on. | "This page does not sell" |
| [`publish-seo`](docs/en/publish-seo.md) | Make search engines and AI answers find the right page. | "Google does not find my page" |
| [`publish-screenshots`](docs/en/publish-screenshots.md) | Clean images of the real product, at the right size. | "Make the images for the App Store" |
| [`publish-store-review`](docs/en/publish-store-review.md) | Find what Apple or Google can refuse, before you submit. | "Is my application ready for the stores?" |

### `graphics-` 3D and graphics

| Skill | What it gives you | You say |
|---|---|---|
| [`graphics-testing`](docs/en/graphics-testing.md) | Prove that a 3D image is right, also when it moves. | "Is the render still correct?" |
| [`graphics-performance`](docs/en/graphics-performance.md) | Make a 3D engine faster, with a measure that proves it. | "My scene is slow" |
| [`graphics-debugging`](docs/en/graphics-debugging.md) | Go from a wrong 3D image to its true cause. | "The shadows jump when the camera moves" |

### `agent-` Equip the AI

| Skill | What it gives you | You say |
|---|---|---|
| [`agent-mcp-tools`](docs/en/agent-mcp-tools.md) | Give an AI the right tools, even when your product has a thousand actions. | "Our agents choose the wrong tool" |
| [`agent-status`](docs/en/agent-status.md) | Know in 20 seconds what your agent did, does now, and still has to do, with proof. | "Where are you?" |
| [`agent-skills-update`](docs/en/agent-skills-update.md) | Improve your skills with the best public ones, and correct the official rules that changed. | "Update my skills" |

### Clean your computer

| Skill | What it gives you | You say |
|---|---|---|
| [`cleanup`](docs/en/cleanup.md) | Delete what no longer has a use, without a loss of work. | "Clean up" |

## How it works

You ask in your own words, in any language. The agent loads the skill that matches, does the work, proves the result and gives a report.
A skill loads in levels, so that the context of the agent stays small:

| Level | Loaded | Size |
|---|---|---|
| Description | always, for each installed skill | about 150 tokens each |
| `SKILL.md` | when a request matches | 1,200 to 3,300 tokens |
| `references/` | one file, when the case needs it | 400 to 1,300 tokens each |
| `scripts/` | never read: the agent runs them | the short result only |

`graphify` is the exception: building a graph loads about 6,200 tokens more for code, and 10,100 with documents.
Documents or images in the project add 7,600.
A question on an existing graph does not. Sizes measured with Claude Haiku: another model counts a little differently.

The skills written here obey three rules:

- They do not publish, push or spend without your agreement. One exception: `cleanup` deletes alone a server branch whose merge is proved.
- They prove what they say, and name what they did not check.
- They keep no notes between two runs.

## Install

A skill does not install itself. Copy the project to a folder that you keep, then link the skills to Claude Code.
For Codex, replace `.claude` with `.agents` in the commands.

**macOS and Linux**, all the skills:

```sh
git clone https://github.com/pasquelin/skills.git
cd skills
mkdir -p ~/.claude/skills
for skill in "$PWD"/skills/*/; do ln -s "${skill%/}" ~/.claude/skills/; done
```

**Windows**, in PowerShell as administrator:

```powershell
git clone https://github.com/pasquelin/skills.git
cd skills
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Get-ChildItem skills -Directory | ForEach-Object {
  New-Item -ItemType SymbolicLink -Path "$HOME\.claude\skills\$($_.Name)" -Target $_.FullName
}
```

**Only one skill**, for example `dev-fix-bug`:

```sh
ln -s "$PWD/skills/dev-fix-bug" ~/.claude/skills/
```

Then open a new session, type `/`, and look for the names. Ask in your own words, or type `/project-audit`.

| You want to | Do |
|---|---|
| Update | `git pull` in the folder `skills` |
| Remove a skill | `rm ~/.claude/skills/<name>`: only the link disappears |
| Use another agent, or see what the skills need | [Install page](docs/en/install.md) |

## Licence

[MIT](LICENSE), except `graphify`. It comes from [Graphify-Labs](https://github.com/Graphify-Labs/graphify) and keeps its own licence in its
folder: Apache 2.0, and MIT for its older parts.

Thanks to [mattpocock/skills](https://github.com/mattpocock/skills) (ideas of `dev-write-issue` and `quality-review`),
[Codex](https://github.com/openai/codex) and [agent-skills](https://github.com/addyosmani/agent-skills) (ideas of `quality-review`), and
[marketingskills](https://github.com/coreyhaines31/marketingskills) (ideas of `publish-marketing`). The levels of proof of `design-psychology` come from an idea of
[ux-research-skills](https://github.com/Pixel-Ridge/ux-research-skills). Two ideas of `design-accessibility` come from
[accessibility-agents](https://github.com/Community-Access/accessibility-agents) and
[iOS-Accessibility-Agent-Skill](https://github.com/dadederk/iOS-Accessibility-Agent-Skill). The image comparison of `graphics-testing` is an
own implementation of [FLIP](https://research.nvidia.com/publication/2020-07_FLIP) (Andersson et al., 2020). Its tools come from Trillion3D.
