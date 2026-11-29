# Check: engine iterations 76 (`f26a474`) and 77 (`9ce9169`)

Checked 2026-11-29 05:00–05:33 (+05). `C` = `/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/01f46cbe-a128-41c1-acea-61177a10163b/scratchpad/phase1/check-76-77`.

**Setup.**
- `C/snap` is `git archive f26a474` (the whole repo). The root `node_modules` is a symlink to the engine's, as the builders did it.
- `apps/{studio,designer}/node_modules` are copies of the apps' relative symlinks, so `@wow-two-games/engine` resolves inside the snapshot. The builders' plain symlink resolved it into the working tree.
- `C/snap-77` is `git archive 9ce9169`, wired the same way. I used it for 77's own test count.
- `C/build` is the play game (play `ba3bb9f` + 51 dirty files, as the builders had it). Every `@wow-two-games/engine[/…]` import resolves into `C/snap` through `C/scripts/build.mjs`.
- The build log says `886 modules from the snapshot; 0 from the engine working tree`.
- The builders' i77 alias, `build-iso.mjs:17`, `/^…engine\/([a-z]+)$/`, misses `world/document`, `world/plan`, `assets/recipes` and `assets/geometry`. In their i77 builds those subpaths came from the working tree.
- I copied the counter scripts to `C/scripts` and changed only the output folder. My own probes are `newinst*.mjs`, `sizes.mjs` and `tiles.mjs`.
- `uptime` load averages:
  - tests: 6.29 → 8.32
  - views-1: 3.75 → 4.20, with another lane's headless Chrome in 11 of the 2 s samples
  - views-2: 4.17 → 3.69, no other Chrome
  - isolation: 3.24 → 4.68
  - walks: 3.4–5.2
- Other lanes (steam captures, `walk78.mjs`) shared the GPU during w1–w4. The GPU ms below are secondary evidence.

## Iteration 76 — Internal resolution

| # | [x] line | Verdict |
|---|---|---|
| 76.1 | fixed internal budget, TAAU, sizes, ultra, adaptive, medium 0.7 FXAA | **pass** |
| 76.2 | GTAO + bloom at half internal, bloom 5 → 4 | **pass** |
| 76.3 | terrain distance/tier branches, 6.5–7.4 → 5.6–6.7 ms | **pass** (secondary) |
| 76.4 | tests 4 924 / 1 skipped, 13 new; studio 50; designer 1 090; tsc + lint | **pass** |
| 76.5 | 4 views GPU numbers; medium 0.43–0.56 of high; live rAF | **fail** |
| 76.6 | 4 views before/after, mean change 0.6–2.1, only steam differs | **fail** |

**76.1 pass.**
- Command: `BUILD=check node C/scripts/sizes.mjs`. Output: `C/sizes-check.json`, `C/logs/sizes.log`.
- Output tail (all values seen at runtime):
  - `high` at DPR 2: canvas 3024x1964, scene pass 1814x1178, TAAU input 1814x1178 and output 3024x1964, `antialias: taau`.
  - `high` at DPR 1.5: canvas 2268x1473, scene pass 1814x1178. The internal size is the same whatever the DPR.
  - `medium`: canvas 1512x982, scene 1058x687 (0.7 a side), `fxaa`.
  - `ultra` at DPR 2: 2237x1453, which is 3.25 Mpx, at most 3.3.
- Code:
  - `snap/.../src/core/Quality.ts:113` `internalScale`
  - `src/render/Pipeline.ts:401-404` `rtt` + `taau` in place of `traa`
  - `Pipeline.ts:177` adaptive clamp 0.6–1
  - `Quality.ts:54,63` medium 0.7, no TAA
- Gap: the sub-claim "with TAAU its velocity cost 1–2 ms CPU and up to 4 ms GPU" rests only on the builder's `i76/probe-medium2.json`. I did not re-measure it.
- Note: the decision (`decision/engine-decision.md:150`) planned `medium` at ~0.7 with TAAU. `medium` ships with FXAA. The track line says so.

**76.2 pass.**
- Command: the same `sizes.mjs`.
- Output tail:
  - `high` at DPR 2: AO target 907x589 (scale 0.3, half of 1814x1178).
  - Bloom `_nMips 4`, targets 907x589 / 453x294 / 226x147 / 113x73. The fifth stays 1x1 with tint `0,0,0`.
  - `medium`: AO 529x344, bloom 529x343 …
- Code:
  - `Pipeline.ts:84-86` (`BLOOM_SCALE 0.5`, `BLOOM_MIPS 4`)
  - `Pipeline.ts:320-321`, `Pipeline.ts:392-393` (private `_nMips` set before setup; three `BloomNode.js:170,329,370` loop on it)
  - `Quality.ts:60,76`
- `high` AO went from 0.75 of the buffer to 0.5 of the smaller internal size. That is declared.

**76.3 pass (secondary).**
- Code check: every branch in `src/terrain/Material.ts:230-246, 279-281, 286-290, 296, 421-423` gives the same value as before where it skips (I hand-checked each `If`). The one real change is triplanar planes under 1–2 % weight fading to 0 (`PLANE_MIN`, `:146,232`), as declared.
- Isolation command: `C/scripts/quiet-iso.sh`. It runs the i76 `probe.mjs` (high, 4 views, 1512x982 DPR 2) on `C/build` and on `C/build-nobranch` (f26a474 with `Material.ts` from 9ce9169), alternating.
- Output tail, r1 medians, without → with:

| view | without (ms) | with (ms) |
|---|---|---|
| spawn | 6.7 | 6.2 |
| tarn | 6.6 | 5.6 |
| throat | 6.3 | 5.9 |
| crown | 6.2 | 5.3 |

- Overall 6.2–6.7 → 5.3–6.2 ms, within 10 % of the claim.
- r2 had disturbed samples (9.6–11.6 ms) but kept the direction at tarn and crown.
- Files: `C/iso-*.json`.

**76.4 pass.**
- Commands in `C/snap/.../wow-two-games-engine`: `node node_modules/typescript/bin/tsc --noEmit`, `node node_modules/eslint/bin/eslint.js .`, `node node_modules/vitest/vitest.mjs run`. Per app: `vue-tsc --noEmit` and `vitest run`.
- Output tail:
  - tsc exit 0; eslint exit 0; studio and designer vue-tsc exit 0.
  - `Test Files 365 passed (365) · Tests 4924 passed | 1 skipped (4925)`.
  - studio `50 passed`.
  - designer `1088 passed | 2 skipped (1090)`.
- The 13 new tests: `Quality.test.ts` has 10 `it`, `InternalResolution.test.ts` has 3.
- The 2 designer skips come from the snapshot's location: `apps/designer/tests/unit/designer/domain/CatalogIndex.test.ts:251,265` `skipIf` there is no sibling play repo. That file is untouched by 76/77.
- No test was skipped or deleted in either commit: I grepped `skip|only|todo` in the diffs and listed deleted files; both came back empty.
- Logs: `C/logs/{tsc-root,lint,tsc-studio,tsc-designer,test-root,test-studio,test-designer}.log`.

**76.5 fail.**
- Command: `C/scripts/quiet-views.sh views-{1,2} medium,high`, which runs the i76 `views-native.mjs` at 1512x982 DPR 2 on `C/build`.
- Output tail, GPU after submit, views-1 / views-2:

| view | `high` (ms) | `medium` (ms) | medium ÷ high |
|---|---|---|---|
| spawn | 6.3 / 6.2 | 3.9 / 3.6 | 0.62 / 0.58 |
| tarn | 5.6 / 5.8 | 3.3 / 3.0 | 0.59 / 0.52 |
| throat | 5.9 / 6.0 | 3.8 / 3.2 | 0.64 / 0.53 |
| crown | 5.4 / 5.3 | 3.8 / 3.8 | **0.70 / 0.72** |

- Live rAF is 16.7/16.8 with 0 frames over 33 ms on both tiers. That part matches.
- Gaps:
  - The claimed ratio range 0.43–0.56 does not reproduce: it is 0.52–0.72.
  - At Crown Rocks `medium` is ≥0.70 of `high` in both runs.
  - The claimed `high` crown 9.3 ms does not reproduce (5.3–5.4). The claim's low 0.43 ratio rests on that number.
  - Files: `C/views-1/views-*.json`, `C/views-2/views-*.json`.

**76.6 fail.**
- Commands:
  - `python3 i76/scripts/compare.py i76/before-final i76/after-final C/compare-builder` → 0.60–2.12 (matches the claim).
  - The same against my capture → 0.67–2.32.
  - Run-to-run noise, `before-final` vs `before-r3` → 0.03–0.65.
- Gap: thin trees lose detail on `high`. At spawn the birch's twigs across the snowfield vanish, and the upper trunk fades. The mountain edge behind it turns stair-stepped, with a smeared patch around the trunk.
  - It shows in `i76/after-final/high-spawn.png` and in my own `C/views-1/high-spawn.png` at x 1450–1850, y 300–750.
  - In `i76/after-r4` the twigs are faint.
  - `before` has them sharp in every run.
  - Crops: `C/crops/high-spawn-twigs.png`, `C/crops/high-spawn-twigs-mine.png`, `C/crops/high-spawn-twigs-r3r4.png`.
- `medium` keeps the same dithered twigs as before (`C/crops/medium-spawn-twigs.png`).
- The other views (pass-throat, pocket-tarn trees and ice, crown distant trees) are only slightly softer (`C/crops/*`).
- Cause in scope: the 2.14 Mpx TAAU input (`Quality.ts:71`, `Pipeline.ts:401-404`) replaced the 3.34 Mpx (2268x1473) TRAA input.
- The fainter Crown steam is known and left out.

## Iteration 77 — Shared instancing

| # | [x] line | Verdict |
|---|---|---|
| 77.1 | aSurface/aDetail; >8 vertex buffers 0 of 651; new instance of drawn part 0 builds | **pass** |
| 77.2 | writeBuffer pass-x3 186 calls 0.03 MB; spawn 177 | **fail** (rule; numbers pass) |
| 77.3 | one matrix update a frame; cached tiles out of graph; CPU in `frame()` 5.1 ms | **pass** |
| 77.4 | LodInstances ranges: 90 s walk writeBuffer 300 calls 0.3 MB | **pass** |
| 77.5 | tests 4 924 / 1 skipped; studio 50; designer 1 090; tsc + lint | **fail** (count) |
| 77.6 | A2 walk node builds 24; spikes ≥50 ms 0; 5 views look the same | **pass** |

**77.1 pass.**
- Command: `BUILD=check node C/scripts/shared.mjs`.
- Output tail: `instancedMeshes 651, drawn 273, over: 0, newInstances 12, newInstanceNodeBuilds 0`.
- Command: `node C/scripts/newinst3.mjs 6`. It runs the game's own `AssetLibrary.instantiate` with the drawn build's id, params and seed, 6 m in front of the camera, with the drawn part's shadow state.
- Output tail: `drawnRecipes 27, shownAlreadyDrawn 13, buildsOnDrawnPairs 0`.
- Code: `src/assets/SurfaceAttributes.ts:15-20`, `AssetLibrary.ts:89,281`, `materials/Common.ts` (`aWear…aDrip` read from `aSurface`/`aDetail`).

**77.2 fail (rule; numbers pass).**
- Command: `BUILD=check node C/scripts/calls.mjs` (high, 1920x1080).
- Output tail:
  - pass-x3: `writeBuffer 184.5/frame, 0.029 MB` (30 112 B).
  - spawn: `175.8/frame, 0.028 MB`.
  - Both within 10 % of the claim.
- Gap: Systems now allocate every frame. The rule is "allocate nothing per frame": `snap/CLAUDE.md:42`, `engineering/architecture/architecture.md:135`.
  - `queueRange` calls `addUpdateRange` (`src/assets/UploadRanges.ts:44`), which pushes a new `{start,count}` (three `BufferAttribute.js:191`). three clears the ranges after each upload (`WebGPUAttributeUtils.js` `clearUpdateRanges`), so every call allocates again.
  - Called every frame from:
    - `src/fx/Particles.ts:313-315`: 3 per live pool per frame
    - `src/world/runtime/ZoneRuntime.ts:711→727`: one per awake dynamic body per frame
    - `src/destruction/PropDebris.ts:283-285` (driven per frame by the System at `PropHitEffects.ts:319`)
  - Before the change these used `DynamicDrawUsage`, with no allocation in engine code.

**77.3 pass.**
- Command: `BUILD=check node C/scripts/gpu.mjs`.
- Output tail: `pass-x3 cpuMs 4.0` (frame(), median of 40), `spawn 3.3`. This is at least as good as the claimed 5.1.
- Command: `BUILD=check node C/scripts/tiles.mjs`.
- Output tail: `tileMeshesInGraph 266 = drawnTiles 266, hiddenTileMeshesInGraph 0, nodesWithMesh 445, autoUpdateBetweenFrames true`.
- Code: `src/core/Engine.ts:469-470` (one `updateMatrixWorld`, flag restored in `finally`), `src/terrain/Terrain.ts:426,433-436,678`.

**77.4 pass.**
- Command: `BUILD=check node C/scripts/walk.mjs w1..w4` (high, 1080p, 90 s, A2 route).
- Output tail: `writeBuffer 300.6/0.303 MB, 299.4/0.273, 299.1/0.271, 299.2/0.267`.
- Code: `src/assets/LodInstances.ts:360-372` (`queueSlots`, `RANGE_GAP 4` at `:26`).

**77.5 fail (count).**
- Commands: as in 76.4, in `C/snap-77` (9ce9169).
- Output tail:
  - `Test Files 363 passed (363) · Tests 4911 passed | 1 skipped (4912)`
  - studio `50 passed`
  - designer `1088 passed | 2 skipped` (the same environment skips)
  - tsc, vue-tsc ×2 and eslint all exit 0
- Gap: the line claims engine 4 924 at iteration 77. At 9ce9169 the count is 4 911. 4 924 includes 76's 13 tests: the builder's `i77/test.log` ran in the shared working tree. Every test passes.

**77.6 pass.**
- Command: as in 77.4.
- Output tail:

| walk | node builds | spikes ≥50 ms | >33 ms | other headless Chrome (of 20 samples) |
|---|---|---|---|---|
| w1 | 24 | 18 | 649 | 18 |
| w2 | 24 | 2 | 98 | 8 |
| w3 | 24 | 5 | 107 | 7 |
| w4 | 24 | **0** | 8 (p99 16.8) | 9 |

- Every spike is 50.0–50.1 ms with 0 node builds. The builder's own after-walks had 22, 10, 4 and 0 spikes; the line reports the quiet one.
- Views: I compared `i77/views/before`, `before-2` and `after` myself (PIL difference):
  - studio cargo, barrels and character: mean 0.00, at run-to-run noise
  - game-spawn: 0.36 vs noise 0.34
  - game-pass-x3: 1.98 vs noise 1.26. The excess is the tree shadow moved by sun time (`C/crops/i77-pass-x3-shadow.png`).
- Birch twigs and shrubs are intact (`C/crops/i77-*`).

## Phase 1 exits

| Exit | Verdict | Evidence |
|---|---|---|
| GPU ≤12 ms at every `high` view, 3024x1964 | **pass** | views-1/-2 `high` 5.3–6.3 ms, buffer 3024x1964, scene 1814x1178 (76.5 command) |
| `medium` ≤0.7 of `high` | **fail** | sightline-crown 3.8/5.4 = 0.70 and 3.8/5.3 = 0.72; others 0.52–0.64 (76.5 command). Cause in scope: `Quality.ts:54-63` medium at 0.7 a side still costs 3.8 ms there |
| `writeBuffer` ≤0.5 MB and ≤400 calls a frame at pass-x3 | **pass** | 184.5 calls, 0.029 MB (77.2 command) |
| no `Node.build` for a new instance of an already drawn recipe | **pass** (part level) | 0 builds for the 12 copies of drawn parts (`shared.mjs`) and for the 13 drawn parts re-instantiated through `AssetLibrary` (`newinst3.mjs`) |

Note on the last exit:
- A new instance at a level or shadow pass not yet drawn still builds. `newinst3` placed every drawn recipe at 6 m and saw 26 builds, all on parts never drawn before. Examples: `tree-birch-bare:lod0:*` 3 in the shadow pass; `shrub-juniper:lod0:needle-card` 1 in the main pass.
- Under a strict recipe-level reading this exit fails. Files: `C/newinst-check.json`, `C/newinst2-check-6m.json`, `C/newinst3-check-6m.json`.

Verdict: 5 fail (76.5, 76.6, 77.2, 77.5, exit `medium` ≤0.7).
