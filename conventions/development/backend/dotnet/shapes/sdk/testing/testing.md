# Testing

*Last updated: 2026-12-14*

> Behavior, registration and package-consumption checks for the SDK.

## Behavior

- must run the affected capability's tests for each sweep change.
- must run the SDK's full required test set before publishing a family release.
- must run the [architecture tests](../../../core/mla/constructs/architecture-tests.md) in the required test set.
- must use real provider tests where correctness depends on provider behavior.
- must report unavailable container-backed checks as unverified, not passing.
- must keep tests for public registration seams, including configured and default paths.
- must check that replacement APIs preserve their documented failure and cancellation behavior.
- must verify the package's intended public API from a consumer context, not only within the defining assembly.
- must test a component once, in the package that owns it; a consumer tests only what it adds (developer, 2026-12-14).
- test-body comments follow the shared [optional-comment convention](../../service/architecture/clean/testing.md#body-documentation).

---

## Artifacts

- must pack the declared release projects in Release configuration.
- must inspect each package's ID, version, framework dependencies and own-family dependency versions.
- must verify expected runtime assets, XML docs and symbols when the project declares them.
- must verify a CLI package's tool metadata and entry point when it ships as a dotnet tool.
- must smoke-test installing or referencing the packed artifact for changed packaging surfaces.
- must confirm runtime packages exclude test-only dependencies and duplicate source assemblies.
