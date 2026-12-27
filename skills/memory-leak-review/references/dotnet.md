# C# and .NET

**Leaks**
- `+=` on an event of a longer-lived object, without `-=`. A lambda cannot be removed unless it is stored. Static events keep every subscriber.
- `IDisposable` without `using`: streams, commands, `CancellationTokenSource`, and the registrations made on a long-lived token.
- `Timer` kept alive by its callback; `Subscribe` whose result is dropped.
- Static collection, or `MemoryCache` without size or expiry.
- Dependency injection: a singleton that holds a scoped service; a disposable transient resolved from the root container lives until the end.
- `HttpClient` created per request exhausts sockets: use `IHttpClientFactory`.
- `GCHandle`, `AllocHGlobal` and P/Invoke handles: use a `SafeHandle`. Arrays rented from `ArrayPool` and not returned.

**Not leaks**: events between objects that die together; memory the server collector keeps for itself.

**Prove**: `dotnet-counters monitor` for the trend, two `dotnet-gcdump collect` compared, `dotnet-dump analyze` then `dumpheap -stat` and `gcroot`. In a test: a `WeakReference`, `GC.Collect()`, `IsAlive` false. Static: rules CA2000, CA2213 and CA1001.
