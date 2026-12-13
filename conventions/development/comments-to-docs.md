# Comments to docs

*Last updated: 2026-12-13*

> A code comment carries only the essential line a reader needs at the declaration; anything longer lives in the repo's
> docs (developer, 2026-12-10: "our comments must look essential").
> Purpose — a long comment buries the one fact the reader came for, and rots apart from the design it explains.
> Use case — writing or reviewing any comment in any repo, backend XML docs, frontend JSDoc and inline `//` alike.

---

## Use

- key: `comments-to-docs` -- name it in any wow-two chat to apply this doc to the open code
- overrides every longer budget in the per-language documentation rules: backend
  [remarks](backend/dotnet/core/lla/notation/documentation/remarks.md) and frontend
  [documentation](frontend/core/lla/notation/documentation/documentation.md) multi-line exceptions

---

## Budget [REQUIRED]

- must fit each doc tag on one line, tags included, within 120 characters -- `<summary>`, `<param>`, `<typeparam>`,
  `<returns>`, `<exception>`, `<remarks>`; JSDoc's `/** … */`, `@param`, `@returns`
- must carry at most one `<remarks>` line on a type or member -- one directive, one spec reference or one consumer
  trap; never a bullet list
- must keep an inline `//` to one line, beside the code it explains
- must say what a type is or what a member does, never how it does it
- must not say where or by whom a type is used, declared or checked -- a usage list rots as callers move, and the IDE
  finds usages (developer, 2026-12-13)
- may give one short example in `<c>`, only when the type does not show the value's shape -- `<c>olx_uz_website</c>`
- must not wrap a line to fit -- cut it, or move the rest to the doc

```csharp
// ❌ the mechanism, the normalization and two examples, in the param
/// <param name="pathOrUrl">A path such as <c>/nedvizhimost/kvartiry/prodazha/tashkent/</c>, or an absolute URL on the
/// source's host; the query, the fragment, a trailing <c>/</c> and a leading <c>www.</c> on the host do not matter.</param>
// ✅ what the argument is; the matching rules live in the topic's doc
/// <param name="pathOrUrl">A path or an absolute URL on the source's host.</param>
```

---

## What moves [REQUIRED]

- how a mechanism works -- lookups, ordering, fallbacks, caching, matching and normalization rules
- why it is built this way -- design choices, rejected options, history
- catalogues -- rule lists, accepted shapes, edge cases, what each validator rule checks
- flows across types -- who calls whom, in what order
- examples beyond one short value

- must move a true fact, never drop it -- drop only what the code, the signature or the doc already says
- must extend the owning doc before creating one -- one fact, one place

---

## Where it goes

| Content | Home |
|---|---|
| one topic's mechanics -- a vector, a lane, a source | the topic's doc, `engineering/development/{topic}.md`, or the folder's lead doc `{folder}.md` |
| design across packages -- seams, layers, flows | `engineering/architecture/` -- `architecture.md`, `contract.md`, `composition.md`, `flows/` |
| a library's rules its consumers check against | the package `README.md` (`PackageReadmeFile`) -> [documentation](backend/dotnet/core/lla/notation/documentation/documentation.md#where-a-fact-belongs-required) |
| why one line of code looks this way | the one-line `//` beside it; longer -> the topic's doc |

- may give a type whose design moved one `<remarks>` line naming the doc -- `Described in
  <c>engineering/development/source-categories.md</c>.`; never a pointer per member
