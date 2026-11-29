"""Composes report.md from the hand-written text below and the generated sections of tables.md."""
import re
from pathlib import Path

M = Path(__file__).resolve().parent.parent
tables = (M / 'tables.md').read_text()
tables = re.sub(r'<!-- [a-z0-9-]+ -->\n', '', tables)
sections = {}
for part in re.split(r'(?m)^(?=### )', tables):
    if part.startswith('### '):
        title = part.split('\n', 1)[0][4:]
        sections[title] = part.rstrip() + '\n'


def section(prefix: str) -> str:
    for title, body in sections.items():
        if title.startswith(prefix):
            return body
    raise KeyError(prefix)


def budget_block() -> str:
    # The budget table plus the two GPU-pass tables that follow it in tables.md.
    start = tables.index('### Budget by stage')
    end = tables.index('### Load, first live')
    return tables[start:end].rstrip() + '\n'


S = M.as_posix()
report = f"""# Whiteout frame budget and freezes, measured — 2026-11-29

Numbers from headless Chrome on one Mac; no opinions. Raw JSON, traces and scripts sit beside this file in `{S}/`.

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

{budget_block()}
- Columns: "CPU in frame() traced" is the mean of 120 stepped frames with every frame traced; "render()" is the time
  inside the installed render function (three.js `WebGPURenderer` CPU work: scene walk, bindings, encoding); "systems"
  is the rest of `frame()`. "pipelined ms/frame" is 120 untraced frames back to back, then GPU idle (as `Perf.ts`).
  "serial" runs `frame()` then awaits `gpuIdle()` per frame (median of 30); "GPU after submit" is the difference.
- "pipelines (cached)" is `renderer._pipelines.caches.size`; programs, geometries, textures, render targets and GPU
  memory are `renderer.info.memory`. Per-view screenshots: `views/<tier>-<view>.png`.

{section('WebGPU calls per frame')}
{section('Step 1')}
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

{section('Every walk frame over 34 ms')}
{section('Frames of 33.3')}
- Every frame over 33.3 ms of every walk, one row each (843 rows): `{S}/freeze-table-all.md`.

## (c) GC, compile and main-thread totals

{section('GC, compile and main-thread totals')}
{section('Main-thread tasks over 50 ms')}
- `w1` had no task over 50 ms. The r1 task at 90.00 s is the measuring script returning its frame log
  (`innerSerialize`), not the game. The 826 ms task has 5.9 ms of JS samples: the thread waited outside JS.

- "main busy" sums renderer main-thread `RunTask` time inside the walk window; "GC on workers" is MinorGC/MajorGC on
  the game's worker threads; Dawn compile events are in the GPU process (`gpu.dawn`). "pipeline-create sampled" is JS
  sample time under `getForRender`/`createRenderPipeline` frames.
- The same 27 render pipelines were created during the walk in every traced run (cold `w1`: 54.5 ms total, max 7.3 ms;
  warm `w4`: 107.3 ms, max 13.3 ms; room `r1`: 83.6 ms, max 12.6 ms). DroppedFrame events match the rAF count of
  missed vsyncs (10/10, 227/225, 232/229).

{section('Live 90 s walks')}
## Load, first seconds and quality-tier switches

{section('Load, first live seconds')}
{section('Tier switches under a Chrome trace')}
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
"""
(M / 'report.md').write_text(report)
print(f'report.md: {len(report.splitlines())} lines')
