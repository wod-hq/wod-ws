# Architecture

*Last updated: 2026-12-09*

> Arrangement selection and solution organization for backend services.

## Arrangements

- must use [Clean Architecture](clean/clean.md) for every deployable product API and service, including internal services and deployable hosts in SDK domain repositories.
- must keep transport, application use cases, domain contracts and implementation dependencies on their [Clean Architecture boundaries](clean/clean.md#dependency-direction).
- must use the [domain-repository project mapping](../../../../../repo/structure/domain-structure.md#backend) when versioned SDK packages supply service layers.
- must not treat the [onion](onion/onion.md), [hexagonal](hexagonal/hexagonal.md) or
  [vertical-slice](vertical-slice/vertical-slice.md) shells as established alternatives.
- must give each arrangement its own folder and declare its dependency direction and project mapping there.
- must leave arrangement-specific component placement to that arrangement.

---

## Solution organization

- must apply the [repo solution layout](../../../../../repo/structure/repo-structure.md).
- must group projects in PascalCase virtual solution folders.
- must distinguish virtual solution folders from physical source directories.
- must follow the [namespace convention](../../../core/lla/notation/style/style.md#namespaces) for project renames and source file moves.
- must include every project intended for solution builds or test discovery in the solution.
- may declare an empty virtual folder for a planned extraction.

| Folder | Projects |
|---|---|
| `Packages/` | packable projects of a domain repo |
| `Services/` | hosts and their product layers |
| `Platform/` | SDK-bound extractables |
| `ToExtract/` | projects bound for a repo that does not exist yet, one folder per target repo |
| `Libraries/` | product shared libraries outside service code |
| `Tools/` | CLIs and developer utilities |
| `Tests/` | test projects |

- must allow `Services` to reference `Platform`, never the reverse.
- must keep `Platform` independent of product types; BCL, SDK and its declared package dependencies are allowed.
- must keep an SDK extraction a move and namespace adjustment; use [extraction](../../../../../sdk-extraction.md).

### Nesting

- must nest a folder per family under `Packages/` and a folder per host under `Services/` once a repo has two or more
  families or hosts ([families](../../../../../repo/structure/domain-structure.md#families)).
- must name a family folder by its family segment (`Packages/Sources` for `Scfd.Sources.*`) and the domain-root
  packages' folder by the domain (`Packages/Scfd`).
- must name a host folder by the host: `Services/Scfd` for `Scfd.Api` and its Clean layers, `Services/RealEstate` for
  `Scfd.RealEstate.Api`.
- must put each folder's test projects in its own `Tests/` sub-folder (`Packages/Sources/Tests/`), never mixed with the
  projects and never in one repo-wide `Tests/`.
- must place a test project with what it verifies: contract, conformance and architecture tiers with their family's
  packages, and E2E with the host it boots.
- must keep the physical `packages/`, `sources/`, `service/`, `tests/` directories; the folders are virtual.
- must keep the flat `Packages/`, `Services/`, `Tests/` folders from the table in a single-family, single-host repo.

```xml
<Folder Name="/Packages/Sources/">…</Folder>
<Folder Name="/Packages/Sources/Tests/">…</Folder>
<Folder Name="/Services/Scfd/Tests/">…</Folder>
```

### To extract

Code bound for a repo that does not exist yet sits in the solution as that repo will hold it, so extraction moves one
folder and renames nothing (developer, 2026-12-09: SCFD's social media packages).

- must nest it as `ToExtract/{Target}/Packages/` and `ToExtract/{Target}/Services/`, each with its own `Tests/`
  sub-folder, in PascalCase (`ToExtract/SocialMedia/Packages/`).
- must keep the physical `to-extract/{target-slug}/` directory beside `packages/`, mirroring the target's `packages/`,
  `service/` and `tests/` (`scfd.backend-services/to-extract/social-media/packages/Abstractions/`).
- must allow the host's projects to reference `ToExtract/`, never the reverse.
- must name, pack and publish it per [domain structure § To extract](../../../../../repo/structure/domain-structure.md#to-extract).

```xml
<Folder Name="/ToExtract/SocialMedia/Packages/">…</Folder>
<Folder Name="/ToExtract/SocialMedia/Packages/Tests/">…</Folder>
```

---

## Solution encoding

- must encode virtual folders and project paths in the repository's `.slnx` solution.
- must place a project beneath the intended `<Folder>` element.
- must not apply classic `.sln` GUID nesting instructions to `.slnx` files.

```xml
<Folder Name="/Platform/">
  <Project Path="Brand.Platform.Core/Brand.Platform.Core.csproj" />
</Folder>
```

---

## Where a folder is created

- must read folder names from their core construct/component owner.
- must read Clean project placement from [Clean placement](clean/clean.md#placement).
- must read intra-project domain grouping from [domain structuring](clean/domain-structuring.md).
