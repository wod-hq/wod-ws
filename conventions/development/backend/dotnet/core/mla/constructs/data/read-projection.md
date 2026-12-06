# Read projections

*Last updated: 2026-12-06*

> One result row of a raw read query (Npgsql reader, Dapper, `SqlQuery`) a repository fills, then maps onward.
> Purpose — a raw-SQL shape named for its role is no entity or model (SCFD's `*Row` passed for both, 2026-12-06).
> Use case — a hand-written read query matching no model, entity or value 1:1 — a join, narrowed or computed columns.

## Location

### Folder
- must sit in a `ReadProjections/` folder beside the repository that fills it.

### File
- file rules → [one type, one file](../../mla.md).

---

## Declaration

### Construct
- must be `internal sealed record`; a positional record is allowed, since a reader fills every column at once.
- must carry primitives, enums and value objects only — data, never behavior.
- must never be EF-mapped; an EF-mapped type is an [entity](entity.md).
- must not leave the repository — the repository maps it to a [model](model.md), an entity or a value before returning.
- must not declare one when the query can read straight into an existing model, entity or value — read into that.

### Type name
- must suffix with `ReadProjection`, noun-first and singular — `LinkReadProjection`, `DuplicateCandidateReadProjection`.
- must qualify only when one noun carries two read shapes in one repository, as [model](model.md) § *Type name* does.
- must never use `Row`, `Record`, `Dto` or `Model` for this role.

```csharp
// ✅ the reader fills the projection; the repository returns a model
internal sealed record LinkReadProjection(Guid Id, Guid PostId, LinkState State, DateTimeOffset? CheckedAt);

public async Task<LinkModel?> GetByIdAsync(Guid id, CancellationToken ct)
{
    var link = await connection.QuerySingleOrDefaultAsync<LinkReadProjection>(LinkSql.ById, new { id });
    return link is null ? null : new LinkModel
    {
        Id = link.Id, PostId = link.PostId, State = link.State, CheckedAt = link.CheckedAt,
    };
}
// ❌ `Row` names the table, not the role
internal sealed record LinkRow(Guid Id, Guid PostId, LinkState State, DateTimeOffset? CheckedAt);
```
