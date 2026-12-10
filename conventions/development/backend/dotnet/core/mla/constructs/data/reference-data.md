# Reference data

*Last updated: 2026-12-10*

> A set a third party owns — a category tree, a region list, a taxonomy — declared in C# as an enum and synced by hand.
> Purpose — the third party adds, renames and drops members on its own schedule; stored by name, a change needs no database migration, while a PG enum label can never be dropped.
> Use case — any set whose members a third party, not we, decide (OLX categories, IAB); the counterpart of [enums](enums.md).

## Location

### File
- must be declared in C# in the package of the adapter that owns the third party: an enum whose members carry their data as attributes (`[CategoryRoute]` on `OlxExternalCategoryType`), read once by reflection into lookups (developer, 2026-12-10).
- may seed the first declaration from a one-off read (a JSON dump, a script), then must delete the read and the script — no data file, generator or script is committed (developer, 2026-12-09).
- must store and serialize a member by its name, never as a native PG enum or an integer.

---

## Declaration

### Member
- must name each member in our English words from the meaning — `RealEstateApartmentsSale`, never the third party's code.
- must keep the third party's own codes only in the member's attributes (`route`: `/nedvizhimost/kvartiry/`), never in the name.
- must not rename a member once published; a sync is a hand edit, so a third-party rename changes only the member's attributes.
- must carry only the data a reader uses — a native id, labels or flags join when code needs them (developer, 2026-12-09).

### Code
- must name a member in code through the enum, never a hand-typed string — a typo fails the build.
- must check the declarations with a test: every member carries its data.
- must declare the enum in the package that owns the set; the names are the owning product's convention (SCFD: `{Registry}ExternalCategoryType` and `{Registry}InternalCategoryType`, with the enum suffix of [enums](enums.md)).

```csharp
// ✅ an enum member
Category = OlxExternalCategoryType.RealEstateApartmentsSale.ToRef(),
// ❌ a typed key: a typo compiles and fails at runtime
Category = "real-estate/apartments/sael",
```

---

## Neighbours

- [enums](enums.md) — a closed set we own
- [constants](constants.md) — one value's authority
