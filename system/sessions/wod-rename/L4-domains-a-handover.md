*Last updated: 2026-12-10*

# L4 domains-a -- hand-over for consumer lanes and the orchestrator

## State

| Repo | main | be packages on nuget.org | fe on npm | Left |
|---|---|---|---|---|
| `identity` | `4c2fc21` | `11.0.5-beta` (7) | `fe-identity` `0.0.17`, by hand | trusted publisher |
| `files` | `407baf2` | `11.0.3-beta` (6) | `fe-files` `0.0.5`, by hand, tag `fe-v0.0.5` | trusted publisher |
| `events` | `eeacb42` | none: 403 on `...Be.Events.Client` `11.0.3-beta`; next `11.0.4-beta` | `fe-events` `0.0.27`, by hand, tag `fe-v0.0.27` | nuget policy, trusted publisher |
| `ai` | `bddbf16` | none: 403 on `...Be.Ai.Module` `11.0.5-beta`; next `11.0.6-beta` | `fe-ai` `0.0.1`, by hand | nuget policy, trusted publisher |

After the policy fix, rerun only the `be` job (`gh run rerun --job`): events run `48560919392`, ai run `48555910138` (job id from `gh run view --json jobs`). Then add the release line to each version track (`events` `v0.1`, `ai` `v0.3`).

Burned by CI's `fe` job before `D6` was done (`ENEEDAUTH`, nothing published): `fe-v0.0.18` (identity), `fe-v0.0.2` (ai).

A rerun of an old release run fails at the tag push once `main` changed a workflow file; release again with a new backend commit.

Packed up 2026-12-11: the `events` and `ai` open points are in their version tracks (`events` `c20a6cf`, `ai` `9d17b3f`); both be families were still missing from nuget.org.

## What a consumer changes

- ids `WoW2.Sdk.Beta.Be.{Identity,Files,Events,Ai}.*` → `WoD.Sdk.Beta.Be.{...}.*`; `using WoW.Two.` → `using WoD.`; npm `@wow-two-beta/fe-{name}` → `@wod-beta/fe-{name}`; images `ghcr.io/wod-sdk-beta/wod-sdk-beta.{name}/{service}`
- identity: claim types `wt:*` → `wod:*`; `urn:wow-two:error:*` → `urn:wod:error:*`; data-protection purposes renamed (guest cookies and emailed tokens drop once); needs core `11.0.10-beta` entity names (`IEntityWithId`, `IEntityWithCompositeKey`)
- files: unset audience `urn:wod:files:audience-per-issuer`
- events: `wod.event.v1`, `wod.events-import.v1` (L9 Ocharo desk produces it), `urn:wod:events:audience-per-issuer`, calendar `-//WoD//`, UID domain `wod-events`
- ai: eval-set format `wod.ai.eval-set.v1`; HTTP clients `wod-ai`, `wod-ai-images`

## Developer step

- `Ai.Api` `UserSecretsId` renamed; local secrets move once:

```bash
mv ~/.microsoft/usersecrets/wow2-ai-api-7f1c2d4e-5b8a-4c61-9e3f-a0d2b6c1e4f7 ~/.microsoft/usersecrets/wod-ai-api-7f1c2d4e-5b8a-4c61-9e3f-a0d2b6c1e4f7
```

## Old names kept (for `## Kept`)

- all four: `engineering/planning/version-track/**`, `engineering/research/**` (dated analyses)
- files: `engineering/planning/files-integration.md` (closed goal track)

## Follow-up (not done, outside the rename)

- each domain's `publish-packages.yml` header still says the be line is `10.y.z-beta`; it is `11.y.z-beta`
