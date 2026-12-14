# Test Databases

*Last updated: 2026-12-14*

> Provider selection, database setup and isolation for backend tests.

## Test tiers

- must select the [test tier](../../../../../shapes/service/architecture/clean/testing.md#tiers) first.
- must use the [SDK harness](../../../../../shapes/service/architecture/clean/testing.md#harness) for that tier.

| Test | Harness | Provider |
|---|---|---|
| Pure logic | Unit | None |
| EF repository or handler | `RelationalTestDb<TContext>` | Postgres or [SQLite](#adopting-sqlite) |
| HTTP host | `WebApiTestHost<T>` with `PostgresFixture` | Postgres |
| Several hosts | `MultiHostFixture` | Postgres |
| Migration engine | `MigratorPostgresFixture` with `MigratorHarness` | Postgres |

---

## Database default — Postgres

Postgres is the fidelity baseline — the engine closest to production, so test behavior matches prod.

- must default to Postgres under [provider selection](#provider-selection).
- while on SQLite a test MUST NOT assert behavior that diverges between the engines.
  - `jsonb`, `xmin` concurrency, `ON CONFLICT`, sequences, snake_case edge cases — those belong on Postgres.
- use `RelationalTestDb<TContext>` for the repository / handler tier.
  - it owns the provider, the container / connection, and the per-test reset.
- **subclass per app** — override `CreateContext(DbContextOptionsBuilder<TContext>)`, then construct the context.
  - the builder arrives already pointed at the test provider.
  - apply the app's model conventions (`UseSnakeCaseNamingConvention`) + interceptors (audit) there.
- the base supplies the rest — `NewContext()` for a fresh context, `ResetAsync()` to empty between tests.
- expose the subclass as an xUnit `ICollectionFixture` so the container / connection is shared across the suite.

```csharp
public sealed class AppTestDb : RelationalTestDb<AppDbContext>
{
    protected override AppDbContext CreateContext(DbContextOptionsBuilder<AppDbContext> builder) =>
        new(builder.UseSnakeCaseNamingConvention().Options);
}
```

---

## Provider selection

- must let each `RelationalTestDb<TContext>` instance own its provider.
- must default the parameterless fixture constructor to `DatabaseProvider.Postgres`.
- must pass `DatabaseProvider.Sqlite` to the base constructor for a SQLite suite.
- must not use static or process-global provider selection.
- must read the provider only through the `Testing.Data` fixture.

---

## Adopting SQLite

SQLite is a **speed** fallback — in-memory, no Docker — **not** the fidelity baseline.
Reach for it only when the Postgres suite is the bottleneck.

- a test depending on a Postgres-only feature MUST stay on Postgres.
- to make a suite SQLite-capable, pass `DatabaseProvider.Sqlite` to `RelationalTestDb<TContext>`.
  - **nothing else changes**; the same fixture runs on either engine.
- a suite that can't go green on SQLite relies on PG-only behavior.
  - keep it on Postgres rather than weakening the assertion.

---

## How to switch

```csharp
public sealed class AppTestDb : RelationalTestDb<AppDbContext>
{
    public AppTestDb() : base(DatabaseProvider.Sqlite) { }

    protected override AppDbContext CreateContext(DbContextOptionsBuilder<AppDbContext> builder) =>
        new(builder.Options);
}
```

- **→ SQLite** — pass `DatabaseProvider.Sqlite` from that suite's fixture.
- **→ back to Postgres** — remove the constructor; the base default is Postgres.
- **when to flip** — default to Postgres for fidelity.
  - switch to SQLite only when the suite gets slow (~2–3 min+) **and** no test relies on PG-only behavior.

---

## E2E host-boot — point the host at the test container

- must inject each host's connection string through `ConfigureConfigurationHook`.
- must add an in-memory value for `DatabaseSettings:ConnectionString`.
- must evaluate the fixture's connection string when the host builds, after its container starts.
- must not mutate process environment variables to configure a test host.
- must keep configuration values on the host that consumes them.

---

## Fixture isolation

- may share a disposable Postgres server across a test assembly.
- must give independently writing fixtures separate databases when they run concurrently.
- must reset shared state between independent tests that reuse a database.
- must call `PostgresFixture.InitializeRespawnerAsync()` after migrations when using Respawn.
- must verify that resets cover application schemas outside `public`.
- must preserve the correct migration history tables during data resets.
- must scope connection pool cleanup to the fixture's connections.

---

## Database templates

- may clone a migrated database when repeated schema setup dominates [test time][timing].
- must scope each template to one disposable server, migration set and schema configuration.
- must let concurrent fixtures await a single initialization on first use.
- must build the template with the real migrator.
- must fail setup if any expected migration is missing.
- must seed scenario data, tenants and worker state only in the clones.
- must close all template connections before cloning, including pooled sessions.
- may use `Pooling=false` for template creation.
- must create a uniquely named database per fixture with `CREATE DATABASE … TEMPLATE …`.
- must point the host at the clone and keep its normal startup checks.
- must verify that writes in one clone leave another clone unchanged.
- must discard templates with the disposable server.

[timing]: ../../../../../shapes/service/architecture/clean/testing.md#timing

---

## Boot and migration tests

- must start database creation tests with a missing database.
- must provision the exact invalid store for refusal tests.
- must start upgrade, rollback and drift tests at the schema version each case exercises.
- must keep [migration tests](../migrations/migrations.md#testing) independent of the current-schema template.
- must share one test-owned ordered list when several suites assert the same migration history.
- must verify that the second startup applies no pending migrations.

---

## Transaction visibility

- must isolate tests that depend on the cluster-wide `pg_snapshot_xmin(pg_current_snapshot())` cutoff.
- must account for older transactions in other databases on the same server.
- may serialize affected xUnit classes in one collection with `DisableParallelization = true`.
- must use separate Postgres servers to run those tests concurrently with interfering writers.
- must test cursor reads before and after an older transaction commits.
- must verify that the resumed cursor skips no events and returns none twice.
