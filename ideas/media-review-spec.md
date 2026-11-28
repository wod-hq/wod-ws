# Media Review — Team Selection of a Shoot for Post-Production

*Last updated: 2026-11-27*

> A WoW2 app where a team reviews a shoot's photos and videos and decides what goes to post-production.
> Each reviewer selects or rejects on the phone, marks what's off, and sees agreement with the others.
> Ocharo is the first consumer.

- **Status**: idea, 2026-11-27. A one-time Ocharo prototype is running for the 2026-11-24 Mediazone shoot:
  753 items, two reviewers, and Claude's index loaded as a third reviewer.
- **Next steps** (owner, 2026-11-27): finish the review round, improve the prototype from what it taught,
  then iterate further and extract it as a WoW2 app. Findings so far: § *Round 1 findings*.
- Owner, 2026-11-27: "the idea is really good - we'll build some kind of app in w2 for this that the ocharo will use -
  this is really neat for selecting for post production in big teams".
- Prototype: Ocharo `tasks/shoot-review/` (`shoot-review.md`, `server.py`): stdlib Python, SQLite, one HTML file.
- Working name only.

---

## What the prototype proves

| Feature | How the prototype does it |
|---|---|
| Swipe select/reject | Phone deck in gallery order, opening at the first unmarked item: swipe right selects, left rejects; keys and buttons on desktop |
| Walk back and forth | Swipe up or down moves through the deck in order without marking; a past reject can turn into a select, as one undoable action |
| Fast on a phone | Review copies: 480x854 video capped at 600 kbps, full length (96 clips, 34 MB); a *Loading 37%* badge, the next two items prefetched |
| Always on | launchd agents run the server, the tunnel and `caffeinate`; the ngrok dev domain keeps the links fixed across restarts |
| Reject asks what's off | Draw a red area on the frame, then tap an issue chip (`blurry`, `eyes-closed`, `crop` …), or a whole-photo chip |
| Who, how, when | Every mark stores reviewer, time and channel (swipe, key, button, viewer) |
| Audit log and backups | Append-only `events` table that triggers protect; SQLite backups on start, every 25 writes, on stop |
| Blind review | *Show everyone's marks* is off by default, so a reviewer decides before seeing the others |
| AI as a reviewer | Claude's index decisions seeded as a read-only reviewer; a *Disagreements* filter includes it |
| Export | `review-export.json` per item: each reviewer's decision and regions, `agree` and `humans-agree` flags |
| Gallery by capture | Grouped by capture in time order; filters by kind, stream, look and own marks |

- Also: undo by action group, optimistic saves with retry, `op_id` so a retried write never applies twice.

---

## Round 1 findings

In progress. Counted 2026-11-27 21:03: owner 93 marks (61 select, 32 reject), Maftuna 14 (2 select, 12 reject).

- Reasons beat areas: drawing an area takes too long, so the owner types the reason; 2 of 33 rejects carry one.
- Free-text notes stay: the owner writes detail even where a chip fits ("photographer in front of model", `crew-visible`).
- A missing chip shows in the notes: "very short clip" on 5 clips of 1.1–4.8 s.
- The AI reviewer catches technical faults only: the owner rejected 29 items Claude kept, on pose and expression.
- The owner kept 3 photos Claude rejected as soft (`DSC07906`, `DSC07936`, `DSC07937`).
- Maftuna gave no reason on any of her 12 rejects; why is unknown.
- The two humans agree on 6 of their 14 shared items, so a consensus rule matters early.

---

## Team-scale needs the prototype skips

| Need | Prototype today | WoW2 piece |
|---|---|---|
| Identity | `/max` and `/mft` routes, no sign-in; anyone with the link can review | Identity — sign-in per Ocharo instance |
| Roles | Every human is equal; only Claude is read-only | Identity roles: reviewer, lead (final say), viewer |
| Assignments | Everyone sees every item | Own domain; Notifications to tell a reviewer their batch is ready |
| Many shoots | One hard-coded shoot folder | Own domain; a shoot can link to its Events entry (fit unverified) |
| Hosted media | Media on the owner's laptop behind an ngrok tunnel | Files — storage, uploads, thumbnails and video transforms, delivery |
| Comment threads | One optional note per region | Own domain; Notifications for replies |
| Consensus rules | Agreement flags only; a person decides the final sort | Own domain: rules per shoot (all agree, majority, lead decides) |
| Audit log | SQLite table on one laptop | Audit Log |
| Hand-off to grading | Export JSON written back to the shoot index; grading runs by hand from Ocharo `scripts/photo-grade/` | Files (a selects share) plus Pipelines to start grading |
| AI reviewer | Seeded once from Claude's index | AI Gateway for an AI pass on upload |

---

## Open questions

- Is this an Ocharo feature or a separate WoW2 product other teams (studios, agencies) would pay for?
- Does the final sort follow a rule, or does a lead always decide, with the rule only ranking the queue?
- Does the AI reviewer stay blind to the humans, and do humans see its marks before or after deciding?
- Are the issue chips fixed per product or editable per shoot, and does grading read them as instructions?
- Do originals ever leave the owner's machine, or does the app serve only review-size copies?

---

## Overlap with existing ideas

- [FrameCoach](composition-coach-spec.md) § 2.3 *Shot review*: one photographer's AI critique of a single frame,
  not team selection. A shared issue vocabulary (crop, light, pose) could serve both.
- [AI Photo Director](ai-photo-director-market-analysis.md) and [PoseCoach](pose-coach-spec.md) act during the shoot;
  this app starts after it. No competing idea covers team culling.
