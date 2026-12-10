# Contract first

*Last updated: 2026-12-10*

> Every piece a library hands a consumer, or takes from one, goes through a contract,
> so a consumer can replace it without changing the library.

---

## Contracts

- must give every public service, repository, broker, registry, validator and model a contract -- an interface in the
  package's `Abstractions`
- must type every constructor dependency, parameter and return value of a public member as a contract, never as a
  library class
- must accept a consumer's own implementation of a model contract wherever the library takes that model -- a
  repository stores what the contract exposes
- must keep a contract to the members every implementation needs; extra members live on the consumer's own type
- may ship a default record or class for each contract; the library never downcasts to it

---

## Replacement

- must register each default implementation against its contract, so a consumer's own registration replaces it
- must let a consumer swap any default through DI or an `Options` hook alone -- never a library edit or a fork
- must ship a conformance suite per behaviour contract that a consumer's implementation can run
  → [swappable modules](swappable-modules.md) § Conformance

---

## Rollout

- must apply this from the top layer down -- real-world entity packages first, then aggregates, registries and the
  products over them -- as each one is worked on
- must not retrofit untouched code in a sweep

---

## Open

- [unit of work](backend/dotnet/core/mla/constructs/patterns/unit-of-work.md) forbids an `IUnitOfWork` wrapper; decide
  whether the `DbContext` stays the exception
