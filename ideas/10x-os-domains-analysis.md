# 10x OS — Domain Analysis

*Last updated: 2026-11-29 01:45 PM*

> One dashboard that runs the developer's day: calendar, tasks, planning, focus, logs, briefing, music, and
> the life areas behind them. It is built on WoW2 and meant to sit beside the Claude chat.
>
> **Status:** analysis, 2026-10-29. The developer chose a single 10x OS over separate apps on 2026-10-29. The
> Almanac calendar ([calendar-spec.md](calendar-spec.md), `app-t-006`) and the morning brief become modules of the OS.
>
> **Deadline:** end of November 2026 (the user, 2026-10-29), tracked as `app-t-006`.
>
> **Next step:** a WoW2 brainstorm to pick the initial services. The [open decisions](#open-decisions) come first.

## Today's system

The 10x OS already runs today as a markdown repository, Google Calendar and Claude chats. Paths are relative to
`~/Projects/10x-ws`.

| Part | Where it lives | Run by |
|---|---|---|
| Rules and conventions | `.claude/rules/`, `system/conventions/` (shared by 4 workspaces) | auto-loaded into every chat |
| Tasks | 4 task lists: 10x `system/planning/planning-board.md` · eis `~/Projects/Company/EPAM/eis/eis-ws/system/planning/planning-board.md` · w2 `wow-two-ws/system/planning/planning-board.md` · mft `workbench/fam/mft-10x-ws/system/planning/planning-board.md` | chats edit the tables |
| Calendar | Google Calendar, primary calendar; titles read `{Activity} - {Tag}`, and the colour sets the category | chat, through the Google Calendar connector |
| Day logs | `context/chronicle/monthly/YYYY-MM/days/log-*.md`, written from the calendar, `planned` → `final` | `parse-day` skill |
| Goals and reviews | `context/chronicle/quarterly/`, monthly review sessions | sessions in `system/sessions/` |
| Morning brief | `system/sessions/morning-brief/` (template plus builder) → `~/.10x/briefs/brief-*.html` | on request only (scheduled task `morning-planning-brief` deleted 2026-11-23) |
| Life areas | `context/domains/{internal,external}/…` knowledge and context files | read on demand |

Pain points from the week of 2026-10-23 to 2026-10-29:

- The calendar gets replanned through chat many times a day. On 2026-10-28 the Google Calendar API returned
  "Resource has been exhausted" during one replan.
- What actually happened is pieced together afterwards from memory, e.g. "had a rest till like 11:45 pm or smth".
  Nothing captures it while it happens.
- The morning brief is built once at 05:20. Every replan after that makes it stale.
- The inbox sweep covers five sources through three routes:
  - the Microsoft 365 connector
  - Claude in Chrome
  - AppleScript reading the open Outlook tab
- The tasks are four tables in three repositories, and only the brief's script ranks them together.
- Google Calendar is unreadable at the browser pane's width; the [Almanac spec](calendar-spec.md#problem) covers this.

## Shared kernel

Every domain uses these. They belong in one place, not copied into each service.

| Concept | Today | Notes |
|---|---|---|
| Vector | 10x · eis · w2 · mft, each with its own task list and repository | the task-ID prefix: `eis:tkt-t-063`, `w2:app-t-001` |
| Category | `car` `eng` `ven` `gro` `fin` `pln` `fam` `hea` `rel` `life` … | the `{abbr}` prefixes in `.claude/rules/file-conventions.md` |
| Calendar tag → category → colour | `Project EBSCO` → `car` → colorId 11; `10x-eng` → `eng` → 3; `Life` → `life` → 8 | `~/.claude/conventions/tools.md` § Calendar, plus `TAGS` in the brief builder |
| Task ID / goal ID | `{abbr}-t-{NNN}` / `{abbr}-{slug}` | `.claude/rules/task-format.md` |
| Day boundary | a day ends at sleep, not at midnight | parse-day skill |
| Timezone | Asia/Tashkent, GMT+5 | — |

## Domains

The core loop is **plan → schedule → focus → log → review**. Signals feed the brief, and the brief opens the day.

### Core: time and execution

| # | Domain | Owns | Source today | First slice |
|---|---|---|---|---|
| 1 | **Calendar** | events and blocks, recurring instances, overlaps, prayers, moved-instance detection | Google Calendar | read sync and day view ([Almanac spec](calendar-spec.md)) |
| 2 | **Tasks** | tasks across the 4 vectors, scoring, status, recurring tasks; completed, archived and backlog | 4 `planning-board.md` tables | unified read model with ranking (the brief's `tasks` command) |
| 3 | **Planning** | daily multi-vector plan, ventures plan, push and re-anchor rules, allocation blocks | session runbooks plus chat | proposed calendar moves; the user approves them in chat |
| 4 | **Focus** *(new)* | a timer bound to a task or calendar block; recording what actually happened | — | start and stop a session on a block; the record feeds Chronicle |
| 5 | **Chronicle** | day logs (`planned` → `final`), hours per category, planned vs actual | `log-*.md` | read the logs, then write a draft from calendar plus Focus |
| 6 | **Goals and reviews** | quarterly goals, monthly review, vision checks | `chronicle/quarterly/`, review sessions | later |

### Signals and insight

| # | Domain | Owns | Source today | First slice |
|---|---|---|---|---|
| 7 | **Signals** | asks waiting on the developer from Gmail, Teams, both Outlooks, PR approvals and on-call; split into attention and resolved | the brief's steps 5–8 | later. Probably a [Harvest](harvest-service-spec.md) consumer |
| 8 | **Brief** | the morning brief and live insights: overlaps, hours, top tasks, yesterday | the static page plus its JSON | a dashboard widget reading the same JSON, refreshed after every replan |

### Life areas

The knowledge stays as markdown. Each area gets a widget only where something recurs or is due.

| # | Domain | Recurring need | Source today |
|---|---|---|---|
| 9 | **Health** | gym sessions, pills and treatments, workout plan | `context/domains/internal/health/`, calendar |
| 10 | **Faith** | prayer times by location, whether each prayer was kept | the `rel` calendar series (missed prayers get deleted) |
| 11 | **People** | call cadence (parents), family tasks, birthdays | `context/domains/external/people/` |
| 12 | **Finance** | month-end budget, reports, bank tasks | `context/domains/external/resources/financial/` |
| 13 | **Home and errands** | upkeep, groceries, one-off chores (the roof) | calendar `Life` blocks |
| 14 | **Knowledge** | search and links across all `{abbr}-knowledge` and `-context` files | `context/` |

### Environment *(new)*

| # | Domain | Owns | Related ideas |
|---|---|---|---|
| 15 | **Music** | own library, playlists, focus and mood queues; plays inside the dashboard | [spotify-mood-queue-project.md](spotify-mood-queue-project.md), [route-vibe-player-spec.md](route-vibe-player-spec.md) |

### Platform: reused WoW2 bricks

| # | Brick | The OS uses it for | State ([platform apps](../docs/platform-apps.md)) |
|---|---|---|---|
| 16 | **Identity** | sign-in to the dashboard (one user; maybe Maftuna later) | #2. The OS can be one of the "two apps sign in" for Identity's ship gate |
| 17 | **Files** | music library, evidence photos, exports | #3. The OS can be one of the "two apps store and serve files" for Files' ship gate |
| 18 | **Notifications** | reminders: pills, prayers, leave-home, focus end | #10. Email and Telegram already in the SDK |
| 19 | **Integrations** | OAuth sync with Google Calendar and Gmail, Microsoft 365, GitHub, Jira | new |
| 20 | **Agent surface** *(new)* | an MCP server the Claude chat connects to: read and write calendar, tasks and logs through the OS, not through raw files and connectors | new; the developer's 2026-10-23 aim of "connect it from here" |
| 21 | **Dashboard shell** | Vue frontend that composes widgets: day, brief, focus, player, tasks, signals; sized for the browser pane beside the chat | fe SDK; the views come from the Almanac spec |

## Suggested first slice

The smallest version that closes the daily loop:

1. **Calendar** read sync, plus the day view from the Almanac spec.
2. **Tasks** read model over the 4 tables, ranked.
3. **Focus** timer that records sessions against blocks. This is the one new source of truth.
4. **Brief** widget fed by the three above, refreshed live.
5. **Agent surface** (MCP), so the chat drives the OS from day one.

Later: Chronicle drafts written from Focus, then Signals, Music on Files, Notifications, and the life-area widgets.

## Open decisions

Brainstorm these first; each one changes what gets built.

1. **System of record**
   - Option A: the markdown in `10x-ws` stays the truth; services index it and write it back.
   - Option B: services own the data; the markdown becomes an export.
2. **Calendar ownership**
   - Option A: Google Calendar stays the source; the OS syncs it.
   - Option B: the OS owns events and pushes them to Google for the phone.
3. **Hosting**
   - Option A: Docker on the laptop, open in the built-in browser (the 2026-10-23 plan).
   - Option B: a VPS through Wheelhouse, so it also works on the phone.
4. **Repository shape**
   - Option A: one personal app repository. It carries a brand, like Home Atlas; see platform apps § Naming.
   - Option B: reusable domain repositories (`wow-two-sdk-beta.{name}`) for calendar, tasks and focus, following the
     SDK doctrine of building the whole vector.
5. **Claude access**
   - Option A: an MCP server on the OS.
   - Option B: keep today's connectors and file edits until the OS owns the data.
6. **Almanac's fate:** fold `calendar-spec.md` and `app-t-006` into the OS as its Calendar module, or keep a
   standalone calendar app.
