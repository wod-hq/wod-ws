# Options

*Last updated: 2026-12-16*

> Options supplied in code when configuring a component or invoking an operation.

## Keys

| Key | Applies to | Example |
|---|---|---|
| [`di-registration-options`](#di-registration-options) | Component configuration during DI setup | `SqlNamingOptions` |
| [`per-call-options`](#per-call-options) | One invocation of an operation | `UpsertRangeOptions` |

---

## Location

### Folder
- must keep DI registration options beside the SDK's `Add*` extension or in the service layer's `Settings/` folder.
- must keep per-call options with the operation's contract.
- must not introduce a separate `Options/` folder.

### File
- file rules → [one type, one file](../../mla.md).

---

## Declaration

### Type doc

#### [Summary](../../../lla/notation/documentation/summary.md)
- must start with **Holds**, and name the behavior the values steer.
- must not name a configuration section — an `Options` binds to none.

```csharp
// ✅ names what the values steer
/// <summary>Holds the casing applied to generated SQL identifiers.</summary>
// ❌ names a section, which this type never has
/// <summary>Holds the SqlNaming settings section.</summary>
```

### Construct
- declaration baseline → [data](data.md) § *Shared rules*.
- must choose the [key](#keys) by when the caller supplies the values.

### Type name
- must suffix with `Options` — `SqlNamingOptions`, `DbUpOptions`.

---

## DI registration options

An `Add*` extension can consume the options during setup without registering the options instance in DI.

- must name the configured subject — `SqlNamingOptions` for SQL naming.
- must use a record with `{ get; set; }` for members a configuration delegate assigns.
- defaults and required members → [constructs](../constructs.md#settings-vs-options).
- options built from module settings → [module configuration](../constructs.md#module-configuration).
- registration choices → [options](../../components/options.md#registration).

---

## Per-call options

- must be a `readonly record struct` whose zero value is its default — every member defaults to zero, an enum member
  to its first value → [enums](../../components/enums.md).
- must declare `{ get; init; }` — the caller builds it with an object initializer or `with`, so it stays immutable.
- must expose its defaults as `public static {Type} Default => default;` — one click from a signature shows them.
- must be taken as `{Type} options = default`, after the inputs and before the `CancellationToken` →
  [parameters](../../../lla/components/parameters.md#defaults).
- must name the shared operation, omitting `Async` and any
  [result qualifier](../../../lla/notation/naming/naming.md#methods-differing-only-in-result).
  `UpsertRangeAsync` and `UpsertRangeReturningIdsAsync` both take `UpsertRangeOptions`.
- must declare a shape several methods share as a contract their options implement —
  `UpsertRangeOptions : IRepositoryRangeWriteOptions`.
- must pass the value directly to the method and keep it out of DI.

---

## Against `Settings`

- must choose between [settings and options](../constructs.md#settings-vs-options) by how the values are supplied.
- must rename the type when its values move between caller code and configuration binding.
- must use the destination role's accessors and defaults.

---

## Neighbours

- [options](../../components/options.md) — the delegate, registration, and member docs
- [settings](settings.md) — the same values once configuration supplies them
