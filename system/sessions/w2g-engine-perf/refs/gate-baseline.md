# SFG-90 freeze gate: first headed baseline, 2026-11-29

The developer's Mac (Apple M4 Max, 16 CPU cores, 40-core GPU; macOS 27.2; on AC power), headed Chrome 158.0.8127.38,
WebGPU adapter `apple metal-3`. Each run is a fresh Chrome at viewport 1512×982, `deviceScaleFactor` 2 (the page measured
1512×982 @2 on a 1512×982 screen; canvas buffer 2268×1473 at pixel ratio 1.5, the `high` cap). The walk is Stillwater's
A2 route live for 90 s on `high`: Alder Ford → The Throat (east line) → Weir Hollow → the no-region gap → Fir Gap. Every
run walked 533–536 m, reached waypoint 8/12 and did not stick.

- Command: `pnpm exec tsx perf/FreezeGate.ts -- --headed …` from `apps/web` (play), file
  `engineering/codebase/play.frontend-services/apps/web/perf/FreezeGate.ts`. Per-run JSON, markdown, frame columns and
  console logs: `solo-debug/`, `solo-auto/`, `room/`, `room-2/` beside this file.
- Build: all four invocations built the same unminified bundle (build id `6effc289919a`): play `25683e0` + 373 changed
  files, engine `30567f1` + 240 changed files (the working trees as they stood, other lanes' uncommitted work included).
- Pass line: F0 = 0 intervals ≥ 50 ms, F1 ≤ 0.5 % of intervals over 25 ms, F2 = p99 interval ≤ 17.5 ms.
- Result: **0 of 5 headed runs pass.** Headed rAF ran at 60 Hz (median 16.6–16.7 ms; ProMotion did not lift it to 120 Hz
  under the emulated viewport).

## What the worst frames are

- Top cause of the worst frames: `render` made of three's node builds. Over the 50 worst frames of the 5 runs, 27 are
  `render` (21 of them with node builds: on average 42 ms of `NodeBuilder.build()` in a 66 ms interval) and 23 are
  `outside frame` (missed vsyncs while the GPU took 20 ms on average, over the 16.7 ms budget).
- The same frame is the worst or second-worst render spike in every run: Weir Hollow (B) at about (373–425, 947–949),
  62–71 s into the walk, 13 node builds (36–104 ms), 4 render pipelines + 2 shader modules, 21 render objects created,
  no new program. Two more recur: The Throat at (267–269, 1076) around 33.5 s (3–5 node builds, 1.1–1.9 MB of geometry
  uploads) and the Fir Gap entry at (484–485, 962) around 81.6 s (+8 programs, 4 pipelines + 8 shader modules, GPU 56–80 ms).
- GPU-bound at the panel's size: GPU ms (submit → done estimate) median 14.6 (auto-resolution down to 0.8) to 16.0–20.3
  (scale 1). The missed vsyncs (`outside frame`) run through the whole walk, not only the dense stretches.
- The work counters are the same in every run: 174–175 node builds, 28 pipeline creations, 45 shader modules, 22–23 new
  programs and about 1 184 geometry-buffer creations per walk, all after `ready`; `writeBuffer` 824–865 calls and
  3.3–3.4 MB per frame (median), up to 1 427 calls and 6.1 MB. Only the timings move between runs.

## Conditions that skew the numbers

- **The Mac was shared with other lanes' work** (a .NET build at ~870 % CPU, vitest pools, another lane's room server on
  :8416, the Windows VM). The second room run started its walk at ~02:36 and another lane's room server started at
  02:37:23 mid-walk; the load average was 55.5 / 27.4 / 17.5 (1, 5, 15 min, 16 cores) just after. A headless check of
  the final gate file on the same build at 02:39 went from load 25.9 to 143.9 during the walk and failed with F0 76,
  F1 23.19 %, F2 50.0 ms, where the same build passed headless at 02:14 (F0 0, F1 0.33 %, F2 16.8 ms, GPU median 13.8).
  The gate now records the load average at walk start and end in each run (`load` in the JSON); runs from this baseline
  before that edit carry none. Treat solo-debug-1, solo-auto-1 and the first room run as the cleanest; re-run the gate
  on a quiet machine before judging a fix by it.
- solo-debug-2 ran under the Metal System Trace recording (below), which costs GPU and CPU time.
- `--auto-quality` opens `?debug=1&autoQualitySample=1`: the walk needs the debug bridges, and `autoQualitySample=1`
  is the switch that makes a debug page follow the shipped auto setting (`enabled()` reported `true`; the adaptive scale
  fell 1.0 → 0.8, scene pass 1814×1178 at the end). A plain non-debug URL has no `__engine` or `__game`, so the gate
  cannot steer or read the trace there.
- GPU ms is the time from a frame's first `submit` to `onSubmittedWorkDone` after its last, less the time the queue
  was still busy with the frame before; the resolve lands on the main thread, so a busy main thread inflates it.
  `engine.requestGpuTiming()` exists only in the engine's uncommitted tree and three's timestamp passes do not add up to
  wall time on this GPU (`measure/report.md`), so the gate does not use it.
- "Node builds" come from three's `renderer.debug.onNodeBuilderCreated` (each `build()` timed); the engine trace holds no
  node-build count. New programs, geometries, frame and render times, and the causes come from `__engine.trace`.

## Room

- The room server started on `stillwater-walk` (ticketless, local port) both times and the client joined (rtt 8–31 ms).
  **No bots**: Stillwater's only scenario runs the `walk` mode, which adds no bots; bots come only with the arena mode
  (`ArenaMode` calls `room.addBot`). The server roster after the second room walk lists 1 member (`Gate`), the human.
  The Verification line's "1 human, 9 bots" needs a Stillwater scenario with a bot-filling mode first.

## Metal System Trace

- `xcrun xctrace record --template 'Metal System Trace' --time-limit 100s --output gate/metal.trace --all-processes`
  ran during solo-debug-2's walk: started 02:19:09 as the walk began, no permission prompt, "Reached specified time
  limit, ending recording... Output file saved as: metal.trace", exit 0 at 02:30:43 (saving took ~10 min). The trace is
  2.6 GB at `gate/metal.trace`; it covers the 90 s walk of solo-debug-2 (worst frames at 62.53 s and 71.09 s: the
  Weir Hollow node builds; 81.66 s: 82.6 ms `outside frame` with GPU 40 ms). `xctrace export --toc` (`gate/metal-toc.xml`):
  101.0 s, with `metal-gpu-intervals`, `metal-application-command-buffer-submissions`, `metal-driver-intervals`,
  `metal-command-buffer-completed`, `gpu-performance-state-intervals` and the shader-profiler tables. Not yet analysed.
## Runs

| run | invocation | mode | F0 (≥ 50 ms) | F1 (> 25 ms) | F2 (p99) | verdict | frames | median ms | max ms | ≥ 100 ms | metres, waypoints | adaptive scale | ready s | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| solo-debug-1 | `--headed --runs 2` | ?debug=1, auto-resolution off | 1 | 2.85 % | 25.4 ms | **FAIL** | 5469 | 16.7 | 75.0 | 0 | 536 m, 8/12 | 1.0 | 9.6 |  |
| solo-debug-2 | `--headed --runs 2` | ?debug=1, auto-resolution off | 12 | 9.61 % | 33.3 ms | **FAIL** | 4744 | 16.7 | 100.6 | 1 | 535 m, 8/12 | 1.0 | 9.7 | Metal System Trace recording over the whole walk |
| solo-auto-1 | `--headed --auto-quality` | ?debug=1&autoQualitySample=1, auto-resolution on as shipped | 3 | 2.19 % | 25.5 ms | **FAIL** | 5900 | 16.6 | 74.6 | 0 | 536 m, 8/12 | 1.0 → 0.8 | 12.3 |  |
| room-debug-1 | `--headed --room` | room on a local room server, auto-resolution off | 1 | 6.60 % | 32.8 ms | **FAIL** | 4985 | 16.7 | 50.2 | 0 | 536 m, 8/12 | 1.0 | 15.4 |  |
| room-debug-1 (2nd) | `--headed --room` (again, with the server roster) | room on a local room server, auto-resolution off | 46 | 20.25 % | 50.1 ms | **FAIL** | 4203 | 17.5 | 125.0 | 2 | 536 m, 8/12 | 1.0 | 15.7 | another lane started a room server on :8416 at 02:37:23 mid-walk; load avg 55.5 / 27.4 / 17.5 just after |

## Counters per frame, median / max

| counter | solo-debug-1 | solo-debug-2 | solo-auto-1 | room-debug-1 | room-debug-1 (2nd) |
|---|---|---|---|---|---|
| GPU ms, submit → done (estimate) | 16.00 / 100.30 | 18.60 / 135.90 | 14.60 / 80.00 | 17.20 / 61.50 | 20.30 / 159.10 |
| `writeBuffer` calls | 865 / 1424 | 847 / 1427 | 851 / 1424 | 833 / 1407 | 824 / 1407 |
| `writeBuffer` MB | 3.38 / 5.86 | 3.34 / 5.87 | 3.33 / 5.85 | 3.43 / 6.08 | 3.39 / 5.90 |
| render objects created | 0 / 21 | 0 / 21 | 0 / 22 | 0 / 21 | 0 / 21 |
| draws (trace) | 446 / 657 | 445 / 657 | 446 / 657 | 440 / 652 | 434 / 650 |
| node builds | 0 / 13 | 0 / 13 | 0 / 13 | 0 / 13 | 0 / 13 |
| node build ms | 0.00 / 59.80 | 0.00 / 79.20 | 0.00 / 47.30 | 0.00 / 35.70 | 0.00 / 104.00 |
| pipeline creations (render, render async, compute) | 0 / 4 | 0 / 4 | 0 / 4 | 0 / 4 | 0 / 4 |
| shader modules created | 0 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 0 / 8 |
| geometry uploads (vertex and index buffers created) | 0 / 54 | 0 / 54 | 0 / 54 | 0 / 54 | 0 / 54 |
| geometry upload MB | 0.00 / 2.75 | 0.00 / 2.75 | 0.00 / 2.75 | 0.00 / 2.75 | 0.00 / 2.75 |
| GPU buffers created (all) | 0 / 71 | 0 / 71 | 0 / 71 | 0 / 71 | 0 / 71 |
| new programs (trace) | 0 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 0 / 8 |
| new geometries (trace) | 0 / 12 | 0 / 12 | 0 / 12 | 0 / 12 | 0 / 12 |
| new textures (trace) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| main-thread prop builds (trace) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| `frame()` ms (trace) | 5.90 / 76.90 | 8.00 / 99.90 | 7.20 / 60.20 | 6.10 / 46.80 | 13.20 / 129.90 |
| render ms (trace) | 5.20 / 75.20 | 7.10 / 96.70 | 6.50 / 58.90 | 5.50 / 44.90 | 11.90 / 124.80 |
| queue submits | 21 / 22 | 21 / 22 | 21 / 22 | 21 / 22 | 21 / 22 |

Walk totals over all frames (same order): solo-debug-1: node builds 174 (670 ms), pipelines 28, shader modules 45, new programs 23, geometry uploads 1184; solo-debug-2: node builds 174 (1052 ms), pipelines 28, shader modules 45, new programs 23, geometry uploads 1184; solo-auto-1: node builds 174 (779 ms), pipelines 28, shader modules 45, new programs 22, geometry uploads 1184; room-debug-1: node builds 175 (675 ms), pipelines 28, shader modules 45, new programs 23, geometry uploads 1176; room-debug-1 (2nd): node builds 175 (1645 ms), pipelines 28, shader modules 45, new programs 23, geometry uploads 1192.

## Worst 10 frames: solo-debug-1

| # | t s | interval ms | x, z | region | engine frame: frame / render ms | cause (engine trace) | node builds (ms) | pipelines + shader modules | programs+ / geometries+ | GPU ms | `writeBuffer` calls / MB | render objects+ | draws |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 70.48 | 75.0 | 421, 949 | B | 5191: 76.9 / 75.2 | render 75 ms | 13 (59.8) | 1 + 1 | 0 / 0 | 11.3 | 1183 / 4.75 | 21 | 536 |
| 2 | 81.61 | 41.7 | 485, 962 | pass-x3 | 5817: 12.4 / 11.8 | outside frame 32 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 19.2 | 1144 / 4.40 | 0 | 565 |
| 3 | 33.45 | 33.4 | 267, 1077 | pass-x1 | 2874: 6.4 / 5.1 | outside frame FrameRequestCallback  37 22 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 2.9 | 664 / 2.89 | 0 | 360 |
| 4 | 29.60 | 33.4 | 253, 1096 | pass-x1 | 2614: 4.2 / 3.6 | outside frame 23 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 14.0 | 621 / 2.10 | 0 | 349 |
| 5 | 33.65 | 33.4 | 268, 1076 | pass-x1 | 2882: 6.7 / 5.3 | outside frame 22 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 23.3 | 676 / 2.44 | 0 | 364 |
| 6 | 53.47 | 33.3 | 342, 986 | B | 4158: 5.7 / 5.0 | outside frame 26 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 16.2 | 898 / 3.36 | 0 | 443 |
| 7 | 62.72 | 33.3 | 375, 947 | B | 4744: 5.4 / 5.0 | outside frame 24 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 14.6 | 891 / 3.17 | 0 | 439 |
| 8 | 2.66 | 33.3 | 159, 1227 | A | 966: 30.2 / 29.6 | render +3 geometries +1 program 30 ms | 5 (22.5) | 1 + 1 | 1 / 3 | 20.7 | 881 / 1.97 | 9 | 396 |
| 9 | 14.35 | 33.3 | 199, 1169 | A | 1618: 5.2 / 4.5 | outside frame 31 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 16.6 | 804 / 2.36 | 0 | 406 |
| 10 | 68.34 | 33.2 | 408, 949 | B | 5092: 8.2 / 7.4 | outside frame 18 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 20.5 | 1028 / 3.87 | 0 | 478 |

Causes of the intervals over 25 ms: outside frame 145 (3755 ms); render 11 (359 ms).

## Worst 10 frames: solo-debug-2

| # | t s | interval ms | x, z | region | engine frame: frame / render ms | cause (engine trace) | node builds (ms) | pipelines + shader modules | programs+ / geometries+ | GPU ms | `writeBuffer` calls / MB | render objects+ | draws |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 62.53 | 100.6 | 373, 947 | B | 4312: 99.9 / 96.7 | render 97 ms | 13 (79.2) | 4 + 2 | 0 / 0 | 12.2 | 1028 / 3.38 | 21 | 442 |
| 2 | 71.09 | 83.4 | 425, 949 | B | 4736: 81.3 / 79.5 | render 80 ms | 10 (62.2) | 2 + 4 | 0 / 0 | 18.4 | 1110 / 4.07 | 14 | 486 |
| 3 | 81.66 | 82.6 | 485, 962 | pass-x3 | 5214: 13.1 / 11.9 | outside frame FrameRequestCallback  15 67 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 40.4 | 1138 / 4.59 | 0 | 512 |
| 4 | 83.48 | 65.7 | 495, 965 | pass-x3 | 5291: 51.6 / 50.4 | render 50 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 23.7 | 1127 / 4.71 | 0 | 553 |
| 5 | 73.47 | 58.2 | 439, 950 | B | 4850: 39.1 / 38.1 | render 38 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 22.5 | 1045 / 4.21 | 0 | 489 |
| 6 | 63.47 | 57.9 | 379, 948 | B | 4357: 10.9 / 9.8 | outside frame FrameRequestCallback  13 42 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 18.3 | 952 / 3.35 | 1 | 499 |
| 7 | 81.59 | 50.1 | 484, 962 | pass-x3 | 5212: 39.0 / 37.9 | render +2 geometries +8 programs 38 ms | 4 (21.9) | 4 + 8 | 8 / 2 | 80.5 | 1171 / 4.78 | 4 | 512 |
| 8 | 58.47 | 50.0 | 357, 960 | B | 4108: 10.1 / 9.1 | outside frame FrameRequestCallback  12 41 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 19.0 | 904 / 3.50 | 0 | 440 |
| 9 | 68.48 | 50.0 | 409, 949 | B | 4608: 34.9 / 33.7 | render 34 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 19.5 | 1025 / 4.06 | 0 | 479 |
| 10 | 75.14 | 50.0 | 447, 951 | B | 4920: 39.5 / 38.0 | render +2 geometries 38 ms | 4 (23.2) | 0 + 0 | 0 / 2 | 40.7 | 1116 / 4.93 | 6 | 502 |

Causes of the intervals over 25 ms: render 283 (7831 ms); outside frame 173 (4717 ms).

## Worst 10 frames: solo-auto-1

| # | t s | interval ms | x, z | region | engine frame: frame / render ms | cause (engine trace) | node builds (ms) | pipelines + shader modules | programs+ / geometries+ | GPU ms | `writeBuffer` calls / MB | render objects+ | draws |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 81.62 | 74.6 | 485, 962 | pass-x3 | 6134: 13.3 / 11.3 | outside frame FrameRequestCallback  15 57 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 17.7 | 1138 / 4.78 | 0 | 512 |
| 2 | 70.15 | 59.3 | 419, 949 | B | 5500: 60.2 / 58.9 | render 59 ms | 13 (47.3) | 1 + 1 | 0 / 0 | 9.1 | 1157 / 4.14 | 21 | 485 |
| 3 | 64.51 | 59.1 | 385, 948 | B | 5177: 59.3 / 57.5 | render 58 ms | 13 (46.2) | 4 + 2 | 0 / 0 | 15.1 | 1096 / 4.12 | 22 | 512 |
| 4 | 37.23 | 49.9 | 281, 1060 | pass-x1 | 3371: 47.7 / 45.5 | render +1 geometry 46 ms | 3 (27.4) | 0 + 0 | 0 / 1 | 16.5 | 809 / 3.85 | 3 | 446 |
| 5 | 81.56 | 42.2 | 484, 962 | pass-x3 | 6132: 38.9 / 36.6 | render +2 geometries +8 programs 37 ms | 4 (20.9) | 4 + 8 | 8 / 2 | 56.5 | 1169 / 4.54 | 4 | 512 |
| 6 | 78.94 | 41.8 | 469, 958 | B | 5992: 35.1 / 34.0 | render +2 geometries 34 ms | 4 (21.2) | 0 + 0 | 0 / 2 | 10.5 | 1129 / 4.40 | 6 | 505 |
| 7 | 37.22 | 41.7 | 281, 1060 | pass-x1 | 3370: 15.1 / 14.0 | render 14 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 0.0 | 778 / 2.91 | 1 | 404 |
| 8 | 79.63 | 41.6 | 473, 959 | B | 6036: 36.9 / 36.0 | render +2 geometries 36 ms | 4 (21.3) | 0 + 0 | 0 / 2 | 27.4 | 1158 / 4.62 | 6 | 513 |
| 9 | 81.02 | 41.3 | 481, 961 | — | 6106: 20.3 / 18.8 | outside frame FrameRequestCallback  26 27 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 0.3 | 1165 / 5.28 | 0 | 523 |
| 10 | 4.27 | 33.8 | 165, 1219 | A | 999: 5.6 / 4.9 | outside frame 22 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 25.3 | 834 / 2.37 | 0 | 436 |

Causes of the intervals over 25 ms: outside frame 87 (2400 ms); render 42 (1311 ms).

## Worst 10 frames: room-debug-1

| # | t s | interval ms | x, z | region | engine frame: frame / render ms | cause (engine trace) | node builds (ms) | pipelines + shader modules | programs+ / geometries+ | GPU ms | `writeBuffer` calls / MB | render objects+ | draws |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 81.45 | 50.2 | 485, 962 | pass-x3 | 5390: 15.2 / 14.6 | outside frame 34 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 20.2 | 1113 / 4.62 | 0 | 502 |
| 2 | 70.79 | 41.8 | 424, 949 | B | 4876: 39.0 / 38.1 | render 38 ms | 10 (29.2) | 2 + 4 | 0 / 0 | 9.8 | 1090 / 3.81 | 14 | 480 |
| 3 | 8.69 | 41.7 | 180, 1197 | A | 1346: 5.3 / 4.8 | outside frame 29 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 22.6 | 823 / 2.10 | 0 | 401 |
| 4 | 62.34 | 41.7 | 373, 947 | B | 4409: 46.8 / 44.9 | render 45 ms | 13 (35.7) | 4 + 2 | 0 / 0 | 6.6 | 1014 / 3.54 | 21 | 483 |
| 5 | 10.94 | 36.2 | 187, 1186 | A | 1431: 6.5 / 5.8 | outside frame 24 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 32.9 | 827 / 2.01 | 0 | 449 |
| 6 | 7.72 | 34.1 | 176, 1202 | A | 1302: 6.1 / 5.5 | outside frame 19 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 23.0 | 795 / 2.17 | 0 | 395 |
| 7 | 11.10 | 34.0 | 188, 1185 | A | 1436: 6.4 / 5.3 | outside frame 29 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 29.4 | 821 / 2.26 | 0 | 403 |
| 8 | 11.68 | 34.0 | 190, 1182 | A | 1454: 7.1 / 6.1 | outside frame 21 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 29.5 | 819 / 2.35 | 0 | 403 |
| 9 | 11.83 | 34.0 | 190, 1182 | A | 1459: 16.1 / 15.2 | render +1 geometry 15 ms | 1 (7.0) | 0 + 0 | 0 / 1 | 28.6 | 852 / 2.54 | 3 | 451 |
| 10 | 72.29 | 34.0 | 433, 949 | B | 4952: 9.5 / 8.6 | outside frame 15 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 35.5 | 1013 / 4.37 | 0 | 475 |

Causes of the intervals over 25 ms: outside frame 314 (8452 ms); render 15 (461 ms).

## Worst 10 frames: room-debug-1 (2nd)

| # | t s | interval ms | x, z | region | engine frame: frame / render ms | cause (engine trace) | node builds (ms) | pipelines + shader modules | programs+ / geometries+ | GPU ms | `writeBuffer` calls / MB | render objects+ | draws |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 46.51 | 125.0 | 317, 1019 | B | 3110: 117.4 / 104.7 | render +2 geometries 105 ms | 2 (38.8) | 0 + 0 | 0 / 2 | 35.3 | 919 / 3.59 | 6 | 442 |
| 2 | 63.00 | 125.0 | 377, 947 | B | 3838: 129.9 / 124.8 | render 125 ms | 13 (104.0) | 4 + 2 | 0 / 0 | 15.8 | 1018 / 3.24 | 21 | 438 |
| 3 | 33.78 | 95.1 | 268, 1076 | pass-x1 | 2534: 100.5 / 97.3 | render 97 ms | 5 (68.3) | 0 + 0 | 0 / 0 | 84.6 | 765 / 2.51 | 12 | 362 |
| 4 | 81.56 | 90.6 | 485, 962 | pass-x3 | 4625: 30.7 / 28.5 | outside frame FrameRequestCallback  16 59 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 0.4 | 1123 / 4.81 | 0 | 556 |
| 5 | 33.88 | 88.6 | 269, 1075 | pass-x1 | 2535: 83.1 / 75.6 | render 76 ms | 3 (50.6) | 0 + 0 | 0 / 0 | 44.6 | 764 / 3.58 | 14 | 399 |
| 6 | 57.56 | 83.4 | 354, 965 | B | 3592: 77.3 / 74.7 | render 75 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 23.4 | 882 / 3.79 | 0 | 432 |
| 7 | 80.42 | 83.1 | 478, 960 | B | 4582: 52.0 / 45.2 | render 45 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 28.0 | 1143 / 5.07 | 0 | 516 |
| 8 | 78.88 | 75.3 | 469, 958 | B | 4528: 77.2 / 73.6 | render +2 geometries 74 ms | 4 (53.2) | 0 + 0 | 0 / 2 | 0.0 | 1118 / 4.63 | 6 | 497 |
| 9 | 71.59 | 74.9 | 428, 949 | B | 4243: 77.4 / 75.5 | render 76 ms | 8 (55.1) | 0 + 0 | 0 / 0 | 23.7 | 1112 / 4.24 | 13 | 535 |
| 10 | 49.03 | 74.1 | 327, 1007 | B | 3207: 32.1 / 30.2 | outside frame FrameRequestCallback  23 58 ms | 0 (0.0) | 0 + 0 | 0 / 0 | 27.5 | 881 / 3.69 | 0 | 479 |

Causes of the intervals over 25 ms: render 670 (20756 ms); outside frame 180 (4971 ms); RifleSystem.lateUpdate 1 (50 ms).
