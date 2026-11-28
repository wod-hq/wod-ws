# T10 — Events: the Feed page drops its heading

*Last updated: 2026-11-21*

Spec for a headless CodeMie run (`codemie-claude`, Sonnet). No human answers mid-run: when this spec does not settle
a choice, stop and end your reply with `QUESTION:`; when finished, end with `DONE:` and the evidence; when a rule
below stops you, end with `BLOCKED:`. Runs after T09 ([t09-calendar-one-strip.md](t09-calendar-one-strip.md)).

## Goal

T09 removed the Calendar page's large heading, since the top bar already names the page. The developer decided on
2026-11-21 that the Feed page drops its heading too, so the Events pages keep one layout. This ticket changes the Feed
page only; Reminders and Telegram delivery keep theirs until the developer says otherwise.

## Inputs

Paths are relative to `~/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/workbench/ocharo-platform/engineering/codebase/ocharo-events.frontend-services/apps/web/src`.

- Page: `presentation/events/pages/EventsPage.vue` -- the template's `<header>` holds `<h1 class="page-title my-0">{{ t('Feed') }}</h1>` and `<SourcesFreshness class="mt-1 md:hidden" data-test="sources-freshness-title" />`
- Freshness: `presentation/events/SourcesFreshness.vue`. From `md` up the sidebar's foot shows it, so the page line is phone only
- Tests: find the Events page tests with `grep -rln "EventsPage\|sources-freshness-title" tests ../tests 2>/dev/null` and any e2e under `apps/web`
- Pattern: T09's `CalendarPage.vue` change (a visible `h1` becomes `<h1 class="sr-only">`)

## Change (decided)

- Replace the visible heading by `<h1 class="sr-only">{{ t('Feed') }}</h1>`: the page keeps a heading for screen readers
- Keep the phone freshness line (`md:hidden`), now the first element of the page: a muted line with no top margin, above the feed's search and filters; from `md` up nothing shows there
- The event detail view (the `← All events` back button and `EventDetail`) is unchanged
- Drop the `<header>` wrapper if only the `sr-only` heading and the freshness line remain in it, and the page's `space-y-6` gap above the feed if it leaves a blank band under the top bar: the feed's toolbar should sit under the bar with the same gap the Calendar strip has after T09

## Rules

- Read first: `ocharo-platform/CLAUDE.md`, `~/.claude/conventions/git.md`
- English only; stage explicit paths only; commit subjects follow `~/.claude/conventions/git.md`

## Steps

1. Edit `EventsPage.vue` as above
2. Update or add a test: the visible heading text `Feed` is gone, an `h1.sr-only` with that text exists, and the freshness line still renders (`md:hidden` class)
3. Run the Events workspace's `build`, `typecheck`, `lint`, `test` from its pnpm root
4. Ocharo track `v0.3/v0.3.md`: one line under the Events app iteration, "Feed: no page heading"
5. Commit and push `ocharo-platform` `main` (this deploys dev); watch CI to green (`GH_TOKEN="$(gh auth token -u sulton-max)" gh run watch …` from the repo folder)

## Decisions (pre-answered)

| Situation | Do |
|---|---|
| A test asserts the visible `Feed` heading | Update it to the `sr-only` heading |
| The page's gap above the feed looks too tight or too loose | Match the Calendar page after T09; never add a new spacing token |
| A gate fails in code this spec did not touch | `BLOCKED:` with the failing test and its output tail |
| A file you must commit holds changes you did not make | Leave it uncommitted, finish the rest, name it in `DONE:` |

## Done when

- The gates passed, quoting each command's last lines; the new test is in the run
- `ocharo-platform` CI is green on the pushed `HEAD`

## Never

- Edits outside `ocharo-platform`; production deploys; worktrees; force pushes
- `git reset --hard`, `checkout --`, `restore`, `stash` on changes you did not make
- Printing a secret, or writing a host address, token or password into a file, commit or report

## Report

End with `DONE:` then at most 6 lines: commit sha, CI run id, gate result lines.
