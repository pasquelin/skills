# Python

**Leaks**
- Module or class level dict or list that only grows; a mutable default argument used as a cache.
- `@lru_cache` or `@cache` on a method: the cache keeps every `self`. `maxsize=None` on open-ended keys.
- File, socket, session or cursor outside a `with`. CPython often closes it on the last reference; an exception traceback, a cycle or PyPy delays that.
- `asyncio.create_task` whose result is not kept: it may vanish early, and a loop never cancelled runs for ever. Prefer `TaskGroup`.
- Thread or pool never shut down; `threading.local` in a long-lived pool.
- Signal, observer or callback registered with a bound method and never removed: use `weakref.WeakMethod`.
- Stored exceptions keep their frames through `__traceback__`. Native buffers (NumPy views keep the base array, tensors kept with their graph: call `.detach()` or `.item()`).

**Not leaks**: a reference cycle by itself, since the collector frees it, `__del__` included since 3.4; memory the allocator keeps after a peak.

**Prove**: `tracemalloc`, two snapshots, `compare_to(..., 'lineno')`; `gc.collect()` then count with `objgraph.show_growth()`; `memray` for native memory; `-X dev` or `-W error::ResourceWarning` for unclosed files.
