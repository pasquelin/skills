# Where to get true times

Last check: 2026-12-27.

| Environment | GPU time | Precautions |
|---|---|---|
| WebGPU | `timestamp-query` with `timestampWrites` of each pass | Ask for the feature. Chrome rounds to **100 microseconds**, except with its developer features. Add up many frames, or repeat the pass. |
| WebGL 2 | `EXT_disjoint_timer_query_webgl2` | Often missing. Throw the result away if `GPU_DISJOINT_EXT` is true. |
| wgpu | `Features::TIMESTAMP_QUERY`, ticks x `get_timestamp_period()` | Read some frames later, not at once. |
| Metal | counter sample buffers, `gpuStartTime` and `gpuEndTime` of the command buffer; Xcode, Instruments | Apple cards measure at the limits of the stages, not between two draws. |
| Vulkan | `vkCmdWriteTimestamp2`, ticks x `timestampPeriod` | See `timestampValidBits` of the queue. |
| Direct3D 12 | timestamp query heap, `GetTimestampFrequency`; PIX | `SetStablePowerState` only on a development machine. |
| Unity, Unreal, Godot | their profiler, exported in CSV | Player build, not the editor. |

No timestamps: write "GPU time not available". Then use the total time of a frame without vsync, and name it "frame time".
`onSubmittedWorkDone` or a fence gives the time CPU + queue + GPU: good to compare two versions, not to give a cost.

- **Read back late.** To wait for the result in the same frame changes what you measure. Keep a ring of 3 buffers or more.
- **Tile-based cards** (Apple, phones) join passes and overlap them: the sum of the passes can be larger than the frame.
- **Frequency.** The card reduces its frequency when it is not busy: a light scene looks slow. Measure with a normal load, and
  alternate the versions.
- **Heat, battery, window hidden, screen locked** change the numbers. Plug in, keep the window visible, let it cool.
- **Browser.** `requestAnimationFrame` follows the screen. For the capacity, draw N frames in sequence and wait for the end.
- **Deep view**: Tracy (all), Xcode Metal debugger, RenderDoc, Nsight, Radeon GPU Profiler, PIX, Chrome `chrome://tracing`.

Memory: count what the engine creates and destroys (bytes, textures, buffers), on a scene loaded and closed 10 times.
