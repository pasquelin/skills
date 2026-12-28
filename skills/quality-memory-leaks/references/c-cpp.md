# C and C++

**Leaks**
- An early `return`, `goto`, `break` or exception between the acquisition and the release. Check each exit, one by one.
- `p = realloc(p, n)`: on failure, the old block is lost.
- Owning pointer overwritten, or a struct freed before its members.
- Base class deleted through a pointer without a virtual destructor; a class with a raw owner and the default copy.
- `shared_ptr` cycle, or a lambda stored in the object that it captures by `shared_ptr`: use `weak_ptr`.
- `delete` for `new[]`, `free` for `new`; memory allocated by one library and freed by another.
- Descriptor, `mmap`, `DIR*`, handle or lock, not only heap memory. Thread neither joined nor detached.

**Pattern**: C++: `unique_ptr` with a deleter for any handle, no bare `new`. C: one exit label that frees in reverse order, pointers set to `NULL` at the start.

**Not leaks**: memory reachable until the process ends, such as a singleton.

**Prove**: `-fsanitize=address` with `ASAN_OPTIONS=detect_leaks=1` (Linux; Apple's clang does not have LeakSanitizer, use `leaks --atExit -- ./program`), `valgrind --leak-check=full --track-fds=yes`, `heaptrack` or Massif for growth. Static: `clang --analyze`, `clang-tidy`, `gcc -fanalyzer`.
