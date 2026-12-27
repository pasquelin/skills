# Other languages, and graphics memory

- **Dart, Flutter**: every controller, `FocusNode`, `StreamSubscription`, `Timer` and `AnimationController` made in a `State` is released in `dispose()`. After an `await`, check `mounted`. Prove with DevTools' memory view or the `leak_tracker` package.
- **Ruby**: class-level hash or array that grows, symbols are collected but constants are not, a proc keeps its binding. Prove with `ObjectSpace.trace_object_allocations` and `heapy`.
- **PHP**: harmless for one request, real in workers (queues, Swoole, RoadRunner, FrankenPHP): statics, singletons, listeners added at each job. Compare `memory_get_usage()` between jobs.
- **Elixir, Erlang**: process outside a supervisor, mailbox that grows, ETS table without expiry, sub-binary that keeps a large one (`:binary.copy`). Prove with `:recon.proc_count(:memory, 10)`.
- **Any other language**: find what it uses for release (scope, destructor, `finally`, `defer`) and what lives as long as the program, then apply the method of `SKILL.md`.

## Graphics memory (WebGL, WebGPU, OpenGL, Vulkan, Metal, scene libraries)

The heap profiler does not see it: the object is small, the buffer behind it is not.
- Buffers, textures and render targets made again on resize, device loss or reload, the old ones not destroyed.
- An object removed from the scene, but its geometry, material and textures not disposed.
- A resource whose creation ends after its owner was disposed: release it on arrival.
- Release while the GPU still reads it is the opposite bug: wait for the frame or the fence.

Prove by counting: wrap creation and destruction in a counter and compare after N open and close cycles.
