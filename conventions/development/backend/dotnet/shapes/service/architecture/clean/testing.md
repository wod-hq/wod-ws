# Testing

*Last updated: 2026-12-14*

> Service test tiers, host fixtures, HTTP contracts and CI execution.

## Tiers

- must put pure, deterministic, I/O-free logic in the Unit tier.
- must put repository/handler tests below HTTP in the Integration tier.
- must put complete HTTP request flows in the E2E tier using `WebApplicationFactory<Program>` or its SDK wrapper.
- must favor E2E coverage for services whose dependencies can run locally.
- must cover success, validation, invariants, authentication and ownership edges per feature.
- must verify unauthorized ownership reads do not reveal existence.
- must not infer frontend behavior from backend tests; retain frontend-specific verification.

---

## HTTP contracts

- must test a removed route with a previously authorized caller and a formerly valid request.
- must assert the expected missing-route response, including its status code.
- must test authorization on a supported operation with both allowed and denied callers.
- must verify that a denied write leaves the resource unchanged.

---

## Deferred work

- must test queue insertion and worker eligibility separately when their rules differ.
- must verify that blocked work produces no external calls.
- must verify that eligible work still runs alongside blocked work.
- must cover both all-blocked and mixed cases when several links determine eligibility.
- must check for lost or duplicate work after reactivation.

---

## Harness

- must use xUnit and the shared SDK harness appropriate to the tier.
- must use AwesomeAssertions for fluent assertions.
- must follow [test clocks](../../../../core/mla/components/time.md#tests) for time-dependent paths.
- must follow [test databases](../../../../core/mla/domains/persistence/testing/test-databases.md) for isolation.
- must file bus fixtures with messaging and auth helpers with identity.
- must keep product-specific host wiring and auth helpers in the product test project.
- must not copy generic SDK host factories or fixtures for a later extraction.
- must stub only genuinely external third-party services; use WireMock for HTTP stubs.
- must keep fakes, message sinks and test doubles in test projects; never ship a test mode, fake channel or sink in a
  service's runtime code (developer, 2026-11-01).
- must run dev and manual end-to-end flows against real accounts: wow2's dev mailboxes and bots (`wks-t-006`).
- must run in-process code generation, detectors and queues for real when exercising their integration.
- must wait for asynchronous work with bounded polling, not fixed sleeps.
- must run required container-backed checks locally and in CI before shipping.
- must apply [test build properties](../../platform/build/directory-build-props.md#test-runs).

---

## Host clocks

- must set a fixed starting instant before the host registers periodic timers.
- may call `host.Clock.SetUtcNow(start)` before either `CreateClient()` or first access to `host.Services`.
- must give scenarios with different starting instants separate host clocks.
- must limit later advances to the time the scenario exercises.
- must check for replayed periodic ticks before extending a hang timeout.

---

## CI execution

- may split independent suites into parallel jobs under the [CI workflow][ci].
- must compare the projects selected per changed path before and after a split, including duplicates.
- must include external test inputs such as deployment descriptors in isolated checkouts.
- may build once per job when several suites share dependencies.
- must use `--no-build` only with matching outputs on that runner for the revision, configuration and framework.
- must preserve failures when a job continues through several suites.
- must treat an aborted run as failed even if every reported test passed.
- must bound stalled VSTest runs with `--blame-hang-timeout` when collecting hang diagnostics.
- must preserve failed test names and sanitized diagnostics before the runner exits.

[ci]: ../../../../../../../deployment/descriptor/deploy-descriptor.md#ci-workflow

---

## Timing

- must separate runner setup, restore, build, test execution and publishing times.
- must measure the longest chain of dependent jobs when estimating CI latency.
- must account for total runner minutes when adding jobs.
- must compare the same test cases, skips and outcomes before and after a speed change.
- must hold runner resources and concurrency constant when comparing fixture strategies.
- must measure cold and warm caches separately when a job split changes cache keys.
- may use VSTest `--logger trx` to compare suite elapsed time and identify slow tests.
- must distinguish local timings from measured CI results.

---

## Layout

- must name product test projects `{Product}.Tests.{Type}`.
- must use `Unit`, `Integration`, `E2E` or `Architecture` for those tiers.
  See [architecture tests](../../../../core/mla/constructs/architecture-tests.md).
- may use a single subject noun for a specialized suite, such as `Migrations`.
- must not use the ambiguous bare `{Product}.Tests` name for a product suite.
- must drop the stock Visual Studio `*.e2e` ignore line once a repo has an E2E tier: on macOS it matches
  `{Product}.Tests.E2E/`, so the tier never stages (`git status --short --ignored tests` shows it).
- must group test projects in the virtual `Tests/` solution folder; in a repo with several families or hosts, that
  folder is the family's or host's sub-folder ([solution organization](../architecture.md#solution-organization)).
- must keep any physical test directory distinct from its virtual solution-folder name.
- must document prerequisites and suite coverage in the project's folder lead document.
- must apply the [repository document rule](../../../../../../repo/structure/repo-structure.md#documents).

---

## Method naming

- must name tests `{Unit}_Should{Expectation}_When{Condition}`.
- must use PascalCase within segments; underscores separate segments, not words.
- must name the tested action, expected behavior and scenario rather than implementation details.
- may omit `_When{Condition}` only for unconditional behavior.
- must name the HTTP status in an HTTP response test, such as `Create_ShouldReturn400_WhenInputIsInvalid`.
- must name the behavioral outcome in a below-HTTP test, such as `Lookup_ShouldReturnMissing_WhenKeyIsUnknown`.
- must not require an HTTP status in a repository, pure-logic or other non-HTTP test.

---

## Ownership

- must keep shared tier, layout and naming rules here.
- must place provider-specific fixture and reset rules in the domain that owns the provider.
- must link domain-specific test rules instead of restating them here.

---

## Body documentation

- must keep test names descriptive under the method-naming rules above; a comment does not replace the scenario or expectation in the name.
- may use `// Arrange`, `// Act` and `// Assert` when they clarify the body's phases; the markers are optional.
- may add a scenario or rationale comment when the name and code leave a relevant fact unclear; must not require a second gist for every test.
- must not repeat the test name or narrate self-explanatory statements in body comments.
- must preserve comments that explain non-obvious setup, timing, provider behavior or assertions; optional markers are not grounds for blanket comment deletion.
- test XML documentation exemptions remain governed by the [notation owner](../../../../core/lla/notation/documentation/documentation.md).
