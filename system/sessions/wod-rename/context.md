# WoD rename — track

*Last updated: 2026-12-10*

Rename the platform from WoW2 ("Way of Web") to WoD ("Way of Development") across every repo, package, namespace and folder. Planning-board row: `wks-t-008`. Orchestrator: `w2 - wod rename · otto`, started by the SCFD `ana` chat (`local_6d43ca2a-da34-44b6-ba03-648ab9eabb29`). Mapping decided with the developer on 2026-12-10 in that chat. Inventory per repo: [inventory.md](inventory.md).

## Done when

- Every repo builds, tests and publishes under the WoD names
- Every consumer is re-pinned to the `WoD.*` NuGet ids, `@wod-beta/*` npm packages and `ghcr.io/wod-*` images
- `rg 'WoW2|wow-two|WoW\.Two|WoW Two|WoW 2\.0|Way of Web|wow2'` finds nothing outside git history, version-track history and the redirects in `## Kept`

## Status

- ✅ #1 Inventory, lane plan, developer checklist
- ✅ #2 Developer step 0 (`D1`): all 75 repos and the 8 orgs renamed, `2026-12-10` ~13:45 (SCFD `ana` chat, checked with `gh api orgs/{new}`); otto checked all 72 local origins' new URLs with `gh api repos/{owner}/{repo}` -- 0 missing, 3 archived. The old org names redirect until someone claims them
- ✅ `D2` remotes repointed by the developer, 72/72, 2026-12-10
- ✅ `D3` nuget.org trusted publishing: 6 new `wod-sdk-beta` policies (be `publish.yml`; identity, files, events, ai, scfd `publish-packages.yml`), package owner `WoW2.0`, read back; the 6 old `wow-two-*` policies are redundant and wait for the developer's delete (native confirm boxes); `ore`, `browser`, `domain-template` never had one, 2026-12-10
- ✅ `D5` npm org `wod-beta`, free plan, owner `sulton-max`, 2026-12-10
- ✅ `Q1` decided by the developer, 2026-12-10: "let's analyze all repos if they have remote under wod ws and I own that repo - push it - nothing there that can break" -- ana's agents commit and push the in-flight work in every owned repo with flags ON; repos with flags OFF wait for `~git_on`
- ✅ `L3` pipelines `v0.17.0` released (`cd9d84c`, CI green), 2026-12-10
- 🔄 #3 Phase 1 -- core: `L1` be, `L2` fe, `L3` pipelines
- ⬜ #4 Phase 2 -- domain SDKs: `L4`, `L5`
- ⬜ #5 Phase 3 -- consumers: `L6` platform, `L7` games, `L8` apps and ventures, `L9` Ocharo
- ⬜ #6 Phase 4 -- workspace text and config: `L10`
- ⬜ #7 Old-name deprecations (`D8`)
- ⬜ #8 Phase 5 -- local folder renames, on the developer's explicit go (`D10`)
- ⬜ #9 Cross-lane check: done-when verified, fresh reviewer over the diffs

## Mapping

| Old | New | Notes |
|---|---|---|
| GitHub org `wow-two` | `wod-hq` | GitHub `wod` (user since 2011) and `wod-dev` are taken |
| GitHub orgs `wow-two-{meta,platform,sdk,sdk-beta,kb,apps,games}` | `wod-{same}` | all free on 2026-12-10 |
| Repo `wow-two.{name}` | `wod-hq.{name}` | core repos |
| Repo `wow-two-{org}.{name}` | `wod-{org}.{name}` | `wow-two-sdk-beta.scfd` → `wod-sdk-beta.scfd`; `.github` repos keep their name |
| Repo `wow-two-ws` | `wod-ws` | |
| NuGet `WoW2.*` | `WoD.*` | no `WoD.*` id exists on nuget.org; old ids cannot be renamed, only deprecated |
| Namespaces, assemblies, project and solution files `WoW.Two.*` | `WoD.*` | |
| npm `@wow-two-beta/*` | `@wod-beta/*` | `@wod` is taken; a future stable scope is `@wod-sdk` |
| SwiftPM `WoW2SdkBetaIos` | `WoDSdkBetaIos` | |
| Codebase folders `wow-two-sdk-beta-be`, `wow-two-sdk-beta-fe`, `wow-two-front-beta-sdk`, `wow-two-sdk-beta-ios`, `wow-two-games-engine` | `wod-sdk-beta-be`, `wod-sdk-beta-fe`, `wod-front-beta-sdk`, `wod-sdk-beta-ios`, `wod-games-engine` | the other repos use `{name}.{backend,frontend}-services` and keep it |
| GHCR `ghcr.io/wow-two-{org}/wow-two-{org}.{repo}/{service}` | `ghcr.io/wod-{org}/wod-{org}.{repo}/{service}` | derived from `github.repository` by pipelines `publish.yml:109` and Wheelhouse `artifacts.py:876` |
| Text `WoW2`, `WoW Two`, `WoW 2.0` | `WoD` | |
| Text `Way of Web` | `Way of Development` | |
| Lowercase ids `wow2` (CLI `wow2`, `~/.wow2`, hub slug `wow2`, workspace slug `wow2-platform`, user agents, "the wow2 hub") | `wod`, `~/.wod`, `wod`, `wod-platform` | developer's rule, `L10`; the Chrome profile `wow2` and its skill tables are `D9` |
| Local folders `workbench/wow-two*`, `wow-two-ws`, `.../engineering/wow-two/` | `workbench/wod-*`, `wod-ws`, `.../engineering/wod/` | phase 5 only, `D10` |

### Versions

- `wod-sdk-beta` and products break freely (no external users); new ids continue the old version line -- `WoW2.Sdk.Beta.Be` `11.0.9-beta` → `WoD.Sdk.Beta.Be` `11.0.10-beta`
- `wod-sdk` (stable) reaches external users: each new `WoD.*` id ships as a major bump over its `WoW2.*` predecessor

## Lanes

One lane per vector; a lane owns its repos alone. Lanes are Claude sessions started by otto in the workspace root; the developer talks only to otto.

| Lane | Repos (new names) | Phase | Starts | Model | Releases |
|---|---|---|---|---|---|
| `L1` core-be | `wod-sdk-beta.be`, then `wod-sdk.language.serialization` | 1 | plan agreed; pushes after `D1`, `D3` | Sonnet `xhigh` | `WoD.Sdk.Beta.Be.*`; `WoD.Sdk.Language.Serialization.*` (major) |
| `L2` core-fe | `wod-sdk-beta.fe` (parked `ui` renamed, not published), `wod-sdk-beta.ios` | 1 | plan agreed; publishes after `D5`, `D6` | Sonnet `xhigh` | `@wod-beta/fe`; `WoDSdkBetaIos` |
| `L3` pipelines | `wod-platform.pipelines`, `wod-platform.data.transport`, `wod-hq/.github`, `wod-platform/.github` | 1 | plan agreed | Sonnet `medium` | pipelines `v0.17.0`: renovate presets with the new patterns |
| `L4` domains-a | `wod-sdk-beta.{identity,files,events,ai}` | 2 | `L1` release | Sonnet `xhigh` | `WoD.Sdk.Beta.Be.{Identity,Files,Events,Ai}.*`, `@wod-beta/fe-{identity,files,events,ai}`, images |
| `L5` domains-b | `wod-sdk-beta.{ore,browser,harvest-adapters,domain-template,product-template}` -- `scfd` moved to the SCFD `ana` chat, which renames and re-pins it beside its own SCFD work once `L1` and `L2` land (developer, 2026-12-10) | 2 | `L1` release | Sonnet `xhigh` | `WoD.Sdk.Beta.Be.{Scfd,Ore,Browser,Sample}.*`, `@wod-beta/fe-{scfd,sample}`, images |
| `L6` platform | `wod-platform.{wheelhouse,wheelhouse-canary,secrets-vault}` | 3 | `L4` release | Sonnet `xhigh` | images; Wheelhouse reads the catalog from `wod-hq/wod-ws` |
| `L7` games | `wod-games.{engine,play,services}`, ventures `whiteout`, `10x-venture-whiteout-presets` | 3 | `L1`, `L2` releases | Sonnet `xhigh` | none (games packages are private) |
| `L8` apps and ventures | `wod-apps.{home-atlas,med-text-fab,meme-world}`, 31 ventures under `maxs-projects/ventures/`, the `10x-ventures` hub | 3 | `L4`, `L5` releases | Sonnet `xhigh` | venture images |
| `L9` ocharo | `ocharo-ws` and its nested repos | 3 | `L4`, `L5` releases | Sonnet `xhigh` | Ocharo images |
| `L10` workspace | `wod-ws` text and config (conventions, docs, system, ideas, catalog, registry regenerated, scripts, skills, templates, hook constants), docs repos `wod-hq.{refinement,roadmap,standards}`, `wod-kb.*`, `wod-meta.*`, `wom-two-ws`, this workspace's Claude memory files | 4, beside phase 3 | `L3` done | Sonnet `medium` | none |

Lane sessions (name and `local_` id) are recorded here as each starts. Orchestrator since 2026-12-10 ~13:55: the SCFD `ana` chat (`local_6d43ca2a-da34-44b6-ba03-648ab9eabb29`); otto's session is to be archived (developer).

| Lane | Session | Started |
|---|---|---|
| `L1` | `wod-l1-core-be` (`local_d4587491-c6b8-49d8-a97c-566f057e6316`) | 2026-12-10 |
| `L2` | `wod-l2-core-fe` (`local_17f8b13f-65af-4562-9686-0e7188c0c654`) | 2026-12-10 |
| `L3` | `wod-l3-pipelines` (`local_ba6b3037-f346-475a-af97-2c31737931d4`) | 2026-12-10 |

## Contracts

Cross-lane rules every lane brief quotes by `#C`.

- `C1` Replacement order, each a whole-token rule: `WoW.Two.` → `WoD.`; `WoW2.` → `WoD.` (and lowercase `wow2.sdk` → `wod.sdk` in nuget flat-container URLs and ore's `Directory.Build.targets` prefix); `@wow-two-beta/` → `@wod-beta/`; org and repo names per `## Mapping`; codebase folders per `## Mapping`; text last. Renames of files and folders run through `git mv`
- `C2` The domain `Directory.Build.props` id rule changes with the namespace: `$(MSBuildProjectName.Replace('WoW.Two.Sdk.', 'WoW2.Sdk.'))` becomes `$(MSBuildProjectName)` once project names start with `WoD.Sdk.`; scripts that repeat ids (`verify-*`, `unlist-*`, `pack-smoke.sh`, `core-latest.yml`) change in the same commit
- `C3` Pipelines callers keep their own tag and change only the path -- `uses: wod-platform/wod-platform.pipelines/.github/workflows/delivery.yml@v0.15.0`; renovate presets extend `github>wod-platform/wod-platform.pipelines//renovate/...`
- `C4` A lane pushes a repo only after otto relays `D1` done; a publishing repo also waits for its `D3` or `D6` line. Pushing to `main` publishes, so no early push
- `C5` A lane never runs `git remote set-url` or any other remote or config write -- `D2` is the developer's
- `C6` Consumers pin only released versions that otto relayed; an image pin moves to the new GHCR path only after that image was built there
- `C7` Lock files regenerate (`pnpm install`, `dotnet restore --force-evaluate`), never sed; `.claude/settings.local.json` never commits
- `C8` In-flight work owned by other chats: open decision `Q1`
- `C9` Each lane records what it renamed and released in each repo's active version track, in the commit that does it
- `C10` Wire prefixes `wt-*` headers, `wt.events*` broker names, `wt:` claim types → `wod-`, `wod.`, `wod:` (`wt` = WoW Two; ana, from the no-number rule) -- identity (4 files) and wheelhouse (3 files) adopt them
- `C11` ProblemDetails `urn:wow-two:error:*` → `urn:wod:error:*` -- identity, events, ios and transcript-forge tests assert it
- `C12` Tool `wow-migrate` → `wod-migrate`, env `WOW_MIGRATE_*` → `WOD_MIGRATE_*`
- `C13` Webhook scheme `wow2` → `wod` (`WebhookSchemeNameConstants.Wod`)
- `C14` Meters and activity sources `WoW.Two.*` → `WoD.*`
- `C15` Wire schema ids `wow2.{name}.vN` → `wod.{name}.vN` (L4, 2026-12-10) -- `wod.event.v1` and `wod.post.v1` between Events and SCFD (SCFD `tests/Contract/wod.event.v1/`; Events' copy `Events.Tests.Unit/Intake/Contract/`, pinned in `source.json` to an SCFD commit); `wod.listing.v1`/`v2` (SCFD); `wod.events-import.v1` (Ocharo desk, `L9`); `wod.ai.eval-set.v1` (`L9`)

## Developer checklist

Steps only the developer can do -- accounts, registries, GitHub settings, remotes and settings files. otto hands exact commands when each step comes due.

| # | Step | When |
|---|---|---|
| `D1` | Rename the GitHub repos (script from the SCFD `ana` chat), then the 8 orgs in the GitHub UI: `wow-two` → `wod-hq`, `wow-two-{meta,platform,sdk,sdk-beta,kb,apps,games}` → `wod-{same}`; tell otto when both are done | now |
| `D2` | Run [repoint-remotes.sh](repoint-remotes.sh): one `git remote set-url origin` per repo, 72 repos, each checked after the write | now -- the old org names are claimable |
| `D3` | nuget.org → Trusted Publishing: point each policy at the new owner and repo, workflow file unchanged -- `wod-sdk-beta.be` `publish.yml`; `wod-sdk-beta.{identity,events,files,ai,domain-template,scfd,browser,ore}` `publish-packages.yml` (9 policies, user `MaxDev`) | now -- a push to `main` in a renamed repo publishes, and a policy still naming the old repo is expected to refuse it (untested) |
| `D4` | Request a nuget.org package-id prefix reservation for `WoD.` for `MaxDev` | any time |
| `D5` | npmjs.com → Add Organization `wod-beta` (free, public packages) | before `L2` publishes |
| `D6` | Publish the first version of each new npm package by hand from the lane's packed tarball, then add its trusted publisher: `@wod-beta/fe` (`release-fe.yml`), `@wod-beta/fe-{identity,ai,files,events,scfd,sample}` (`publish-packages.yml`) -- `identity` `publish-packages.yml:10-11` records the first version going out by hand | per lane, as tarballs land |
| `D7` | GHCR: after each repo's first image build, match the new package's visibility to the old one; check that the `wod-platform.wheelhouse` environments `dev` and `prod` and the `PUBLISH_PACKAGES` repo variables survived the rename | after each first image build |
| `D8` | Deprecate the old ids once consumers are re-pinned: every `WoW2.*` on nuget.org with its `WoD.*` alternate; `npm deprecate @wow-two-beta/<pkg> "moved to @wod-beta/<pkg>"` for the 8 packages | `#7` |
| `D9` | Renames outside this workspace: `~/.claude/settings.json` auto-mode rule text naming `wow-two-ws` (otto hands a script); the Chrome profile `wow2`; the 27 files under `~/Projects/10x-ws/system/` (skills `browser-work`, `dev-apps`, conventions, hooks `install.py`, `title-origin.py`) and 10x-ws `CLAUDE.md`, `.claude/file-references.md` -- the SCFD `ana` chat swept 9 10x-ws files on `2026-12-10` (uncommitted), keeping live identifiers (the `wow2` CLI, `WoW2.*` ids, allow-rule names, `wow2-hook.sh`) until their lanes rename them | `#6` |
| `D10` | Phase 5 go: every session in the renamed folders closed; run otto's folder-rename script; re-key the git-flags store with `~git_on …` directives for the new folder keys (the store is keyed by `workbench/{org}/{repo}`, so renamed folders read OFF); move the `~/.claude/projects` memory folders and `~/.claude.json` project keys with otto's script | `#8` |
| `D11` | `~commit_on workbench/wow-two-sdk-beta/wow-two-sdk-beta.domain-template` -- the repo has no remote, so no org flag covers it (`L5`); later, to publish `ore` and `browser`: nuget.org policies for `wod-sdk-beta.browser` and `wod-sdk-beta.ore` (`publish-packages.yml`), then repo variable `PUBLISH_PACKAGES=true`, browser first since ore depends on it | commit: now; publish: when wanted |

## Open decisions

- `Q1` In-flight work: other chats hold uncommitted work in `ore` (62 files, 11 unpushed commits), `events` (49), `wow-two-games.engine` (70, 6 unpushed), `.play` (177, 8 unpushed), `wheelhouse` (29), `10x-ven-haven` (60), `ventures.pose-coach` (48), `ocharo-ws` (175, 9 unpushed), `wow-two-sdk-beta.be` (1: `PageApiRequest.cs`); a namespace rename rewrites those same files

- `Q2` The chat project codes `w2` (platform) and `w2g` (games) in `claude-app.md` carry a number; their new codes are the developer's call (`D9`)

## Decisions

- `2026-12-10` the mapping above (developer, SCFD `ana` chat)
- `2026-12-10` the platform is plain WoD with no number anywhere -- no `WoD2`, `Two` or `2` in ids, namespaces, scopes, folders, doc text or tool names; the lowercase `wow2` name goes too (developer, SCFD `ana` chat: "we don't say wow2 now since I was thinking about wow2 as general sites and wow3 as ai boosted sites, now they are the same")
- `2026-12-10` renames outside this workspace go on the developer's checklist (`D9`), never to a lane (developer, relayed by the SCFD `ana` chat)
- `2026-12-10` archived repos (`secrets-vault`, `storage.file`, `harvest-adapters`) get the GitHub rename only; their content keeps the old names unless the developer unarchives one (otto default) -> `## Kept`
- `2026-12-10` client repos keep their old pins (otto default) -> `## Kept`

## Kept

Deliberate old-name references, outside the done-when sweep:

- Client repos owned by other parties: `track-2-transportbrain` (org `National-transport-hackathon`), `ventures.tnis-mintrans`, `nasiya-finance-ws` -- they keep `WoW2.*` pins, which stay restorable as deprecated packages
- Archived repos: `wod-platform.secrets-vault`, `wod-platform.storage.file`, `wod-sdk-beta.harvest-adapters`
- Git history, version-track history, dated history files under `conventions/history/` and `ideas/`
