# L8 playbook — venture re-pin to .NET 11 and the WoD packages

*Last updated: 2026-12-13*

> How one venture moves to .NET 11 and the WoD packages on GitHub Packages. Proven on `saas/sift` and
> `consumer/ventures.pose-coach`. Contract: [consumers.md `## Done when`](consumers.md#done-when).

## Targets

The feed's latest (`C22`); `l8-migrate.py` pins them.

| What | Value |
|---|---|
| be | `WoD.Sdk.Beta.Be` `11.0.23-beta` · `…Identity.*` `11.0.12-beta` · `…Files.*` `11.0.4-beta` · `…Ai` `11.0.6-beta` · `…Events` `11.0.4-beta` |
| fe | `@wod-sdk-beta/fe` `0.0.97` |
| .NET | `net11.0` · `global.json` `11.0.100` + `latestFeature` · images `sdk:11.0.101`, `aspnet:11.0` |
| CI | `wod-platform/wod-platform.pipelines/…@v0.18.0`, `WOD_PACKAGES_TOKEN` passed by name |

## Scope

- The SQLite ventures on the old core identity move to PostgreSQL + `Identity.Module` as well, with no data takeover
  (orchestrator, 2026-12-13): [l8-pg-recipe.md](l8-pg-recipe.md). Pilot: config-checker. Then customer-promises,
  documentation-checker, epub-review, file-watch, podcast-readiness, procedure-review, retainer-balance,
  training-seats, vendor-renewals.
- Local PostgreSQL ports, one per venture, not yet in `conventions/deployment/hosting/ports.md`: config-checker 8327 ·
  training-seats 8311 · epub-review 8315 · customer-promises 8319 · vendor-renewals 8323 · podcast-readiness 8331 ·
  retainer-balance 8333 · documentation-checker 8335 · file-watch 8337 · procedure-review 8339.
- Identity pins `11.0.12-beta`, built on core 11.0.23 (orchestrator, 2026-12-13); earlier releases are built on core
  11.0.10 and fail at runtime beside newer core. Its two owner notes: SMTP with `SecureSocket` `None`, `Auto` or
  `StartTlsWhenAvailable` needs `Identity:Email:Smtp:AllowInsecureTransport=true`; a host with replicas that uses the
  bridge adds `AddPostgresPersonOperationRelay()` beside `AddPersonOperations()`.
- A legacy React app (`@wow-two-beta/ui`) is left untouched; it stays on npmjs.
- No in-scope repo is archived (checked 2026-12-13).

## Token

Every restore and install needs it, inside the same command, never printed or written to a file:

```bash
export WOD_PACKAGES_TOKEN="$(gh auth token -u sulton-max)"
```

## Steps per repo

`W` = `/Users/max/Projects/10x-ws/workbench/career/engineering/wod/wod-ws`, `R` = the repo's absolute path.

1. `git -C R status --porcelain` — expect only rename-only `.md` edits (another chat's `wow-two-ws` → `wod-ws`
   sweep, `C21`: not in-flight) and junk. Anything else uncommitted → stop, report `C19`. Never restore, stash or
   check out.
2. `python3 -I W/system/sessions/wod-rename/l8-migrate.py R` — edits the tree (TFM, pins, `NuGet.config`, `.npmrc`,
   Dockerfile secret mounts, compose secrets, CI callers, renovate, namespaces, known SDK renames). Rerunnable.
   Read its `LEFTOVERS` list.
3. fe first, in `engineering/codebase/*.frontend-services`: `pnpm install` (rewrites the lock), then every script of
   `typecheck` · `lint` · `format:check` · `test` · `build` that exists. A be build that embeds the SPA runs
   `pnpm install --frozen-lockfile`, so it fails until the lock is new.
4. be, in `engineering/codebase/*.backend-services`: `dotnet test <Name>.BackendServices.slnx` (add
   `-p:BuildSpa=false` where the repo's CI does).
5. Fix what breaks (tables below), then rerun. Prettier: `npx prettier --write` on the files you changed only.
6. Image, when Docker runs, one build at a time:
   `docker buildx build --load --secret id=wod_packages_token,env=WOD_PACKAGES_TOKEN -f engineering/deployment/Dockerfile -t l8-<repo>:check engineering/codebase`,
   then `docker image rm l8-<repo>:check`. A repo with another build context uses its `deploy.yml` values.
7. Check the workflows: the repo's own `ci.yml` (not a `uses:` caller) needs
   `env: WOD_PACKAGES_TOKEN: ${{ secrets.WOD_PACKAGES_TOKEN }}` on the jobs that restore or install, and the secret
   passed when one workflow calls another (copy `wod-sdk-beta.product-template/.github/workflows/`).
8. `python3 -I W/system/sessions/wod-rename/l8-ship.py track R`, then `… stage R`. It stages this lane's files only and
   leaves the other chat's `.md` edits unstaged. Read the staged list.
9. Commit, as its own command, subject only, no body or trailer:
   `git -C R commit -m "chore: moved to .NET 11 and the WoD SDK on GitHub Packages"`.
10. Push: **held** until the orchestrator says (see `## CI secret`).

## SDK changes that bite

### be (10.0.x → 11.0.23-beta)

| Was | Now | Seen as |
|---|---|---|
| `WoW.Two.*` namespaces, `WoW2.Sdk.*` ids | `WoD.*` | script |
| `IKeyedEntity<T>` | `IEntityWithId<T>` | `CS0246`; script |
| `ICompositeKeyEntity` · `IKeylessEntity` | `IEntityWithCompositeKey` · `IEntityWithoutKey` | script |
| `ICreationAuditable` · `IModificationAuditable` · `ISoftDeletable` · `IAuditable` | `ICreatedTimeAuditable` · `IUpdatedTimeAuditable` · `IDeletedTimeAuditable` · the first two | script |
| `IRepository` / `IWriteRepository` writes return `Task` | `Task<Result…>` — compiles when ignored, so check by grep | no venture uses them |
| Files `IFileStoreBroker` | new `OpenImageAsync(FileId, string, CancellationToken)` | `CS0535` in test fakes; delegate to `OpenReadAsync` |
| No global rate limit | `AddApiDefaults` limits 600 requests a minute per IP (11.0.15+) | `429` in a large E2E suite: a test server has no remote address, so all requests share one window |
| EF Core, Npgsql, `Microsoft.*` 10.x | 11.0.0 | script |
| `FluentValidation` < 12.2.0 | 12.2.0 | script |
| `WoW2.Sdk.Beta.Be` `Identity.*` namespaces | packages `WoD.Sdk.Beta.Be.Identity.Auth` (cookies, current user, guest, API keys, JWT) · `.Providers` (Google) · `.Module` (accounts, OTP) | `CS0234`; add the package |

- The `429` fix is test-only: a `WebApiTestHost<Program>` subclass that post-configures
  `RateLimiterOptions.GlobalLimiter = null`, used by every test host (pose-coach `PoseCoachTestHost.cs`).
  A venture with `EnableRateLimiting = false` needs nothing.
- In production the same limit applies per IP. An app whose traffic needs more keeps its old behaviour with
  `EnableRateLimiting = false` (hijinx: a party shares one IP, its room policies allow 6000 a minute).

### fe (0.0.26+ → 0.0.97)

Full list: `wod-sdk-beta.fe/engineering/codebase/wod-sdk-beta-fe/MIGRATION.md`.

| Was | Now | Seen as |
|---|---|---|
| `@wow-two-beta/fe` (specifiers, CSS `@source`) | `@wod-sdk-beta/fe` | script |
| `Badge`, `badgeVariants`, `ChipSelect` | `InertPill`, `inertPillVariants`, `PillSelect` | `TS2305`; script |
| `SegmentedPicker`, `ToggleGroup type="single\|multi"` | `ToggleGroup variant="segmented"`, `is-multiple` | script; `ToggleMode` by hand |
| `<form.Field>` / `<array.Field>` (removed in 0.0.96) | `<Field :field="form.field('x')">` | by hand: forever-pin, listing-shelf |
| `DataTable` `:on-row-click`, `ScheduleView` `:on-slot-click` | `@row-click`, `@slot-click` — silent: the click does nothing | script; `:on-select`, `:on-click`, `:on-close` on SDK components by hand |
| `SliderInput` string value | `number` | typecheck: prism, museums-gallery, pbn-studio, surface-pattern |
| `ComboboxPicker` `''` when empty | `null` | typecheck: tnis |
| `wowTwoEnvelope` | `wodEnvelope` | script |
| theme `wow`, key `wow-color-mode` | `wod`, `wod-color-mode` — also in `index.html` pre-paint scripts | script; museums-gallery `ColorMode.ts` by hand |
| `ApiFailure.type` `unexpected` on 429, 5xx and field errors | `unavailable` · `validation` — silent | grep `'unexpected'`: none found |
| Field error `role="alert"`; danger `Alert` was `status` | no role; `alert` | tests that query by role |
| An app that shows "check your connection" on `AppErrorType.Unavailable` | 429 and 5xx are `Unavailable` too, so the server's text is lost | grep `Unavailable`; require `status === 0` (forever-pin, config-checker, podcast-readiness) |

## Times (pilot)

| Repo | be | fe | image | edits by hand |
|---|---|---|---|---|
| sift | 50 s, 199 tests | 2 min, 51 tests | 4 min | none after the script |
| pose-coach | 4 min, 163 tests | 2 min, 27 tests | 2.3 min | 1 test fake, 1 test host |

Machine load was 80–280 during the runs; run one image build at a time.

## Pitfalls

- A deployed boot only verifies the schema (be 10.0.82+, `gated boot migrations to local runs`): every app that
  calls `MigrateBespokeOnStartupAsync` needs the `migrate` verb (`ServiceHost.RunAsync`), `migrate:` in `deploy.yml`
  and a one-shot compose service, or it exits on an empty or behind database. Boot the image on an empty volume to
  check it: a boot on an old database hides it.
- vitest tests that run ESLint hit the 5 s default under load (sift `Architecture.test.ts`): rerun that file alone
  before calling it broken.
- zsh: quote `--include='*.cs'`.
- Cold npm downloads from `npm.pkg.github.com` can `ETIMEDOUT` once; pnpm retries.
- `ComboboxPicker`, `SliderInput` and `Field` changes need the component read, not only the type fix.
- Docs (`CLAUDE.md`, `deployment.md`) still say .NET 10 and the old names: left alone, they carry the other chat's edits.

## CI secret

No `sulton-max` consumer repo has the secret `WOD_PACKAGES_TOKEN` (checked sift, pose-coach, vendor-renewals,
forever-pin), so a push now turns CI red at restore. Developer step `P1` in [consumers.md](consumers.md#developer-steps).

## Outside this lane's done-when

- `pose-coach` iOS still pins `WoW2Ios` `0.0.9` by the old repo URL, which works only through GitHub's redirect.
  `WoDSdkBetaIos` `0.0.10` exists; the move renames types across ~126 Swift files and needs an Xcode build.
