# GitHub Packages move

*Last updated: 2026-12-12*

> Every WoD NuGet and npm package publishes to GitHub Packages under the `wod-sdk-beta` org, and consumers restore
> with a `read:packages` token. Chosen 2026-12-11 after eval A: a fresh version restores in 2.5 s (NuGet) and 1.8 s
> (npm), against 234 s on nuget.org -> [eval state](../wod-rename/ian-registry-eval-state-2026-12-11.md).
> Trigger: on 2026-12-10 nuget.org refused the `ai` and `events` pushes (403 for the new `WoD.*` ids), and the
> `identity` verify step timed out after 900 s waiting for nuget.org to index.

Owner: `wod - scfd v0.4 code health · ana`. Inventory of publishers, consumers and Dockerfiles (2026-12-11):
`registry-move/inventory.md` in that chat's scratchpad; its tables feed the steps below.

---

## Facts

- Feeds: NuGet `https://nuget.pkg.github.com/wod-sdk-beta/index.json`; npm `https://npm.pkg.github.com`
- Reads need a token even for public packages; only a classic PAT reads across orgs
- npm scope must equal the owner: `@wod-sdk-beta/*`; `@wod-beta/*` cannot publish there
- Publishing uses the workflow's `GITHUB_TOKEN` with `packages: write`; no secret
- Restoring uses `WOD_PACKAGES_TOKEN`: an org secret (visibility all) in `wod-sdk-beta`, `wod-sdk`, `wod-platform`,
  `wod-apps`, `wod-games`; a repo secret for `sulton-max` repos, set in each one's re-pin lane; the keychain item
  `WOD_PACKAGES_TOKEN` on the Mac
- Free plan: private repos cannot read org secrets, so `browser`, `ore` and `product-template` hold a repo-level
  `WOD_PACKAGES_TOKEN` (set 2026-12-12); rotating the token updates these 3 and the 5 org secrets. The other private
  repos -- `wod-sdk-beta.harvest-adapters`, `wod-sdk.ui.tokens`, `wod-sdk.ui.tailwind`, `wod-sdk.ui.react.core`,
  `wod-platform.secrets-vault`, `wod-apps.meme-world`, `wod-games.engine`, `wod-games.play`, `wod-games.services` --
  need the same repo secret when they move
- The token is the classic PAT `wod-packages-read`, `read:packages` only; it expires 2027-12-31 -- rotate it before
  then by re-running the secret prompt with a new one
- npm scope `@wod-sdk-beta/*` (developer, 2026-12-12); each consumer maps it with
  `@wod-sdk-beta:registry=https://npm.pkg.github.com` in `.npmrc`, so npmjs is never asked for it
- GitHub Packages has no unlist: a bad version is deleted through the API
- Old `WoW2.*` and `@wow-two-beta/*` versions stay on nuget.org and npmjs; a consumer needs the new feed only when it
  re-pins to `WoD.*` / `@wod-sdk-beta/*`

---

## Steps

| # | Step | Who | Status |
|---|---|---|---|
| 1 | Classic PAT with `read:packages`; `admin:org` on the `gh` login; org secrets and keychain item set by one prompt | developer | ✅ 2026-12-12, 5 orgs and keychain |
| 2 | Pilot: `ai` and `events` push NuGet to the GitHub feed and verify there; a `force` dispatch input releases after a failed publish | agent | ✅ 2026-12-12, `Ai` `11.0.6-beta`, `Events` `11.0.4-beta`; the read token lists them |
| 3 | The rest of the NuGet publishers: `be` (core), `identity`, `files`, `browser`, `ore`, `domain-template`; `scfd` stays paused | agent | ✅ 2026-12-12, core `11.0.12-beta` on GitHub; the domain repos publish on their next package change; `domain-template` committed, no remote |
| 4 | WoD consumers: `NuGet.config` mapping `WoD.*` to the GitHub feed, CI env, Docker build secret through `wod-platform.pipelines` -- `ai`, `browser`, `domain-template`, `events`, `files`, `identity`, `ore`, `product-template` -- pilot on `ai` first | agent | ✅ 2026-12-12, all pushed with green CI: `identity` `97d9946` (runs 48875138307, 48875138837, 48875139862); `events` `202ad02` (runs 48875936139, 48875937194, 48875937845); `files` `af5c6e9` (publish-packages 48875501891, docker 48875503117, codeql 48875502526, conformance 48876322380); `browser` `444b123`; `ore` `42631c5`; `product-template` `1b983e8` (run 48875411775 green after rerun); `ai` `8e27f5c`; `domain-template` `8db9da5` (commit only, no remote) |
| 5 | `core-latest.yml` in 8 repos polls the GitHub feed instead of nuget.org | agent | ⬜ `core-latest.yml` in `browser`, `ore` and `files` is unverified; its first run is the nightly |
| 6 | npm: rename to `@wod-sdk-beta/*`, publish `fe` and the domain fe packages there, update their imports -- `fe` pilot first, pushing its rename commit `73b75a95` with it (developer, 2026-12-12) | agent | 🔄 `@wod-sdk-beta/fe` `0.0.89` ✅; `fe-events` published, `fe-files` `0.0.6` |
| 4a | `wod-platform.pipelines` `v0.18.0` (`publish.yml`): optional `WOD_PACKAGES_TOKEN` secret for CI restores and Docker `--secret`; callers in other orgs pass it by name | agent | ✅ 2026-12-12 |
| 7 | Rewrite `docs/package-registries.md` ✅ 2026-12-12; delete the 9 eval probe versions (needs a token with `delete:packages`) | agent, developer | 🔄 docs ✅; probe delete ⬜ |
| 8 | Re-pin lanes (`wheelhouse`, `scfd`, ventures) add the feed when they move to `WoD.*` | lanes | ⬜ |
| 9 | nuget.org trusted-publishing policies for the `Ai` and `Events` package ids; the mirror push returns 403 (`ai` dispatch run 48875824876; mirror job `58134cc`) | developer | ⬜ |
| 10 | npm-mirror scope answer; the catch-up chat relays it | developer | ⬜ |
| 11 | `.claude/skills/create-repo/scaffold.sh` still names `@wow-two-beta/fe`; hub skill file, so it waits for the developer's yes | agent | ⬜ |
