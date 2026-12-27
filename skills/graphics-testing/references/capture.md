# Capture a sequence, on the web and on the desktop

Last check: 2026-12-27. Read the documentation of your version if an option does not work.

## What the engine must offer

Small functions for tests, with any names: load a scene, reset the history, **draw the frame number N**, read the pixels, wait
for the resources, give the adapter. If they do not exist, propose the smallest addition. The state of a frame is a function of N:
camera(N), light(N), objects(N). Play the frames in order, because the history is a part of the test.

Turn off what is random: automatic exposure that depends on the clock, dynamic resolution, asynchronous loading (wait for the
end), browser throttling, other windows. Save PNG files without loss, named `f000.png`, `f001.png`…

## Web

- Serve the production build. Open one page, and capture all the frames in it: `canvas.toDataURL()` in the same task as the draw,
  or a texture copied to a buffer. A `page.screenshot` for each frame is slow, and can take another frame.
- Playwright without options starts a small browser that often draws on the **processor** (SwiftShader). For the real card:
  `chromium.launch({ channel: 'chrome', args: ['--enable-unsafe-webgpu'] })`.
- For the processor on purpose: `--use-webgpu-adapter=swiftshader`; WebGL: `--use-angle=swiftshader --enable-unsafe-swiftshader`.
- Read what you got: `adapter.info` and `info.isFallbackAdapter` (WebGPU), `WEBGL_debug_renderer_info` (WebGL).
- Listen to the errors: `device.addEventListener('uncapturederror', …)`, `device.lost`, console, `getError()`.
- WebGPU also exists without a browser, in Node (package `webgpu`, Dawn) or in Rust (wgpu). It is quicker, but it does not test
  the browser.

## Desktop

- Draw in a texture, without a window. Copy it to a buffer, wait for the end, map it, write the PNG.
- In wgpu and WebGPU, a row of the copy is a multiple of **256 bytes**. Remove the padding, or the image is oblique.
- Name the format: BGRA and RGBA, sRGB and linear are the most frequent false differences.
- Turn on the validation: Metal API Validation, Vulkan validation layers, D3D12 debug layer, wgpu error scopes. An error of
  validation is FAIL, also with a good image.
- Unity: Test Framework with Graphics Test Framework. Unreal: Automation Tool with screenshot comparison. Godot: `--write-movie`.
  Their output is PNG: the tools of this skill read it.

## Without a graphics card, or to leave it free

| System | Software render |
|---|---|
| Linux | Mesa lavapipe (Vulkan), llvmpipe (OpenGL) |
| Windows | WARP (Direct3D 12) |
| Browser, all systems | SwiftShader |
| macOS, native Metal | none: use the card through the queue |

wgpu: `force_fallback_adapter: true` keeps only these adapters. Good for shaders, passes and images of small scenes. Slow for
large ones. Not all functions exist. Never use it for time.

## Another machine

Same commands on a CI runner with a card, or through `ssh`. Keep one set of references for each card and backend. Send only the
commit and the scenes. Ask the user before you use a paid service or send code to a third party.
