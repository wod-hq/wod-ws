# Handover: engine iteration 80, tier switch

`I` = this folder. Engine `main` was at `74fd8e5`.

## Done

- Commit `3943d1e` (pushed): fix: added wind sway to cloth and plush velocity for taau.
  - `FlagFabric.ts`, `Canvas.ts` (`swayPosition`, so canvas, tarps, camo net and knit too) and `Plush.ts` route their
    sway through `windSwayed`.
  - New tests `tests/unit/assets/materials/{FlagFabric,Canvas,Plush}.test.ts`; the graph-walk asserts in
    `tests/unit/assets/{NetCamoFrame,PlushMaterial,WeightedKnit}.test.ts` now read the offset handed to `windSwayed`.
  - v0.9.md: one [x] line under iteration 76.
  - Checks: typecheck 0, lint 0, engine 4 954 pass and 1 skipped, studio 50. Designer 1 089 of 1 090: the
    `ScatterEditing` erase test timed out at load 7.9 and passes alone in 1.1 s.

## Tier switch (uncommitted, in the working tree; my files only)

- `src/render/Pipeline.ts`: one scene pass and one MRT (output, normal, velocity, plus weather when enabled) on every
  tier. One post chain per structure (`low`; `medium`; `high` and `ultra` share one), built at `init` and kept. A
  `quality` event only picks a chain and sizes it. Chains not yet drawn render once in the first priming draw
  (`engine.warmup.onPrimeDraw`).
- `src/render/TierCascades.ts` (new): a `CSMShadowNode` built for 4 cascades. The live count and the last live cascade
  are uniforms, so a tier changes them without a shader change.
- `src/render/Environment.ts`: one key light for the life of the shadow settings, `castShadow` always on. A tier sets
  the live cascades and the map size (`applyTier`). Cascades past the live count stop refreshing. The priming draw
  refreshes all 4 and sets their layer masks.
- `tests/unit/render/TierSwitch.test.ts` (new): 5 tests, all pass with the render suite (24).

## Measurements

- Scripts are in `I/scripts/`. Snapshots (`snap-before` = HEAD `3943d1e`; `snap-after` = HEAD plus the 3 render
  files) build to `I/build-{before,after}`.
- `run-switch.sh <label>` writes `I/switch-<label>.json` (debug) and `I/switch-<label>-probe.json`
  (`autoQualitySample=1`): 12 switches across medium, high and ultra at 1512×982, DPR 2.
- `run-rest.sh` then runs the after switches, `gpu.mjs` (4 views on `high`, 2 runs a build) and `pinned.mjs` captures
  (every tier at spawn and sightline-crown) into `I/captures/{before,after}`. Logs are in `I/logs/`.

## Not mine; changes for the owner

- Room lights live in `src/world/runtime/ZoneRuntime.ts`, which the iteration 79 builder owns. The change:
  - At `:588` and `:618`, keep `light.visible = true` and hide by `light.intensity = 0`.
  - At `:604`, `movePropLights` skips `!light.visible`; it should skip intensity 0 instead.
- The auto-quality probe lives in play (`apps/web/src/game/quality/AutoQuality.ts`), which the same builder owns.
  `MenuTierProbe` should drop the frames after its own `setQuality`, for example by restarting its warm window on the
  engine's `quality` event. Today its 400 ms warm-up absorbs a switch of 100 ms or less, but not a rebuild of 0.3–1.8 s.

## Result

- Commit `d9b1b49` (pushed, on top of the other lane's `adf105d`): perf: switched tiers without recompiling lit
  materials. It ticks iteration 80 item 1 and adds 3 [x] lines with the numbers below. Items 2 (room lights) and 3
  (probe) stay open, because both live in the other lane's files.
- Switches, 12 a run at 3024×1964:
  - before (load 3.2–6.4): stall 200–350 ms, plus 5.3 s and 11.1 s once; builds 59–71, pipelines 9–44 per switch
  - after (load 3.3–5.7): stall 0.2–1.1 ms, builds 0, pipelines 0
  - Remainders, cause not traced: the first switch to `medium` makes 1 build, 1 pipeline and one 33–100 ms frame; the
    first to `ultra` makes 3–4 builds with no stall. My guess is the per-tier terrain and scatter rebuild (other lane).
- GPU after submit on `high`, 4 views, 2 runs each (`I/gpu-*.json`): 5.4–6.6 ms before, 5.3–6.3 ms after.
- Ready: 11.64–11.73 s before, 11.66–11.76 s after (one 17.1 s run at load 5.7).
- Captures: `I/captures/{before,after}` and side by side in `I/captures/pairs-{spawn,sightline-crown}.png`. Mean change
  0.08–0.62 of 255; every tier looks the same.
- Checks: typecheck 0, lint 0, engine 4 959 pass and 1 skipped, studio 50, designer 1 090.
- Not measured: `medium` and `low` GPU after the change. Both now write the normal and velocity targets and carry the
  4-cascade shader, so check AS-14 (`medium` ≤0.7 of `high`).
