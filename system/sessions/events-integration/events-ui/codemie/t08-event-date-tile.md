# T08 — Events: one date tile layout for dated, month-only and undated events

*Last updated: 2026-11-21*

Spec for a headless CodeMie run (`codemie-claude`, Sonnet). No human answers mid-run: when this spec does not settle
a choice, stop and end your reply with `QUESTION:`; when finished, end with `DONE:` and the evidence; when a rule
below stops you, end with `BLOCKED:`. It edits the Events repo's fe-events kit, so it runs only with its owner's go
(queue status in `codemie.md`), and not at the same time as another ticket that edits `EventMediaCard.vue` (T04 does).

## Goal

An event card with no photo shows a date tile. Today a dated event shows the day, a short month and the kind's icon,
while a month-only event shows the full month and the year, so the two tiles differ in layout; the icon repeats the kind pill
(developer, 2026-11-21). Make every tile the same shape, drop the icon, and give undated events the same tile.

## Inputs

Paths are relative to `~/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws`. `E` = `workbench/wow-two-sdk-beta/wow-two-sdk-beta.events`.

- Kit: `E/engineering/codebase/events.frontend-services/packages/fe-events/src/kit/presentation/EventMediaCard.vue` -- the `tile` computed (~:168-177) and the `#fallback` template (~:254-285); `EventMediaCardSlots.ts` (the `fallback` slot's `tile` prop, documented ~:18-24); `src/kit/text/EventsMessages.ts` (interface messages)
- Tests: `packages/fe-events/tests/EventMediaCard.test.ts`, `EventsFeed.test.ts` (they assert `tile-day`, `tile-month`, `tile-year`, `event-date-tile`)
- Ocharo consumer: the Events frontend `apps/web` of `workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/workbench/ocharo-platform/engineering/codebase/ocharo-events.frontend-services/`
- Screenshots, today's dated tile and month-only tile: `/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/59b863e0-58f0-4a53-97a8-e85f1c96d338/images/3.png` (day `16`, `Dec`, icon) and `.../4.png` (`December`, `2026`, icon)

## The tile (decided)

Three slots, always in this order and always taking their space, so the text never shifts between cards:

| Slot | `data-test` | Type | Content |
|---|---|---|---|
| day | `tile-day` | 6xl, semibold, tabular | the day number; `?` in a muted tone (`/50` opacity of the tile's text colour) when the day is unknown |
| month | `tile-month` | 2xl, semibold | the short month (`Dec`, as `eventMonthName(month, locale)` returns it); `TBA` when the month is unknown |
| year | `tile-year` | lg, medium | the year, only when it is not the current year; otherwise the slot is empty but keeps its height |

| Start | Day slot | Month slot | Year slot |
|---|---|---|---|
| Dated, current year | `16` | `Dec` | empty |
| Dated, another year | `16` | `Dec` | `2027` |
| Month only | `?` (muted) | `Dec` | the year, if not current |
| Year only | `?` (muted) | `TBA` | the year, if not current |
| No start | `?` (muted) | `TBA` | empty |

- "Current year" is the year of the card's `today` (the same date the card uses for `isEventPast`); never `new Date()`
- Remove the kind icon from the fallback tile, and drop the `EventGlyph` import if nothing else in the file uses it
- The `tile` value is never null now: the `fallback` slot's `tile` prop becomes `{ big, small, month }` with `big` `'?'` for an unknown day and `month` `'TBA'` for an unknown month; update `EventMediaCardSlots.ts` and its doc comment (breaking for slot consumers in the beta kit: allowed, state it in the version track)
- `TBA` is a message key `tileUnknownMonth` in `EventsMessages.ts`, with the value `TBA` in en, ru and uz (the translations arrive with the SDK translation layer); the `?` needs no message
- The tile text stays vertically placed as today (`-mt-34` block), so photo-less cards line up with the existing grid

## Rules

- Read first: `E/CLAUDE.md`, `E/engineering/development/{rules,frontend-guidelines,iteration-guide}.md`, `E/engineering/scripts/scripts.md` § Releases, `~/.claude/conventions/git.md`
- English only; stage explicit paths only; commit subjects follow `~/.claude/conventions/git.md` (subject only)

## Steps

1. Edit `EventMediaCard.vue`, `EventMediaCardSlots.ts`, `EventsMessages.ts` as above
2. Update `EventMediaCard.test.ts` and `EventsFeed.test.ts`: the five rows of the second table, each asserting the three slots' text; no `EventGlyph` inside the fallback tile; the year slot present and empty for the current year
3. Gates in `packages/fe-events`: `pnpm typecheck`, `pnpm lint`, `pnpm format:check`, `pnpm test`, `pnpm build`, `pnpm check:package`
4. Version track: the newest `E/engineering/planning/version-track/v*/v*.md` gets one iteration, "One date tile layout", `- [x] Ability to …` lines
5. Commit, push `main`; the push publishes fe-events (`fe-v*` pushed by CI, `scripts.md`); wait for the run; confirm `npm view @wow-two-beta/fe-events version`, then `git pull --ff-only`
6. Ocharo: re-pin `@wow-two-beta/fe-events` to that version in the Events frontend; run its `build`, `typecheck`, `test`; add a line to the v0.3 track iteration of the Events app; commit, push `ocharo-platform` `main` (this deploys dev) and watch its CI to green

## Decisions (pre-answered)

| Situation | Do |
|---|---|
| The year slot cannot keep its height without a visible gap | Give it a fixed `min-h` equal to its line height; never remove the slot |
| Another test asserts the old month-only tile (`December` + `2026`) | Update it to this spec's table |
| `EventMediaCard.vue` holds uncommitted changes you did not make | `BLOCKED:` and name them; another ticket is editing it |
| A gate fails in code this spec did not touch | `BLOCKED:` with the failing test and its output tail |
| CI release or npm publish is slow | Keep waiting: CI up to 30 min, npm up to 15 min |

## Done when

- Every gate passes, quoting each command's last lines; the new tests are in the run
- The fe-events release holds the change; the Events frontend pins it; `ocharo-platform` CI is green on the pushed `HEAD`

## Never

- Production deploys; worktrees; force pushes; `git reset --hard`, `checkout --`, `restore`, `stash` on changes you did not make
- Changes to anything but the tile, its slot type, its message and the tests; the card's pills, title and meta lines stay
- Printing a secret, or writing a host address, token or password into a file, commit or report

## Report

End with `DONE:` then at most 8 lines: the fe-events version, commit shas per repo, CI run ids, gate result lines.
