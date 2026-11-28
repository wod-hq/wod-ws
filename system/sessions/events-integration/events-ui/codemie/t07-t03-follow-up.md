# T07 — T03 follow-up: the rows that failed the dev read-back

*Last updated: 2026-11-21*

Spec for a headless CodeMie run (`codemie-claude`, Sonnet). No human answers mid-run: when this spec does not settle
a choice, stop and end your reply with `QUESTION:`; when finished, end with `DONE:` and the evidence; when a rule
below stops you, end with `BLOCKED:`. It finishes T03 ([t03-events-desktop-phone-fixes.md](t03-events-desktop-phone-fixes.md)),
which shipped in fe `0.0.60` and Ocharo `6b57cf3`.

## Goal

The dev read-back of 2026-11-21 passed 29 of 32 review rows. Fix the fe sdk calendar parts still failing T03's spec,
so the calendar meets it on a 390 px phone.

## Inputs

Paths are relative to the WoW2 root `~/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws`.

- Read-back: `workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/workbench/ocharo-platform/engineering/planning/version-track/v0.3/events-review/after/after.md`, with its screenshots
- fe sdk calendar: `workbench/wow-two-sdk-beta/wow-two-sdk-beta.fe/engineering/codebase/wow-two-sdk-beta-fe/src/presentation/display/eventCalendarViewer/`
- Existing tests to extend: `…/wow-two-sdk-beta-fe/tests/unit/presentation/display/EventCalendarViewerPhone.browser.test.ts`

## Fixes (decided)

| Row | Seen on dev | Fix |
|---|---|---|
| #6 | Phone day view all-day chips are 20 px high | All-day and timed event chips in the day and week views are at least 28 px high on a phone |
| #10 | A zero-length event is 24 px tall; its `10:00 AM` line is cut in half (22 px of room, 34 px of content) | Its box is at least as tall as its content: one line, start time and title. No clipping at any font size the theme sets |
| new | Phone month: day-number buttons are 22×16 px, and the cell body does nothing on tap | The whole day cell is the tap target on a phone (one button, at least 40 px high), and tapping it selects the day as T03 #4 decided |
| new | Phone year view: month buttons are 20 px high | Each mini month is one tap target at least 40 px high on a phone |

## Rules

- Read first: the fe sdk repo's `CLAUDE.md`, the WoW2 root `CLAUDE.md` § SDK doctrine, `~/.claude/conventions/git.md`
- Extend `EventCalendarViewerPhone.browser.test.ts`:
  - a test per row at the 390 px viewport;
  - #10 asserts the box's `scrollHeight` is no greater than its `clientHeight`.
- English only; stage explicit paths only; commit subjects follow `~/.claude/conventions/git.md`

## Steps

1. Make the fixes and tests; run every gate from the fe sdk workspace root: `pnpm format:check`, `pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm build`
2. Add a line under T03's iteration in the fe sdk version track `v0.1/v0.1.md`
3. Commit, push `main`, wait for CI's release commit, `git pull --ff-only`, and confirm with `npm view @wow-two-beta/fe version`
4. Re-pin `@wow-two-beta/fe` to that version in every Ocharo Platform frontend that depends on it; run each workspace's `build`, `typecheck`, `test`
5. In `ocharo-platform`'s `v0.3/v0.3.md` iteration "Events app: desktop and phone fixes", add the read-back result: 29 of 32 rows passed on the first pass, and #6 and #10 are fixed here. #21 (a repeated gallery photo) went to the Events lane
6. Commit `v0.3/events-review/after/` (the read-back and its PNGs) with the re-pin; push `ocharo-platform` `main`, which deploys dev; watch CI to green

## Decisions (pre-answered)

| Situation | Do |
|---|---|
| A fix needs `@wow-two-beta/fe-events` | Leave it; list it in `DONE:` |
| A gate fails in code this spec did not touch | `BLOCKED:` with the failing test and its output tail |
| A file you must commit holds changes you did not make | Leave it uncommitted, finish the rest, name it in `DONE:` |
| CI release or npm publish is slow | Keep waiting: CI up to 30 min, npm up to 15 min |

## Done when

- The new tests pass in the full gate run, quoting its last lines
- The fe release holds the fixes; the Ocharo frontends pin it; `ocharo-platform` CI is green on the pushed `HEAD`
- `events-review/after/` is committed

## Never

- Edits in `wow-two-sdk-beta.events` or `wow-two-sdk-beta.harvest`; production deploys; worktrees; force pushes
- `git reset --hard`, `checkout --`, `restore`, `stash` on changes you did not make
- Printing a secret, or writing a host address, token or password into a file, commit or report

## Report

End with `DONE:` then at most 8 lines: released version, commit shas per repo, CI run ids, gate result lines,
anything left uncommitted.
