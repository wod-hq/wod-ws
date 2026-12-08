# REMI build — spec for ian

*Last updated: 2026-11-29*

Build spec for `ian` (Sonnet `xhigh`), written by `ana` (Opus) from the design points settled with the developer on
2026-11-26. The developer drives `ian` directly. The decisions with the developer's own words are in
[context.md](context.md) § *Platform design* → *Points (ana)*. Where this spec and `context.md` disagree, `context.md`
wins: fix this file.

## Goal

REMI (Real Estate Market Intelligence) is the platform behind Haven's restart: one hub for the rent and sale of any real
estate in Tashkent. Three subscription products sit on it, a Realtors app (B2B), Premium rentals (B2C) and an Apartments
gallery (B2C), plus one admin app that manages the whole database.

Iteration 1 builds the platform without the three sites:

- a dedicated listings SCFD instance with a typed search over listing entities
- REMI's core service and the admin app
- both on one Postgres database, running locally end to end and ready for a Wheelhouse deploy

## Settled decisions — do not reopen

| Point | Decision |
|---|---|
| D1 | SCFD gets a search API with thin typed wrappers per entity type. REMI uses `listings → apartments` through SCFD's client broker, which returns the exact response shape. REMI keeps no copy of the listings |
| D11 | REMI's rank, site tags and curation live in REMI's own tables inside the listings SCFD database, written by REMI's own migration set. REMI never adds columns to SCFD's tables |
| D13 | The listings SCFD is a new instance of the harvest image on the same VPS as REMI, and both use one shared Postgres database. Search reads SCFD's tables in SQL, joined with REMI's tables. Anything else goes through SCFD's API. Each side writes the other's tables only through that side's code (package or API), so SCFD's dedup and merge rules hold. Wheelhouse deploys both together, and one harvest version pins both the image and REMI's package |
| D12 · D14 | Complete rewrite, with nothing from the old Haven code. Name: REMI, slug `remi`, C# `Remi`, display `REMI` |
| D15 | Public repo `wow-two-sdk-beta/wow-two-sdk-beta.remi`, a platform domain repo like SCFD, Events and Identity |
| D16 | One GitHub org for the REMI-based ventures (the sites). The developer creates it once the brand is chosen; it is out of iteration 1 |
| P1 | Subscription on all three products. The 35% commission model is dropped |
| P5 | SCFD harvests every listing fact in one pass: `extract-listing` answers and entity dedup are the listing facts, and REMI never re-extracts them. Computations and classifications derived from those facts run in REMI (developer, 2026-11-26: "any additional computations, classifications - yes we can do here in remi side") |
| Scope | Rent and sale of all real estate. SCFD already extracts both: `offerType` is `rent` · `sale` · `rent-or-sale` · `exchange` · `rent-to-own` (harvest `engineering/development/extraction.md:124`) |

## Defaults for the open points

The developer may override any default in `ian`'s chat. Record each override in `context.md`.

| Point | Default for iteration 1 |
|---|---|
| D2 site eligibility | Managers set site tags per listing in the admin app. Rule-based eligibility (price line, owner-direct) comes later |
| D3 what each subscription sells | Plans and subscriptions are modelled but not sold, so there is no paywall |
| D4 owner contacts for realtors | Out of scope. SCFD delivery carries no contacts, and the personal-data law and the OLX terms are unchecked |
| D5 payments provider | None. Managers assign plans in the admin app |
| D6 district | Resolved by SCFD extraction (`location.district`), since search filters there |
| D7 v1.0 production | Stays live and untouched until the sites launch |
| D8 deploy | One VPS for the listings SCFD and REMI. The developer names the VPS and the domains before any deploy |
| D9 queue gate (`system/planning/planning-board.md:58`) | The developer's call, not `ian`'s |
| D10 entity layer | `Harvest__Entities__Enabled=true` in the listings instance's configuration |

## Architecture

```
SCFD listings instance (harvest image)          REMI (new public repo)                 Products (iteration 2)
  sources: Joymee, BirBir, Domtut, OLX*           Catalog: SCFD search core + REMI joins  Realtors app (B2B)
  capture → tags → extract-listing (Haiku v7)     Curation: site tags, rank, overrides    Premium rentals (B2C)
  entities: dedup, merge/split, change feed       Market: price stats, trends             Apartments gallery (B2C)
  search API + apartments wrapper + client        Access: plans, subscriptions (model)
            \                                    Feed consumer: entity.merged/split
             \__________ one Postgres database ___/   Admin app (Identity sign-in)
                         SCFD tables · schema of REMI's own tables

Platform services: Identity (`identity-prod`, Telegram sign-in) · Files (`files-prod`, SCFD copies listing images there)
* OLX is refused from the VPS address until the D1 egress plan (haven-scfd) lands
```

- `diagrams/haven-platform.html` predates D11-D16. Redraw it as `diagrams/remi-platform.html` with skill `diagrams`
  in phase 0, and keep the old file as the record.

### SCFD facts checked 2026-11-26

- Harvest runs in-process as its Form 1 module (`packages/Module/HarvestModuleServiceCollectionExtensions.cs`
  `AddHarvest()`, history table `harvest_migration_history`) or as the `SCFD.Api` host. Wheelhouse deploys product
  `harvest`, service `harvest` (`engineering/deployment/deploy.yml`, `deployment.md:6`).
- Entity reads go through `IEntitiesBroker` (`ModuleEntitiesBroker` in-process; `ApiEntitiesBroker` from
  `AddHarvestEntityClient()`). `GET api/entities?q=&type=&domain=` searches by name only: there are no fact filters.
- A post search already exists (`packages/Module/Search`, migrations `025-post-search` to `027-search-event-dates`,
  `PostSearchCriteria`). Design the entity search beside it, and reuse what fits.
- A merged id reads as its survivor (`packages/Module/Entities/entities.md`), and `entity.merged` / `entity.split`
  arrive on the change feed `api/entities/events`.
- Tenants and containers: `Harvest:ServiceAccess:ClientGrantsJson` (`deployment.md:71`); `ocharo setup` is the model
  for a tenant + container + pipelines setup command (`deployment.md:151`).

## Design

Phase 0 note by `ian`, for the developer's approval. Ground truth read 2026-11-26 from the harvest working tree.

### What harvest holds today

- A listing is one `harvest_entities` row (`014-entities`): `entity_type = 'listing'`, `facts jsonb`, `status`
  `active · sold · withdrawn`, `first_seen_at`, `last_seen_at`, `merged_into`.
- `facts` keeps only the dedup subset, and the first answer wins per key (`EntityJson.FillMissing` at
  `EntityResolver.cs:294`, the subset at `:621`): `title`, `offerType`, `categoryPath`, `propertyKind`, `space`,
  `location {district, city, cityKey}`, `item {rooms, areaM2 (total), floor, floors, building, yearBuilt}`, `price`, and
  `priceSpread` (each author's latest price per currency and period).
- Missing from the entity: `furnished`, amenities, `noAgents`, `rentalTerms`, landmarks, address, area living and
  kitchen, building type, renovation, photos. They sit per post in `harvest_post_extractions.answer`.
- Each bound post's offer (`harvest_entity_relations.offer`): `authorKind`, `authorKey`, `price`, `link`, `source`,
  `sourceId`, `externalKey`, `firstSeenAt`.
- Liveness lives on posts (`harvest_posts.state` `live · suspect · gone`): a listing whose every ad is gone still reads
  `active`. `facts.price` is never refreshed after the first answer; `priceSpread` is.
- Photos: `harvest_source_assets (source_id, origin_url) → file_id` in Files.
- `IEntitiesBroker` has reads and the change feed only; merge and split are host verbs with no route.
- The post search (`packages/Module/Search`, `025`-`027`) is another lane's uncommitted work (untracked since
  2026-11-25). It pages over saved-rank snapshots, not keysets, so the listing search shares only container scoping and
  `posts:read` with it.
- `marketplace setup --profile haven` exists, and a profile is data (`sources/Module/Marketplace/MarketplaceProfiles.cs`).
  The listings instance's setup is a new `remi` profile, not a new verb. The `haven` profile reads rent only.

### Listing projection (harvest, new)

Under review (2026-11-26): SCFD's entity holds the full listing, and REMI computes the headline price, USD price and
district binding. That would drop this table. The district gazetteer below is replaced: `Haven.Location` moves into
SCFD as a component, and SCFD binds districts and metro stations by FK, so REMI does no location matching (developer,
2026-11-26); the component's design is under review.

Filters and keyset paging over `facts` would miss half the fields and the liveness, so harvest gets a typed read model.

- Table `harvest_listing_projection`, migration `029-listing-projection`: harvest's own table, one row per surviving
  listing entity, written only by harvest's code.
- `ListingProjector.RefreshAsync(entityId)` rewrites a row in the transaction of: a listing bind in `EntityResolver`,
  `merge` (survivor refreshed, merged row deleted), `split` (both rows), and a bound post's state change. Rebuild verb:
  `entities project [--since <date>]`.
- Unit facts come from the newest done `extract-listing` answer among the entity's live bound posts, falling back to
  `facts` per field. The price comes from `priceSpread`, never `facts.price`.

| Column | Value |
|---|---|
| `entity_id` · `container_id` | the entity |
| `status` | `sold` or `withdrawn` from the entity; else `gone` when no bound post is `live` or `suspect`; else `active` |
| `offer_type` · `property_kind` | facts |
| `price_amount` · `price_currency` · `price_period` | headline price: the lowest current offer in the band with the most offers, USD first on a tie |
| `prices` | `priceSpread`, for display |
| `rooms` · `area_total` · `area_living` · `area_kitchen` · `floor` · `floors` | answer `item` |
| `furnished` · `no_agents` | answer |
| `owner_direct` · `author_kinds` | any live offer by an `owner` · distinct `authorKind` of live offers |
| `city_key` · `district_key` | `EntityNames.PlaceKey` · the Tashkent district gazetteer below |
| `last_posted_at` | newest offer post's `published_at`, else its first capture |
| `first_seen_at` · `last_seen_at` | the entity |
| `answer_post_id` · `refreshed_at` | the post whose answer fed the unit facts · write time |

- Indexes: `(container_id, status, last_posted_at DESC, entity_id DESC)`, `(container_id, price_currency, price_amount,
  entity_id) WHERE status = 'active'`, `(container_id, district_key)`, `(container_id, rooms)`.
- District gazetteer (D6, extraction stays the source): Tashkent's 12 districts as keys (`yunusabad`, `chilanzar`,
  `mirzo-ulugbek`, …) with Russian, Uzbek and English aliases matched through `PlaceKey`. An unmatched district keeps
  `district_key` null and its raw text in the apartment's `location.district`.
- The projection's columns are a read contract REMI's SQL depends on: a change needs a harvest major note.

### The `apartment` shape

`ApartmentModel` in `packages/Abstractions/Listings/`, mirrored in `fe-harvest` `./contracts`. Facts only: no evidence
quotes, names or contacts, as SCFD delivery. The list and the detail return one shape.

```jsonc
{
  "id": "<entity id>", "status": "active",            // active · sold · withdrawn · gone
  "title": "2-room flat near Minor metro",
  "offerType": "rent", "propertyKind": "apartment",
  "price": { "amount": 650, "currency": "USD", "period": "month", "negotiable": false },
  "prices": [{ "currency": "USD", "period": "month", "min": 600, "max": 650, "offers": 2 }],
  "rooms": 2, "areaM2": { "total": 64, "living": 40, "kitchen": 10 }, "floor": 5, "floors": 9,
  "layout": null, "ceilingM": 2.8, "bathrooms": { "count": 1, "type": "separate" }, "renovation": "euro",
  "building": { "name": null, "type": "brick", "propertyType": "secondary", "yearBuilt": 1985 },
  "furnished": "yes", "apartmentAmenities": ["air-conditioner"], "nearbyAmenities": ["metro"],
  "location": { "city": "Tashkent", "district": "Юнусабадский", "districtKey": "yunusabad", "address": "..." },
  "landmarks": [{ "type": "metro", "name": "Minor" }],
  "authorKinds": ["owner"], "ownerDirect": true, "noAgents": false,
  "rentalTerms": { "deposit": { "status": "present", "value": "1 month" } },   // rent only
  "photos": [{ "fileId": "<Files id>" }],                                         // newest live offer, at most 20
  "offers": [{ "source": "joymee", "link": "https://…", "authorKind": "owner",
               "price": { "amount": 650, "currency": "USD", "period": "month" },
               "postedAt": "…", "firstSeenAt": "…", "live": true }],
  "firstSeenAt": "…", "lastSeenAt": "…", "lastPostedAt": "…"
}
```

### Filters

| Filter | Query | Matches |
|---|---|---|
| offer type | `offerType` (repeat) | any of the values; default all |
| property kind | fixed by the wrapper | `apartment` for `apartments`; the core takes it as a filter, so house, commercial and land wrappers reuse it |
| price | `minPrice` · `maxPrice` in USD [+ `period`] | the headline price converted to USD (`### Prices`) |
| rooms | `rooms` (repeat) · `minRooms` | exact counts, or at least N |
| area | `minArea` · `maxArea` | `area_total` |
| district | `district` (repeat) | gazetteer keys |
| furnished | `furnished` (repeat) | `yes` · `partly` · `no` |
| owner-direct | `ownerDirect=true` | a live offer by an owner |
| posted since | `postedSince=YYYY-MM-DD` | `last_posted_at` on or after the day |
| status | `status` | default `active`; `any` for the admin |
| container | `containerId` | required, as every harvest read |

### Sort and keyset paging

- Iteration 1's paging; the developer refines it later (2026-11-26).
- `sort`: `newest` (default: `last_posted_at DESC, entity_id DESC`), `price-asc`, `price-desc` (the USD-converted
  headline price, then `entity_id`). The cursor carries the rate it sorted by.
- `limit` 1-100, default 24. The response is `CursorPage<ApartmentModel>` (`{ data, next, hasMore }`, as
  `ListPostsAsync`).
- `cursor`: opaque base64url of the last row's sort-key values, the sort and a hash of the filters. A cursor from
  another sort or filter set is `400`.
- The page reads `WHERE (k1, k2, …) > (@k1, @k2, …)` as a row comparison; mixed directions expand into an `OR` chain.
- No total by default; `count=true` adds one `COUNT(*)` for the admin's browser.

### Prices (developer, 2026-11-26)

- Filters and sorts per currency come later, with the UI rewrite for every device.
- Rates: an `ICurrencyRates` seam in REMI. Iteration 1 binds a mock at a fixed 1 USD = 12,000 UZS; a minimal currency
  API replaces it later and converts in real time.
- The frontend shows USD by default, with a UZS choice. `≈` marks a converted amount: a USD price shown in UZS, or a UZS
  price shown in USD. An amount shown in its own currency has no `≈`.
- Long amounts are abbreviated: UZS always (`≈ 7.8 mln so'm`), USD from 100,000 (`$1.2M`). The exact format is settled
  in the UI rewrite.

### In-process seam

REMI runs harvest's search core in its own process against the shared database, adding its joins and sort keys.
Harvest names none of REMI's tables.

- `IListingSearch` in `packages/Module/Listings/`, registered by `AddHarvestListingReads(dataSource)`: reads only, no
  worker, no migration. It refuses to start when the database's `harvest` migration level differs from the package's,
  so REMI's pin and the instance's image move together (D13).
- `ListingSearchCriteria` carries the filters above. `ListingSearchExtension` carries:
  - `Joins`: SQL joined on `p.entity_id`, such as `LEFT JOIN remi.placements t ON t.entity_id = p.entity_id AND
    t.product_key = @x_product`
  - `Where`: predicates with their own parameters
  - `SortKeys`: expression, direction and type, placed before harvest's sort; their values go into the cursor
  - `Columns`: extra select expressions, returned per row as `Extra`
- Harvest builds the statement, names its parameters `@h_*` and refuses an extension parameter outside `@x_*`.
- The HTTP route and the client broker run the same core with no extension: one builder, one meaning per filter.

| Surface | Form |
|---|---|
| HTTP | `GET api/listings/apartments?containerId=…` · `GET api/listings/apartments/{id}?containerId=…` (a merged id reads as its survivor) |
| Broker | `IListingsBroker.SearchApartmentsAsync` · `GetApartmentAsync`; module and client forms under one conformance suite |
| Browser | `fe-harvest`: `ApartmentModel` and `ApartmentSearchQuery` in `./contracts`, `createListingsClient` in `./kit` |

### REMI's tables

- Schema `remi` in the shared database, from REMI's own be SDK migration set (`--set remi --schema remi`, SQL pairs
  `NNN-name/{Apply,Rollback}.sql` with `{{schema}}`), history as Identity's.
- No foreign key into `harvest_*`: the feed consumer re-points or drops REMI's rows, so harvest's merges and its
  migrations never block on REMI.

| Table | Holds |
|---|---|
| `remi.products` | `key` (`realtors` · `premium` · `gallery`), name, audience `b2b` · `b2c`; seeded |
| `remi.placements` | `(entity_id, product_key)` key, `rank` (1 first, null after ranked rows), `pinned`, `set_by`, `set_at`: a row tags the listing for that site |
| `remi.listing_overrides` | `entity_id` key, `hidden`, `hide_reason`, display `title`, `note`, `set_by`, `set_at` |
| `remi.curation_log` | actor, action, `entity_id`, before and after, time |
| `remi.feed_cursors` | `container_id` key, `cursor`, `pulled_at` |
| `remi.market_daily` | day × `offer_type` × `property_kind` × `district_key` × `rooms` × currency × period: listings, new listings, p25, median, p75 |
| `remi.plans` | `product_key`, name, period, price, currency, active |
| `remi.subscriptions` | `plan_id`, subject `organization` · `user` (Identity id), `starts_at`, `ends_at`, `state`, `assigned_by` |

- Feed consumer: pulls `api/entities/events?type=listing` from `remi.feed_cursors`. `entity.merged` moves placements
  and overrides to the survivor; on a clash the survivor's row stays and the log records the dropped one.
  `entity.split` leaves each row on its entity.
- Catalog sort with a product: `pinned DESC, rank ASC NULLS LAST`, then harvest's sort.
- Market: a daily job aggregates the `active` projection rows into `remi.market_daily`; trends read the days.

### Overrides (default, the developer may change it)

- Listing facts change only through SCFD's code, and harvest has no fact-correction route yet.
- Iteration 1's manager overrides are REMI's display layer: hide, display title, note. Merge and split stay in the SCFD
  console and verbs, linked from the admin. A harvest correction route comes later.

### Names

| Thing | Name |
|---|---|
| Listings SCFD instance | Wheelhouse product `harvest`, target `harvest-listings` (beside `harvest-prod`) |
| Its tenant · container · setup profile | `remi` · `remi-listings` · `marketplace setup --profile remi` |
| Shared database | `remi`, named for the service (developer, 2026-11-26): harvest's tables in `public`, REMI's in schema `remi` |
| REMI service | Wheelhouse product `remi`, target `remi-prod` |

### Phase 1 scope this note adds

- `029-listing-projection`, `ListingProjector`, `entities project`, the district gazetteer.
- The `remi` profile reads rent and sale; which sale sections OLX, Joymee and BirBir readers support is checked in
  phase 1.
- The instance's settings: wanted pair `listing` + `real-estate`, `Harvest__Entities__Enabled=true` (D10).
- Listings captured on `harvest-prod`'s `haven-listings` container stay there; the new instance captures from scratch.

## Phases

Each phase runs plan → build → check by `~/.claude/conventions/agentic-workflow.md` § *Plan, build, check*: `ian`
plans, `builder` agents build, and a fresh `checker` returns evidence.

### Phase 0 — ground truth and design note (read-only)

- Read the sources in § *Rules*, then harvest's `CLAUDE.md`, `engineering/development/entities.md`, `extraction.md`
  and `engineering/deployment/deployment.md`, plus skill `create-library`.
- Map the entity tables, the listing fact columns or JSON, and the existing post search.
- Write a design note in this file under `## Design` for the developer's approval:
  - the `apartment` shape, from `extract-listing`: `propertyKind`, `offerType`, `price`, `item` (rooms, areas, floor,
    building), `furnished`, amenities, `location`, `author.kind`, `noAgents`, `rentalTerms`, photos from Files, first and
    last seen, and status
  - the filters: offer type, property kind, price range and currency, rooms, area, district, furnished, owner-direct,
    posted since
  - sorting (newest, price) and keyset paging
  - the in-process search seam that lets REMI add its own joins and sort keys while harvest knows nothing of REMI
  - REMI's tables and schema name, and the instance name of the listings SCFD
- Redraw the diagram.
- Done when the developer approves the design note.

### Phase 1 — SCFD: entity search and the apartments wrapper (harvest repo)

- The search core runs over listing entities with the phase 0 filters, sort and paging.
- The `apartments` typed wrapper covers listings whose `propertyKind` is `apartment` (house, commercial and land
  wrappers come later on the same core).
- An HTTP endpoint, the `IEntitiesBroker` / client broker method and the `fe-harvest` browser model carry the same shape.
- The in-process seam from phase 0 is public in the harvest package.
- A setup command for the listings instance (tenant, container, real-estate pipelines with rent and sale sections)
  follows the pattern of `ocharo setup`.
- Done when harvest's tests cover the filters, paging, the seam and the setup command, and they pass. A release from
  harvest's CI publishes the packages and the image.

### Phase 2 — REMI repo

- Run skill `create-library` end to end for `wow-two-sdk-beta.remi`: the GitHub repo, the NuGet family, the npm package
  `@wow-two-beta/fe-remi`, the service image, the hub catalog (`catalog.yml`, `kind: platform`, `deploy: wheelhouse`)
  and Wheelhouse.
- Done when the repo is public, the first packages are published and the image builds in CI.

### Phase 3 — REMI core

- REMI's migration set in the shared database, in its own schema, never touching SCFD's tables.
- Curation: site tags per listing per product, rank, and manager overrides. Overrides of listing facts go through
  SCFD's code, never raw SQL.
- Feed consumer: rows re-pointed or dropped on `entity.merged` / `entity.split`.
- Catalog search: SCFD's search core plus REMI's joins (filter by site tag, sort by rank).
- Market: price statistics by district, rooms, property kind and offer type, with trends over time.
- Access: plans, subscriptions per Identity organization or user, and the product each subscription is for (model only,
  per D3 and D5).
- The HTTP API and the npm client carry all of it.
- Done when the tests cover each module, including a search that filters by site tag and sorts by rank over seeded
  listings.

### Phase 4 — admin app

- Identity sign-in.
- Listing browser on the catalog search, with editing of site tags and rank, and manager overrides.
- Market dashboard, plan and subscription management, and a link to the SCFD console for sources.
- Done when a signed-in manager tags a listing for Premium, ranks it, and sees it first in a Premium search.

### Phase 5 — local end to end

- One Docker Compose stack: the listings SCFD and REMI on one Postgres, seeded from real captures (Joymee first) in
  the style of harvest's `engineering/deployment/local-lanes`.
- Done when the phase 4 check runs against real captured listings, and the developer sees it in the browser.

### Phase 6 — deploy (developer's go-ahead only)

- Wheelhouse deploys the listings SCFD instance and REMI on one VPS, with one harvest version pinned for the image and
  REMI's package.
- Prepare the deploy plan and stop. Nothing reaches a VPS without the developer's word.

## Out of iteration 1

- the three sites and their org (D16), which wait for the brand name
- payments, owner contacts, Telegram publishing, and realtor demand (leads, client requests, fits)
- any change to Haven v1.0 production
- the old Haven repo `sulton-max/10x-ven-haven`, including its 26 uncommitted paths (groups A and B in `context.md`)

## Rules

- Read first: this file and [context.md](context.md); the workspace `CLAUDE.md` and `conventions/conventions.md` (the
  index; open only the file you need); `~/.claude/conventions/agentic-workflow.md`; and the repo's own `CLAUDE.md`
  before changing it.
- SDK doctrine: when REMI needs something missing from harvest or the SDKs, fix it there, never work around it. After
  each core SDK push, wait for CI's release commit and run `git pull --ff-only` before committing again.
- Git: `commit` and `push` are ON for `workbench/wow-two-sdk-beta/*` (checked 2026-11-26). Re-read them with
  `python3 -B .claude/hooks/commit_permission.py status --repo <path>` before each push. Git steps go to a `builder`
  agent.
- Harvest is shared with the Ocharo chats on one tree. Its `main` held 5 unpushed Ocharo commits on 2026-11-26, and a
  harvest push publishes them too. Ask the developer before the first harvest push, stay in your own files, and stop
  and ask about any change you did not make.
- Never:
  - columns on SCFD's tables
  - a listing copy in REMI, or REMI re-extracting listing facts (derived computations are REMI's, P5)
  - raw SQL writes to SCFD's tables
  - any production or VPS action without the developer's go-ahead
  - touching the old Haven repo's uncommitted paths
  - force pushes
- State: update `context.md` at each phase end (the shared state with `otto` and `ana`). Ask `ana` by message for a
  design call the spec does not settle.
