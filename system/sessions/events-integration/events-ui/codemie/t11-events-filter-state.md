# T11 — Events: shared filter state for the feed and calendar cards

*Last updated: 2026-11-22 · owner: `ocharo - sources and ai processing` (`local_c7cc71e5-c3ba-496c-98ca-6d0f00404e66`)*

Spec for a Claude builder agent in the sources lane. The CodeMie route ended on 2026-11-22: "codemie couldn't really do
anything, so let's do things ourselves". No human answers mid-run. When this spec does not settle a choice, stop and
end your reply with `QUESTION:`. When finished, end with `DONE:` and the evidence. When a rule below stops you, end with
`BLOCKED:`. It touches only `wow-two-sdk-beta.events`, and it replaces T05, whose contract it carries.

## Goal

Ocharo hosts the kit's filter bar in its own card above the Feed and the Calendar (developer, 2026-11-22: "let's
change both feed and calendar to use card for filters now"). For that the kit must give a page the feed's filter state:
the same facets the feed's toolbar renders today (regions, kinds, stage, city, source, priority, the deadline toggle,
`when`) with the server's facet counts, the match and total counts, and the query the feed lists with. `EventsFeed`
then reads that state and renders no toolbar of its own. Every consumer that passes nothing new keeps today's feed,
DOM and behaviour.

## Inputs

Paths are relative to the WoW2 root `~/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws`.

- Repo: `workbench/wow-two-sdk-beta/wow-two-sdk-beta.events` (`E`); kit `E/engineering/codebase/events.frontend-services/packages/fe-events/` (`K`)
- `K/src/kit/presentation/EventsFeed.vue`: the state at ~:181-185 (`search`, `selection`, `sort`, `customRange`), the
  facet count requests and `facetDefinitions` (~:414), `matchCount` / `totalCount` (~:537-540), the toolbar at ~:684-741
  with its `#trailing` controls (custom range picker, sort, Propose, overflow menu)
- `K/src/kit/presentation/EventsFeedStyles.ts` (`feedFacetBarClass`, `feedSortClass`, `feedPillClass`)
- `K/src/kit/facts/EventDatePresets.ts` (`EventDatePresetValues`, `eventDateRange`); the preset label map in
  `EventsFeed.vue` ~:405-410 (`datePreset…` keys); `K/src/kit/text/EventsMessages.ts` (`entry(en, ru, uz)`)
- `K/src/kit/index.ts` (the kit's exports); `K/src/kit/hooks/UseEventsRequest.ts` (the hook pattern to follow)
- The backend's date range overlaps: an event matches when `EndsMax >= from` and `StartsMin <= to`
  (`E/engineering/codebase/events.backend-services/packages/Module/Tracking/EventListQuery.cs:36-39`)

## Decisions (pre-answered)

| Situation | Do |
|---|---|
| Shape of the seam | A composable `useEventsFilters(options)` in `K/src/kit/hooks/UseEventsFilters.ts`. It owns what `EventsFeed` owns today: `search`, `selection`, `sort`, `customRange`, the date preset, the facet count requests, `facetDefinitions`, `matchCount`, `totalCount`, `select(selection)`, and the query the feed lists with. Its options are the feed props that state reads today: `client`, `catalog`, `locale`, `today`, `kinds`, `tracking`, `workflow`, `hiddenStages`, `regions`. It returns an `EventsFilters` object. In that object, `search`, `selection` and `sort` are writable `Ref`s that bind with `v-model`. `facetDefinitions`, `matchCount` and `totalCount` are reactive values (`ComputedRef`), with the server counts, that pass straight to the fe sdk `FacetBar`. Export the composable, `EventsFilters` and its options type from `./kit`. |
| The feed without the new prop | `EventsFeed` calls `useEventsFilters` from its own props and renders its toolbar exactly as today. The existing feed tests pass without edits to their assertions. |
| The feed with external state | A new optional prop `filters?: EventsFilters`. When it is set, the feed lists from that state, renders no `FacetBar` (no `events-toolbar`), and starts no facet requests of its own. |
| The trailing controls with external state | The feed renders the custom range picker (custom preset only), sort (tracking only), Propose and the overflow menu in its own right-aligned row, `data-test="events-actions"`, above the attention pills. A new optional prop `actionsTo?: string` moves that row into a consumer element through `<Teleport defer :to="actionsTo" :disabled="!actionsTo">`, so the card can host it. |
| The card's bar text | Export `eventsFacetBarLabels(locale)`. It returns the label props the feed passes to `FacetBar` today (`searchLabel` … `matchLabel`), so the card renders the same words. The feed uses it too. |
| Calendar window | `EventsFilters.toWindowQuery(from, to)` returns a `TrackingQuery` with every picked filter plus `from` / `to`. It ignores the date preset. Month- and year-precision events pass through with their precision unchanged. |
| Sharing between pages | `toRouteQuery()` and `fromRouteQuery(query)` serialise the state to and from URL query params: `q`, `stages`, `kinds`, `cities`, `sources`, `regions`, `when`, `sort`. A consumer that passes the same router query to both pages keeps the filters when moving from the feed to the calendar. |
| The `today` preset | Add `'today'` right after `'upcoming'` in `EventDatePresetValues`. `eventDateRange('today', day)` returns `{ from: day, to: day, includeUndated: false }`. The backend's overlap rule then lists every event running on that day: started on or before it, ending on or after it. Add the label key `datePresetToday` with `entry('Today', 'Сегодня', 'Bugun')`. Add it to the preset label map. |
| Style exports | Export `feedFacetBarClass`, `feedSortClass` and `feedPillClass` from `./kit`. |
| Option hints (`FacetOption.hint`) | Not in this ticket. They wait for the fe sdk release. |
| A test asserts the old behaviour | Update it only where this spec changes the behaviour. The default feed path does not change. |
| A gate fails in code this spec did not touch | Stop that step and end with `BLOCKED:`, giving the failing test and its output tail. |
| A file you must edit holds changes you did not make | End with `BLOCKED:` and name the file. Another ticket is editing it. |

## Rules

- Read first: `E/CLAUDE.md`, `E/engineering/development/{rules,frontend-guidelines,iteration-guide}.md`,
  `E/engineering/scripts/scripts.md` § Releases, `~/.claude/conventions/git.md`
- English only. Stage explicit paths only. Commit subjects follow `~/.claude/conventions/git.md`: subject only, no body.
- Everything new is additive: no prop, slot, event or export is removed or renamed.

## Steps

1. Build `useEventsFilters()` and move `EventsFeed` onto it. Then add the `filters` and `actionsTo` props and the
   `events-actions` row.
2. Add the `today` preset and its message. Then add the label helper and the style exports.
3. Vitest:
   - The feed with no `filters` renders `events-toolbar` as today. The existing tests are green.
   - A page-level `FacetBar` wired to one `useEventsFilters` drives the feed's list request: a stage, a city, a source
     and a search all reach it. The feed renders no `events-toolbar`. It renders `events-actions` with sort and Propose.
   - With `actionsTo`, the row renders inside the target element.
   - `facetDefinitions` from the composable equal the definitions the toolbar renders, keys and counts included.
   - `toWindowQuery('2026-12-01', '2026-12-31')` carries all four filters plus `from` / `to`, and ignores the preset.
   - A month-precision event passes through with `precision: month`.
   - The URL round trip restores the same state.
   - `eventDateRange('today', '2026-11-22')` gives `from = to = 2026-11-22` with undated events left out.
   - The `today` option shows in the `when` facet.
4. Gates in `K`: `pnpm typecheck`, `pnpm lint`, `pnpm format:check`, `pnpm test`, `pnpm build`, `pnpm check:package`.
   `check:package` must list `useEventsFilters`, `eventsFacetBarLabels` and `feedFacetBarClass`.
5. Version track: the newest `E/engineering/planning/version-track/v*/v*.md` gets one iteration, "Shared filter state
   for the feed and calendar cards", written as `- [x] Ability to …` lines.
6. Commit and push `main`. The push publishes fe-events (`fe-v*` pushed by CI, per `scripts.md`). Wait for the run.
   Then `git pull --ff-only` if CI added a commit, and confirm `npm view @wow-two-beta/fe-events version`.

## Done when

- Every gate passes, with each command's last lines quoted, and the new tests are in the run
- A fe-events version newer than `0.0.21` is on npm, and the version track names the iteration

## Never

- Edits outside `wow-two-sdk-beta.events`, or changes to the backend
- Production deploys, worktrees, force pushes
- `git reset --hard`, `checkout --`, `restore` or `stash` on changes you did not make
- Printing a secret, or writing a host address, token or password into a file, commit or report

## Report

End with `DONE:`, then at most 8 lines: the fe-events version, the commit sha, the CI run id, the gate result lines,
and the exported names.
