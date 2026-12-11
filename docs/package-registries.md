# Package registries

*Last updated: 2026-12-12*

> Every WoD NuGet and npm package lives on GitHub Packages under the `wod-sdk-beta` org. Workflows publish with the
> built-in `GITHUB_TOKEN`; every restore reads with the classic PAT behind `WOD_PACKAGES_TOKEN`. Reads need a token even
> for public packages, and only a classic PAT reads across orgs.

## Feeds

| Ecosystem | Feed | Id pattern |
|---|---|---|
| NuGet | `https://nuget.pkg.github.com/wod-sdk-beta/index.json` | `WoD.Sdk.Beta.Be*` (core), `WoD.Sdk.Beta.Be.<Domain>.*` |
| npm | `https://npm.pkg.github.com` | `@wod-sdk-beta/*` |

- The npm scope must equal the owner, so `@wod-beta/*` cannot publish there.
- Each npm consumer maps the scope with `@wod-sdk-beta:registry=https://npm.pkg.github.com` in `.npmrc`, so npmjs is
  never asked for it.
- `@wod-sdk-beta/fe` `0.0.89` is the first npm version; the first core NuGet version on GitHub is `11.0.12-beta`.

## Publishing

| Repo | Publishes |
|---|---|
| `wod-sdk-beta.be` (core) | `WoD.Sdk.Beta.Be*` |
| `ai`, `events`, `identity`, `files`, `browser`, `ore`, `domain-template` | `WoD.Sdk.Beta.Be.<Domain>.*` |
| `fe` | `@wod-sdk-beta/fe` |

- A workflow pushes with `GITHUB_TOKEN` and `permissions: packages: write`; no secret and no registry account exist.
- GitHub Packages has no unlist: delete a bad version through the API; deleting it breaks any pin to it.
- Re-release after a failed publish with `gh workflow run publish-packages.yml -f force=true` in a domain repo; core
  releases on any dispatch.

## Restoring

Every restore reads with `WOD_PACKAGES_TOKEN`.

| Where | Setting |
|---|---|
| `NuGet.config` | credential `%WOD_PACKAGES_TOKEN%` for the feed |
| `.npmrc` | `//npm.pkg.github.com/:_authToken=${WOD_PACKAGES_TOKEN}` |

### CI

- `WOD_PACKAGES_TOKEN` is an org secret (visibility all) in `wod-sdk-beta`, `wod-sdk`, `wod-platform`, `wod-apps` and
  `wod-games`; a repo in another account sets it as a repo secret.
- `wod-platform.pipelines` `v0.18.0` takes it as an optional secret; a caller in another org passes it by name.

### Docker

- A Dockerfile reads it with `RUN --mount=type=secret,id=wod_packages_token,env=WOD_PACKAGES_TOKEN`; the pipeline
  passes the secret to `docker build` as `--secret`, so no layer or build arg holds it.

### Local

- The token sits in the keychain item `WOD_PACKAGES_TOKEN` and is exported from `~/.zshrc`.

## Token rotation

- The token is the classic PAT `wod-packages-read`, scope `read:packages` only, expiring 2027-12-31.
- Rotate before then: create the new PAT, re-run the secret prompt to refresh the 5 org secrets and the keychain item,
  then revoke the old one; a lapsed token fails every restore with `401`.

## Legacy packages

- Old `WoW2.*`, `@wow-two-beta/*` and `@wod-beta/*` versions stay on nuget.org and npmjs and still restore from there.
- A consumer adds the GitHub feed only when it re-pins to `WoD.*` or `@wod-sdk-beta/*`.
