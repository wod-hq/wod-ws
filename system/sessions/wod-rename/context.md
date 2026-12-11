# WoD rename — track

*Last updated: 2026-12-11*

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
- 🔄 #3 Phase 1 -- core: `L1` be done (`WoD.Sdk.Beta.Be` `11.0.10-beta`, now `11.0.11-beta`; serialization pushed, no publish workflow); `L3` pipelines done; `L2` fe and iOS renamed and packed, waiting on the first npm publishes (`D6`) -- state 2026-12-11
- 🔄 `L2` core-fe detail, 2026-12-11 evening: `WoDSdkBetaIos` `0.0.10` is released (`807204a`, CI green); `@wod-beta/fe` `0.0.88` is on npm (`npm view`); fe commit `73b75a95` in `wod-sdk-beta.fe` is **unpushed** (full Linux gate and fresh review passed 2026-12-10)
  - next: confirm `D6`'s trusted publisher on `@wod-beta/fe` (`wod-sdk-beta/wod-sdk-beta.fe`, `release-fe.yml`; no "D6 done" relay reached `L2`) → `git fetch`, push fe `main` → `release-fe` publishes `0.0.89`; the React `release.yml` stays disabled
  - renamed beyond `## Mapping`: default theme `wow` → `wod`, key `wow-color-mode` → `wod-color-mode`; consumer renames are in each repo's `MIGRATION.md` (fe `0.0.88`, iOS `0.0.10`)
  - sweep leftovers are history only: both `MIGRATION.md`, fe version track `v0.1`, 4 SHA-pinned permalink paths in `toast-notifications.md`
- 🔄 #4 Phase 2 -- domain SDKs: `L5` renamed and committed (ore and browser unpublished, `D11`); `L4` waits only on Events and AI, whose nuget.org policies still name `WoW2.*` ids; both wait on the package registry choice (`registry-eval` chat) -- state 2026-12-11; lane chats `L1`, `L3`, `L5` and otto archived 2026-12-11
- ⬜ #5 Phase 3 -- consumers: `L6` platform, `L7` games, `L8` apps and ventures, `L9` Ocharo
- ⬜ #6 Phase 4 -- workspace text and config: `L10`
- ⬜ #7 Old-name deprecations (`D8`)
- 🔄 #8 Phase 5 -- local folder renames (`D10`): the developer's go 2026-12-11 (relayed by `10x - ai setup · otto`); the first dry run refused on 12 processes in the old folders (3 Claude chats, 5 Warp tabs, the ocharo `shoot-review` server); otto archives the other chats under the workspace, keeping SCFD, ore and whiteout -> `## Phase 5 run`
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

- ✅ `Q2` The chat project codes `w2` (platform) and `w2g` (games) became `wod` and `wodg` (developer, 2026-12-11) -- `claude-app.md`, `desktop-layout.md` and `title-origin.py` `BASE` switched, uncommitted in 10x-ws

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

## Phase 5 run

Prepared `2026-12-11` for `D10`; nothing has been run. The script is [rename-folders.sh](rename-folders.sh): bash, `set -euo pipefail`, dry run by default, `--apply` is the only flag. Its dry-run output of `2026-12-11` was saved to `/private/tmp/claude-501/s/903715223554/scratchpad/wod-phase5-dryrun.txt` (scratch; a reboot may clear it -- rerun the dry run). Every count below is from that dry run unless it says "scan": a scan is a read-only count of the same day that the script does not print. This section keeps the old paths on purpose until the run is done; do not sweep it.

### Developer's steps

1. Close every Claude chat whose folder is under `.../engineering/wow-two` -- the preflight blocks only on `claude` and its `disclaimer` wrapper, since a moved chat keeps writing its transcript and `~/.claude.json` under the old path; shells and servers there (Warp tabs, the ocharo `shoot-review` server) only print a `note`, because they follow the moved folder (developer, 2026-12-11: "Yes, relax it"). The dry run of 2026-12-11 ~18:45 listed 8 Claude chats (16 processes) and 5 other processes. Run the move from a chat outside the workspace, `10x - ai setup · otto`. Also close the Rider, WebStorm and DataGrip windows on these folders. Close other Claude sessions too if you can: `~/.claude.json` is shared and the script rewrites it in one short step. Then open a new terminal at `~`, not a tab restored into the workspace.
2. Dry run, from `~` (it prints the plan, the preflight and the follow-ups, and changes nothing):
   ```
   cd ~
   W=/Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws
   bash "$W/system/sessions/wod-rename/rename-folders.sh"
   ```
   Expect `DRY RUN: preflight clean; --apply would do 83 folder renames, 6 projects folder(s) and the ~/.claude.json rewrite` and exit status 0. On the first dry run (the one that fed this section) the preflight had one blocker, the 20 processes above; each blocker prints as `BLOCK`. Read the three `NO ORIGIN` names (below) and the `83`; the count is 82 if lane `L7` has already `git mv`d `wow-two-games-engine`, because the script finds its folders at run time.
3. Apply, from `~`: `bash "$W/system/sessions/wod-rename/rename-folders.sh" --apply`. It repeats the preflight and refuses on any blocker. It renames deepest first with plain `mv`, then the `~/.claude/projects` folders, then `~/.claude.json` (backup `~/.claude.json.bak-<timestamp>`, `jq` into a temp file, `mv`). On a failure it stops and prints how many renames are done: do not rerun, hand the output to the orchestrator. On success it prints `DONE: the workspace is now .../engineering/wod/wod-ws` and the follow-ups below.
4. Follow-ups, in the new workspace `.../engineering/wod/wod-ws`:
   - Git flags (first chat in the new workspace; send each line as its own message, in this order):
     ```
     ~git_off all *
     ~git_on commit,push org:ocharo-hq org:sulton-max org:wod-apps org:wod-games org:wod-hq org:wod-kb org:wod-meta org:wod-platform org:wod-sdk org:wod-sdk-beta
     ~git_on commit workbench/wod-sdk-beta/wod-sdk-beta.domain-template
     ~git_status *
     ```
     The script rebuilds the first three from the flags it reads through the engine's `status` command, so use the list its run prints, not this copy, if they differ. This replaces the `D10` remark that renamed folders "read OFF": see "Flags" below.
   - Workspace `core.hooksPath`: the workspace `.git/config` points it at an absolute path under the old workspace, so git would find no hooks. Check with `grep -n hooksPath "$W/.git/config"` before the move, then in the new workspace `git -C <new W> config core.hooksPath <new W>/.git/hooks` (the developer's own terminal; Claude never runs `git config`).
   - `~/.claude/settings.json` (`D9`): 6 auto-mode rule lines name `wow-two-ws`; otto hands the script.
   - Warp: re-save any tab or launch configuration that opens in the old folders.
   - Absolute paths: `~/Projects/10x-ws/system`, `W/.claude/launch.json` and `W/scripts` are text edits for `D9` and lane `L10`; the per-repo counts below say which repos still hold the old absolute path.
   - Not covered by the script: Claude desktop session records, `claude_desktop_config.json`, `ccd-session-presets.json`, `~/.claude/scheduled-tasks`, the `githubRepoPaths` key of `~/.claude.json`, IDE recent-project lists.
5. Check: open Claude in `.../engineering/wod/wod-ws`, run `~git_status *`, then `git status` in the workspace and in two repos.

### Folder count (dry run 2026-12-11): 83

| Kind | Count | New name from |
|---|---|---|
| repo folders under `workbench/wow-two*/` | 72 | the repo name in `git remote get-url origin` (69); the mapping rule `wow-two-{org}.{x}` → `wod-{org}.{x}` (3, flagged `NO ORIGIN`) |
| nested codebase folder `wow-two-games.engine/engineering/codebase/wow-two-games-engine` | 1 | the mapping row → `wod-games-engine` (not a repo; its origin names the parent repo, so the origin rule does not apply) |
| org folders `workbench/wow-two*` | 8 | the GitHub owner of the origins of the repos inside (`wow-two` → `wod-hq`, `wow-two-{x}` → `wod-{x}`) |
| `wow-two-ws` | 1 | its origin → `wod-ws` |
| `.../engineering/wow-two` | 1 | the mapping row → `wod` |

- `NO ORIGIN` (named by the rule): `wow-two-apps.home-atlas` → `wod-apps.home-atlas`, `wow-two-apps.med-text-fab` → `wod-apps.med-text-fab`, `wow-two-sdk-beta.domain-template` → `wod-sdk-beta.domain-template`. No folder under `maxs-projects/` or `mfts-projects/` is renamed; their own names stay.
- Already renamed by lanes with `git mv`, so absent from the plan: the codebase folders `wod-sdk-beta-be`, `wod-sdk-beta-fe`, `wod-front-beta-sdk`, `wod-sdk-beta-ios`. Still old, lane `L7`: `wow-two-games-engine`.
- Left alone on purpose: 4 folders named `wow-two*` under `ocharo-ws/.local/migration-2026-09-29/` (backup mirrors of the old absolute paths, evidence only); the two `.github` repos inside `wow-two` and `wow-two-platform` keep their names and move with their org folders.
- Every target was free (0 `target already exists` blockers); the order is deepest first, 8 org folders longest name first, then `wod-ws`, then `wod`.
- Claude state: 6 `~/.claude/projects` folders renamed (encoding `/` and `.` → `-`, read from the existing names); 1 left alone, `-private-tmp-claude-501--Users-...-wow-two-wow-two-ws-<id>-scratchpad`, because it is a `/private/tmp` scratch session that merely embeds the old name; 6 `~/.claude.json` `projects` keys rewritten, 0 collisions. `~/.claude.json` also keeps `githubRepoPaths` → `wow-two-sdk-beta/wow-two-sdk-beta.scfd` (1 entry, scan), which the script does not touch.

### Flags (dry run 2026-12-11)

The git flags are keyed three ways, per `W/.claude/hooks/commit_permission.py` (code read; the flags themselves only through the engine's `status` command, never the store file): the workspace default; each organization by the lowercase owner of the repository's `origin` (`org:<owner>`); and each repository override by its folder path inside the workspace (`workbench/{org}/{repo}`), which wins over its org. The origin-keyed org flags already follow the new owners: all 8 `org:wod-*` read ON/ON, plus `org:ocharo-hq` and `org:sulton-max`, default OFF/OFF. Only 1 repo override exists, `workbench/wow-two-sdk-beta/wow-two-sdk-beta.domain-template` (commit ON, `D11`), so after the move that one repo reads OFF unless re-keyed. But the store also records the workspace's absolute path and `valid_store` requires it to equal the engine's own location, so moving the workspace makes the whole store invalid: every flag reads OFF, orgs and default included, until a `~git_off` directive resets it. That is why step 4 starts with `~git_off all *` and re-enables 10 orgs and 1 repo.

### Follow-up counts (dry run 2026-12-11; scan = read-only scan, not printed by the script)

| Place | Count |
|---|---|
| `~/.claude/settings.json` | 6 lines hold `wow-two`, 0 hold `/wow-two` (auto-mode rule text, `D9`) |
| `~/.claude/hooks` | a symlink to `~/Projects/10x-ws/system/hooks`; its 2 lines (`install.py`) are counted under `system` |
| `~/Projects/10x-ws/system` | 17 files, 39 lines with `/wow-two`; top: `sys-browser/sys-browser-ws-wod.md` 16, `sessions/style-eval/data/runs/2026-12-02/judge/12.md` 4, `sys-browser/sys-browser-archive.md` 3, `hooks/install.py` 2, `conventions/history/git-2026-11-20.md` 2; 8 of the 17 hold the full absolute path (scan) |
| `~/.warp` | 0 lines with `/wow-two`; 0 launch configuration files |
| `.claude/launch.json` under `W` | 1 of 7 files: `W/.claude/launch.json`, 7 lines with the absolute path, 37 with `wow-two` (relative `workbench/wow-two-*` working directories); the 2 copies under `ocharo-ws/.local` are backups and not counted |
| docker compose | 52 files scanned (scan); 0 bind mounts with the old path; 1 file, `10x-ven-haven/engineering/deployment/docker-compose.local-identity.yml`, has 2 comment lines naming `wow-two` |
| `W/scripts` | 6 files, 46 lines with `/wow-two`; 9 files, 90 lines with `wow-two` in any form (`active.sh` 17, `release/test_library.py` 51, `release/library.py` 8, `clone-all.sh` 5, `setup.sh` 3, `restructure-workbench.sh` 3, 3 more with 1 line); 0 with the absolute path |
| files per repo holding the absolute old path `/engineering/wow-two` | 15 repos in all (scan); top 10 from the dry run: `W` itself 57 (one is `rename-folders.sh`), `wow-two-games.play` 14, `ocharo-ws` 11, `ocharo-platform` 8, `ocharo-marketing` 5, `10x-fin-nt` 5, `ventures.pose-coach` 5, `wow-two-apps.med-text-fab` 3, `10x-ventures` 2, `wow-two-apps.home-atlas` 1 |
| workspace `core.hooksPath` | 1 repo, `W` (scan of the `.git/config` of 75 repos) |
| not covered | Claude desktop app: 61 session files in `claude-code-sessions` and 13 in `local-agent-mode-sessions` hold the old path (scan); `claude_desktop_config.json` 4 lines and `ccd-session-presets.json` 2 lines (scan); `~/.claude/scheduled-tasks` 2 files (scan); `~/.claude.json` `githubRepoPaths` 1 entry |
