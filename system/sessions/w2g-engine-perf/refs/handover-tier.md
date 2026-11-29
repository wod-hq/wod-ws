# Handover: tier and render items left by iterations 79 and 80

## Session 3 (engine 8188de6 pushed)

- Isolation (gpuiso-s3head.json, HEAD c885cff, load 3.2): medium is not pixel-bound (scene pass at 0.05 still
  3.1-4.6 ms). A no-velocity build (FXAA on every tier, gpu-s3novel.json) cut medium 0.4-0.7 ms (2.2 at spawn).
- Decision (a): a scene pass per layout in Pipeline.ts, temporal (colour, normal, velocity) for TAAU tiers, plain
  (colour, normal) for low and medium; ShaderWarmup.addView compiles every layout in each compile round; every
  priming draw renders each chain the frame does not show (an unshown pass at 0.25 scale). (c) TAAU on medium keeps
  the velocity cost (rejected); (b) a uniform gate cannot skip three's previous-instance/skin vertex work.
- Problem 2 cause: not the DPR drop. The medium GTAO quad's render object decays after the one warm at load
  (gtao.mjs: re-rendering the medium chain at high rebuilds it; then DPR 1/2 and the switch build 0). Redrawing
  every chain in each priming draw fixed it. Disposal source inside three not found.
- Results: diag-s3a.json, 12 first switches, load 2.5-2.7: all 0 builds, 0 pipelines, max 16.8 ms.
  GPU (gpu-s3head-{1,2} vs gpu-s3a-{1,2}, alternated, load 2.7-5.4): high 5.3-6.5 both; medium/high HEAD
  0.66 0.66 0.70 0.71 / 0.63 0.82 0.53 0.74 -> 0.63 0.55 0.49 0.70 / 0.61 0.56 0.50 0.70 (spawn tarn throat crown).
  Crown 4.0/5.7 and 3.8/5.4: at the 0.7 limit, open. Ready 10.51-10.61 -> 10.70-10.73 s.
  Captures captures/{s3head,s3a}, pairs captures/pair-*.png: mean diff 0.13-0.50 of 255, look the same.
- Checks: typecheck 0, lint 0, test 4 972 pass, 1 skipped.
- Next: crown medium (non-pixel cost; try building the plain layout's TierCascades loop for 2 cascades, or the
  rock-face lod2 batches). Problem 3 (first draw 116 ms in a 224 ms load task) not started.

## Session 2 (engine c885cff pushed; stopped at the ~60 tool-call limit)

- Item 1 done except medium: `Environment.applyTier` now sets the live cascade count at once (world systems read a
  stale 0 for one frame after low->high, so visible batches and tiles cast into cascade 1: the 21 builds), and
  `Terrain` adds one hidden caster primer per level on all cascade layers (primed in every cascade: the 3 ultra builds).
  `scripts/diag.mjs` (12 first switches, one per direction; ORDER env) on build-fix1, load 4.29->4.45: all 0 builds
  and pipelines, max frame 16.8, except first high->medium: 1 build + 1 pipeline, `AO | GTAO`, max 33.4.
  GTAO evidence (logs/diag-fix1.log): material version unchanged (2); the stack shows a NEW render object
  (`getMonitor -> getNodeBuilderState -> _createNodeBuilder`); medium's drawing buffer drops 3024->1512
  (maxPixelRatio 1), AO target 455x296 at the warm -> 344x223. Warming at medium's internal scale (tried, dropped)
  did not help, and the taau chain's AO resizes 907->2238 without a rebuild: the canvas resize is the suspect.
  Next: check whether a plain canvas resize at medium rebuilds GTAO; else warm the medium chain at medium's buffer.
- Item 2 not fixed. Before (gpu-head-1/2): medium/high 0.92 0.89 0.76 1.25 (load 3.7-4.3) and 0.66 0.80 0.66 0.78
  (load 6.0-6.2); high 5.4-7.5 ms. Likely cause: velocity at medium (v0.9 i76: up to 4 ms GPU). `scripts/gpuiso.mjs`
  (VIEWS, VARIANTS base,noShadow,tinyScene) is fixed, not run. Option: a uniform-gated velocity node, one key on
  every tier, that skips the previous-position work in the vertex stage while TAAU is off.
- Item 3: padMask 87-92 ms self in the 235 ms first task (profile-head-1/2, d9b1b49) -> out of its top 30
  (profile-fix1, with cbf9dd7); the task is still 224 ms, the first draw's `render` 116 ms inclusive. Not fixed.
- Item 4: `scripts/cloth.sh` (studio flag-bamboo at high, node clock pinned, 240 frames, 74fd8e5 vs HEAD, PNGs in
  cloth/) is written; its queued run was stopped before it started. windTime is stepped at a fixed dt, not pinned.
- Checks: engine typecheck 0, lint 0, test 4 970 pass, 1 skipped (TerrainGraph test skips the primers; new
  TileGeometry test). The other builder's PropVisuals failures no longer show.

## Done (committed and pushed)

- Item 1, probe (play 6c1f7b9 "fix: restarted the tier probe's warm-up on every tier switch"): `AutoQuality.init`
  subscribes to the engine's `quality` event; `MenuTierProbe.restart()` drops the frame that carries the switch and
  restarts the 400 ms warm window (elapsed time excludes the dropped frame). 2 new tests in `AutoQuality.test.ts`.
  Not measured live (`trace.mjs` with PROBE=1 is ready for it).
- Item 4a, `padMask` (engine cbf9dd7 "perf: painted each pad's paving only within its own box"): each pad paints only
  the samples in its own paving box, so cost is the pads' areas, not mask area x pad count. Output is byte-identical
  (new test compares with a brute-force reference). Before 94 ms of `Terrain.init` 122 ms; after not yet profiled.
- v0.9: iteration 80 probe line ticked (engine 0abcb87).
- Checks: engine typecheck 0, lint 0; engine test 4 960 pass, 1 skipped, 2 FAIL in
  `tests/unit/world/zone/PropVisuals.test.ts` (other builder's uncommitted ZoneRuntime.ts work, room lights);
  play typecheck 0, eslint on src/game/quality 0, play test 514/515, 1 FAIL `SceneBudgets.test.ts`
  (fallen-star/tarn-shore and new-test budgets: other uncommitted play content changes).

## Findings (trace-head.json, HEAD d9b1b49, 3024x1964, load 3.65 -> 8.14)

`scripts/trace.mjs` logs each node build's object path and material on a switch.
- First high->medium: 1 build + 1 pipeline, `NodeMaterial:GTAO AO` (the medium chain's GTAO quad), max frame 33.4.
  `Pipeline.warm()` renders the medium chain at the ACTIVE chain's scale, not medium's. Next step: in `warm()`, scale
  each chain by `internalScale(buffer, chain.tier)` as `applyScale` would, then trace again. If it still builds, check
  whether the GTAO material version is bumped by `GTAONode.setup` after the warm draw.
- First high->ultra: 3 builds, `ShadowMaterial` for `terrain/terrain-caster-*` in 3 shadow maps (IDs 105, 109, 113).
  Terrain casters reach new cascades at ultra (layer masks or ranges), and the priming draw did not draw them in those
  cascades. Next step: in the priming draw (`Environment.refreshCascades` / warm-up), have the terrain casters drawn
  in all 4 cascades once (layers on all cascades for the prime). The terrain casters are in src/terrain (mine).
- First low->high (not in the brief's order): 21 builds, 1 pipeline after ready, stall 100.8 ms, all `ShadowMaterial`
  in shadow map 101 for `nature/*:near` batches, terrain tiles and rock-face. Scatter is rebuilt on a tier switch;
  at `low` nothing casts, so the new batches never built their shadow pass. Fix: prime the shadow pass of batches
  built while shadows are off, or keep `castShadow` with 0 live cascades.
- Other switches: 0 builds; ultra stalls 0.9-1.5 s come from ultra's GPU cost headless (33-50 ms frames), not builds.

## Not done

- Item 2 fixes (above), item 3 (medium vs high GPU), item 4b (first draw 119 ms of node builds: the first draw
  happens before `ShaderWarmup.canCompile`; idea: Pipeline hands the warm-up its scene pass target and MRT at
  `build()`, so a compile round can run before the first draw, and the first loading frames draw a small set), item 5
  (cloth capture: the mini studio has wind 0.3 and a wind clock; use `REV=74fd8e5` vs `REV=3943d1e` snapshots and
  `?view=asset&id=flag-bamboo&quality=high` with a pinned clock).
- Background run `scripts/run-before.sh` was still running at hand-off: `gpu-head-{1,2}.json` (high and medium at the
  4 views, the item 3 baseline) and `profile-head-{1,2}.json` (load tasks, item 4 baseline) land in `T`.

## Scripts

`scripts/mkbuild.sh <name> [files]` (REV=<rev> for another engine revision; play's working tree is built with it),
`run-after.sh <name> [files]` (trace, probe trace, GPU x2, profile x2), `gpu.mjs` (TIERS=high,medium),
`trace.mjs`, `profile.mjs <out>`, `pinned.mjs`, `quiet.sh`. Logs in `T/logs`.
