# Domain structure

*Last updated: 2026-12-11*

> Shape of a domain repo — one SDK domain's be packages, fe package, service and image in one repo: when a domain
> earns one, naming, layout, layers, docs and releases.
> Use case — splitting a domain out of core, scaffolding its repo (Identity, File Storage), or placing a package in it.

Evidence and the options weighed → [SDK breakdown](../../../../ideas/identity-analysis-2026-10/t5-sdk-breakdown.md) ·
[library architecture](https://github.com/wow-two-sdk-beta/wow-two-sdk-beta.identity/blob/main/engineering/research/identity-analysis-2026-10/t7-library-architecture.md) ·
[library template](../../../../ideas/identity-analysis-2026-10/t8-library-template.md).

---

## Scope

- must give a domain its own repo when it falls under [capability forms](../../capability-forms.md#scope) and has a
  broker contract to version.
- must split it from core only once core's own code reads nothing of it but [kernel](#kernel) seams.
- must keep a stateless library with heavy dependencies and no contract — media, codes — in the core repo as a
  companion package.
- must move a companion package into a domain repo once that domain owns the state its calls produce — AI providers
  live in `wow-two-sdk-beta.ai` beside the prompt registry, inference log and evals (developer, 2026-11-13).
- must treat a domain repo as an archetype of its own, whatever its org; [SDK structure](sdk-structure.md) governs
  package-only repos.
- must follow [repo structure](repo-structure.md) wherever this doc states no delta.

---

## Naming

| Part | Pattern | Identity |
|---|---|---|
| repo | `{org}.{slug}` | `{org}.identity` |
| code dirs | `{slug}.backend-services/` · `{slug}.frontend-services/` | `identity.backend-services/` |
| NuGet package | `WoW2.Sdk.Beta.Be.{Domain}.{Layer}` | `WoW2.Sdk.Beta.Be.Identity.Abstractions` |
| namespace root | `WoW.Two.Sdk.Beta.Be.{Domain}` | `WoW.Two.Sdk.Beta.Be.Identity` |
| npm package | `@wow-two-beta/fe-{slug}` | `@wow-two-beta/fe-identity` |

- must name the repo per [ecosystem naming](repo-structure.md#ecosystem-naming); its org is `wow-two-sdk-beta`, which also owns the image.
- must derive `{slug}` per [repo structure](repo-structure.md#slug), and `{Domain}` as its PascalCase brand —
  `file-storage` → `FileStorage`.
- must name each NuGet package `WoW2.Sdk.Beta.Be.{Domain}.{Layer}`, with `{Layer}` from [Layers](#layers).
- must name the packages of a split family per [Families](#families).
- must root every package's namespaces at `WoW.Two.Sdk.Beta.Be.{Domain}`.
- must keep the namespace of code moved out of core, so consumers change no `using`.
- must publish one npm package per repo, named `@wow-two-beta/fe-{slug}`.

---

## Layout

```
{org}.{slug}/
├── README.md · CLAUDE.md · LICENSE            root only
├── .github/workflows/
│   ├── publish-docker-image.yml               the image, through the shared delivery workflow
│   ├── publish-packages.yml                   NuGet and npm, versions from tags
│   ├── core-latest.yml                        compat job against the newest core
│   ├── conformance.yml                        the contract suite against the released image
│   └── codeql.yml
├── product/                                   spec, state, features, flows, brand
└── engineering/
    ├── architecture/                          architecture.md · contract.md · package-registry.md · decisions/
    ├── scripts/                               release helpers publish-packages.yml calls
    ├── deployment/                            deploy.yml · Dockerfile · docker-compose.yml
    └── codebase/
        ├── {slug}.backend-services/
        │   ├── {Domain}.BackendServices.slnx · Directory.Build.props · Directory.Packages.props
        │   ├── packages/{Layer}/              one packable project per package
        │   ├── service/{Domain}.Api/          the deployable host and composition root
        │   ├── service/{Domain}.Application/  host-owned messages and ports, when present
        │   ├── service/{Domain}.Infrastructure/ host-owned handlers and integrations, when present
        │   ├── service/{Domain}.Persistence/  host-owned row access, when present
        │   └── tests/{Domain}.Tests.{Tier}/
        └── {slug}.frontend-services/
            ├── packages/fe-{slug}/            the npm package
            └── apps/web/                      hosted pages and the admin console
```

- must keep the [repo structure](repo-structure.md#layout) shell; the tree marks what a domain repo adds inside it.
- must list every artifact — NuGet ids, the npm package, the image — with its install line in the root `README.md`.
- must keep one `LICENSE` at the root; the packages' license metadata and the fe package's copy match it.

---

## Docs

- must keep a domain's spec, research and planning in its repo from the day the repo exists.
- must write the spec as `product/product.md`; a feature group grows into `product/features/{feature}.md`.
- must keep the domain's state and decision log in `product/context.md`.
- must document the contract in `engineering/architecture/contract.md`.
- must list the domain's packages, their layers and consumers in `engineering/architecture/package-registry.md`.
- must file an analysis batch, its decision queue included, in `engineering/research/{slug}-analysis-{yyyy-mm}/`.
- must plan in `engineering/planning/` per the [version track](../../../planning/version-track/version-track.md).
- must keep in the hub only the `catalog.yml` entry, the `docs/platform-apps.md` row and cross-capability decisions in
  `docs/platform-decisions.md`.
- must link the repo's `product/product.md` from the platform-apps row.
- must not copy spec text into the hub.
- must start a spec as the hub's `ideas/{slug}-service-spec.md` while no repo exists.
- must move the spec and its analysis batch into the repo in the repo's first docs commit.
- must delete the hub copies in the same pass and update every inbound link.
- must move a domain's research out of a core repo into the domain repo; core's package registry keeps a pointer row.
- must cite a hub document from the repo as `wow-two-ws/…` path text, never as a relative link.

---

## Backend

- must place each packable project in `packages/{Layer}/`, its package `README.md` beside the csproj.
- must place the deployable host in `service/{Domain}.Api/`.
- must apply [Clean Architecture](../../backend/dotnet/shapes/service/architecture/clean/clean.md) to the deployable API.
- must place host-owned domain types in `service/{Domain}.Domain/` and shared capability domain types in `packages/Domain/`.
- must give host-owned use cases separate Application and Infrastructure projects. Put typed messages and ports in Application and their handlers and implementations in Infrastructure.
- must keep reusable capability contracts and persistence in their owning SDK packages. The host composes those packages at startup.
- must place any host-owned row access in a Persistence project that implements application ports.
- must build the service from the repo's own packages by `ProjectReference`, never by a published version.
- must make `packages/*` packable and `service/`, `tests/` not packable, by path in `Directory.Build.props`.
- must group the solution per
  [solution organization](../../backend/dotnet/shapes/service/architecture/architecture.md#solution-organization):
  `Packages/`, `Services/`, `Tools/`, each family and each host in a folder of its own once the repo has two or more
  of them.
- must name test suites per [service testing](../../backend/dotnet/shapes/service/architecture/clean/testing.md#layout);
  the capability's conformance suite is `{Domain}.Tests.Conformance`.

---

## Frontend

- must place the npm package in `packages/fe-{slug}/`.
- must build the hosted pages and the admin console as one app, `apps/web/`.
- must shape the package per [SDK structure](sdk-structure.md#tests) § Tests and § Publish.
- must set the package's `repository.directory` to its path from the repo root.
- must let `apps/web` take the package by `workspace:*`, through its `exports` only.
- must not import `apps/` from the package.
- must keep session and transport strategies (`auth`) in the fe sdk; the package holds the domain's contract
  models, components and widgets, and can forward a flow to the hosted pages instead of embedding it.
- must ship management screens in the package's `./admin` export; `apps/web` composes them into the console,
  and a central console or a product's own admin page imports the same export.
- must serve `apps/web` from `service/{Domain}.Api` per
  [single-host serving](../../../deployment/hosting/single-host-serving.md).

---

## Layers

| Layer | Package | Holds | References |
|---|---|---|---|
| kernel | `WoW2.Sdk.Beta.Be.Abstractions` | value types contracts share; seams core reads | BCL only |
| core | `WoW2.Sdk.Beta.Be` | infrastructure — web, data, mediator, http | kernel |
| domain | `…{Domain}.Domain` | shared domain entities, value objects and business enums | BCL, kernel |
| contract | `…{Domain}.Abstractions` | brokers, models, `IEvent` records, constants, errors | domain, kernel |
| aggregates | `…{Domain}.Aggregates`, optional | entities with their repositories and validators, engine-free | contract, kernel, `…Be.Data.Abstractions` |
| edge | `…{Domain}.{Edge}`, optional | the store-less part products use alone | contract, core |
| forms | `…{Domain}.Module` · `…{Domain}.Client` | Form 1 module · Forms 2/3 HTTP client | edge, contract, core |
| extension | `…{Domain}.{Extension}`, optional | heavy adapters; a protocol host | forms, core |
| test kit | `…{Domain}.Testing` | fakes over the contract, personas, conformance base | contract, `…Be.Testing` |
| service | not packed | host, admin, hosted pages | any package above |

- must keep each package to the references its row names.
- must implement a `Module`'s brokers over the domain's repositories, one per aggregate root of the `Domain` package's
  entities — a broker composes repositories and never holds a query
  ([repository](../../backend/dotnet/core/mla/constructs/constructs.md#repository)).
- must not reference a domain package from the kernel or core.
- must declare the [capability contract](../../capability-forms.md#contract) in `{Domain}.Abstractions`.
- must keep the contract free of a `FrameworkReference` and of third-party packages.
- must keep options binding, DI registration and I/O out of the contract.
- must add the `Microsoft.AspNetCore.App` framework reference to every package that references core
  ([framework references](../../backend/dotnet/shapes/service/platform/build/central-package-management.md)).
- must add an edge only when products use part of the domain without its store.
- must add an extension only to isolate heavy dependencies or a server role.
- must reference another domain's contract from a package, never its implementation.
- must keep the package graph between domain repos acyclic; two domains may read each other's contracts →
  [SDK architecture](../../backend/dotnet/shapes/sdk/architecture/architecture.md) § Dependencies.
- must declare a port in the domain's own contract when it needs a capability of a domain that references it; the
  host binds the port.
- must limit a product's Domain and Application dependencies on another capability to its contract and shared domain types.
  The composition root picks `Module` or `Client`.
- may hold the entities in `{Domain}.Aggregates` instead of `{Domain}.Domain` when consumers split three ways
  (developer, 2026-12-06):
  - a consumer that only declares or reads takes the contract's specs and stores nothing;
  - a consumer that stores takes `Aggregates` — the entity with its repository and validator;
  - a consumer of the running service takes `Client`, whose read types are its own, never the entity.
- must point `Aggregates` at the contract, never the reverse, so a spec-only consumer pulls no entity, repository or
  validator; its repositories compose core's `IRepository<T>`, and the host binds the engine.

### Role names

The last segment of a package id names its role. Counts are last segments among the 10,000 most-downloaded NuGet
packages (2026-12-06, 15 search queries, so biased toward those words).

| Role | Use for | NuGet |
|---|---|---|
| `Abstractions` | the contract: brokers, specs, models, constants | 449 |
| `Domain` | entities, value objects, business enums | 93 |
| `Aggregates` | entities with their repositories and validators | 0 — w2's own pick, no closer name exists |
| `Client` | the HTTP client a running service's consumers take | 77 |
| `Testing` | fakes and conformance suites | 22 |
| `Hosting` | shared startup and HTTP mirror for hosts | 30 |
| `EntityFrameworkCore` · `AspNetCore` · `{Provider}` | an engine or host adapter, as an extension | 62 · 178 · — |

- must not name a role `Core` (the SDK's core layer), `Common` or `Shared` (they hold anything), `Interfaces` or
  `Contracts` (the older names of `Abstractions`), or `Models` (clashes with the `*Model` construct).

---

## Families

- a family is the packages of one capability, with their own [layers](#layers).
- must start a domain repo with one family at the domain root, and split its engine by capability, one family at a
  time (SCFD: `Scfd.Sources` first, then collection, posts…).
- must name a family's packages `WoW2.Sdk.Beta.Be.{Domain}.{Family}.{Layer}`, namespace root
  `WoW.Two.Sdk.Beta.Be.{Domain}.{Family}`; the packages not yet split stay `{Domain}.{Layer}`.
- must use one name form per domain, the initialism or the full word, in packages, namespaces, projects, test projects
  and solution folders; never mix them — `Sources` beside `Scfd` is the mix, `Scfd.Sources` the family
  (developer, 2026-12-06).
- must keep families in one dependency direction: a family references only the families before it.
- must record that order and each family's layer rules in the repo's `engineering/development/` doc, and enforce them
  with the repo's MSBuild guard and the family's architecture tier
  ([architecture tests](../../backend/dotnet/core/mla/constructs/architecture-tests.md)).
- must name a family's test projects `{Domain}.{Family}.Tests.{Tier}`, such as `Scfd.Sources.Tests.Unit`.
- may move a family to its own repo by moving its folder; its name already carries the domain.

---

## To extract

Packages bound for a repo that does not exist yet live in the host's backend solution, shaped as that repo will be,
so extraction moves one folder and renames nothing (developer, 2026-12-09: SCFD's social media pieces go to their own
repo, and SCFD keeps using them).

- must place and group them per [solution organization § To extract](../../backend/dotnet/shapes/service/architecture/architecture.md#to-extract)
  -- `to-extract/{target-slug}/` on disk, `ToExtract/{Target}/` in the solution.
- must name them for the target repo from the first commit -- `WoW2.Sdk.Beta.Be.{Target}.{Layer}`, namespace root
  `WoW.Two.Sdk.Beta.Be.{Target}` -- never the host's domain.
- must keep them free of the host: they reference the SDK and their own target's packages only, and the host
  references them.
- must pack and publish them with the host's family until the target repo exists; the target repo's first release
  starts above the host's last one.
- may start a target as bare constants and refine it at extraction (developer, 2026-12-09: Telegram and Instagram
  hosts open `SocialMedia.Abstractions`).

---

## Kernel

- must place a seam core and a domain share in the kernel `WoW2.Sdk.Beta.Be.Abstractions`, in the core repo.
- must admit a type only when it is BCL-only and core's own code reads it or the contracts of two repos use it.
- must move a seam core's code reads into the kernel as an interface; its implementation leaves with the domain.
- must keep a moved type's namespace and forward it from core with `TypeForwardedTo`.
- must release the kernel with core, on core's version line.

---

## Core

- must pin core by its published version: `BackendSdkVersion` in `Directory.Packages.props`, an exact
  `@wow-two-beta/fe` in the frontend workspace.
- must peer `@wow-two-beta/fe` from `fe-{slug}` at `>=0.0.n <0.1.0`, with `n` the pinned version.
- must change core first when a domain needs it: release core, re-pin the domain, then change the domain.
- must fix a domain repo from a product chat as the
  [SDK change loop](../../dev-cycle.md#sdk-change-loop--from-a-product-chat) fixes core; the product re-pins after.
- must pin a domain in a consumer through one `{Domain}SdkVersion` property beside `BackendSdkVersion`.
- must run `core-latest.yml` nightly and on dispatch: build and test the domain against the newest be sdk and fe sdk.
- must treat a red compat run as a break to fix in the domain, never as a release gate.

---

## Repository

- must create a domain repo public in its org, with the `create-library` skill (phase 1), never by hand.
- must turn off issues, wiki, projects and discussions.
- must set the workflow token to read-only by default; a workflow raises permissions per job.
- must protect `main` with the `main-guard` ruleset (`scripts/release/main-guard.json` in the hub): no deletion,
  no force push, no review rule.
- must take `origin` from `gh repo clone`; never `git remote add`.

---

## Releases

| Artifact | Line | Tag | Next version from | Workflow |
|---|---|---|---|---|
| NuGet family | `10.y.z-beta` | `be-v{version}` | the newest `be-v*` tag | `publish-packages.yml` |
| `fe-{slug}` | `0.0.z` | `fe-v{version}` | the newest `fe-v*` tag or npm, the higher | `publish-packages.yml` |
| image | `X.Y.Z` | `vX.Y.Z` | [versioning](../versioning/versioning.md) | `publish-docker-image.yml` |

- must release every package of one repo on one version line; each repo keeps its own line.
- must keep `x` on the framework line (`10` for .NET 10 NuGet, `0` for npm); `y` and `z` have no ceiling, so
  `10.0.99-beta` is followed by `10.0.100-beta`, and `y` moves only by the owner's decision. The core SDKs follow the
  same rule.
- must let the version track drive the image only; the package lines ignore it.
- must derive a package version from tags and pass it to the pack step; CI never commits a version.
- must not make a release commit in a domain repo;
  [SDK release sync](../../dev-cycle.md#sdk-release-sync--after-every-push) does not apply to it.
- must gate a package release on the package tests and the in-process conformance suite.
- must push the tag before publishing, so a failed publish burns its number.
- should unlist through the publish workflow rather than nuget.org's page, never with a stored key: a manual dispatch with `unlist` (a
  family version, or `<id>@<version>` pairs) releases nothing and unlists those versions with the trusted-publishing
  key; the nuget.org policy carries the unlist scope beside push. The core SDK's `publish.yml` takes the same input.
- must not create a GitHub Release for a `be-v` or `fe-v` tag.
- must publish packages only from `publish-packages.yml`, by registry trusted publishing; the repo stores no token.
- must keep each publish job disarmed until its registry trusts `publish-packages.yml`.
- must scaffold a domain repo from `wow-two-sdk-beta.domain-template` with `create-repo SHAPE=domain`.
- must create a domain repo and carry it to its first releases with the `create-library` skill:
  `scripts/release/library.py plan` probes each phase and prints the next commands; the agent runs each write alone.

