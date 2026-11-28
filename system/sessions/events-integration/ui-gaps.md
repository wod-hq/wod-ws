# Events and SCFD UI gaps

*Last updated: 2026-11-24*

> Inbox for what the earlier UI passes missed -- the Ocharo Events app, the SCFD console and the fe sdk parts they use.
> Add a row per gap; the lead triages each into a plan or backlog. Items to talk through sit in the Queue at the end.

## How to add a row

- Use the next free `#N` in this file, whatever the area; never reuse a number.
- `Where` names the page and part -- `Feed · filter card`, `Calendar · month view`, `Posts · row menu`.
- `Seen on` names viewport and theme -- `pc`, `tab`, `phone`, `all`, `dark`, `light`, `local replay`, `dev`.
- `Status`: `new` (just added) · `tracked: {where}` (already in a plan or backlog) · `verify` (a check, not a known fault) · `done`.
- `Source` cites the doc line a row comes from, with the keys below.

Source keys, all under the WoW2 root: `OP` = `workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/workbench/ocharo-platform`.

| Key | File |
|---|---|
| `OPB` | `OP/engineering/planning/backlog.md` |
| `V03` | `OP/engineering/planning/version-track/v0.3/v0.3.md` |
| `AFT` | `OP/engineering/planning/version-track/v0.3/events-review/after/after.md` |
| `EB` | `workbench/wow-two-sdk-beta/wow-two-sdk-beta.events/engineering/planning/backlog.md` |
| `HB` | `workbench/wow-two-sdk-beta/wow-two-sdk-beta.harvest/engineering/planning/backlog.md` |
| `HV2` | the harvest `engineering/planning/version-track/v0.2/v0.2.md` |
| `UIA` | `system/sessions/events-integration/events-ui/ocharo-events-ui-analysis.md` |
| `CON` · `LIVE` | `system/sessions/events-integration/scfd-console/` `scfd-console-analysis.md` · `scfd-console-live-edits-handoff.md` |
| `PIPE` | `OP/engineering/research/events-pipeline/events-pipeline.md` |

---

## Events UI (Ocharo Events app)

| # | Where | Gap | Seen on | Status | Source |
|---|---|---|---|---|---|
| 1 | Calendar · month view | Event bars overlap the day numbers | pc | done · Month dates and event lanes separate on desktop | `OPB` |
| 2 | All pages | Phone and tablet layouts are unchecked after the filter card rebuild | tab, phone | verify · phone and tablet Feed, Calendar and event detail sampled · admin settings and the full theme pass remain | developer |
| 3 | All pages | Light theme colours look wrong; dark is approved | light | tracked: `OPB` | `OPB` |
| 4 | Sidebar | Collapsed icons have no tooltips | pc | done · collapsed rail uses the SDK Tooltip for hover and keyboard focus | `OPB` |
| 5 | Pills and cards | No touch alternative to hover (hint cards, hover actions) | phone | tracked: `OPB` · touch actions and Filters labels verified · rich pill hints still need a touch interaction | `OPB` |
| 6 | Filter pills | The 11 custom icons replace the lucide placeholders | all | done · all eight kind and three region SVGs are in the filter maps | `OPB` |
| 7 | Card · favorite | Later stages need an overlay with timestamps (applied, attended) | pc | tracked: `PIPE`; card since reworked, see OQ-1 | `PIPE` |
| 8 | Card · source links | Several sources can stand for one post; how they open is undecided | pc | tracked: after multi-source gathering; see OQ-1 | developer |
| 9 | Feed · actions | "Propose an event" is switched off for now | pc | tracked: `OPB` | `OPB` |
| 10 | Reminders page | Empty placeholder | all | tracked: Notifications scheduler R01–R08 | `PIPE` |
| 11 | Loading screen | Dev still shows the old graphite splash until the next push | dev | verify · local splash checked · deployed splash acceptance remains | `V03` |
| 12 | Feed and Calendar · filter pills | Tune the tooltip open delay and fade, then write them as the W2 convention and the fe sdk `Tooltip` defaults | all | done · 350 ms open and 200 ms fade · SDK DOM tests pass | `OPB:50` |
| 13 | Feed and Calendar · saved filters | Check the saved-filters round trip against the real API; only the contract and the replay server were checked | all | done · 23 real-API saved-filter tests pass locally | `V03:563` |
| 14 | Event detail · gallery | The gallery repeats one photo; the `_l` and `_m` sizes count as two images | pc | done · Afisha size aliases collapse to one photo · regression passes | `AFT:38`, `EB:60` |
| 15 | Event detail · source link | The `afisha` link is 38x20 px; enlarge it to a 44x44 tap target | phone | done · 44 × 44 px source action measured in the phone replay | `AFT:55`, `EB:61` |
| 16 | Event card · tablet and phone | Resume the desktop card audit (types, date tiles, live and deadline states, sources, crowded cards), then adapt the card | tab, phone | verify · phone and tablet card actions and source links measured · full state audit remains | `V03:223` |
| 17 | Event detail · tracking card | Redesign the tracking card; the detail shows none and `trackable` stays off | all | tracked: waits for `PIPE` | `PRES` in `apps/web` `presentation.md` |
| 18 | Event detail · Posts section | Build event page v2: each source post's title, language, role and "open at source", plus the tracking side panel from `lg` | all | tracked: T04, held | `UIA:402` |
| 19 | Feed card and detail · next edition | Show SCFD's predicted next edition instead of "estimated from earlier editions" | all | tracked: `OPB` OE10, held | `OPB:39` |
| 20 | Events review console · frame | Move the console onto `AppFrame` and the SDK session reader | pc | done · shared frame and SDK session decoding · local build and 22 tests passed · dev sign-in pending | `EB:53` |
| 21 | Events app · gates | `pnpm lint` fails on a built file under `apps/web/.local/`; `pnpm format:check` fails on about 10 files (`CalendarFilters.ts`, `Events.ts`, `EventsPage.vue`, `EventFilterCard.vue`, several tests) | all | done · local lint and formatting gates pass | build check 2026-11-24 |

## fe sdk parts the apps use

| # | Where | Gap | Seen on | Status | Source |
|---|---|---|---|---|---|
| 22 | `EventCalendarViewer` · views | Add a `views` prop and check what the year view still lacks; release and re-pin | all | verify · local views prop works · SDK publication and package re-pin pending | `V03:221`, `V03:298` |
| 23 | Adaptive list · cursor loader | Lift the console's adaptive list, and the cursor loader with scroll prefetch, into the fe sdk | all | done · SDK windowing and adaptive prefetch drive the SCFD Posts list · continuation tests pass | `HB:14` |
| 24 | Photo gallery | Extract the preview grid and overflow tile beside the shared lightbox | all | done · shared SDK preview grid, overflow overlay and lightbox tests pass | `HB:19` |
| 25 | `AccountMenu` | Add a name prop; the trigger shows initials only | all | done · desktop SCFD demo shows the account name next to its avatar | `HB:41` |

## SCFD UI (the SCFD console, harvest repo `harvest.frontend-services`)

| # | Where | Gap | Seen on | Status | Source |
|---|---|---|---|---|---|
| 26 | Pipeline overview · Instagram stage cards | Expose the Capture operation and cadence in the generic stage cards; Discover and Harvest cards cannot harvest Instagram | all | tracked: `HB` · Instagram overview has working Capture controls · generic stage API still omits Capture | `HB:12` |
| 27 | Activity tab | Page past the latest 50 runs per pipeline | all | done · continuation tested through 51 runs in the console and through the real API | `HB:21` |
| 28 | Sources · browsing state | Keep search, filters, collapse and scroll in the URL so a link or reload keeps them | all | done · demo query, collapsed groups and scroll position go in the URL · reload verified | `HB:22` |
| 29 | Sources · group tiles | Replace the provisional shared Group glyph with a custom one | all | done · custom linked-cards glyph verified in the demo Sources group | `HB:23` |
| 30 | Cards and processed post page · place | Flag a place no map search resolves and queue it for the custom locations list (waits for Locations) | all | tracked: `HB` | `HB:25` |
| 31 | Processed post page · extraction rows | Show evidence quotes for name, place, format, access and status; the answer stores none | all | done · the reader serves checked summary quotes from new extraction answers · existing records still read | `HB:26` |
| 32 | Processed post page and cards | Check the 2026-11-20 card round in light theme and on the dev host, and the cards at phone width | phone, light, dev | verify · demo phone checks done · dev and light-theme acceptance remain | `HB:27` |
| 33 | Sources area · acceptance | Finish the responsive, theme and real-data pass against the updated backend; the browser session timed out | all | verify · local demo responsive checks and PostgreSQL source reads pass · complete real-data pass still open | `LIVE:13`, `CON:508` |
| 34 | Available page · lead line | Show one lead line; the route description and the panel's own line say the same | all | done · demo Available page shows one lead line | `HB:28` |
| 35 | Console · fe 0.0.51 lifts | Use `MediaCard`, `Button` `isUnavailable`, `MetaInlineItem`, `Grid` `minColumnWidth` and `Badge` `isShrinkable`; pinned with 0 uses | all | done · SCFD Posts uses the five shared primitives · full frontend suites pass | `HB:20` |
| 36 | Posts card and post page · place line | Show `venue · city` on the card footer, Rows and post page; the post modal's Place lacks the city | all | done · stated venue and city verified in PostgreSQL and console fixtures | `HB:81`, `LIVE:133` |
| 37 | Posts · event timing filter and sort | Offer Upcoming, Ongoing, Finished and an event-date sort for every event source; only Afisha has them | all | done · timing facets and both sort orders verified across pages on a non-Afisha source | `HB:82`, `LIVE:131` |
| 38 | Console · client view | Build the client's sign-in view with Sources and Following (the selector editor), Home's questions and the Subscribers page | all | tracked: `HB` S31 | `HB:40`, `HB:83` |
| 39 | Source Settings · restricted source | Add an operator grant for a restricted source; no console, API or host verb grants one | all | tracked: `HB` S32 | `HB:84`, `CON:190` |
| 40 | Post modal · capture and branch icon | Add a route that shows a stored capture, and a `branch` source family for the branch icon | all | tracked: `HB` | `HB:42` |
| 41 | Console · AI evals and AI stats | Build the pages for eval sets, runs, reports and AI stats (separate SCFD orchestrator) | all | tracked: `HB` | `HB:119` |
| 42 | Sources · source-image refresh | Add the operator action that rechecks stored posts' media for selected or all sources, with checked, updated and failed counts | all | tracked: `HB` | `HB:16` |
| 43 | Source Posts · listing filters | Extend the OLX room-count filter with rent or sale, property type, district and price | all | tracked: `HB` | `HB:17` |
| 44 | Posts card · long date range | A range over a year (`5 Mar 2026 – 10 Jun 2027`) clips to an ellipsis; let the date chip take the whole line | all | done · the full two-year date wraps in the extraction summary regression | `LIVE:136` |
| 45 | Source status · paused behind a queued run | Verify it reads "Needs attention", not "Running"; the case never occurred on dev | dev | verify · a queued run behind a paused host reads Needs attention in PostgreSQL tests · dev case pending | `HV2:658` |
| 46 | Processed tab · filter row and cards | Verify on dev the `{n} of {total}` pill, the card without a stats footer, the blur above the first row and the body click opening the post page | dev | verify · local processed filters, card and navigation checks pass · dev pass remains | `HV2:662`, `HV2:685`, `HV2:689` |
| 47 | Processed post page · phone | Verify on dev the page without an Extraction section, the stacked sections at phone width and the map icons not opening the card | phone, dev | verify · local phone detail and gallery checked · dev pass remains | `HV2:692`, `HV2:695` |
| 63 | Posts card · event | The card shows no event date (only posted and harvested ages); the date logic feeds Rows alone | pc, dark, demo | new | developer chat, 2026-11-24 |
| 64 | Posts card · event title | The second title line runs under the age pills and is cut off; cause untraced | pc, dark, demo | new | developer chat, 2026-11-24 |
| 65 | Processed card · listing | The panel prints the event `role` (`announcement`) and the older build also `evergreen`; neither fits a listing | pc, dark | new | developer chat, 2026-11-24 |

---

## Events UI -- audit of the replay build, 2026-11-24

Measured and seen on the local replay build at pc 1440x900, tab 768x1024 and phone 375x812, dark first. Screenshots:
`/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/f68bf78a-f38f-4d54-8f40-79080a4b967c/scratchpad/audit/`;
the full 34-finding table sits beside it in `ui-gaps-audit.md`. Clear defects are rows here; taste questions are in the Queue.
No console errors or warnings and no horizontal overflow on any page at any viewport.

| # | Where | Gap | Seen on | Status | Source |
|---|---|---|---|---|---|
| 48 | Calendar · Month | Event bars (6 px strips, no visible text) sit over the top half of every day number, so the dates are unreadable; 99 overlaps measured | phone, dark and light | done · no overlap in the 390 px replay · Calendar browser tests pass | audit #1 `cal-phone-dark-month.jpg` |
| 49 | Calendar · Month | The "+1 more" label is a plain span (13 px high, no pointer, no click), so the hidden event cannot be reached in Month | pc, tab | done · the overflow opens the full day list · exercised with five events | audit #2 |
| 50 | Calendar · Agenda | An ongoing multi-day event shows the start day's time range on today's row instead of its real span | pc, phone | done · Agenda shows the full calendar date span in the replay | audit #6 |
| 51 | Calendar · view switcher | The "Agenda" segment is cut to "Agen..." in a 59x40 button | phone | done · all view labels fit at 320 px | audit #8 |
| 52 | Feed · card top-end zone | Share and Favorites buttons are 28x28 px on all 48 cards, under the 40 px minimum | tab, phone | done · 44 × 44 px controls measured on phone and tablet | audit #11 |
| 53 | Feed · card top-end zone | The 44x44 tap area behind each 28 px button is offset (reaches about 17 px left and 15 px down, 0 px up and right), so a tap just above or right of the star opens the event | tab | done · 44 px button is the target, with no offset pseudo-element | audit #12 |
| 54 | Feed and Calendar · filter card | Region pills, sort buttons, the clear (x) button and the Additional filters chevron are 32x32 px | tab, phone | done · 40 px tablet Region, clear and Filters buttons measured · compact Feed sort uses the same target | audit #13 |
| 55 | Menus and dropdowns | Kind options are 297x32, account menu rows 288x32 and the apps sheet's Public sites chips 36 px high | tab, phone | done · 40 px Kind options, account rows and public-site links verified | audit #14 |
| 56 | Card links and event page | Card source links are 53x28 (tab) and 40 px (phone), Download calendar is 126x32, the event page source link is 141x20 (tab) and 38x20 (phone) | tab, phone | done · source and calendar-download targets measured at 44 px | audit #15 |
| 57 | Calendar · Month | Event bars are 19 px high and the day-number buttons 15-22 x 16 px | tab | done · 40 px dates and event bars measured at 768 px | audit #16 |
| 58 | Titles, sidebar header, apps menu, calendar | Truncated text has no `title`: 7 card titles, the org name in the sidebar trigger, 3 apps menu descriptions, calendar bars and agenda rows | all | done · full labels are exposed in titles on the listed surfaces | audit #21 |
| 59 | Event page · header | The app bar `h1` and the tab title read "Feed" instead of the event's name | all | done · replay heading and browser tab show the event name | audit #23 |
| 60 | Event page · gallery | The 3 gallery images have empty `alt` | phone | done · named gallery images confirmed in the replay | audit #25 |
| 61 | Feed · Additional filters tooltip | The tooltip opens over neighbouring controls: the region pills on tab, the Kind label on phone | tab, phone | done · phone and tablet show a Filters label and suppress the overlapping tooltip | audit #29 |
| 62 | Calendar · region pills | A pill's `aria-label` reads "Central Asia, 1 events" (plural after 1) | tab | done · one event uses the singular · Calendar and filter tests pass | audit #34 |

Not yet audited: tablet Year, Day, Agenda and Reminders; light theme on everything but the Feed top and Calendar Month;
hover and focus on the filter pills and calendar controls; the sort group's re-ordering; Share filters and Download
calendar clicks; the "past, not closed" strip (absent from the replay data); a real touch device.

---

## Queue -- to discuss

Open questions, not yet decisions. The event pipeline's own six decisions live in `PIPE`.

| # | Question | Source |
|---|---|---|
| OQ-1 | The 2026-11-23 rework shows a Favorites star, a disabled share action and source pills in the card's detail, replacing the bookmark and source-link pair decided on 2026-11-22; which design stands? Rows #7 and #8 depend on it | tree, 2026-11-23 |
| OQ-2 | The Events app's `node_modules` point at local SDK builds under `.local/frontend-sdk` (version 0.0.0) while `package.json` pins fe-events 0.0.25; keep that workflow, and how do CI and dev get the published packages | tree, 2026-11-24 |
| OQ-3 | The pill one-liners and icon ideas are drafts; edit them before they go to the icon generator | `events-filters.md` Open |
| OQ-4 | Keep the 24 px calendar toolbar and view buttons on desktop (the dev read-back rates it info) | `AFT:57` |
| OQ-5 | One card per edition (the orchestrator's pick) or one per source post | `UIA:277` |
| OQ-6 | What the "New" marker means (new since last visit, or default stage) | `UIA:306`, `OPB:37` |
| OQ-7 | How a stalled pull or failing source shows now the "Sources updated" label is gone | `V03:507` |
| OQ-8 | One fresh dev load sat on the splash about 10 s and showed "app list could not be loaded"; investigate or keep watching | `AFT:59` |
| OQ-9 | The pursuing stage's text contrast on dark is estimated near 3.5:1; measure it | `V03:282` |
| OQ-10 | Assignee and the "Mine" chip, given tracking moves to an Ocharo-owned store | `OPB:40`, `PIPE` decision 6 |
| OQ-11 | Review the SCFD Posts card composition and its date layout | `HB:13` |
| OQ-12 | Pipelines in the sidebar or in the operator menu (console decision #42) | `HB:24` |
| OQ-13 | Undated events sort above the upcoming block (the stated lean) | `LIVE:143` |
| OQ-14 | The developer's review of the built Sources area | `HV1` track |
| OQ-15 | Move native date and time pickers to our own popover too; the html forms convention allows the native ones today | dropdown convention, 2026-11-22 |
| OQ-16 | The filter card now differs from the 2026-11-22 design: icon-only pills at pc and a Kind dropdown at tab and phone, an inline "Additional filters" row instead of the Filters popover, sort as a 3-button group, Share filters and Download buttons; confirm this is the intended card | audit |
| OQ-17 | Week view on tablet is wider than the viewport (840 px in 588 px): Friday and Saturday clip with no scroll cue. Resolved locally with the compact week list when the panel cannot fit the grid | audit #3 |
| OQ-18 | Week and Day: a multi-day timed event renders as a 1152 px slab in every day column that hides the hour grid, its label sits off-screen, the grid never scrolls to now; all-day events become per-day chips instead of one bar | audit #4 |
| OQ-19 | Agenda lists only 4 events (feed has 48) and does not say where its window ends | audit #5 |
| OQ-20 | The "n out of m" match pill has a different denominator per view (Feed 48, Month 10, Year 15, Agenda 4) | audit #7 |
| OQ-21 | The filter card takes about 292 px of the phone's first screen and scrolls away; make it collapse or stick | audit #9 |
| OQ-22 | Share filters and Download calendar icons wrap onto their own row at tab and phone, leaving a near-empty row | audit #10 |
| OQ-23 | Share is disabled on every card with no tooltip saying why; Favorites has no tooltip | audit #17 |
| OQ-24 | The zero-result state is one line with no reset button, and the City facet disappears at pc | audit #18 |
| OQ-25 | Reminders page: placeholder text sits high in a card, no heading in the body (row #10) | audit #22 |
| OQ-26 | Event page has no favorite or share control, shows a raw domain link and harvest timestamps ("First seen", "Last seen"), and leaves the lower two thirds empty at pc and tab | audit #24 |
| OQ-27 | An event's venue and address show in Russian inside the English-only UI; authored content or translate | audit #26 |
| OQ-28 | Tablet navigation drawer covers the whole header, shows no app switcher or org name, and has no visible close control | audit #27 |
| OQ-29 | The org name shows only in the pc sidebar header; tab and phone have no org name and no organization choice | audit #28 |
| OQ-30 | Light theme: card text zones are a heavy dark gradient on pale tiles, and phone Month strips are pale blue on cream (row #3) | audit #30 |
| OQ-31 | On tab and phone the loading wordmark overlay stayed with the finished page legible behind it (mid-fade on a hard navigate) | audit #31 |
| OQ-32 | "Past" lists "≈ Nov 2026 (expected)" on 24 Nov although the month is not over | audit #32 |
| OQ-33 | Year view month headers carry a small number (2, 5, 9, 4) with no label | audit #33 |
