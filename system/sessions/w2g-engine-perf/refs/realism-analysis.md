# Realism at a reliable 30-40 fps -- analysis

*Last updated: 2026-12-02*

How close to realism the game can get when the frame budget is 25-33 ms, and which upgrade to build first. Read-only analysis by an Opus `xhigh` agent on 2026-12-02 (engine `15dc992`, play `54386c3`, three `0.187.0`); no new captures or GPU runs, because the developer was playing. Saved from the agent's report (its own file write was refused). Code lines are the agent's reading at those SHAs; 4 claims were spot-checked in three's source (`LightProbeGrid`, `GodraysNode`, `SSRNode`, `builtinAOContext` exist; the engine has no frame cap at `Engine.ts:376`), the rest are unchecked. Every number is tagged measured (source) or estimate (basis).

## Sources

| Tag | What | Conditions |
|---|---|---|
| `ISO` | GPU isolation, region A/B: `phase1/region-b/iso2.json` (quiet, load 4.4-5.3), `iso.json`, `findings.md` | 2026-11-30, engine `8188de6`, `high`, buffer 3024x1964, scene 1814x1178. Fields: `gpu` (GPU after submit), `busy` (busy-GPU estimate), `cpu` (`frame()`). The scratchpad copies are temporary |
| `V09` | engine `planning/version-track/v0.9/v0.9.md`, iteration 76 | 4 Stillwater views, DPR 2 |
| `CHK` | [check-76-77-report.md](check-76-77-report.md) | |
| `M1` | [measure-report.md](measure-report.md) | before Phase 1, headless 1080p |
| `ED` | [engine-decision.md](engine-decision.md) section 4 (budgets are guesses) | |
| `CW` | [control-and-webgpu.md](control-and-webgpu.md) | |
| `TR` | 5 traces from the room server's `/debug/traces`, 2026-12-02 | Kettle Cut, `high`, DPR 2, 1512x982, Chrome 158 |
| `CTX` | [../context.md](../context.md) | |

Paths: engine `src/...`, play `apps/web/src/...`, three `node_modules/three/...`.

## Renderer today

Frame, one render path (`render/Pipeline.ts:122-138`):

- Scene pass at the internal resolution. The MRT holds colour, view normal, velocity (TAAU tiers) and a weather layer (`:463-489`).
- GTAO multiplies the whole lit colour, direct sun included (`:506-524`, multiply at `:523`). Radius 0.6 m, intensity 0.8 (`:179-181`).
- Analytic height and distance fog: one sun lobe, sky-haze aerial perspective, far fade, weather fog. Applied in post, ignores shadows (`render/Post.ts:94-148`).
- Fixed exposure uniform, no adaptation (`Pipeline.ts:356, 526`).
- Bloom at half size, 4 mips (`:92-94, 529-538`).
- TAAU to the buffer (`:540-548`); FXAA or SMAA on non-temporal tiers (`:560-568`).
- Weather composite, AgX tone map, sRGB, then a grade (contrast, saturation, tint, vignette, dither) (`:550-558`, `Post.ts:172-181`).

Tiers (`core/Quality.ts:37-101`):

| | low | medium | high | ultra |
|---|---|---|---|---|
| Internal budget | 1.2 Mpx | 1.1 Mpx | 2.14 Mpx | 3.3 Mpx |
| AA / upscale | FXAA | FXAA | TAAU | TAAU |
| Sun shadows | none | 2 x 1024^2 | 3 x 2048^2 | 4 x 2048^2 |
| GTAO scale | off | 0.35 | 0.5 | 1.0 |
| Scatter range | 120 m | 200 m | 320 m | 480 m |

- The internal size is independent of DPR (`Quality.ts:115-119`), times an adaptive 0.6-1 scale.
- Arena matches cap the buffer to 1920x1080, shadows to 1024^2 and stable shadow refresh to 30 Hz (`game/Game.ts:235-239`, `core/Engine.ts:357-368`). On the panel that is a ~1663x1080 buffer rendered 1:1 on `high` (estimate; the canvas size was not traced).
- `AutoQuality` is tuned for 60 fps (`game/quality/AutoQuality.ts:1-5`): it lowers the scale above 20 ms smoothed, raises it at 17.5 ms, and the menu probe keeps a tier at p90 <= 18 ms.

Lighting:

- One `DirectionalLight` with `TierCascades` (a CSM built for 4 cascades, live count as a uniform) and `PCFShadowMap` (`render/Environment.ts:172-173, 329-374`, `render/TierCascades.ts:21-107`). Far cascades refresh at half rate or `stableShadowHz` (`Environment.ts:441-448`).
- Ambient is a `HemisphereLight` with uniform ground bounce plus a sky PMREM at 256 (`Environment.ts:272-281, 306-323`). It is the same everywhere: no sky occlusion, no bounce off lit snow, no local reflections.
- Props carry per-vertex baked AO (`assets/materials/Common.ts:39-41, 191`).
- Lamps come from `world/runtime/LightPool.ts`, beams from `render/FogBeam.ts`.

Materials and effects:

- Props are procedural `MeshStandardNodeMaterial` (`Common.ts:1-8, 137-195`). Snow roughness is fixed at 0.78 (`:178`). "Sparkle" is +-8 % albedo noise (`:173`), not a glint; there is no translucency.
- Terrain: 4-layer splat with triplanar detail, band-limited by screen footprint (`terrain/Material.ts:1-13, 204-217`). The scope puts far faces "right at the band limits" (`:210-211`).
- Ice and water reflect only the sky (`terrain/Water.ts:1-4, 74, 95`).
- Far trees are dithered impostors, 8 azimuths x 2 elevations (`world/runtime/Impostors.ts:1-12, 75`).
- Falling snow is GPU flakes with a roof mask (`render/Precipitation.ts:1-17`, `render/SnowCover.ts:1-14`). Particles are CPU-moved instanced balls (`fx/Particles.ts:1-10`). No breath vapour.

Cost per pass, `high` at the panel (timestamps are non-additive, `M1`; only isolation deltas add):

| Item | GPU ms | CPU ms | Tag |
|---|---|---|---|
| Whole frame, 4 Stillwater views | 5.3-6.6 (one run 9.3) | | measured `CTX`, `CHK`, `V09` |
| Whole frame, region A/B | gpu 6.3-8.0; busy 9.1-10.2 (up to 13.0 noisy) | frame() 3.8-4.7 | measured `ISO` |
| Post + sky + TAAU, scene emptied | 3.6-5.6 | | measured `ISO` tinyScene |
| Scene geometry | 1.5-3.3 | | derived (base minus tinyScene) |
| Nature | 1.1-3.9 | 0.4-1.0 | measured `ISO` |
| GTAO 0.5 | 0.2-0.8 (1.7 once) | ~0 | measured `ISO` |
| Bloom | ~0 | ~0 | measured `ISO` |
| TAAU vs FXAA | TAAU no dearer | | measured `ISO` |
| 3 shadow cascades | ~0 | 1.0-2.5 | measured `ISO` noShadow |
| Plain terrain material | ~0 | | measured `ISO`, `CTX` |
| `medium` | 3.2-4.0 | | measured `V09` |
| `ultra` now (3.3 Mpx) | ~9-16 | | estimate (`high` x 1.54 pixels, plus GTAO at 4x pixels) |
| `ultra` before Phase 1 (5.94 Mpx) | 27.9-39.5 | | measured `ED` |

- Fixed full-screen work dominates the frame; shadows cost CPU, not GPU.

## Visible gap at 30-150 m

Based on the code plus the renders `s12-post-day.jpg`, `s12-relay-yard-day.jpg` and `sc-forest-edge-night.jpg` (2026-11-17/18, before Phase 1). Ranked by perceived realism:

1. Indirect light: spruce turn into black cut-outs on moonlit snow; canopy, sheds and gullies get open-sky ambient; soldiers are not darkened by where they stand. Not capped by geometry.
2. Reflections: a tarn is flat navy with no cliff mirrored; metal and glass reflect sky indoors. Not capped.
3. Contact and AO: grey halos in full sun (`Pipeline.ts:523`); the radius is too small for tree or hut scale; no sun contact shadows. Not capped.
4. Exposure and grade: no eye adaptation entering forest or huts, or when scoping onto snow. Not capped.
5. Volumetrics: the fog is good, but there are no shadowed shafts. Not capped.
6. Snow response: no glints, crust looks like powder. Strong at 0-30 m, weaker beyond. Partly capped (drift shape is geometry).
7. Shadows: uniform PCF penumbra; arena 1024^2 at 30 Hz. Not capped.
8. Sharpness: 2.14 Mpx upscaled 1.67x per side; through the scope far terrain sits at its band limits. Partly capped.
9. Vegetation: flat needle masses, no translucency. Capped by silhouettes and density.
10. Weapons and characters: not read.
11. Particles and motion: no breath vapour; pans strobe at 30-40 fps without motion blur.

The low-poly geometry caps silhouettes and 0-10 m micro detail. Items 1-5 are not capped.

## Frame budget

| Target | ms | 120 Hz vsyncs | 60 Hz vsyncs |
|---|---|---|---|
| 60 | 16.67 | 2 | 1 |
| 40 | 25.0 | 3 (even) | 1.5 (judder) |
| 33.3 | 30.0 | 3.6 (judder) | 1.8 (judder) |
| 30 | 33.33 | 4 (even) | 2 (even) |

- Cap to 40 fps on 120 Hz panels and 30 fps on 60 Hz panels. The engine has no cap: `Engine.ts:376` runs `setAnimationLoop`. ProMotion variable refresh in Chrome is untested.
- The simulation stays at a fixed 1/60 s step, up to 5 sub-steps (`Engine.ts:135`).
- "Reliable" means: p99 interval <= target; 0 frames >= 2x the target per 90 s outside load; steady GPU <= target / guard. Quiet runs showed 1.5-1.8x slowdowns lasting 4-15 s (`CTX`).
- Guard ceilings: /1.8 gives 13.9 ms at 40 fps and 18.5 ms at 30 fps; /1.25 (if the VMs caused the slowdowns, estimate) gives 20.0 and 26.7 ms.

The developer's play (`TR`, 77,508 frames, Kettle Cut arena, `high`):

- 95.7-99.9 % of frames per trace are under 12 ms (all traces: 99.06 %). The game holds 120 Hz; the 8.4-12 ms bucket is vsync jitter.
- 0.14 % of frames are >= 25 ms and 0.10 % >= 50 ms.
- Per trace, share under 12 ms and share >= 25 ms: `mx5vbi9u` 99.90 % and 0.04 %; `mx5qwi1w` 95.7 % and 0.36 %; `mx5q16kz` 99.1 % and 0.30 %; `mx5py62f` 97.9 % and 0.15 %; `mx5qur9i` 97.2 % and 1.27 %.
- The tail is CPU hitches, not GPU: `SoundCues.update` 633 ms, `RemotePlayers.update` 68 ms, main-thread prop builds (`container-shipping lod0` 97 ms), 99-149 programs at load.

Headroom, GPU ms (from `ISO`, `V09`):

| Tier | Now | 40 fps / 1.8 | 40 fps / 1.25 | 30 fps / 1.8 | 30 fps / 1.25 |
|---|---|---|---|---|---|
| medium | 3.2-4.0 | ~10 | ~16 | ~14.5 | ~23 |
| high | 9.1-13.0 busy | 0.9-4.8 | 7-11 | 5.5-9.4 | 13.7-17.6 |
| ultra | ~9-16 (estimate) | ~0-5 | 4-11 | 2.5-9.5 | 10.7-17.7 |

- CPU: `frame()` is 3.3-4.9 ms, leaving ~20 ms at 40 fps and ~28 ms at 30 fps. A pre-pass, planar reflections and a 4th cascade become affordable.
- Weaker chips (estimate by core count): M4 Pro ~2-2.5x, so `high` 18-33 ms, marginal at 30 fps; base M1-M4 ~4-6x, so `medium`.

Aim latency (estimate; wait + CPU + GPU + compositor + scanout): look is read in `preUpdate` at frame start (`controllers/FirstPerson.ts:207-214`; deltas accumulate in `input/System.ts:179-182`).

- 120 fps ~22-30 ms; 40 fps ~40-55 ms; 30 fps ~45-65 ms.
- Mitigations, none built: late-latch the look right before `render()` (saves ~3-5 ms, estimate); fire from the click's timestamp so hits do not depend on render rate; keep the GPU under budget so the queue adds no frame; cap to whole vsyncs; subtle motion blur, off while scoped.
- TAAU ghosts more below 60 fps (`CW`), so tune history rejection.

## Ranked upgrades

Assumes `high` at 2.14 Mpx internal.

| Rank | Technique | Player sees | GPU ms | CPU ms | Content | Engine, phase | Depends on | Ships on |
|---|---|---|---|---|---|---|---|---|
| 1 | Probe GI: three `LightProbeGrid` L2, one box per zone, 1 bounce at load | Snow bounce on shaded faces; dark canopy and huts; grounded soldiers | 0.2-0.5 estimate (a) | 0; bake 0.5-5 s per zone estimate (b) | Volumes, 2-4 m spacing | New `ProbeGrid` beside `Environment`, phase 3 | Added before warm-up (it is a light, so shader keys change); hemisphere and IBL diffuse lowered inside; re-bake on sky or weather change | high, medium |
| 2 | Auto exposure + `Lut3DNode` + `FilmNode` | Adaptation, photographic tone | 0.1-0.3 estimate | ~0 | LUT per world | Post, phase 3 | | medium and up |
| 3 | Snow and needle glints (band-limited), roughness variation, wrap translucency | Sparkle, soft snow, backlit needles | 0.1-0.4 estimate | 0 | Tuning | Terrain material + `finishSurface`, phase 3 | TAAU-stable via `pixelFade` (`Common.ts:87-90`) | high |
| 4 | `SSSNode` contact shadows; lift arena 1024^2 / 30 Hz caps; 4th or 4096^2 near cascade | Grounded props and feet, crisp near shadows | 0.2-0.4 estimate (Bend 0.19 on PS5, `CW`); cascades ~0 measured | +0.3-0.8 per cascade estimate (from 1.0-2.5 for 3, measured) | | phase 3-4 | | high |
| 5 | Local reflection probes (cube array) | Metal, glass, ice reflect surroundings | 0.1-0.3 estimate | capture 30-100 ms per probe estimate | Placement | In-house (three has no blending), phase 3 | Cube-array path | high |
| 6 | AO on indirect only (`builtinAOContext`, `src/nodes/core/ContextNode.js:257`) + depth-normal pre-pass; GTAO 0.75 | No sunlit halos | net +0.5-2 estimate | +1.5-3 estimate | | phase 3 | Pre-pass warmed | high at 30-40 fps |
| 7 | Ice and water: `SSRNode` half-res non-metals, or a planar per lake | Mirrored cliffs and trees | SSR 1-2 estimate (QB 0.5+0.8 ms at 720p, `CW`); planar 1.5 (`ED`) | planar +1-2 | Lake flags | phase 3 / 4 | SSR needs roughness and metalness MRT (all shader keys change) | high where in view |
| 8 | Shadowed volumetric fog or shafts | Shafts through spruce and ridges | 1.0-1.5 estimate (`ED` 1.0) | ~0.1 | Per weather | In-house, phase 3 | `GodraysNode` reads `light.shadow.camera` (`examples/jsm/tsl/display/GodraysNode.js:40-44, 181-189`), but our shadow is `TierCascades` (`Environment.ts:351`): needs a coarse map | high at 30 fps, ultra at 40 |
| 9 | Internal 2.14 to 3.3 Mpx (or only while scoped) | Sharp 100-300 m detail and scope image | +2.5-5 estimate; native +8-15 | 0 | | `Quality.ts:73`, phase 4 | `AutoQuality` retune (`AutoQuality.ts:3`) | high at 30 fps if the guard allows |
| 10 | SSGI half-res | Colour bleed, muzzle bounce | 1.5-3 estimate | | | phase 4 | Denoiser | ultra |
| 11 | Volumetric clouds | Lit cloud deck | 1.5 estimate | | | phase 4 | | ultra |
| 12 | Motion blur (off while scoped), scope DOF | Smooth 30 fps | 0.5-0.8 estimate | | | phase 4 | | option |
| 13 | VXGI per interior | Dynamic indoor GI | 2.5 estimate | | | phase 4 | | ultra |

Estimate bases:

- (a) 7 trilinear 3D fetches plus L2 SH per lit pixel (`examples/jsm/tsl/lighting/LightProbeGridNode.js:8-13, 77`), against GTAO's measured 0.2-0.8.
- (b) 6 faces per probe, 8 probes per batch (`examples/jsm/lighting/LightProbeGrid.js:39, 505-536`). ~6,400 probes cover Kettle Cut at 4 m. Unmeasured; may need an offline bake.

Where they fit:

- Ranks 1-5 (~0.7-2.6 ms total) fit even today's 60 fps budget.
- The 30-40 fps budget buys ranks 6-9 (~5-10.5 ms total).
- Ranks 10-13 are `ultra` only.
- Phase 2's baked materials measured ~0 GPU (`CTX`), so phase 3 ranks 1-6 go first. GPU batches stay for draw count (Fallen Star 949-1040 draws, `M1`).

## Ceiling

- "Close to realism" means Control-without-RT lighting on a low-poly world: probe GI with snow bounce, probe plus screen-space reflections, shadowed fog, contact shadows, adapted exposure and a filmic grade, at 2-3.3 Mpx internal, capped to 40 fps (120 Hz) or 30 fps (60 Hz), on Pro and Max chips.
- It reads as a stylised-real winter: correct light, air and snow, with polygonal silhouettes still visible, most of all through the scope.
- Out of reach: RT reflections and GI (`CW`); dynamic GI beyond SSGI; ML upscaling; photoreal micro-geometry (snow deformation, dense foliage, cloth); this set on base chips at 30 fps.

## First build

Probe GI v1 on Kettle Cut: one `LightProbeGrid` box over the 150x110 m arena, baked at load with 1 bounce. Live on `medium`, `high` and `ultra`; intensity 0 on `low`, so no tier switch builds anything.

Files:

- engine `src/render/ProbeGrid.ts` (new): box fitting above the ground; `bake(..., {bounces: 1})`; ranged re-bakes in quiet frames.
- engine `src/render/Environment.ts`: owns the grid and adds it before the warm-up; lowers hemisphere and IBL diffuse inside it (`:272-281`); re-bakes on `BAKED_GROUPS` (`:24, 137-141`).
- engine `src/render/Settings.ts`: a `probes` group. engine `src/render/index.ts`: export. `tests/unit/render/ProbeGrid.test.ts`.
- play: Kettle Cut's World environment, and `game/Game.ts:236-239` (bake before ready).

Checks (clean snapshot, servers and VMs stopped):

- 0 node builds and 0 pipelines after ready and on 12 first tier switches (`scripts/check-78-80`, `scripts/tier`).
- GPU isolation delta <= 0.6 ms at 3 Kettle Cut and 3 Stillwater views, `high`, 3024x1964.
- Ready time delta <= +1.5 s.
- Day and night before/after renders: hut doorway, under spruce, a wall facing sunlit snow, a soldier in shade, a thin-wall leak.

What would change the order:

- Bake > ~2 s or a shader build after ready: ship an offline grid and do ranks 2 and 4 first.
- Leaks cannot be controlled without a visibility term: ranks 6 and 5 first.
- The target map is Stillwater (1.1 km, steep): box grids waste probes underground, so ranks 6 and 4 may come first.
- The slowdowns persist with the VMs stopped: frame cap, `AutoQuality` retune and late-latched aim come first.
- Night scenes judged first: rank 2 first.

## Not verified

- No new renders or GPU runs. `ISO`'s `gpu` and `busy` bracket the real cost.
- Every new-technique cost is an estimate.
- How `LightProbeGrid` combines with `scene.environment` diffuse and the hemisphere light was not read.
- ProMotion pacing with a capped loop is untested.
- Weapon and character shading was not read.

## Probe GI v1 spec

Written 2026-12-02 by an Opus `xhigh` agent from reading source: [probe-gi-v1-spec.md](probe-gi-v1-spec.md).
