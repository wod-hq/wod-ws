# Listing pipeline stages

Repo: `harvest.backend-services` (read as-is, uncommitted work included). Paths below are relative to `packages/`.

## Flow

- **Reader** → `Capture` (structured nodes, media, links; listing readers put `sourceFields {schema, parserVersion, fields{attributes,...}}` on the `page` metadata node). Covered by other agents.
- **Stage 1 rules** (`RulesPostExtractor`, `rules@5` / `norm@1`) → `PostEnvelope` `wow2.post.v1`; `ListingSchemaMapper` (`housing-listing@1`) adds `extras.listing` = `wow2.listing.v1` for `olx.ad.v1` / `joymee.ad.v1` only. Stored: `harvest_link_readings.fields` (jsonb, whole envelope), `.tier_map` (jsonb, `FieldSources`), `.contacts` (jsonb), `.title`/`.body` (text); resolved per post into `harvest_posts.base` (jsonb) + `field_prov` (jsonb). The projection is also recomputed on read if absent.
- **Tagging** (`post-tags`, out of scope) gates Stage 2 by (entityType=`listing`, domain under `real-estate`).
- **Stage 2 AI** `extract-listing@2` (default `anthropic/claude-haiku-5-5`) → raw JSON → `AnswerNormalizer` (enum repair, unknown props removed) → strict read into `ExtractListingAnswer` → `PostExtractionValidation.ValidateListing` (evidence, clamps, contact scrub). Stored: `harvest_post_extractions.answer` (jsonb, validated answer incl. its `flags`), `.flags` (jsonb), `.role` (text = relation.role), `.status` (`done|failed|unavailable`).
- **Stage 2 delivery**: done answer → `post.extracted` event with `extras.listingAi {schema, promptVersion, model, costMicroUsd, revision, answer, flags}`. No overlay into `harvest_posts.base` for listings (overlay is event-only).
- **Stage 3 entity** (`EntityResolver.ListingAsync`) re-parses the stored answer → `harvest_entities` (typed columns + `facts` jsonb) and `harvest_entity_relations` (`role`, `changes text[]`, `offer` jsonb, `confidence`); unsure → `harvest_entity_flags`; change feed → `harvest_entity_events`.
- **Reads**: `api/entities` (`IEntitiesBroker`) returns summaries/timelines/posts; it exposes **no** `facts` or `offer`. Only the CLI `entities show` (`IEntityBroker.EntityModel.Facts`, relation `Offer`) shows them.

## Stage 1 · rules (wow2.post.v1 + listing mapping)

### 1a. `PostEnvelope` (`wow2.post.v1`) — 21 fields

| Field | Type | Null? | Meaning | Filled from |
|---|---|---|---|---|
| schema | string | no | `wow2.post.v1` | constant |
| kind | PostKind enum | yes | event / listing / … | schema.org Event→event, Product→listing, else `request.DefaultKind` |
| title | string | yes | verbatim title, HTML-flattened | schema.org `name` ‖ metadata `title` |
| text | string | yes | verbatim text NFC, line breaks kept | schema.org `description` ‖ metadata `text` ‖ `capture.ContentProjection` |
| author | PostAuthor {name?, handle?, url?} | yes | who published | Event `organizer`; Product `offers[].seller` {name,url}; else metadata `author` (publisher). `handle` never set by rules |
| postedAt | PostTimestamp {value: string partial ISO, precision: DatePrecision, timeZone?} | yes | publish time | `capture.PublishedAtUtc` (precision second, UTC) |
| language | PostLanguage {code: uz/ru/en/other/und, script?, mixed: bool, confidence?: double} | yes (always set by rules) | language/script | `capture.Locale` / Event `inLanguage`, else script+lexicon rules |
| media | PostMedia[] {kind, url, fileRef?, hash?, width?, height?, role?} | no ([]) | media | `capture.Media` + schema.org `image`; deduped by url |
| links | PostLink[] {url, kind: PostLinkKind, text?} | no ([]) | links | `capture.Links` (kind site) + `offers[].url` |
| location | PostLocation {mentions: LocationMention[] {text, kind: venue/address/city/region/street, geo?}, geo?: GeoPoint{latitude,longitude: double}} | yes | where | schema.org `location`, Product `offers[].areaServed` |
| prices | PostPrice[] {amount?, min?, max?: decimal, currency?: string, per?: string, negotiable?: bool, free: bool, raw?, role: PriceRole (listed/ticket…)} | no ([]) | stated prices, never 0 for unknown | `offers[].price`/`lowPrice`/`highPrice`/`priceCurrency`; else text rule `published-price@1`. `per`/`negotiable` never set by rules |
| dates | PostDate[] {role, value, end?, precision, raw?, yearInferred: bool, status?: CallStatus, certainty?: stated/estimated} | no ([]) | stated dates | Event start/end/deadline; text rule `iso-and-dotted-dates@1` |
| contacts | PostContact[] {kind, value (E.164/email), raw?} | no ([]) | contact points | rule `e164-and-email@3` over title+text+metadata `contacts`+author name+every string in `sourceFields.fields.attributes` |
| sourceTags | string[] | no ([]) | publisher labels | metadata `sourceTags` |
| tags | PostTag[] {tag, score?, tier, version?} | no ([]) | shared-vocabulary tags | not set by rules (Tagging lane) |
| engagement | PostEngagement {views?, reactions?, comments?, shares?: long, atUtc?} | yes | counters | not set by RulesPostExtractor |
| extras | map string→json | no ({}) | per-family namespaces | `source` (= reader `sourceFields`), `schemaOrg`, `openGraph`/`feed`, `event` (wow2.event.v1), `listing` (wow2.listing.v1), later `postTags` |
| fieldSources | map field→FieldSource {tier, rule?} | no ({}) | provenance per field | set per filled field; `listing` → `housing-listing@1` |
| classification | PostClassification {classifier, verdict, confidence?, reason?, kind?} | yes | relevance verdict | not rules; written by post-tags pass |
| flags | string[] | no ([]) | `source_warning:*`, `ai_skipped:*` | capture warnings; AI request |
| extraction | ExtractionStamp {normVersion, rulesVersion, tiersRun[], ai?: AiStamp{model, promptVersion, atUtc, tokens}} | no (required) | what ran | `norm@1`, `rules@5`, [deterministic, rules]; `ai` null |

### 1b. `extras.listing` = `ListingProjection` (`wow2.listing.v1`, rule `housing-listing@1`)

Emitted only when `kind == listing` AND `extras.source.schema` ∈ {`olx.ad.v1`, `joymee.ad.v1`} AND it recognises housing (OLX: housing category path / URL or apartment attributes, not `isJob`; Joymee: propertyType `1`/`Квартира`). Otherwise absent. `Fields` below = `extras.source.fields.*`; attribute labels are RU/UZ aliases.

| Field | Type | Null? | Meaning | Filled from |
|---|---|---|---|---|
| schema | string | no | `wow2.listing.v1` | constant |
| property.kind | ListingPropertyKind (apartment, house, room, townhouse, cottage, villa, land, office, retail, warehouse, parking, other) | yes | property kind | OLX `categoryPath` or URL path (kvartiry/doma/komnaty/zemlya), else attr `В квартире есть`/`Этаж` → apartment; Joymee `propertyType` / attr `Тип объекта` → apartment only |
| property.marketSegment | enum newBuild/secondary/other | yes | market | OLX attr `Тип жилья` |
| property.construction | enum brick/panel/monolith/block/wood/other | yes | wall type | OLX attr `Тип строения`/`Материал стен` |
| property.buildYear | {from?: short, to?: short, role: built/handover/builtOrHandover} | yes | year(s) | OLX attr `Год постройки`, `Год постройки/сдачи` |
| property.finishing | enum (rough/preparatory/finished/other) | yes | finish stage | OLX attr `Ремонт` (if a stage label) |
| property.renovation | enum euro/designer/average/needsRenovation/other | yes | renovation | OLX attr `Ремонт` (if a renovation label); Joymee `detail.repair` → rejected to unknownValues |
| unit.rooms | short (0–250) | yes | room count | OLX attr `Количество комнат`; Joymee `detail.room_quantity` |
| unit.floor | short (−20–300) | yes | unit floor | OLX `Этаж`; Joymee `detail.floor_number` |
| unit.buildingFloors | short (1–300) | yes | building floors | OLX `Этажность дома`; Joymee `detail.floors_count` |
| unit.totalAreaM2 | decimal | yes | total area | OLX `Общая площадь`; Joymee `detail.area_m2` |
| unit.livingAreaM2 | decimal | yes | living area | OLX `Жилая площадь` |
| unit.kitchenAreaM2 | decimal | yes | kitchen area | OLX `Площадь кухни` |
| unit.lotAreaM2 | decimal | yes | lot area (sotka converted) | OLX `Площадь участка` |
| unit.ceilingHeightM | decimal | yes | ceiling | OLX `Высота потолков` |
| unit.bathroomArrangement | enum separate/combined/other | yes | bathroom layout | OLX `Санузел` |
| unit.bathroomsMin | short | yes | "2+" bathrooms → 2 | OLX `Санузел` |
| unit.furnishing | enum unfurnished/partial/furnished/other | yes | furnished | OLX `Меблирована` |
| unit.layout | enum studio/multiLevel/penthouse/smallFamily/other | yes | layout style | OLX `Планировка` |
| unit.roomConnectivity | enum separate/adjacent/mixed/other | yes | room connection | OLX `Планировка` |
| offers[] | ListingOffer[] (0 or 1 item) | no ([]) | the offer | — |
| offers[].transaction | enum rent/sale/exchange/other | yes | deal | OLX category path (arenda/prodazha…); Joymee `dealType` `2` → rent only |
| offers[].period | enum hour/night/day/week/month/year | yes | rent period | `pricing.period` / attr `Период аренды` |
| offers[].price | ListingMoney {amount?, currency?: ISO (USD/UZS/EUR/RUB/KZT), raw?, min?, max?} | yes | asking price | OLX `price.regularPrice.{value,currencyCode}` + `priceText`; Joymee `pricing.{price,currency(1=UZS,2=USD),price_from,price_to}`; falls back to `extras.schemaOrg.offers.price/priceCurrency`; unconfirmed 0 → amount null + flag |
| offers[].previousPrice | ListingMoney | yes | earlier price | Joymee `previousPrice` only |
| offers[].negotiable | bool | yes | negotiable | OLX `isNegotiable` / `price.negotiable` |
| offers[].hasCommission | bool | yes | commission | OLX attr `Комиссионные` |
| place | {city?, district?, address?: string, latitude?, longitude?: decimal} | yes | place + map marker | OLX `location.{cityName,districtName}`, `map.{lat,lon}`; Joymee `city`, `district`, `addressLine`, `location.{latitude,longitude}` |
| features[] | {code: string, scope: unit/building/complex/nearby, present: bool (always true)} | no ([]) | amenities | OLX attrs `В квартире есть` (unit), `Рядом есть` (nearby), `Коммуникации` (building) |
| publisher | {accountClass?: business/privateIndividual/other, verified?: bool} | yes | seller class | OLX `isBusiness` or badge attr; Joymee `publisherVerified` (Joymee `advertiserType` rejected) |
| mapping | {sourceSchema, parser?, version} | no | provenance | `extras.source.schema`, `.parserVersion`, `housing-listing@1` |
| evidence[] | {path, sourcePath, raw, method} | no ([]) | per-value provenance | recorded by mapper |
| unknownValues[] | {path, sourcePath, raw, reason} | no ([]) | values it could not map | recorded by mapper |
| qualityFlags[] | string | no ([]) | e.g. `unconfirmedZeroPrice`, `priceAmountConflict`, `floorExceedsBuildingFloors`, `implausibleApartmentArea` | mapper checks |

## Stage 2 · extract-listing@2 answer

`ExtractListingAnswer` (21 top-level fields). Wire: camelCase, string enums (kebab names shown), strict (no unknown members, no numbers as strings). "N" = normalizer, "V" = validation. Every enum value outside the list → N sets `unsure` (else `unknown`, else `null` if nullable) + flag `{field, reason:"value outside the list", proposed}`; list items outside the enum are dropped, duplicates removed; unknown properties removed + flag. A wrong JSON type or missing required field rejects the whole answer (`failed`).

| Field path | Type | Null? | Meaning | After normalizer/validation |
|---|---|---|---|---|
| title | string | no | short title in the post's words | V: trim, clip 200; contact inside → `""` + `contacts` flag |
| categoryPath | string[] | no ([]) | source category path | V: trim, clip 80 each, drop empty, max 6 |
| propertyKind | enum apartment/house/room/bed-space/commercial/land/basement/unsure | yes (null = not an offer) | property kind | V: `unsure` flagged; `basement` without evidenced space.level → `unsure` (or null if invalid); commercial/apartment/house may be rewritten → `basement` by level+title rules |
| invalid | enum not-a-property/multi-listing | yes (null = usable) | why no usable offer | unchanged; when set → price=null, space=null |
| offerType | enum rent/sale/rent-or-sale/exchange/rent-to-own/unsure | no | what is offered | V: `unsure` flagged |
| price | ListingAsk | yes | asking price | V: dropped (null) when invalid set, quote not in title/text/renders or does not state amount (rescued by a single captured listed price with same amount+currency); basis without rate quote → null |
| price.amount | decimal | no | amount as written | — |
| price.currency | enum usd/uzs/unsure | no | currency | V: `unsure` flagged |
| price.period | enum hour/night/day/week/month/year/unsure | yes | rent period | V: `unsure` flagged |
| price.negotiable | bool | no | negotiable | — |
| price.evidence | string | no | verbatim quote | V: replaced by rate quote or captured price render when used |
| price.basis | enum per-square-meter | optional (omitted when null) | rate basis | V: kept only with a rate-per-m² quote |
| item | ListingItem | no (V substitutes all-null if model sent null) | building + unit | — |
| item.propertyType | enum new-build/secondary/unsure | yes | market | V: `unsure` flagged |
| item.buildingType | enum brick/panel/monolithic/block/wooden/unsure | yes | wall material | V: `unsure` flagged |
| item.yearBuilt | int | yes | build year | V: outside 1800–2100 → null |
| item.rooms | int | yes | rooms | V: outside 0–100 → null |
| item.layout | enum separate/adjacent-separate/adjacent/studio/multi-level/penthouse/small-family/unsure | yes | room layout | V: `unsure` flagged |
| item.areaM2 | ListingAreas {total, living, kitchen} | no | areas | — |
| item.areaM2.total | decimal | yes | total m² | V: ≤0 or >1,000,000 → null |
| item.areaM2.living | decimal | yes | living m² | V: same; > total → null + flag |
| item.areaM2.kitchen | decimal | yes | kitchen m² | V: same; > total → null + flag |
| item.floor | int | yes | unit floor | V: outside −5–300 → null; > floors → flag only; set with space.level and >0 → null + flag |
| item.floors | int | yes | building floors | V: outside 1–300 → null |
| item.ceilingM | decimal | yes | ceiling height | V: outside (0, 20] → null |
| item.bathrooms | ListingBathrooms {count, type} | no | bathrooms | — |
| item.bathrooms.count | int | yes | count | V: outside 0–20 → null |
| item.bathrooms.type | enum separate/combined/mixed/unsure | yes | arrangement | V: `unsure` flagged |
| item.renovation | enum shell/rough-finish/needs-renovation/with-renovation/euro/designer/unsure | yes | renovation | V: `unsure` flagged |
| item.building | string | yes | building / complex name | V: clip 80; contact → null + flag |
| space | ListingSpace | optional (omitted when null) | advertised use/level | V (`CheckSpace`): null when invalid; level kept only with quote matching basement/semi-basement words in visible text or a level attribute line; level may be inferred from title; use inferred (residential/commercial/office); residential+commercialKind → commercialKind null + flag; all-null → space omitted |
| space.use | enum residential/commercial/mixed | yes | advertised use | see above |
| space.level | enum basement/semi-basement | yes | below-ground level | see above |
| space.commercialKind | enum office/retail/warehouse/industrial/food-service | yes | commercial subtype | see above |
| space.levelEvidence | string | optional | quote for level | V: null when level null |
| furnished | enum yes/partly/no/unknown/unsure | no | furnished | V: `unsure` flagged |
| apartmentAmenities | enum[] (internet, phone, refrigerator, tv, air-conditioner, cable-tv, washing-machine, kitchen, balcony, dishwasher, smart-home, water-heater, oven, microwave, iron, vacuum-cleaner, wardrobe, bed-linen, elevator, parking-spot, security, generator, gas, central-heating, unsure) | no ([]) | unit amenities | N drops off-list items; V dedup, `unsure` flagged |
| nearbyAmenities | enum[] (hospital, school, playground, kindergarten, bus-stops, park, entertainment, restaurants, parking, supermarket, university, mosque, metro, market, unsure) | no ([]) | nearby | same |
| location | ListingLocation {district, city, address} | no (V substitutes all-null) | where | — |
| location.district | string | yes | district | V: clip 80; contact → null + flag |
| location.city | string | yes | city | V: clip 80; contact → null + flag |
| location.address | string | yes | address | V: clip 160; contact → null + flag |
| landmarks[] | ListingLandmark | no ([]) | named places | V: max 10; dropped without valid name (clip 120, no contact) or verbatim evidence; dedup by (type,name) |
| landmarks[].type | enum residential-complex/massiv/street/metro-station/bazaar/supermarket/shopping-mall/school/kindergarten/university/hospital/park/mosque/intersection/other/unsure | no | kind of place | V: `unsure` flagged |
| landmarks[].name | string | no | name as written | V: clipped |
| landmarks[].evidence | string | no | quote | V: must be in corpus |
| author | ListingAuthor {kind} | no (V: null → kind unknown) | who offers, kind only | — |
| author.kind | enum owner/agent/agency/developer/management-company/unknown/unsure | no | offeror kind | V: `unsure` flagged |
| noAgents | bool | no (false = silent) | refuses agents | unchanged |
| relation | EntityRelation | no (V: null → role unsure) | post-to-entity relation | — |
| relation.role | enum announcement/update/report/mention/unsure | no | what the post does | V: `unsure` flagged; copied to `harvest_post_extractions.role` |
| relation.changes | enum[] dates/place/price/program/registration/deadline/results/status/unsure | no ([]) | what an update changed | V: emptied unless role=update; dedup; `status` added when status set |
| relation.status | enum cancelled/postponed/sold-out/withdrawn | yes | new status (update) | V: null unless role=update; `status` change w/o status → flag. No `unsure` member → N sets null |
| rentalTerms | ListingRentalTerms | yes | rental terms | V: forced null unless offerType=rent AND primary tag domain under `real-estate`; each failing term → `unknown` + flag |
| rentalTerms.{deposit,advanceRent,utilities,minimumStay,commission}.status | enum unknown/absent/present/conflict | no | what the post says | V: failing evidence → unknown; N: minimumStay claim with count ≤0 → unknown, claims [] + flag |
| rentalTerms.*.claims[] | RentalClaim {evidence: string, value: T?} | no ([]) | quote + value (value null for stated absence) | V: quote must be verbatim in title/visible text or attribute lines |
| …deposit.claims[].value | {amount?: decimal, currency?: usd/uzs/unsure, rentMultiple?: decimal} | yes | deposit | unsure currency flagged |
| …advanceRent.claims[].value | {amount?, currency?, rentMultiple?, duration?: {count: decimal, unit: hour/night/day/week/month/year/unsure}} | yes | advance rent | unsure flagged |
| …utilities.claims[].value | {billing: included/separate/partial/unsure} | yes | utilities billing | unsure flagged |
| …minimumStay.claims[].value | {count: decimal, unit: duration unit} | yes | minimum stay | count must be >0 (N) |
| …commission.claims[].value | {amount?, currency?, percent?, rentMultiple?: decimal} | yes | commission | unsure currency flagged |
| acceptedTenants | enum[] family/expats/girls/boys/women/men/students/singles/workers/military/responsible/children/animals/smoking/drinking/unsure | no ([]) | welcomed tenants | N drops off-list; V dedup, unsure flagged |
| excludedTenants | same enum[] | no ([]) | refused tenants | same |
| urgent | bool | no (false = silent) | calls itself urgent | unchanged |
| flags[] | PostTagsFlag {field: string, reason: string, proposed?: string} | no ([]) | model + normalizer + validation flags | N appends repair flags; V appends check flags; truncated to 20 |

Stored row columns (not part of the answer): `revision`, `prompt_version`, `prompt_hash`, `inference_id`, `model`, `role`, `status`, `error`, `attempts`, `content_hash` (32 bytes, title+text hash). `costMicroUsd` is only on the in-memory record/delivery, not stored.

## Stage 2 · prompt input

- `title`: envelope title, trimmed, phone-scrubbed (`[phone]`).
- `text`: envelope text, phone-scrubbed, cut to `MaxTextChars` (6000).
- `sourceCategory`: source tags, else section; `unknown` when empty.
- `language`: `language.code` or `und`.
- `dates`: stated dates only (`role: value[ – end]`), estimated ones excluded; `none` when empty.
- `place`: distinct `location.mentions[].text` joined; `unknown` when none. No geo.
- `prices`: up to 10 `role: amount|min–max|free|raw currency/per`; `none` when empty.
- `postedAt`: `yyyy-MM-dd` or `unknown; first seen yyyy-MM-dd`.
- From post-tags: `entityType`, `domains` (primary first), `about`, `timeframe`, `titleEn`.
- Listing only: `attributes` = `extras.source.fields.attributes` as `label: value` lines (olx/joymee/hata only, string values only, max 40 lines × 200 chars, phone-scrubbed); `section` = catalog section key else pipeline name; `seller` = OLX `business|private|unknown` (isBusiness or badge), Joymee `owner|agent|unknown` (advertiserType 1/2), else empty (HATA gets attributes but no seller).
- NOT rendered: author (name/handle/url), contacts, media, links, geo coordinates, engagement, `extras.listing` (the Stage 1 projection), `extras.schemaOrg`, field sources.
- Quote corpus = scrubbed `title\ntext` (only first `visible` chars count) + rendered prices/dates/place/attributes; a single listed price (role listed, amount>0, no range) can back the answer's price.

## Stage 3 · entity

### 3a. `harvest_entities` row (listing)

| Field | Type | Null? | Meaning | Rule (first-wins, refreshed, computed) |
|---|---|---|---|---|
| id | uuid (v7) | no | entity id | computed at create |
| container_id | uuid | no | tenant/pool | from post |
| entity_type | text `listing` | no | type | constant |
| name | text 1–300 | no | display name | first-wins: answer `title`, else last categoryPath step, else `"Listing"` |
| name_key | text | no | match key | computed from name at create |
| aliases / alias_keys | text[] | no ({}) | other names | not filled by listing path (event-only use) |
| primary_domain | text | yes | taxonomy node | first-wins (`??=`) from post-tags primary |
| facts | jsonb object | no ({}) | merged facts (below) | FillMissing = first non-null wins per leaf; `priceSpread` recomputed |
| status | text active/sold/withdrawn | no (default active) | listing status | set only on an effective `update` whose relation.status is sold-out→sold or withdrawn→withdrawn; never returns to active; merge keeps target's |
| cadence / cadence_confidence | text / numeric | no (unknown / 0) | event cadence | unused for listings |
| first_seen_at / last_seen_at | timestamptz | no | span | refreshed: min post first_seen / max post last_changed |
| merged_into | uuid | yes | merge target | operator merge |

### 3b. `facts` keys (written by `ListingFactsJson`, merged by `FillMissing`)

| Field | Type | Null? | Meaning | Rule |
|---|---|---|---|---|
| title | string | yes | answer title, trimmed | first-wins |
| offerType | string (rent/sale/rent-or-sale/exchange/rent-to-own) | yes (unsure → null) | offer | first-wins; ad with different known value scores 0 |
| categoryPath | string[] | no ([]) | category path | first-wins (an empty array is replaced by a non-empty one) |
| location.district | string | yes | district | first-wins per leaf |
| location.city | string | yes | city | first-wins |
| location.cityKey | string | yes | normalized city key | computed, first-wins |
| item.rooms | int | yes | rooms | first-wins |
| item.areaM2 | decimal (= answer `item.areaM2.total`) | yes | total area | first-wins |
| item.floor | int | yes | floor | first-wins |
| item.floors | int | yes | building floors | first-wins |
| item.building | string | yes | building name | first-wins |
| item.yearBuilt | int | yes | build year | first-wins |
| price | {amount: decimal, currency: USD/UZS/null, period: string/null} | yes (null when no price or rate basis) | first ad's price | first-wins, never refreshed |
| propertyKind | string | absent when null/unsure | property kind | first-wins |
| space | {use?, level?, commercialKind?} | absent when answer has none | advertised space | first-wins per leaf |
| priceSpread[] | {currency, period, min, max: decimal, offers: int} | no ([]) | per (currency, period) band over each author's latest whole-unit offer price | recomputed on every bind and merge |

### 3c. `harvest_entity_relations` (one per post×entity)

| Field | Type | Null? | Meaning | Rule |
|---|---|---|---|---|
| role | text announcement/update/report/mention/unsure | no | effective role | computed: answer mention/unsure kept; else same post/same link/same author → update, else announcement |
| changes | text[] | no ({}) | what changed | computed on update: `price` if offer price differs from previous offer of same post/author, + answer relation.changes, + `status` |
| offer | jsonb {authorKind, authorKey (sha256 of source+author url/handle/name, 32 hex), price {amount, currency, period, basis?} or null, link, sourceId, source, externalKey, firstSeenAt} | yes (null for mention/unsure) | this ad's offer | refreshed per post (replaced on re-resolve) |
| confidence | numeric 0–1 | no | match score | computed (1 for create/linked) |
| content_hash, use_case, occurrence_id (null for listings) | | | | |

Merge rules: same post binding or same `(source_id, external_key)` → that entity (update). Else candidates by offerType + city key in container, same tier-1 domain, not kept apart; `ListingIdentity.Score`: any differing known offerType/categoryPath(non-prefix)/city/district/rooms/area(>5%)/floor/floors/building/yearBuilt → 0; weights area .3, district .2, rooms .2, price band .15, building .15, floor .1, yearBuilt .1, city .05, categoryPath .05, floors .05; price outside 20% band −0.2; same author +0.2. Best < 0.75 (≥ floor 0.5) → weak-match flag; two within 0.05 → ambiguous flag; < 0.5 → create. Operator merge: FillMissing facts into target, recompute priceSpread.

### 3d. Reads `api/entities` (types from `Abstractions/Entities`)

- `GET api/entities` → `EntitySummaryModel[]`: id uuid, containerId uuid, entityType string, name string, aliases string[], primaryDomain string?, status string, cadence string, score decimal?, years `EntityYearSummaryModel[]` {year int, occurrences long, predicted bool, posts long}, predicted DateOnly?, occurrences long, posts long, sources long, lastSeenAtUtc DateTimeOffset.
- `GET api/entities/{id}` → `EntityTimelineModel`: id, requestedId uuid?, containerId, entityType, name, aliases, primaryDomain?, status, cadence, cadenceConfidence decimal, firstSeenAtUtc, lastSeenAtUtc, posts long, sources long, years `EntityTimelineYearModel[]` {year, occurrences `OccurrenceModel[]`, posts}.
- `GET api/entities/{id}/posts` → `CursorPage<EntityPostModel>`: postId, role, changes string[], occurrenceId?, year int, title?, link?, sourceId?, source?, postedAt string?, firstSeenAtUtc, boundAtUtc.
- `calendar` → `EntityCalendarEntryModel` (events); `events` → `CursorPage<EntityEvent>` change feed.
- None of these carries `facts`, `priceSpread` or the relation `offer`; only `IEntityBroker.ShowAsync` (`EntityModel.Facts` jsonb, relation `Offer` jsonb) via CLI `entities show`.

## Gaps

- **Two parallel listing schemas, never reconciled**: Stage 1 `wow2.listing.v1` (rules, OLX/Joymee only) is neither shown to the model nor read by entities; entity facts come only from the AI answer. Enums differ for the same concept: property kind (12 vs 8 values, `basement`/`bed-space` vs `villa`/`parking`), renovation/finishing (2 enums vs 1), building material (`monolith/wood` vs `monolithic/wooden`), layout (layout+connectivity vs one enum), currency (ISO USD/UZS/EUR/RUB/KZT vs `usd/uzs/unsure` vs entity `USD/UZS`), market (`newBuild` vs `new-build`).
- **AI answer never lands on the post**: `PostExtractionOverlay` is event-only; listing answer lives only in `harvest_post_extractions.answer` and the `post.extracted` `extras.listingAi` copy. `harvest_posts.base` stays rules-only.
- **Entity drops most of the answer**: furnished, amenities (both lists), landmarks, rentalTerms, tenant lists, noAgents, urgent, invalid, location.address, item.{propertyType, buildingType, layout, areaM2.living/kitchen, ceilingM, bathrooms, renovation}, price.negotiable, author.kind (only in offer). And `api/entities` exposes no facts at all.
- **Geo and media lost after Stage 1**: envelope `location.geo` and projection `place.latitude/longitude` are never in the prompt, answer or entity; media/links never reach the entity (only `offer.link`).
- **Stale first-wins facts**: `facts.price`, `title`, `item.*`, `location.*` are FillMissing (first non-null wins), so a later price change or a corrected area never refreshes them; only `priceSpread` and per-relation `offer.price` follow updates. `status` can go active→sold/withdrawn but never back.
- **Same key, different type**: answer `item.areaM2` is `{total, living, kitchen}`; entity `facts.item.areaM2` is a number (total). Answer `item.floors` vs projection `unit.buildingFloors`; answer `location` vs projection `place` vs envelope `location`.
- **Nullability inconsistency**: unknown is expressed as `null` (nullable picks), `unsure` (unreadable), `unknown` (furnished, author.kind, rental status), `false` (noAgents, urgent: silence = no), `[]` (lists), and omitted (space, price.basis). Entity collapses `unsure` → null (offerType, currency, period) but omits `propertyKind` entirely when null or unsure. `relation.status` has no `unsure`, so an off-list value silently becomes null.
- **Three unreconciled seller/author signals**: projection `publisher.accountClass` (business/privateIndividual), prompt `seller` (business/private or owner/agent), answer `author.kind` (owner/agent/agency/…); entity `offer.authorKey` is hashed from the envelope author, not the answer. HATA ads get `attributes` but no `seller` and no projection.
- **Price shape drift**: envelope `PostPrice` (amount/min/max nullable, currency free string, `per` string), projection `ListingMoney` (nullable amount, min/max, raw), answer `ListingAsk` (amount required, no range, quote required, null when quote fails or `invalid` set), entity price `{amount, currency, period}` (rate-basis prices excluded from facts and spread). A range price in Stage 1 cannot survive to the entity.
- **Flags duplicated and truncated**: answer `flags` is stored inside `answer` jsonb and again in `harvest_post_extractions.flags`; capped at 20, so later validation flags can be cut; envelope `flags` (strings) and projection `qualityFlags` (strings) use a different shape from answer flags `{field, reason, proposed}`.

## Evidence

- Envelope fields/types: `Abstractions/Extraction/PostEnvelope.cs:8-73`; schema names `Abstractions/Extraction/PostEnvelopeConstants.cs:7-13`; sub-records `PostAuthor.cs:4-13`, `PostTimestamp.cs:4-13`, `PostLanguage.cs:4-16`, `PostMedia.cs:6-29`, `PostLink.cs:4-13`, `PostLocation.cs:4-10`, `LocationMention.cs:4-13`, `GeoPoint.cs:4-10`, `PostPrice.cs:4-31`, `PostDate.cs:4-32`, `PostContact.cs:4-13`, `PostTag.cs:4-16`, `PostEngagement.cs:4-19`, `FieldSource.cs:4-10`, `PostClassification.cs:10-25`, `ExtractionStamp.cs:4-16`, `AiStamp.cs:4-16`.
- Envelope filling: `Module/Extraction/RulesPostExtractor.cs:22-158` (title/text 29-32; author 68-77, 85-86, 115-118; prices 78-99, 123-127; contacts 132-138; postedAt 139-141; stamp 154; projection 158); doc `Module/Extraction/extraction.md:5-47`.
- Listing projection records: `Abstractions/Extraction/ListingProjection.cs:10-42, 84-175`; enums `Abstractions/Extraction/ListingEnums.cs:4-201`.
- Mapper: gate `Module/Extraction/ListingSchemaMapper.cs:37-56`; OLX 58-148; Joymee 150-192; price 194-260; period 262-266; route kinds 270-293; currency 295-303; features `ListingSchemaMapper.Values.cs:240-271, 342-355`; place 207-225; quality checks 230-237.
- Answer types: `Module/PostExtraction/ListingAnswer.cs:38-351`; relation 210-225 and flags `Module/Tagging/PostTagsDefinition.cs:84` (`PostTagsFlag`); rental terms `Module/PostExtraction/RentalTerms.cs:25-52`; wire options `RentalTerms.cs:13-21`.
- Normalizer: `Module/PostExtraction/AnswerNormalizer.cs:8-60` (rules), minimumStay 62-80; parse `PostExtractionDefinitions.cs:70-83`; doc `post-extraction.md:42-48`.
- Validation: `Module/PostExtraction/PostExtractionValidation.cs:189-263` (listing), price 266-296, item 300-331, picks 334-339, relation 472-487, text/contact 506-518, limits 30-31; space/kind `PostExtractionValidation.ListingSpace.cs:16-104`; terms `RentalTermEvidence.Listing.cs:22-36`.
- Prompt variables: `Module/PostExtraction/PostExtractionContent.cs:64-122` (corpus 64-74), attributes 126-147, seller 154-175; `PostExtractionDefinitions.cs:26-49`; renders `Module/Tagging/PostTagsContent.cs:59-93`; `MaxTextChars` `PostExtractionOptions.cs:21`; section `PostSections.cs:16-42`.
- Overlay (event-only): `Module/PostExtraction/PostExtractionOverlay.cs:39-59`, applied `Module/Posts/ModulePostBroker.Query.cs:178`; listing delivery `ListingAiExtras.cs:14-33`, `Module/Posts/ModulePostBroker.Extraction.cs:39`; projection on read `ModulePostBroker.Query.cs:112`.
- Storage: `harvest_link_readings` `Migrations/001-baseline/Apply.sql:656-673`, write `Module/Posts/ModulePostBroker.cs:122-130`; `harvest_posts.base` `001-baseline/Apply.sql:529-558`, insert `ModulePostBroker.cs:70-73`; `harvest_post_extractions` `Migrations/013-post-extractions/Apply.sql:6-35`, write `Module/PostExtraction/PostExtractionStore.cs:134-140`; `harvest_entities`/relations/flags `Migrations/014-entities/Apply.sql:5-140`; events `015-entity-events/Apply.sql:7`.
- Entity listing resolve: `Module/Entities/EntityResolver.cs:219-312`; facts 590-652; offer 654-664; price 666-677; spread 679-694; currency/period 699-707; new entity 515-523; FillMissing `Module/Entities/EntityRows.cs:204-218`; Seen 65-71; author key `Module/Entities/EntityStore.cs:33-62`; identity `Module/Entities/ListingIdentity.cs:1-60`; merge `Module/Entities/EntityBroker.cs:188-192`; docs `Module/Entities/entities.md:35-46`, `../../development/entities.md:76-101`.
- Reads: `Abstractions/Entities/IEntitiesBroker.cs:23-66`; `EntitySummaryModel.cs:4-50`, `EntityTimelineModel.cs:4-49`, `EntityPostModel.cs:5-42`, `OccurrenceModel.cs:4-31`; facts only on `Module/Entities/IEntityBroker.cs:133-176` (`EntityModel.Facts`), relation `Offer` line 235.
