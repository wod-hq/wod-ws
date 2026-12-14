# Extract, keep, remove

*Last updated: 2026-12-14*

> Where a component, helper or module lives — a shared SDK, the app, or nowhere.
> Use case — judging a piece already built or about to be built, in app code or in either SDK.

## Decision

- must ask whether the piece is generic or carries this app's domain logic; that decides where it lives.
- must ask why an app-local piece over an SDK primitive exists; avoiding duplication, extending a prop and restyling
  are not reasons.
- must not decide by the amount of logic — a label-only `Field` is SDK, a logic-heavy `ContentView` stays in the app.
- must decide by belonging, never by reuse — a piece foreign to its owner's domain moves out now, even if its owner
  stays its only consumer for good; counting likely consumers is not the test.
- must analyze the extraction vector first when a piece looks wrong, oversized or worth refactoring — whether it
  belongs in this package at all — and refactor its internals only once it stays (developer, 2026-12-13: two days
  went into ECA's category refs and dictionaries that only had to move out of `Eca.Abstractions`).
- must move a piece that belongs elsewhere to `to-extract/{target-slug}/` as it is, then finish the owner's main
  components; the extracted package gets its own review and iteration later ->
  [solution organization § To extract](backend/dotnet/shapes/service/architecture/architecture.md#to-extract).

---

## Extract

- must extract a generic piece to the SDK — `@wow-two-beta/fe` or `WoW2.Sdk.Beta.Be`.
- must extract it even when it carries little logic, and even when one app uses it today.
- must treat a generic atom — the lowest-level input or control — as SDK, never app-local.
- must build a missing generic primitive in the SDK first, mirroring its nearest sibling, then consume it -- in a
  `Prototype` scope it is built in the product instead and its extraction recorded ->
  [confirmed first](../agentic-workflow/agentic-workflow.md#confirmed-first).
- must schedule a larger extraction through the [dev cycle](dev-cycle.md); an engine-wrapping module follows
  [swappable modules](swappable-modules.md).

---

## Keep

- must keep a piece carrying app-bound logic in the app.
- may keep it as its own component for encapsulation and readability, not only to avoid duplication.
- must keep a composed, data-driven bar -- a filter bar of search, pills, dropdowns, chips and a clear button -- in the
  product that owns its facets: every product builds different filters, so the SDK ships the input primitives (toggle
  group, dropdown, popover, search, tooltip) and no bar; it works like Tailwind, products compose (developer,
  2026-11-22; the fe sdk's `FacetBar` was removed).
- may keep a filter's state in a domain kit as a headless hook (`useEventsFilters`), never the bar that shows it.

---

## Remove

- must remove an app-local piece whose only reason is DRY, a prop extension or a restyle over an SDK primitive.
- must extract the extension into the SDK when it is generic, then use the SDK version.
- must delete the wrapper and use the SDK primitive directly when the SDK already covers it.
- may repeat an SDK-primitive composition across call sites; never wrap it in an app-local component for DRY.
- must re-decide a primitive built in the app before the call was clear; a working app-local primitive is not a
  resting state.

---

## Examples

| Piece | Verdict | Because |
|---|---|---|
| `Field` — label and control, almost no logic | extract | a generic primitive |
| `DateTimeField` — Temporal and accessibility logic | extract | generic, though one app uses it |
| `ContentView` — the app's content panel | keep | app-bound logic |
| `SelectField` — app-local, wraps the SDK select | remove | extract a generic extension, else delete it |
| `FacetBar` — SDK bar of pills, dropdown, popover and chips | remove from the SDK | each product's filters differ; products compose the primitives |
| ECA's category tree, map and retirement dictionaries | extract to the kernel's `Foundation/Enums` | binding two enums is enum metadata, not content access, though only ECA uses it |
