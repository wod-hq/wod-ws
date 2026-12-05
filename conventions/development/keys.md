# Keys

*Last updated: 2026-12-05*

> Stored identifiers that code declares -- a publisher, source, policy or filter key: one format in code, data and
> storage, in every repo.

## Format

- must write a key in lowercase snake_case, `^[a-z0-9]+(_[a-z0-9]+)*$` -- `olx_uz`, `web_direct`; never `olx-uz`,
  `OlxUz` or `olx.uz` (developer, 2026-12-05)
- must keep that one form wherever the key travels -- the declaring constant, JSON, config, the API, the stored column;
  never convert a key on read
- must not put `/` in a key; a path of keys is the owning repo's own rule
- must give a key column a `CHECK` on the pattern above
- why: stored values are snake_case ([postgres naming](backend/dotnet/core/mla/domains/persistence/database/postgres/postgres.md#naming), M64), so a key reads like every
  other stored value in SQL, lint and review

## Changing a key

- must rename a key at its source and migrate the stored copies in the same change -- data, stored selectors and
  references; breaking it is allowed while products have no external users → [breaking changes](breaking-changes.md)
