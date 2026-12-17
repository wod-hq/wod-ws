# Repositories

*Last updated: 2026-12-17*

> A data-access seam over rows, documents, blobs, caches or files, independent of its storage engine.

## Location

### Folder
- must sit in a `Repositories/` folder under the domain whose data it stores.
- must split reads from writes by **folder** when a repository grows — `Queries/`, `Commands/`.

### File
- file rules → [one type, one file](../../mla.md).

---

## Declaration

### Type doc

#### [Summary](../../../lla/notation/documentation/summary.md)
- must start with **Accesses**, whichever direction the class runs in.
- must name the data it reaches, never the storage commands it runs.
- must carry `<remarks>` only when a multi-method command class needs a directive.

```csharp
// ✅ names the rows
/// <summary>Accesses OLX external listings that have not been enriched yet.</summary>
// ❌ names the mechanism, which changes without the contract changing
/// <summary>Accesses listings using a Dapper query with a join.</summary>
```

### Construct
- must take the storage collaborator through its constructor → [behavior](behavior.md) § *Shared rules*.

### Type name
- must suffix with `Repository`, prefixed by the rows it reaches — `OlxListingsRepository`.
- must not suffix a class `Query` / `Command` — those name a [dispatched message](../data/application-request.md).
- must prefix an implementation with its storage engine, never its access library -- `PostgresContentPublisherRepository`, `InMemoryFetchHostRepository`; one implementation may use EF Core and Dapper together (developer, 2026-12-14).

```csharp
// ✅
public sealed class OlxListingsRepository(IDbConnectionFactory connectionFactory)
// ❌ `Query` names a mediator message, so the same word carries two roles
public sealed class UnenrichedListingsQuery
```

---

## Content

### Method names

- must name plain storage operations as the backend SDK's repository contracts do. Use `GetByIdAsync`,
  `GetAllAsync`, `ExistsAsync`, `CountAsync`, `CreateAsync`, `UpdateAsync` and `DeleteAsync` for their
  corresponding operations.
- may qualify a storage operation by its selection or guarantee, such as `GetByKeyAsync`,
  `GetByIdForUpdateAsync`, `AddIfAbsentAsync` or `UpsertAsync`.
- must name an application operation for what the caller does, such as `ListPostPublishersAsync` or
  `DeclarePostPublisherAsync`. Its repository can fulfill it through a storage operation.
- must use `Add` for staging a new entity in the current unit of work. `CreateAsync` persists it.

### Writes

- must start each write method with the validator of its input as a guard -- the entity's validator for
  `CreateAsync` and `UpdateAsync` (developer, 2026-12-11).
- must give an application write whose input is not one entity its own input validator -- a transaction
  that inserts many entities in one go validates its own input shape (developer, 2026-12-11).
- must validate every entity of a batch write before writing any of them. One invalid entity stops the whole
  write by default.
- may let a range write's options choose per-item validation. Invalid inputs then keep their errors at their
  input positions, only valid inputs reach SQL, and no valid input means no SQL (developer, 2026-12-17).
- must return a `Result` or `Result<T>` from a write method; a guard failure returns its `ValidationError`
  and writes nothing (developer, 2026-12-11).
- must return a range write as one result per input in input order, or as one failed result with a nonempty
  list of typed failures. Give a failure an input index only when the evidence identifies that input
  (developer, 2026-12-17).
- must give each return shape of a write its own method. Apply the
  [result naming rule](../../../lla/notation/naming/naming.md#methods-differing-only-in-result).
  `UpsertRangeAsync` returns the repository's one projection, entities or IDs. An additional projection shares
  its validation, ordering and write policy. Options control execution. The method determines the result type.
- must stamp audit times itself when it writes with direct SQL, because `SaveChanges` interceptors run only for
  tracked changes EF saves. Sample the clock once per logical range and bind that value in every command. Set
  both times on insert, keep the creation time on update, and keep both when nothing changed (developer, 2026-12-17).
- placement and the plain-CRUD exception → [validation](../../domains/validation/validation.md#placement).

- failure modes and carrier selection → [results](../../components/result.md).
- storage access → [persistence](../../domains/persistence/persistence.md).
- what it logs → [logging](../../domains/observability/logging/logging.md#repository).
