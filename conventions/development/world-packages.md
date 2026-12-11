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
| entity `{Name}Entity` | `Aggregates` | the stored form, with its repository and its required validator → [validation](backend/dotnet/core/mla/domains/validation/validation.md#placement) |

- must implement one contract by every form of a model
- must return the contract from `Client`, never the entity
- may declare a closed third-party set as reference data instead of specs -- the ISO 3166 countries are the enum
  `CountryType`, codes in its attributes → [reference data](backend/dotnet/core/mla/constructs/data/reference-data.md)

---

## References

- must reference another world entity by its key, never embed it -- the referenced entity grows in its own repository
  without touching the ones that point to it; a consumer resolves the key through that entity's registry
  (developer, 2026-12-11): `IOrganization.Country` is a `CountryType`, `IPlatform.OperatorKey` names an organization
- must leave an unknown value or link null, never a sentinel such as `"Unknown"` -- a sentinel passes validation and
  equals every other unknown (developer, 2026-12-11): an unpublished registration number, a brand whose organization
  is not known yet

---

## Data

Two kinds of world data travel (developer, 2026-12-11):

| Kind | Travels as | Consumer |
|---|---|---|
| spec data | specs or reference data, shipped in the packages | holds it in memory, or turns it into its own entities |
| entity data | entities, served only by our API | reads it through `Client`; never shipped in a package |

- must ship as spec data what a consumer needs offline -- small, declared, slow to change
- must keep as entity data what is large or changes on its own -- borders, population series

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

---

## Neighbours

- [contract first](contract-first.md) -- every model and registry behind a contract
- [capability forms](capability-forms.md) -- library, self-hosted and provided service forms
- [domain structure](repo/structure/domain-structure.md) § Layers -- the contract, aggregates and client packages
- [SDK architecture](backend/dotnet/shapes/sdk/architecture/architecture.md) § Dependencies -- references between repositories
