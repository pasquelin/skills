# Rust

Safe Rust can leak: a leak is not undefined behaviour, so the compiler says nothing.

**Leaks**
- `Rc` or `Arc` cycle: parent and child, observer lists, a closure stored in the object it captures. Make the back reference `Weak`.
- Task left running: dropping a `JoinHandle` (tokio, `std::thread`) detaches, it does not stop. Loops need a cancellation signal; keep handles in a `JoinSet` or `TaskTracker`.
- Unbounded channel with a slow receiver; a sender clone kept alive, so the receiver never ends.
- `mem::forget`, `Box::leak`, `ManuallyDrop`, `into_raw` without the matching `from_raw`, early return and panic included.
- `static` or long-lived map without eviction; a `Vec` or `HashMap` cleared but never shrunk after a peak.
- FFI: memory freed by the wrong allocator, or a wrapper without `Drop`.

**Not leaks**: `Box::leak` once at start-up, `OnceLock`, `lazy_static`, an `Arc` without a cycle.

**Pattern**: an owner type with `Drop` for anything acquired by hand; `scopeguard` between the acquisition and the owner.

**Prove**: LeakSanitizer (nightly, `RUSTFLAGS=-Zsanitizer=leak` with an explicit `--target`, Linux mostly), Miri for unsafe code (`cargo miri test` reports leaks), `dhat` or `heaptrack` for growth, `tokio-console` for tasks. In a test: `Arc::strong_count` back to 1, or a counter in `Drop`. On macOS: `leaks --atExit -- ./binary`.
