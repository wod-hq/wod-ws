# WoD rename — inventory

*Snapshot: 2026-12-10*

Line counts of the old names per repo, from `rg --hidden` over each repo (no `node_modules`, `bin`, `obj`, `dist`, lock files). Lanes per [context.md](context.md#lanes). `gh+ghcr` counts org/repo names in `uses:`, GitHub URLs and `ghcr.io` paths; `all` counts every `WoW2|wow-two|WoW.Two|WoW 2.0|Way of Web|wow2` line; `paths` counts files whose path holds an old name.

| Lane | Repo | `WoW.Two` | `WoW2.` | `@wow-two*/` | gh+ghcr | all | paths |
|---|---|---|---|---|---|---|---|
| L1 | `wow-two-sdk-beta.be` | 4258 | 90 | 1 | 15 | 4560 | 1936 |
| L1 | `wow-two-sdk.language.serialization` | 2 | 64 | 0 | 12 | 96 | 28 |
| L2 | `wow-two-sdk-beta.fe` | 0 | 2 | 1029 | 17 | 1855 | 4355 |
| L2 | `wow-two-sdk-beta.ios` | 0 | 1 | 0 | 4 | 341 | 158 |
| L3 | `wow-two-platform.pipelines` | 0 | 0 | 1 | 8 | 32 | 0 |
| L3 | `wow-two-platform.data.transport` | 0 | 8 | 0 | 0 | 8 | 0 |
| L3 | `.github` | 0 | 0 | 0 | 0 | 1 | 0 |
| L4 | `wow-two-sdk-beta.identity` | 2115 | 93 | 234 | 8 | 2585 | 7 |
| L4 | `wow-two-sdk-beta.events` | 1030 | 66 | 137 | 7 | 1452 | 22 |
| L4 | `wow-two-sdk-beta.files` | 795 | 78 | 50 | 10 | 1045 | 6 |
| L4 | `wow-two-sdk-beta.ai` | 557 | 62 | 41 | 6 | 726 | 6 |
| L5 | `wow-two-sdk-beta.scfd` | 5742 | 281 | 434 | 9 | 6716 | 55 |
| L5 | `wow-two-sdk-beta.ore` | 986 | 89 | 0 | 4 | 1125 | 14 |
| L5 | `wow-two-sdk-beta.browser` | 501 | 44 | 0 | 3 | 608 | 5 |
| L5 | `wow-two-sdk-beta.harvest-adapters` | 328 | 33 | 0 | 8 | 403 | 9 |
| L5 | `wow-two-sdk-beta.domain-template` | 120 | 49 | 52 | 6 | 257 | 4 |
| L5 | `wow-two-sdk-beta.product-template` | 36 | 15 | 9 | 1 | 79 | 0 |
| L6 | `wow-two-platform.wheelhouse` | 1046 | 31 | 451 | 38 | 1883 | 1 |
| L6 | `wow-two-platform.secrets-vault` | 118 | 18 | 27 | 0 | 176 | 0 |
| L6 | `wow-two-platform.wheelhouse-canary` | 38 | 12 | 11 | 4 | 79 | 0 |
| L7 | `wow-two-games.play` | 0 | 0 | 53 | 74 | 2263 | 0 |
| L7 | `wow-two-games.engine` | 0 | 0 | 50 | 43 | 520 | 1504 |
| L7 | `wow-two-games.services` | 52 | 8 | 0 | 0 | 82 | 0 |
| L7 | `whiteout` | 0 | 0 | 28 | 0 | 45 | 0 |
| L7 | `10x-venture-whiteout-presets` | 0 | 0 | 0 | 0 | 9 | 0 |
| L8 | `ventures.pose-coach` | 116 | 26 | 58 | 27 | 948 | 0 |
| L8 | `10x-ven-haven` | 568 | 36 | 192 | 0 | 814 | 0 |
| L8 | `10x-ventures` | 1 | 2 | 3 | 0 | 675 | 0 |
| L8 | `10x-ventures-transcript-forge` | 291 | 17 | 292 | 0 | 635 | 0 |
| L8 | `10x-venture-forever-pin` | 252 | 25 | 171 | 3 | 500 | 0 |
| L8 | `ventures.museums-gallery` | 8 | 9 | 306 | 0 | 343 | 0 |
| L8 | `ventures.listing-shelf` | 212 | 13 | 103 | 0 | 336 | 0 |
| L8 | `ventures.tnis` | 164 | 15 | 56 | 0 | 255 | 0 |
| L8 | `ventures.procedure-review` | 122 | 12 | 82 | 1 | 233 | 0 |
| L8 | `ventures.customer-promises` | 129 | 12 | 76 | 1 | 231 | 0 |
| L8 | `ventures.file-watch` | 116 | 12 | 70 | 1 | 215 | 0 |
| L8 | `ventures.config-checker` | 109 | 14 | 77 | 1 | 208 | 0 |
| L8 | `sift` | 120 | 14 | 56 | 1 | 207 | 0 |
| L8 | `ventures.training-seats` | 122 | 12 | 46 | 1 | 191 | 0 |
| L8 | `ventures.podcast-readiness` | 81 | 14 | 79 | 1 | 183 | 0 |
| L8 | `ventures.vendor-renewals` | 85 | 11 | 64 | 1 | 175 | 0 |
| L8 | `ventures.matinee` | 100 | 11 | 41 | 1 | 174 | 0 |
| L8 | `ventures.epub-review` | 60 | 12 | 53 | 1 | 137 | 0 |
| L8 | `ventures.retainer-balance` | 89 | 8 | 28 | 1 | 137 | 0 |
| L8 | `ventures.arcade` | 51 | 13 | 41 | 1 | 121 | 0 |
| L8 | `10x-ventures-prism` | 0 | 0 | 99 | 0 | 108 | 0 |
| L8 | `ventures.surface-pattern` | 23 | 8 | 44 | 1 | 90 | 0 |
| L8 | `ventures.documentation-checker` | 39 | 9 | 31 | 1 | 89 | 0 |
| L8 | `ventures.pbn-studio` | 27 | 11 | 32 | 1 | 86 | 0 |
| L8 | `ventures.hijinx` | 12 | 7 | 39 | 1 | 68 | 0 |
| L8 | `wow-two-apps.med-text-fab` | 21 | 7 | 10 | 0 | 58 | 0 |
| L8 | `wow-two-apps.home-atlas` | 2 | 4 | 10 | 0 | 35 | 0 |
| L8 | `your-pocket-doctor` | 0 | 29 | 0 | 0 | 32 | 0 |
| L8 | `pdf-editor` | 0 | 0 | 0 | 1 | 6 | 0 |
| L8 | `acquisition-explorer-poc` | 0 | 0 | 2 | 0 | 4 | 0 |
| L8 | `trademark-watcher-poc` | 0 | 0 | 0 | 0 | 2 | 0 |
| L8 | `wow-two-apps.meme-world` | 0 | 0 | 0 | 0 | 2 | 0 |
| L8 | `10x-fin-nt` | 0 | 0 | 0 | 0 | 1 | 0 |
| L8 | `labs.home-reno` | 0 | 0 | 0 | 0 | 1 | 0 |
| L8 | `ventures.city-vision` | 0 | 0 | 0 | 0 | 1 | 0 |
| L9 | `ocharo-ws` | 2 | 9 | 9 | 0 | 203 | 0 |
| L10 | `wow-two.standards` | 0 | 0 | 0 | 0 | 20 | 0 |
| L10 | `wow-two.refinement` | 0 | 0 | 0 | 0 | 12 | 1 |
| L10 | `wom-two-ws` | 0 | 0 | 0 | 0 | 5 | 0 |
| L10 | `wow-two-kb.backend-dotnet` | 0 | 0 | 0 | 0 | 1 | 0 |
| L10 | `wow-two-kb.dotnet.framework` | 0 | 0 | 0 | 0 | 1 | 0 |
| L10 | `wow-two.roadmap` | 0 | 0 | 0 | 0 | 1 | 0 |
| R | `track-2-transportbrain` | 135 | 7 | 14 | 0 | 162 | 0 |
| R | `ventures.tnis-mintrans` | 10 | 6 | 5 | 0 | 32 | 0 |
| R | `nasiya-finance-ws` | 0 | 0 | 0 | 0 | 4 | 0 |
| L10 | `wow-two-ws` (workspace, excl. `workbench/`) | 251 | 323 | - | - | 4253 | - |
| L10 | `10x-ws/system` (global conventions, skills, hooks) | - | - | - | - | 43 path refs in 27 files | - |

Repos with no matches (only the GitHub rename): `wow-two-sdk.{ai.nlp,ai.semantic-kernel,language.core,language.linq,package-analyzer,resilience-patterns}`, `wow-two-platform.{comms.infra,contrimap,core.*,data.relational,design-patterns,docs.api,main,storage.*,templates.ai}`, most `wow-two-kb.*`, `wow-two-meta.*`.

Source maps (scratch, 2026-12-10): publish and CI surface, workspace and folder blast radius -- folded into [context.md](context.md) `## Contracts` and `## Developer checklist`.
