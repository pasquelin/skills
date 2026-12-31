[All the skills](README.md) · [Français](../fr/resources.md)

# External resources

**Projects by other people that help an agent to make video, images, sound and 3D.**

This page only gives links. Nothing here is copied or installed with these skills, and no trial was made here.
The commands come from the page of each project. Before you install a project, read its code and its licence. Last check: 2026-12-31.

## Summary

| Project | Category | What it does | Type |
|---|---|---|---|
| [lemo-opuscar](#lemo-opuscar) | Video and animation | Short films in 99 styles | Skill |
| [video-shotcraft](#video-shotcraft) | Video and animation | Promotion videos for a product | Skill |
| [manim](#manim) | Video and animation | Animations that explain mathematics | Python library |
| [pixelfx](#pixelfx) | Visual effects | 244 pixel art effects | JavaScript library and skill |
| [librosa](#librosa) | Sound and music | Analysis of sound and music | Python library |
| [mcp-for-blender](#mcp-for-blender) | 3D | Control of Blender with an AI | MCP server |
| [react-three-rapier](#react-three-rapier) | 3D | Physics for 3D scenes on the web | React library |

## Video and animation

### [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar)

Makes a complete short film from one sentence. You choose one of 99 styles, for example watercolor or neon, and you give your story. The agent draws each image with code, then adds the music and, if you want, a voice. It uses no video model.

- **Type**: Skill.
- **Use it for**: a story, an explanation, a launch or a music video with a strong style.
- **Needs**: Claude Code, Node 20, ffmpeg 7 and Python 3.11, or later versions. The authors advise Claude models only.
- **Licence**: several. Its guides and style texts forbid commercial use, so read the file `LICENSE`.

**How to use it.** Install the skill, then ask for a film. One film takes 30 to 60 minutes and many tokens.

```sh
claude plugin marketplace add lemomo-ai/lemo-opuscar
claude plugin install lemo-opuscar@lemolab
```

Then ask, for example:

> Make a 45-second film in the watercolor style about the coffee farm of my family.

### [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft)

Makes a promotion video for your product. The agent takes images of your real pages, chooses shots in a library, and animates them with Remotion. It cuts the film to the music and adds the sound effects. You receive an MP4 that you can still edit. [See the shots](https://vincentwei1021.github.io/video-shotcraft/).

- **Type**: Skill.
- **Use it for**: the presentation of an app or a website.
- **Needs**: Claude Code or Codex, Node and ffmpeg.
- **Licence**: Apache-2.0 for the code. Remotion has its own licence, which a company may have to pay. Some sounds require a credit.

**How to use it.** Install the skill, open your project, then ask for the video.

```sh
npx skills add Vincentwei1021/video-shotcraft
```

Then ask, for example:

> Use video-shotcraft to make a promo for my product.

### [manim](https://github.com/3b1b/manim)

Makes precise animations from Python code: formulas, curves, shapes that change. It is the tool of the video channel 3Blue1Brown. Another version, [Manim Community](https://github.com/ManimCommunity/manim), aims to be more stable. The two do not install in the same way.

- **Type**: Python library.
- **Use it for**: a video that explains mathematics, an algorithm or a diagram.
- **Needs**: Python, FFmpeg and OpenGL. LaTeX for some formulas.
- **Licence**: MIT.

**How to use it.** Install the package and look at an example. Then ask your agent to write a scene.

```sh
pip install manimgl
manimgl
```

Then ask, for example:

> Write a scene for ManimGL that shows why the area of a circle is πr². Render it and check the images.

## Visual effects

### [pixelfx](https://github.com/patch-gg/pixelfx)

Gives 244 animated effects in pixel art: fire, explosions, magic, weather, interface. You can change the colours, use them in a browser game, or export them as images for another engine. The skill helps the agent to draw new ones.

- **Type**: JavaScript library and skill.
- **Use it for**: a 2D game or a page in retro style.
- **Needs**: a browser, and Node to install it. Claude Code for the skill.
- **Licence**: MIT.

**How to use it.** For your code, install the library. For the skill, type the two `/plugin` lines in Claude Code.

```sh
npm i github:patch-gg/pixelfx
```

```text
/plugin marketplace add patch-gg/pixelfx
/plugin install pixelfx@pixelfx
```

Then ask, for example:

> Export the fire and explosions categories as sprite sheets for Godot.

## Sound and music

### [librosa](https://github.com/librosa/librosa)

Reads a sound file and measures what it contains: tempo, beats, notes, frequencies. It analyses music. It does not compose it.

- **Type**: Python library.
- **Use it for**: images that follow the beat, the sorting of sounds, or the drawing of a spectrum.
- **Needs**: Python.
- **Licence**: ISC.

**How to use it.** Install the library, then give a sound file to your agent.

```sh
pip install librosa
```

Then ask, for example:

> With librosa, find the tempo and the time of each beat in music.mp3. Write them in a JSON file.

## 3D

### [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)

Connects an AI to Blender, the 3D software. You describe an object or a scene, and the agent builds and changes it in Blender. Its old name is `blender-mcp`. It is not an official Blender product.

- **Type**: MCP server.
- **Use it for**: a 3D model or a scene without a good knowledge of Blender.
- **Needs**: Blender, `uv`, and an agent that accepts MCP servers, for example Claude Code, Codex or Cursor.
- **Licence**: GPL-3.0.

**How to use it.** Install `uv`, then run the command. It connects your agent and adds the Blender addon. Close and open your agent again, open Blender, then ask.

```sh
uvx mcp-for-blender setup
```

Then ask, for example:

> In Blender, make a low table in wood with a lamp on it, and a soft evening light.

### [react-three-rapier](https://github.com/pmndrs/react-three-rapier)

Adds physics to a 3D scene in a web page: gravity, falls, shocks, forces. It connects the Rapier physics engine to React Three Fiber.

- **Type**: React library.
- **Use it for**: a 3D game or a web page where objects fall and collide.
- **Needs**: React and React Three Fiber.
- **Licence**: MIT.

**How to use it.** Install the library in your React project. Put the scene in `<Physics>`, and each object that moves in `<RigidBody>`.

```sh
npm install @react-three/rapier
```

Then ask, for example:

> With react-three-rapier, make ten boxes fall on a floor. A click pushes the box.

## The types

- **Skill**: instructions that the agent reads to do a job well.
- **MCP server**: a program that gives new actions to the agent.
- **Library**: code that your project uses. The agent can write with it, but it teaches the agent nothing.

## Add a project

Add it in its category and in the summary, in each language. Say what it does, how to use it, what it needs, and its licence.
