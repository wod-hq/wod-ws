# Haven restart — context

*Last updated: 2026-11-29*

Shared state for the haven restart chats: `otto` (Sonnet entrance, this doc's first writer) and `ana` (Opus analyzer).
Each chat writes what it learns here. Goal from the developer (2026-11-26): "full haven restart analysis", then the
developer works with `ana` directly, and `ana` starts `ian` for the build.

## Sources

| Source | What it holds |
|---|---|
| [haven-restart.md](haven-restart.md) | first restart, 2026-11-14: OLX supply through SCFD, Haven intake built (gone/relist, Haiku classifier, API-key mode), v1.0 → v1.2 upgrade runbook; production upgrade never run |
| [../haven-scfd/haven-scfd.md](../haven-scfd/haven-scfd.md) | 2026-11-21 pivot: Haven not integrated now; own stack on `ocharo-vps` (`harvest-prod`, `identity-prod`, `files-prod`); OLX blocked from the VPS (D1 egress), Joymee/BirBir sources, Haiku evals, 10K-listing goal |
| [../events-integration/olx/olx-haven-plan.md](../events-integration/olx/olx-haven-plan.md) | O1-O7, B1-B4, D1 plan behind `haven-scfd` |
| Haven repo `workbench/maxs-projects/ventures/saas/10x-ven-haven` | `CLAUDE.md`, `product/product.md`, `product/context.md`, `engineering/` (architecture, deployment, planning, research) |
| SCFD repo `workbench/wow-two-sdk-beta/wow-two-sdk-beta.harvest` | marketplace setup, OLX/Joymee/BirBir/Domtut readers, `extract-listing` prompts |
| `.claude/repo-registry.md:148` | Haven: "Active; v1.1 and v1.2 in progress" |
| `system/planning/planning-board.md:58`, `:184` | Haven queue position (after $2K MRR, 2026-10-08) · "Move Haven to shared delivery and descriptor 2" row |

## State on 2026-11-26 (otto's read, unverified beyond git)

- Production: Haven v1.0 on its VPS with its own scraper; v1.1/v1.2 never shipped
- Haven repo HEAD `e839508f` (2026-11-14), nothing unpushed
- Haven working tree: 26 uncommitted paths from another chat -- `HarvestOlx*` deleted, `HarvestListing*` added
  (generic marketplace intake), `IsolatedMarketplaceAcceptance.cs`, deployment and `product/context.md` edits,
  new `product/research/`, `engineering/research/design-research/`; owner unknown -- not ours to revert
- SCFD side (`haven-scfd`, 2026-11-21): `harvest-prod` live with Haven's sources, Haiku v7 prompt, OLX refused from
  the VPS address pending D1 egress; #9 10K listings open
- Credit cycle: $200 Console credit, 25th to 24th -- a new cycle started 2026-11-25
- Decision #10 (2026-11-21) "Haven is not integrated now" -- the restart reopens it

## Open for ana

- What "full restart" covers: product scope, code state, production upgrade, SCFD cutover, launch order
- Who owns the uncommitted Haven tree changes
- Whether `planning-board.md:58` (Haven after $2K MRR) still holds
## ana re-check (2026-11-26)

Corrections and additions to otto's read, from the sources:

- Haven tree, 26 paths, are two groups:
  - A, 2026-09-27 to 10-29: relaunch research -- `product/context.md` (realtor subscription with claim-and-return,
    undecided, developer's direction 2026-10-02), `product/research/uz-realtor-law-2026.md`,
    `engineering/research/design-research/`, `.claude/file-references.md`
  - B, 2026-11-14 13:53-14:09, ~12 h after `e839508f`: `HarvestOlx*` generalized to `HarvestListing*` for BirBir,
    Domtut, Joymee (settings, seeds, `sup-intake-*` pipelines, `IsolatedMarketplaceAcceptance.cs`, deployment
    § SCFD marketplace cutover); matches the `hv-haven` lane's scope (`local_e82be65b`), never committed -- owner
    unconfirmed
  - 3 stashes in the Haven repo (auto stashes before merges + one `wip`)
- Law ЗРУ-1163, in force 2026-11-08: a deal commission needs a registered realtor organization (2+ certified
  realtors, liability insurance); an information service or subscription probably fits agent status -- summarizer
  read, no lawyer. `product.md` still runs on the 35% tenant commission
- Supply moved since 11-14: Haven's SCFD is `harvest-prod` on `ocharo-vps` (not the `harvest-dev` tenant Haven's
  `deployment.md` names); OLX refused from the VPS address until D1 (an IP server billed per GB); Joymee flows
  (178+ posts); BirBir challenged; v7 `extract-listing` on Haiku ~$0.0006 a listing
- Harvest repo: `main` ahead 5, unpushed (Ocharo chats' 11-24/25 work), not Haven's
- `haven-scfd.md` holds uncommitted edits in `wow-two-ws` (the olx lane's 11-21 status)

## Restart analysis -- points (ana)

Parent first; the developer settles each in the `ana` chat.

- [ ] P1 Business model for the relaunch: 35% commission (needs a realtor organization) vs realtor subscription
- [ ] P2 Queue gate `planning-board.md:58` ($2K MRR) lifted by the restart
- [ ] P3 Supply: Haven reads `harvest-prod` (reverses #10); OLX waits on D1, Joymee first
- [ ] P4 Group B code: finish and commit, or drop
- [ ] P5 Classification: Haven's own classifier vs SCFD's `extract-listing` answers (one paid pass, not two)
- [ ] P6 Production: v1.0 → current upgrade runbook (`upgrade-v1.0.md`), bot-token rotation first
- [ ] P7 Delivery: shared delivery + descriptor 2 (`planning-board.md:184`)

## Restructure analysis -- points (ana, 2026-11-26)

Developer, 2026-11-26: "first let's analyze a repo restructure ... since most of the channels have moved to scfd ...
analyze how to optimize the haven itself now ... what services it must have". Runs before P1-P7; P1 changes only the
demand module, not these cuts.

Today: 5 .NET services on one Postgres (~21.8K lines, tests excluded) + 5 Vue apps. Supply alone is 15K: Listings
4.7K, Pipelines 2.5K, Publishing 2.0K, Classification 1.8K, Clients 1.0K, Intake 1.0K, Triage 0.7K, Leads 0.7K,
Channels 0.4K; Auth 1.8K, Location 1.8K, Database 1.5K, Platform 0.9K (Ai 0.76K), Settings 0.7K.

ana's target (proposed, not settled): one host with modules -- Listings (SCFD intake, triage, search, market),
Publishing (Telegram), Demand (leads, client requests, fits), Location; ~40% less backend.

- [ ] R1 Shape: one host with modules vs today's 5 services -- ana's pick: one host
- [ ] R2 Classification: SCFD `extract-listing` answers (`post.extracted`) only; Haven's gaps (location mentions,
  quality flags) added to the SCFD prompt; Haven's classifier, prompt and `Haven.Platform.Ai` removed (= P5)
- [ ] R3 Sign-in: `Haven.Auth` → Identity (`identity-prod`, Telegram bot sign-in already used for the SCFD console)
- [ ] R4 Intake: one SCFD subscription client for every source; ListingShelf broker removed; group B folds in (= P4)
- [ ] R5 Pipelines engine → scheduled jobs only (intake pull, alerts, request fits, scheduled posts); source ops in
  the SCFD console
- [ ] R6 Frontend: Channels app dropped; Admin and Map become CRM pages; Landing stays
- [ ] R7 Database service → a migrator step; Settings (exchange rates) folds into market numbers
- [ ] R8 Photos: publishing reads Files, where SCFD already copies OLX images

## Platform design (developer, 2026-11-26)

Developer: "subscription will be for all - for realtors app - this is b2b, for premium rentals - this is b2c, and just
normal apartments gallery - this is b2c" · "one pipeline that'll use the sources coming from scfd, analyzes the market
itself, tags coming listings" · "scfd does the heavy lifting of classifications, dedup etc - haven can just work on
channeling that source" · "one more app - to be able to do any admin / manager jobs and manage the whole database" ·
"haven won't copy the listings from scfd but it can add tables on top of it - like ranking etc".

Closed by this:

- P1 → subscription on all three sites; the 35% commission model is dropped (realtor law: subscription probably fits
  agent or software status, unconfirmed by a lawyer)
- P5 / R2 → Haven runs no classifier; SCFD extraction and entity dedup are the listing facts
- P3 → Haven reads SCFD; R1-R8 fold into this design (one backend host is ana's default, R3 Identity, R8 Files)
- P4 → group B's subscription intake is superseded by the entity feed; the files stay untouched until the developer
  says what to do with them

SCFD facts checked (`harvest/engineering/development/entities.md`): listing entities dedupe across sites and authors;
reads `api/entities?q=&type=&domain=` search by name only, no rooms/price/district filters; change feed
`api/entities/events` per container; `Harvest__Entities__Enabled` defaults to `false` -- on `harvest-prod` unverified.

Diagram: `diagrams/haven-platform.html` (+ `.png`).

### Points (ana)

- [x] D1 Data boundary → SCFD gets a search API with thin typed wrappers per entity type (events, listings);
  Haven uses `listings → apartments` through SCFD's client broker, which returns the exact response shape
  (developer, 2026-11-26); Haven keeps no listing projection
- [x] D11 Haven's rank and site tags → Haven's own tables in the listings SCFD's database, written by Haven's own
  migration set (developer, 2026-11-26: "if that option is better - yes let's go with table migrations"; SCFD runs
  one instance per category: "we'll deploy one scfd category ( like news, events, listings ) anyway")
  - why over SCFD annotations: one SQL query joins price, district, site and rank; annotations needed a whole vector
    (store, filter syntax, sort, carry-over on merge) and lag behind a write API
  - tables beside SCFD's, never columns on SCFD's tables -- SCFD's migration set owns those and its next change would
    clash; a side table keyed by entity id joins at the same cost
  - merges: a merged id reads as its survivor (`entities.md:98`); Haven re-points or drops its rows on
    `entity.merged` / `entity.split` (`entities.md:106`)
- [x] D12 Code home → a complete rewrite under a new platform name, since three products sit on it (developer,
  2026-11-26: "we'll completely rewrite haven, we'll analyze and rename it as well, just like scfd abbreviation");
  default: a new repo under the new name, the old repo kept as the record; which docs and research carry over (group A
  included) waits for the developer
- [ ] D2 Site eligibility: what puts a listing on Premium, Gallery, Realtors (price line, owner-direct)
- [ ] D3 What each subscription sells (gallery tenants pay for what; realtors for contacts and claims)
- [ ] D4 Owner contacts for realtors: SCFD delivery is contact-free; a contacts read, personal-data law, OLX terms
- [ ] D5 Payments provider (Payme, Click, Telegram Stars)
- [x] D6 District resolution → `Haven.Location` moves into SCFD as a component; SCFD binds districts and metro stations
  by FK to its own tables, and REMI does no location matching (developer, 2026-11-26: "we'll move it there so that
  haven doesn't do location matching too"); the component's design is under review in `ian`
- [ ] D7 v1.0 production: replaced, and which data carries over (triage, leads, users, Telegram groups)
- [ ] D8 Deploy: one backend + four frontends, domains per site
- [ ] D9 Queue gate `planning-board.md:58` ($2K MRR) lifted by the restart (= P2)
- [ ] D10 Entity layer enabled on the listings SCFD (was `harvest-prod`; config only once D13 settles)
- [x] D13 Where the listings SCFD runs → a new SCFD instance on the same VPS, one shared database, Wheelhouse
  deploys both together (developer, 2026-11-26: "confirmed"; "exactly one database, same tables that both sides can
  read / write"; on the API split: "we'll optimize this further too"); default: each side writes the other's tables
  only through that side's code (package or API), so SCFD's dedup and merge rules hold. Considered: inside the
  platform host as harvest's Form 1 module (`AddHarvest()` in
  `harvest packages/Module/HarvestModuleServiceCollectionExtensions.cs`: own keyed data source, own migration set with
  history in `harvest_migration_history`, "sits beside a host's own database and migrator", migrates on the host's
  startup -- the pinned package is the schema, no drift) or its own service with the platform's migration set in its
  database (two deploys; each SCFD schema change forces a re-pin); developer's proposal (2026-11-26): "new
  instance of scfd ... one independent service that haven talks to and deployed together into one vps"; ana's pick
  switched to it: the same harvest image as a new instance, one shared Postgres database (cross-database joins need an
  extension), platform tables in their own schema, search reads SCFD's tables in SQL, the rest (source ops, change
  feed) through SCFD's API; capture stays out of the sites' API process; drift fix: both deploy together, one harvest
  version pins the image and the platform's package
- [x] D14 Platform name → REMI, Real Estate Market Intelligence (developer, 2026-11-26: "I like remi - let's go with
  that"); slug `remi`, C# `Remi`, display `REMI`. The point was: name and abbreviation, like SCFD (Source Collection and Feed Delivery): the core backend and the
  admin app; the three sites are products on it and keep brand names (Haven can stay as one) -- blocks the new repo
  - rule `docs/platform-apps.md:51`: a platform service takes its function's name, a plural noun first; an initialism
    only for a multi-part function; catalog neighbours: Events, Identity, FSS, SCFD, Wheelhouse
  - scope (developer, 2026-11-26): "it's not just rentals tho" · "it'll be one hub for any rental and sales of real
    estates"; SCFD already extracts it: `offerType` rent · sale · rent-or-sale · exchange · rent-to-own (harvest
    `engineering/development/extraction.md:124`), sections such as `commercial-sale`, domain key `real-estate`
  - style (developer, 2026-11-26): "will go with initialism for the service name" · "on the front and domain we can
    ofc launch it with any name we like"; noun candidates (Real Estate, Realty, Properties) dropped
  - initialisms: REMCA (Real Estate Market Curation and Access) · REMA (Real Estate Market Access) · RECA (Real Estate
    Curation and Access; also the Real Estate Council of Alberta) · RECD (Real Estate Curation and Delivery; `Recd`
    reads as "received") · REMI (Real Estate Market Intelligence) · RELM (Real Estate Listing Management); slug is
    the lowercase initialism, C# PascalCase (`docs/platform-apps.md:66`); ana's pick: REMCA, runner-up REMA
- [x] D15 REMI's repo home → public `wow-two-sdk-beta/wow-two-sdk-beta.remi` (developer, 2026-11-26: "yes ofc let's
  go public" · "no one is gonna do anything with it without the data anyway"). Considered: a public platform repo `wow-two-sdk-beta/wow-two-sdk-beta.remi` like SCFD, Events and
  Identity (all three PUBLIC, checked 2026-11-26; image + NuGet + npm through skill `create-library`; cost: ranking,
  market and subscription code public) or a private venture repo from the product template, like
  `sulton-max/10x-ven-haven` (PRIVATE; one repo and deploy, no package loop; cost: other products only call its API);
  ana's pick: the public platform repo, the three sites in the private venture repo -- SCFD's sources and prompts are
  already public, and the asset is the data and curation in the database
- [x] D16 Ventures on GitHub → one org for the REMI-based ventures, created once the brand is chosen (developer,
  2026-11-26: "one organization for remi related ventures should be fine imo"); the question (developer: "whether I need to open a new organization just for my ventures,
  or keep them in my personal profile"): today 30+ venture and lab repos sit in `sulton-max`; Ocharo has its own org
  `ocharo-hq`; ana's pick: POCs stay personal, each launched venture gets its own org (a sale, spin-out or partner
  moves one org whole; a shared org lets members read every venture by default); this platform's sites repo waits for
  the brand and starts in its org -- ian starts with the listings SCFD and REMI, so nothing waits on it

- [x] D17 Product apps → two apps on one REMI backend (developer, 2026-11-30): Realtors (B2B) and one consumer app;
  "consumer app will have both ordinary and premium apartments in separate subscriptions actually"; the admin app stays
  its own. Rejected: one app for everyone (a role bug shows realtor data to tenants), three apps (premium and ordinary
  share the job, screens and filters). Supersedes the three-site wording in `remi-build.md`

## Build (2026-11-26)

- Spec: [remi-build.md](remi-build.md) -- phases 0-6, settled decisions, defaults for D2-D10, rules
- `ian` (Sonnet `xhigh`, `local_bb2011fa-4ee3-4373-a50a-3cf864c4a0c1`) started on phase 0: design note + diagram, then
  the developer's approval before phase 1
- Phase 0 (ian, 2026-11-26): `## Design` written in `remi-build.md`, diagram `diagrams/remi-platform.html` (+ `.png`);
  waits for the developer's approval. Adds to phase 1: harvest's `harvest_listing_projection` (`029`), a Tashkent
  district gazetteer, an in-process `ListingSearchExtension` seam, a `remi` marketplace profile (rent and sale)
- Found in phase 0: entity `facts` hold only the dedup subset (no furnished, amenities, rental terms, photos) and never
  refresh `price`; listing liveness is on posts only; harvest's tree holds ~580 uncommitted paths from another lane
  (post search, `SCFD.Api` rename) that phase 1 would build beside -- the developer's call before phase 1
- Design review 1 (developer, 2026-11-26), written into `remi-build.md`: P5 reworded (SCFD harvests every fact,
  REMI computes and classifies); prices in USD through an `ICurrencyRates` mock at 12,000 UZS, `≈` on converted
  amounts; database `remi`; paging refined later. Open: SCFD's entity holding the full listing (drops the projection),
  districts bound by FK through `Haven.Location`'s landmarks, the instance's target name
- Listing schema map (ian, 2026-11-27): [listing-schema-map.pdf](listing-schema-map/listing-schema-map.pdf), 30 pages,
  maps every OLX, BirBir, Joymee, Domtut and Hata field through reader → rules → AI → entity, with type and
  nullability; proposes `wow2.listing.v2` (73 fields, source values win over AI values, a stage per field) and 12
  ranked improvements. Found: the entity reads only the AI answer; rules map only OLX and Joymee; no map point or photo
  reaches the entity. Open: adopt `wow2.listing.v2`; Domtut as a `development` entity or out of market numbers
- Containers out of SCFD, first in order (developer, 2026-11-27): "subscribers must be completely separate from
  regisries" · "get rid of container completely now" · "we'll have sources, registries that's it, subscribers will
  choose sources or category of events etc - we'll work on it separately". Today the registries (`haven` marketplace
  profile, the Ocharo registry) create tenants, containers and consumers. `ana` designed it (developer, 2026-11-27:
  "we already have ana for this"); the build moved to the SCFD console chat (developer, 2026-11-28: "send ana that
  we'll handle scfd updates here")
  - `ana` footprint (2026-11-27): ~306 `.cs`, 50 fe files, 35 tables with `container_id`, ~25 routes. Each live
    instance holds one private container (`ocharo-events`, `haven-listings`), so the migration drops `container_id`
    in place with no row merge. Asked the developer: tenants as read-only subscribers; where subscription and
    consumer-key setup goes once registries stop creating them
- Listing source order (developer, 2026-11-27): websites first (5 more beyond OLX, BirBir, Joymee, Domtut, Hata;
  a scan is running in `ian`), then Instagram, then Telegram "once we make sure those websites start harvesting"; the
  schema sample reads the posts' own fields, no AI processing
- #1 now (developer, 2026-11-27): "find the top sources we need, make sure registeries for them fixed and harvesting
  locally now, get 500 posts from each source"; the Places lane, the entity fix and the instance name are parked for
  later. Local `harvest-haven-olx` database already holds Joymee 9,735 · Hata 7,049 · OLX 1,901 posts (to 2026-11-24),
  BirBir 0, Domtut not registered
- The 10 listing sources (developer, 2026-11-27: "great"): OLX · Joymee · Hata · BirBir · Domtut · Uybor · Realting ·
  Etagi · Immo · Realt24; the five new ones from a scan (Uybor via its ad pages unless the developer OKs `api.uybor.uz`)
- Local Haven stack (developer, 2026-11-30): "run the haven service locally in docker - for every build you'll push it
  there". Compose project `haven-local` from the Haven repo's `engineering/deployment` (edge `localhost:7530`, CRM
  `crm.localhost:7530`, local hosts set in `.env` since `.env.example` holds the production ones, no `backup` service), opened in the `mft-ven` Chrome tab group. Same day: "skip the browser
  responsive tests for now"; 20% of the weekly window left, "I want to build things faster"
- Haven bot (developer, 2026-11-30): the two Haven bots merge into one that answers everything; local
  `@haven_real_estate_local_bot` (token in the Haven repo's gitignored `engineering/deployment/.env`), production
  `@haven_real_estate_bot` created and wired through Wheelhouse later. Local sign-in moves to our Identity server
  (hosted sign-in, OIDC); Identity's validator gets http on `*.localhost` for local runs only. Phone mask `+998 99 966
  32 58` comes from the fe SDK `PhoneInput` (Uzbek mask switched from dashes to spaces)
