# Scopes

*Last updated: 2026-12-05*

> A disposable unit of work run under an acquired resource — its verbs act under the hold, and one call saves or
> completes the work.
> Purpose — the work and its hold end together, so no caller writes state after the hold is gone.
> Use case — a host's state read and saved under that host's lock; a call admitted to a host and completed with
> its outcome.

## Location

### Folder
- must sit in a `Scopes/` folder beside the concern whose work it bounds.

### File
- file rules → [one type, one file](../../mla.md).

---

## Declaration

### Type doc

#### [Summary](../../../lla/notation/documentation/summary.md)
- must start a concrete implementation with **Scopes**, naming the work and the hold it runs under.
- interface starter → [language constructs](../../../lla/constructs/constructs.md) § *Behavior components*.

```csharp
// ✅ names the work and the hold it runs under
/// <summary>Scopes the reads and writes of one host's state under that host's lock.</summary>
// ❌ names only the hold, which reads as a lease
/// <summary>Holds one host's lock.</summary>
```

### Construct
- declaration and collaborators → [behavior](behavior.md) § *Shared rules*.
- must implement `IDisposable` or `IAsyncDisposable`; disposing it ends the work and releases the hold.
- must be returned by a begin or acquire call on its owner, never injected.
- must expose the work as verbs that act only under its hold — `SaveAsync`, `CompleteAsync`.

### Type name
- must suffix with `Scope`, named for the **work** it bounds — `FetchHostScope`, `FetchRequestScope`.
- must reach for `Lease` instead when the type only holds a resource and exposes it — a scope does work.
- must reach for `Service` instead when the type is injected and outlives one unit of work.
- must reach for `Repository` instead when the type itself reaches the store — a scope works under the hold a
  repository handed out.
- must not suffix with `Context` (a bag of ambient state, such as `DbContext` or `HttpContext`) or `Session`
  (taken by data sessions and fetch sessions).
- must not be read as a DI scope (`IServiceScope`) — its owner returns it, and the container never creates it.

```csharp
// ✅ the work bounded, saved under the hold
public interface IFetchHostScope : IAsyncDisposable
// ❌ `Lease` hides that the type saves state under the lock
public interface IFetchHostLease : IAsyncDisposable
```

---

## Content

- must release its hold once, however many times it is disposed.
- must keep its verbs to the held resource — work beyond it belongs to a [service](service.md).
- must not act after disposal — the hold that made the work safe is gone.
- examples → `TransactionScope` (.NET); `IFetchHostScope`, `IFetchRequestScope` (fetch).
