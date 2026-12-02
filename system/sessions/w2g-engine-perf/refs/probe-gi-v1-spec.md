# Probe GI v1 -- build spec

*Last updated: 2026-12-02*

Build spec for one baked probe grid on Kettle Cut, written 2026-12-02 by an Opus `xhigh` agent from reading source; nothing was run, so every cost is unmeasured. Hand it to a Sonnet `xhigh` builder, then a fresh `checker`. Why this build and the other upgrades: [realism-analysis.md](realism-analysis.md). Paths: `three/` = engine `node_modules/three/` (0.187.0), `E/` = engine `src/`. Line cites are the agent's reading at engine `15dc992`.

## Behaviour per tier

- One shader variant, tier-independent. The grid exists only when the World's `environment.probes` is set and `engine.backend === 'webgpu'`. It is added in `Environment.init`, before any lit material builds, and stays until dispose. Every lit material therefore has the same variant on every tier.
- `low`, and every tier while the bake runs:
  - box parked at `PARK = 1e6`, `intensity = 0`, `probeBlend.enabled = 0`
  - the grid node's `If(inside)` is false, so the 7 atlas fetches are skipped (`three/examples/jsm/tsl/lighting/LightProbeGridNode.js:154-167`)
  - blend weight is 0, so hemisphere and IBL look exactly as today
  - GPU delta ~0 (estimate: one uniform-coherent branch plus ~15 ALU per lit pixel)
- `medium` / `high` / `ultra`, once baked:
  - box live, `intensity = probes.intensity`, `enabled = 1`
  - inside the box: hemisphere x (1 - w), and IBL diffuse is replaced by `mix(ibl, probe, w)`
  - outside the box w = 0, so nothing changes; specular IBL (`radiance`) is untouched
  - cost 0.2-0.5 ms on `high` (estimate, from the analysis)

Add or replace: three adds.

- The grid writes `context.lightProbeIrradiance` (`LightProbeGridNode.js:162-175`).
- `LightsNode.setupLights` adds it to `irradiance` after every light node (`three/src/nodes/lighting/LightsNode.js:339-349`).
- The hemisphere adds to `irradiance` (`HemisphereLightNode.js:81`); `scene.environment` adds to a separate `iblIrradiance` (`EnvironmentNode.js:101-109`); `PhysicalLightingModel.js:786-812, 877-895` turns both into indirect diffuse.
- Adding the grid as-is counts the sky twice. A global cut in `Environment.apply` (`:272-281`) is wrong: it darkens everything outside the box. The fix is per pixel, in a `LightsNode` subclass (API below).
- Hook point: `LightingModel.start` runs `setupLights`, then `indirect` (`three/src/nodes/core/LightingModel.js:16-24`). `renderer.lighting` is a public field (`Renderer.js:339`) whose `createNode()` builds the `LightsNode` (`Lighting.js:71-73`).

MRT, TAAU, GTAO and weather:

- GTAO multiplies the final colour once, in post (`E/render/Pipeline.ts:~524`), never inside the material. The probe term is occluded once, like IBL today.
- Material `aoNode`s also multiply indirect diffuse (`PhysicalLightingModel.js:927`). The terrain's `skyShade` (`E/terrain/Material.ts:713-718`, sky exposure at 64 / 256 m) duplicates the probes' large-scale sky occlusion, so v1 fades `skyShade` by (1 - w).
- The velocity and weather MRT outputs (`Pipeline.ts:466-485`) are untouched. The probe term is static and smooth, so TAAU history is unaffected.
- Precipitation is a Lambert material (`Precipitation.ts:293`) and receives the probe through the non-physical branch.

## Files

Engine, under `E/` unless marked:

- `render/ProbeVolume.ts` (new, no three import, server-safe): `probeResolution`, `nextSliceCount`, `liftedY`, `PARK`, `MAX_PROBES = 8192`.
- `render/ProbeLighting.ts` (new): `probeBlend` uniforms, `probeWeight()`, `ProbeLightsNode`, `ProbeLighting`, `installProbeLighting(renderer)`.
- `render/ProbeGrid.ts` (new): `LiftedProbeGrid extends LightProbeGrid` (overrides `getProbePosition`), plus `ProbeGrid` (state, bake light, slice job).
- `render/Environment.ts`:
  - install the lighting and add the grid in `init` (`:169-182`); `setLook` in `apply` (`:224`); `probes.applyTier` in `applyTier` (`:359`)
  - a slice in `update` (`:184-204`), after `apply` and the IBL bake; `probesStale` in `set` (`:137-141`); drop `probes` in `reset` (`:149`); cleanup in `dispose`
  - new `bakeProbes()`, `probeStats`, `probesStale`
- `render/Settings.ts`: `ProbeSettings` and `EnvironmentSettings.probes?` (after `bounce`, `:219`).
- `core/Quality.ts`: `readonly lightProbes: boolean` (`low` false, the others true).
- `terrain/Material.ts:715`: `skyShade = ...mul(0.55).mul(float(1).sub(probeWeight()))`.
- `render/index.ts`: export `ProbeGrid`, `ProbeLighting`, `probeWeight`, `ProbeSettings`, `ProbeBakeStats`.
- `world/document/Codec.ts:~282`: validate the optional `environment.probes` with `probeResolution` (min < max per axis, spacing > 0, count <= 8192).
- `tests/unit/render/ProbeGrid.test.ts` (new); add cases to the Codec and Quality tests.
- `engineering/architecture/architecture.md`: one paragraph in the rendering section on the probe grid and its no-build tier rule.

Play:

- `packages/content/worlds/kettle-cut.json`: add `environment.probes` (block below).
- `apps/web/src/game/Game.ts`: `bakeLighting()` passes the include roots and `groundAt: terrain.sampler.heightAt`.
- `apps/web/src/game/Boot.ts:117-118`: `await game.bakeLighting()` immediately before `game.engine.markReady()`.

## API and types

```ts
// Settings.ts. Box and spacing are read once at init (atlas size is fixed); intensity and fade are live.
export interface ProbeSettings { box: { min: [number, number, number]; max: [number, number, number] }; spacing: number;
  intensity: number; fade?: number /* default spacing */; far?: number /* 80 */; faceSize?: number /* 8, multiple of 4 */;
  clearance?: number /* 0.5 */ }
// ProbeVolume.ts
probeResolution(box, spacing) -> { res: [nx, ny, nz]; total; center; size }  // ceil(size/spacing) per axis; RangeError if total > 8192 or size/spacing <= 0
nextSliceCount(prev, lastMs, budgetMs, max) -> multiple of 8 in [8, max]       // lastMs 0 -> max; else round8(prev * budget / lastMs)
liftedY(y, ground, clearance) -> Number.isFinite(ground) ? Math.max(y, ground + clearance) : y
```

```ts
// ProbeLighting.ts
export const probeBlend = { min: uniform(vec PARK), max: uniform(vec PARK), fade: uniform(4), enabled: uniform(0) }
export const probeWeight = () => /* 0 outside or disabled; smoothstep over `fade` from the 4 sides and the top; 0 below min.y */
class ProbeLightsNode extends LightsNode { setupLights(b, nodes) { for (const n of nodes) n.build(b)
  const c = b.context, p = c.lightProbeIrradiance; if (p === undefined) return; const w = probeWeight().toVar('probeWeight')
  if (c.lightingModel instanceof PhysicalLightingModel) { c.irradiance.mulAssign(w.oneMinus()); c.iblIrradiance.assign(mix(c.iblIrradiance, p, w)) }
  else c.irradiance.assign(mix(c.irradiance, p, w)) } }      // Phong/Lambert read only `irradiance` (PhongLightingModel.js:89-91)
export class ProbeLighting extends Lighting { createNode(l = []) { return new ProbeLightsNode().setLights(l) } }
```

- Why the IBL path: `iblIrradiance` and the probe share units. Unit radiance gives E = pi both ways (`EnvironmentNode.js:101` x pi; `getShIrradianceAt.js:10` uses 0.886227 x 4 pi x 0.282095 = pi). It also feeds multi-scatter specular, as IBL does now.
- `ProbeGrid` surface: `grid`, `bakeLight`, `baked`, `stats`, `applyTier(q)`, `setLook(s?)`, `beginBake({ include, groundAt, keyLight, sky, sliceMs })`, `step(renderer, scene)`, `dispose()`.
- Probe placement: `LiftedProbeGrid.getProbePosition` calls super, then `target.y = liftedY(...)`. three calls it for every capture (`LightProbeGrid.js:752`).
- Leak control: three has none beyond a half-spacing normal offset and clamping to edge texels (`LightProbeGridNode.js:70-75`); there is no visibility test. The v1 fallback is the lift: buried probes capture from just above the ground; the shader still interpolates at the regular grid positions.
- Shader key: the grid is a `Light`, registered through `registerNode` (`LightProbeGrid.js:921`). Every builtin light's `id` and `castShadow` enter `LightsNode.customCacheKey` (`LightsNode.js:154-189`); intensity, box, priority and blend are uniforms (`LightProbeGridNode.js:123-143`). So intensity 0 or a parked box builds nothing, while removing the grid, or adding any new `Light` object, rebuilds every lit material. Invisible objects, lights included, are skipped (`StandardDrawingPipeline.js:184, 201-203`).
- Bake light: its own `DirectionalLight`, `castShadow`, kept in the scene with `visible = false`. Ortho shadow fitted to the box: half-size 1/2 x the box size + `lightMargin`, `mapSize` 1024, `shadow.camera.layers.mask = 1 | (0b1111 << SHADOW_CASCADE_LAYER)` so the terrain's cascade casters are included (`Environment.ts:40-46`).
- Why a bake light: Kettle Cut's key light is a `DirectionalLight` with `TierCascades` CSM (`Environment.ts:335-351`); three swaps out only `SunLight` (`LightProbeGridUtils.js:21-27`). CSM cascades fit the main camera (`CSMShadowNode.js:158-160, 512+`) and pick a cascade by the capture camera's `positionView` (`TierCascades.ts:71`). Shadow distance is 88 m (`kettle-cut.json`), so most capture fragments would read as unshadowed. A persistent bake light keeps one light-set identity during capture: {bakeLight, hemisphere, grid `_bounceGrid`} (`LightProbeGrid.js:690-718`).

Kettle Cut block (play `worlds/kettle-cut.json`):

```json
"probes": { "box": { "min": [-76, -3.5, -56], "max": [76, 20.5, 56] }, "spacing": 4, "intensity": 1, "far": 80 }
```

- 38 x 6 x 28 = 6,384 probes (computed). XZ box = play area; Y = raster min - 0.5 to raster max + ~9.5. The raster spans x -115..116, z -90..91, heights encoded -3..11 (`kettle-cut.json` `terrain.rasters`).

## Order of operations

Load:

1. Game constructs `Environment(world.environment)` (`Game.ts:236`).
2. `engine.add(environment)` (`Game.ts:486`), which comes before terrain, nature and zone (`:487-500`).
3. `init`: `installProbeLighting(renderer)` if not already installed; then add the hemisphere, grid, `bakeLight` and its target. The grid starts parked.
4. The load-time warm-up compiles every lit shader with the grid already in the light set.
5. Boot: `game.start()` or `terrain.settled()`, plus zone placed and the weather's first step (`WeatherRuntime.init` -> `step(0)`).
6. `await game.bakeLighting()` runs one slice per frame in `Environment.update` and resolves when done.
7. `markReady()` (`Boot.ts:118`) -> `warmLoad` -> ready.

Tier switch:

1. `setQuality` emits `quality` (`Engine.ts:194-198`).
2. `Environment.applyTier` (`:359`) calls `probes.applyTier(q)`.
3. `live = baked && q.lightProbes && settings.probes`; it writes the box (park or live), `intensity`, and `probeBlend.min/max/enabled`.
4. Uniforms only, so 0 builds.

Slice state, inside one `update`, in `try/finally`, restored before the frame's draw:

- key light `visible = false`; `bakeLight` takes the key's colour, intensity and direction and becomes visible.
- `sky.discMask = 0`, so the sun disc is not baked as indirect (same trick as `Environment.ts:312, 319`).
- `probeBlend.enabled = 0`.
- every top-level scene child that is not a Light and not in `include` is hidden: camera and view model, characters, FX, precipitation, impostors, socket glows.
- `renderer.setMRT(null)`; three's bake does not save MRT.
- after the slice, re-park the box: `bake()` calls `updateBoundingBox` (`LightProbeGrid.js:593`).

## Bake plan

- Bounces: `bounces: 0`, one pass. `bounces > 0` throws unless the call covers the whole grid (`LightProbeGrid.js:578-582`), so it cannot be sliced. Captured surfaces keep hemisphere and IBL (enabled = 0), which approximates later bounces.
- Per call: `grid.bake(renderer, scene, { start, count, cubemapSize: faceSize, near: 0.05, far, bounces: 0 })`. Ranged calls publish into the live atlas, which stays parked until the bake is done.
- Renders: 8 probes x 6 faces per capture render (`PROBES_PER_BATCH`, `:39, :219`); 6,384 / 8 = 798 capture renders + 798 SH quads (computed). Per call: 3 scene traversals (`:627, :632, :636`), one bake-light shadow render (`needsUpdate`, `:643`), and at least 7 x nz + padding repack quad passes (`:811-856`). Few, large calls are cheapest.
- Blocking: yes. Each call encodes synchronously on the main thread; GPU work is async with no readback (`:363`). Capture shaders get their own build per material, because the `ArrayCamera` count is in the render key (`RenderObject.js:1022`, `Camera.js:89`). They build synchronously during the first slices, counted as `loading`.
- Budget: the first slice is 8 probes (absorbs the builds); then `nextSliceCount(prev, lastMs, sliceMs = 100, total)`. Basis: `context.md` tracks load tasks over 100 ms. Slices run behind the loading screen whether or not a warm-up compile is in flight (MRT guarded).
- Ready target: bake <= 1.2 s, to stay within +1.5 s of the 10.7-10.8 s baseline (`context.md`). Build step 1 measures `stats` on Kettle Cut. If over target: spacing 6 gives 26 x 4 x 19 = 1,976 probes and 247 renders (computed); if still over: `far` 60.
- Memory (computed from three's formulas): atlas 38 x 6 x 210 texels x 8 B = 383 KB, x2 with the bounce snapshot; batch target 216 x 6,384 x 16 B = 22.1 MB (`:285-291`), module-private, kept for the page's life.
- Re-bake triggers, v1: World load (a new Game / Environment builds a new grid) and an explicit `bakeProbes()` before ready or in tools. A `BAKED_GROUPS` patch after the bake only sets `probesStale`; Kettle Cut weather is static (`{frost, snow}`).
- Re-bake, v2: automatic on sky, sun or weather change, using a staging grid plus `copyTextureToTexture` into the live atlas (as `:708`) so no partial bands show; plus a capture-pass warm-up and split sun / sky grids.

## Unit tests

`tests/unit/render/ProbeGrid.test.ts`, stand-in engine as in `TierSwitch.test.ts`.

- `probeResolution`:
  - Kettle Cut box, spacing 4 -> res [38, 6, 28], total 6384, center [0, 8.5, 0], size [152, 24, 112]
  - same box, spacing 6 -> [26, 4, 19], total 1976
  - box 400 x 24 x 400, spacing 4 -> throws `RangeError` naming 60000
  - spacing 0, or min.x >= max.x -> throws
- `nextSliceCount`:
  - (8, 0, 100, 6384) -> 6384 (lastMs 0 gives `max`)
  - (64, 200, 100, 6384) -> 32
  - (64, 50, 100, 6384) -> 128
  - (8, 400, 100, 6384) -> 8
  - every result is a multiple of 8, or `max`
- `liftedY`: (2, 5, 0.5) -> 5.5; (9, 5, 0.5) -> 9; (2, NaN, 0.5) -> 2.
- `ProbeGrid` state:
  - fresh -> `grid.resolution` (38, 6, 28), `grid.position` (0, 8.5, 0), box min.x >= 1e6, intensity 0, `probeBlend.enabled` 0
  - `markBaked`, then `applyTier(QUALITY.high)` -> box equals the settings box, intensity 1, enabled 1
  - `low` -> parked, 0, 0; then `medium` and `ultra` -> live; `high` before baked -> parked
  - `grid.id` and `castShadow` unchanged across all of these
- Lift: `groundAt` = 10 everywhere -> `getProbePosition(0, 0, 0).y` = 10.5.
- Bake job (inject `bake(start, count)` and `now()`):
  - ranges tile [0, 6384) with no gaps or overlap
  - key light `visible`, `discMask` 1, hidden roots and MRT all restored after each slice, including when `bake` throws
- Misc:
  - `new ProbeLighting().createNode([])` is a `ProbeLightsNode`
  - `QUALITY.low.lightProbes === false`, the other three true
  - Codec accepts the Kettle Cut block and rejects the three bad cases above

## Checks

Clean snapshots, quiet machine (`quiet4.sh`), both VMs stopped, no game page open; scripts in [scripts/check-78-80/](scripts/).

- Static: engine `tsc --noEmit`, `eslint .`, `vitest run`; play web `vue-tsc --noEmit`, `eslint .`, `vitest run` (commands as in `checks.sh`). Pass: exit 0, new tests green.
- Builds after ready: `BUILD=after node walk78.mjs`, on Stillwater and with `SCENARIO_ID=<kettle-cut scenario>`. Pass: `afterReady` and `warm` both {0, 0}.
- Tier switches: `I76_BUILD=<dir> node diag.mjs out.json` (12 first switches) on both Worlds. Pass: `[0 x 12]`.
- GPU: `VARIANTS=base TIERS=high node gpuiso.mjs`, before and after.
  - Stillwater views: spawn, pocket-tarn, pass-throat. Kettle Cut views: (0, 0), (-62, 0), (0, -9.4), all new.
  - Pass: median GPU delta <= 0.6 ms per view.
- Ready: `readySeconds` from `navigate()`, 3 runs before and after. Pass: Kettle Cut median <= +1.5 s; Stillwater <= +0.1 s (estimate: no bake there).
- Bake stats: `__game.environment.probeStats` reports probes, slices, total ms, max slice ms and load-time builds; record them in `context.md`.
- Look: `pnpm shot` before and after at the 3 Kettle Cut views, plus one shot at a cliff foot. Opus judges leaks, seams at the box edge and overall brightness.

## Recommended decisions

The spec's picks, not yet shown to the developer except where noted.

- 0 bounces instead of the analysed 1: `bounces: 1` cannot be sliced (`:578`), so it would be one multi-second task. This changes the analysis.
- No automatic re-bake in v1: flag only, since Kettle Cut weather is static. v2 with staging.
- Bake on `low` too, so a later switch up needs no bake after ready.
- `probes.intensity` 1, then tune by eye; today's look has ambient 0.26 plus IBL 1.15 (`kettle-cut.json`).
- Fade the terrain `skyShade` inside the box in v1. Keep `gullyShade` and the assets' `aoNode = vis` (`Common.ts:191`).
- Spacing 4 m and `far` 80 m, unless build step 1 measures over 1.2 s.
- WebGL2 backend: no grid.

## Not read or verified

- Nothing was run: bake time, capture build count and GPU cost are all unmeasured.
- Sky drawn per sub-camera is inferred from `Background.js:87-105` (camera uniforms switch to arrays for an `ArrayCamera`, `Camera.js:89`), not run.
- A render during an in-flight `compileAsync` was not traced; the fallback is to skip frames while `warmup.isCompiling`.
- Whether terrain casters on layers 24-27 cover the whole box for the bake light.
- Whether `PhysicalLightingModel` is exported in the `three/webgpu` typings.
- The Vitest alias for bare `three`: `LightProbeGridUtils.js:1` imports bare `three`; the app preset aliases it (`vite/preset.mjs:20`), `vitest.config.ts` was not read.
- Kettle Cut: the scenario id; whether the play area really is 150 x 110 at (0, 0) (inferred from clearings at x +-62, z 32); whether the raster's -3..11 are real heights or encoding bounds.
- Zone and stream readiness before the bake on the non-autostart path; accessor names for the scatter and stream roots (`ScatterRuntime.ts:289`, `ZoneStreaming.ts:168` `pool.root`).
- The 8,192 probe cap comes from the WebGPU spec's default `maxTextureDimension2D`, not from three's device request.
- The arena match caps the render at 1920 x 1080 (`Game.ts:235`), so a 3024 x 1964 run on Kettle Cut measures the capped size.
