[Français](../fr/README.md) · [Repository](../../README.md)

# Documentation

Each page tells why the skill exists, when to use it, what it will do, and gives examples.

[Install](install.md) · [Writing rules](writing-rules.md)

## The skills

### Understand a project

| Skill | What it gives you | You say |
|---|---|---|
| [`project-audit`](project-audit.md) | Understand a project quickly, then know what is really wrong. | "Explain this project to me quickly" |
| [`compliance-audit`](compliance-audit.md) | Find which laws on data and AI apply, and where the code breaks them. | "Is my application ready for the GDPR?" |
| [`graphify`](graphify.md) | Turn a project into a map that you can question. | "/graphify ." |

### Prepare the work of the AI

| Skill | What it gives you | You say |
|---|---|---|
| [`project-setup`](project-setup.md) | Give your AI agents good bases, without a waste of tokens. | "Optimize my AGENTS.md" |
| [`skill-updater`](skill-updater.md) | Improve your skills with the best public ones, with proof. | "Update my skills" |

### Build

| Skill | What it gives you | You say |
|---|---|---|
| [`issue-writer`](issue-writer.md) | Turn an idea into tasks that are ready to build. | "I want users to receive reminders at the right time" |
| [`feature-builder`](feature-builder.md) | From a request to a function that works, and nothing more. | "Do issue 42" |
| [`bug-fixer`](bug-fixer.md) | Find the true cause of a defect, correct it, and keep it away. | "The app crashes when I open this file" |
| [`mcp-utcp-tools`](mcp-utcp-tools.md) | Give an AI the right tools, even when your product has a thousand actions. | "Our agents choose the wrong tool" |

### Check and clean

| Skill | What it gives you | You say |
|---|---|---|
| [`full-review`](full-review.md) | Finish a work: no duplicate, no real defect, documentation up to date. | "/full-review" |
| [`memory-leak-review`](memory-leak-review.md) | Find what your program takes and never gives back. | "The memory of my server grows each day" |
| [`cleanup`](cleanup.md) | Delete what no longer has a use, without a loss of work. | "Clean up" |

### Publish

| Skill | What it gives you | You say |
|---|---|---|
| [`project-docs`](project-docs.md) | Documentation that is short, true and easy to read. | "Update the documentation" |
| [`seo`](seo.md) | Make search engines and AI answers find the right page. | "Google does not find my page" |
| [`marketing`](marketing.md) | Texts that people understand, believe and act on. | "This page does not sell" |
| [`product-screenshots`](product-screenshots.md) | Clean images of the real product, at the right size. | "Make the images for the App Store" |

### 3D and graphics

| Skill | What it gives you | You say |
|---|---|---|
| [`graphics-testing`](graphics-testing.md) | Prove that a 3D image is right, also when it moves. | "Is the render still correct?" |
| [`graphics-performance`](graphics-performance.md) | Make a 3D engine faster, with a measure that proves it. | "My scene is slow" |
| [`graphics-debugging`](graphics-debugging.md) | Go from a wrong 3D image to its true cause. | "The shadows jump when the camera moves" |

## A usual path

`project-audit` → `project-setup` → `issue-writer` → `feature-builder` → `full-review` → `cleanup`

Understand, prepare, define, build, check, clean. Each skill also works alone.

[How it works](../../README.md#how-it-works): what the agent loads, and the three rules of each skill.
