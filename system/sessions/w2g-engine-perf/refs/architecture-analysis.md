# Engine and game — architecture analysis: three.js or our code

*Written 2026-11-29 from the working tree as it stands (200+ uncommitted files from other chats, the 11-22/11-23 terrain
edits in `Terrain.ts`, `Material.ts` and `world/runtime/*` included). Read and grep only; nothing was built or run.*

> Two questions: (1) is three.js r187 what stands between this engine and Control-class graphics with no freezes, or is
> it our own code; (2) how hard is an own WebGPU renderer under the engine API. It builds on, and does not redo,
> `rendering-richness-and-scale.md` (research `#1`–`#16`) and `performance-and-optimization.md` (perf `#1`–`#40`).
> `guess:` marks a claim no code or doc backs.

Path prefixes:

- `E:` = `wow-two-games.engine/engineering/codebase/wow-two-games-engine/src/`
- `P:` = `wow-two-games.play/engineering/codebase/play.frontend-services/apps/web/src/game/`
- `T:` = the engine's `node_modules/three/src/` (three `0.187.0`); `TX:` = `node_modules/three/examples/jsm/`

---

## Verdict

- **three.js is not today's limiter; our code is.** Every freeze measured or found in code traces to our code paths,
  made easy to hit by three's compile model:
  - shaders compile on first draw because nothing warms them (`compileAsync` has 0 call sites in engine or play);
  - a changed light set, MRT layout or tier recompiles every lit material, and we change all three at run time;
  - main-thread builds run unbudgeted: terrain tile meshes, a recipe's first build, impostor bakes, a room's whole zone.
- The visual gap to Control is mostly ours as well:
  - low-poly code recipes with per-pixel procedural noise and no textures;
  - no GI, no reflections, no volumetric light;
  - one shadowed sun and a handful of pooled lights.
- three's own costs are real but sit further out:
  - per-draw CPU: every node-material draw is a full refresh, and each pass traverses the scene again;
  - shader permutations keyed on lights, MRT and instance capacity;
  - forward-only lighting.
  - They bite past ~1.5–2K draws a frame (Cold Kettle's depot already draws 1,794) or once lights go dynamic.
- The hard ceiling for Control's ray-traced features is WebGPU itself: no ray tracing, bindless, mesh shaders,
  multi-draw-indirect or 64-bit atomics. An own renderer does not cross it.
- Option (b), an own WebGPU renderer, costs about 6–9 engineer-months (guess):
  - ~73 files (~18K LOC) ported, plus ~15–25K LOC of new renderer;
  - first a render facade, since the engine API today *is* three (`Engine.renderer/scene/camera`, `root: Group`
    everywhere, TSL `NodeMaterial`s).
  - It buys explicit pipelines, flat draw lists and a GPU-driven path; it removes no freeze that S–M fixes inside three
    cannot.
- Option (c), a full rewrite, is not justified:
  - 81 % of engine LOC (72K of 89K) imports no three: net, bots, world documents, 310 recipe files, terrain CPU,
    physics, input, audio;
  - rewriting it buys nothing for either goal.
- Recommended order:
  - fix the compile and budget problems inside three first (S–M, weeks);
  - bake materials and go GPU-driven for terrain and scatter (research `#3`–`#6`);
  - build the render facade;
  - decide (b) with timestamp data from the target laptop.

---

## 1. Render path

### Today

- One render function: `E:render/Pipeline.ts:220-233` calls `RenderPipeline.render()`. Each frame draws:
  - the scene pass `pass(scene, camera)` (`Pipeline.ts:286`) with an MRT of colour, view normal (with AO) and velocity
    (with TRAA) (`:291-293`);
  - GTAO at 0.75 scale on `high` (`:319`);
  - fog, exposure, bloom (three's `BloomNode`, 5 mips: `TX:tsl/display/BloomNode.js:156`), TRAA, AgX, grade, FXAA or
    SMAA, and a veil (`:337-373`).
- Shadows: one `DirectionalLight` with `CSMShadowNode`, 0/2/3/4 cascades of 1024²/2048² by tier, `PCFShadowMap`
  (`E:render/Environment.ts:172-173`, `:325-358`, `E:core/Quality.ts:27-80`).
  - Far cascades refresh at half rate, or at `stableShadowHz` in an arena (`Environment.ts:407-414`; play sets 30 Hz,
    `P:Game.ts:236-239`).
- Extra renders:
  - `SnowCover` redraws a 256² top-down depth every 15 frames (`E:render/SnowCover.ts:254-255`; 12 draws, 0.3–0.5 ms
    CPU, v0.9 iteration 70);
  - impostor atlases bake through `renderer.render` on the main thread (`E:world/runtime/Impostors.ts:289-290`);
  - PMREM sky bakes at most every 300 ms while the sky changes (`Environment.ts:305-322`).
- Passes a `high` frame: scene, 3 cascades, GTAO, bloom (high-pass, 5 × 2 blurs, composite), TRAA, output.
  - guess: 18–20 render passes from three's node sources.

### Where per-frame CPU goes inside three r187

| Step | Code | Per frame |
|---|---|---|
| Matrix update | `T:renderers/common/Renderer.js:2095`: `scene.updateMatrixWorld()` on every `_renderScene` | once for the scene pass and once per cascade (`T:nodes/lighting/ShadowNode.js:656` renders the scene per cascade): 4× on `high`, 5× on a snow-cover frame |
| Traversal + frustum cull | `T:renderers/common/StandardDrawingPipeline.js:182-230` | the whole graph per render, culled by bounding sphere per object; `LodInstances.update` runs inside it (`:197-199`) |
| Sort | `Renderer.js:2150-2154` | opaque and transparent lists per render |
| Render object lookup | `T:renderers/common/RenderObjects.js` `get()`: a 4–5 key `ChainMap` per draw | per draw per pass |
| Refresh check | `T:materials/nodes/manager/NodeMaterialObserver.js:1075`: `FULL` whenever the material has any node property (`containsNode`, `:386-403`), is skinned, is dynamically instanced, or the MRT has velocity (`:220-226`) | every TSL material is a node material, so every draw takes `FULL`; `object.static` is checked only after this return (`:1118`) and cannot help |
| Bindings | `Renderer.js:4076-4083` → `T:renderers/common/Bindings.js:450-607`: walks every uniform of every group; `device.queue.writeBuffer` per changed buffer (`T:renderers/webgpu/utils/WebGPUBindingUtils.js:205-281`) | per draw per pass |
| Encode | `T:renderers/webgpu/WebGPUBackend.js:2241` `draw()` → `_draw` (`:2042`): pipeline, bind groups, up to 7–9 vertex buffers (our separate attributes, `E:assets/AssetLibrary.ts:63-87`), draw | per draw |

### Cost

- Measured at the valley spawn (perf doc): 402 draws, 4.6 M triangles.
  - 720p: 3.85 ms, of it 3.39 ms CPU.
  - 1080p: 5.6 ms; above 720p, pixels dominate.
- guess: at most 8.4 µs CPU a draw on an M4 Max, an upper bound, since the CPU figure includes the systems.
- Cold Kettle draws 946 at the spawn, 1,794 at the depot and 1,148 at the mast lip (v0.9 iteration 67).
  - guess: by the same rate, the depot spends up to ~15 ms on submission alone.
- That puts three's per-draw cost on the critical path at that map's scale.

### Root cause

- three.js: the per-draw `FULL` refresh, per-object uniform buffers and one traversal per pass.
- Ours: the draw count (#4), velocity on every draw from TRAA, and no `BundleGroup` (0 uses).

### Fix inside three

- `BundleGroup` around static batches (S). Bundles skip culling; research [95] saw 23.7 → 15.9 ms on 8,000 meshes.
  - guess: smaller here, since `FULL` refresh still runs at record time only.
- Fewer draws (#4) (M).
- `scene.matrixWorldAutoUpdate = false`, with one engine-driven `updateMatrixWorld` a frame (S).
  - Cascades render the same scene, so the 3 extra updates are pure waste.

### Own renderer

- One cull per frame, with per-cascade masks or a GPU cull.
- Transforms in one storage buffer written once a frame; static bind groups per material.
- Render bundles or `drawIndexedIndirect` per pipeline batch.
- guess: submission drops below 1 µs a draw.

---

## 2. Scene graph

### Today

- One `Scene`, one `PerspectiveCamera` (`E:core/Engine.ts:71-72`).
- Terrain: one `Mesh` per drawn tile, kept invisible while cached (cache 640, `E:terrain/Terrain.ts:468`), plus a
  caster `Mesh` per tile per cascade level (`Terrain.ts:664`).
- Props: one `InstancedMesh` per part × material × level per build group (`E:assets/AssetLibrary.ts:284-305`).
- Nature: near and far batches per layer with impostor batches (`E:world/runtime/ScatterRuntime.ts`).
- Characters: skinned hierarchies.
- `matrixAutoUpdate = false` on terrain tiles, casters, impostors and character meshes (`Terrain.ts:258, 667, 740`,
  `Impostors.ts:477`, `Character.ts:150`); every other object keeps it on.

### Counts

- No Object3D count is recorded anywhere.
  - guess: 1.5–4K objects at the valley spawn (up to 640 tile meshes, a few hundred casters, ~150–300 instanced
    meshes, ~60–70 bones a soldier); more in Cold Kettle.
- Measured draws: 402 at the spawn and ~540 in a pocket (research §1).

### Cost

- guess: 0.3–1 ms a frame for 4–5 full traversals plus 4–5 `updateMatrixWorld` passes. It never shows in a measurement:
  the trace times `render` as one span.

### Root cause

- three.js: re-traversal per pass, and `updateMatrixWorld` per `_renderScene`.
- Ours: hierarchy breadth, since the terrain keeps cached tiles in the graph.

### Fix inside three

- One matrix update a frame (S).
- Take cached, undrawn tiles out of the graph instead of hiding them (S).
- `BundleGroup` (S).

### Own renderer

- Flat arrays of draw items; the scene graph only for authoring and animation.

---

## 3. Materials and shaders

### Today

- Assets: 102 material ids (`E:assets/Types.ts:114`), all procedural TSL in object space, no UVs, no textures (3,117 LOC
  under `E:assets/materials/`).
- Terrain: one ~730-line TSL material (`E:terrain/Material.ts`). The uncommitted edits add tier and distance branches
  (`If(full …)` and `If(medium …)` at `:232-266`, the relief fade at `:641-647`).
- 22 `new *NodeMaterial(` call sites across the engine.

### Distinct pipelines, and what keys them

- The pipeline key is per render object: material cache key + geometry attributes + the `Nodes.getCacheKey` of lights,
  shadow map, environment and fog (`T:renderers/common/nodes/NodeManager.js:686-727`; `RenderObject.js:997-1038`).
- `LightsNode.customCacheKey` hashes each light's **id** (`T:nodes/lighting/LightsNode.js:153-178`):
  - adding, removing or hiding a light rebuilds every lit material's node graph and WGSL;
  - a hidden light (`visible = false`) is never projected (`StandardDrawingPipeline.js:184`), so hiding counts as
    removing.
- The MRT layout is part of the fragment shader: velocity on with TRAA, normal on with AO (`Pipeline.ts:291-293`).
- Instance capacity is baked into the shader: matrices live in a uniform array sized by capacity up to 64 KiB
  (`T:nodes/accessors/InstanceNode.js:45-53`). We round capacities to 16/64/256/1024 to share shaders
  (`E:assets/InstanceCapacity.ts:1-17`).
- Optional vertex attributes (`aGrainDirection`, `aCoord`) change the vertex layout per part (`AssetLibrary.ts:72-82`).

### When they compile

- On first draw, synchronously:
  - `Pipelines.getForRender` builds the node graph in JS (`T:renderers/common/Pipelines.js:166-224`);
  - `device.createRenderPipeline` is the sync call (`T:renderers/webgpu/utils/WebGPUPipelineUtils.js:262`);
  - the async path runs only under `compileAsync` (`:291`, `Renderer.js:1019`), which has 0 call sites in engine or
    play.
- Zone streaming accepts it: "Its first frame builds the group's shaders: one new group a frame while playing"
  (`E:world/runtime/ZoneStreaming.ts:422-423`).

### Cost, and the freeze leads

| Lead | Where | Measured |
|---|---|---|
| Cold shader cache on a first visit | no warm-up anywhere; sync compile at first draw (above); a new unit's groups compile one a frame (`ZoneStreaming.ts:422`) | first load after a build: worst frame 39 s → 2.1 s, 51 → 14.4 s to play (v0.9 iteration 67); 110 programs on first draw (perf `#8`) |
| `LightPool` 7.8 s | `E:world/runtime/LightPool.ts:1-8`: a fixed pool, never removed, only moved | 7.8 s once mid-load on Cold Kettle; about 1 s a light while playing (iteration 67) |
| Room light toggles | a room keeps the runtime's own socket lights (`P:Game.ts:276-279`), and `ZoneRuntime.syncSocketLights` sets `light.visible = fraction > 0` on every prop-state change (`E:world/runtime/ZoneRuntime.ts:609-618`) | guess: each lamp a prop state turns on or off changes the light set and recompiles every lit material mid-match; a candidate for the open "100–300 ms hitches every 5–15 s in a room" (v0.9 iteration 74, unchecked) |
| Quality-tier switch ~6 s (figure from the coordinator; no doc records it) | `Engine.setQuality` (`E:core/Engine.ts:183-188`) → `Pipeline.build` (new pass and MRT, `Pipeline.ts:206, 276-381`) and `Environment.buildLight` (new `DirectionalLight` and `CSMShadowNode`, new light id and cascade count, `Environment.ts:178, 325-358`) | every pipeline in the scene rebuilds: new MRT, new light id, new shadow layout |
| Tier probe measures the rebuild | `P:quality/AutoQuality.ts:120-135` calls `setQuality` up to 3 times in the menu; `MenuTierProbe.add` (`:24-41`) counts every frame after its 400 ms warm-up | guess, from code: a rebuild frame longer than ~600 ms fills the `medium` window by itself, so a machine that misses `high` always gets `low` |

### Root cause

- Ours: no warm-up, light visibility toggles, and run-time tier switches that rebuild lights and chain.
- three.js: compile on first draw; light ids in the shader key; capacity in the shader.
- browser: the GPU-process compile cost, and a cache that a code change empties.

### Fix inside three

- `compileAsync` (S):
  - per streamed unit before it shows (`ZoneStreaming` already prefetches 2 units ahead, `:268-272`);
  - at load behind the loading screen;
  - for the target tier before switching, and every tier in the menu once.
- `DynamicLighting` (`TX:lighting/DynamicLighting.js:6-8`: lights "batched into uniform arrays so light count changes
  do not recompile materials") and intensity 0 in place of `visible = false` (S–M).
- Keep the sun light and the MRT layout across tiers; change map size and cascade count only through uniforms where
  possible (M).
- Fix the probe: skip the frames that follow a `setQuality`, or warm the trial tier with `compileAsync` first (S).

### Own renderer

- An explicit permutation table, compiled once with `createRenderPipelineAsync`.
- Lights in storage buffers (clustered), never in the shader key.
- Instance data in storage buffers, never in the shader.
- The browser's compile cost stays: warm-up is needed under any engine.

---

## 4. Asset pipeline

### Today

- Recipes build to typed arrays in Web Workers (`E:assets/BuildPool.ts:43, 69`; up to cores − 1 workers) and transfer
  back without a copy.
- `toGeometry` makes one `BufferGeometry` with 7–9 separate attributes (`AssetLibrary.ts:63-87`); three uploads each as
  its own GPU buffer on first draw.
- One merged mesh per material per build (architecture § Assets).
- Terrain bakes in `BakePool` workers (`E:terrain/BakePool.ts:131`).
- No textures except terrain masks (`DataArrayTexture`, `E:terrain/Material.ts:323`), impostor atlases and the sky.
- KTX2 is unused.

### Cost

- GPU memory 216 MB, 168 MB of it textures and render targets (perf doc); script heap ~200 MB.
- Main-thread prop builds 101 (1.0–1.2 s) → 0 since iteration 73.
- Open:
  - a recipe's first build, its occlusion bake, still runs on the main thread, up to ~145 ms in one slice
    (iteration 67, unchecked);
  - an app-only recipe builds on the main thread (`ZoneStreaming.ts:408`).

### Root cause

- Ours: the occlusion bake on the main thread, separate attributes per vertex (perf `#29`), and no texture path.
- three.js: buffers upload at first draw, one buffer per attribute.

### Fix inside three

- Occlusion bake in the worker (S).
- Pack masks into one interleaved attribute (S–M).
- Bake materials to texture arrays at load (research `#3`, M).

### Own renderer

- One vertex and index arena per pool, uploads at stream time, interleaved layout.
- guess: a few % of GPU time saved; the gain is CPU.

---

## 5. Streaming

### Today

- Zone streaming builds by region or 128 m cell, nearest first, in slices (`ZoneStreaming.ts:260-288`):
  - 4 ms a frame while playing and 40 ms while loading (`P:Game.ts:119-120`);
  - one new group a frame while playing (`:422`);
  - a slice is never cut short.
- Scatter: persistent batches, instance ranges per cell, doubling on full (`ScatterRuntime.ts:568-573, 626-634`).
  - Impostor atlases bake on the main thread when a layer first needs one (`:534-538`).
  - A re-snow bakes one atlas a frame (`:301-307`): 14–19 ms frames for 12 frames (iteration 72).
- Terrain: quadtree selection each frame.
  - `createMesh` runs for every newly drawn tile in the same frame with no budget (`Terrain.ts:431-433, 731-747`;
    perf `#13` still open).
  - Re-baked tiles swap at most `SWAPS_PER_FRAME` (`:508-527`).
  - Edge morph rewrites geometry on the CPU when neighbours change (`:449-464`).
- LOD: `LodInstances.update` re-bins every placement of a batch on any camera move (`E:assets/LodInstances.ts:217-241`).

### Freeze lead: a room builds every unit before play

- `P:Game.ts:916-921`: `if (this.room) await this.stream.all(LoadTimeout)`.
- The cause sits in `Game.ts:276-279`: in a room, the pool is off because "the pool follows no prop part state"
  (iteration 67, unchecked).
- Before streaming this was "an 8.6 s main-thread task and an 11 s frame" on Cold Kettle's 2,252 placements; now it is
  sliced at 40 ms, but play waits for all of it.

### Cost

- Walking freezes of 108–138 ms (perf `#11`) are gone: 0 of 1,740 frames over 33 ms on the hillside walk (play v0.9
  iteration 9).
- The 60 s live walk holds no engine frame over 50 ms (iteration 74).
- In a room, 100–300 ms hitches every 5–15 s are still untraced (iteration 74, open).

### Root cause

- Ours: unbudgeted tile meshes, main-thread impostor bakes, the room's `all()`, and the pool's lack of prop state.

### Fix inside three

- Budget tile creation per frame and share one index buffer (S).
- Bake impostors in idle frames or ahead under the loading screen (S).
- Make `LightPool` follow part state, or move to `DynamicLighting` (#3); rooms can then stream (S–M).
- `compileAsync` per unit (#3).
- CDLOD terrain: one shared patch and heights in a texture, so no per-tile meshes (research `#5`, M).

### Own renderer

- The same work, done in GPU arenas.
- Streaming is engine logic, not renderer: these fixes are needed either way.

---

## 6. Threading

### Today

- Workers: terrain bake (`BakePool`) and recipe builds (`BuildPool`).
- Main thread:
  - the frame loop and every system;
  - Rapier, stepped in `fixedUpdate` (`E:physics/System.ts:84-103`);
  - the room client and prediction;
  - audio (`E:audio/AudioSystem.ts`, WebAudio);
  - the HUD (Vue), streaming and render submission.
- The room server is its own Node process.

### OffscreenCanvas with `three/webgpu`

- three supports it:
  - `CanvasTarget` takes `HTMLCanvasElement|OffscreenCanvas` (`T:renderers/common/CanvasTarget.js:16`);
  - the backend handles a canvas without `setAttribute` (`WebGPUBackend.js:351`);
  - the loop uses the context's `requestAnimationFrame` (`T:renderers/common/Animation.js:75`).
- Our blockers:
  - `Engine` reads `window.devicePixelRatio`, `canvas.clientWidth` and a `ResizeObserver` (`E:core/Engine.ts:312-331`);
  - input listens to DOM events (`E:input/System.ts`);
  - audio needs the main thread;
  - play's `Game` mixes the Vue store, HUD, settings and engine objects in one class (`P:Game.ts`, 1,099 lines).
- Moving the render to a worker means moving the whole engine and game simulation into it, with input, audio and HUD as
  messages.

### Cost

- guess: the main thread carries the 2–4 ms of systems and submission plus every long task; nothing isolates the
  render from Vue, GC or the network.

### Root cause

- browser: one JS thread for the DOM and WebAudio.
- Ours: the game is written against the DOM and the engine in one thread.

### Fix

- Inside three: render plus simulation in a worker (L for play, M for the engine).
  - Rapier could move to a worker alone (M), but the character and props read it synchronously each step.

### Own renderer

- Same constraints; no gain over three here.

---

## 7. Simulation tick

### Today

- `FixedStepClock` runs at 60 Hz with at most 5 steps a frame; a longer stall drops its backlog (`E:core/Time.ts:31-37`,
  `Engine.ts:60, 127, 383-388`).
- Prediction replays pending inputs on each room update, 20 a second (`E:net/Prediction.ts:66-86`); a correction eases
  over ~100 ms and above 2 m it snaps (architecture § Real-time rooms).
- The room server ticks from a 4 ms `setInterval` (`E:net/RoomHost.ts:115`).
- Bots search paths in the room (`E:bots/Brain.ts:666`).

### Cost

- Room server: 0.13 ms a tick at 8 players (perf `#31`); AS-07 records a worst tick of 5.87 ms against 4 ms with
  1 human and 9 bots.
- Client: guess, under 0.5 ms a frame for replay and snapshot apply. No measurement isolates it.

### Freeze leads here

- A shader-compile stall (2.1 s cold) or a tier rebuild (~6 s) drops all but 5 steps.
  - In a room, the own player sends no inputs for the lost time and stands still.
  - Others jump when interpolation resumes.
  - guess: a correction or teleport may follow.
- The render freezes cost netcode quality as well as frames.
- The room's `all()` build (#5) delays joining by the whole zone's build time.

### Root cause

- Ours: the stall sources in #3 and #5. The tick itself is not a renderer issue.
- AS-07 (bots on the server) and AS-08 (bytes on the wire) do not move with any renderer choice.

---

## 8. Coupling to three

### Counts

Measured with `grep` and a classifier over `import … from 'three/…'` (`classify.py` and the JSON lists in this folder).
"Kind" sorts each file by what it uses: shader/render (TSL, addons, materials, renderer), scene (Object3D, meshes,
lights), geometry, math-only.

| Module | Files | Files importing three | `three/webgpu` / `three/tsl` / addons imports | LOC of those files | Kinds | What swap (b) touches | Effort |
|---|---|---|---|---|---|---|---|
| `core` | 9 | 2 | 2 / 0 / 0 | 628 | render 2 | `Engine` creates `WebGPURenderer`, owns `Scene`/`PerspectiveCamera` as public API (`Engine.ts:69-72, 146-152`), reads `renderer.info`, `_nodes.nodeFrame`, `backend.device` (`:131-137, 304`); `GpuTiming` on three's timestamp backend | M (the facade lives here) |
| `audio` | 6 | 0 | — | 0 | — | nothing | — |
| `math` | 4 | 0 | — | 0 | — | nothing | — |
| `render` | 11 | 7 | 7 / 6 / 7 | 2,018 | render 7 | all of it: post chain on six three addons (GTAO, bloom, denoise, FXAA, SMAA, TRAA), CSM, PMREM, sky, fog, precipitation, snow cover, fog beam | L |
| `physics` | 9 | 0 | — | 0 | — | nothing (`PoseTarget` is structural) | — |
| `input` | 4 | 0 | — | 0 | — | nothing | — |
| `terrain` | 25 | 7 | 10 / 3 / 0 | 2,479 | render 5, geometry 2 | `Material.ts` (733 lines of TSL), tile and caster meshes, water, `ScatterSystem`, `MaskWrite` (`copyTextureToTexture`) | M–L |
| `assets` | 363 | 24 | 24 / 21 / 0 | 3,883 | render 22, scene 2 | 20 TSL material files and the library (3.1K LOC) rewritten; `AssetLibrary`/`LodInstances` keep their instancing semantics; the 310 recipe files touch no three | M |
| `characters` | 9 | 7 | 7 / 0 / 4 | 1,277 | render 2, scene 5 | `GLTFLoader`, `MeshoptDecoder`, `SkinnedMesh`, `AnimationMixer` (`Model.ts`, `Character.ts`); our renderer must skin; bones stay Object3D | M |
| `world` | 46 | 11 | 11 / 2 / 0 | 4,057 | render 2, scene 8, math 1 | `Impostors` (bakes through `renderer.render`, TSL quads), `PropSocketEffects` (`Sprite`); the zone, scatter and light runtimes are scene-only | M |
| `controllers` · `combat` · `editor` · `net` · `bots` | 72 | 0 | — | 0 | — | nothing | — |
| `fx` | 9 | 6 | 6 / 3 / 0 | 1,764 | render 3, scene 1, math 2 | particles, tracers and impact marks (TSL, dynamic instancing) | S–M |
| `destruction` | 9 | 2 | 2 / 1 / 0 | 656 | render 1, scene 1 | `PropDebris` material | S |
| **Engine `src/` total** | **576** | **66** | **69 / 36 / 11** | **16,762 of 89,029 (19 %)** | render 44 (10.4K LOC), scene 17 (5.1K), geometry 2, math 3 | — | — |
| Engine `tests/unit/` | 357 | 60 | — | 7,085 | 9 touch TSL, renderer or `NodeMaterial` | ~9 rewritten for (b); all 60 for a scene-graph swap | S–M |
| `apps/studio` + `apps/designer` | — | 30 | — | ~8K | render 24 (6.4K LOC) | views and the designer scene build their own three objects | M |
| Play `src/game/` (non-test) | 115 | 19 | — | 3,848 | render 4 (`DeathView`, `TeamMark`, `ArenaThrows`, `AlarmStations`; 1,056 LOC), scene 10, math 5 | the 4 render files; and 41 uses of `engine.scene/camera/renderer` in 20 files (`Game.ts` 8, `DeathView.ts` 7) | S for (b1); M for (b2) |
| Play tests | — | 5 | — | — | — | build three scenes to check rendering | S |

### Which engine APIs hand three types to games

- `Engine.renderer: WebGPURenderer`, `Engine.scene: Scene` and `Engine.camera: PerspectiveCamera` (`Engine.ts:69-72`).
- `root: Group` on every runtime: `Terrain`, `ScatterRuntime`, `ZoneRuntime`/`ZoneBatch.object`, `LightPool`,
  `PropAttachments`, `PropSocketEffects`, `PropVisual`, `TerrainScatter`, `Water`.
- `Environment.keyLight: DirectionalLight`.
- `AssetLibrary.instantiate(): Group` (`AssetLibrary.ts:284`).
- `Character.root` and bones as `Object3D`; `HeldItem` fingers as `Object3D[]`.
- `MaterialLibrary` materials as `MeshStandardNodeMaterial`.
- 81 non-private signatures return a three class.

### Does play import three directly?

- Yes: 24 files (19 non-test). Play builds its own meshes and TSL materials in 4 files.
- It reads `engine.scene`, `engine.camera` and `engine.renderer` in 20 files.

---

## Option (b): an own WebGPU renderer under the engine API

- Precondition: an engine render facade the game talks to instead of three:
  - handles for meshes, instance batches, lights, materials by id, cameras, passes and render targets;
  - the scene graph only for transforms and animation.
- Without it, "under the engine API" is impossible, since the API today is three.
  - Touches: 66 engine files, 19 play files and 30 app files.
  - guess: 1–1.5 months.

### Two variants

- (b1) Keep three's math, `Object3D` graph, `BufferGeometry`, loaders and animation as data; replace `WebGPURenderer`,
  `RenderPipeline`, node materials and TSL.
  - Port:
    - engine: 44 render-kind files, ~10.4K LOC; ~8–9K of it TSL to re-express as WGSL modules or our own small
      material DSL, MaterialX noise included (`mx_noise_float`, `mx_worley_*`, `mx_cell_*`);
    - apps: 24 files, ~6.4K LOC;
    - play: 4 files, ~1.1K LOC;
    - tests: ~9.
  - New code:
    - device, swap chain and render graph;
    - pipeline and bind-group caches; a transform and uniform arena; instancing; skinning;
    - CSM and spot shadows; PMREM/IBL;
    - ~8 post passes: GTAO, bloom, TAA/TAAU, FXAA, SMAA, denoise, fog, tone map;
    - MRT, timestamps, device-loss recovery.
    - guess: 15–25K LOC. For scale: three's `renderers/common` + `renderers/webgpu` + `nodes` + `materials/nodes` hold
      87.6K lines with docs, and the post nodes we use 3.4K.
  - Lost: three's WebGL2 fallback (`Engine.ts:150` `forceWebGL`). WebGPU is the baseline on every target browser
    (research §3.1).
  - Total: ~73 files and ~18K LOC ported, plus 15–25K new.
  - guess: 6–9 engineer-months to parity, before any visual gain.
- (b2) Also own the scene graph and math:
  - every three-importing file: 66 engine, 24 play, 30 apps, 60 tests;
  - ~31–35K LOC touched (16.8K engine, 4.2K play, ~8K apps, 7.1K tests);
  - guess: +2–3 months on (b1), for little frame gain once (b1) has flat draw lists.

### What (b) buys that three cannot reach cheaply

- One cull, flat draw lists, one transform buffer, no per-draw `FULL` refresh (#1).
- Explicit permutations, lights outside the shader key, instance data outside the shader (#3).
- A deferred or visibility-buffer path that decouples lights from materials.
- GPU-driven culling and indirect draws as the default path, not an experiment.
  - three's `MeshletDrawingPipeline` and `VisibilityBufferDrawingPipeline` are experimental (research §3.2).

### What (b) does not buy

- No freeze fix that #3 and #5 cannot make inside three.
- No ray tracing, bindless, mesh shaders or MDI (WebGPU).
- No relief from the browser's compile cost or its single main thread.

## Option (c): full rewrite

- 72K of 89K engine LOC import no three: `net` 6.7K, `bots`, `world/document`, 310 recipe files (~41K LOC), terrain CPU,
  `physics`, `input`, `audio`.
  - Their designs are not what limits frames or looks: the room tick is 0.13 ms at 8 players, recipes build in workers.
- A rewrite repeats (b2) and adds months of parity work on systems that already pass their tests (4,539 engine tests,
  iteration 74).
- Not justified.

---

## Control-class against this engine

guess: Control's PC and Mac renderer from public knowledge — deferred lighting with many shadowed lights, precomputed
voxel or probe GI with ray-traced indirect on RT hardware, ray-traced reflections and contact shadows, volumetric
light, dense authored PBR textures, heavy GPU particle destruction, temporal upscaling (DLSS / MetalFX). The Mac port's
exact RT set is unverified.

| Feature | WebGPU 2026 | three r187 | Ours today | Gap owner |
|---|---|---|---|---|
| Ray-traced reflections, GI, shadows | absent (research [81]) | — | — | WebGPU |
| Probe or voxel GI (baked) | yes (compute) | `LightProbeGrid` (`TX:lighting/LightProbeGrid.js`) | none: hemisphere + PMREM sky | ours |
| Screen-space reflections | yes | `SSRNode` | none | ours |
| Many lights | yes | forward, light ids in the shader key; `ClusteredLighting`/`DynamicLighting` in examples | fixed pool of a few; one CSM sun | three.js (forward key) + ours |
| Volumetric light and fog | yes (froxels) | none stable | height fog, `FogBeam` | ours |
| Authored textures, many materials | yes, no bindless (texture arrays) | KTX2, texture arrays | 0 textures; per-pixel noise (terrain 59–70 % of the frame, perf `#20`) | ours (+ WebGPU bindless) |
| Dense geometry, GPU-driven | compute + indirect, no MDI or mesh shaders | `setIndirect` (`T:core/BufferGeometry.js:253`), `BundleGroup`; meshlets experimental | CPU culling per batch, ~8 µs CPU a draw | three.js (per-draw) + ours |
| GPU particles | yes | TSL compute | CPU-written `DynamicDrawUsage` instances (`E:fx/Particles.ts`) | ours |
| Temporal upscaling | TAAU; no ML upscaler | `TAAUNode` | TRAA + plain scale 0.6–1 | ours (+ WebGPU for ML) |

- Reachable on WebGPU: Control's raster tier (baked GI, SSR, volumetrics, PBR textures, many lights, TAAU) on the
  target laptop class (M-series Pro or Max).
- Not reachable on any web engine: the RT tier.
- three r187 holds most of the raster pieces as nodes or examples; adopting them is ours.

---

## Acceptance targets: what moves them

| Target | Today | Moves with | Renderer choice matters? |
|---|---|---|---|
| AS-14: no freeze while walking | solo: 0 of 1,740 frames over 33 ms (play v0.9 iteration 9); room: hitches every 5–15 s untraced (engine iteration 74) | #3 room light toggles, #5 budgets; trace a room session first | no |
| AS-14: ten soldiers at a quarter of the draws | met: 10 add 100 draws on `high` and 90 on `medium`, 49 / 39 on the authored patrol (play v0.9 iteration 9) | — | no |
| AS-14: automatic tier | `AutoQuality` exists (`P:quality/AutoQuality.ts`); the probe probably reads the tier rebuild as frame cost (#3) | fix the probe (S) | no |
| AS-14: `medium` 0.81 of `high` against 0.7 | `medium` keeps scale 0.85 (`Quality.ts:42`); the cost is terrain pixels; an arena caps the canvas to 1080p, so the DPR gap vanishes (`P:Game.ts:235`) | `medium` scale ~0.7 with TAAU and velocity; baked terrain material (research `#2`–`#4`) | no |
| AS-13: playing in 2.5 s on six workers | 2.69 s | terrain bake gate, Rapier, first-visit compile (`compileAsync` in parallel with the bake) | slightly: warm-up only |
| AS-07: worst room tick 4 ms | 5.87 ms with 9 bots | `bots/` path budget (`Brain.ts:666`) | no: Node server |
| AS-08: 3,200 B/s | 3,613 B/s | protocol | no |

---

## Top-10 structural problems, ranked

Ranked by what blocks the two goals (no freezes; Control-class raster), then by gain per cost.

| # | Problem | Tag | Evidence | Fix in three | Own renderer |
|---|---|---|---|---|---|
| 1 | Shaders compile on first draw, never warmed, and three keys them on light ids, MRT layout and instance capacity; we change lights (room `visible` toggles), MRT and the sun at run time | ours + three.js | 0 `compileAsync` call sites; `WebGPUPipelineUtils.js:262`; `LightsNode.js:153-178`; `ZoneRuntime.ts:617`; `Engine.ts:183-188` → `Pipeline.ts:276`, `Environment.ts:325`; cold first visit 2.1 s worst frame; `LightPool` 7.8 s; tier switch ~6 s (coordinator) | S–M: `compileAsync` per unit and tier, `DynamicLighting`, intensity 0 in place of hiding, stable MRT and sun across tiers | explicit permutations, lights in buffers |
| 2 | Main-thread content work without a budget: terrain tile meshes, a recipe's first occlusion bake, impostor bakes, a room's whole zone before play | ours | `Terrain.ts:431-433, 731`; iteration 67 open item (~145 ms); `Impostors.ts:289`, `ScatterRuntime.ts:534-538`; `Game.ts:919` with `:276-279` | S–M | same work, same fix |
| 3 | Richness bought with per-pixel ALU: procedural noise materials, no textures, no mips of detail | ours | terrain 59–70 % of the frame at ≥1080p (perf `#20`); 102 procedural materials, 0 textures | M: bake at load into texture arrays (research `#3`, `#4`) | no change |
| 4 | Per-draw CPU in three's WebGPU path: `FULL` refresh on every node-material draw, per-object uniform buffers, one traversal and matrix update per pass | three.js | `NodeMaterialObserver.js:1075, 386-403`; `Renderer.js:2095, 4074-4100`; `ShadowNode.js:656`; ≤8.4 µs a draw on an M4 Max (guess); Cold Kettle depot 1,794 draws | M: `BundleGroup`, one matrix update a frame, fewer draws | flat draw lists, one transform buffer; the main gain of (b) |
| 5 | Draw structure: a mesh and a draw per terrain tile, casters per cascade, a mesh per part × material × level, CPU culling by one sphere per batch | ours | 226 terrain draws at the spawn (perf doc); `Terrain.ts:664`; `AssetLibrary.ts:284-305`; perf `#16` | M: CDLOD terrain, GPU culling + indirect (research `#5`, `#6`) | GPU-driven by default |
| 6 | Lighting model: forward with lights in the shader key, a small fixed pool, one CSM sun, no GI, no reflections | three.js + ours | `LightPool.ts:1-8`; `Environment.ts:325-358`; nothing adopts `LightProbeGrid`, `SSRNode` or `ClusteredLighting` | M: `ClusteredLighting`/`DynamicLighting`, `LightProbeGrid` per zone, SSR (research `#10`, `#11`) | deferred or clustered, decoupled from materials |
| 7 | The engine API is three: public `renderer`/`scene`/`camera`, `root: Group` on every runtime, TSL materials; play builds three objects in 19 files | ours | `Engine.ts:69-72`; 81 non-private three-typed signatures; §8 | M: a render facade (also the prerequisite for (b)) | required first |
| 8 | Everything on one main thread: systems, Rapier, streaming, prediction, audio, Vue HUD, submission | browser + ours | `Engine.ts:312-331`; `physics/System.ts:84-103`; `P:Game.ts` | L: engine and simulation in a worker on `OffscreenCanvas` (three supports it) | no gain over three |
| 9 | WebGPU feature ceiling: no ray tracing, bindless, mesh shaders, multi-draw-indirect or 64-bit atomics | WebGPU | research §3.1 [79–83, 23] | out of reach | out of reach |
| 10 | Tier design: `medium` keeps 0.85 scale and the full terrain path; the menu probe measures the tier-switch rebuild | ours | `Quality.ts:42`; AS-14 0.81 against 0.7; `AutoQuality.ts:24-41, 120-135` | S | no change |

---

## Not verified

- No figure here comes from the target laptop; every µs-per-draw and traversal cost is a guess from the M4 Max frame
  split and three's code.
- The ~6 s tier switch comes from the coordinator; no doc records it, so this analysis gives its code path only.
- The room-session hitches (100–300 ms every 5–15 s) have no trace yet. Candidates, untested:
  - light toggles (#1);
  - scatter batch grows;
  - unbudgeted tile meshes (#2);
  - impostor re-snow bakes;
  - GC from per-frame arrays.
- The Object3D counts are estimates; nothing records them.
- Control's exact renderer, and its Mac port's RT features, come from public knowledge, not sources read here.
- The (b) effort, in LOC and months, is an estimate. The ported-file counts are measured.
