# Entity contracts

*Last updated: 2026-12-06*

> The interfaces a persisted type implements — identity, audit, soft-delete, tenancy and concurrency.
> Purpose — contracts live in a zero-ORM package, so the Domain assembly never references EF Core.
> Use case — shaping a new [entity](../../../constructs/data/entity.md), or wiring an interceptor that stamps one.
> Point ids cite the [migrations analysis](../../../../../../../../../ideas/migrations-analysis-2026-10/migrations-analysis-2026-10.md).

## Identity

`IEntity` is the umbrella — it says the type is a table shape, and says nothing about keys. Every concrete
type declares **which shape of key it has**, so a missing key reads as a choice rather than an oversight.

| Contract | For | Key |
|---|---|---|
| `IEntityWithId<TId>` | the ordinary row | one column, exposed as `Id` |
| `IEntityWithCompositeKey` | a join or link row | two or more columns, no single `Id` |
| `IEntityWithoutKey` | a view- or query-backed read shape | none |

- must implement `IEntityWithId<TId>` for a row with one key column. It inherits `Id` from `IHasId<TId>`.
- must constrain its ID type with `where TId : notnull, IEquatable<TId>`.
- must use `Guid` as the standard `TId`.
- must declare exactly one of the three on a concrete type — bare `IEntity` cannot say whether the key was
  chosen or forgotten, so it is the one shape a reviewer cannot check.
- must not implement `IEntity` directly; the three derive from it, and generic code constrains on it.
- must not wrap a composite key in a value-object `TId` to reach `IEntityWithId<TId>` — the provider keys on
  the real columns, so the wrapper maps to nothing.
- all four live in the SDK's `Data.Abstractions`, provider-free by construction.

- must declare an entity-shaping rule here, never in a database, access or migration doc —
  [persistence](../persistence.md) § *The contract leads, the provider follows*.

---

## Members

- must be non-nullable unless the column is genuinely optional.
- must be `required` with `{ get; set; }` when persistence always returns the value.
- must drop `required` and initialize with `null!` when the value is not always loaded — relations, joined fields.
- must use `List<T>` for a collection.
- storage mapping → [database conventions](../database/database.md).

---

## Traits

Single-purpose interfaces, never base classes — an entity composes exactly the traits it has.

| Concern | Interface | Adds |
|---|---|---|
| creation time | `ICreatedTimeAuditable` | `CreatedAt` |
| creation actor | `ICreatedActorAuditable<TActorId>` · `ICreatedActorAuditable` | `CreatedBy` |
| update time | `IUpdatedTimeAuditable` | `UpdatedAt` |
| update actor | `IUpdatedActorAuditable<TActorId>` · `IUpdatedActorAuditable` | `UpdatedBy` |
| deletion time | `IDeletedTimeAuditable` | `DeletedAt?` |
| deletion actor | `IDeletedActorAuditable<TActorId>` · `IDeletedActorAuditable` | `DeletedBy?` |
| tenant scope | `IHasTenant<TTenantId>` | `TenantId` |

Use case → traits:

| Use case | Traits |
|---|---|
| append-only — log, event, raw capture | `ICreatedTimeAuditable` |
| editable record | `ICreatedTimeAuditable` · `IUpdatedTimeAuditable` |
| a person creates or edits it | the above · `ICreatedActorAuditable` · `IUpdatedActorAuditable` |
| soft-deletable | the above · `IDeletedTimeAuditable`; `IDeletedActorAuditable` when a person deletes |

- must name a trait `I{Verb}{Dimension}Auditable` — `Time` or `Actor`; the property keeps the column idiom
  (`CreatedAt`, `CreatedBy`) (developer, 2026-12-03).
- must compose the traits an entity has one by one — no interface combines two traits.
- the plain actor trait fixes `TActorId` to `Guid`; the generic one serves another struct id.
- must keep `DeletedBy` nullable, set together with `DeletedAt` — a live row has no deleter.
- must take creation-only audit on an append-only type — a phantom `UpdatedAt` claims a lifecycle it has not got.
- must let the interceptor stamp `CreatedAt` once and `UpdatedAt` on every update; `CreatedAt` never changes (M74).
- must soft-delete by `DeletedAt` alone: set means deleted, null means live (M75).
- column shapes → [Postgres audit and soft delete](../database/postgres/postgres.md#audit-and-soft-delete).
- must use a struct as `TActorId` — the actor traits constrain it, and `Guid` is the standard.
- must stamp a write no person made — a seed, a sync, a worker — with the system user's fixed id, never a
  label such as `setup` or `system` (developer, 2026-12-03).

---

## Concurrency

Optimistic-concurrency tokens are mutually exclusive — an entity implements at most one, matching its store.

| Store | Interface | Token |
|---|---|---|
| provider-agnostic | `IVersioned` | `Version` (`uint`) |
| Postgres | `IHasXmin` | `Xmin` (`uint`) |
| SQL Server | `IRowVersioned` | `RowVersion` (`byte[]`) |

- must not stack two tokens on one entity.


---

## Tenancy

- must take tenant scope from server-authoritative caller context, not an untrusted body field.
- must enforce tenant scope on reads and writes when a stored row is tenant-owned.
- must not infer isolation from implementing `IHasTenant<TTenantId>` alone.
- must keep authorization at the owning boundary → [identity](../../identity/identity.md#authorization).
