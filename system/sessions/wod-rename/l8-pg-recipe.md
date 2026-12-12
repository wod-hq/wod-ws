# Recipe: a SQLite venture to PostgreSQL + Identity.Module

Proven on `saas/ventures.config-checker` (2026-12-13): 66 backend tests and every frontend script pass, `migrate` and
`config check` exit 0, a Production boot serves. The Docker image was not built.

Start state: the L8 net11 + WoD re-pin is done (`l8-migrate.py`), the frontend is green, the backend fails only on the
old identity calls. `R` = the repo, `S` = `R/engineering/codebase/<name>.backend-services`.

Siblings: customer-promises, documentation-checker, epub-review, file-watch, podcast-readiness, procedure-review,
retainer-balance, training-seats, vendor-renewals.

## 0. Look first

- `grep -rniI 'sqlite\|AccessDbContext\|ApplyIdentitySchema\|AddUserAccounts\|DeleteAsync' R` (skip bin, obj, node_modules).
- Note what the product does with accounts beyond sign-up, sign-in, sign-out, me: deletion, reset, roles, 2FA.
- Note every raw SQL, `ORDER BY` on text, `long` timestamp, catch of `SqliteException`, and backup code.

## 1. Packages

`Directory.Packages.props`:

```xml
<IdentitySdkVersion>11.0.12-beta</IdentitySdkVersion>
<PackageVersion Include="WoD.Sdk.Beta.Be.Identity.Auth" Version="$(IdentitySdkVersion)" />
<PackageVersion Include="WoD.Sdk.Beta.Be.Identity.Module" Version="$(IdentitySdkVersion)" />
<!-- replaces Microsoft.EntityFrameworkCore.Sqlite -->
<PackageVersion Include="Npgsql.EntityFrameworkCore.PostgreSQL" Version="11.0.0" />
```

- Api csproj: add `…Identity.Auth` and `…Identity.Module`; `DefaultItemExcludes` and watch globs keep `data/**` only.
- Persistence csproj: Sqlite package to Npgsql; add `Exclude="Migrations\Dev\**\*.sql"` to the embedded SQL.

## 2. Delete

`DataContexts/AccessDbContext.cs`, `Identity/Migrations/*` (the EF identity migration), the SQLite backup writer,
its hosted service and settings, their tests, and the identity-schema test (the module owns and tests its schema).

## 3. SQL (rewrite in place, keep names and ordinals; data is reset)

- Every table is `{{schema}}.<name>`, snake_case columns, `IF NOT EXISTS`; Rollback uses `DROP … IF EXISTS`.
- `TEXT` id to `uuid`; `INTEGER` time to `timestamptz` named `*_at`; `TEXT` to `varchar(n)` (or `text` for bodies).
- Size `varchar` at least twice the validator's limit (see traps).
- A column the product sorts by: `varchar(n) COLLATE "C"` keeps SQLite's binary order.
- Named constraints: `pk_`, `fk_`, `ux_`, `ix_`. Keep the foreign keys: SQLite enforced them.
- Do not add a foreign key to `identity.identity_users` unless you also declare `DependsOn("identity", level)` and
  give the test harness both sets. Config-checker has none, as before.

## 4. Persistence code

`<Name>DbContext`:

```csharp
public const string Schema = "public";   // the product's own set stays in public (migrations.md M4)

protected override void OnModelCreating(ModelBuilder modelBuilder)
{
    modelBuilder.HasDefaultSchema(Schema);
    modelBuilder.ApplyConfigurationsFromAssembly(typeof(<Name>DbContext).Assembly);
}
```

Set neither `SchemaName` nor `SchemaOwner` on the product set. `public` is the SDK's `SchemaName` default, so
`{{schema}}` already resolves to it. An owner would claim `public`, and the migrator then refuses any other set there.
Modules such as Identity keep their own schema.

Bound every value that reaches a `varchar(n)`, regex-validated ones included. End each pattern with `\z`: `$` also
matches before a final newline, so 64 hex plus a newline passed and `varchar(64)` answered 500. Search
`GeneratedRegex`, `new Regex` and `Regex.`, and post value + newline to the endpoint in a test.

Keep `long` Unix-millisecond members (domain and API unchanged) and convert at the column:

```csharp
internal sealed class UnixMillisecondsConverter() : ValueConverter<long, DateTimeOffset>(
    milliseconds => DateTimeOffset.FromUnixTimeMilliseconds(milliseconds),
    instant => instant.ToUnixTimeMilliseconds());

builder.Property(x => x.CreatedUtc).HasColumnName("created_at").HasConversion<UnixMillisecondsConverter>();
```

It works for `long?` too, and in `ExecuteDeleteAsync` filters. Check the value is range-validated before it gets here.

Repository:

```csharp
catch (DbUpdateException exception) when (exception.InnerException is PostgresException failure
    && failure.SqlState.StartsWith("23", StringComparison.Ordinal))   // was SqliteErrorCode 19
```

New ids: `Guid.CreateVersion7()`.

## 5. Host

`Program.cs` (gives the `migrate` and `config check` verbs):

```csharp
using <Name>.Api.Configurations;
using WoD.Sdk.Beta.Be.Meta;

return await ServiceHost.RunAsync(args, builder => builder.Configure(), app => app.ConfigureAsync());

public partial class Program;
```

Database (`using WoD.Sdk.Beta.Be.Data;`):

```csharp
builder.Services.AddPostgresPersistence<NameDbContext>(builder.Configuration, options =>
{
    options.EnableSensitiveDataLogging = false;
    options.ConfigureMigrations = migrations =>
        migrations.Version = MigrationVersionMapper.ToVersion(typeof(HostConfiguration).Assembly);
});
builder.Services.AddHealthChecks()
    .AddDatabaseReadinessCheck<NameDbContext>()
    .AddDatabaseReadinessCheck<IdentityDbContext>("identity-database");
```

Identity (cookie, data protection, default-deny and antiforgery registrations stay as they are):

```csharp
builder.Services.AddUserAccounts(options =>
    {
        options.SignIn.IsConfirmedEmailRequired = false;   // was RequireConfirmedEmail
        options.Password.MinLength = 12;                   // module default is 15; keep the product's value
    })
    .AddArgon2Passwords()
    .AddLockout()
    .AddSignIn()
    .AddSecurityStampValidation();
```

Startup: one call, `await app.Services.MigrateBespokeOnStartupAsync(app.Lifetime.ApplicationStopping);` applies both
sets locally and only verifies when deployed. Delete `MigrateIdentityAsync`, `PrepareSqlite`, `ResolveConnectionString`
(the bundle reads `DB_CONNECTION`, else `DatabaseSettings:ConnectionString`).

## 6. Identity controller (the API contract stays)

Keep the product's own controller; do not map `MapUserAccountEndpoints` (it adds routes and another wire shape).

| Old | New |
|---|---|
| `SignInService<IdentityUser, Guid>` | `SignInService` |
| `UserPasswordService<IdentityUser, Guid>` | `UserPasswordService` |
| `new IdentityUser { … }` | `new IdentityUserEntity { … }` |
| `PasswordSignInAsync(email, password, ct)` | `PasswordSignInAsync(email, password, cancellationToken: ct)` |
| `.Succeeded` | `.IsSuccess` |

Add the guard the module's own endpoints have and the service layer does not:

```csharp
private static bool IsStorable(string email) => email.Length <= 256 && !email.Contains('\0');
// sign-in: return the usual 401; sign-up: 400 AppErrorFactory.Validation("Enter a valid email address.")
```

No frontend change.

## 7. Account deletion / erasure

Config-checker has none, so none was added. A sibling that has one:

```csharp
identity.AddPersonalData();
builder.Services.TryAddEnumerable(ServiceDescriptor.Scoped<IAccountDeletionHandler, ProductDataEraser>());
```

`IAccountDeletionHandler.HandleAsync(IdentityUserEntity user, CancellationToken)` erases the product's rows, runs
before the identity rows go and must be safe to rerun. The module soft-deletes and scrubs the user row. Call
`UserPersonalDataService` from the product's existing route so its contract stays. Not exercised in this pilot.

## 8. Settings

- Remove `IdentitySettings:ConnectionString`, `Backup:*`, and the SQLite `DatabaseSettings` from `appsettings.json`.
- `appsettings.Development.json`: `Host=localhost;Port=<local port>;Database=…;Username=…;Password=…` (throwaway).
- Keep product keys such as `IdentitySettings:RegistrationOpen`; `Identity:*` belongs to the module.
- Local port: pick a free one in the product's block and add it to `conventions/deployment/hosting/ports.md`
  (config-checker: 8327, not yet registered).

## 9. Tests

- Add `tests/Shared/PostgresTestDatabase.cs` (copy it from config-checker): one `PostgresFixture` per test assembly,
  `CREATE DATABASE` per test host or class. Link it into each database test project:

```xml
<Compile Include="..\Shared\PostgresTestDatabase.cs" Link="Shared\PostgresTestDatabase.cs" />
```

- Integration and Migrations projects also reference `WoD.Sdk.Beta.Be.Testing` (for the fixture).
- E2E host: `["DatabaseSettings:ConnectionString"] = Task.Run(PostgresTestDatabase.CreateAsync).GetAwaiter().GetResult()`.
- `MigratorHarness.CreateSqlite(cs, asm)` to `CreatePostgres(cs, asm)`.
- `HasTableAsync(table)` to `HasTableAsync(NameDbContext.Schema, table)`.
- Direct contexts need `.UseNpgsql(cs).UseSnakeCaseNamingConvention()`; without the second, columns do not match.
- SQLite file-size measures become `pg_total_relation_size` over `public`, against a baseline (history sits there too).
- No `429` test fix was needed here (30 E2E tests); a larger suite may need the playbook's one.
- Containers remove themselves (Ryuk).

## 10. Deployment

- `deploy.yml`: `needs: [postgres]` on the service; drop `Backup:*` keys; add:

```yaml
migrate:
  - service: <service>
    command: [dotnet, <Name>.Api.dll, migrate]
    timeout: 10m
configCheck:
  - service: <service>
    command: [dotnet, <Name>.Api.dll, config, check]
    timeout: 2m
```

- `Dockerfile`: remove `ENV IdentitySettings__ConnectionString` and `ENV Backup__Directory`; keep `/data/keys`.
- `docker-compose.yml`: `postgres:18-alpine` (volume at `/var/lib/postgresql`, loopback port), a one-off `migrate`
  service (`command: [migrate]`), and the app `depends_on` it with `service_completed_successfully`.
- Workflow: only the comment that says the tests need no Docker.
- `.gitignore` / `.dockerignore`: **keep** the `*.db` patterns. Removing them exposes the old local database files
  as untracked, one `git add -A` from a commit.

## 11. Checks

```bash
export WOD_PACKAGES_TOKEN="$(gh auth token -u sulton-max)"
dotnet test S/<Name>.BackendServices.slnx -p:BuildSpa=false
# frontend: typecheck lint format:check test test:tools build
docker compose -f engineering/deployment/docker-compose.yml config -q
```

Verb smoke, on a throwaway `docker run -d --rm … postgres:18-alpine` you stop by id: with
`ASPNETCORE_ENVIRONMENT=Production`, `DB_CONNECTION` and `DataProtection__KeyPath`, the boot must refuse before
`migrate`, then `dotnet <dll> migrate` and `dotnet <dll> config check` exit 0 and `/health` answers 200.

## Traps

| Trap | Seen as | Fix |
|---|---|---|
| `SchemaOwner` on the product set | claims `public`; every other set there is refused | leave it unset (section 4) |
| Deployed boot no longer applies migrations | container exits: "database does not match this build" | `migrate:` in deploy.yml, `migrate` service in compose |
| PostgreSQL text holds no NUL; `varchar(n)` rejects overflow | 500 where SQLite stored it | in the trimmed-text rule also require `value.Length <= max * 2 && !value.Contains('\0')`; regex rules: next row |
| `$` in a validating regex also matches before a final newline | 64 hex + newline passes, `varchar(64)` answers 500 | end with `\z` (section 4) |
| Text sort follows the database locale | lists reorder | `COLLATE "C"` |
| Email is the user name; identity columns are bounded | 500 on a huge email | section 6 |
| Parallel writes: SQLite serialized them, PostgreSQL does not | races on read-then-write limits | keep concurrency tokens; a count-then-insert limit takes a per-owner `pg_advisory_xact_lock` in its write transaction, with a race test (vendor-renewals) |
| A query with no `ORDER BY` relied on SQLite's row order | lists reorder between calls | add the order the old query returned |
| Product on EF migrations | EF `Migrations/` classes | replace them with SQL sets (`Persistence/Migrations/001-*/Apply.sql` + `Rollback.sql`): conventions ban EF migrations (vendor-renewals) |
| SQLite backup and restore scripts | `engineering/scripts/*.sh` | delete them and name them in the report |
| Account eraser runs beside writes | `DELETE` of the account during an import answers 500 | the eraser takes the same per-owner advisory lock; add a race test (documentation-checker) |
| E2E host booted in `Production` | tests fail: a deployed boot only verifies the schema | apply the migrations before booting that host |
| Eraser lives in Persistence | missing type | that project references `…Identity.Module` |
| `appsettings.Target.example.json` | still names SQLite keys | update it with section 8 |
| The module's deletion leaves the cached security stamp | another session of a deleted account stays signed in up to 1 minute and can write | call `SecurityStampValidator.Forget` after deletion, with a second-session test (epub-review) |
| Timestamps stored as strings | a column type change | a value converter to `timestamptz` (epub-review); values cut to microseconds |
| `value[..max]` truncation | can split a surrogate pair, which PostgreSQL rejects | truncate on a rune boundary |
| A bare test service provider | only verifies the schema, never applies it | `AddPostgresPersistence` + `MigrateBespokeForDeployAsync` (customer-promises) |
| A browser harness (`browser/serve.mjs`, `playwright.config.ts`) | still boots the API on SQLite | start a throwaway PostgreSQL for it (customer-promises) |
| `""` stored for "no time yet" | does not convert to `timestamptz` | a nullable column (customer-promises), domain type `DateTimeOffset?` (podcast-readiness) |
| A key validated as a GUID, stored as text | the padded `{0x…}` form passes and overflows: 500 | bound its length too (podcast-readiness) |
| A catch of SQL state class 23 only | a deadlock (40P01, wrapped by EF in `InvalidOperationException`) answers 500 | handle it as a conflict; order reads that lock rows (file-watch) |
| Antiforgery cookie with `SecurePolicy = Always` | `/health` and `/api/system/status` answer 500 over plain HTTP, failing the image health check | skip antiforgery on those paths, with a test (file-watch; the old build did the same) |
| `Serializable` transactions that SQLite ran one at a time | serialization failures under parallel writes | a per-owner advisory lock with `ReadCommitted` (`RepeatableRead` for reads) (procedure-review) |
| An eraser race test that only loops | passes without the lock | pause a writer inside the lock, then run the eraser (procedure-review) |
| Another session writes after the eraser, before the identity rows go | orphan rows of a deleted account | `Forget` the stamp, then run the erasure a second time (retainer-balance) |
| Insertion order with no column to sort by | random ids and EF's insert order do not keep it | add an `ordinal` column (retainer-balance) |
| `WoD.Sdk.Beta.Be` 11.0.23-beta references SQLite itself | `dotnet list package --include-transitive` still shows it | SDK change, not the venture's |
| Old local SQLite files | `*.db` files and `data/access.db` stay on disk, ignored | the developer deletes them |
| Docs still say SQLite and backups | `CLAUDE.md`, `deployment.md`, `codebase.md` | another pass; not edited here |
| Existing workflow sets `cancel-in-progress` beside `queue: max` | deploy-descriptor § Incidents says branch runs fail at start | check before the first push |
