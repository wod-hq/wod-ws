# CodeMie queue — events UI lane

*Last updated: 2026-11-20*

The events UI lane's remaining build work runs on the developer's CodeMie credit (~$150) instead of Claude tokens
(developer, 2026-11-20). The lane chat (Opus) writes the specs; a Haiku driver session runs each spec through
`codemie-claude` headless, answers the run's questions from the spec, runs the checks, and keeps the ledger. The lane
chat ignores progress updates and hears only questions the specs cannot answer, and the queue's end.

## Queue

| # | Spec | Status |
|---|---|---|
| T01 | [Ocharo theme: Samarkand Turquoise](t01-ocharo-turquoise-theme.md) | done (fe 0.0.59) |
| T03 | [Events app: desktop and phone fixes](t03-events-desktop-phone-fixes.md) | done (fe 0.0.60) |
| T07 | [T03 follow-up: the rows that failed the dev read-back](t07-t03-follow-up.md) | done (fe 0.0.61) |
| T02 | [English-only interface in Marketing and Studio](t02-english-ui-marketing-studio.md) | held: improvements parked until next week (developer, 2026-11-21) |
| T04 | [Events: source posts on an event and the event page v2](t04-events-source-posts.md) (owner `local_c7cc71e5-c3ba-496c-98ca-6d0f00404e66`) | held: improvements parked until next week (developer, 2026-11-21) |
| T05 | [Events: the calendar's filter contract](t05-events-calendar-filter-contract.md) (owner `local_c7cc71e5-c3ba-496c-98ca-6d0f00404e66`) | superseded by T11 |
| T08 | [Events: one date tile layout](t08-event-date-tile.md) (owner `local_c7cc71e5-c3ba-496c-98ca-6d0f00404e66`; requested by the developer, 2026-11-21) | done (fe-events 0.0.21) |
| T11 | [Events: shared filter state for the feed and calendar cards](t11-events-filter-state.md) (owner `local_c7cc71e5-c3ba-496c-98ca-6d0f00404e66`; requested by the developer, 2026-11-22) | done in the sources lane (fe-events 0.0.22, `c19da6f`); the CodeMie route ended 2026-11-22 |
| T09 | [Calendar page: no page heading, one strip for the region and view toggles](t09-calendar-one-strip.md) (requested by the developer, 2026-11-21) | held: the developer took these over |
| T10 | [Events: the Feed page drops its heading](t10-feed-page-heading.md) (developer decision, 2026-11-21) | held: the developer took these over |
| T06 | [Samarkand Turquoise everywhere: loading pages and every Ocharo Platform app](t06-ocharo-theme-everywhere.md) | held: the developer took these over |

- Run the tickets in this table's order, one run at a time: T03 builds on T01's release
- Only the total is capped, never a task: stop the queue when the CodeMie dashboard would show less than $5 available (about $145 spent of the $150 limit). The developer is glad to spend the whole credit (2026-11-21: "even if we blow all the available credit of codemie - it's just great for me")
- Other lanes add tickets too (developer, 2026-11-21): a lane chat writes `tNN-<slug>.md` beside these specs, in the same shape (Goal, Inputs, Rules, Steps, Decisions, Done when, Never, Report). It appends a queue row with its owner's `local_…` session id, adds a check block under Checks, and tells the driver. The driver escalates a ticket's questions to its owner; tickets without an owner escalate to the session that started the driver
- Not in the queue, waiting on the developer: the Reminders page content, the filters rework, the stored-copy image read-back (needs the Files keys)

## Runbook (driver)

Run every command from the WoW2 root, so its hooks (git flags) apply to the CodeMie run.

```bash
cd ~/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws
R="$HOME/Library/Application Support/Claude/side-session-notes/local_4597465c-ca6d-445b-b4f1-77546f8511b4/codemie"
mkdir -p "$R"
```

Start a ticket (Bash with `run_in_background: true`; `t01` and `run1` change per ticket and run):

```bash
codemie-claude -p "Read and implement the spec at system/sessions/events-integration/events-ui/codemie/t01-ocharo-turquoise-theme.md. You run headless: nobody answers mid-run. End your final reply with a line that starts DONE:, QUESTION: or BLOCKED:, as the spec says." --output-format json --permission-mode acceptEdits --allowedTools "Read,Edit,Write,Glob,Grep,Bash,WebFetch,TodoWrite" --disallowedTools "Bash(git push --force:*),Bash(git push -f:*),Bash(git reset --hard:*),Bash(git stash:*),Bash(git checkout --:*),Bash(git restore:*),Bash(gh auth:*),Bash(rm -rf:*)" --reasoning-effort high > "$R/t01-run1.json" 2> "$R/t01-run1.err"
```

Continue a run (same flags, the run's `session_id`, the next run number):

```bash
codemie-claude -p "<reply>" --resume <session_id> --output-format json --permission-mode acceptEdits --allowedTools "Read,Edit,Write,Glob,Grep,Bash,WebFetch,TodoWrite" --disallowedTools "Bash(git push --force:*),Bash(git push -f:*),Bash(git reset --hard:*),Bash(git stash:*),Bash(git checkout --:*),Bash(git restore:*),Bash(gh auth:*),Bash(rm -rf:*)" --reasoning-effort high > "$R/t01-run2.json" 2> "$R/t01-run2.err"
```

Read a finished run:

```bash
jq -c '{subtype,is_error,session_id,cost:.total_cost_usd,turns:.num_turns,denials:[.permission_denials[]? | (.tool_input.command // .tool_name)]}' "$R/t01-run1.json"; jq -r '.result' "$R/t01-run1.json" | tail -15; tail -5 "$R/t01-run1.err"
```

Append one row per run to `$R/ledger.md`: `| ticket | run | session_id | cost | outcome |`.

## Decision table (driver)

| The run ended with | Driver does |
|---|---|
| `DONE:` | Run the ticket's checks below; all pass -> ledger `done`, next ticket; a check fails -> continue the run with "Check failed: <command and output tail>. Fix it, then end with DONE:" (2 rounds, then escalate) |
| `QUESTION:` covered by the spec's Decisions table or Rules | Continue the run with that answer, quoting the spec line |
| `QUESTION:` the spec does not cover | Escalate |
| `BLOCKED:` | Escalate |
| No marker (progress, stopped early, turn limit) | Continue with "Continue the spec from where you stopped; end with DONE:, QUESTION: or BLOCKED:" (5 times per ticket, then escalate) |
| A permission denial on a `Never` item | Continue with "Not allowed by the spec's Never list; skip it and continue" |
| Any other permission denial | Escalate, quoting the denied command |
| Empty `.json` and the `.err` shows only `SessionEnd hook … cancelled` (seen on T01, 2026-11-21: the run had finished its work) | Run the ticket's checks; all pass -> ledger `done`, cost from the run's lane chat or `?`; a check fails -> escalate |
| `is_error` true, an auth or SSO error, an unknown option | Escalate with the `.err` tail; never retry with a changed command |

- Escalate: one `SendMessage` to the session that started you (its id is in your system prompt) -- the ticket, the run's last 10 lines, the question; then end your turn and wait
- Never message the lane chat for progress: it ignores updates (developer, 2026-11-20)
- Never edit the repos, commit or push yourself; the CodeMie run does the work

## Checks

```bash
W=~/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws
FE=$W/workbench/wow-two-sdk-beta/wow-two-sdk-beta.fe
O=$W/workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/workbench
```

T01 -- pass when the npm version equals the one `DONE:` names, the grep counts 1 or more, neither status line shows
`ahead`, every pin equals the released version, and the newest run on `HEAD`'s sha concluded `success`:

```bash
npm view @wow-two-beta/fe version
grep -c '#0e6a86' $FE/engineering/codebase/wow-two-sdk-beta-fe/src/foundation/themes/constants/Authored.ts
git -C $FE status -sb | head -1; git -C $O/ocharo-platform status -sb | head -1
find $O/ocharo-platform/engineering/codebase -name package.json -not -path '*/node_modules/*' -exec grep -H '"@wow-two-beta/fe":' {} +
cd $O/ocharo-platform && git rev-parse HEAD && GH_TOKEN="$(gh auth token -u sulton-max)" gh run list -L 3 --json name,status,conclusion,headSha
```

T03 -- pass when the npm version is newer than T01's and equals the one `DONE:` names, the grep finds at least one
390 px test, neither status line shows `ahead`, every pin equals the new version, the newest run on `HEAD`'s sha
concluded `success`, the Events frontend pins `@wow-two-beta/fe-events` `0.0.20`, and the v0.3 track names the iteration:

```bash
npm view @wow-two-beta/fe version
grep -rln "390" $FE/engineering/codebase/wow-two-sdk-beta-fe/tests --include='*EventCalendarViewer*.browser.test.ts'
git -C $FE status -sb | head -1; git -C $O/ocharo-platform status -sb | head -1
find $O/ocharo-platform/engineering/codebase -name package.json -not -path '*/node_modules/*' -exec grep -H -E '"@wow-two-beta/fe(-events)?":' {} +
grep -c "Events app: desktop and phone fixes" $O/ocharo-platform/engineering/planning/version-track/v0.3/v0.3.md
cd $O/ocharo-platform && git rev-parse HEAD && GH_TOKEN="$(gh auth token -u sulton-max)" gh run list -L 3 --json name,status,conclusion,headSha
```

T10 -- pass when the grep counts 0, the status line shows no `ahead`, and the newest run on `HEAD`'s sha concluded `success`:

```bash
grep -c 'class="page-title' $O/ocharo-platform/engineering/codebase/ocharo-events.frontend-services/apps/web/src/presentation/events/pages/EventsPage.vue
git -C $O/ocharo-platform status -sb | head -1
cd $O/ocharo-platform && git rev-parse HEAD && GH_TOKEN="$(gh auth token -u sulton-max)" gh run list -L 3 --json name,status,conclusion,headSha
```

T09 -- pass when the npm version is newer than `0.0.61` and equals the one `DONE:` names, the slot grep counts 1 or
more, the page grep counts 0, the status lines show no `ahead`, every pin equals the new version, and the newest run on
`HEAD`'s sha concluded `success`:

```bash
npm view @wow-two-beta/fe version
grep -c "toolbar-extra" $FE/engineering/codebase/wow-two-sdk-beta-fe/src/presentation/display/eventCalendarViewer/EventCalendarViewer.vue
grep -c 'class="page-title' $O/ocharo-platform/engineering/codebase/ocharo-events.frontend-services/apps/web/src/presentation/events/pages/CalendarPage.vue
git -C $FE status -sb | head -1; git -C $O/ocharo-platform status -sb | head -1
find $O/ocharo-platform/engineering/codebase -name package.json -not -path '*/node_modules/*' -exec grep -H '"@wow-two-beta/fe":' {} +
cd $O/ocharo-platform && git rev-parse HEAD && GH_TOKEN="$(gh auth token -u sulton-max)" gh run list -L 3 --json name,status,conclusion,headSha
```

T08 -- pass when the npm version is newer than `0.0.20` and equals the one `DONE:` names, the grep counts 0, the status
lines show no `ahead`, the Events frontend pins that version, and the newest runs on `HEAD`'s sha concluded `success`:

```bash
E=$W/workbench/wow-two-sdk-beta/wow-two-sdk-beta.events
npm view @wow-two-beta/fe-events version
grep -c "tile ? 20 : 44" $E/engineering/codebase/events.frontend-services/packages/fe-events/src/kit/presentation/EventMediaCard.vue
git -C $E status -sb | head -1; git -C $O/ocharo-platform status -sb | head -1
grep -H '"@wow-two-beta/fe-events":' $O/ocharo-platform/engineering/codebase/ocharo-events.frontend-services/apps/web/package.json
cd $O/ocharo-platform && git rev-parse HEAD && GH_TOKEN="$(gh auth token -u sulton-max)" gh run list -L 3 --json name,status,conclusion,headSha
```

T07 -- pass when the npm version is newer than `0.0.60` and equals the one `DONE:` names, neither status line shows
`ahead`, every pin equals the new version, `after/` is tracked, and the newest run on `HEAD`'s sha concluded `success`:

```bash
npm view @wow-two-beta/fe version
git -C $FE status -sb | head -1; git -C $O/ocharo-platform status -sb | head -1
find $O/ocharo-platform/engineering/codebase -name package.json -not -path '*/node_modules/*' -exec grep -H '"@wow-two-beta/fe":' {} +
git -C $O/ocharo-platform ls-files engineering/planning/version-track/v0.3/events-review/after | wc -l
cd $O/ocharo-platform && git rev-parse HEAD && GH_TOKEN="$(gh auth token -u sulton-max)" gh run list -L 3 --json name,status,conclusion,headSha
```

T06 -- pass when both commands print nothing, the status line shows no `ahead`, and the newest run on `HEAD`'s sha
concluded `success` (the first compares every hex of the eight first-paint files with the theme's own values):

```bash
FEA=$FE/engineering/codebase/wow-two-sdk-beta-fe/src/foundation/themes/constants/Authored.ts
C=$O/ocharo-platform/engineering/codebase
sed -n '/^const ocharoLight/,/^const ocharoAmbient/p' $FEA | grep -oiE '#[0-9a-f]{6}' | tr A-F a-f | sort -u > $R/theme.hex
for a in ocharo-events ocharo-brand ocharo-catalogue brand-workspace; do for f in index.html public/boot-splash.css; do grep -oiE '#[0-9a-f]{6}' $C/$a.frontend-services/apps/web/$f | tr A-F a-f | sort -u | comm -23 - $R/theme.hex | sed "s#^#$a/$f: #"; done; done
grep -rliE '#(8b2459|141416|f5f6fa)' $C/*.frontend-services/apps/web/index.html $C/*.frontend-services/apps/web/public/boot-splash.css
git -C $O/ocharo-platform status -sb | head -1
cd $O/ocharo-platform && git rev-parse HEAD && GH_TOKEN="$(gh auth token -u sulton-max)" gh run list -L 3 --json name,status,conclusion,headSha
```

T02 -- pass when the grep lists nothing beyond the content pickers `DONE:` named, and each repo shows the commit sha
`DONE:` named:

```bash
grep -rln "LanguagePicker" $O/ocharo-marketing/engineering/codebase $O/ocharo-studio --include='*.vue' --include='*.ts' --include='*.tsx' | grep -v node_modules
git -C $O/ocharo-marketing log -3 --format='%h %s'; git -C $O/ocharo-studio log -3 --format='%h %s'
```

T04 -- pass when the npm version is newer than `0.0.20` and equals the one `DONE:` names, the model grep counts 1 or
more, a `NNN-source-posts` migration folder exists, the status line shows no `ahead`, and every run on `HEAD`'s sha
concluded `success`:

```bash
E=$W/workbench/wow-two-sdk-beta/wow-two-sdk-beta.events
npm view @wow-two-beta/fe-events version
grep -c "PostedAt" $E/engineering/codebase/events.backend-services/packages/Abstractions/CatalogEvents/EventSourceModel.cs
ls -d $E/engineering/codebase/events.backend-services/packages/Module/Migrations/*-source-posts
git -C $E status -sb | head -1
cd $E && git rev-parse HEAD && GH_TOKEN="$(gh auth token -u sulton-max)" gh run list -L 4 --json name,status,conclusion,headSha
```

T05 -- pass when the npm version is newer than T04's and equals the one `DONE:` names, the export grep counts 1 or
more, the status line shows no `ahead`, and the newest runs on `HEAD`'s sha concluded `success`:

```bash
E=$W/workbench/wow-two-sdk-beta/wow-two-sdk-beta.events
npm view @wow-two-beta/fe-events version
grep -rc "useEventsFilters" $E/engineering/codebase/events.frontend-services/packages/fe-events/src/kit/index.ts
git -C $E status -sb | head -1
cd $E && git rev-parse HEAD && GH_TOKEN="$(gh auth token -u sulton-max)" gh run list -L 3 --json name,status,conclusion,headSha
```

T11 -- pass when the npm version is newer than `0.0.21` and equals the one `DONE:` names, each export grep counts 1
or more, the status line shows no `ahead`, and the newest runs on `HEAD`'s sha concluded `success`:

```bash
E=$W/workbench/wow-two-sdk-beta/wow-two-sdk-beta.events
npm view @wow-two-beta/fe-events version
for n in useEventsFilters eventsFacetBarLabels feedFacetBarClass; do grep -c "$n" $E/engineering/codebase/events.frontend-services/packages/fe-events/src/kit/index.ts; done
grep -c "'today'" $E/engineering/codebase/events.frontend-services/packages/fe-events/src/kit/facts/EventDatePresets.ts
git -C $E status -sb | head -1
cd $E && git rev-parse HEAD && GH_TOKEN="$(gh auth token -u sulton-max)" gh run list -L 3 --json name,status,conclusion,headSha
```

## Queue end

When every ticket is `done` or escalated, end with at most 5 lines: per ticket the outcome, the commit shas, the
cost; the total spent; the ledger path.
