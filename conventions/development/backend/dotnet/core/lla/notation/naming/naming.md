# Naming

*Last updated: 2026-12-16*

> Cross-cutting naming for backend types, members, and extension methods — the symbol name,
> never its file, namespace, or project.
> Purpose — the name says what a thing *does*; the brand lives in the package, never inside the code it ships.
> Use case — reach for it whenever you name a class, method, extension, or a bool-returning member.

## No brand / product prefix

- a **type, member, or extension-method** name carries **no product / brand prefix**
- `MigrateDatabaseAsync` not `MigrateForeverPinDatabaseAsync` · `DatabaseContext` not `ForeverPinDbContext`
- **project / package names keep the brand** — `ForeverPin.Api`, `WoW.Two.Sdk.Beta.Be`
  - the carve-out is the name identifying the *assembly*, never the code inside it
- every symbol under `ForeverPin.*` is already forever-pin's; the prefix tells a reader nothing the namespace doesn't

---

## Property names and owners

- must omit the enclosing domain subject from the names of its own properties. Use `Name` on
  `PostPublisherEntity`. Its XML summary supplies the publisher as the owner.
- must qualify a related value when that identifies a different subject. Use `PostPublisherId` on `PostSourceEntity`.
- property summary wording → [documentation](../documentation/documentation.md#name-the-referent-required).
- a member typed by an enum → § *Classification names*.

---

## Classification names

- must end every enum name in `Type`, `Status`, `Level` or `Method`. The suffix marks the file as an enum and gives
  every repo one shape (developer, 2026-12-08).
  - `Status` when the value is where a thing stands in its lifecycle: `PostStatus`.
  - `Level` when the values rank on one scale: `LanguageLevel`, never `LanguageType`.
  - `Method` when the values are ways to perform one operation: `HttpRequestMethod`, `PostSourceReadMethod`.
  - `Type` for every other enum.
- must merge `Kind` into `Type` and `State` into `Status`: `AccessChangeKind` becomes `AccessChangeType`, `PostState`
  becomes `PostStatus`.
- must keep any other dimension word and add `Type` after it: `LinkRole` becomes `LinkRoleType`, `ListingCurrency`
  `ListingCurrencyType`.
- must name the member after its enum without the subject: `PostSourceReadMethod` gives `ReadMethod`, `LinkRoleType`
  `RoleType`, `PostSourceType` `Type`, `PostStatus` `Status`. `RequestFailureModel.Type` uses `RequestFailureType` values
  such as `Timeout`.
- must prefix each member with its role when one owner holds two members of the same enum: `RangeProcessingMethod`
  gives `ValidationProcessingMethod` and `WriteProcessingMethod` (developer, 2026-12-15).
- must use `{Subject}TypeConstants` for a class of constant type identifiers.
- must preserve identifiers required by frameworks and external contracts. A local enum follows the local convention
  even when it represents values from an external system.

---

## `using static` is banned

- **never `using static`** on an extensions class or any other type — it strips the class name off the call site
  - `Clean(value)` no longer says which extension it came from
- call through the class — `ContentEncodingExtensions.Clean(value)`
  - or make it a real extension method, so the receiver carries the origin: `content.ToPayload()`
- bare function calls read as another language — C# puts the owning type in the call for readability.

---

## Predicates — `Is` / `Has` / `Can`

- a **bool-returning** method or property starts with `Is` / `Has` / `Can` (or `Should` / `Was` by tense), never `Be`
- `IsAbsoluteHttpUrl` not `BeAbsoluteHttpUrl` · `HasPendingChanges` · `CanRetry`
- `Be*` is FluentValidation slang (`.Must(BeValid)`) — it reads as an assertion, not a state query
  - keep it out of method names even when the method backs a `.Must(...)`
- a **bool column** carries the same prefix in snake_case — `is_enabled`, `has_icon`, `can_retry`, never `turned_on`,
  `ai_allowed` → [Postgres naming](../../../mla/domains/persistence/database/postgres/postgres.md#naming)

---

## Update verb — `Update`

- must name a write to stored state `Update` / `updated` in every type, member, column, route, event and field
- must not use `Modify`, `Change`, `Alter`, `Mutate` or their forms there — `UpdatedAt` not `ModifiedAt` ·
  `IUpdatedTimeAuditable` not `IModificationAuditable` · `is_enabled_updated_by` not `enabled_changed_by`
- a layer's own call keeps its keyword — SQL `ALTER TABLE`, `INotifyPropertyChanged`, git's `modified` — but never names
  our entities or columns (developer, 2026-12-03: "we need to stick to 'update' and refuse 'modified', 'changed' …
  everywhere")
- the frontend follows it too → [frontend naming](../../../../../../frontend/core/lla/notation/naming/naming.md#banned-names)

---

## Repository collection writes

- must add `Range` to the operation when the caller supplies its targets as a collection of entities or IDs.
- must place `Range` before the optional result qualifier and `Async`, as in `CreateRangeAsync`,
  `UpdateRangeAsync` and `UpsertRangeReturningIdsAsync`.
- must keep execution details such as `Batch` and `Bulk` out of the method name.
- must omit the collection suffix when the collection only filters a query or supplies a field on one row.

---

## Methods differing only in result

- must keep the same operation name when the inputs, effects and guarantees are the same. Keep the usual
  result unqualified. For another projection append `Returning` and the value the caller receives before
  `Async`. A range of entities uses `UpsertRangeAsync` for stored entities and `UpsertRangeReturningIdsAsync`
  for their stored IDs. Both results can carry the same action and failure information.
- must qualify each projection when no usual result exists. Use a singular noun for one value and a plural
  for many, as in `ReturningId` and `ReturningIds`.
- must name the domain value in the qualifier. Omit wrappers like `Task`, `Result`, `List` and `Model`.
  Keep the same [per-call options](../../../mla/constructs/data/options.md#per-call-options) across projections.
- must keep selectors, additional input and different guarantees in the operation name. `ById` selects an
  input row and `ForUpdate` describes a lock. Ordinary reads such as `ListPublisherIdsAsync` already name
  the requested value and need no extra qualifier.

---

## Acronyms

- **Acronyms are always PascalCase, never all-caps** — `Id` not `ID`, `Api` not `API`, `Sql`, `Http`, `Json`, `Ui`.
- First letter capital, rest lowercase, **even when it distorts an established acronym**.
- Applies to type / namespace / folder / member names.
- Governs *all-caps runs* only — a mixed-case proper name (`OAuth`, `SendGrid`, `MailKit`) is unaffected.
- Canonical for the whole ecosystem — the be sdk follows it too
  (`engineering/architecture/package-layout.md`).

---

## Search input

- must name the data member that carries a caller's free-text search terms or question `SearchText`.
- applies to request, query and criteria models. The corresponding HTTP field is `searchText`.

---

## Banned

- **Hungarian notation** — `m_`, `s_`, a leading `_` on anything but a private field.
