# Test or validate

*Last updated: 2026-12-14*

> How a package proves the data it carries: data it ships is tested before release,
> data it receives is validated at runtime.
> Purpose — a broken declaration fails in CI, never in a consumer, and imported input is never trusted blindly.
> Use case — any SDK package or family that declares data in code or accepts it at runtime; key `test-or-validate`.

## Split [REQUIRED]

| Data | Arrives | Proved by | A failure stops |
|---|---|---|---|
| Declared in code the package ships — registries, catalogues, reference data | at build time | a test tier the release gate runs | the release, before pack |
| Received at runtime — API requests, registrations, imports, files | after release | a validator the package ships | the request, with a validation error |

- must prove a shipped declaration with tests, never a runtime validator —
  it cannot change after release (developer, 2026-12-10).
- must validate runtime input with a shipped validator, never trust it because the tests passed — no test sees it.
- must gate the release on those tests: the publish workflow runs the package's test tiers before pack,
  and a red tier ships nothing.
- must ship the declaration rules as a test kit in the family's `Testing` package once a second owner
  declares the same kind — each owner adds one test.
- may let the test kit run the shipped validator over the declarations
  when the same shape is both declared and received.

---

## Examples

- SCFD Sources: `OlxCategoryConformanceTests` runs the ECA category conformance over the OLX category enums, before
  `publish-packages.yml` packs the family.
- SCFD Module: `PostSearchStartQueryValidator` rejects a search request that repeats a date filter field.

---

## Neighbours

- [lego-grain](lego-grain.md) — when a test kit earns its own package
- [reference data](backend/dotnet/core/mla/constructs/data/reference-data.md) — declarations a test checks
- [swappable modules](swappable-modules.md) § *Conformance* — one shared suite every adapter runs
