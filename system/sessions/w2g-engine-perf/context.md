# w2g engine performance — context

*Last updated: 2026-11-29*

Paused by the developer on 2026-11-29; continues on Tuesday or Wednesday. Read this first, then the engine track.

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

## Phase 1 state

Machine: M4 Max, panel 3024×1964 at DPR 2. Freeze gate SFG-90: 90 s A2 Stillwater walk on `high` at the panel size;
PASS when F0 (intervals ≥50 ms) = 0, F1 (>25 ms) ≤0.5 %, F2 (p99) ≤17.5 ms. Baseline: [refs/gate-baseline.md](refs/gate-baseline.md).

| Iteration | Commits (engine unless marked) | Result, before → after |
|---|---|---|
| 75 Freeze gate | play 687743e (`apps/web/perf/FreezeGate.ts`) | gate and baseline exist |
| 76 Internal resolution | f26a474, de03d5a, 3943d1e, 8188de6 | `high` GPU 14.5–16.2 → 5.3–6.6 ms; fixed ~2.1 Mpx + TAAU; twigs and cloth kept by wind sway in velocity |
| 77 Shared instancing | 9ce9169, 74fd8e5 | `writeBuffer` at pass-x3 4.18 → 0.03 MB, 918 → ~200 calls; 0 builds for a new copy of a drawn part |
| 78 Shader warm-up | c55239e | node builds and pipelines after ready 29 / 25 → 0 / 0; ready +160 ms |
| 79 Main-thread budgets | adf105d, 5140131, 0e90d38; play bbc660f, e4e1084 | solo longest load task 1.1 s → ~210 ms; room join 2.2 s → 196 ms; Fallen Star room 9.2 s → 0.3–0.6 s; rooms stream like solo |
| 80 Tier switch | d9b1b49, c885cff, cbf9dd7, 0abcb87, 8188de6; play 6c1f7b9 | switch 200–350 ms (once 11.1 s) → ~1 ms; 12 of 12 first switches 0 builds |

- `medium` / `high` GPU: 0.49–0.63 at three views; sightline-crown 0.702–0.704, right at the 0.7 limit (open line in
  v0.9).
- The iteration 76/77 checker failed 5 of 18 rows; all five were fixed (de03d5a, 74fd8e5) —
  [refs/check-76-77-report.md](refs/check-76-77-report.md).

## Not verified

- No checker has reviewed iterations 78–80: the one started was stopped mid-run when the developer paused, with no
  report.
- SFG-90 has not run since the fixes, headless or headed.
- The developer's own 100–300 ms hitches never reproduced headless; the traced room session below is not done.
- The Metal System Trace (2.6 GB) was recorded to the scratchpad and never analysed; the scratchpad is temporary.

## Open work

- Load tasks over 100 ms, all behind the loading screen:
  - terrain start 180–210 ms (`Terrain.init`, moon bake)
  - first draw 116 ms
  - Fallen Star first draws 321–638 ms
  - play's `extra-radio-tune` sound recipe 105 ms (renders 32 s of sound in one call; shorten the recipe)
  - the browser's `AudioContext` constructor 152 ms, which cannot be split
- `Tracers.ts` still uploads its ribbon data every frame.
- Open lines from the orphaned work: #82 five LODs vs `models.md` #2 · #85 `seatHeight` uphill edge · #88 test the
  cascade throttle · #92 Random mission's 503 (`whiteout-mission-map` unregistered) and designer map items.
- Builder handovers with findings: [refs/handover-tier.md](refs/handover-tier.md),
  [refs/handover-i79.md](refs/handover-i79.md), [refs/handover-i80.md](refs/handover-i80.md).

## Waiting on the developer

- Services E2E test fix (the permission system blocked the agent's edit); after it, rerun
  `dotnet test Services.BackendServices.slnx`, commit "feat: allowed the four new arena maps in the room scenario
  list", push:

```bash
sed -i '' 's/"outpost-arena"/"switchback-relay"/' /Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/wow-two-games/wow-two-games.services/engineering/codebase/services.backend-services/Rooms/tests/Rooms.Tests.E2E/QuickPlayTests.cs && sed -i '' 's/scenario = "valley-walk"/scenario = "fallen-star-walk"/' /Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/wow-two-games/wow-two-games.services/engineering/codebase/services.backend-services/Rooms/tests/Rooms.Tests.E2E/RoomsTests.cs
```

- Fallen Star (play, uncommitted: `tarn-shore`, `quarry-blockout`, `worlds/fallen-star`, deleted `levels/fallen-star`):
  an 11-24 sweep deleted its Level, and the bigger Tarn shore blocks the trail at `inst-33`.
  - Recommended: restore the Level, keep the bigger shore, clear the trail.
  - Alternative: restore all four files from HEAD.
  - This content, the designer test content (48 files), 2 `.blend1` files and the `targets.json` / `index.ts` test-world
    hunks are not Phase 1's; they fail play's `SceneBudgets` test and the room server's Fallen Star walk test.
- Traced room session: start the room server and the web app, open the link, walk about a minute, run
  `__engine.trace.save()` in the console; the JSON lands in Downloads.
  - `pnpm -C <play>/engineering/codebase/play.frontend-services --filter @wow-two-games/room-server dev`
  - `pnpm -C <play>/engineering/codebase/play.frontend-services dev`
  - https://localhost:5182/?room=trace1&scenario=stillwater-walk&name=Trace&debug&trace&autoQualitySample=1
- Held decisions: bake procedural materials into textures at load in Phase 2 (OQ-1, recommended yes); pin r187 and
  allow small patches.

## Next

1. A fresh checker reviews engine c55239e…8188de6 and play 6c1f7b9, bbc660f, e4e1084 against the v0.9 lines, from
   clean `git archive` snapshots. It then runs SFG-90 4 times headless and 4 times headed on a quiet machine.
2. Fix the load tasks over 100 ms.
3. Phase 1 exit: the developer's 10-minute room session with 0 hitches ≥100 ms.
4. Plan Phase 2.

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
