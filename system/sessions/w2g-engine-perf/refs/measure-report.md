# Whiteout frame budget and freezes, measured — 2026-11-29

Numbers from headless Chrome on one Mac; no opinions. Raw JSON, traces and scripts sit beside this file in `/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/01f46cbe-a128-41c1-acea-61177a10163b/scratchpad/measure/`.

## Setup

- Device: Apple M4 Max (16 cores), macOS 27.2; Chrome 158.0.8127.38 headless (`channel: chrome`), WebGPU adapter
  `apple metal-3` with `timestamp-query`; flags as `perf/Perf.ts`: `--enable-unsafe-webgpu --use-angle=metal
  --ignore-gpu-blocklist --mute-audio`. 1920×1080, DPR 1 unless marked. Headless rAF is locked to 60 Hz, so a frame
  that takes 16.8–33.3 ms shows as a 33.3–33.4 ms interval (one missed vsync).
- Build: the tree as it stood at 2026-11-28T19:57:42Z (play `25683e0` + 372 uncommitted files, engine `30567f1` + 239),
  built once with `vite build --minify false` into `build/` and served by `vite preview` on a free port (coordinator's
  note: unminified keeps the trace's `Class.phase` names readable). Step 1 used the harness's own minified build.
- Stillwater: `/?debug=1&autostart=1&scenario=stillwater-walk&trace=1`. Engine trace: `__engine.trace` (long frame =
  interval or `frame()` over 33.3 ms during walks). Chrome trace: browser-level CDP `Tracing.start` with the brief's
  categories plus `disabled-by-default-devtools.timeline` (RunTask), `disabled-by-default-v8.cpu_profiler` (JS samples
  for top functions), `v8.execute`, `blink.user_timing` and `gpu.dawn` (WebGPU pipeline and shader compiles). A 20 s
  trial with `toplevel` and `disabled-by-default-gpu.dawn` as well wrote 700 MB and gave 71 slow frames in 20 s, so
  those two were dropped; no trace reported data loss.
- Walk route (all A2 runs): from the spawn in Alder Ford (A) through The Throat (pass-x1, east line) into Weir Hollow
  (B), across a gap that belongs to no region (everything draws), into Fir Gap (pass-x3); 532–535 m in 90 s at 6 m/s.
  The straight spawn line through The Throat sticks at (297, 1037) live and stepped (`route-probe-spawn.json`); the
  first walk that stuck there is kept in `walks/stuck-route-A/` and not used. `w5` (route CP: Tarn Basin C → Pipe Cut
  pass-x6) stuck at (940, 579) from 63 s; its last 27 s are a standing view.
- Runs `w1`–`w5` shared one browser (`w1` cold profile, `w2`–`w5` later contexts); `r1`, the two switch traces and
  the call count each ran in a fresh browser; the views run used one browser, medium (cold) then high (warm). No
  other measurement or analysis ran during a walk.

## Summary

- High, 1080p, Stillwater, settled views: CPU inside `frame()` 5.5–6.6 ms, of which `render()` 4.9–6.0 ms and all
  system phases together 0.50–0.59 ms (no phase passed the trace's 0.5 ms floor, except `RifleSystem.lateUpdate` in
  1–2 of 120 frames at The Throat). End of `frame()` to GPU done
  (`onSubmittedWorkDone`) 6.8–7.9 ms; one frame serialised (CPU + GPU) 11.2–13.3 ms. Spawn: 5.7 ms CPU, 7.4 ms GPU,
  406 draws, 1.73 M triangles. Worst view (The Throat): 6.6 ms CPU, 7.9 ms GPU, 433 draws, 2.22 M triangles; most
  triangles: Tarn Basin, 468 draws, 2.55 M. Live at every view: 16.7 ms median, 16.8 ms max (3 s each).
- Per frame at high the renderer issues 626–958 `writeBuffer` calls carrying 2.1–4.5 MB, 1928–2976
  `setVertexBuffer`, 554–785 `setBindGroup`, 19 render passes and 21 submits (no pipeline, bind-group or buffer
  creation in steady state).
- GPU timestamp queries sum to 79–103 ms per frame at high (41–54 ms at medium) while a whole frame serialises in
  11–13 ms: the sum is 7–8 times the frame, so on this Mac the per-pass values are not additive wall time. They are
  listed as measured.
- Walks, 90 s live: medians 16.7 ms in all six. Frames over 33 ms per walk: 10, 146, 146 (high, same route), 3
  (medium), 415 (high, route CP), 123 (room). Frames of 100 ms or more: 3 in 9 minutes of walking (200, 300, 833 ms).
- Top freeze classes: (1) one missed vsync, 33.3–33.4 ms, 780 frames over all walks; (2) render spikes 49.9–83.4 ms,
  60 frames; (3) GPU-process stalls 200–833 ms, 3 frames. Outside walks: a 1.2–2.1 s frame before ready in 8 of 8
  loads, and tier switches of 0.28–1.83 s (one of 11.9 s).
- GC on the main thread: 88–96 pauses, 107–185 ms in total per 90 s, max pause 10.3 ms; at most 3 ms of GC inside any
  slow frame.
- The room path ran: room server on Stillwater plus one client, 90 s traced; one 833 ms freeze, 123 frames over 33 ms;
  1.6 kB/s of network traffic (1.1 up, 0.5 down). The developer's 100–300 ms hitches every 5–15 s did not reproduce headless (solo or room).

## (a) Frame budget by stage, per view and tier

### Budget by stage, per view and tier (1920×1080, DPR 1, stepped frames after the view settled)

| tier | view | region | CPU in frame() traced | of it render() | of it systems | pipelined ms/frame | serial CPU | serial CPU + GPU wait | GPU after submit (est.) | GPU timestamp pass sum | draws | triangles | pipelines (cached) | programs | geometries | textures | render targets | GPU mem (three info) | JS heap | live 3 s rAF median / max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | spawn | A | 3.18 | 2.72 | 0.46 | 4.34 | 3.5 | 8.8 | 5.3 | 54.3 | 376 | 1.48 M | 118 | 205 | 382 | 90 | 46 | 367 MB | 48 MB | 16.7 / 16.8 |
| medium | pocket-tarn | C | 3.28 | 2.80 | 0.49 | 4.06 | 3.9 | 9.0 | 5.1 | 47.0 | 410 | 1.77 M | 126 | 220 | 498 | 90 | 46 | 386 MB | 79 MB | 16.7 / 16.8 |
| medium | pocket-larch | E | 3.50 | 2.97 | 0.54 | 3.67 | 3.9 | 8.7 | 4.8 | 41.4 | 364 | 1.56 M | 134 | 234 | 562 | 90 | 46 | 398 MB | 113 MB | 16.7 / 16.8 |
| medium | pass-throat | pass-x1 | 2.86 | 2.36 | 0.49 | 3.99 | 3.6 | 8.7 | 5.1 | 45.1 | 346 | 1.61 M | 135 | 237 | 594 | 90 | 46 | 403 MB | 60 MB | 16.7 / 16.8 |
| medium | sightline-crown | none (all draw) | 1.96 | 1.56 | 0.40 | 4.01 | 2.7 | 7.2 | 4.5 | 46.9 | 242 | 1.25 M | 135 | 237 | 685 | 90 | 46 | 420 MB | 53 MB | 16.7 / 16.8 |
| high | spawn | A | 5.67 | 5.16 | 0.50 | 6.20 | 4.5 | 11.9 | 7.4 | 83.6 | 406 | 1.73 M | 84 | 142 | 313 | 87 | 45 | 379 MB | 52 MB | 16.7 / 16.8 |
| high | pocket-tarn | C | 5.84 | 5.25 | 0.59 | 6.14 | 5.8 | 13.0 | 7.2 | 79.0 | 468 | 2.55 M | 90 | 156 | 496 | 87 | 45 | 414 MB | 76 MB | 16.7 / 16.8 |
| high | pocket-larch | E | 5.47 | 4.90 | 0.57 | 5.71 | 5.5 | 12.3 | 6.8 | 88.2 | 417 | 2.28 M | 101 | 174 | 571 | 87 | 45 | 428 MB | 48 MB | 16.7 / 16.8 |
| high | pass-throat | pass-x1 | 6.56 | 5.98 | 0.58 | 6.86 | 5.4 | 13.3 | 7.9 | 103.4 | 433 | 2.22 M | 103 | 178 | 622 | 87 | 45 | 441 MB | 49 MB | 16.7 / 16.8 |
| high | sightline-crown | none (all draw) | 6.02 | 5.51 | 0.51 | 6.58 | 3.8 | 11.2 | 7.4 | 98.2 | 291 | 1.72 M | 103 | 178 | 678 | 87 | 45 | 450 MB | 53 MB | 16.7 / 16.8 |

GPU timestamp queries by pass, medium: spawn and pocket-tarn (ms per pass, mean of 6 frames; see caveat):

| pass | spawn | pocket-tarn |
|---|---|---|
| UnrealBloomPass.h0 | 6.69 | 5.77 |
| UnrealBloomPass.h2 | 3.63 | 3.11 |
| UnrealBloomPass.v1 | 3.62 | 3.10 |
| UnrealBloomPass.h1 | 3.62 | 3.10 |
| UnrealBloomPass.v0 | 3.61 | 3.10 |
| UnrealBloomPass.bright | 3.61 | 3.09 |
| Render Pipeline | 3.58 | 3.14 |
| RTT | 3.56 | 3.15 |
| GTAONode.AO | 3.46 | 2.97 |
| output | 3.22 | 2.86 |
| UnrealBloomPass.v2 | 3.18 | 2.72 |
| UnrealBloomPass.h3 | 3.11 | 2.67 |
| UnrealBloomPass.h4 | 3.10 | 2.67 |
| UnrealBloomPass.v4 | 3.09 | 2.67 |
| UnrealBloomPass.v3 | 3.09 | 2.66 |
| Shadow cascade 1 | 0.10 | 0.17 |
| Shadow cascade 2 | 0.03 | 0.07 |

GPU timestamp queries by pass, high: spawn and pass-throat (ms per pass, mean of 6 frames; see caveat):

| pass | spawn | pass-throat |
|---|---|---|
| UnrealBloomPass.h0 | 9.86 | 12.11 |
| UnrealBloomPass.h2 | 5.36 | 6.59 |
| UnrealBloomPass.v1 | 5.35 | 6.57 |
| UnrealBloomPass.h1 | 5.35 | 6.56 |
| UnrealBloomPass.v0 | 5.34 | 6.55 |
| UnrealBloomPass.bright | 5.34 | 6.53 |
| GTAONode.AO | 5.31 | 6.77 |
| Render Pipeline | 4.80 | 5.94 |
| TRAANode.resolve | 4.72 | 5.84 |
| UnrealBloomPass.v2 | 4.69 | 5.78 |
| RTT | 4.61 | 5.70 |
| output | 4.55 | 5.89 |
| UnrealBloomPass.v4 | 4.52 | 5.57 |
| UnrealBloomPass.h4 | 4.52 | 5.56 |
| UnrealBloomPass.h3 | 4.52 | 5.55 |
| UnrealBloomPass.v3 | 4.52 | 5.55 |
| Shadow cascade 1 | 0.11 | 0.14 |
| Shadow cascade 2 | 0.06 | 0.10 |
| Shadow cascade 3 | 0.05 | 0.08 |

- Columns: "CPU in frame() traced" is the mean of 120 stepped frames with every frame traced; "render()" is the time
  inside the installed render function (three.js `WebGPURenderer` CPU work: scene walk, bindings, encoding); "systems"
  is the rest of `frame()`. "pipelined ms/frame" is 120 untraced frames back to back, then GPU idle (as `Perf.ts`).
  "serial" runs `frame()` then awaits `gpuIdle()` per frame (median of 30); "GPU after submit" is the difference.
- "pipelines (cached)" is `renderer._pipelines.caches.size`; programs, geometries, textures, render targets and GPU
  memory are `renderer.info.memory`. Per-view screenshots: `views/<tier>-<view>.png`.

### WebGPU calls per frame, high, 1920×1080 (60 live frames, prototypes wrapped)

| spot | region | draws | triangles | writeBuffer calls | writeBuffer MB | of it 4–64 kB writes | setBindGroup | setVertexBuffer | setPipeline | render passes | submits | creates (pipelines, bind groups, buffers) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| spawn | A | 421 | 1.84 M | 625.8 | 2.14 | 95 calls, 1.79 MB | 553.5 | 1928 | 188 | 19 | 21 | 0, 0, 0 |
| weir-exit-no-region | none | 520 | 2.49 M | 862 | 3.99 | 156 calls, 3.57 MB | 733 | 2751 | 265 | 19 | 21 | 0, 0, 0 |
| pass-x3 | pass-x3 | 607 | 2.81 M | 957.5 | 4.46 | 170 calls, 3.98 MB | 785 | 2975.5 | 302.5 | 19 | 21 | 0, 0, 0 |

### Step 1: `pnpm perf` on fallen-star-walk as it is (minified build, 1920×1080 frame cases, 1280×720 walk)

| tier | ms/frame (pipelined) | CPU ms | draws | triangles | JS heap | GPU timestamp pass sum | top 3 passes |
|---|---|---|---|---|---|---|---|
| medium | 8.50 | 8.53 | 949 | 1.73 M | 85 MB | 56.1 | UnrealBloomPass.h0 6.79; Render Pipeline 3.68; UnrealBloomPass.h3 3.66 |
| high | 10.95 | 11.03 | 1040 | 2.10 M | 165 MB | 95.2 | UnrealBloomPass.h0 11.19; UnrealBloomPass.bright 6.05; UnrealBloomPass.v0 6.03 |

| walk | frames | median | p99 | max | >33.3 ms | metres | scatter grows | tiles baked | engine trace |
|---|---|---|---|---|---|---|---|---|---|
| live 60 s, high | 3541 | 16.7 | 16.8 | 16.8 | 0 | 40.5 | 0 | 0 | [trace] 1 long frames over 33.3 ms (the last 100 are kept) / worst 1: /   41 ms (frame 561) · render +5 geometries 35 ms |

- Fallen Star (harness, 1920×1080): 949–1040 draws and 8.5–11.0 ms CPU per frame, against 242–468 draws and
  2.0–6.6 ms in Stillwater.
- The harness's live walk moved 40.5 m in 60 s (the 2026-11-19 stepped baseline moved 358 m) with 0 scatter grows and
  0 tiles baked, so it exercised no streaming; its single long frame was 41 ms (render, +5 geometries).
- The harness's GPU pass sums (56.1 and 95.2 ms) carry the same timestamp caveat as above.

## (b) Freezes

### Freeze classes

| class | count (all walks) | ms | where and when | engine trace says | Chrome trace shows |
|---|---|---|---|---|---|
| 1. One missed vsync | 780 frames: w1 10, w2 126, w3 2, w4 136, w5 398, r1 108 | 33.3–33.4 | Stretches with 520–607 draws and 2.5–2.8 M triangles: leaving Weir Hollow into the no-region gap and Fir Gap (x 476–529, z 960–977, 80–90 s), and Tarn Basin to Pipe Cut (w5, also while standing still at (940, 579) for the last 27 s) | Mostly no long frame (`frame()` under 33.3 ms); where one was kept, `render` | rAF callback p90 per 10 s rises to 16.4 ms (w4), 18.6 ms (r1), 12.7 ms (w1) in the 80–90 s stretch; top self function over the walk is `writeBuffer` (13.3 s of 90 s in w4, 9.6 s in r1; not in w1's top 10, where `updateBinding` leads with 7.2 s); GPU-process main thread busy 1.3–2.3 s per 10 s all walk in w4, 0.1–0.9 s then 1.4–3.1 s from 50 s in r1, 0.1–1.0 s in w1 on the same route |
| 2. Render spikes | 60 frames: w2 20, w3 1, w4 10, w5 15, r1 14, w1 0 | 49.9–83.4 | Along both routes, densest in the same stretches as class 1 | `render` 33–91 ms (53 frames), some with +1–6 programs or +1–5 geometries; `outside frame` 23–93 ms (7 frames, w2 and w3) | Of 24 traced spikes, the top self function is three.js node-graph building (`Node.build` or `generate`, with `analyze`, `_getChildren`, `getCacheKey`, `getDataFromNode` below) in 15, `writeBuffer` in 3 (up to 46 ms, with `CommandBufferProxyImpl::WaitForToken` 28 ms while the GPU process created 4 pipelines in 36.6 ms), native `(program)` in 4, other three.js render functions in 2; GC 0–3 ms |
| 3. GPU-process stalls | 3 frames | 300, 200, 833 | w5 45.6 s at (870, 565) and 56.7 s at (928, 577), Pipe Cut; r1 58.3 s at (355, 964), Weir Hollow | `render` 272, 175, 822 ms; no programs, geometries or textures added; LoAF names only three's rAF callback | (r1; w5 had no Chrome trace) one 826 ms main-thread task in which the JS sampler caught 5.7 ms (the thread was blocked outside JS); GPU process `CrGpuMain`: a 117.8 ms WebGPU flush, then Dawn `Queue::Submit` 546.2 ms; no pipeline creation in the window |
| Load (before ready) | 8 of 8 loads | 1213–2068 | Frame 521–555, about 9 s into loading | Inside `frame()`: `ScatterRuntime.update` 831–1127 ms (5 loads); outside `frame()`: 834–1456 ms beside a 378–611 ms frame (3 loads; in one, LoAF names an unnamed `TimerHandler:setTimeout` of 849 ms). The views loads show `render` 373–394 ms creating 80–90 programs and 48–49 textures, and main-thread `build` spans (tree-krummholz lod0 55–58 ms), in that frame | (w1) one 1384 ms task: `Engine.frame` → `ScatterRuntime.syncBatches` 927 ms |
| Tier switch | 9 switches | 283–1833; one 11 916 | `setQuality()` while live | First frame after: `render` 153–1063 ms at 197 draws; the next frames +0–99 geometries at 588–612 draws | Main thread in three.js node-graph building (`Node.build` self up to 219 ms, `getCacheKey`, `_getChildren`); GPU process: 17–45 synchronous pipeline creations, 58–650 ms |

### Every walk frame over 34 ms (two or more vsyncs missed)

| run | t s | rAF ms | x, z (y) | engine: frame / render ms | engine cause | engine detail | CDP: longest task / main busy / GC ms | CDP top self (ms) | CDP GPU process |
|---|---|---|---|---|---|---|---|---|---|
| r1-high-cdpwalk-room | 50.71 | 50.1 | 333, 999 (-20) | 42.8 / 40.7 | render 41 ms | scatter grow birch-river 0.4; draws 448; heap 13.3 MB | 43.1 / 34.8 / 0 | build three-DVfalMfU.js:43068 6.1; writeBuffer 1.5; getDataFromNode three-DVfalMfU.js:88940 1.4 | GPU main busy 0; CrGpuMain RunTask 20.9 |
| r1-high-cdpwalk-room | 57.46 | 50.0 | 354, 965 (-21) | 56.5 / 55.2 | render 55 ms | draws 446; heap 0.4 MB | 56.9 / 50 / 0 | (program) 5.4 | GPU main busy 30.2; CrGpuMain RunTask 71.8 |
| r1-high-cdpwalk-room | 58.29 | 833.3 | 355, 964 (-21) | 824.6 / 822.1 | render 822 ms | draws 485; heap 0.4 MB | 826.4 / 833.1 / 0 | (program) 5.7 | GPU main busy 723.5; CrGpuMain RunTask 546.4 |
| r1-high-cdpwalk-room | 58.34 | 50.0 | 355, 964 (-21) | 824.6 / 822.1 | render 822 ms | draws 485; heap 0.4 MB | 826.4 / 41.8 / 0 | (program) 11.2 | GPU main busy 23.2; CrGpuMain RunTask 11.2 |
| r1-high-cdpwalk-room | 62.56 | 49.9 | 370, 947 (-21) | 52.5 / 51.5 | render +1 programs 52 ms | +1 programs; draws 504; heap 9 MB | 53.4 / 48.8 / 0 | build three-DVfalMfU.js:43068 8.8; writeBuffer 2.6; getShared three-DVfalMfU.js:42853 1.6 | GPU main busy 6; 1 sync pipelines 0 ms; CrGpuMain RunTask 11.1 |
| r1-high-cdpwalk-room | 64.81 | 50.0 | 383, 948 (-19) | 43.5 / 42.3 | render +2 geometries 42 ms | +2 geometries; draws 465 | 44.1 / 50 / 0 | (program) 5.3; project three-DVfalMfU.js:96396 5; setup three-DVfalMfU.js:53908 5 | GPU main busy 15; CrGpuMain RunTask 14.3 |
| r1-high-cdpwalk-room | 65.84 | 50.0 | 390, 948 (-19) | 40.7 / 38.8 | render +1 geometries 39 ms | +1 geometries; draws 512; heap 3.1 MB | 46.3 / 43.7 / 0 | draw three-DVfalMfU.js:125113 5.2; get memory 3; wasm-function[58] rapier_wasm3d_bg-Dy_oCesz.wasm:1 2 | GPU main busy 15; CrGpuMain RunTask 14.6 |
| r1-high-cdpwalk-room | 70.15 | 50.0 | 415, 949 (-20) | 56.3 / 55.2 | render +2 geometries 55 ms | +2 geometries; draws 488; heap 7.9 MB | 56.7 / 49.4 / 0 | build three-DVfalMfU.js:43068 6.3; _getChildren three-DVfalMfU.js:42573 3.4; getDataFromNode three-DVfalMfU.js:88940 2.2 | GPU main busy 3.3 |
| r1-high-cdpwalk-room | 71.65 | 66.7 | 424, 949 (-19) | 77.5 / 75.7 | render 76 ms | scatter cell willow-water 5/8 0.8; scatter grow willow-water 0.7; draws 540; heap -11.1 MB | 77.7 / 66.3 / 3 | build three-DVfalMfU.js:43068 11.9; (program) 6; writeBuffer 5.8 | GPU main busy 4.8; CrGpuMain RunTask 7.3 |
| r1-high-cdpwalk-room | 75.05 | 50.1 | 444, 950 (-18) | 54.5 / 53.7 | render +2 geometries 54 ms | +2 geometries; draws 544; heap 7.1 MB | 55 / 49 / 0 | (program) 8.3; fn three-DVfalMfU.js:44936 5.7; getAttribute three-DVfalMfU.js:88379 4.8 | GPU main busy 17; CrGpuMain RunTask 9.6 |
| r1-high-cdpwalk-room | 77.00 | 50.0 | 455, 954 (-4) | 52.8 / 51.8 | render +3 geometries +1 programs 52 ms | +1 programs; +3 geometries; draws 504; heap 8.3 MB | 53.6 / 49.9 / 0 | build three-DVfalMfU.js:43068 7.6; getDataFromNode three-DVfalMfU.js:88940 2.7; writeBuffer 2.4 | GPU main busy 8.9; CrGpuMain RunTask 8.7 |
| r1-high-cdpwalk-room | 78.20 | 66.7 | 462, 956 (5) | 53 / 52 | render 52 ms | draws 554; heap 2.2 MB | 53.8 / 66.7 / 0 | writeBuffer 46; _updateBindings three-DVfalMfU.js:83234 1.9; project three-DVfalMfU.js:96396 1.2 | GPU main busy 55.3; 4 sync pipelines 36.6 ms; CrGpuMain RunTask 38.4 |
| r1-high-cdpwalk-room | 80.60 | 49.9 | 476, 960 (1) | 60.4 / 59.1 | render 59 ms | draws 521; heap 8.2 MB | 60.7 / 49.7 / 0 | build three-DVfalMfU.js:43068 7.1; writeBuffer 3.7; getNodeType three-DVfalMfU.js:42784 2.7 | GPU main busy 3.6; CrGpuMain RunTask 9.4 |
| r1-high-cdpwalk-room | 81.70 | 50.0 | 482, 961 (-4) | 52.1 / 50.4 | render +2 geometries 50 ms | +2 geometries; draws 535; heap 4.9 MB | 52.9 / 50 / 0 | update procedural-assets-Ojvlwaev.js:43926 5; build three-DVfalMfU.js:50036 5; build three-DVfalMfU.js:43068 3.4 | GPU main busy 12.3; CrGpuMain RunTask 11.7 |
| r1-high-cdpwalk-room | 89.60 | 50.0 | 525, 976 (-7) | 60.2 / 59.1 | render +3 geometries 59 ms | +3 geometries; draws 585; heap 8 MB | 60.6 / 49.8 / 0 | generate three-DVfalMfU.js:47462 5.8; renderObject three-DVfalMfU.js:100426 5; needsRenderUpdate three-DVfalMfU.js:125280 2.9 | GPU main busy 12; CrGpuMain RunTask 11.1 |
| w2-high-nocdp | 80.03 | 50.0 | 476, 960 (1) | 49.3 / 47.9 | render 48 ms | draws 528 | no CDP trace | — | — |
| w2-high-nocdp | 80.20 | 50.0 | 477, 960 (0) | 17 / 14.2 | outside frame 29 ms | draws 529; heap 0.9 MB | no CDP trace | — | — |
| w2-high-nocdp | 80.25 | 50.1 | 477, 960 (0) | 19.8 / 17.1 | outside frame 27 ms | draws 578 | no CDP trace | — | — |
| w2-high-nocdp | 80.30 | 50.0 | 477, 960 (0) | 15.8 / 13.9 | outside frame 32 ms | draws 528; heap 0.9 MB | no CDP trace | — | — |
| w2-high-nocdp | 80.35 | 49.9 | 478, 960 (-1) | 26.2 / 22.6 | outside frame update three-DVfalMfU.js:1935635 26 40 ms | draws 578; heap 0.4 MB | no CDP trace | — | — |
| w2-high-nocdp | 80.42 | 66.7 | 478, 960 (-1) | 26.2 / 22.6 | outside frame update three-DVfalMfU.js:1935635 26 40 ms | draws 578; heap 0.4 MB | no CDP trace | — | — |
| w2-high-nocdp | 80.47 | 50.0 | 478, 960 (-2) | 72.8 / 70.4 | render 70 ms | draws 585; heap 0.4 MB | no CDP trace | — | — |
| w2-high-nocdp | 80.55 | 83.3 | 479, 960 (-2) | 72.8 / 70.4 | render 70 ms | draws 585; heap 0.4 MB | no CDP trace | — | — |
| w2-high-nocdp | 80.62 | 66.7 | 479, 961 (-3) | 72.8 / 70.4 | render 70 ms | draws 585; heap 0.4 MB | no CDP trace | — | — |
| w2-high-nocdp | 80.68 | 66.7 | 479, 961 (-3) | 66.4 / 63.9 | render 64 ms | draws 533; heap 0.5 MB | no CDP trace | — | — |
| w2-high-nocdp | 80.75 | 66.6 | 480, 961 (-3) | 67.7 / 64.5 | render 65 ms | draws 533; heap 0.5 MB | no CDP trace | — | — |
| w2-high-nocdp | 80.80 | 50.0 | 480, 961 (-4) | 67.7 / 64.5 | render 65 ms | draws 533; heap 0.5 MB | no CDP trace | — | — |
| w2-high-nocdp | 80.87 | 66.7 | 481, 961 (-4) | 57.7 / 55.5 | render 56 ms | draws 584; heap 0.5 MB | no CDP trace | — | — |
| w2-high-nocdp | 80.92 | 49.9 | 481, 961 (-4) | 61.8 / 59 | render 59 ms | collider 7/9/13 0.1; collider 7/9/16 0.1; draws 584; heap 0.7 MB | no CDP trace | — | — |
| w2-high-nocdp | 80.98 | 66.7 | 481, 961 (-4) | 61.8 / 59 | render 59 ms | collider 7/9/13 0.1; collider 7/9/16 0.1; draws 584; heap 0.7 MB | no CDP trace | — | — |
| w2-high-nocdp | 81.05 | 66.7 | 482, 961 (-4) | 60.6 / 57.9 | render 58 ms | draws 533; heap 0.5 MB | no CDP trace | — | — |
| w2-high-nocdp | 81.23 | 49.9 | 483, 962 (-5) | 36 / 34 | render 34 ms | group E rock-slab 0.1; draws 524 | no CDP trace | — | — |
| w2-high-nocdp | 81.45 | 50.0 | 484, 962 (-6) | 17.3 / 13.9 | outside frame 23 ms | draws 574; heap 1.6 MB | no CDP trace | — | — |
| w2-high-nocdp | 81.67 | 50.1 | 485, 962 (-8) | 41.8 / 40.3 | render +1 geometries 40 ms | +1 geometries; draws 526; heap 3.5 MB | no CDP trace | — | — |
| w2-high-nocdp | 81.85 | 50.1 | 486, 963 (-8) | 37.4 / 35.8 | render 36 ms | draws 526; heap 0.8 MB | no CDP trace | — | — |
| w3-medium-nocdp | 28.17 | 83.4 | 248, 1103 (-32) | 4.4 / 3 | outside frame 93 ms | scatter cell fir 7/-2 0.0; scatter cell burnt-2 11/11 0.0; draws 296; heap 1.7 MB | no CDP trace | — | — |
| w4-high-cdpwalk | 2.27 | 66.7 | 158, 1229 (-41) | 57 / 55.7 | render +3 geometries +1 programs 56 ms | +1 programs; +3 geometries; draws 434; heap 9.7 MB | 57.9 / 59.5 / 0 | build three-DVfalMfU.js:43068 9.8; writeBuffer 3.6; _getChildren three-DVfalMfU.js:42573 2 | GPU main busy 11; CrGpuMain RunTask 13.0 |
| w4-high-cdpwalk | 11.25 | 50.0 | 189, 1185 (-39) | 64.3 / 61.8 | render +1 geometries +1 programs 62 ms | scatter grow scree 0.7; scatter cell scree 3/9 0.7; +1 programs; +1 geometries; draws 411; heap 14.7 MB | 65.1 / 48.6 / 0 | build three-DVfalMfU.js:43068 8.2; getCacheKey three-DVfalMfU.js:42646 2.2; getChildren three-DVfalMfU.js:42517 2 | GPU main busy 9.5; CrGpuMain RunTask 11.6 |
| w4-high-cdpwalk | 33.79 | 66.7 | 268, 1076 (-29) | 75.5 / 73.7 | render 74 ms | scatter cell talus-1 4/7 1.6; scatter grow talus-1 1.5; draws 430; heap -6.3 MB | 75.9 / 66.1 / 2.9 | build three-DVfalMfU.js:43068 7.6; (program) 6.1; (garbage collector) 3.6 | GPU main busy 1.7; CrGpuMain RunTask 5.5 |
| w4-high-cdpwalk | 33.84 | 50.0 | 268, 1076 (-29) | 75.5 / 73.7 | render 74 ms | scatter cell talus-1 4/7 1.6; scatter grow talus-1 1.5; draws 430; heap -6.3 MB | 75.9 / 50 / 0 | build three-DVfalMfU.js:43068 5.1; (program) 4.6; writeBuffer 3.2 | GPU main busy 4.2; CrGpuMain RunTask 17.2 |
| w4-high-cdpwalk | 51.07 | 66.6 | 334, 998 (-20) | 68.9 / 65.6 | render 66 ms | scatter grow birch-river 0.7; draws 498; heap 12.5 MB | 69.8 / 65.9 / 0 | build three-DVfalMfU.js:43068 9.9; _getChildren three-DVfalMfU.js:42573 4.7; _updateBindings three-DVfalMfU.js:83234 3.7 | GPU main busy 2.8; 3 sync pipelines 0.1 ms |
| w4-high-cdpwalk | 71.29 | 83.3 | 426, 949 (-19) | 93.3 / 91.4 | render 91 ms | scatter grow willow-water 0.8; scatter cell willow-water 5/8 0.8; draws 546; heap -9.5 MB | 93.8 / 83.3 / 2.6 | build three-DVfalMfU.js:43068 10.4; (program) 5.5; analyze three-DVfalMfU.js:42946 4.9 | GPU main busy 7.1; 1 sync pipelines 0 ms; CrGpuMain RunTask 9.8 |
| w4-high-cdpwalk | 76.43 | 50.0 | 455, 954 (-4) | 57.3 / 56 | render +3 geometries +1 programs 56 ms | +1 programs; +3 geometries; draws 559; heap -15.8 MB | 58.1 / 48.9 / 3 | build three-DVfalMfU.js:43068 6.3; _getChildren three-DVfalMfU.js:42573 5.3; writeBuffer 4.4 | GPU main busy 5.5; CrGpuMain RunTask 10.1 |
| w4-high-cdpwalk | 77.63 | 49.9 | 462, 956 (5) | 60.8 / 59.6 | render 60 ms | draws 561; heap 0.9 MB | 61.7 / 49.6 / 0 | writeBuffer 38; (program) 1.6; _needsRenderUpdate three-DVfalMfU.js:82795 1.3 | GPU main busy 44.5; 3 sync pipelines 29.3 ms; CrGpuMain RunTask 38.3 |
| w4-high-cdpwalk | 80.03 | 50.0 | 476, 960 (1) | 55.1 / 53.9 | render 54 ms | draws 579; heap -16 MB | 55.4 / 49.1 / 2.5 | build three-DVfalMfU.js:43068 6.4; writeBuffer 3.6; _getChildren three-DVfalMfU.js:42573 2.9 | GPU main busy 5.7; CrGpuMain RunTask 10.8 |
| w4-high-cdpwalk | 89.07 | 50.0 | 525, 976 (-7) | 51.4 / 50.1 | render +3 geometries 50 ms | +3 geometries; draws 594; heap 8.5 MB | 51.7 / 50 / 0 | writeBuffer 10; build three-DVfalMfU.js:43068 7.4; _update three-DVfalMfU.js:83250 1.7 | GPU main busy 12.8; CrGpuMain RunTask 9.8 |
| w5-high-nocdp-CP | 22.32 | 50.1 | 734, 568 (0) | 52 / 48.6 | render 49 ms | scatter grow krummholz 0.6; draws 508; heap 8.9 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 27.01 | 50.0 | 762, 567 (0) | 54 / 52.8 | render +2 geometries 53 ms | +2 geometries; draws 465; heap 6.5 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 31.22 | 50.0 | 787, 566 (0) | 58.9 / 56.8 | render +1 programs 57 ms | +1 programs; draws 475; heap 8.5 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 31.27 | 50.0 | 787, 566 (0) | 58.9 / 56.8 | render +1 programs 57 ms | +1 programs; draws 475; heap 8.5 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 32.64 | 50.0 | 796, 566 (0) | 45.4 / 43.4 | render +2 geometries 43 ms | +2 geometries; draws 548; heap 6.4 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 34.11 | 50.1 | 804, 566 (1) | 34.9 / 33.2 | render +1 geometries 33 ms | +1 geometries; draws 558; heap 3.8 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 35.07 | 83.3 | 810, 566 (1) | 86.4 / 85.1 | render +5 geometries +1 programs 85 ms | +1 programs; +5 geometries; draws 517; heap 16.4 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 38.52 | 66.7 | 831, 565 (4) | 66 / 63.8 | render +3 geometries 64 ms | +3 geometries; draws 554; heap 8 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 38.79 | 83.3 | 832, 565 (4) | 79.3 / 78.1 | render +2 geometries +6 programs 78 ms | +6 programs; +2 geometries; draws 569; heap 14.2 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 39.24 | 50.0 | 835, 565 (5) | 50.5 / 48.7 | render +1 programs 49 ms | scatter grow scree 0.6; scatter cell scree 8/3 0.6; +1 programs; draws 571; heap 9.2 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 42.36 | 50.0 | 852, 566 (8) | 62.8 / 59.6 | render 60 ms | scatter cell talus-2 8/2 1.2; scatter grow talus-2 1.0; draws 620; heap 10.7 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 45.26 | 83.4 | 870, 565 (9) | 87.1 / 82.3 | render +2 programs 82 ms | scatter cell talus-1 8/6 1.2; scatter grow talus-1 1.1; +2 programs; draws 535; heap -10.4 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 45.57 | 300.0 | 870, 565 (9) | 273.9 / 271.5 | render 272 ms | scatter cell spruce-young 16/2 0.0; scatter cell spruce-2 12/14 0.0; draws 533; heap 3.4 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 48.42 | 50.0 | 887, 569 (10) | 39.2 / 36.3 | render 36 ms | scatter cell reeds-mud 8/5 1.0; scatter grow reeds-mud 0.8; draws 585; heap 9.7 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 51.97 | 49.9 | 904, 572 (9) | 57.2 / 54.9 | render 55 ms | scatter cell talus-3 9/3 0.9; scatter grow talus-3 0.8; draws 514; heap 13 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 56.46 | 66.6 | 928, 576 (16) | 51.3 / 49.6 | render +2 geometries +4 programs 50 ms | +4 programs; +2 geometries; draws 529; heap 6.8 MB | no CDP trace | — | — |
| w5-high-nocdp-CP | 56.69 | 200.0 | 928, 577 (16) | 176.9 / 175.1 | render 175 ms | draws 584; heap 2.4 MB | no CDP trace | — | — |

### Frames of 33.3–33.4 ms (one vsync missed), grouped per run and 10 s of walk

| run | walk s | frames | x range | z range | with an engine long frame (cause) | CDP: rAF callback per frame and GPU main busy in that 10 s |
|---|---|---|---|---|---|---|
| r1-high-cdpwalk-room | 0–10 | 6 | 167–171 | 1210–1215 | 0 | p90 7.1 ms, 3 callbacks over 16.7 ms; GPU main 426 ms |
| r1-high-cdpwalk-room | 10–20 | 3 | 201–202 | 1165–1167 | 1 (render) | p90 10.4 ms, 3 callbacks over 16.7 ms; GPU main 920 ms |
| r1-high-cdpwalk-room | 40–50 | 17 | 295–301 | 1039–1045 | 0 | p90 6.9 ms, 1 callbacks over 16.7 ms; GPU main 97 ms |
| r1-high-cdpwalk-room | 50–60 | 25 | 331–359 | 956–1001 | 3 (render) | p90 12 ms, 17 callbacks over 16.7 ms; GPU main 1364 ms |
| r1-high-cdpwalk-room | 60–70 | 9 | 360–391 | 948–955 | 4 (render) | p90 15.3 ms, 62 callbacks over 16.7 ms; GPU main 2716 ms |
| r1-high-cdpwalk-room | 70–80 | 9 | 425–471 | 949–958 | 5 (render) | p90 15.1 ms, 53 callbacks over 16.7 ms; GPU main 2743 ms |
| r1-high-cdpwalk-room | 80–90 | 39 | 476–526 | 960–976 | 7 (render) | p90 18.6 ms, 178 callbacks over 16.7 ms; GPU main 3083 ms |
| w1-high-cdp-cold | 30–40 | 1 | 268–268 | 1077–1077 | 1 (render) | p90 6.5 ms, 4 callbacks over 16.7 ms; GPU main 107 ms |
| w1-high-cdp-cold | 50–60 | 1 | 333–333 | 999–999 | 1 (render) | p90 7.1 ms, 5 callbacks over 16.7 ms; GPU main 135 ms |
| w1-high-cdp-cold | 70–80 | 1 | 423–423 | 949–949 | 1 (render) | p90 8 ms, 9 callbacks over 16.7 ms; GPU main 381 ms |
| w1-high-cdp-cold | 80–90 | 7 | 496–525 | 965–976 | 1 (render) | p90 12.7 ms, 5 callbacks over 16.7 ms; GPU main 968 ms |
| w2-high-nocdp | 70–80 | 4 | 471–475 | 958–959 | 3 (render) | — |
| w2-high-nocdp | 80–90 | 122 | 476–529 | 960–977 | 35 (outside frame, render) | — |
| w3-medium-nocdp | 50–60 | 1 | 359–359 | 956–956 | 1 (render) | — |
| w3-medium-nocdp | 70–80 | 1 | 462–462 | 955–955 | 0 | — |
| w4-high-cdpwalk | 0–10 | 15 | 155–183 | 1192–1234 | 2 (render) | p90 11.4 ms, 11 callbacks over 16.7 ms; GPU main 1710 ms |
| w4-high-cdpwalk | 10–20 | 2 | 201–202 | 1166–1167 | 1 (outside frame) | p90 11.5 ms, 8 callbacks over 16.7 ms; GPU main 1827 ms |
| w4-high-cdpwalk | 20–30 | 1 | 248–248 | 1103–1103 | 1 (render) | p90 10.9 ms, 2 callbacks over 16.7 ms; GPU main 1252 ms |
| w4-high-cdpwalk | 30–40 | 12 | 258–290 | 1049–1089 | 1 (render) | p90 12.7 ms, 12 callbacks over 16.7 ms; GPU main 1790 ms |
| w4-high-cdpwalk | 40–50 | 11 | 291–319 | 1017–1048 | 1 (render) | p90 13.1 ms, 2 callbacks over 16.7 ms; GPU main 1978 ms |
| w4-high-cdpwalk | 50–60 | 10 | 338–360 | 955–992 | 5 (render) | p90 12.8 ms, 12 callbacks over 16.7 ms; GPU main 2068 ms |
| w4-high-cdpwalk | 60–70 | 9 | 370–407 | 947–949 | 3 (render) | p90 13.3 ms, 8 callbacks over 16.7 ms; GPU main 2120 ms |
| w4-high-cdpwalk | 70–80 | 30 | 426–471 | 949–958 | 9 (render) | p90 14.3 ms, 33 callbacks over 16.7 ms; GPU main 2311 ms |
| w4-high-cdpwalk | 80–90 | 46 | 479–525 | 961–976 | 5 (render) | p90 16.4 ms, 102 callbacks over 16.7 ms; GPU main 2293 ms |
| w5-high-nocdp-CP | 0–10 | 21 | 618–630 | 573–574 | 0 | — |
| w5-high-nocdp-CP | 10–20 | 1 | 666–666 | 570–570 | 1 (render) | — |
| w5-high-nocdp-CP | 20–30 | 13 | 729–779 | 566–568 | 3 (render) | — |
| w5-high-nocdp-CP | 30–40 | 27 | 794–839 | 565–566 | 5 (render) | — |
| w5-high-nocdp-CP | 40–50 | 41 | 840–890 | 565–569 | 3 (render) | — |
| w5-high-nocdp-CP | 50–60 | 49 | 894–940 | 570–579 | 2 (render) | — |
| w5-high-nocdp-CP | 60–70 | 74 | 940–940 | 579–579 | 0 | — |
| w5-high-nocdp-CP | 70–80 | 68 | 940–940 | 579–579 | 0 | — |
| w5-high-nocdp-CP | 80–90 | 104 | 940–940 | 579–579 | 0 | — |

- Every frame over 33.3 ms of every walk, one row each (843 rows): `/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/01f46cbe-a128-41c1-acea-61177a10163b/scratchpad/measure/freeze-table-all.md`.

## (c) GC, compile and main-thread totals

### GC, compile and main-thread totals over the 90 s walk window (Chrome trace runs)

| run | main busy ms | tasks | tasks >50 ms | GC pauses (main) | GC total ms | GC max ms | major / minor | GC on workers ms (max) | V8 compile main ms | Dawn compile events (top) | pipeline-create sampled ms (main) | DroppedFrame events |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1-high-cdpwalk-room | 53731 | 131646 | 12 (1474 ms) | 89 | 178.9 | 10.3 | 11 / 78 | 135.9 (8.4) | 8.3 (411) | DeviceBase::APICreateRenderPipeline 27× 83.6 ms (max 12.6); metal::ShaderModule::CreateFunction 44× 79 ms (max 10.4); tint::msl::writer::Generate 28× 69.3 ms (max 9.8) | 1519.7 | 232 |
| w1-high-cdp-cold | 39753 | 161500 | 0 (0 ms) | 96 | 106.7 | 3.2 | 10 / 86 | 64.2 (1.3) | 5.2 (411) | DeviceBase::APICreateRenderPipeline 27× 54.5 ms (max 7.3); metal::ShaderModule::CreateFunction 42× 50.2 ms (max 5.2); tint::msl::writer::Generate 28× 42.6 ms (max 5) | 1377.8 | 10 |
| w4-high-cdpwalk | 68244 | 83620 | 10 (642 ms) | 88 | 184.9 | 6.7 | 5 / 83 | 126.5 (2.5) | 8.6 (412) | DeviceBase::APICreateRenderPipeline 27× 107.3 ms (max 13.3); metal::ShaderModule::CreateFunction 34× 99.9 ms (max 11.3); tint::msl::writer::Generate 26× 88.8 ms (max 10.7) | 2418 | 227 |

### Main-thread tasks over 50 ms in the walks, with their top functions (Chrome trace runs)

| run | walk s | task ms | top self (ms) | top inclusive below the frame loop (ms) |
|---|---|---|---|---|
| r1-high-cdpwalk-room | 57.41 | 56.9 | (program) 5.4 | — |
| r1-high-cdpwalk-room | 57.47 | 826.4 | (program) 5.9 | — |
| r1-high-cdpwalk-room | 62.51 | 53.4 | build three-DVfalMfU.js:43068 8.8; writeBuffer 3.5; getShared three-DVfalMfU.js:42853 1.6; getDataFromNode three-DVfalMfU.js:88940 1.6 | _renderScene three-DVfalMfU.js:98506 50.4; render three-DVfalMfU.js:98336 50.4 |
| r1-high-cdpwalk-room | 70.11 | 56.7 | build three-DVfalMfU.js:43068 6.3; writeBuffer 3.6; _getChildren three-DVfalMfU.js:42573 3.4; getDataFromNode three-DVfalMfU.js:88940 2.2 | _renderScene three-DVfalMfU.js:98506 54.9; render three-DVfalMfU.js:98336 54.9 |
| r1-high-cdpwalk-room | 71.59 | 77.7 | build three-DVfalMfU.js:43068 12.1; writeBuffer 5.8; (program) 5.4; getVarFromNode three-DVfalMfU.js:89144 5.1 | _renderObjectDirect three-DVfalMfU.js:100573 63.1; renderObject three-DVfalMfU.js:100426 63.1; _renderObjects three-DVfalMfU.js:100177 63.1 |
| r1-high-cdpwalk-room | 75.01 | 55.0 | (program) 8.7; fn three-DVfalMfU.js:44936 5.7; getAttribute three-DVfalMfU.js:88379 4.8; generate three-DVfalMfU.js:48217 4.4 | _renderObjectDirect three-DVfalMfU.js:100573 41; renderObject three-DVfalMfU.js:100426 41 |
| r1-high-cdpwalk-room | 76.96 | 53.6 | build three-DVfalMfU.js:43068 7.6; writeBuffer 3.7; getDataFromNode three-DVfalMfU.js:88940 2.7; setHashNode three-DVfalMfU.js:87596 2 | — |
| r1-high-cdpwalk-room | 78.15 | 53.8 | writeBuffer 42.1; _updateBindings three-DVfalMfU.js:83234 1; project three-DVfalMfU.js:96396 0.8; updateForRender three-DVfalMfU.js:93135 0.8 | _renderScene three-DVfalMfU.js:98506 51.8; render three-DVfalMfU.js:98336 51.8 |
| r1-high-cdpwalk-room | 80.55 | 60.7 | build three-DVfalMfU.js:43068 8.8; writeBuffer 3.7; getNodeType three-DVfalMfU.js:42784 2.7; generateNodeType three-DVfalMfU.js:47376 2.7 | _renderScene three-DVfalMfU.js:98506 57.3; render three-DVfalMfU.js:98336 57.3 |
| r1-high-cdpwalk-room | 81.66 | 52.9 | analyze three-DVfalMfU.js:42946 5.1; update procedural-assets-Ojvlwaev.js:43926 5; build three-DVfalMfU.js:50036 5; build three-DVfalMfU.js:43068 3.4 | _renderScene three-DVfalMfU.js:98506 27.6; render three-DVfalMfU.js:98336 27.6 |
| r1-high-cdpwalk-room | 89.56 | 60.6 | generate three-DVfalMfU.js:47462 6; renderObject three-DVfalMfU.js:100426 5; needsRenderUpdate three-DVfalMfU.js:125280 2.9; build three-DVfalMfU.js:43068 2.3 | _renderScene three-DVfalMfU.js:98506 40.7; render three-DVfalMfU.js:98336 40.7 |
| r1-high-cdpwalk-room | 90.00 | 66.1 | (anonymous) 19.1; innerSerialize :214 12.1; (program) 7.6; (garbage collector) 5.7 | _renderScene three-DVfalMfU.js:98506 11.9; render three-DVfalMfU.js:98336 11.9; _renderObjectDirect three-DVfalMfU.js:100573 11.9 |
| w4-high-cdpwalk | 2.22 | 57.9 | build three-DVfalMfU.js:43068 10.1; writeBuffer 2.3; _getChildren three-DVfalMfU.js:42573 2.2; build three-DVfalMfU.js:45179 1.8 | _renderScene three-DVfalMfU.js:98506 54.9; render three-DVfalMfU.js:98336 54.9 |
| w4-high-cdpwalk | 11.21 | 65.1 | build three-DVfalMfU.js:43068 10.6; writeBuffer 3.5; generateNodeType three-DVfalMfU.js:47376 2.7; getChildren three-DVfalMfU.js:42517 2.4 | _renderScene three-DVfalMfU.js:98506 61.3; render three-DVfalMfU.js:98336 61.3 |
| w4-high-cdpwalk | 33.72 | 75.9 | build three-DVfalMfU.js:43068 8.1; (program) 6.6; analyze three-DVfalMfU.js:42946 3.6; getDataFromNode three-DVfalMfU.js:88940 3.6 | _renderObjectDirect three-DVfalMfU.js:100573 64.8; renderObject three-DVfalMfU.js:100426 64.8; _renderObjects three-DVfalMfU.js:100177 64.8 |
| w4-high-cdpwalk | 33.80 | 53.0 | build three-DVfalMfU.js:43068 6.6; _getChildren three-DVfalMfU.js:42573 3; (program) 2.8; addNode three-DVfalMfU.js:87607 2.5 | _renderScene three-DVfalMfU.js:98506 49.7; render three-DVfalMfU.js:98336 49.7 |
| w4-high-cdpwalk | 51.00 | 69.8 | build three-DVfalMfU.js:43068 10; _getChildren three-DVfalMfU.js:42573 4.7; _updateBindings three-DVfalMfU.js:83234 3.7; writeBuffer 3.5 | _renderScene three-DVfalMfU.js:98506 63.7; render three-DVfalMfU.js:98336 63.7 |
| w4-high-cdpwalk | 71.20 | 93.8 | build three-DVfalMfU.js:43068 12.6; analyze three-DVfalMfU.js:42946 5; getChildren three-DVfalMfU.js:42517 4.6; update procedural-assets-Ojvlwaev.js:43926 4.5 | _renderScene three-DVfalMfU.js:98506 86.4; render three-DVfalMfU.js:98336 86.4; _renderObjectDirect three-DVfalMfU.js:100573 86.4 |
| w4-high-cdpwalk | 76.39 | 58.1 | build three-DVfalMfU.js:43068 6.6; getDataFromNode three-DVfalMfU.js:88940 5.3; _getChildren three-DVfalMfU.js:42573 5.3; writeBuffer 4.9 | _renderScene three-DVfalMfU.js:98506 51.4; render three-DVfalMfU.js:98336 51.4 |
| w4-high-cdpwalk | 77.59 | 61.7 | writeBuffer 38; createCommandEncoder 11.4; (program) 2.3; _needsRenderUpdate three-DVfalMfU.js:82795 1.3 | _renderScene three-DVfalMfU.js:98506 59.3; render three-DVfalMfU.js:98336 59.3 |
| w4-high-cdpwalk | 79.99 | 55.4 | build three-DVfalMfU.js:43068 7.8; writeBuffer 3.6; _getChildren three-DVfalMfU.js:42573 2.9; (garbage collector) 2.4 | _renderScene three-DVfalMfU.js:98506 50.6; render three-DVfalMfU.js:98336 50.6 |
| w4-high-cdpwalk | 89.03 | 51.7 | build three-DVfalMfU.js:43068 9.2; writeBuffer 4.3; _getChildren three-DVfalMfU.js:42573 1.7; (program) 1.5 | _renderScene three-DVfalMfU.js:98506 48.9; render three-DVfalMfU.js:98336 48.9 |

- `w1` had no task over 50 ms. The r1 task at 90.00 s is the measuring script returning its frame log
  (`innerSerialize`), not the game. The 826 ms task has 5.9 ms of JS samples: the thread waited outside JS.

- "main busy" sums renderer main-thread `RunTask` time inside the walk window; "GC on workers" is MinorGC/MajorGC on
  the game's worker threads; Dawn compile events are in the GPU process (`gpu.dawn`). "pipeline-create sampled" is JS
  sample time under `getForRender`/`createRenderPipeline` frames.
- The same 27 render pipelines were created during the walk in every traced run (cold `w1`: 54.5 ms total, max 7.3 ms;
  warm `w4`: 107.3 ms, max 13.3 ms; room `r1`: 83.6 ms, max 12.6 ms). DroppedFrame events match the rAF count of
  missed vsyncs (10/10, 227/225, 232/229).

### Live 90 s walks (rAF intervals; engine trace on; Chrome trace where marked)

| run | tier | CDP trace | ready s | frames | median | p99 | max | >33 ms | >50 ms | >100 ms | dropped vsyncs | engine long (>33.3) | regions crossed | metres | heap before→after MB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1-high-cdpwalk-room | high | yes | 14.0 | 5170 | 16.7 | 33.4 | 833.3 | 123 | 5 | 1 | 229 | 37 | pass-x1→B→none→pass-x3 | 532 | 135→103 |
| w1-high-cdp-cold | high | yes | 12.1 | 5390 | 16.7 | 16.8 | 33.4 | 10 | 0 | 0 | 10 | 9 | pass-x1→B→none→pass-x3 | 535 | 74→104 |
| w2-high-nocdp | high | no | 11.6 | 5190 | 16.7 | 33.4 | 83.3 | 146 | 11 | 0 | 208 | 54 | pass-x1→B→none→pass-x3 | 535 | 75→130 |
| w3-medium-nocdp | medium | no | 13.6 | 5394 | 16.7 | 16.8 | 83.4 | 3 | 1 | 0 | 6 | 6 | pass-x1→B→none→pass-x3 | 535 | 115→72 |
| w4-high-cdpwalk | high | yes | 13.2 | 5175 | 16.7 | 33.4 | 83.3 | 146 | 4 | 0 | 225 | 39 | pass-x1→B→none→pass-x3 | 535 | 44→66 |
| w5-high-nocdp-CP | high | no | 14.3 | 4832 | 16.7 | 33.4 | 300.0 | 415 | 9 | 2 | 566 | 33 | pass-x6 | 373 | 68→49 |

## Load, first seconds and quality-tier switches

### Load, first live seconds and tier switches (views run)

| context | cache | ready s | first 10 s live: frames / >33 ms / max ms | engine long frames during load (>50 ms) |
|---|---|---|---|---|
| medium | cold | 11.9 | 598 / 1 / 66.7 | 67, 524, 579, 72, 78, 1257, 70 |
| high | warm | 12.0 | 599 / 1 / 33.4 | 71, 50, 136, 79, 80, 90, 1242 |

| context | switch | setQuality() call ms | slow intervals in the 8 s after (ms) | stall total ms |
|---|---|---|---|---|
| medium | high→medium | 2.1 | 183@0.19s, 117@0.31s, 11616@11.94s | 11916 |
| medium | medium→high | 0.8 | 317@0.33s, 83@0.41s, 1283@1.71s | 1683 |
| medium | high→medium | 1.7 | 150@0.16s, 83@0.24s, 1183@1.44s | 1417 |
| high | high→medium | 2.1 | 150@0.16s, 83@0.24s, 50@0.31s | 283 |
| high | medium→high | 0.8 | 317@0.32s, 100@0.42s | 417 |

### Tier switches under a Chrome trace

| trace | switch to | stall ms (sum of slow rAF) | slow intervals | main top self in the longest | Dawn sync pipelines in window | Dawn compile events (ms) | GPU main busy ms |
|---|---|---|---|---|---|---|---|
| after settle | medium | 333 | 216.7@0.23s, 116.6@0.34s | build three-DVfalMfU.js:43068 47.1; (garbage collector) 12.3; analyze three-DVfalMfU.js:42946 9.3 | 45 (193.7 ms) | 428 (627.3) | 306.5 |
| after settle | high | 850 | 466.7@0.48s, 116.7@0.6s, 266.7@0.9s | build three-DVfalMfU.js:43068 104.7; (garbage collector) 23.2; analyze three-DVfalMfU.js:42946 22.1 | 17 (649.5 ms) | 102 (1533.6) | 884 |
| 10 s after ready | medium | 817 | 483.3@0.49s, 283.2@0.77s, 50@0.86s | build three-DVfalMfU.js:43068 100.4; setup three-DVfalMfU.js:42921 19.5; analyze three-DVfalMfU.js:42946 17.4 | 45 (395.3 ms) | 428 (1320.5) | 2073.7 |
| 10 s after ready | high | 1833 | 1050@1.06s, 216.6@1.27s | build three-DVfalMfU.js:43068 219.3; analyze three-DVfalMfU.js:42946 50.1; setup three-DVfalMfU.js:42921 45 | 17 (58.1 ms) | 102 (192.3) | 1194 |

- Cold load under a Chrome trace (`w1`, 15.2 s from navigation to the walk): 1376 Dawn compile events, 1173 ms in total,
  none over 12.4 ms. Main-thread tasks over 50 ms: 1384 ms (`ScatterRuntime.syncBatches`), 1050 ms (`Engine.add` →
  `ScatterRuntime.init` → procedural `buildAsset` 841 ms), 196 ms (`bootGame`), 120 ms (`renderSound`), and four first renders of
  57–86 ms.
- Every walk load also had a 113–199 ms `TimerHandler:setTimeout` gap at frame 22–31; a `Response.arrayBuffer.then`
  script in the three.js chunk took 191–196 ms in the first load of a fresh browser (w1, r1, views medium) and 23–45 ms
  in later loads.

## Coordinator's leads

| lead | measured |
|---|---|
| A cold shader cache stalls a first visit by up to ~2 s | Not seen. Cold profile: Dawn compiles total 1173 ms over the 15 s load, no single event over 12.4 ms; first 10 s after ready: 1 frame over 33 ms, max 66.7 ms (cold) against max 33.4 ms (warm). The load's 1.2–2.1 s stall comes in cold and warm loads alike (see the next row). |
| A room builds every unit before play starts | Confirmed. At ready, room: 23 of 23 stream units and 292 of 292 placements built; solo (5 loads): 11 of 23 and 103 of 292. Ready 14.0 s in the room against 11.6–14.3 s solo. Every load has one long main-thread entry after the side files arrive (LoAF `Response.arrayBuffer.then` in `fetchSideFile`'s chain; traced cold: `Engine.add` → `ScatterRuntime.init` → procedural `buildAsset` 841 ms of a 1050 ms task): 961–1974 ms in 7 solo loads, 2232 ms in the room, where no engine frame ran during it. |
| One 1.4–1.5 s gap came from an unnamed TimerHandler | Seen once in 8 loads: the cold views load's 1257 ms gap at frame 521 holds an 849 ms `TimerHandler:setTimeout` with no function or source (LoAF) beside a 403 ms frame. At the same point of the other 7 loads (frame 532–555, 1.2–2.1 s) the work sits inside `frame()` as `ScatterRuntime.update` 831–1127 ms (5 loads; Chrome trace in w1: `syncBatches` 927 ms) or outside it with no script named (2). Separately, every walk load had a 113–199 ms `TimerHandler:setTimeout` at frame 22–31. |
| A quality-tier switch rebuilds the renderer in ~6 s | 9 switches: 283 and 417 ms (warm browser), 1683 and 1417 ms (second and third switch of the cold page), 333, 850, 817 and 1833 ms (traced, fresh browsers), and 11 916 ms once (first switch, high → medium, cold browser, 10 s after ready; an 11.6 s gap outside engine frames, `frame()` 5 ms; not traced, and not reproduced by the traced repeat of the same timing). |
| The developer's 100–300 ms hitches never reproduced headless | Still not reproduced: 3 frames of 100 ms or more in six 90 s walks (two solo at 200 and 300 ms, one in the room at 833 ms), none repeating every 5–15 s. Every number here is headless, including the room path. |

## Room path

- Ran through the room server, not through an e2e script: `e2e/RoomTwoPlayers.ts` hard-codes `fallen-star-walk` and the
  dev server, so `scripts/walk.mjs` copies its start-up (`tsx src/main.ts` with `SCENARIO=stillwater-walk`,
  `TICKETLESS=allow`, a free port, prop history in the scratchpad) and serves the production build with `/rooms`
  proxied; one headless client (`?room=…&name=Alpha`), high, the A2 route, 90 s, engine trace and Chrome trace.
- Client: ready 14.0 s; rtt 15.9 ms; up 98 kB and down 49 kB over 90 s; 2097 prediction corrections, largest
  0.00014 m, none visible. Server: 5417 ticks in the walk, 1178 ms busy (0.22 ms per tick); worst tick since start 97 ms.
- Frames: 5170, median 16.7 ms, 123 over 33 ms (108 one-vsync, 14 at 49.9–66.7 ms, one 833 ms). The 833 ms freeze is
  class 3 above.
- Not covered: a second human or bots in the room (one client only, to keep the GPU to one page).

## Files

- `report.md` (this), `tables.md` (generated tables), `freeze-table-all.md` (every frame over 33.3 ms).
- `perf-fallen/` (step 1: `perf.json`, `console.log`).
- `views/views-medium.json`, `views/views-high.json` (budget, load, tier switches), `views/webgpu-calls-high.json`,
  `views/*.png`, `views/device.json`.
- `walks/<run>.json` (frame log, engine long frames, room stats), `walks/<run>.analysis.json` (joined freezes and
  totals), `walks/<run>.profile.json` (per-10 s rAF and GPU-process load, top functions), `walks/<run>.trace.json`
  (Chrome traces, loadable in DevTools: w1 1.3 GB, w4, r1), `walks/room-server.log`.
- `switch/`, `switch-early/` (tier-switch traces and analyses), `route-probe*.json`, `build-snapshot.txt`.
- `scripts/` (`common.mjs`, `build.mjs`, `views.mjs`, `walk.mjs`, `switch.mjs`, `webgpu-calls.mjs`, `probe.mjs`,
  `analyze.mjs`, `inventory.mjs`, `tables.mjs`, `compose.py`).
