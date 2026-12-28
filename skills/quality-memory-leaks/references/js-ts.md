# JavaScript and TypeScript

**Leaks**
- Listener, subscription, observer or interval set up by something shorter-lived than its target (`window`, a store, a bus). Passing a new arrow function to `removeEventListener` removes nothing.
- A closure kept by a long-lived object keeps its whole scope: DOM nodes, buffers, the component.
- Module-level `Map`, `Set` or array keyed by user, URL or id, with no limit. `WeakMap` helps only when the key is the object whose life matters.
- React effect without a cleanup, or whose cleanup misses what an `await` created after unmount. Same for `onUnmounted` (Vue), `onDestroy` (Svelte), `takeUntilDestroyed` (Angular).
- `fetch` or stream never aborted; `createObjectURL` never revoked; `ImageBitmap`, `VideoFrame`, worker, socket never closed; detached DOM nodes still referenced.
- Node: listener added per request, stream left open on the error path (`pipeline` closes it, `pipe` does not), `AsyncLocalStorage` or a promise that never settles.

**Not leaks**: a listener on an element that dies with it; a `once` listener that does fire; a constant table.

**Pattern**: one `AbortController` per lifetime, its signal given to listeners and fetches, `abort()` in the cleanup. After each `await`, check it is still wanted before creating more.

**Prove**
- Node: `node --expose-gc`, repeat the scenario, `gc()`, compare `process.memoryUsage()` (`heapUsed`, then `external` and `arrayBuffers` for buffers). `--heapsnapshot-signal=SIGUSR2` writes snapshots to compare.
- Browser: heap snapshot, do and undo the action 10 times, collect, snapshot again. Objects held in multiples of 10 are the leak; read their retainers. `memlab` automates it, Chrome DevTools MCP drives it. Node 24+ and recent Chrome also have `using` for deterministic release.
