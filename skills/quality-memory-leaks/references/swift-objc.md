# Swift and Objective-C

**Leaks**
- Closure stored by the object it captures: `self.onDone = { self.x() }`, a Combine `sink` stored in `self`, `assign(to:on: self)`.
- `delegate` or parent reference that is not `weak`.
- `Timer` and `CADisplayLink` keep their target until `invalidate()`. Calling it in `deinit` is too late when they are what keeps the object: `deinit` never runs.
- `Task` with an endless `for await` that captures `self`; cancel it when the view goes.
- Block-based `NotificationCenter` observer whose token is not removed.
- Core Foundation "Create" and "Copy" results in Objective-C, `passRetained` without a release, `UnsafeMutablePointer.allocate` without `deallocate`.
- Objective-C blocks: weak outside, strong inside. Large loops need an `autoreleasepool`.

**Not leaks**: `self` in a closure that is not escaping, or that runs once and is released (`DispatchQueue.main.async`, `UIView.animate`).

**Prove**: Instruments (Leaks, Allocations with generations), Xcode's memory graph, `leaks <pid>` or `leaks --atExit -- ./program`. In a test: keep a `weak` reference, release the object, assert `nil`.
