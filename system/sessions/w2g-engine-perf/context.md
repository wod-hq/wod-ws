# w2g engine performance — context

*Last updated: 2026-12-02*

Resumed 2026-11-30; Phase 1 code done and checked; exit waits on the gate and the developer's room session; engine `600ef68` (2026-12-01) fixed team-arena loads that never finished; every dev play session now writes a trace file (engine `15dc992`, play `5deb2c6`); Kettle Cut replaces two arenas (2026-12-02). Read this first, then the engine track.

## Goal and verdict

- Ask (developer, 2026-11-29): no freezes in our low-poly game; Control-class rendering on the Mac is the bar. Analyse
  our renderer and game engine, rewrite if needed.
- Verdict, approved ("yes confirmed, start now"):
  - (a) keep three.js r187 and fix how the engine uses it — ranked first
  - (b) an own WebGPU renderer only at Gate B: B1 CPU wall, B2 a blocking three path, B3 a technique three blocks; it
    would take 7.5–10.5 months to reach today's look
  - (c) full rewrite rejected: 81 % of engine code is off the frame path
- Phases: 1 fit the panel, no freezes (4–6 weeks) · 2 GPU-driven batches and baked materials (8–12) · 3 Control-class
  raster set (10–14) · 4 `ultra` extras (6–8).
- Track: engine `engineering/planning/version-track/v0.9/v0.9.md`, iterations 75–80 (Phase 1) and 81–92 (orphaned
  work committed on 2026-11-29).
- Full analysis: [refs/engine-decision.md](refs/engine-decision.md),
  [refs/architecture-analysis.md](refs/architecture-analysis.md), [refs/control-and-webgpu.md](refs/control-and-webgpu.md),
  measurements in [refs/measure-report.md](refs/measure-report.md) and [refs/native.md](refs/native.md).
- Decisions (developer, 2026-11-30):
  - OQ-1 settled: bake materials at load, then GPU-driven batches (Phase 2).
  - Lighting is where the missing realism is; Phase 3's lighting work (probe GI per zone, reflection probes, volumetric
    fog) is confirmed.

## Phase 1 state

Machine: M4 Max, panel 3024×1964 at DPR 2. Freeze gate SFG-90: 90 s A2 Stillwater walk on `high` at the panel size;
PASS when F0 (intervals ≥50 ms) = 0, F1 (>25 ms) ≤0.5 %, F2 (p99) ≤17.5 ms. Baseline: [refs/gate-baseline.md](refs/gate-baseline.md).

| Iteration | Commits (engine unless marked) | Result, before → after |
|---|---|---|
| 75 Freeze gate | play 687743e (`apps/web/perf/FreezeGate.ts`) | gate and baseline exist |
| 76 Internal resolution | f26a474, de03d5a, 3943d1e, 8188de6 | `high` GPU 14.5–16.2 → 5.3–6.6 ms; fixed ~2.1 Mpx + TAAU; twigs and cloth kept by wind sway in velocity |
| 77 Shared instancing | 9ce9169, 74fd8e5 | `writeBuffer` at pass-x3 4.18 → 0.03 MB, 918 → ~200 calls; 0 builds for a new copy of a drawn part |
| 78 Shader warm-up | c55239e | node builds and pipelines after ready 29 / 25 → 0 / 0; ready +160 ms |
| 79 Main-thread budgets | adf105d, 5140131, 0e90d38, e7dd790 (far glows on one material warmed at load), 5f154fb (scatter grows in quiet frames, never as a cell enters), bf1039c (other post chains one a frame after a play prime); play bbc660f, e4e1084, 91fbc43 (music `preload = 'metadata'`) | solo longest load task 1.1 s → ~210 ms; room join 2.2 s → 196 ms; Fallen Star room 9.2 s → 0.3–0.6 s; rooms stream like solo; Fallen Star room builds after ready 4/3 → 0/0; region B grows in a cell-entry frame 4 → 0; busiest priming frame GPU busy 38.1/23.3 → 23.3/19.3 ms; the 2 frames after a prime still run 21–23 ms busy; engine `43564aa`: arriving scatter cells go through the grow deferral, and cascade copies are keyed as their meshes; engine `2c3ce3f`: `low`'s terrain tile cast variant is primed at load, and a grow's prime is held across a tier switch; engine `cf47049`: a scene pass target that a tier switch resizes during a warm-up compile is remade at once (the race behind the switch pipelines: invalid pipelines in timed hits 44–67 → 0); results: no shader builds after load, on tier switches or on scatter grows, 12 first switches `[0×12]`, ready 10.7–10.8 s; checks: `check-grow` failed 3 of 8 on `2c3ce3f`, `check-race` passed 5 of 5 on `cf47049` |
| 80 Tier switch | d9b1b49, c885cff, cbf9dd7, 0abcb87, 8188de6; play 6c1f7b9 | switch 200–350 ms (once 11.1 s) → ~1 ms; 12 of 12 first switches 0 builds |

- play `7b5770e`: the freeze gate now flags GPU stall episodes (busy GPU pinned at the vsync period while the main thread idles) and records running VMs and `ffmpeg`. A run that fails only inside episodes reads `FAIL (environment)`.
- The first checker (2026-11-30) passed 17 of 22 iteration 78–80 lines; the test-count fails 79.4 and 79.9 are
  corrected in v0.9.

- `medium` / `high` GPU: 0.49–0.63 at three views; sightline-crown 0.702–0.704, right at the 0.7 limit (open line in
  v0.9).
- The iteration 76/77 checker failed 5 of 18 rows; all five were fixed (de03d5a, 74fd8e5) —
  [refs/check-76-77-report.md](refs/check-76-77-report.md).

## Not verified

- SFG-90 has not run on a quiet machine since the fixes; it needs both VMs stopped.
- The material-cost re-measure for Phase 2 was stopped before it reported. In region B isolation, a plain terrain material saved about 0 ms of GPU, so the 59–70 % basis for "bake first" predates Phase 1 and needs re-measuring before Phase 2 is ordered.
- SFG-90 rerun 2026-11-30: 1 of 8 runs passed, none with a shader build.
  - Another lane's `ffmpeg` pushed the load to 21–135.
  - Two VMs ran: Parallels 31.6 GB and Apple Virtualization 16.5 GB.
  - Quiet runs failed on GPU slowdowns: throughput dropped 1.5–1.8× for 4–15 s, not tied to a place.
  - `quiet.sh`'s foreign-Chrome count is wrong: it counts the gate's own Chrome.
- The developer's own 100–300 ms hitches never reproduced headless; the traced room session below is not done.
- The Metal System Trace (2.6 GB) was recorded to the scratchpad and never analysed; the scratchpad is temporary.

## Open work

- Load tasks over 100 ms, all behind the loading screen:
  - the priming draw at ready 207–224 ms
  - terrain start 180–210 ms (`Terrain.init`, moon bake)
  - the browser's `AudioContext` constructor 152 ms, which cannot be split
  - play's `extra-radio-tune` sound recipe 105 ms (renders 32 s of sound in one call; shorten the recipe)
- Region B tuning from `phase1/region-b/findings.md`: coarser far terrain LOD, shorter near bands, fewer shadow taps,
  GTAO 0.35; about 0.3–1.3 ms each, guessed.
- `Tracers.ts` still uploads its ribbon data every frame.
- Open lines from the orphaned work: #82 five LODs vs `models.md` #2 · #85 `seatHeight` uphill edge · #88 test the
  cascade throttle · #92 Random mission's 503 (`whiteout-mission-map` unregistered) and designer map items.
- Builder handovers with findings: [refs/handover-tier.md](refs/handover-tier.md),
  [refs/handover-i79.md](refs/handover-i79.md), [refs/handover-i80.md](refs/handover-i80.md).

## Waiting on the developer

- Fallen Star: restored to HEAD on 2026-11-30; the 247-prop catalog spread is backed up in
  `WS/.local/backups/fallen-star-2026-11-30/`.
- The designer test worlds (`new-test`, `new-mission`, `test-test-test`, 5 generated drafts, about 48 files) fail
  play's `SceneBudgets`. Recommended: move them to `.local` and drop their `index.ts` entries.
- The gate needs both VMs stopped and `sudo powermetrics` logged beside each run. The "Apple Virtualization" VM is
  Docker Desktop's Linux VM.
- Traced room session: start the room server and the web app, then play ten minutes in any map.
  - `pnpm -C <play>/engineering/codebase/play.frontend-services --filter @wow-two-games/room-server dev`
  - `pnpm -C <play>/engineering/codebase/play.frontend-services dev`
  - Every dev session now records and uploads its trace on its own (`?trace=0` turns it off); no flag, no save call.
  - Read: `curl -s http://127.0.0.1:8416/debug/traces` (list) and `/debug/traces/<id>` (merged); clear: `DELETE` on the same URLs. Files: `apps/room-server/.cache/whiteout/traces/<id>.jsonl`. Details: play `engineering/development/development.md` § Traces.
  - Do not edit files under the running dev servers while the developer plays: the room server restarts on any source change and vite reloads pages on content changes (2026-12-02: both killed a live game).
- Held decisions: pin r187 and allow small patches.

## Arena games (2026-12-01, in this chat)

- Load bug, fixed in engine `600ef68`:
  - Arena props draw through shared instancing, so their stream batches have no objects of their own.
  - `ShaderWarmup.compile([])` made during another compile never resolved; `ZoneStreaming.ready` timed out at 60 s, and
    the game dropped back to the room.
  - All 4 arenas were checked loading in Chrome. Switchback Relay took about 30 s to load; the others about 18 s.
- Ranking, best to worst, measured from data by an Opus agent:
  1. Switchback Relay: three covered lanes; 59 % of sightlines at 30–60 m; asymmetric spawn exposure (618 / 835 m²).
  2. Halden Saddle: closed middle (12 % of cross-middle sightlines clear) with a 57.9 m mast; bots get one lane, since
     14 % of the ground is over 35°.
  3. Breaker's Sump: each team's perch, 1.8–2.0 s from spawn, sees 77–81 % of the middle; the middle is an 11 m pit with
     7 % cover.
  4. Rimefall Mill: 46 % of cross-middle sightlines clear, 9 % cover, a 56 m bare stretch, no flank.
- Proposed: delete Breaker's Sump and Rimefall Mill, and build Kettle Cut in their place.
  - 150 × 110 m, mirrored collision, three lanes: a covered haul road (carbine), a raised station pad with a mast in the
    middle, and a ridge trail (bolt).
  - Each team gets one counterable perch, at least 4 s forward of spawn, that sees no enemy spawn.
  - Target sightline mix: 15–20 % under 30 m, 40–45 % at 30–60 m, 35–40 % at 60–100 m.
- Slopes don't stop players: past 25° uphill speed only drops to 70 % (`FpsMotion.ts:150-157`). Bots stop at 35°. So
  lane walls must be colliders.
- The full ranking is in the scratchpad, which is temporary:
  /private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/01f46cbe-a128-41c1-acea-61177a10163b/scratchpad/arena-ranking/arena-ranking.md

- Done 2026-12-02 (developer: "yes, go ahead"): Breaker's Sump and Rimefall Mill deleted (22 files), Kettle Cut built and published.
  - Kettle Cut: 150 × 110 m, mirrored across x = 0 (not rotated, so each lane keeps its identity for both teams); lanes: haul road north, station pad middle, ridge trail south; 79 placements, 16 distinct builds, 137,284 level-0 triangles; every made prop on a flat seat (worst 6 cm).
  - Measured on the model and the published World: spawn exposure 0 / 0 m², perches 65 / 65 % of the middle at 5.9 / 5.7 s from spawn with no enemy spawn seen, 3 bot lanes at cost 1.0 / 1.06 / 1.15.
  - Three small misses, left open: 60–100 m share 44 % (target 35–40), ridge lane cost 1.15 (≤ 1.10), spawn to centre 7.3 s (6.5–7). Four tuning tries did not fix them without breaking a pass row.
  - The generator is `packages/content/scripts/kettle-cut.mjs`; the preview is a flat designer plan view, not an in-game shot.
  - Not verified: bot behaviour in a live match; the engine's own tree and bush scatter (the model used stand-in positions). Services `Rooms.Api/appsettings.json` and its architecture doc still listed the two removed ids: fixed with the commits of 2026-12-02.
  - The design spec and measuring scripts were in the scratchpad (temporary). Kept: the generator in the play repo and [refs/relation-model-notes.md](refs/relation-model-notes.md) (what a prop declaration needs, what the engine cannot express, seven engine and designer changes a solver needs).

## Level design (started 2026-11-30, in this chat)

- Arena audit, measured from data:
  - 36 of 49 structures float more than 0.3 m on their downhill side; none are buried. Worst: `shed-sawmill` in Breaker's Sump at 6.6 m. Rocks float up to 6.9 m. Cause: the engine seats every `ground` placement on the highest of 9 samples, and nothing flattens or pads.
  - 46–100 placements per arena, from 4–6 of 18 categories. No vehicles, signs, power links or `links` data.
  - Trees are scattered at random (Clark-Evans 0.97–1.22, against Stillwater's 0.65 stands). Breaker's Sump has 6 trees per hectare.
  - Roads are straight; p90 grade reaches 40 %.
  - Three arenas are point-symmetric halves.
  - Every edge drops to a flat 0 m plain with no horizon.
- Rules digest: 165 placement rules across 15 docs; 99 aren't enforced; 9 contradict each other; 15 give no number. The map generator keeps clearances and setbacks only in code (`BuildMissionDraft.ts`).
- Relation model, confirmed by the developer 2026-12-02:
  - each catalog prop declares how it meets the ground (pad, plinth, embed, stilts) and its companions (fuel near a generator, an apron at a door, shrubs along a trail)
  - a solver applies them in order: ground, pads, routes, seating, vegetation, companions, checks
  - the AI places primary props only
- Scratch evidence: `phase1`'s sibling folder `scratchpad/level/arena-audit.md` and `rules-digest.md`, under /private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/01f46cbe-a128-41c1-acea-61177a10163b/. It's temporary.

## Next

1. SFG-90 with the VMs stopped.
2. Kettle Cut: a live bot match and the in-game preview shot; decide on the three small misses.
3. The developer's 10-minute room session; its trace file is read from the room server.
4. Re-measure material cost, then the Phase 2 roadmap.
5. Level design: write the placement-relations convention from [refs/relation-model-notes.md](refs/relation-model-notes.md); the engine and designer changes in it come after.

## How the work ran

- Builders: Sonnet `xhigh`, a handover file at ~60 tool calls. Opus took the design call two Sonnet attempts did not
  crack (`medium` cost, 8188de6). One fresh checker per batch.
- Measure from clean snapshots, never the working tree (other chats leave content there), on a quiet machine (load
  under ~4). GPU numbers swing 2× under load.
- Commits: identity check, explicit paths, `git diff --cached --name-only`, then the commit alone (the guard blocks
  `commit -- <paths>`), then push.
- Measuring scripts, kept from the scratchpad: [refs/scripts/](refs/scripts/) — `check-78-80` (the latest checker's),
  `tier` (switch, GPU isolation, cloth capture), `i78` (walk with build counts), `room` and `simworld` (load-task
  probes), `measure` (the first measurements).
