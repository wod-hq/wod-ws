# Reference data

*Last updated: 2026-12-09*

> A set a third party owns — a category tree, a region list, a taxonomy — declared in C# and synced by hand.
> Purpose — the third party adds, renames and drops members on its own schedule; as an enum each change would need a database migration, and PG enum labels cannot be dropped.
> Use case — any set whose members a third party, not we, decide (OLX categories, IAB); the counterpart of [enums](enums.md).

## Location

### File
- must be declared in C# in the package of the adapter that owns the third party: specs for the data, constants for the names — `OlxCategoryTrees.External.cs`, `OlxExternalCategories.cs`.
- may seed the first declaration from a one-off read (a JSON dump, a script), then must delete the read and the script — no data file, generator or script is committed (developer, 2026-12-09).
- must not be declared as a C# `enum` or a native PG enum → [enums](enums.md).

---

## Declaration

### Key
- must key each node by an English kebab-case path in our words — `real-estate/apartments`; the parent is the key minus its last segment.
- must keep the third party's own codes only in `nativeId` (`1511`) and `route` (`/nedvizhimost/kvartiry/`), never in the key.
- must not change a key once published; a sync is a hand edit that matches nodes by `nativeId`, so a third-party rename updates only the labels or the route.

### Labels
- must keep every language the third party labels a node in (`uz`, `ru`) and add an English label.

### Code
- must name a node in code through its constant, never a hand-typed key string — a typo fails the build.
- must keep the constants and the specs in step with a test: every constant has a spec, every spec a constant.
- must declare the constants in the package that owns the tree; the class names are the owning product's convention (SCFD: `{Registry}ExternalCategories` and `{Registry}InternalCategories`).

```csharp
// ✅ a declared constant
Category = OlxExternalCategories.RealEstate.Apartments.Sale,
// ❌ a typed key: a typo compiles and fails at runtime
Category = "real-estate/apartments/sael",
```

---

## Neighbours

- [enums](enums.md) — a closed set we own
- [constants](constants.md) — one value's authority
