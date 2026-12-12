# WoD rename — phase 3 consumers

*Last updated: 2026-12-13*

Phase 3 of the [WoD rename](context.md) (`#5`): every consumer repo moves to .NET 11 and the WoD SDK from GitHub
Packages. Phase 4 (`#6`, `L10`, `wod-ws` text, ~310 files) runs last (developer, 2026-12-13: "to queue, we'll do this
last").

Orchestrator: `wod - catch up projects · ana` took over phases 3-4 on 2026-12-13 (developer: "Should this chat take over
rename phases 3-4 ...?" - "yes"; "update all consumers to .net 11"). The rename's earlier orchestrator is no longer
running. Lanes find the orchestrator with `list_sessions` `{"linked": true}`.

## Status

- ✅ #1 Lanes started: `L6` platform, `L7` games, `L8` apps and ventures, `L9` Ocharo (2026-12-13)
- ✅ #2 `L8` pilot on 2 ventures, then its playbook for the rest (`l8-playbook.md`, `l8-pg-recipe.md`)
- 🔄 #3 Every lane's repos meet `## Done when`: L6, L8, L9 committed (L8 and L9 unpushed until `P1`); L7 waits on engine and play
- ⬜ #4 Developer steps `P1`-`P3`
- 🔄 #5 Cross-lane check: three fresh `checker` agents over the lane commits against this doc (2026-12-13). 36 repos × 10 items: 2 fails, both fixed by L8 and verified, unpushed -- home-atlas `global.json` `f723c1a`; pose-coach Identity image 0.5.39 at `wod-sdk-beta` `767cd2b` (before it deploys, check duplicate phones: Identity migration 014 unconfirms all but the oldest); file-watch comment `df3eb28`. Phase-5 rename hunks left under `C21` go to `L10`
- ⬜ #6 Phase 4 (`L10`): `wod-ws` text and config

## Done when

Per consumer repo:

- .NET 11: `net11.0` in `Directory.Build.props`, `global.json` `11.0.100` with `rollForward: latestFeature` (copy
  `wod-sdk-beta.product-template`)
- WoD ids at the feed's latest when the lane starts:
  - NuGet: `WoD.Sdk.Beta.Be` `11.0.21-beta`, `…Identity.*` `11.0.9-beta`, `…Files.*` `11.0.4-beta`, `…Ai.*` `11.0.6-beta`, `…Events.*` `11.0.4-beta`
  - npm: `@wod-sdk-beta/fe` `0.0.95`, plus the domain `fe-*` packages at the feed's latest
- Namespaces `WoW.Two.*` became `WoD.*`; contracts `C1`, `C10`-`C15` of [context.md](context.md#contracts) apply
- Restore plumbing per [package sources](../../../conventions/development/repo/packages/package-sources.md):
  - `NuGet.config`: `*` → nuget.org; `WoD.*` → `https://nuget.pkg.github.com/wod-sdk-beta/index.json` only;
    credential `%WOD_PACKAGES_TOKEN%`
  - `.npmrc`: `@wod-sdk-beta:registry=https://npm.pkg.github.com`, `//npm.pkg.github.com/:_authToken=${WOD_PACKAGES_TOKEN}`
  - Dockerfile restores and installs under `RUN --mount=type=secret,id=wod_packages_token,env=WOD_PACKAGES_TOKEN`
  - CI callers on `wod-platform/wod-platform.pipelines/.github/workflows/…@v0.18.0`, passing `WOD_PACKAGES_TOKEN`
    by name (product-template `publish-docker-image.yml:33-34,67-70`)
- Green: `dotnet build` and unit tests; `pnpm install`, typecheck and build; the image builds if Docker runs
- Recorded in the repo's active version track, in the commit that does it (`C9`)
- Committed where the repo's `commit` flag is ON, pushed where its `push` flag is ON; otherwise listed for the developer

## Lanes

| Lane | Repos | Model | Notes |
|---|---|---|---|
| `L6` platform | `wod-platform.wheelhouse` (already .NET 11 and WoD: re-pin, `NuGet.config` drops the identity→nuget.org line), `wod-platform.wheelhouse-canary` | Sonnet `xhigh` | `secrets-vault` and `harvest-adapters` are archived: kept |
| `L7` games | `wod-games.services`, ventures `whiteout`, `10x-venture-whiteout-presets`; `wod-games.engine` and `.play` fe re-scope | Sonnet `xhigh` | `engine` and `play` wait until the `wodg - whiteout physics` chat lands its work (re-audit: engine 16 ahead / 101 dirty, play 11 ahead / 38 dirty) |
| `L8` apps and ventures | `wod-apps.{home-atlas,med-text-fab,meme-world}`; the ventures under `maxs-projects/ventures/{saas,consumer,labs}` that pin the SDK | Sonnet `xhigh`, agents after a 2-repo pilot | the pilot's playbook lands here before the fan-out |
| `L9` Ocharo | `ocharo-ws` and its nested repos (`ocharo-platform`, `-marketing`, `-studio`, `-assets`) | Sonnet `xhigh` | already .NET 11 on `WoW2.Sdk.Beta.Be` 11.0.1: ids, namespaces, plumbing |

Kept, outside the done-when: client repos `track-2-transportbrain`, `ventures.tnis-mintrans`, `nasiya-finance-ws`
([context.md](context.md#kept)); archived repos, including `whiteout` and `10x-venture-whiteout-presets` (L7 committed locally, nothing pushed); `labs/your-pocket-doctor` (another owner's repo, L8, 2026-12-13). The legacy React apps in `transcript-forge`, `museums-gallery` and `prism` keep `@wow-two-beta/ui` from npmjs: the React `ui` package is parked and was never published under the new scope.

| Lane | Session | Started |
|---|---|---|
| `L6` | `wod-l6-platform` (`local_7feec8cb-8d5d-4042-8e63-bdc9fd7d4480`) | 2026-12-13 |
| `L7` | `wod-l7-games` (`local_5f3a9f8a-71e9-40cf-9892-d85c2fd82af9`) | 2026-12-13 |
| `L8` | `wod-l8-ventures` (`local_addb4948-1c58-4249-81d1-337e0c1ba7c7`) | 2026-12-13 |
| `L9` | `wod-l9-ocharo` (`local_9f822d80-e453-4f91-8232-292234a61183`), at the ocharo-ws root | 2026-12-13 |

## Contracts

- `C16` The npm scope is `@wod-sdk-beta/*`, the GitHub Packages owner. It replaces the `@wod-beta/*` row in [context.md](context.md#mapping) (registry move, 2026-12-11)
- `C17` Pin the feed's latest when the lane starts. A lane re-pins at its end only if a consumer needs a newer fix
- `C18` No nuget.org or npmjs mirror for wod packages, and no token value in any file
- `C19` In-flight work: a repo holding uncommitted work or unpushed commits the lane didn't author is skipped and reported, never rewritten
- `C21` Dirty rename-only hunks from the 2026-12-11 phase-5 sweep are not in-flight work. The lane moves the repo, stages only its own paths and leaves those hunks; unpushed rename commits underneath may be pushed (`Q1`). A small UI-library port, such as 6 `ui-vue` files in the canary, is a port, not a `C20` rewrite (2026-12-13)
- `C22` The feed moved before the lanes started (19:42Z): core 11.0.23-beta, Identity 11.0.10-beta, fe 0.0.97. `<form.Field>` was removed in fe 0.0.96, not 0.0.95 (L6)
- `C20` A repo whose move is a rewrite rather than a re-pin is reported before the rewrite; the orchestrator takes it to the developer. Examples: legacy `WoW2.Sdk.Backend.Beta`, `@wow-two-beta/ui-vue`, React, `WoW2.Backbone.*` on net9

## Developer steps

| # | Step | When |
|---|---|---|
| `P1` | Secret `WOD_PACKAGES_TOKEN` (read:packages) on each consumer repo owned by `sulton-max` (a personal account has no org secrets), and as an org secret in `wod-platform`, `wod-games`, `wod-apps`, `ocharo-hq` where missing. Free-plan org secrets do not reach private repos, so those get a repo secret too: `wod-games.services` (L7), `ocharo-hq` org plus `ocharo-platform`, `-marketing`, `-studio`, `-assets` (L9 holds their pushes until set) (2026-12-13) | before consumer CI runs |
| `P1v` | `WOD_PACKAGES_TOKEN` in the Vercel project env of `ventures.tnis`; its frontend installs `@wod-sdk-beta/*` there (L8) | before tnis is pushed |
| `P1b` | Repo secrets on `wod-apps/wod-apps.home-atlas` and `wod-apps/wod-apps.med-text-fab` (private, Free plan); both repos created by the developer 2026-12-13 | with `P1` |
| `P1c` | GHCR visibility of each new consumer image package after its first build (`D7`); first up, `wheelhouse-canary` (L6) | after each first image build |
| `P2` | Git flags for consumer repos whose push flag reads OFF | when a lane reports them |
| `P3` | Decisions the lanes raise under `C20` | as raised |

## Blockers

- ✅ `B1` resolved: Identity `11.0.12-beta` on core 11.0.23 (`ae236aec`, image `v0.5.39`) is on the feed; L8 and L9 re-pin to it. Original report: every published Identity (≤11.0.11) is built on core 11.0.10, and core 11.0.20 renamed `IPersonOperationTracker.SessionEnded/AccessLost` to `...Async`. Hosts with `AddIdentitySignalReceiver` throw `MissingMethodException` on session-ended signals (L9, Ocharo Desk E2E). The fix sits uncommitted in `wod-sdk-beta.identity`, owned by `BE/FE SDK issues, identity server · ana`, which was asked for its timing. Identity hosts in L6, L8 and L9 hold their commits until then (2026-12-13). The owner expects an Identity release on core 11.0.23 today; no 11.0.19 fallback (only 11.0.15 is verified with Identity 11.0.11). Core 11.0.23 also makes MailKit TLS strict (`AllowInsecureTransport` for plaintext SMTP) and adds `AddPeriodicJob` failure back-off

## Lane results

- `L6` ✅ (2026-12-13), lane archived:
  - `wod-platform.wheelhouse` `ed694555` (v0.15.14): core 11.0.23, identity 11.0.10, fe 0.0.97; unit 586, integration 56, migrations 36, E2E 679, fe 394. CI green (codeql and publish-docker-image). No signal receiver, so `B1` doesn't apply.
  - `wod-platform.wheelhouse-canary` `b9209b0`: ported to fe 0.0.97; CI green; its image package is public.
  - Not verified: the wheelhouse self-deploy of v0.15.14 (`WHEELHOUSE_SELF_DEPLOY=true`), a real browser, a real GitHub sign-in. The lane's notes are in `L6-platform.md`.
- `L8` (2026-12-13), 25 repos committed and unpushed until `P1`; heads verified by the orchestrator, every remote `main` an ancestor (fast-forward pushes):
  - Per-repo commits and checks: `L8-result.md` in the lane's notes folder
  - 10 SQLite ventures moved to PostgreSQL and Identity.Module; 8 apps gained a `migrate` step (forever-pin, sift, pbn-studio, arcade, listing-shelf, transcript-forge, tnis, matinee), booted on empty and old databases
  - `ventures.matinee`: re-pinned in the working tree only (flags OFF): 82/82 be, 17/17 fe, builder-checked only
  - Not run: CI, amd64, Wheelhouse; the pose-coach image was not rebuilt after the Identity 11.0.12 bump
  - Before the first push: `forever-pin` releases and deploys to prod on push, and a deployed boot now refuses unknown target keys (`ServiceHost`); check its Wheelhouse target first (same for sift, pbn-studio, arcade). forever-pin guests lose access to codes made before (cookie purpose changed; accepted, Prototype)
- `L7` (2026-12-13):
  - `wod-games.services` `d4ecde1` pushed: net11, core 11.0.23, 63/63 tests, checker pass. CI is red until `P1`.
  - `whiteout` `e0110eb` and the presets `7a88284` are committed locally only (archived).
  - `engine` and `play` wait under `C19`; their notes are in the lane's `L7-games-handover.md`.
- `L9` (2026-12-13), committed and unpushed until `P1` (commits verified by the orchestrator):
  - `ocharo-ws` `f45dbe4`, `ocharo-platform` `0f11141`, `-marketing` `9932969`, `-studio` `7b47592` + `ad9d743`, `-assets` `0773dac`
  - core 11.0.23, Identity 11.0.12, fe 0.0.97, Identity image 0.5.39; .NET and fe tests green in every repo; app images build
  - Not run: GitHub Actions, a real browser, studio e2e, the events smoke script. Notes: `L9-ocharo-done.md` in the lane's notes folder
  - Held for the developer: `ocharo-ws` `CLAUDE.md` (11 lines) and `AGENTS.md` (7 lines) still name WoW2

## Follow-ups

- `wod-games.services`: SDK 11 rate-limits 600 requests per 60 s per IP. Set `Deployment:TrustedProxies` before it deploys behind a proxy (L7)
- `wod-games.engine` and `.play`: fe re-scope once `wodg - whiteout physics` lands its 27 unpushed commits and ~165 dirty files

- `pose-coach` iOS app pins `WoW2Ios` 0.0.9 via the old repo URL; moving it to `WoDSdkBetaIos` needs an Xcode build (L8, 2026-12-13)
- Ocharo platform deploy: Identity 0.5.39 enforces unique confirmed phones; the apps ship together with Identity and Files (`wt` -> `wod`) (L9, 2026-12-13)
- SDK: a request authenticated before account deletion can still write after it in a narrow window; Identity.Module deletion never calls `SecurityStampValidator.Forget` (L8)
- `WoD.Sdk.Beta.Be` 11.0.23 still pulls SQLite transitively (L8)
- `deploy.yml` lacks `configCheck:` in arcade, forever-pin, sift, pbn-studio; pose-coach `deploy.yml` pins identity image 0.5.24 at `ghcr.io/wow-two-sdk-beta` (L8)
- Ports 8311-8339 (10 ports) are missing from `hosting/ports.md`; `wod-ws` `launch.json` `listing-shelf-single` still runs `net10.0` (L8)
- PostgreSQL ventures dropped their in-app SQLite backups; platform off-host database backups are unproven (L8)
- Smaller per-repo leftovers (home-atlas `pnpm deploy`, old names in museums and vendor-renewals output, file-watch 500 without a trusted proxy): `L8-result.md` § Follow-ups
- `L10`: commit the phase-5 sweep's dirty rename hunks that lanes left under `C21`. They fix scripts that break at HEAD: ocharo-ws `scripts/prepare-local-backend-sdk.py:83`, 4 reel-style scripts; ocharo-platform `engineering/scripts/events-e2e-smoke.sh:27-28` (cross-lane check, 2026-12-13)
- `L10`: `wod-ws` `.claude/repo-registry.md` is stale after the catalog change; regenerate with `scripts/gen-repo-registry.py` (L9, 2026-12-13)

## Decisions

- `2026-12-13` consumers move to .NET 11 (developer: "update all consumers to .net 11")
- `2026-12-13` phase 4's `wod-ws` sweep runs last (developer)
- `2026-12-13` 10 SQLite ventures (config-checker, customer-promises, documentation-checker, epub-review, file-watch, podcast-readiness, procedure-review, retainer-balance, training-seats, vendor-renewals) move to PostgreSQL with Identity.Module in `L8`. The WoD Identity is PostgreSQL-only, and the conventions settle it: `database.md:15` bans SQLite for products; `breaking-changes.md:47` says pilot SQLite tables are reset, with no takeover path (orchestrator, by convention)
- `2026-12-13` `wod-apps.home-atlas` and `med-text-fab` move too (developer: "yes move them"). There are no per-repo flag directives ("organization flags must cover everything already"): the repos get `wod-apps` remotes, whose org flags are ON, then a baseline commit, then the move
