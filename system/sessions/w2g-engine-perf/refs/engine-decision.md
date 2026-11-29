# Engine decision — rewrite, own renderer, or fix three

*Written 2026-11-29. Decision and plan only; nothing is built.*

> Decides between (a) keep three.js r187 (`three/webgpu` + TSL) and fix it, (b) our own WebGPU renderer under the
> engine API, (c) a full engine rewrite, toward the developer's target of no freezes and Control-class graphics in the
> browser. Built on today's measurements (`../measure/report.md` at 1080p, `../measure/native.md` at the developer's
> 1512×982 @2 panel), the architecture analysis
> (`../arch/architecture-analysis.md`), the Control and WebGPU research (`../research/control-and-webgpu.md`), the engine
> research docs `rendering-richness-and-scale.md` (`#1`–`#16`, OQ-1–OQ-4) and `performance-and-optimization.md` (perf
> `#1`–`#40`), and a read of three's WebGPU backend in the engine's `node_modules/three` (`0.187.0`).
> `guess:` marks a claim no measurement or code backs. Where inputs disagree, section 7 names it and the measured side
> is used.

Path prefixes: `T:` = `node_modules/three/src/` (r187) · `E:` = engine `src/` · `P:` = play `src/game/`.

---

## 1. Verdict

**(a) first, (b) held behind a measured gate, (c) rejected.**

| Rank | Option | Cost | Risk | Migration | What the games keep | What it buys that the others do not |
|---|---|---|---|---|---|---|
| 1 | (a) keep three r187 and fix our use of it | Phase 1 4–6 weeks; Phases 1–3 ~6–8 months to the Control-class raster set (guess) | Low–medium: experimental three features (meshlets, `VXGINode`) stay optional; upstream churn handled by pinning r187 and local patches (decision D3) | None: every step lands in the running games behind the existing API | Everything: `Engine.scene/camera/renderer`, TSL materials, the studio and designer, play's 19 three-importing files | Removes every measured freeze class within weeks; keeps three's shipped GI, SSR, SSGI, GTAO, TAAU, clustered lights and post nodes for free; visual gains start in Phase 2, not after parity |
| 2 | (b) own WebGPU renderer under the engine API | Render facade 1–1.5 months, then 6–9 engineer-months to parity before any visual gain (arch guess: ~73 files / ~18K LOC ported, 15–25K LOC new) | High: parity on 8 post passes, CSM, skinning, PMREM, MRT and device loss; two renderers live during migration; WebGL2 fallback lost | Facade first (66 engine, 19 play, 30 app files), then the renderer behind it, pass by pass | Gameplay, net, bots, physics, recipes, World documents; play loses direct three access (41 uses of `engine.scene/camera/renderer` in 20 files) | Per-draw submission near 1 µs without batching discipline (arch guess), explicit pipeline permutations, lights and instance data out of the shader key, control over submit count; matters only past the Phase 2 gate |
| 3 | (c) full rewrite | (b2) plus months of parity on 72K of 89K engine LOC that import no three | Very high | Stop-the-world | Nothing without a re-port | Nothing toward either goal: the room tick is 0.22 ms, recipes build in workers, and all game systems take ≤0.6 ms a frame |

- On the developer's panel the default `high` tier is GPU-bound: 17.1–20.9 ms of GPU work a frame at 2268×1473, and
  25 % of vsyncs show no new frame on the 90 s walk (`native.md`). That is the "still seeing freezes" he reports.
  - Its levers are pixels and per-pixel cost: internal resolution, TAAU, the terrain's procedural material.
  - The same WGSL at the same pixel count costs the same GPU time under any renderer (guess), so (b) and (c) do not
    touch it.
- (a): every measured freeze traces to how we drive three, and three r187 has the hooks to fix each one (section 3).
- (b): it removes no measured freeze that (a) cannot; its only unique gain is CPU headroom past ~3K render objects, which
  GPU-driven batches inside three also reach (section 2).
- (c): the code it replaces is not on the critical path of frames or looks.
- The render facade from (b) is still worth building, incrementally in Phase 2, as the API the GPU-driven batches ship
  under. It keeps engine purity and makes (b) a pass-by-pass swap if the gate opens.

---

## 2. Where `render()` time goes, and the wall at 2–3K draws

### 2.1 Measured split

- The ~12 µs a draw is an average, not a slope. Per tier, over the five settled Stillwater views (`report.md` (a)):
  - `medium`: `render()` CPU grows with draws, 8.2 µs a draw, intercept ≈ 0, r = 0.93 (242–410 draws, 1.56–2.97 ms).
  - `high`: `render()` CPU stays flat at 4.9–6.0 ms across 291–468 draws (r = −0.11). The extra 2.5–3.9 ms over
    `medium` does not scale with draws: it is per-frame and per-byte work (section 2.2).
- Uploads per frame at `high` (`views/webgpu-calls-high.json`): 626–958 `writeBuffer` calls carrying 2.2–4.7 MB.
  - 95–170 of them are 4–64 kB writes holding 83–89 % of the bytes, 19–24 kB on average.
  - The rest are ≤4 kB uniform-group writes, about 1.1 a draw.
- CPU profile shares of `render()` inclusive time over the traced 90 s walks (`walks/*.profile.json`; tracing inflates
  absolute times, so only shares are used):

| Share of `render()` CPU | w4 | r1 | w1 (cold) | What it is |
|---|---|---|---|---|
| `writeBuffer` (self; w1 folds it into `updateBinding`) | 24.6 % | 24.6 % | 22.2 % | uniform and instance uploads |
| shadow cascades (`renderShadow` inclusive) | 28.0 % | 26.7 % | 26.9 % | 3 re-traversals and re-refreshes of the scene |
| `_updateBindings` inclusive | 26.5 % | 38.1 % | 37.5 % | binding walks, writes included |
| `project` + `updateMatrixWorld` + `multiplyMatrices` (self) | 9.8 % | 7.4 % | 9.0 % | traversal, culling, matrix updates once per scene render |
| `_renderObjectDirect`, `get`, `update*` (self) | ~18 % | ~16 % | ~18 % | per-draw bookkeeping: render-object lookup, refresh, pipeline check |
| `setVertexBuffer`, `draw`, `_draw` (self) | 7.2 % | ~5 % | 9.3 % | encoding; `setVertexBuffer` ≈ 0.12 µs a call traced (1,514 ms / ~12.9 M calls in w4) |
| ours inside `render()` (`procedural-assets` `update`) | 2.5 % | 2.4 % | 2.3 % | guess: `LodInstances.update` during traversal |

- Rows overlap (inclusive and self times are both listed), so they do not sum to 100 %.
- guess, untraced: uploads ≈ 1.2–1.5 ms a frame and shadow passes ≈ 1.4–1.7 ms of the 4.9–6.0 ms.
- At the native panel, serial CPU on `high` is 6.8–10.0 ms against 3.8–5.8 ms at 1080p, with the same draws
  (`native.md` (a)). Nothing in the draw path scales with pixels, so the rise is unexplained. guess: GPU-process
  back-pressure on `writeBuffer` and submit while the queue runs over budget. Phase 1's counters settle it.

### 2.2 The code path behind it (three r187)

| Step | Code | Per |
|---|---|---|
| Matrix update of the whole graph | `T:renderers/common/Renderer.js:2095` in every `_renderScene` | scene pass and each cascade: 4× a frame on `high` |
| Traversal and frustum cull | `T:renderers/common/StandardDrawingPipeline.js` `project()`, through `renderer.drawingPipeline` (`Renderer.js:879`) | per scene render |
| Render-object lookup | `T:renderers/common/RenderObjects.js:100` `get()`, a `ChainMap` keyed on object, material, context, lights, pass | per draw |
| Refresh decision | `T:materials/nodes/manager/NodeMaterialObserver.js:1075`: `FULL` when the material has any node property, or the MRT has velocity | every TSL draw: always `FULL`; `object.static` is read only after this return |
| `FULL` refresh | `Renderer.js:4076-4083`: `updateBefore`, geometry, node and binding updates | per draw |
| Pipeline check | `T:renderers/webgpu/WebGPUBackend.js:2408` `needsRenderUpdate`: ~35 field compares, 6 format lookups, a determinant | per draw |
| Bindings | `T:renderers/common/Bindings.js` `_update` → `T:renderers/webgpu/utils/WebGPUBindingUtils.js:193-210` `writeBuffer` | per bind group per draw |
| Encode | `WebGPUBackend.js:2042` `_draw`: pipeline, bind groups, index, up to 9 vertex buffers, draw | per draw |

- New finding: on `high` every instanced asset part leaves three's shared instancing path.
  - three binds instance data per object as vertex buffers only while geometry attributes plus instance buffers fit 8
    (`T:nodes/accessors/Instance.js:20, 204-216`). It counts attribute keys, not buffers.
  - Our parts carry 7 attributes (`position`, `normal`, `aWear`, `aOcclusion`, `aSnow`, `aTint`, `aDrip`), 8–9 with
    `aGrainDirection` or `aCoord` (`E:assets/AssetLibrary.ts:63-87`).
  - The velocity MRT of TRAA (`E:render/Pipeline.ts:292`) adds a previous-matrix buffer (`NodeBuilder.js:3908`), so the
    scene pass needs 7 + 2 = 9.
- On the fallback, `Instance.js:363` marks the build `objectSpecific`:
  - the node-graph build is never cached (`T:renderers/common/nodes/NodeManager.js:279, 307`), so every new instanced mesh
    builds its TSL graph again on the main thread, even when the WGSL already exists;
  - its matrices, and its previous matrices, go into uniform arrays up to 64 kB (`Instance.js:41-48`) in the
    per-object group (`T:nodes/core/UniformNode.js:55`), which is always marked updated (`NodeManager.js:120`);
  - `Buffer.update()` always returns `true` (`T:renderers/common/Buffer.js:119-122`), so the whole array is written
    with `writeBuffer` on every draw, every frame, changed or not.
- Shadow passes have no velocity, so 7 + 1 = 8 fits; only the 8–9-attribute parts (wood, cloth) fall back there, and on
  `medium`.
- This matches three measurements:
  - the 4–64 kB writes (19–24 kB average, between a 256- and a 1,024-matrix capacity);
  - `high`'s flat, draw-independent extra CPU;
  - class-2 spikes topped by `Node.build`/`generate` with 0 new programs (sections 3, 7).
- guess: it also explains why `medium` walked with 3 frames over 33 ms and `high` with 10–415 on the same route.
- Our share: the attribute count and TRAA trigger it. three's share: the unconditional full-array upload and the
  uncached object-specific build.

### 2.3 Projection to 2–3K draws

| Path | CPU a draw (or render object) | 2,000 | 3,000 | Wall at 60 fps? |
|---|---|---|---|---|
| As built, `high` | 8.2 µs slope (measured on `medium`) + `high`'s byte-bound extra, ~3 ms and growing with instance bytes | 19–22 ms (guess) | 27–30 ms (guess) | Yes: past 16.7 ms near 1.6–1.9K draws; Fallen Star already spends 8.5–11.0 ms at 949–1,040 draws |
| (a) after Phase 1 fixes: packed attributes (shared instancing, no per-draw uploads), one matrix update a frame, `BundleGroup` on static sets | guess: 5–7 µs (−25 % uploads, −5–8 % matrices; bundles skip lookup, pipeline check and encode, not the `FULL` refresh: `Renderer.js:1765-1796`) | 10–14 ms | 15–21 ms | Still a wall near ~2.5K individual objects |
| (a) GPU-driven inside three: per-material arenas, compute culling writing indirect args, one render object issuing N indirect draws | guess: ~6 µs per render object × 200–300, plus 0.1–0.3 µs per sub-draw | 1.6–2.4 ms | 1.7–2.7 ms | No |
| (b) own renderer | guess: ≤1 µs a draw (arch) | ~2 ms | ~3 ms | No |

- The GPU-driven row rests on code that exists in r187:
  - `BufferGeometry.setIndirect(indirect, offsets)` accepts an array of offsets, and `_draw` issues one
    `drawIndexedIndirect` per offset under a single render-object refresh (`T:core/BufferGeometry.js:253`,
    `WebGPUBackend.js:2183-2193`);
  - three requests every supported feature, `indirect-first-instance` included (`WebGPUBackend.js:231-247`), so each
    sub-draw can address its own instance range;
  - compute nodes write the args; `renderer.drawingPipeline` is a public hook for our own flat cull lists.
- Per-cascade culling needs per-cascade indirect args: one caster batch per cascade on its own layer, as the terrain
  already does (`E:terrain/Terrain.ts:664`, cascade layers `SHADOW_CASCADE_LAYER + i`).
- Verdict: (a) hits a CPU wall only while every object is its own render object. GPU-driven batches inside three remove
  it. That batching is engine work (research `#5`, `#6`) that (b) needs as well.
- (b)'s remaining CPU edge after batching is ~1–2 ms a frame (guess). Section 5's gate decides whether that is ever
  worth 7–10 months.

---

## 3. Freezes and budget lines → cause → fix → option

| Line (measured) | Cause | Fix | Fixes it |
|---|---|---|---|
| 0. The developer's panel, `high`: 1,014 of 4,026 frames over 33 ms on the 90 s walk (25 %; 146 at 1080p), all through the walk, not only in dense stretches; 15 of ≥50 ms, 3 of 100–117 ms | GPU-bound: 17.1–20.9 ms after submit at every view, over the 16.7 ms frame. `high` caps the pixel ratio at 1.5, so the buffer is 2268×1473, 1.61× the 1080p pixels, yet GPU time is 2.3–2.6× (guess: bandwidth across 19 full-size passes and the MRT). Terrain's per-pixel noise is 59–70 % of the frame (perf `#20`). The worst two frames are `render()` at 103–116 ms with no new geometry or program; guess: waiting on the GPU queue. The adaptive scale (down to 0.6 after 1 s over 20 ms) was off in every run (`?debug=1`) | Internal resolution fixed in megapixels (~2.1 Mpx) whatever the DPR, upscaled by `TAAUNode` to the panel; GTAO and bloom at half resolution; the terrain's distance and tier branches now, the bake (OQ-1) in Phase 2; the adaptive scale on in measured runs (`&autoQualitySample=1`) | (a); (b) changes nothing: same shaders, same pixels |
| 1. One missed vsync: 780 frames in six walks, at 520–607 draws; also standing still (w5's last 27 s) | GPU-process load, not JS: `frame()` stays under 33 ms while the GPU process's main thread is busy 13–31 % of the time; 2.2–4.7 MB and ~2,500–4,000 commands a frame over 21 submits; `writeBuffer` is the top self function (13.3 s / 90 s in w4) | Pack the five masks into 1–2 attributes (perf `#29`) so instancing stays shared and instance data uploads only on change; one matrix update a frame (`scene.matrixWorldAutoUpdate = false`); upload `LodInstances` ranges, not whole arrays (perf `#12`); shared index buffer per tile pool | (a); (b) equally |
| 2. Render spikes, 50–83 ms: 60 frames | Main-thread TSL node builds on first draw (`Node.build` tops 15 of 24 traced spikes), many with 0 new programs: object-specific rebuilds of each new instanced mesh (section 2.2); new shaders (+1–6 programs); sync pipeline creation (4 pipelines, 36.6 ms, `WaitForToken` 28 ms); new geometries (+1–5) uploaded in-frame | Packed attributes (no object-specific builds); `compileAsync` per streamed unit before it shows, which yields between node builds and compiles pipelines async (`Renderer.js` `compileAsync`); a warm-up render of each cascade for shadow pipelines, which `compileAsync` skips (three #35086); a per-frame budget for new geometries and tile meshes (perf `#13`) | (a); (b) still needs the warm-up and budgets |
| 3. GPU-process stalls, 200–833 ms: 3 frames | Unknown. r1: a 117.8 ms WebGPU flush, then Dawn `Queue::Submit` 546 ms, no pipeline creation; 5.7 ms of JS in an 826 ms task. guess: Metal residency or memory pressure at 379–450 MB GPU memory, or transfer-buffer back-pressure from line 1 | Phase 1 instruments it first: headed run with a Metal System Trace beside `gpu.dawn`; then cut upload volume (line 1) and re-test | Unknown; renderer-independent at the Dawn level, so (b) gains nothing here |
| 4. Load: a 1.2–2.1 s frame in 8 of 8 loads, ~9 s in | `ScatterRuntime.update`/`syncBatches` 831–1,127 ms and procedural `buildAsset` 841 ms on the main thread; the same frame creates 80–90 programs and 48–49 textures (373–394 ms) | Slice `syncBatches` under a 4–8 ms budget; move the first build's occlusion bake to `BuildPool`; `compileAsync` behind the loading screen; a room streams like solo instead of `stream.all` (`P:Game.ts:916-921`, after `LightPool` follows part state) | (a); engine logic, same under (b) |
| 5. Tier switch: 0.28–1.83 s, once 11.9 s | Every material's node graph rebuilt (`Node.build` up to 219 ms) and 17–45 sync pipelines (58–650 ms): a new MRT, a new `DirectionalLight` id in the shader key (`T:nodes/lighting/LightsNode.js:153-178`) and a new cascade count | Keep one sun light and one MRT layout across tiers; precompile every tier with `compileAsync` once at load; the tier probe skips frames after `setQuality` (`P:quality/AutoQuality.ts:120-135`) | (a) |
| 6. GC: max pause 10.3 ms, ≤3 ms inside any slow frame | Not a freeze cause today | Keep the allocate-nothing rule; re-check after Phase 2 | — |
| 7. The developer's 100–300 ms hitches every 5–15 s | Partly reproduced at native size: 3 frames of 100–117 ms in 90 s (none at 1080p), and the constant missed vsyncs of line 0. Not yet tried: real Chrome at the panel's 120 Hz, the adaptive scale on, a room at native size. Other candidates: room light toggles recompiling lit materials (`E:world/runtime/ZoneRuntime.ts:609-618`); scatter grows | Phase 1's headed native run on his machine, solo and in a room, with the counters below, after the line 0 fix | Decided by that run |
| 8. CPU `render()` 4.9–6.0 ms at 406–468 draws (`high`, 1080p); serial CPU 6.8–10.0 ms at native | Section 2: uploads ~25 %, shadow re-traversal ~27 %, `FULL` refresh on every draw; the native rise is unexplained (section 2.1) | Phase 1 fixes, then GPU-driven batches (Phase 2) | (a); (b) only past the gate |
| 9. GPU by tier at the panel: `medium` 4.0–7.6 ms (1285×834), `high` 17.1–20.9 ms (2268×1473), `ultra` 27.9–39.5 ms (3024×1964) | Pixel count × per-pixel cost (line 0); `ultra` renders the full 5.94 Mpx | As line 0; `ultra` never renders the full panel internally (decision D2) | (a) |
| AS-14: no freeze while walking | Lines 1–2 | The Phase 1 gate SFG-90 (section 5.1) | (a) |
| AS-14: `medium` ≤0.7 of `high` (0.81) | `medium` keeps scale 0.85 and the full terrain shader (`E:core/Quality.ts:42`) | `medium` at ~0.7 scale with TAAU and velocity; the baked terrain material (Phase 2) | (a) |
| AS-14: ten soldiers at a quarter of the draws | Gear instantiated per soldier; 4 passes on `high` | Shared gear batches, coarse shadow body (AS-14 phase C) | Renderer-independent |
| AS-14: an automatic tier | The probe counts the switch's rebuild as frame cost (arch guess) | Line 5 | (a) |
| AS-13: playing in ≤2.5 s on six workers (2.69) | Terrain bake gate, Rapier, first-visit compiles | `compileAsync` in parallel with the bake; collider build when physics arrives (perf `#7`) | (a); warm-up only |
| AS-07: room tick ≤4 ms (5.87) | Bot path searches on the server (`E:bots/Brain.ts:666`) | Path budget per tick | None of a/b/c; Node server |
| AS-08: ≤3,200 B/s (3,613) | Protocol | Protocol trims | None of a/b/c |
| AS-05: hit shapes within 5 cm (12.7) | Hit proxies not following the drawn skeleton | Proxies from bone poses | None of a/b/c |

---

## 4. "Control-class in the browser": the target technique set

### 4.1 The frame it must fit

- Device: M4 Max, 40-core GPU; output 3024×1964 at DPR 2 (5.94 Mpx). Target class: M-series Pro and Max laptops (OQ-2).
- Rate: 60 fps. GPU ≤13 ms (research §4), main-thread `frame()` ≤8 ms, `render()` ≤3 ms.
- Internal render: 1814×1178 (0.6 a side, 2.14 Mpx), upscaled by `TAAUNode`.
  - Control does the same on an M1 Max: 2048×1200 → 2560×1600 with MetalFX, ~85 fps (research [19]).
  - 2.14 Mpx is close to the measured 1080p pixel count (2.07 Mpx), where today's `high` takes 7.2–7.9 ms of GPU.
  - Rendering more is measured to cost more than linearly: `high` at 3.34 Mpx takes 17.1–20.9 ms, `ultra` at 5.94 Mpx
    27.9–39.5 ms (`native.md`). A full-panel internal render does not fit 13 ms with today's shading, and the 4.2 set
    would not fit it after the bake either (guess).
- Budgets are GPU ms at internal resolution unless marked "output". Every budget is a guess built on research anchors
  (`rendering-richness-and-scale.md` §2, `control-and-webgpu.md` §1, §6) until Phase 3 measures it pass by pass.
  - Per-pass timestamps on this Mac are not additive (sum 7–8× the frame), so each pass is measured by isolation: the
    frame with the pass, minus the frame without it.

### 4.2 Must-have (`high`): 11.9 ms, ~1.1 ms margin

| Technique | Budget | Source | Note |
|---|---|---|---|
| Opaque forward: baked material texture arrays, terrain at ≤2 layers a pixel, depth pre-pass | 3.2 | we build the bakes (research `#3`, `#4`); three: `DataArrayTexture`, KTX2 | today's per-pixel noise is 59–70 % of the frame |
| CSM, 3 cascades, far cascades cached | 1.2 | three `CSMShadowNode`; caching we build (research `#8`) | — |
| Baked probe GI per zone, L2 SH grid | 0.4 | three r187 `LightProbeGrid` (GPU bake) | Control's main light is precomputed volume GI |
| Local reflection probes (cube array, blended) + PMREM sky | 0.4 | we build the blending; three PMREM | Control's "Global Reflections" stand-in |
| SSR, half resolution, denoised | 1.0 | three r187 `SSRNode` + `RecurrentDenoiseNode` | the RT-off reflection path |
| GTAO, half resolution | 0.6 | three `GTAONode` | in use, full resolution today |
| Contact shadows, sun | 0.3 | three `SSSNode` | stands in for RT contact shadows |
| Many lights: clustered, unshadowed, plus 2 shadowed spots | 0.8 | three r187 `ClusteredLighting`, `DynamicLighting` | lights leave the shader key; ends `LightPool`'s 7.8 s rebuild |
| Froxel volumetric fog, lit by sun shadow and probes | 1.0 | we build (research `#16`) | three has no stable froxel fog |
| Sky and aerial-perspective LUTs | 0.3 | we build (research `#9`) | — |
| GPU particles, decals, destruction debris | 0.6 | three TSL compute; the systems we build | Control's look leans on these |
| GPU culling, Hi-Z, indirect args | 0.3 | we build on three compute + `setIndirect` | section 2.3 |
| Bloom, half resolution, 4 mips | 0.5 | three `BloomNode`, tuned | today 5 mips at full resolution |
| TAAU to output | 0.8 output | three `TAAUNode` | replaces TRAA + plain scale |
| Tone map, grade, film, UI composite | 0.5 output | three nodes (`FilmNode`, `Lut3DNode`) | — |

### 4.3 Tier-gated (`ultra`, or per scene)

| Technique | Budget | Source | Gate |
|---|---|---|---|
| SSGI, half resolution: dynamic colour bleed | 1.5 | three r187 `SSGINode` | `ultra`; stands in for RT near-field diffuse |
| Volumetric clouds, quarter rate | 1.5 | we build | `ultra`, outdoor maps |
| VXGI for one interior zone | 2.5 | three r187 `VXGINode` (static geometry, dynamic light) | per scene, `ultra` |
| One planar reflector (a mirror, still water, a rear-view mirror) | 1.5 GPU + 1–2 ms CPU | three `ReflectorNode` | per scene; a second scene pass |
| Depth of field and motion blur | 0.8 | three `DepthOfFieldNode`, `MotionBlur` | cutscenes, scopes |
| Wet surfaces, rain, screen drops | 0.5 | we build (material layer, research `#13`) | weather |
| 4th cascade or a 4096² near cascade | 0.6 | three | `ultra` |
| MSAA 2× with alpha-to-coverage for foliage | 0.8 | three | guess: conflicts with TAAU's MSAA-off rule; test first |

### 4.4 Not feasible in a browser, November 2026

| Technique | Why | Nearest stand-in |
|---|---|---|
| Hardware ray tracing: reflections, transparent reflections, indirect diffuse, contact shadows (Control: 7.1–8.9 ms on an RTX 3090) | WebGPU has no RT; the acceleration-structure proposal is a draft from 2026-10-13 | SSR + probes, SSGI, `SSSNode` |
| Nanite-class visibility buffer with software raster | 64-bit atomics merged into the spec 2026-09-15, not shipped in Chrome | GPU-culled indirect batches; watch `MeshletDrawingPipeline` (OQ-4) |
| Bindless deferred materials with thousands of shadowed lights | Bindless is a draft | texture arrays indexed by material id; clustered unshadowed lights |
| ML upscaling or frame interpolation (DLSS, MetalFX) | No web API | `TAAUNode` |
| Async compute (BVH builds beside raster) | One queue per device | spread work over frames |
| Mesh shaders, multi-draw-indirect | Absent; MDI behind a Chrome flag | an indirect-offset array per render object |
| Compute-BVH ray-traced reflections at quarter resolution | Possible in principle (third-party `three-mesh-bvh` WebGPU queries), guess: several ms on an M-series Max, over budget | research only |

- Calibration from "Horizon Drive" (the developer's example): every effect it shows sits in 4.2–4.3 and in three r187.
  - Shown: sky with shafts and haze, an instanced forest with a far band, CSM, clearcoat PBR with environment
    reflections, a live mirror, rain and wet road, bloom, motion blur, DOF.
  - It is a road corridor with scripted cameras and no fps shown, so it shows the look is reachable on three; it tests
    neither streaming nor freezes.

---

## 5. Phased plan

Each phase ships alone into the running games. Durations are guesses for one engineer with agents.

### 5.1 The freeze gate: SFG-90

- Setup: headed Chrome on the developer's M4 Max, the built-in panel at its 1512×982 CSS px and DPR 2 (3024×1964), `high`,
  whatever buffer and scale the tier picks; the A2 Stillwater route (Alder Ford → The Throat → Weir Hollow → the gap →
  Fir Gap, ~535 m in 90 s at 6 m/s). Three solo runs and one room run with 1 human and 9 bots.
- Two modes per run set: the adaptive scale off (deterministic, the pass/fail runs) and one run in normal play
  (non-debug URL, `qualityAuto` on), so the shipped default is judged too.
- Frame pacing target: 60 fps. Intervals count from rAF timestamps in ms, whatever the display refresh.
- Pass when every run holds all three:

| Metric | Pass | Today, headless native `high` (`nw2`) | Today, headless 1080p (reference) |
|---|---|---|---|
| F0: intervals ≥50 ms | 0 | 15 | 0–18 a run |
| F1: intervals >25 ms | ≤0.5 % of frames (≤27 of ~5,400) | 25 % (1,014 of 4,026) | 0.06–8.6 % |
| F2: p99 interval | ≤17.5 ms | 33.4 ms | 16.8–33.4 ms |

- It runs as one `pnpm perf` command, writing these three numbers and the counters of Phase 1.

### 5.2 Phases

| Phase | Goal | Work items | Exit: pass/fail numbers |
|---|---|---|---|
| 1 — Fit the panel, no freezes (4–6 weeks) | Pass SFG-90 on the developer's panel, today's look | GPU first: 1. Internal resolution as a megapixel budget (~2.1 Mpx on `high`) whatever the DPR, with `TAAUNode` upscaling to the panel in place of TRAA plus plain scale. 2. GTAO and bloom at half resolution; fewer bloom mips. 3. The terrain's distance and tier branches (the uncommitted `E:terrain/Material.ts:232-266` edits), measured by isolation. Then freezes: 4. Headed native baseline on the developer's machine, solo and room, plus Metal System Trace for line 3; per-frame counters: GPU ms, `writeBuffer` bytes and calls, render objects, node builds, pipeline creations, geometry uploads. 5. Pack the 5 masks into 1–2 attributes: shared instancing, no per-draw uploads. 6. `compileAsync` per streamed unit, per tier and at load, plus a cascade warm-up render; assert 0 compiles after `ready`. 7. One matrix update a frame; cached tiles out of the graph. 8. Budgets: tile meshes and geometry uploads per frame, `syncBatches` slices, first-build occlusion bake in workers, impostor bakes in idle frames. 9. One sun and one MRT layout across tiers; the probe skips switch frames. 10. `DynamicLighting` or intensity 0 in place of `visible = false`. | GPU after submit ≤12 ms at every Stillwater view on `high` at the panel (today 17.1–20.9 ms) · SFG-90 passes (F0 = 0, F1 ≤0.5 %, F2 ≤17.5 ms) in 4 of 4 runs (today native F0 15, F1 25 %) · after `ready`: 0 node builds and 0 pipeline creations on the walk (today 27 pipelines) · `writeBuffer` ≤0.5 MB and ≤400 calls a frame at pass-x3 (4.7 MB, 958) · serial CPU ≤5 ms at every view on `high` at the panel (6.8–10.0) · no main-thread task >100 ms while loading (1.2–2.1 s) · tier switch stall ≤100 ms in 10 of 10 switches (0.28–1.83 s, once 11.9 s) · `medium` ≤0.7 of `high` (0.81) · AS-13 ≤2.5 s · the developer's 10-minute room session: 0 hitches ≥100 ms |
| 2 — Headroom: GPU-driven and baked (8–12 weeks) | Make density cheap: CPU stops scaling with objects, GPU stops paying for noise | 1. Bake procedural materials into texture arrays at load (OQ-1, D1); terrain at ≤2 layers a pixel. 2. CDLOD terrain: one patch, heights in a texture, indirect draws. 3. GPU culling and LOD for scatter and props: per-material arenas, compute-written indirect offsets, per-cascade caster batches. 4. Cached far cascades; sun-facing caster cull. 5. Our own `drawingPipeline`: one cull a frame for all passes. 6. Render facade v1: batch, material-id, light and pass handles; play's 20 files move to it. | At Cold Kettle's depot (1,794 draws today): ≤300 render objects, `render()` CPU ≤3 ms · Stillwater with 3× scatter density: SFG-90 passes, `render()` CPU ≤3.5 ms · GPU ≤9 ms at 2.14 Mpx internal on the heaviest Stillwater view, leaving ≥4 ms for Phase 3 · terrain ≤35 % of the frame by isolation (59–70 %) · adding or removing 20 lights mid-walk creates 0 pipelines · **Gate B evaluated** |
| 3 — Control-class raster (10–14 weeks) | The must-have set of 4.2 at 60 fps, native output | `LightProbeGrid` per zone, baked with the zone; local reflection probes; SSR + denoise; `ClusteredLighting`; froxel fog; sky LUTs; GPU particles and decals; contact shadows; destruction effects; hero textures (OQ-3). | GPU p95 ≤13 ms at native output with the whole set on, every Stillwater view · each line within its 4.2 budget +25 % by isolation · SFG-90 passes · AS-13 still ≤2.5 s · a render set (5 Stillwater views × day/night × clear/storm) the developer approves against Control and Horizon Drive |
| 4 — Tier-gated extras (6–8 weeks) | `ultra` with 4.3 | SSGI, clouds, VXGI interiors, reflector, DOF, motion blur, wet and rain | `ultra` GPU p95 ≤16.7 ms on the M4 Max · `high` holds Phase 3 numbers on an M-series Pro, if a device is available; until then that line stays unverified |

### 5.3 Gate B: when (b) is re-opened

- Checked at the end of Phase 1 (early warning) and decided at the end of Phase 2.
- Re-open (b) if any one holds, measured on the developer's machine:
  - B1, CPU wall: `render()` CPU >4 ms at the heaviest target view with ≤300 render objects, or >8 µs a render object
    after Phase 1's fixes.
  - B2, freeze source: a freeze class survives because three forces a blocking path that no public hook
    (`compileAsync`, `drawingPipeline`, `setRenderObjectFunction`) and no ≤200-line local patch removes, e.g. the
    shadow (#35086) or mipmap (#35660) pipelines; the test is "0 compiles after `ready`" failing.
  - B3, technique blocked: a 4.2 must-have cannot meet its budget in three's forward model, e.g. froxel fog or decals
    that need a G-buffer three cannot give.
- If re-opened: build (b1) behind the Phase 2 facade, pass by pass. guess: our passes share three's `GPUDevice`
  (`renderer.backend.device`), drawing into textures three then composites; start with the scene and shadow passes,
  keep three's post chain until each pass has a replacement.
- If none holds: (b) stays closed; re-check after each three major release.

---

## 6. Open decisions

- D1 — OQ-1: bake the procedural materials into textures at load, or keep per-pixel noise with distance branches.
  - Bake: frees the largest GPU share (59–70 % of the frame) and makes texture-density looks possible; authoring stays
    procedural.
  - Keep: no memory cost, but the 4.2 opaque budget of 3.2 ms does not hold at native output (guess).
  - Recommended: bake, as Phase 2's first item. On the panel, pixel cost is the measured first lever (17.1–20.9 ms GPU on
    `high`); Phase 1 buys the 60 fps fit with resolution alone, and the bake buys the headroom Phase 3 spends.
- D2 — what the tiers render on a Retina panel.
  - 60 fps from a fixed internal budget (~2.1 Mpx) with TAAU to the full 3024×1964, as Control does on Apple silicon
    with MetalFX.
  - Keep today's pixel-ratio caps (`medium` 1, `high` 1.5, `ultra` 2), which put `high` at 3.34 Mpx (17.1–20.9 ms) and
    `ultra` at 5.94 Mpx (27.9–39.5 ms), and rely on the adaptive scale to fall back.
  - 120 fps on the ProMotion display, which leaves ~8 ms and rules out most of 4.2.
  - Recommended: the fixed internal budget with TAAU for `high` and `ultra`; the adaptive scale only as a guard; 120 fps
    only as an option on `medium` in arenas.
- D3 — three as a dependency.
  - Pin r187 and allow small local patches (`pnpm patch`) with an upstream PR each, e.g. honouring a version in
    `Buffer.update()` or caching object-specific builds.
  - Track upstream releases unpatched.
  - Recommended: pin and patch; take r188 (due 2026-12-16; shared builds across targets, TSL dead-code elimination)
    once Phase 1 passes.

---

## 7. Contradictions between inputs

| Topic | Input says | Measured says | Used |
|---|---|---|---|
| Per-draw CPU | arch: ≤8.4 µs a draw (guess from perf doc, old build, 720p) | `medium` slope 8.2 µs a draw; `high` 11.2–18.9 µs average, flat in draws | measured; the arch bound holds for `medium` only |
| Where three's cost bites | arch: past ~1.5–2K draws | already 4.9–6.0 ms at 291–468 draws on `high`, through uploads | measured; draw-count wall still ~1.6–1.9K (section 2.3) |
| First-visit compile | coordinator lead: cold shader cache stalls ~2 s; research: a blocking pipeline holds the GPU process 88–145 ms on Apple (three #35660) | cold profile: Dawn compiles 1,173 ms over the load, none >12.4 ms; walk pipelines max 7.3–13.3 ms | measured: on this Mac the spikes are JS node builds, not GPU compiles; async creation stays the rule for cold Metal caches |
| Walking freezes | arch: gone, 0 of 1,740 frames over 33 ms (valley hillside walk) | Stillwater: 3–415 frames over 33 ms per 90 s walk | measured, for Stillwater; the valley figure is another map |
| Tier switch | coordinator: ~6 s | 0.28–1.83 s, once 11.9 s (untraced) | measured |
| GPU pass costs | measure: per-pass timestamps listed | their sum is 7–8× the frame | totals only (6.8–7.9 ms); passes by isolation from Phase 1 on |
| What limits frames | arch: "our code, not three" | the largest CPU share is three's fallback instancing path, triggered by our attribute count and TRAA | both: our use of three |
| Pixels at the panel | brief: ~2.9× the 1080p pixels | `high` renders 2268×1473 (pixel-ratio cap 1.5), 1.61×; only `ultra` renders 2.86× | measured |
| Pixel scaling | estimate before the panel run: GPU time roughly linear in pixels | `high` GPU 2.3–2.6× at 1.61× pixels (17.1–20.9 ms) | measured: GPU cost grows faster than pixels here |
| What the developer sees | measure: his 100–300 ms hitches never reproduced headless | at the panel size: 25 % of vsyncs missed, 3 frames of 100–117 ms | measured: the panel run reproduces the judder and part of the hitches |

---

## 8. Not verified

- The native numbers are headless at the panel's size, with rAF locked to 60 Hz and the adaptive scale off. Not run: real
  Chrome at 120 Hz, the adaptive scale on, a room at native size, a Chrome trace of the native walk. The cause of its
  103–116 ms `render()` frames (GPU wait or CPU) is inferred.
- The 4.2–4.3 budgets are guesses until Phase 3 measures each pass by isolation.
- Why serial CPU rises from 3.8–5.8 ms to 6.8–10.0 ms at the panel size is not known.
- The fallback-instancing explanation is read from code and matches three measurements. No run has yet compared
  packed and unpacked attributes.
- Profile shares come from traced runs; JS sampling inflates JS more than native time.
- Class-3 stalls (200–833 ms) have no cause yet.
- The 2–3K projections extrapolate a 5-view regression and one second map (Fallen Star).
- The per-sub-draw cost of indirect offset arrays is inferred from `setVertexBuffer`'s traced cost; no indirect draw ran.
- Effort figures for (a) phases and for (b) are estimates; the ported-file counts for (b) are measured (arch §8).
- No M-series Pro device was measured; OQ-2's target class beyond the M4 Max is untested.
