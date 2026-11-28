# T03 — Events app: desktop and phone fixes

*Last updated: 2026-11-21*

Spec for a headless CodeMie run (`codemie-claude`, Sonnet). No human answers mid-run: when this spec does not settle
a choice, stop and end your reply with `QUESTION:`; when finished, end with `DONE:` and the evidence; when a rule
below stops you, end with `BLOCKED:`. Runs after T01 (the Samarkand Turquoise theme), on top of its release.

## Goal

Fix the defects that the 2026-11-21 dev review found in the fe sdk and in the Ocharo Events app, so the whole Events app
works on a 390 px phone and at 1440 px desktop. The developer's priority (2026-11-21): "get all events app fixed,
improved… fix if any desktop / mobile versions have any issues". The Events lane fixed the kit's rows in
`@wow-two-beta/fe-events` 0.0.20; this spec re-pins to it and changes no kit code, since `wow-two-sdk-beta.events` belongs to that lane.

## Inputs

Paths are relative to the WoW2 root `~/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws`.

- Review: `workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/workbench/ocharo-platform/engineering/planning/version-track/v0.3/events-review/events-review.md`. It has one row per defect, `#1`–`#32`, with screenshots beside it; read the rows named below and their screenshots
- fe sdk: `workbench/wow-two-sdk-beta/wow-two-sdk-beta.fe/engineering/codebase/wow-two-sdk-beta-fe/src/`. The calendar is `presentation/display/eventCalendarViewer/`; also `presentation/forms/toggleGroup/` and the `BottomNavMenu` component
- Ocharo Events app: `…/ocharo-platform/engineering/codebase/ocharo-events.frontend-services/apps/web/src/` -- `presentation/events/pages/CalendarPage.vue`, `presentation/frame/PhoneNav.vue`, `presentation/events/SourcesFreshness.vue`, `presentation/events/pages/{EventsPage,RemindersPage,NotFoundPage}.vue` (find exact paths with `find`)

## Fixes and decisions

"Phone" means below the `sm` breakpoint. Every interactive control on a phone is at least 40 px high unless a row says otherwise.

| Review row | Fix (decided) | Where |
|---|---|---|
| #1 view switcher clipped (high) | Below `sm` the toolbar is two rows. Row 1: Previous, Today, Next (40 px each) and the title. Row 2: the view switcher, full width, equal-width segments, 40 px high, all five views visible. Never `overflow-hidden` on the switcher | fe sdk calendar |
| #2 title wraps | One line, never wrapped; short form on a phone: day `Sat, Nov 21`, week `Nov 15 – 21`, month `November 2026`, year `2026`, agenda `From Nov 21`; truncate with an ellipsis if it still overflows | fe sdk calendar |
| #3 page scrolls sideways | No horizontal page scroll at 390 in any view: `document.documentElement.scrollWidth <= innerWidth`. Find the overflowing element; fix it at its source | fe sdk calendar, else `AppLayout.vue` |
| #4 month chips cut | Below `sm` a month cell shows up to 3 coloured dots and `+N`. Tapping a day selects it, and that day's events list under the grid as agenda rows. Spanning bars become thin bars with no text | fe sdk calendar |
| #5 scope pills cut | `ToggleGroup` never clips its items: they wrap to a new line when the row is too narrow | fe sdk `ToggleGroup` |
| #6 small tap targets | Toolbar controls 40 px on a phone; day and week event chips at least 28 px | fe sdk calendar |
| #7 year view day buttons | Below `sm` the year view shows mini months in 2 columns. Tapping a month opens that month's view; day cells are not buttons on a phone. Desktop keeps its day buttons | fe sdk calendar |
| #8 week shows 3 of 7 columns | Below `sm` the week view renders as a list of the 7 days, each with its events, like the agenda; no time grid, no inner horizontal scroll | fe sdk calendar |
| #9 all-day chips spill | The all-day strip grows to fit up to 3 rows, then `+N more`; the hour grid starts below it, and the now-line stays inside the hour grid | fe sdk calendar |
| #10 zero-length slivers | A timed event whose end equals its start draws at least 30 minutes tall and shows only its start time | fe sdk calendar |
| #11 agenda order | The agenda lists events that end on or after its start date, by start. Ones already running come first, marked `Ongoing`. A zero-length time shows only its start | fe sdk calendar (`AgendaView`) |
| #17 bottom label wraps | Phone nav label `Telegram`; the full name stays in the desktop sidebar. `BottomNavMenu` keeps every label on one line, truncated | `PhoneNav.vue`, fe sdk `BottomNavMenu` |
| #18 freshness unreachable on phone | Below `md`, show the freshness text inline as a muted line under the page title, not as an icon with a tooltip | `SourcesFreshness.vue`, `EventsPage.vue` |
| #19 back link small | `← All events` is a 40 px-high button | `EventsPage.vue` |
| #24 small text contrast | Small primary-coloured text reaches 4.5:1 on its background in both themes under T01's theme; check after T01 and fix the token or the text size if not | fe sdk theme or the page |
| #25 Reminders empty state | Keep the page title like other pages; put the empty state in a card under it, aligned with the title | `RemindersPage.vue` |
| #32 serif not-found title | Use the same `page-title` style as every other page | `NotFoundPage.vue` |
| #28 app prose | Rewrite the Recipients prose (~`TelegramDeliveryPage.vue:43`) in plain words, with no raw `role:member` or `not_linked` tokens. "Recipients default to every member of the organization; a member who has not linked Telegram shows as not linked in the run history." Keep `role:member` only where the text tells users what to type in the Recipients box | `TelegramDeliveryPage.vue` |
| Kit rows #12–#16, #20–#23, #26–#31, `Download calendar` in #19 | Fixed by the Events lane in `@wow-two-beta/fe-events` 0.0.20 (2026-11-21): re-pin the Events frontend to `0.0.20`; change no kit code. The kit's phone facet-bar override for #15 stays until this spec's `ToggleGroup` wrap (#5) ships; name the fe sdk version in `DONE:` so the Events lane can drop it | Events frontend `package.json` |

## Rules

- Read first: the fe sdk repo's `CLAUDE.md`, the WoW2 root `CLAUDE.md` § SDK doctrine, `~/.claude/conventions/git.md`
- Fix in the fe sdk what lives in the fe sdk; never work around an SDK defect in the Ocharo app
- English only; stage explicit paths only; commit subjects follow `~/.claude/conventions/git.md`
- Add browser tests (the fe sdk's vitest `chromium` project) at a 390 px viewport for the calendar:
  - no horizontal overflow in each of the five views;
  - all five view buttons visible and at least 40 px high;
  - the title on one line;
  - the week view rendered as a day list.
  Add a 1440 px test for the all-day strip (#9) and for a zero-length event (#10)

## Steps

1. fe sdk: make the fixes and tests above, then run every gate from the workspace root: `pnpm format:check`, `pnpm lint`, `pnpm typecheck`, `pnpm test` (all projects, browser ones included), `pnpm build`
2. fe sdk version track `engineering/planning/version-track/v0.1/v0.1.md`: one iteration for these fixes
3. Commit, push `main`, wait for CI's release commit, `git pull --ff-only`, and confirm with `npm view @wow-two-beta/fe version`
4. Ocharo: make the app fixes; re-pin `@wow-two-beta/fe` to the new version in every Ocharo Platform frontend that depends on it, as T01 did, and `@wow-two-beta/fe-events` to `0.0.20` in the Events frontend; run each workspace's `build`, `typecheck`, `test`
5. Ocharo track `v0.3/v0.3.md`: one iteration titled "Events app: desktop and phone fixes". Link `events-review/events-review.md` and list each row as fixed here, or fixed in `fe-events` 0.0.20
6. Commit the `events-review/` folder (the review and its PNGs) with the app fixes. Push `ocharo-platform` `main`, which deploys dev, and watch its CI to green

## Decisions (pre-answered)

| Situation | Do |
|---|---|
| A fix needs a change in `@wow-two-beta/fe-events` | Leave it; list it in `DONE:` |
| A row's fix breaks an existing test that asserts the old behaviour | Update that test to the new behaviour this spec decides |
| A gate fails in code this spec did not touch | Stop that step; `BLOCKED:` with the failing test and its output tail |
| A file you must commit holds changes you did not make | Leave that file uncommitted, finish the rest, name it in `DONE:` |
| CI release or npm publish is slow | Keep waiting: CI up to 30 min, npm up to 15 min |

## Done when

- The fe sdk release holds the fixes; every gate passed, quoting each command's last lines; the new 390 px tests are in the run
- The Ocharo frontends pin that version, and the Events frontend pins `@wow-two-beta/fe-events` `0.0.20`; `ocharo-platform` CI is green on the pushed `HEAD`
- The v0.3 iteration names every review row as fixed here or fixed in `fe-events` 0.0.20

## Never

- Edits in `wow-two-sdk-beta.events` or `wow-two-sdk-beta.harvest`; production deploys; worktrees; force pushes
- `git reset --hard`, `checkout --`, `restore`, `stash` on changes you did not make
- Printing a secret, or writing a host address, token or password into a file, commit or report

## Report

End with `DONE:` then at most 10 lines: released version, commit shas per repo, CI run ids, gate result lines, rows
left for the Events lane, anything left uncommitted.
