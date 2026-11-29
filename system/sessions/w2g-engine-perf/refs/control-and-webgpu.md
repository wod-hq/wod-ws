# Control (Northlight, 2019) and browser WebGPU, November 2026

*Written 2026-11-29*

> What makes Remedy's Control look the way it does, what survives with ray tracing off, how the Apple-silicon port runs,
> and how much of it browser WebGPU and three r187 can do. It adds to
> `wow-two-games.engine/engineering/research/rendering-richness-and-scale.md` (2026-11-19, "the prior doc"). It
> repeats nothing that doc covers, except where a fact there is out of date (section 4.5).
> Every claim cites `[n]` (sources at the end). `guess:` marks an inference with no source. "Prior doc `[n]`" is a
> source from that doc's list.

## Verdict

- Control's look rests on three techniques:
  - Precomputed, path-traced voxel GI. Irradiance is stored in sparse volumes and sampled per pixel by position and
    direction. It is the lighting base on every platform [1, 2, 3].
  - A hybrid ray-traced layer on PC: 1-ray-per-pixel reflections, mirror reflections on glass, 1 m indirect diffuse
    and contact shadows for 2 lights. It costs 7.1–8.9 ms of a 16–19 ms frame on an RTX 3090 at 1440p [1].
  - Systemic destruction. Houdini-authored fracture hierarchies run with at most ~200 active rigid bodies on NVIDIA's
    physics engine, with event particles and decals, lit by the same GI and volumetric light [10, 11, 3].
- With ray tracing off, reflections fall back to SSR, probe or cube-map reflections, SSAO and plain shadow maps. The
  precomputed GI, volumetrics, PBR materials, destruction and art direction all stay [5, 6, 7].
  - That RT-free version shipped on PS4 and Xbox One and was called "CGI-esque" [7].
  - It is the honest target for a browser: everything in it maps to WebGPU compute and raster.
- WebGPU in November 2026 has no hardware ray tracing. An acceleration-structure proposal has been in draft since
  2026-10-13 [41]. Control's RT layer is therefore partial at best: screen-space, probe and compute-BVH stand-ins.
- three r187 already ships most of the RT-free stack:
  - GI: `LightProbeGrid`, `VXGINode` (voxel cone tracing) and `LightMapper` (section 4.5);
  - screen space: `SSRNode` with a REBLUR-style denoiser, `SSGINode`, `GTAONode` and `SSSNode`;
  - lights: `ClusteredLighting`;
  - post: `GodraysNode`, `VolumeNodeMaterial` raymarching and `TAAUNode`.
  - Missing: froxel volumetric fog, local reflection-probe blending and a learned upscaler (guess: no web API reaches
    MetalFX).
- The M-series target runs native Control's raster path well: an M1 Max runs it at ~85 fps at 2560×1600 with MetalFX
  from 2048×1200, High, RT not stated [19].
  - The browser gap is not shading power. The risk is freezes: a cold Metal pipeline compile takes 88–400 ms and
    blocks frames when it is called synchronously [28, 49] (section 5).
- The top new WebGPU fact since 2026-11-19 comes from three issue #35660, measured in Chrome 157 on macOS with an
  Apple GPU [28]:
  - A blocking `createRenderPipeline()` holds the GPU process's main thread for 88–145 ms and stalls page frames for
    33–100 ms. `createRenderPipelineAsync()` compiles on a Dawn worker thread instead.
  - three closed the mipmap case as won't-fix [28]. `compileAsync()` still skips shadow pipelines [29].
- The biggest shipped-product news is Roblox: its browser client moved from WebGL to WebGPU (DevForum, 2026-11-19).
  Its known issues list "game freezes" and "hitching when entering new areas" [31].

---

## 1. Control's renderer

### 1.1 Frame structure

- Northlight uses deferred lighting with a bindless material system: materials are indexed by id, with no per-draw
  bindings [1, 2].
  - Rasterised light culling is screen-tile based [1].
  - Levels hold "several thousand dynamic lights" [1].
  - Ray hits use a separate view-space 3D light grid sized to the RT range [1].
- The RT frame on PC (figure 46-2 of [1]):
  - shadow maps → opaque G-buffer;
  - RT opaque reflections, RT transparent reflections and RT indirect diffuse;
  - full-screen direct lighting → RT contact shadows → opaque primary pass → transparent objects → post.
  - Acceleration structures build on the async compute queue [1].
- Ray hits are shaded in one unified approximate PBR model: one any-hit and one closest-hit shader. Shading runs in a
  separate compute pass after tracing, to cut cache pressure [1].
- The acceleration structure uses the same LODs as rasterisation, to avoid self-intersection [1].
  - Opaque mesh particles are in it; blended particles are not.
  - Some alpha-tested vegetation is left out.

### 1.2 Global illumination without ray tracing

| Item | Value | Source |
|---|---|---|
| Method | Precomputed voxel GI. A path tracer bakes static geometry and selected lights into sparse volume textures; a lookup by position and direction returns hemisphere irradiance | [1, 2] |
| Voxel size | 25 cm in the GDC 2018 Northlight demo | [2] |
| Quantum Break lineage | Adaptive voxel tree with 4×4×4 children; 0.5 m / 2 m / 8 m voxel levels; 128 m streaming cells; up to 65 K diffuse probes a cell (≈ a 256² lightmap); 30–50 MB of diffuse GI a level; "more than 3 ms" per-pixel evaluation, unoptimised, Xbox One | [3] |
| Why volumes | No UVs; works with LOD models, dynamic objects and volumetric lighting | [3] |
| Specular | QB: ~1 000 auto-placed reflection probes a level, with per-voxel probe visibility to pick and blend probes | [3] |
| Screen space on top (QB) | Line-sweep AO 1.4 ms; screen-space diffuse 0.45 ms; SSR 0.5 ms + reflection occlusion 0.8 ms. All at 720p on Xbox One, for a 1080p output | [3] |
| Known flaws | Dynamic geometry does not feed the GI; trilinear stair-stepping; leaks through thin walls. SSAO was the glue for dynamic objects | [2] |

- guess: Control's "Global Reflections" setting, which needs SSR on [5], is QB's probe system [3]. No source names it.

### 1.3 Ray-traced features (PC, 2019)

| Effect | Design | Cost, RTX 3090, 2560×1440 (frame 1 / frame 2) [1] | Cost in fps share [5] |
|---|---|---|---|
| Opaque reflections | 1 ray a pixel, GGX-sampled; ray length 3 m at roughness 1 rising to ~200 m at roughness 0; misses sample the baked GI | trace 1.0 / 1.4, shade 1.4 / 1.1, denoise 0.8 / 0.8 ms | SSR High and Global Reflections cost 11 and 17 fps themselves; RT "comparatively low" on top |
| Transparent reflections | Primary ray finds the nearest glass, then 1 mirror ray a pixel, ≤60 m, then cube-map fade; nearest layer only | trace 0.8 / 0.3, shade 0.7 / 0.1 ms | up to 21 % |
| Near-field indirect diffuse | Cosine rays ≤1 m; a hit is shaded, a miss reads the baked GI. Also replaces SSAO as RT AO | trace 0.8 / 0.7, shade 0.8 / 0.6, denoise 1.1 / 1.0 ms | 13–16 % |
| Contact shadows | Only the 2 strongest point or spot lights a pixel, 1 jittered ray, short | trace 0.8 / 0.4, denoise 0.7 / 0.7 ms | 15–20 %, up to 27 % |
| RT debris | Debris enters the RT effects | — | 5–7 %, max 10 % |
| Acceleration structure | Async compute; compacted static BLAS; skinning written out by compute | 0.6 / 1.0 ms (async, outside the total) | — |
| Total | — | 8.9 ms of 19 ms; 7.1 ms of 16 ms | combined: one NVIDIA chart steps 120 → 110 → 90 → 62 fps as effects are added |

- Denoising takes about as long as tracing; 2 rays a pixel "often doubles the time spent in tracing" [1].
- Earlier anchor, the GTC Europe 2018 Northlight demo on an RTX 2080 Ti at 1080p [58]:
  - contact shadows 2.3 ms;
  - reflections 4.4 ms;
  - denoising 2.5 ms;
  - 9.2 ms in all.

### 1.4 Volumetric lighting and fog

- The GI volumes were built to light volumetrics too: QB names volumetric lighting as an advantage of volume GI [3].
- The PC "Volumetric Lighting" setting scales light-shaft sample count and resolution [5].
  - Its cost is up to 11 fps.
  - Low shows aliasing and temporal flicker [5].
- Consoles run "less accurate" volumetric lighting than PC [7].
- Not read: Remedy's REAC 2024 deck (connection refused). A search excerpt credits Northlight with "volumetric ray
  marching for selected lights in pixel shader", for an unstated game.

### 1.5 Destruction, physics, particles

- Source: Johannes Richter (Remedy), GDC Summer 2020, "Destructible Environments in Control: Lessons in Procedural
  Destruction" [12], read through two write-ups [10, 11].
- Physics:
  - Northlight runs the destruction logic; "NVIDIA's physics engine" simulates the rigid bodies [11]. guess: PhysX.
  - GamingBolt claimed in 2019 that the middleware is unnamed and "isn't Havok" [7].
- Authoring:
  - A Houdini Digital Asset builds pre-fractured hierarchies whose fragments hang on breakable connections.
  - Material metadata makes concrete, wood and glass break differently.
  - The tool went through ~20 updates in 2 years [10].
- Three debris layers [10]:
  - large fragments and props as rigid bodies;
  - small fragments as particles, rigid-body hierarchies and decals;
  - sparks, fire and dust as flipbook billboards or particles.
- Budget [10, 11]:
  - at most ~200 active rigid bodies on screen;
  - off-screen pieces are removed and idle pieces sleep;
  - collisions are delayed during big explosions;
  - large events skip intermediate fracture levels and go straight to particles.
- Performance testing was manual, with no automated tests [10].

### 1.6 Materials and textures

- GGX specular with spatially varying roughness; PBR "especially glass and glossy metal" carries the look [1, 7].
- Texture levels Low → Ultra change little: Ultra mostly sharpens distant textures [5].
- Max RT settings need VRAM [6]:
  - 6 GiB loses textures from 1440p up;
  - 8 GiB loses them from ultrawide 1440p up;
  - 11 GiB is needed for full 4K textures.
- MSAA is unusual [5]:
  - it is cheap: 4× → 2× gains only 2–4 fps;
  - it also smooths alpha-tested foliage and hair. guess: alpha-to-coverage.

### 1.7 Resolution, TAA, upscaling

- Quantum Break's base: lighting at 1280×720 for a 1080p output, with temporal reconstruction over 4 frames
  [3, 4].
- Control on PC has a temporal AA, which ghosts below ~60 fps [6].
  - A "Render Resolution" option scales down to 1280×720 [5].
  - DLSS at launch offered two internal resolutions per output, e.g. 1706×960 and 1280×720 for 1080p [5].
  - DLSS adds up to +89 % (quality mode) and +197 % (performance modes) under GPU load [5].
- The DLSS 2.0 patch (2020-03-26) added Quality, Balanced and Performance modes [13, search excerpt].
- Consoles had no RT and matched the PC High preset at 30 fps [7].
  - Xbox One X ran "likely native 4K"; PS4 Pro ran "around 1440p" [7].
  - Other reports give 1440p and 1080p; the figures conflict [7].
  - Base PS4 and Xbox One fell below 15 fps in fights, and the PS4 to 10 fps [8, search excerpt].

---

## 2. Control with ray tracing off

| RT effect off | What replaces it | What is lost |
|---|---|---|
| Opaque reflections | SSR (on-screen only) + Global Reflections (probe-based) [5] | Off-screen and occluded objects; screen light on floors; "Global Reflections" off removes metal shine entirely [5] |
| Transparent reflections | A generic cube map per window [5] | Real reflections on glass |
| Indirect diffuse | Baked GI × SSAO [1, 5] | Dynamic colour bleed (green light off foliage); SSAO over-darkens, costs 4–5 fps [5] |
| Contact shadows | Shadow maps only [5] | Shadows of chain-link fences, machinery and small props [5] |
| RT debris | Debris without RT lighting [5] | Debris shadows and reflections [5] |

- What survives: the precomputed path-traced GI (the main light), volumetric light shafts, PBR materials,
  destruction, particles, film grain and art direction [1, 5, 7].
- Verdicts on the RT-free look:
  - PCGH: Control "without ray tracing" is still worth playing, but "the standard graphics fall off sharply" [6].
  - GamingBolt: the console (no RT) build is "CGI-esque" because of its GI, PBR materials and lighting [7].
  - PS5 kept only RT reflections and RT transparent reflections, at 30 fps. DF called that mode "still a brilliant way
    to play" [9].
- guess: the RT-free baseline equals "baked GI + SSR + probes + SSAO + shadow maps + volumetrics". Of Control's look,
  it loses mostly mirror-accurate reflections on marble and glass.

---

## 3. The Mac port (and iOS)

- Announced 2024-06-10 [14]:
  - "Optimized for Apple silicon Macs, with support for HDR and MetalFX Upscaling";
  - "hardware-accelerated ray tracing on Macs with the latest M3 family".
- Dates:
  - a 2025-02-12 date was announced [15];
  - it reached the Mac App Store on 2025-03-26 [16, search excerpt];
  - it reached iPhone and iPad in April 2026, as a universal purchase [18].
- Requirements:
  - macOS 14 and an M1 or later;
  - ray tracing on "M3+ or A19 Pro with 10Gb of memory";
  - 45.1 GB download [17].
- The listing names MetalFX TAAU and MetalFX Frame Interpolation [17].
- No controlled benchmark was found. User reports from MacGamingDB [19] follow; their settings vary:

| Chip | Settings | Output (render) | RT | fps |
|---|---|---|---|---|
| M1 Max | High, some Medium | 2560×1600 (2048×1200, MetalFX) | not stated | 85 |
| M1 Pro | Medium | 1920×1200 | not stated | 50 |
| M2 Pro | Medium | 2560×1440 | not stated | 50 |
| M3 Pro | High | 2560×1600 | off; RT Low custom reached 60 | 40 |
| M3 Pro | Ultra | 1920×1080 (50 %, MetalFX) | full | 60 |
| M4 Pro | Medium | 1920×1200 | on: drops to 40–50 | 90 |
| M4 Pro | High textures, rest Medium | 1920×1200 | not stated | 70 |
| M5 Max | High | 2560×1440 (MetalFX) | mentioned | 80–120 |
| M4 (base) | High | 1080p | not stated | 30 |

- guess: on Pro and Max chips, native Control runs its raster path at 60+ fps from a ~1200p render. With RT on, it
  needs MetalFX upscaling for 60 fps.

---

## 4. WebGPU news since 2026-11-19

### 4.1 Demos and shipped products

- Roblox Web Play (browser client, creators-only beta since 2026-10-29) now renders with WebGPU instead of WebGL
  (DevForum, 2026-11-19) [31].
  - Claimed gains: texture streaming and faster instancing.
  - There is no WebGL fallback: unsupported devices are blocked.
  - Known issues: game freezes, hitching in new areas, and higher memory use than the native client.
- No near-AAA browser showcase dated after 2026-11-19 was found.

### 4.2 three.js after r187

- No r188 release yet. r187 shipped 2026-10-30; the r188 milestone is due 2026-12-16 [20].
- Merged on `dev` for r188:
  - TSL dead-code elimination [21]: an `outputNode` override drops the unused lighting, its varyings and its shadow
    maps. The example shrinks from 148 to 21 fragment lines.
  - Node builds are shared between render targets that differ only in pipeline state [26]. Before the fix, a material
    built its node graph once per target, synchronously on the main thread.
  - `renderer.info.resources` lists each GPU resource and the call that created it [22].
  - The Inspector shows a frame timeline and groups passes by name [23].
  - `LightProbe` is deprecated in favour of a 1×1×1 `LightProbeGrid` [24].
  - `MeshletDrawingPipeline` gains dithered LOD transitions [25].
  - `Fn()` layouts that read uniforms are built per shader [30].
  - GTAO and SSR history fixes are in.
- Open: compute pipelines shared across matching bindings [27]. In the PR's test, 100 nodes made 1
  `createComputePipelineAsync` call instead of 100.

### 4.3 Browsers

- Chrome:
  - the newest "What's New in WebGPU" post is still Chrome 155–156 [32];
  - issue tests already run on Chrome 157 [28].
- Safari Technology Preview [34, 35]:
  - STP 256 (2026-11-04): `texture-component-swizzle`; GPU memory of a destroyed texture freed while a bind group
    still holds it; faster readback of an offscreen WebGPU canvas.
  - STP 257 (2026-11-18): dual-source blending; a fix for `frag_depth` lost in render-bundle replays.
- Firefox: nothing new was found after 2026-11-19.

### 4.4 Spec work

- Bindless: the resource-table proposal is still being specified [38].
  - Usage state for resources outside the table (2026-11-19/20).
  - Open: how storage-storage barriers work when resources sit in the table.
- A proposal (2026-11-24) would let shader code arrive as a Cross-Origin Storage `Blob`, so compiled pipelines could
  be shared across sites. It states that "pipeline caches are partitioned by top-level site today" [37].

### 4.5 Older facts the prior doc missed or got wrong

- 64-bit atomics are no longer "absent" (prior doc 3.1):
  - The `atomic_vec2u_min_max` extension was merged into the spec on 2026-09-15 [39]. It offers `atomicStoreMax` and
    `atomicStoreMin` on `atomic<vec2u>` in storage buffers.
  - Those two are the visibility-buffer operations Nanite needs [39].
  - On Metal it needs Apple 9 family per the proposal [39]; a Dawn commit says Apple 8 and 9 on Mac [40].
  - Dawn has it as experimental on Vulkan, Metal and D3D12 [40]. No Chrome release note ships it yet [32].
- Ray tracing: the acceleration-structure proposal (TLAS and BLAS, refit and compaction, for `rayQuery` in fragment
  and compute shaders) is a draft from 2026-10-13 [41].
- Subgroups landed in Safari Technology Preview 249 (2026-07-29) [36]. Shipping Safari status is unknown.
- three r187 holds GI tools the prior doc's section 3.2 omits (`examples/jsm/lighting/`, read in `three@0.187.0`):
  - `VXGINode` and `VXGIVolume`: a scene voxelised in compute, with a dense anisotropic mip chain and cached bounces.
    Per-pixel cone tracing gives indirect diffuse and AO. Lighting is dynamic, geometry is static, and a geometry
    change needs re-voxelisation [56].
  - `LightMapper`: bakes any irradiance function (`LightProbeGrid` or VXGI) into `uv1` light maps, progressively, at
    most 256 samples [56].
  - `RecurrentDenoiseNode`: a REBLUR-derived denoiser for SSR and SSGI [56].
- Firefox 147 enabled WebGPU on Apple silicon across supported macOS versions (January 2026) [44].

### 4.6 WebGPU in a DedicatedWorker with OffscreenCanvas

| Browser | `navigator.gpu` in workers and `OffscreenCanvas.getContext('webgpu')` [43] |
|---|---|
| Chrome | 113 on macOS, Windows and ChromeOS; 144 adds Linux (Intel Gen12+ only); Android 121 |
| Safari | 26 |
| Firefox | 141, Windows only by MDN; all contexts except service workers. Prior doc [90]: macOS from 145 |

- three supports it: `examples/jsm/offscreen/` (`offscreen.js`, `jank.js`) [56].
- Chrome 145 has an experimental `mapSync()`, restricted to workers, behind `--enable-features=WebGPUMapSyncOnWorkers`
  [33].

### 4.7 Pipeline caching, compile time, `createRenderPipelineAsync`

- The spec expects user agents to keep "compilation caches" for shader modules and pipelines, partitioned like other
  storage [50].
- Chrome:
  - Dawn's cache is an in-memory cache backed by a disk cache; incognito stays in memory only [45].
  - On Metal, Dawn caches the WGSL → MSL translation in that blob cache [46].
  - `MTLDevice newLibraryWithSource` still runs on every pipeline [46]. guess: repeat visits are fast because macOS
    keeps its own Metal compile cache. jsui's "truly cold" runs had to clear "the Metal cache" [49].
  - Pipelines with `layout: "auto"` use Chrome's caches since Chrome 117 [47].
- Safari: no source on cross-session WebGPU pipeline caching was found.
- An app-controlled persistent pipeline cache was requested in gpuweb #11052 and closed on 2026-10-14 [42].
  - Responders asked for a minimal repro first [42].
- Measured compile times:

| Case | Time | Source |
|---|---|---|
| Blocking `createRenderPipeline()` of a mipmap blit, cold, Chrome 157, macOS, Apple GPU | GPU-process main thread held 88–145 ms; frames stalled 33–100 ms | [28] |
| The same pipeline through `createRenderPipelineAsync()` | 88–122 ms on a Dawn worker thread, no blocking build | [28] |
| A material's async pipeline started behind that blocking build | resolved 240–382 ms after the call, matching blocking build + worker compile | [28] |
| Cold Metal cache, M1 Ultra, real Chrome | ~250–400 ms per pipeline, blocking | [49] |
| 58 pipelines, async in parallel vs one at a time | ~3 s vs 15–20 s | [49] |
| melonJS first draw, desktop, cold | 49–140 ms per pipeline | [48] |

- `createRenderPipelineAsync`:
  - the spec says it "is preferred whenever possible, as it prevents blocking the queue timeline work on pipeline
    compilation" [50];
  - Chrome compiles it on worker threads, in parallel [28, 49];
  - it can still wait behind a blocking build issued first [28].

---

## 5. Freezes in browser 3D engines

| Cause | Mechanism | Shipped fix | Source |
|---|---|---|---|
| Pipeline compile on first use | A sync create, or an async one with no fallback, compiles mid-frame. In Chrome the blocking build runs on the GPU process's main thread | Warm at load with `createRenderPipelineAsync` (melonJS: ≤16 in flight, keys from the draw's own key function; 5 freezes of 50–86 ms → 1 of 56 ms). Ship and remember pipeline lists in IndexedDB (jsui: cold splash 5.1 → 2.3 s, M1 Ultra) | [48, 49, 28] |
| three-specific compile gaps | `compileAsync()` skips shadow pipelines (open); the mipmap pipeline is always blocking (won't fix); TSL node builds run synchronously on the main thread | Render one warm-up frame per shadow-casting set (guess); call `initTexture()` once per mipmapped format at load (cost moves to load, still blocking) | [29, 28, 26] |
| Variant explosion | Pipeline key = blend, cull, transparency, fog, target format, sample count; preloading the shader alone does not help | Key warm-up from the same function the draw uses | [48] |
| GC pauses | V8's young-generation scavenger pauses the main thread (parallel, 20–50 % shorter); major GC marks concurrently with a short finalization pause; concurrent marking and sweeping cut pauses in heavy WebGL games by up to 50 % | Allocate nothing per frame (already an engine rule); guess: a render worker keeps UI-thread GC out of the frame | [51] |
| Image decode and upload | Uploading from `<img>` decodes synchronously in Chrome; `fetch` + `createImageBitmap` decodes off the main thread | `createImageBitmap`; precomputed mips in KTX2 skip runtime mip generation and its pipeline | [53, 28] |
| Buffer uploads | `writeBuffer` is the safe default; per-frame data uses a 2–3-buffer staging ring that never waits on a mapping | As described | [52] |
| Readback | `mapAsync` resolves frames later; no sync map on the main thread | Chrome 145 experimental `mapSync` in workers | [33] |
| GPU-process or compositor stall | Any blocking GPU-process work, e.g. a sync pipeline build, freezes the page's frames | Keep all creation async | [28] |
| Streaming hitches in a shipped product | Roblox Web Play lists "hitching when entering new areas" and freezes after its WebGPU move | Not yet | [31] |

---

## 6. Control techniques against WebGPU in 2026

| Control technique | Cost on its platform | WebGPU feasibility, Nov 2026 | In three r187 |
|---|---|---|---|
| Deferred lighting, bindless materials | No ms published [1] | Partial: an MRT G-buffer works; bindless is a draft [38] | No: forward renderer with MRT pass outputs (guess) |
| Thousands of dynamic lights, tile-culled | — | Yes: compute clustering (prior doc [24, 104]) | Yes: `ClusteredLighting`, 1 024 lights |
| Precomputed path-traced sparse voxel GI | >3 ms per-pixel evaluation, unoptimised, Xbox One 720p; 30–50 MB a level [3] | Yes: 3D textures or atlases, baked offline or in-browser; a sparse tree needs a manual indirection lookup (guess) | Yes: `LightProbeGrid` (dense SH grid, GPU bake), `VXGINode`, `LightMapper` [56] |
| Reflection probes with per-voxel visibility | ~1 000 probes a level [3] | Yes: cube-map arrays plus a visibility volume (guess) | Partial: PMREM environment maps; no local probe blending found (guess) |
| SSR + SSAO + screen-space diffuse (RT-off path) | 0.5 + 0.8 + 1.4 + 0.45 ms at 720p, Xbox One [3] | Yes | Yes: `SSRNode` + `RecurrentDenoiseNode`, `GTAONode`, `SSGINode` |
| RT opaque reflections | 3.2–3.3 ms at 1440p, RTX 3090 [1] | No hardware RT [41]; partial: SSR + probes, or compute BVH traces at reduced resolution. guess: several ms on an M-series Max | No (third-party `three-mesh-bvh/webgpu` compute queries [55]) |
| RT transparent reflections | 0.4–1.5 ms [1]; up to 21 % [5] | Partial: cube maps, planar reflectors | Partial: `ReflectorNode` (planar) |
| RT near-field indirect diffuse and AO | 2.3–2.7 ms [1]; 13–16 % [5] | Partial: SSGI and GTAO; BVH DDGI exists third-party (Speedball GI, no benchmark) [54] | Yes for the screen-space and voxel parts: `SSGINode`, `GTAONode`, `VXGINode` |
| RT contact shadows (2 lights) | 1.1–1.5 ms [1]; 15–27 % [5] | Yes, approximated in screen space (Bend: 0.19 ms on PS5, prior doc [28]) | Yes: `SSSNode` |
| Volumetric lighting and fog, GI-lit | Up to 11 fps on PC [5] | Yes: froxel compute (prior doc [41, 42]) | Partial: `GodraysNode` (screen-space), `VolumeNodeMaterial` raymarch (25 steps); no froxel fog |
| Destruction: pre-fractured hierarchies, ≤200 rigid bodies | Not published [10] | Yes: WASM physics; the engine already runs Rapier. guess: 200 bodies is a small load | Not three's scope |
| Event particles, decals, RT debris | RT debris 5–7 % [5] | Yes: compute particles (prior doc [111]) | Yes: compute particles; decals |
| TAA, render scale, DLSS | DLSS +89 % / +197 % [5] | Partial: shader TAAU or FSR; no ML upscaler; guess: MetalFX is not exposed to the web | Yes: `TAAUNode`, `TRAANode`, `FSR1Node` |
| Cheap MSAA with alpha AA | 2–4 fps for 4× vs 2× [5] | Yes: MSAA and alpha-to-coverage | Yes |
| Async-compute BVH builds | 0.6–1.0 ms async [1] | No: one primary queue per device [57] | No |
| Film grain, chromatic aberration, lens effects | — | Yes | Yes: `FilmNode`, `ChromaticAberrationNode`, `LensflareNode`, `BloomNode` |

---

## 7. Not read and not verified

- Blocked or failed:
  - Digital Foundry and Eurogamer: the search tool refuses both domains. DF's views come through [9] and an Italian
    summary.
  - Remedy REAC 2024 deck: connection refused.
  - GDC Vault videos: video only.
  - PC Gamer and Tom's Guide article bodies: truncated.
  - CGWORLD part 2: truncated.
  - Reddit: excluded by the brief. Some M4 Max numbers exist only there and are not used.
- Not found:
  - SIGGRAPH 2019 "Practical indirect lighting in Control" (Pulkkinen, Aalto);
  - Remedy's own Mac press release;
  - Safari's cross-session pipeline cache behaviour.
- Search excerpts only: [8], [13], [16], [40], [44], [55].
- The Mac fps table is user reports with mixed settings. No source measured Control's ray tracing on M3 or M4
  against M1 or M2 under one setup.
- Compile timings [28] note that "these runs may have used SwiftShader" for the call-pattern part. The timing part
  states an Apple GPU and a Metal 3 adapter.
- No technique here was run in a browser by this research.

---

## Sources

Read 2026-11-28/29.

1. Sjöholm, Jukarainen, Aalto (NVIDIA, Remedy), "Ray Tracing in Control", Ray Tracing Gems II ch. 46, 2021 — https://developer.download.nvidia.com/ray-tracing-gems/rtg2-chapter46-preprint.pdf
2. Aalto (Remedy), "The Latest Graphics Technology in Remedy's Northlight Engine" (DXR experiments), GDC 2018 — https://gpuopen.com/download/gdc_2018_tutorial_graphics_tech_northlight.pdf
3. Remedy, "Global Illumination in Quantum Break" course notes, SIGGRAPH 2015 Advances — https://www.advances.realtimerendering.com/s2015/SIGGRAPH_2015_Remedy_Notes.pdf
4. PC Games Hardware, "Northlight-Engine: von Quantum Break bis Control" — https://www.pcgameshardware.de/Control-Resonant-Spiel-75469/Specials/Northlight-Engine-Quantum-Break-Control-Alan-Wake-2-Raytracing-Pathtracing-1553696/
5. NVIDIA, "Control Graphics and Performance Guide", 2019 — https://www.nvidia.com/en-us/geforce/guides/control-graphics-and-performance-guide/
6. PC Games Hardware, "Control im Technik-TÜV: Raytracing done right", 2019-08-27 — https://www.pcgameshardware.de/Control-Spiel-49246/Specials/Raytracing-Benchmarks-1330139/
7. GamingBolt, "Control Graphics Analysis – PS4 Pro vs Xbox One X vs PC", 2019-08-28 — https://gamingbolt.com/control-graphics-analysis-ps4-pro-vs-xbox-one-x-vs-pc-comparison
8. Wccftech, "Control Suffers from Crippling Performance Issues on the Base Xbox One and PS4" (search excerpt) — https://wccftech.com/control-xbox-one-ps4-performance-issues/
9. Wccftech, "Control Ultimate Edition Features Solid Performance on PlayStation 5", 2021-02-01 (reports Digital Foundry) — https://wccftech.com/control-ultimate-edition-features-solid-performance-on-playstation-5-settings-are-mostly-on-low/
10. CGWORLD, "CONTROL destruction — GDC Summer report (1)", 2020 — https://cgworld.jp/feature/202008-gdccontrol.html
11. Habr, write-up of Remedy's Control destruction talk — https://habr.com/ru/post/526574
12. GDC Vault, Richter (Remedy), "Destructible Environments in Control: Lessons in Procedural Destruction", GDC Summer 2020 — https://gdcvault.com/play/1030643/Destructible-Environments-in-Control-Lessons
13. NVIDIA, "Control launches NVIDIA DLSS 2.0 update", 2020 (search excerpt) — https://www.nvidia.com/en-in/geforce/news/control-nvidia-dlss-2-0-update
14. Wccftech, "Control Ultimate Edition is coming to Apple silicon Macs in 2024", 2024-06-10 — https://wccftech.com/control-ultimate-edition-is-coming-to-apple-silicon-macs-in-2024/
15. MacRumors, "'Control Ultimate Edition' Coming to Mac on February 12, 2025", 2024-11-20 — https://www.macrumors.com/2024/11/20/control-ultimate-edition-mac-february-12-2025/
16. MacMagazine, Mac version available, 2025-03-26 (search excerpt) — https://macmagazine.com.br/post/2025/03/26/versao-de-control-ultimate-edition-para-mac-ja-esta-disponivel-para-download/
17. Apple App Store, "Control Ultimate Edition" listing — https://apps.apple.com/us/app/control-ultimate-edition/id6502953520?mt=12
18. Notebookcheck, "Control Ultimate Edition arrives for iPhones and iPads", 2026-04-23 — https://www.notebookcheck.net/Control-Ultimate-Edition-arrives-for-iPhones-and-iPads-and-it-s-affordable-too.1280954.0.html
19. MacGamingDB, Control Ultimate Edition user reports — https://macgamingdb.app/games/control-ultimate-edition
20. three.js releases and milestones (r187 2026-10-30; r188 due 2026-12-16) — https://github.com/mrdoob/three.js/milestones
21. three.js PR 35640, "TSL: Add dead code elimination", merged 2026-11-22 — https://github.com/mrdoob/three.js/pull/35640
22. three.js PR 35733, "Info: Track resources and the calls that created them", merged 2026-11-28 — https://github.com/mrdoob/three.js/pull/35733
23. three.js PR 35705, "Inspector: Add frame timeline", merged 2026-11-25 — https://github.com/mrdoob/three.js/pull/35705
24. three.js PR 35615, "LightProbe: Remove renderer/shader support and deprecate classes", merged 2026-11-19 — https://github.com/mrdoob/three.js/pull/35615
25. three.js PR 35564, "MeshletDrawingPipeline: Add dithered LOD transitions", merged 2026-11-19 — https://github.com/mrdoob/three.js/pull/35564
26. three.js issue 35388 and PR 35527, "RenderContext: Optimize build key" (r188), 2026-11-14 — https://github.com/mrdoob/three.js/issues/35388
27. three.js PR 35655, "WebGPURenderer: Reuse compute pipelines across matching bindings" (open) — https://github.com/mrdoob/three.js/pull/35655
28. three.js issue 35660, "the mipmap pipeline is always built with the blocking createRenderPipeline()", 2026-11-22, closed 2026-11-23 — https://github.com/mrdoob/three.js/issues/35660
29. three.js issue 35086, "compileAsync() does not compile shadow pass pipelines" (open) — https://github.com/mrdoob/three.js/issues/35086
30. three.js PR 35666, "NodeBuilder: Build Fn() layouts that read uniforms per shader", 2026-11-23 — https://github.com/mrdoob/three.js/pull/35666
31. webgpu.com, "Roblox Moves Web Play to WebGPU", 2026-11-25 (DevForum post 2026-11-19) — https://webgpu.com/stories/roblox-web-play-now-renders-with-webgpu/
32. Chrome, "What's New in WebGPU" index — https://developer.chrome.com/tags/new-in-webgpu
33. Chrome, "What's New in WebGPU (Chrome 145)", 2026-01-28 — https://developer.chrome.com/blog/new-in-webgpu-145
34. Apple, Safari Technology Preview 256 release notes (2026-11-04 per MacRumors) — https://developer.apple.com/documentation/safari-technology-preview-release-notes/stp-release-256
35. Apple, Safari Technology Preview 257 release notes; MacRumors, 2026-11-18 — https://developer.apple.com/documentation/safari-technology-preview-release-notes/stp-release-257 · https://www.macrumors.com/2026/11/18/apple-releases-safari-technology-preview-257/
36. WebKit, "Release Notes for Safari Technology Preview 249", 2026-07-29 — https://webkit.org/?p=18182
37. gpuweb issue 11110, "Accept a Blob as shader code to share compiled pipelines across sites", 2026-11-24 — https://github.com/gpuweb/gpuweb/issues/11110
38. gpuweb PR 11107 and issue 6335, bindless resource tables, 2026-11-19/20 — https://github.com/gpuweb/gpuweb/pull/11107 · https://github.com/gpuweb/gpuweb/issues/6335
39. gpuweb, "64 Bit atomics" proposal (merged; issue 5071 closed 2026-09-15) — https://github.com/gpuweb/gpuweb/blob/main/proposals/atomic-64-min-max.md
40. Dawn, "Atomic 64 bit (as vec2u in wgsl) for MSL (metal)" and related commits (search excerpt) — https://dawn.googlesource.com/dawn/+/b620b2fe514a5ee2e6a2d924fd998c514019da87
41. gpuweb PR 11054, "Add proposal for acceleration structure", draft 2026-10-13 — https://github.com/gpuweb/gpuweb/pull/11054
42. gpuweb issue 11052, "origin-partitioned persistent pipeline cache", closed 2026-10-14 — https://github.com/gpuweb/gpuweb/issues/11052
43. MDN browser-compat-data, `OffscreenCanvas` `webgpu_context` and `WorkerNavigator.gpu` (main, 2026-11-29) — https://github.com/mdn/browser-compat-data/blob/main/api/OffscreenCanvas.json
44. AlternativeTo, "Firefox 147 brings Apple Silicon WebGPU support", 2026-01 (search excerpt) — https://alternativeto.net/news/2026/1/firefox-147-brings-apple-silicon-webgpu-support-improved-video-playback-and-pip-and-more
45. Chromium, `dawn_caching_interface.h` — https://chromium.googlesource.com/chromium/src.git/+/main/gpu/command_buffer/service/dawn_caching_interface.h
46. Dawn, `src/dawn/native/metal/ShaderModuleMTL.mm` — https://dawn.googlesource.com/dawn/+/refs/heads/main/src/dawn/native/metal/ShaderModuleMTL.mm
47. Chrome, "What's New in WebGPU (Chrome 117)" — https://developer.chrome.com/blog/new-in-webgpu-117
48. melonJS PR 1754, "Rendering: stop first-use stutters on WebGL and WebGPU", 2026-10-19 — https://github.com/melonjs/melonJS/pull/1754
49. jsui PR 169, "Web: no more first-visit pipeline stutter", 2026-10-26 — https://github.com/orktes/jsui/pull/169
50. W3C, "WebGPU", Candidate Recommendation Draft, 2026-11-16 (§2.2.4, `createRenderPipelineAsync`) — https://www.w3.org/TR/webgpu/
51. V8, "Trash talk: the Orinoco garbage collector", 2019 — https://v8.dev/blog/trash-talk
52. Jones (Toji), "Buffer uploads" — https://toji.dev/webgpu-best-practices/buffer-uploads
53. Jones (Toji), "Image textures" — https://toji.dev/webgpu-best-practices/img-textures
54. `speedball-gi` (BVH-traced DDGI for three WebGPU), npm, 0.8.0 2026-09-23 — https://www.npmjs.com/package/speedball-gi
55. three-mesh-bvh releases, WebGPU compute queries (search excerpt) — https://github.com/gkjohnson/three-mesh-bvh/releases
56. three.js r187 source, `examples/jsm/lighting/vxgi/`, `LightMapper.js`, `examples/jsm/tsl/display/`, `examples/jsm/offscreen/` (read in the local `three@0.187.0` package) — https://github.com/mrdoob/three.js/tree/r187/examples/jsm
57. MDN, "GPUDevice: queue" — https://developer.mozilla.org/en-US/docs/Web/API/GPUDevice/queue
58. Wccftech, "NVIDIA RTX Effects Cost 9.2 ms in Remedy's Northlight Engine", 2018-10-16 (citing Golem.de, GTC Europe 2018) — https://wccftech.com/nvidia-rtx-9-2-ms-remedy-northlight/
