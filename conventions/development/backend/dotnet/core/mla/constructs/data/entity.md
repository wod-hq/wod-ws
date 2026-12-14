# Entities

*Last updated: 2026-12-14*

> The type that owns a row and its identity.
> Purpose — the domain model stays ORM-free, so one model serves EF interceptors and hand-written SQL alike.
> Use case — any persisted type; a shape stored inside a row is a [value object](value-object.md).

## Location

### Folder
- must sit in an `Entities/` folder under the subdomain that owns it.

### File
- file rules → [one type, one file](../../mla.md).

---

## Declaration

### Type doc

#### [Summary](../../../lla/notation/documentation/summary.md)
- type summary baseline → [data](data.md) § *Shared rules*.
- must state the domain concept and its entity role. Use `Represents a {domain concept} entity.`
- must put the concept's definition and relationships in the repository's domain documentation. The persistence
  mapping owns the table name.

```csharp
/// <summary>Represents a post publisher entity.</summary>
```

### Construct
- declaration baseline → [data](data.md) § *Shared rules*.
- must declare a `sealed record`.
- must reference no ORM type; the domain assembly stays provider-free.
- must implement the keyed contract → [entity contracts](../../domains/persistence/entities/entity-contracts.md).
- must declare `{ get; set; }` for the mutable entity contract.
- member shape (`required`, non-nullable) →
  [constructs](../../../lla/constructs/constructs.md) § *Data components*.

```csharp
// ✅
public sealed record ChannelEntity : IEntityWithId<Guid>
// ❌ a positional record fixes the member order into every call site
public sealed record ChannelEntity(Guid Id, string Slug);
```

### Relationships

- must back each link between two entities with a database foreign key, declared on the dependent as its
  foreign-key member -- `ContentSourceEntity.ContentPublisherId`; a matching key column with no constraint is no link.
- must give both ends a navigation member: a reference on the dependent, a collection on the principal --
  `ContentSourceEntity.ContentPublisher`, `ContentPublisherEntity.ContentSources` (developer, 2026-12-14).
  - except the principal's end when its package must not reference the dependent's -- SCFD's
    `ContentSourceSettingsEntity.ContentSource` points to ECA, and ECA's `ContentSourceEntity` holds no `Settings`,
    since ECA never references SCFD; the foreign key stays in the store (developer, 2026-12-14).
- must keep navigation members plain properties; the relationship, its delete behavior and the constraint name live
  in the [entity configuration](../../domains/persistence/access/ef/entity-configuration.md).
- may keep the related row's typed key beside its foreign key when code matches the row against declared data by key --
  `ContentSourceEntity.ContentPublisherKey` beside `ContentPublisherId`; the id carries the table link, the key the match
  in code, and one composite foreign key on `(id, key)` keeps the key from drifting (developer, 2026-12-14).

```csharp
// ✅ the id carries the table link, the key the match with declared data
public required Guid ContentPublisherId { get; set; }
public required OrganizationKey ContentPublisherKey { get; set; }
public ContentPublisherEntity? ContentPublisher { get; set; }
// ❌ a key column alone: the store holds no foreign key and the model no navigation
public required OrganizationKey ContentPublisherKey { get; set; }
```

### Comparison and copies

- must compare keys when asking whether separate instances represent the same row.
- may compare field values when asking whether their selected state matches; generated record equality applies each member's own equality semantics, including reference equality for arrays and lists.
- must use stable extracted keys or immutable field tuples for hashed lookups; a comparer reading mutable fields requires those fields to remain unchanged while the object is stored as a key or set element.
- must preserve reference membership for EF identity-bearing navigation collections; application key/value comparison does not replace that persistence requirement.
- must follow the [prototype copy contract](../patterns/prototype.md) for shallow variants and isolated data graphs.

### Type name
- must suffix with `Entity`, singular — `ChannelEntity`, `ListingEntity`.
- the [entity naming tests](../architecture-tests.md#naming-tests) enforce it.
