# Application requests

*Last updated: 2026-11-26*

> The in-process message a caller dispatches — a `Query`, a `Command` or an `Event`.
> Purpose — a caller names the work it wants without naming who does it.
> Use case — every use case reachable from a controller, a handler, or a hosted service.

## Location

### Folder
- must sit in a `Queries/`, `Commands/` or `Events/` folder under the domain that owns the use case.

### File
- file rules → [one type, one file](../../mla.md).

---

## Declaration

### Type doc

#### [Summary](../../../lla/notation/documentation/summary.md)
- type summary baseline → [data](data.md) § *Shared rules*.
- must name the action the concrete message asks for.
- marker-interface documentation → [language constructs](../../../lla/constructs/constructs.md#type-documentation).

#### [Type params](../../../lla/notation/documentation/typeparams.md)
- must carry a `<typeparam>` for the result a marker is generic over.

```csharp
// ✅ the marker defines, the message asks
/// <summary>Defines a query that returns <typeparamref name="TResult"/>.</summary>
/// <summary>Represents a query to get every channel.</summary>
// ❌ Represents claims a value the marker carries nothing of
/// <summary>Represents a query returning a result.</summary>
```

### Construct
- declaration baseline → [data](data.md) § *Shared rules*.
- must not reference an [api request](api-request.md) — the dependency points one way.
- must declare `{ get; init; }` — a message is built once and never written again.
- member shape (`required`, non-nullable) →
  [constructs](../../../lla/constructs/constructs.md) § *Data components*.
- search text member naming → [Search input](../../../lla/notation/naming/naming.md#search-input).
- must require concrete values at construction for choices with fixed defaults.
  HTTP defaults come from [request mapping](../../domains/api/api-messages.md#mapping).
- may carry an absent value for a real optional input or a fallback that needs calculation, configuration or stored state.
- must resolve such a fallback where its inputs are available, before passing the choice downstream.
- must use separate request types for operations that require different inputs, even when they share an endpoint.

### Pagination
- must use a non-nullable `int PageSize` for a query's effective page size. Validate the operation's supported range.
- must use the BE SDK's `IndexedPaginationModel` for a resolved zero-based page index and size.
- may accept an optional override when a saved result supplies the size. Resolve it before reading the page.

### Type name
- must suffix with `Query`, `Command` or `Event`.
- must read `{Domain}{Action}{Kind}`, domain-first and singular — `CodeGetByIdQuery`.

```csharp
// ✅
public sealed record CodeGetByIdQuery : IQuery<AppResult<CodeDto>>
// ❌ verb-first reads like an endpoint, and these are searched by domain
public sealed record GetCodeByIdQuery
```
