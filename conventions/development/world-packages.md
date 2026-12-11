# World packages

*Last updated: 2026-12-11*

> The real-world entities every product shares -- countries, parties, platforms, accounts, posts -- shipped as
> contracts plus data, so each consumer picks how it holds the data and none carries another's entities.
> Use case -- a product that names a country, an organization or a platform: SCFD's publishers and sources today.

---

## Forms of a model

| Form | Package | Is |
|---|---|---|
| contract `I{Name}` | `Abstractions` | what every form implements → [contract first](contract-first.md) |
| spec `{Name}Spec` | `Abstractions` | the immutable declaration: the data we ship, held in memory or inserted |
| entity `{Name}Entity` | `Aggregates` | the stored form, with its repository and validator |

- must implement one contract by every form of a model
- must return the contract from `Client`, never the entity

---

## Serving

A consumer holds world data one of three ways (developer, 2026-12-11):

| Way | Packages | Consumer gets |
|---|---|---|
| in memory | `Abstractions` | the declared specs in an in-memory registry -- no store, no call to our API |
| own store | `Abstractions` + `Aggregates` | the specs inserted into its own database -- no dependency on our API |
| our API | `Abstractions` + `Client` | the full data from the world service, cached and served locally |

- must ship one registry contract per model that all three ways implement, so a consumer switches by DI alone
- must keep `Abstractions` free of storage and HTTP, so an in-memory consumer carries no entity and no client
- must never make a consumer carry our entities -- `Aggregates` is opt-in →
  [domain structure](repo/structure/domain-structure.md) § Layers
- may ship specs with the part of a model a consumer needs offline; the world service serves the whole model

---

## Neighbours

- [contract first](contract-first.md) -- every model and registry behind a contract
- [capability forms](capability-forms.md) -- library, self-hosted and provided service forms
- [domain structure](repo/structure/domain-structure.md) § Layers -- the contract, aggregates and client packages
- [SDK architecture](backend/dotnet/shapes/sdk/architecture/architecture.md) § Dependencies -- references between repositories
