# Leases

*Last updated: 2026-12-05*

> A disposable handle that gives one holder exclusive use of an acquired resource until disposal or expiry.
> Purpose — the hold is a value the caller owns, so the release is one `Dispose` rather than a second call to
> remember.
> Use case — a proxy IP, a pooled connection, an account slot, a route held for one read.

## Location

### Folder
- must sit in a `Leases/` folder beside the concern whose resource it holds.

### File
- file rules → [one type, one file](../../mla.md).

---

## Declaration

### Type doc

#### [Summary](../../../lla/notation/documentation/summary.md)
- must start a concrete implementation with **Holds**, naming the resource and who holds it.
- interface starter → [language constructs](../../../lla/constructs/constructs.md) § *Behavior components*.
- must not describe the work done with the resource — a lease does none.

```csharp
// ✅ names the resource and its holder
/// <summary>Holds one outbound proxy for its caller until expiry or disposal.</summary>
// ❌ describes work done through the resource, which reads as a broker
/// <summary>Sends requests through an outbound proxy.</summary>
```

### Construct
- declaration and collaborators → [behavior](behavior.md) § *Shared rules*.
- must implement `IDisposable` or `IAsyncDisposable`; disposing it releases the resource.
- must be returned by an acquire call on its owner — a `Broker`, a `Repository` or a pool — never injected.
- must expose only the held resource or what reaches it — its address, credentials, client, expiry.
- may expose a factory over the held resource — `CreateHandler()` — when the caller needs a fresh wrapper per use.

### Type name
- must suffix with `Lease`, named for the **resource** held — `IpLease`, `AccountSessionLease`.
- must reach for `Scope` instead when the type has verbs that do work and save or complete it — a lease only
  holds.
- must reach for `Model` instead when disposing it releases nothing — a lease's disposal gives something back.
- must reach for `Service` instead when the type is injected and shared — a lease belongs to one holder.
- must not suffix with `Token` (a signal copied freely, such as `CancellationToken`), `Handle` (an OS or
  interop handle) or `Lock` (`System.Threading.Lock`).

```csharp
// ✅ the resource held, released on disposal
public interface IIpLease : IAsyncDisposable
// ❌ `Service` hides that the caller holds the proxy and must give it back
public interface IProxyService : IAsyncDisposable
```

---

## Content

- must release the resource once, however many times it is disposed.
- must belong to one holder at a time — handing the lease on hands on the duty to release it.
- may expire on the owner's clock; an expired lease reports it (`IsActive`, `ExpiresAtUtc`) rather than failing
  silently.
- must not do work beyond exposing the resource — work run under the hold belongs to a [scope](scope.md).
- examples → `OutboundProxyLease`, `DataConnectionLease` (core); `IIpLease`, `IFetchTransportLease` (fetch).
