# Architecture

*Last updated: 2026-12-11*

> Source and dependency boundaries inside a reusable .NET SDK.

## Contracts

- must create a package's contracts as soon as its pieces and their names are confirmed, before any implementation
- must give a new contract only the members its confirmed relations already define -- an empty contract is valid
- must add a member once it is confirmed, never ahead of it → [contract first](../../../../../contract-first.md)

---

## Packages

- must keep the concrete package list and source layout in the SDK repository's architecture docs.
- must not impose a service's Application/Infrastructure/Persistence project split on an SDK package.
- must group reusable code by capability and its owning source domain.
- must isolate test harness dependencies from runtime packages.
- must keep web-free contract packages free of an ASP.NET Core framework dependency.
- must compile each owned type in one project; use project references instead of duplicate source globs.
- must match exclusion paths to on-disk casing so Linux and local builds compile the same source set.
- must keep published package IDs distinct from assembly/namespace names when package metadata declares that split.

---

## Dependencies

Repositories depend on each other through contracts, in any direction a capability needs: ORE reads platforms,
validators return translated messages, and translations are validated (developer, 2026-12-11). The web is harder to
build and easy to use.

- must keep one capability per repository -- ORE executes requests and reads platforms but validates nothing;
  validation and translations are repositories of their own; a capability another repository needs is read through
  its contracts, never copied in
- may let a repository read another repository's contracts in either direction -- no fixed layer order between
  repositories
- must reference another repository's `Abstractions`, never its implementation package
- must keep the package graph acyclic -- two contract packages reference each other one way at most; a mutual need
  splits across contracts and implementations: `Validation` reads `Translations.Abstractions`, `Translations` reads
  `Validation.Abstractions`
- must put what joins two vectors in a package of its own, so neither vector's base package references the other --
  `Platforms.Abstractions` holds no read method, and the package that says how each platform is read references both
- must place that joining package in the repository whose capability it adds -- ORE ships how each platform is read

---

## Composition

- must expose explicit registration contracts rather than self-register on import.
- must preserve caller opt-in boundaries when adding capabilities.
- must keep the package's supported dependency surface documented beside its source.
- must offer a registration beside the model (a registry or spec) when a seam reads per-type knowledge, and keep
  the attribute form as the zero-setup default; ship both, never fold one into the other.

Concrete ownership: [package layout](../../../../../../../workbench/wow-two-sdk-beta/wow-two-sdk-beta.be/engineering/architecture/package-layout.md) and [package registry](../../../../../../../workbench/wow-two-sdk-beta/wow-two-sdk-beta.be/engineering/architecture/package-registry.md).
