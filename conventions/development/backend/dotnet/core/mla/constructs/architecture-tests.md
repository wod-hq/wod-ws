# Architecture tests

*Last updated: 2026-12-06*

> Tests that fail the build when code breaks a structural convention — a layer reference or a construct's name.
> Purpose — a rule nothing checks drifts: SCFD carried eight misnamed entities, seven of them `*Row`, past [entity](data/entity.md) unnoticed.
> Use case — adding a repo, a layer, or a construct convention that fixes a name or a dependency.

## Required

- must give every backend repo — service, SDK, domain library — an architecture test tier.
- must run that tier in the repo's required CI test set; a failure blocks the merge and the release.
- must keep the tier free of I/O: it reads assemblies and EF models, never a database, network or container.
- must give a structural rule a test whenever types can show it — a reference, a suffix, an interface.

---

## Layout

- must name the tier `{Product}.Tests.Architecture` in a service
  ([service testing](../../../shapes/service/architecture/clean/testing.md#layout)) and
  `Architecture.Tests` in an SDK repo.
- must give each package family its own tier, `{Domain}.{Family}.Tests.Architecture`, in the family's `Tests/` folder;
  the domain-root packages keep `{Domain}.Tests.Architecture`.
- must take a shared rule from the SDK kit (`WoW.Two.Sdk.Beta.Be.Testing.Architecture`,
  `WoW.Two.Sdk.Beta.Be.Testing.Data.Architecture`); never copy one.
- must adopt a kit rule by subclassing its test base and naming the assemblies or
  the context — one small class per rule.
- must write a repo-only rule, such as its own layer graph, in the tier with NetArchTest, beside the kit rules.
- must name tests by
  [method naming](../../../shapes/service/architecture/clean/testing.md#method-naming) —
  `Entities_ShouldEndWithEntity` — and fail listing every offending type.
- may exempt a type only inside the test, by name, with its reason beside it;
  never through a silent filter.

---

## Kinds

| Kind | Checks | Rule source |
|---|---|---|
| dependency | a layer or package references only what its row allows | the repo's structure doc, [domain structure](../../../../../repo/structure/domain-structure.md) |
| naming | a construct carries its convention's suffix | the construct's own doc |

---

## Naming tests

- must give each construct whose doc fixes its name a naming test in the SDK kit, linked from that doc's name rule.
- must find the construct by what it is — the interface it implements, or the EF model that maps it — never by folder.

| Construct | Rule | Kit test base | Checks |
|---|---|---|---|
| entity | [`*Entity`, singular](data/entity.md#type-name) | `EntityNamingTestBase` | every non-abstract `IEntity` type in the named assemblies |
| mapped entity | same rule | `MappedEntityNamingTestBase` | every non-owned entity type in the named `DbContext`'s model |
