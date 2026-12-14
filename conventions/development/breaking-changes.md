# Breaking changes

*Last updated: 2026-12-14*

> When an infrastructure change may break the SDKs, domain repos, products, their data or their deployments.
> Use case — a redesign that improves structure, governance or safety and breaks its consumers on the way.

## Rule

- may make any infrastructure change in the SDKs, domain repos and products, breaking ones included, when it
  improves something for us.
- must name the improvement in the change's analysis or decision; a break with no gain stays out.
- must build the target design, never a workaround that only avoids the break.
- must not keep a compatibility shim, a dual path or a data-preserving migration only for users who do not exist.

---

## Scope

- applies to every product in the `Prototype` and `Internal` [stages](product-stages.md), read from its catalog
  `stage` (developer, 2026-12-08).
- must give a product with external users a data migration and a cut-over for each breaking change; its consumers
  in the SDKs stay free to break.
- must move a product to `Pilot` when its first external users arrive, so this scope can be read off the hub.

---

## Data

- may convert, reset or drop a product's data when the new design needs it.
- may move a product to a new schema, database or service without a zero-copy path.
- must copy data only when the copy is cheaper than recreating it.

---

## Process

- must update the consumers the developer named for the change in the same pass ([dev-cycle](dev-cycle.md)
  § Cycle 2).
- must move every other consumer in the same pass when the breaking repository is `Internal`, and record it as a
  layer task when it is `Prototype` -> [confirmed first](../agentic-workflow/agentic-workflow.md#confirmed-first).
- must state the break in the commit subject of the repository that breaks.
- must keep the lane rules of [agentic workflow](../agentic-workflow/agentic-workflow.md) while consumers move.

---

## Precedent

- Identity, 2026-10-26: products move to Identity's one schema and a database per instance; their own identity
  tables (Desk, Haven, ForeverPin, the pilots' SQLite) are converted or reset, with no takeover path.
