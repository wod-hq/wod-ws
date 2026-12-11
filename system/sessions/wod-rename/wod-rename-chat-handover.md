# WoD rename: chat handover

*Last updated: 2026-12-11 06:59 PM*

- `W` = `/Users/max/Projects/10x-ws/workbench/career/engineering/wod/wod-ws` · `G` = `W/workbench/wod-games` · `B` = `W/workbench/wod-sdk-beta`
- `O` = `W/workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws` · `N` = `/Users/max/Library/Application Support/Claude/side-session-notes`
- Git state was read 2026-12-11 evening. Re-check it before any commit.
- Rename churn belongs to no chat below: many repos carry uncommitted `wow-two` -> `wod` text edits (inferred from a sampled diff)
- Engine: 1572 deletions plus untracked `engineering/codebase/wod-games-engine/` are the codebase folder rename, uncommitted
- Git flags read OFF after the workspace move until reset: [rename track](context.md) § Phase 5
- Workspace unpushed: `0df6970`, `96d1eb7`, `a6ac312` (rename), `63a58a0`, `e94c81f` (ORE)
- Registry eval (a ninth chat): [state copy](ian-registry-eval-state-2026-12-11.md)
- Chat titles: new chats use the project codes `wod` (platform) and `wodg` (games), never `w2` / `w2g` -- the titles below are the old chats' (developer, 2026-12-11)

## 1. SCFD: `w2 - scfd v0.4 code health` (946300d6)

- Doing: ran the WoD rename and modelled SCFD publisher, source and category as general contracts
- Stopped: platform enums and `IPlatform` / `IAccount` members built and pushed; chat packed up
- Git: nothing of its own uncommitted in SCFD (28 rename edits, `tools/__pycache__/` never staged); SCFD pushed
- Git: workspace rename commits `a6ac312`, `96d1eb7`, `0df6970` unpushed
- Done note: "saved: `B/wod-sdk-beta.scfd/engineering/architecture/real-world-model/real-world-model.md` § Points (SCFD c18132ac, pushed) and `system/sessions/wod-rename/context.md` (§ Status, § Phase 5 run; workspace commits a6ac312 and 96d1eb7, not pushed); nothing uncommitted from this chat; scratch diagrams only in the session scratchpad"
- Open: should the platforms package ship the 8 named networks in memory, while SCFD declares its websites?
- Next after that: the rest of § Points in order; then SCFD's own WoD rename and re-pin to core `11.0.11-beta`
- Waiting: registry choice blocks Events and AI releases (nuget.org 403) and the first npm publishes
- Waiting: `B/wod-sdk-beta.fe` commit `73b75a95` stays unpushed until the `@wod-beta/fe` npm trusted publisher is confirmed
- Read first: `real-world-model.md` § Points; [rename track](context.md); [L2-core-fe-handover.md](L2-core-fe-handover.md) and [L4-domains-a-handover.md](L4-domains-a-handover.md) (rebuilt from transcripts 2026-12-11; the `N/` copies were deleted)

## 2. Whiteout: `w2g - whiteout restart` (cb4a613f)

- Doing: orchestrated the games platform; relayed the engine rewrite and physics chats
- Stopped: wrote the pack-up state into the co-op sniper context; no servers or watchers of its own
- Git: play `c4d603c` unpushed; play's other 61 modified files are not this chat's
- Done note: "saved: `G/wod-games.play/product/games/co-op-sniper/context.md` (c4d603c, not pushed) · uncommitted: engine `engineering/research/rendering-richness-and-scale.md` (OQ-3 settled, the engine chat's edit)"
- Open: three game UI decisions (radii and material, phones, shell identity); recommended (c), (a), (a)
- Open: ChatGPT batch has 16 play checks without evidence; no decision recorded for Frostline or Solo Arena
- Parked until the engine lands: mission asks in `context.md` § Parked asks
- Lost: the 199-object base clutter list (its scratchpad was cleared)
- Read first: `context.md` § State at pack-up and § Parked asks; `G/wod-games.play/product/analysis/game-ui-gaps.md`

## 3. ORE: `w2 - ore blocker detection` (0c1fd463)

- Doing: reviewing ORE project by project, contracts first; `Ore.Abstractions` is in review
- Stopped: contract-first failure model built, checker passed, awaiting the developer's Rider review
- Git: ORE 62 paths uncommitted (60 modified, 2 new); ORE pushed through `6b9e6b0`
- Git: workspace `e94c81f` unpushed; `system/sessions/ore-review/` is untracked
- Test state: Release build green; one known red JSON read-back test
- Open: once reviewed, commit and push ORE?
- Open: apply the `ide-review.py:94` fix, so Rider keeps each opened file in its own tab?
- Next: JSON read-back decision (leaning: no JSON support on the model); constructor vs `{ get; init; }`
- Next: `RequestFailureType.Unknown` -> `Blocked`; `IHttpResponseEvidenceModel` member names; then `Ore.Http.Abstractions`
- `dotnet` is not on `PATH`: `/usr/local/share/dotnet/dotnet`
- Read first: `W/system/sessions/ore-review/context.md`, `decisions.md`

## 4. Source page UI (2b72c704)

- Done note: "saved: `B/wod-sdk-beta.scfd/engineering/planning/backlog.md` § Parked from the 2026-11-30 audit (cedeb0db, pushed); nothing of this chat's left uncommitted; no agents, servers or watchers running; untracked `tools/__pycache__/` in that repo left as is"
- Git: SCFD pushed; its uncommitted files are rename edits
- Open: the decision rows in that backlog section; each "pick" is a recommendation, not a developer decision
- Urgent: capture partitions (TESTS-QUALITY-04); re-check every row against current code first
- Read first: that backlog section

## 5. Post production (b4a592fe)

- Done note: "saved: `O/workbench/photoshoots/2026-11-24-mediazone/post-production/drafts/reels/top10-songs/top10-songs.md` (## Status, gitignored); this chat's docs and scripts already committed; no agents or servers left running"
- Git: nothing of its own uncommitted or unpushed in `O`
- Open: which Sempero v4 variation (one whole, or sections joined at bar lines)?
- Open: which improved styles to drop or merge (recommended drops: 34, 36, 87, 76, 19)?
- Open: add the reels and silent copies to the AirDrop folders (offered, unanswered)
- Developer to do: delete `pro-DSC07921` from the Telegram group if it was posted
- Next, after the pick: v4 transitions for the other songs
- Read first: `top10-songs.md` § Status

## 6. Engine rewrite (71a09386)

- Done note: "saved: `N/local_aa108803-a78a-4eb5-a7a4-2998bb0235be/heli-state-and-next.md` (2026-12-11 round) · uncommitted: engine `engineering/research/rendering-richness-and-scale.md` (OQ-3 settled)"
- Git: that file is still uncommitted in `G/wod-games.engine`, now mixed with the folder rename; engine has no unpushed commits
- Decided: CC0 textures and HDRI skies may enter as KTX2 if frame time does not grow; each download needs a yes
- Next look order: bake materials into textures (#3), cap terrain samples (#4), baked probe GI (#10)
- Proposed, not started: session card "Engine look pass" (`task_8a3ceb0a`), expires 2026-12-18
- Unverified in a game: `Q` team call, medkit fix, Shift stand-up, bot sorties, helicopter gun, rockets, breakup, bot stamina
- Game servers (web `5182`, room `8416`) were down
- Lost: `heli-state-and-next.md` -- its `N/` folder was deleted after the move, and no transcript holds its writes; the lines above are what remains

## 7. Marketing videos (1445931f)

- Done note: "saved: `O/docs/ai-ads/fourth-shop/fourth-shop.md` (camera-shoot status + next step); uncommitted in ocharo-ws: M `docs/ai-ads/fourth-shop/fourth-shop.md`, ?? `docs/ai-ads/fourth-shop/shoot-plan/`, ?? `docs/ai-ads/fourth-shop/shots/{t1,t2,a1,f1,f2,f3}-*.md`; no agents, servers or watchers running"
- Git: confirmed still uncommitted (1 modified, `shoot-plan/`, 6 shot specs); no unpushed commits
- Stopped: shoot plan sent to the shooter on 2026-12-10; run 2 AI generation on hold
- Next: cut the camera footage onto the 1234 grid once it arrives
- Read first: `fourth-shop.md` § Status; `shoot-plan/shoot-plan-uz.html`

## 8. Physics (0c8e935f)

- Done note: "saved: `G/wod-games.engine/engineering/planning/physics.md` and `backlog.md` (committed and pushed, 96fe7dc); uncommitted: only `engineering/research/rendering-richness-and-scale.md`, another chat's edit"
- Git: nothing of its own uncommitted or unpushed
- Next: wire the collision core into the room server and page; move flying and loose bodies to the server; then player velocity and shove
- Parked: destruction (`?view=break`), 5 look fixes: black cut faces, hanging glass shards, rounds flinging pieces too far
- Parked, continued: a hole spawns debris for the whole part; hollow cases split like solids
- Also pending: the game must pass real prop materials to the break code
- Read first: `physics.md`, `backlog.md`
