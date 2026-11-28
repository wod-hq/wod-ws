# T09 — Calendar page: no page heading, one strip for the region and view toggles

*Last updated: 2026-11-21*

Spec for a headless CodeMie run (`codemie-claude`, Sonnet). No human answers mid-run: when this spec does not settle
a choice, stop and end your reply with `QUESTION:`; when finished, end with `DONE:` and the evidence; when a rule
below stops you, end with `BLOCKED:`.

## Goal

The Calendar page repeats its name in a large heading under the top bar, and its region toggles (National, Central
Asia, International) sit in a row apart from the calendar's view toggles (Day … Agenda). The developer asked for both to go
(2026-11-21): no large heading, and the two toggle groups in one strip. Screenshot of today's page: `/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/59b863e0-58f0-4a53-97a8-e85f1c96d338/images/7.webp`.

## Inputs

Paths are relative to `~/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws`. `FE` = `workbench/wow-two-sdk-beta/wow-two-sdk-beta.fe/engineering/codebase/wow-two-sdk-beta-fe`; `EV` = `workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/workbench/ocharo-platform/engineering/codebase/ocharo-events.frontend-services/apps/web/src`.

- fe sdk viewer: `FE/src/presentation/display/eventCalendarViewer/EventCalendarViewer.vue` -- its header (Today, previous, next, title, view switcher) is the template's first block
- Page: `EV/presentation/events/pages/CalendarPage.vue` -- the `<header><h1 class="page-title">` and the `ToggleGroup` (`data-test="calendar-scopes"`) above `<EventCalendarViewer>`
- Tests to extend: `FE/tests/unit/presentation/display/EventCalendarViewerPhone.browser.test.ts`; the Events frontend's calendar page test, if any (find it)

## The strip (decided)

- **fe sdk:** `EventCalendarViewer` gets one new slot, `toolbar-extra`: "extra controls shown in the header between the title and the view switcher". It renders only when the consumer fills it. Document it in `EventCalendarViewer.spec.md`
- **Order in the header:** Today, previous, next, title (grows, truncates, never under 8rem) -> the slot -> the view switcher (right edge)
- **Wide (`lg`, 1024 px, and up):** everything on one row. The slot's content shares the row's control height with Today and the switcher
- **Below `lg`:** the header wraps in three rows: row 1 Today, previous, next, title; row 2 the slot, full width; row 3 the view switcher, full width (it already is). On a phone (`max-sm`) every control stays at least 40 px high, as T03 decided
- **Page:** delete the visible `<h1>Calendar</h1>` and its header. Keep `<h1 class="sr-only">` with the same text, so the page keeps a heading for screen readers. Move the region `ToggleGroup` into the viewer's `toolbar-extra` slot; props, model and the `?scope=` behaviour unchanged. Drop the wrapper `space-y-6` gap the old heading and pills needed, so the strip sits directly under the top bar
- **Other pages:** unchanged. The Feed, Reminders and Telegram delivery headings stay until the developer decides about them (the driver asked him on 2026-11-21)

## Rules

- Read first: the fe sdk repo's `CLAUDE.md`, the WoW2 root `CLAUDE.md` § SDK doctrine, `~/.claude/conventions/git.md`; `ocharo-platform/CLAUDE.md`
- Read `ToggleGroup`'s props before choosing the pills' size: the smallest size that is at least 40 px high on a phone (`max-sm`) and matches the 28 px control height of the toolbar from `sm` up; if it has no responsive size, give it a class that does
- Fix in the fe sdk what lives in the fe sdk; English only; stage explicit paths only; commit subjects follow `~/.claude/conventions/git.md`

## Steps

1. fe sdk: add the slot and the layout; extend `EventCalendarViewerPhone.browser.test.ts`:
   - at 1440 px a filled slot sits between the title and the switcher on one row (same `top` within 4 px);
   - at 390 px the slot is on its own row below the title row and above the switcher;
   - no horizontal page overflow at 390 px;
   - every control in the slot and the switcher is at least 40 px high at 390 px;
   - with the slot unfilled the header is unchanged.
2. Gates from the fe sdk workspace root: `pnpm format:check`, `pnpm lint`, `pnpm typecheck`, `pnpm test` (all projects, browser ones included), `pnpm build`
3. fe sdk version track `engineering/planning/version-track/v0.1/v0.1.md`: one iteration, "Calendar toolbar slot"
4. Commit, push `main`, wait for CI's release commit, `git pull --ff-only`, confirm with `npm view @wow-two-beta/fe version`
5. Ocharo: re-pin `@wow-two-beta/fe` to that version in every Ocharo Platform frontend that depends on it; change `CalendarPage.vue` as above, with a test that the visible heading is gone, the `sr-only` h1 remains, and `[data-test="calendar-scopes"]` is inside `[data-test="calendar"]`; run each workspace's `build`, `typecheck`, `test`
6. Ocharo track `v0.3/v0.3.md`: one line under the Events app iteration, "Calendar: one toolbar strip, no page heading"
7. Commit and push `ocharo-platform` `main` (this deploys dev); watch CI to green

## Decisions (pre-answered)

| Situation | Do |
|---|---|
| Another frontend uses `EventCalendarViewer` | Leave it as is: the slot is optional |
| An existing test asserts the pills above the viewer | Update it to the new position |
| A gate fails in code this spec did not touch | `BLOCKED:` with the failing test and its output tail |
| A file you must commit holds changes you did not make | Leave it uncommitted, finish the rest, name it in `DONE:` |
| CI release or npm publish is slow | Keep waiting: CI up to 30 min, npm up to 15 min |

## Done when

- The new tests pass inside the full gate run, quoting its last lines
- The fe release holds the slot; the Ocharo frontends pin it; `ocharo-platform` CI is green on the pushed `HEAD`

## Never

- Edits in `wow-two-sdk-beta.events` or `wow-two-sdk-beta.harvest`; production deploys; worktrees; force pushes
- `git reset --hard`, `checkout --`, `restore`, `stash` on changes you did not make
- Printing a secret, or writing a host address, token or password into a file, commit or report

## Report

End with `DONE:` then at most 8 lines: released fe version, commit shas per repo, CI run ids, gate result lines.
