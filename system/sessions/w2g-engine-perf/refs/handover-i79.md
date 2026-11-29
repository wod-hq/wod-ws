# Iteration 79 (main-thread budgets): handover

State: items 1 and 2 done, committed and pushed in the engine as adf105d ("perf: sliced tile, scatter and bake work
under a frame budget"). Item 3 (room streams like solo) not done: it needs a design call. Play is unchanged.

Changes (engine):
- `src/terrain/Terrain.ts`: first bakes go into a `landed` queue and are taken in with their mesh, 4 ms a frame (at
  least one); a tile is drawable only once it has data, so it never shows without its mesh.
- `src/world/runtime/ScatterRuntime.ts`: `syncBatches` works in 6 ms slices (`syncLeft` carries the rest to the next
  frame); a layer's batches wait for all its levels from the build workers (`fetched`); solid layers' colliders come
  from a worker build; impostor atlases are reserved, then filled one a frame in frames with no sync work; `settled`
  drives slices and fills.
- `src/world/runtime/Impostors.ts`: `reserve` + `fill`; `bake` does both.
- Test: `tests/unit/world/runtime/ScatterRuntime.test.ts` (batches from worker builds, no main-thread build).

Measured (scripts/walk79.mjs, scripts/profile79.mjs; JSON `walk79-*.json`, `profile79-*.json`), high, 1920x1080:
- solo: longest load task 1 002-1 099 -> 211-214 ms; >100 ms tasks 5 -> 3; ready 11.61-12.02 -> 10.53-10.60 s.
- room: longest 2 147-2 161 -> 2 117-2 125 ms; >100 ms 5-6 -> 4; ready 13.64-13.92 -> 12.63-12.64 s; room-open
  task 909-919 -> 190 ms.
- walk: tasks >50 ms 0 -> 0; spikes >=50 ms 0-4 -> 0; bridge node builds and pipelines after ready 0 -> 0.
- load averages 2.8-9.8.

Left over 100 ms (named):
- solo start task 211-232 ms: `Terrain.init` 122 ms (its `padMask` 94 ms) + first draw 119 ms (node builds).
- 230 ms play phase watcher (`setPhase` -> `applyPhase`), 106-110 ms `TimerHandler:setTimeout`, 154 ms
  `Response.arrayBuffer.then` at ~2 s.
- room: a 2.1 s task at start (`Response.arrayBuffer.then`), not profiled; profile79.mjs has no `--room` yet.

Item 3 options (design call):
1. `LightPool` follows prop state: ZoneRuntime exposes each prop visual's lit, part view and pose per socket;
   `relight` re-scores every frame in a room without allocating; rooms then pass `lights` and drop `stream.all`;
   `RoomProps.attachZone` must apply current state to units built later (a unit-built hook).
2. Make every room socket light at load at intensity 0 (a fixed set, one per socket up to the budget), units only
   switch them on; still needs the unit-built state hook.
3. Wait for iteration 80 (lights hidden by intensity), then option 2.

Next step: pick an option for item 3; profile the room's 2.1 s start task (add `--room` to profile79.mjs); slice
`Terrain.init`'s `padMask`.
