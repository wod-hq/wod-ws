# Product stages

*Last updated: 2026-12-09*

> The stage a product is in, set by how much of its code is reviewed and who relies on it.
> Use case — before a change breaks a product's contracts or data, read its stage instead of asking.

## Stages

| Stage | Defined by | Data | Contracts |
|---|---|---|---|
| `Prototype` | some of its code is not yet reviewed and confirmed once | disposable: dropped and reset at any time | break freely; rewrites expected |
| `Internal` | every module reviewed; only our own products and the developer rely on it | disposable: dropped and reset at any time | break freely; our consumers move in the same pass |
| `Pilot` | its first external users rely on it | kept: migrations preserve it | a break ships with a cut-over |
| `Stable` | its users rely on it, and it is confirmed reliable | kept, with backups and rollback | versioned; deprecated before removal |

- must keep a product in `Prototype` until every module has been reviewed and confirmed at least once; deploys and
  consumers never move it out (developer, 2026-12-08).
  - A module confirmed once is not reworked without a review, so a full rewrite is affordable only in `Prototype`.
- must apply a confirmed change at its source at once in `Prototype`, even while the build breaks, and have agents
  update its callers in a recorded order -- `confirmed-first`, the developer's reminder `-confirmed-first` ->
  [agentic workflow](../agentic-workflow/agentic-workflow.md#confirmed-first) (developer, 2026-12-09).
  - Confirmed code then shows its final shape, so the developer reviews the next component without tracking the
    pending adds, renames and removals.
- must place a reviewed product by who relies on it, never by its age, version or deploy state.
- must record each product's stage as `stage` on its [catalog](repo/catalog/catalog.md) entry; the session-start
  hook prints it beside the git flags (developer, 2026-12-08).
- must move a product to a later stage only on the developer's word, recorded with its date in the product's
  decisions (developer, 2026-12-08).
- must not name a stage `Alpha` or `Beta`; the `wow-two-sdk-beta` org already uses the word.
