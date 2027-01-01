[Français](../fr/README.md) · [Repository](../../README.md)

# Documentation

Each page tells why the skill exists, when to use it, what it will do, and gives examples.

[Install](install.md) · [Writing rules](writing-rules.md) · [External resources](resources.md)

## The skills

### `project-` Understand and set up a project

| Skill | What it gives you | You say |
|---|---|---|
| [`project-audit`](project-audit.md) | Understand a project quickly, then know what is really wrong. | "Explain this project to me quickly" |
| [`project-legal`](project-legal.md) | Find which laws on data and AI apply, and where the code breaks them. | "Is my application ready for the GDPR?" |
| [`project-setup`](project-setup.md) | Give your AI agents good bases, without a waste of tokens. | "Optimize my AGENTS.md" |
| [`project-architecture`](project-architecture.md) | A clear `src` folder, and a check that keeps it clear. | "Reorganise my src folder" |
| [`project-security`](project-security.md) | Find what an attacker can really do, then close it. | "Is my API safe?" |
| [`project-docs`](project-docs.md) | Documentation that is short, true and easy to read. | "Update the documentation" |
| [`graphify`](graphify.md) | Turn a project into a map that you can question. | "/graphify ." |

### `dev-` Write the need, build, correct

| Skill | What it gives you | You say |
|---|---|---|
| [`dev-write-issue`](dev-write-issue.md) | Turn an idea into tasks that are ready to build. | "I want users to receive reminders at the right time" |
| [`dev-create-feature`](dev-create-feature.md) | From a request to a function that works, and nothing more. | "Do issue 42" |
| [`dev-fix-bug`](dev-fix-bug.md) | Find the true cause of a defect, correct it, and keep it away. | "The app crashes when I open this file" |

### `design-` Design the screens

| Skill | What it gives you | You say |
|---|---|---|
| [`design-mobile`](design-mobile.md) | One command: order the functions, mockup, code and check for phone and tablet. | "/design-mobile add the reminders" |
| [`design-desktop`](design-desktop.md) | One command: order the functions, mockup, code and check for macOS and Windows. | "/design-desktop add the alarm history" |
| [`design-direction`](design-direction.md) | Give the application a look of its own, chosen on real screens. | "It looks like AI" |
| [`design-psychology`](design-psychology.md) | Find why people do not understand, trust or finish, with proved science and no tricks. | "Why do people leave my sign-up page?" |
| [`design-accessibility`](design-accessibility.md) | Do the real tasks as disabled people do them, correct the barriers, test again. WCAG, RGAA, ADA, European act. | "Is my site usable by a blind person?" |
| [`design-illustration`](design-illustration.md) | Draw an illustration, a character or a set of images in the style and colours that you choose, then look and correct. | "Draw a fox under the moon, show me three styles." |

### `quality-` Review a change, maintain a project

| Skill | What it gives you | You say |
|---|---|---|
| [`quality-review`](quality-review.md) | Group: finish a work, no duplicate, no real defect, less code without a loss, documentation up to date. | "/quality-review" |
| [`quality-reuse-first`](quality-reuse-first.md) | The AI looks at what exists before it writes something new. | "Stop creating duplicate components" |
| [`quality-maintenance`](quality-maintenance.md) | Group: check the whole project, and open only the skills that have work. | "Do the maintenance of the project" |
| [`quality-dead-code`](quality-dead-code.md) | Remove dead code and duplicates, with a proof for each one. | "Remove the dead code" |
| [`quality-design-system`](quality-design-system.md) | Use shared components in each page, and refuse custom code. | "The pages do not look like each other" |
| [`quality-flaky-tests`](quality-flaky-tests.md) | Find why a test passes then fails, and correct the cause. | "This test fails sometimes" |
| [`quality-ci-speed`](quality-ci-speed.md) | Make the CI faster, with a measure and without losing a check. | "Our CI takes 12 minutes" |
| [`quality-memory-leaks`](quality-memory-leaks.md) | Find what your program takes and never gives back. | "The memory of my server grows each day" |

### `publish-` Make the product known

| Skill | What it gives you | You say |
|---|---|---|
| [`publish-marketing`](publish-marketing.md) | Texts that people understand, believe and act on. | "This page does not sell" |
| [`publish-seo`](publish-seo.md) | Make search engines and AI answers find the right page. | "Google does not find my page" |
| [`publish-screenshots`](publish-screenshots.md) | Clean images of the real product, at the right size. | "Make the images for the App Store" |
| [`publish-store-review`](publish-store-review.md) | Find what Apple or Google can refuse, before you submit. | "Is my application ready for the stores?" |

### `graphics-` 3D and graphics

| Skill | What it gives you | You say |
|---|---|---|
| [`graphics-testing`](graphics-testing.md) | Prove that a 3D image is right, also when it moves. | "Is the render still correct?" |
| [`graphics-performance`](graphics-performance.md) | Make a 3D engine faster, with a measure that proves it. | "My scene is slow" |
| [`graphics-debugging`](graphics-debugging.md) | Go from a wrong 3D image to its true cause. | "The shadows jump when the camera moves" |

### `agent-` Equip the AI

| Skill | What it gives you | You say |
|---|---|---|
| [`agent-mcp-tools`](agent-mcp-tools.md) | Give an AI the right tools, even when your product has a thousand actions. | "Our agents choose the wrong tool" |
| [`agent-status`](agent-status.md) | Know in 20 seconds what your agent did, does now, and still has to do, with proof. | "Where are you?" |
| [`agent-skills-update`](agent-skills-update.md) | Improve your skills with the best public ones, and correct the official rules that changed. | "Update my skills" |

### Clean your computer

| Skill | What it gives you | You say |
|---|---|---|
| [`cleanup`](cleanup.md) | Delete what no longer has a use, without a loss of work. | "Clean up" |

## A usual path

`project-audit` → `project-setup` → `dev-write-issue` → `design-mobile` / `design-desktop` → `dev-create-feature` → `quality-review` → `quality-maintenance` → `cleanup`.

Understand, prepare, define, design, build, review, maintain, clean. Each skill also works alone.

**One case or a group.** Each skill does one job. Two skills group the others: `quality-review` for a change, `quality-maintenance` for a whole
project. Scripts check all first, then the agent opens only the skills that have work. So a group costs few tokens.

[How it works](../../README.md#how-it-works): what the agent loads, and the three rules of each skill.
