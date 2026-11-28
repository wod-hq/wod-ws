# Reference data

*Last updated: 2026-11-29*

> A set a third party owns — a category tree, a region list, a taxonomy — kept as a data file we sync.
> Purpose — the third party adds, renames and drops members on its own schedule; as an enum each change would be a code change and a database migration, and PG enum labels cannot be dropped.
> Use case — any set whose members a third party, not we, decide (OLX categories, IAB); the counterpart of [enums](enums.md).

## Location

### File
- must be a data file (JSON) beside the adapter that owns the third party, embedded in its package — `sources/Olx/olx-uz.categories.json`.
- must not be declared as a C# `enum` or a native PG enum → [enums](enums.md).

---

## Declaration

### Key
- must key each node by an English kebab-case path in our words — `real-estate/apartments`; the parent is the key minus its last segment.
- must keep the third party's own codes only in `nativeId` (`1511`) and `route` (`/nedvizhimost/kvartiry/`), never in the key.
- must not change a key once published; a sync matches nodes by `nativeId`, so a third-party rename updates only the labels or the route.

### Labels
- must keep every language the third party labels a node in (`uz`, `ru`) and add an English label.

### Code
- must name a node in code through constants generated from the data file, never a hand-typed key string — a typo fails the build, and the data file stays the source of truth.
- must generate the constants in the package that owns the tree; the class names are the owning product's convention (SCFD: `{Registry}ExternalCategories` and `{Registry}InternalCategories`).

```csharp
// ✅ generated from the data file
Category = OlxExternalCategories.RealEstate.Apartments.Sale,
// ❌ a typed key: a typo compiles and fails at runtime
Category = "real-estate/apartments/sael",
```

---

## Neighbours

- [enums](enums.md) — a closed set we own
- [constants](constants.md) — one value's authority
