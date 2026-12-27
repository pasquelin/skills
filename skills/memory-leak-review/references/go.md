# Go

**Leaks**
- Goroutine blocked for ever: send on a channel nobody reads after an early return or a timeout, receive on one nobody closes, a `select` without `ctx.Done()`. It keeps everything its stack references.
- `resp.Body` not closed on every path where `err == nil`, error statuses included; `rows` not closed.
- `cancel` from `context.WithCancel` or `WithTimeout` not called.
- `defer` in a long loop: nothing is released before the function ends.
- Small slice or string of a huge one keeps it whole: `slices.Clone`, `strings.Clone`.
- Package-level map without eviction. A map never shrinks its buckets, even emptied.
- cgo memory: `C.CString` needs `C.free`.

**Version matters**: since Go 1.23, a `Timer` or `Ticker` no longer referenced is collected without `Stop`. Read `go.mod` before reporting one.

**Pattern**: whoever starts a goroutine knows how it stops. A buffer of 1 lets a lone sender finish. `errgroup` with a context for groups.

**Prove**: `goleak.VerifyNone(t)` in tests; `/debug/pprof/goroutine?debug=1`, where a count that climbs on one stack is the leak; the `goroutineleak` profile, standard from Go 1.27; two heap profiles compared with `go tool pprof -base`.
