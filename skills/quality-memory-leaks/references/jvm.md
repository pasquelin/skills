# Java, Kotlin, Scala, Android

**Leaks**
- Stream, connection, statement or cursor outside try-with-resources or `use {}`. Closing only the last one leaks the first when the second constructor throws.
- Static map or list, or a cache without a maximum size; a mutable key whose `hashCode` changes can no longer be removed.
- Listener or callback registered on a longer-lived object. A non-static inner class or a lambda that uses a member keeps the outer instance.
- `ThreadLocal` in a pool without `remove()` in a `finally`. Executor or timer never shut down.
- Class loader kept after a redeploy by a thread, a driver or a static.
- Android: `Activity`, `View` or `Context` in a static, a singleton or a ViewModel; `Handler` with delayed messages; receiver not unregistered; view binding kept after `onDestroyView`; `GlobalScope`, or a flow collected outside `repeatOnLifecycle`.

**Not leaks**: an application context in a singleton; a bounded cache.

**Prove**: `jcmd <pid> GC.class_histogram` (it collects first) before and after N cycles; a heap dump read by dominator tree in Eclipse MAT; Java Flight Recorder's old object samples; LeakCanary on Android; `StrictMode` for unclosed resources.
