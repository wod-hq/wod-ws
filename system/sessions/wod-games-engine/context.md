# WoD games engine and Whiteout: improvement wave — context

*Last updated: 2026-12-25 12:50 PM*

Stopped on 2026-12-25 for a laptop restart, by the developer's word ("we'll continue later"). Read this first, then the
ranked list in the engine's `engineering/planning/engine-review.md`.

## The ask

- Developer, 2026-12-24: improve every part of the engine not improved yet (bots, destruction, props, level designer),
  use the surplus window until Monday 2026-12-28 21:00, research all points, then set one goal; commit and push changes.
- Every upgrade lands in the engine, so all games get it.
- Humanoit soldier trial (needs his yes to Epic's licence and an 83 MB download): parked, do not re-ask.
- The three game services stay stopped until he asks.

## Where things are

| What | Where |
|---|---|
| Heads, pushed | engine `eb55074`, play `b3e863e`, services `532976e` (the docs commit of this stop comes on top) |
| Unfinished work | uncommitted in the engine and play working trees; which file belongs to which work: `scratch/lists/*` |
| Backup of it | `.local/wod-games-engine/wip/` (patch, new files and head per repository) |
| Reports, briefs, lists, scripts, pictures | `.local/wod-games-engine/scratch/` = `S` in every report |
| Build specs | engine `engineering/planning/`: `hit-shapes.md`, `mission-beats.md`, `perf-gate.md`, `collapse.md`, `broken-concrete.md` |

The scripts name the old temp path. Put it back before using them:

```bash
mkdir -p /private/tmp/claude-501/s/426355505787/scratchpad && rsync -a /Users/max/Projects/10x-ws/workbench/career/engineering/wod/wod-ws/.local/wod-games-engine/scratch/ /private/tmp/claude-501/s/426355505787/scratchpad/
```

Shared rules for builders and committers: `scratch/build-common.md`, `scratch/commit-common.md`. Clean-copy runner to
reuse: `scratch/snowfin-run.sh`, `scratch/left5fin-setup.sh`.

## Shipped in this wave (all pushed)

Shared look and baked light on every map · night grade keeps fire warm · blasts light the scene and leave soot · logs
roll and rubble blocks · hits shove, blasts stagger · planted feet, landing after vaults, lying height · clock for other
players · parallel shader load · snow surface with footprints and pits · readable container interiors · bots with
doors, vaults, leaning, honest aim · designer: goals, guards, routes, checks on the real walk grid, play from here ·
late and unseen aircraft events.

## Unfinished, in commit order

| # | Work | State | Next step |
|---|---|---|---|
| 1 | Props that differ, containers that open (`props2-*`) | last check says commit; 3 small faults (`reports/checks-at-restart.md`) | test the drawn seeds, two missing tests, rerun suites with content `BakedLight` first, commit |
| 2 | Broken pieces and heaps (`debris2-*`) | fixed after the first check; last check half run, no blocker | finish the open steps of the check, commit E, then P with its `Game.ts` lines |
| 3 | Broken pieces keep their prop's pattern | old patch no longer applies | write it anew after 1 and 2 |
| 4 | No shader built in play, steps 1–4 (`perf1-*`) | code and tests done; prop breaks 8 stalls → 0 | shadow captures, load pairs on a quiet machine, suites, fresh check, commit; then steps 5–9 |
| 5 | Mission stories, steps 1–2 (`beats1-*`) | engine half done and tested; play half written, never run | run the play checks, fresh check, commit; then steps 3–9 |
| 6 | Own hands and weapons as one engine module (`person.txt`) | pistol hands re-seated, not captured; carbine and rangefinder each need one finger value (`reports/hands.md`, top) | write the two values, captures, full checks, commit E, then `scratch/view/switch.py` in Play |
| 7 | Sunlight leaking along closed edges | only a patch: `scratch/leaks/leaks.patch` | raise `Steepest`, two tests, captures of every view |

## Then

1. Hit shapes on the drawn body (`hit-shapes.md`): a runner's counted head is 36 cm off the drawn one and 40 % of the
   drawn body cannot be hit. Starts after 6.
2. Broken concrete that looks broken, after 2 (`broken-concrete.md`), then walls that fall and stay (`collapse.md`).
3. Mission stories steps 3–9, with The Last Sounding rebuilt as proof.
4. Near trees and rounder near models, ribbed container walls, soldiers who differ, limp and heal seen by others.
5. A free ground texture slot: two missions use all 16.
6. Docs: `modules.md` and `architecture.md` lines wait in the reports; `mode-arena.md:41` and play `code-map.md:248`
   still name `BotConcealment`.
7. A room match on the committed tree, and pictures of every map against play `850da2c`.

## To bring to the developer, one at a time

- Goal, proposed: "One full round that feels finished, on any map, with friends or alone" (`engine-review.md`).
- Calls, in order, with picks: arenas end by default (8 minutes or 40 points, Endless as an option) · sprint 9 and
  crouch 2.2 m/s · one primary weapon and the pistol · licensed gun recordings · 4–8 guards in both missions · cloth
  team bands by day · tone of the mission lines (short radio, two voices).
- His listening pass for the new sounds.
