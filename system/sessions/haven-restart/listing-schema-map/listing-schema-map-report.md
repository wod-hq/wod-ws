# Listing schema map — report

*Checked 2026-11-27 against the harvest working tree (another lane's uncommitted work included). Examples come from the
synthetic unit-test fixtures; no saved live pages exist.*

Source notes, with `file:line` evidence for every row: `research/lsm-{olx,birbir,joymee,domtut,hata,pipeline}.md`.
The PDF `listing-schema-map.pdf` summarises this report and those notes.

## Summary

- Five listing sources feed SCFD: OLX, BirBir, Joymee, Domtut, Hata. Their readers fill 169 source fields.
- A listing passes three schemas after the reader: the rules projection `wow2.listing.v1`, the AI answer
  `extract-listing@2`, and the entity's `facts`. The entity reads only the AI answer.
- Only OLX and Joymee have a rules mapping. Only OLX, Joymee and Hata show their attributes to the AI.
- So many structured source facts never reach the entity. BirBir's area, rooms, floor and floors are typed and stored,
  then dropped. OLX's district, every map point and every photo stop before the entity.
- The entity keeps about 16 of the answer's 64 field paths, first-wins, and the read API returns none of them.
- Proposal: one listing schema `wow2.listing.v2` (below) that rules and AI both fill, stored as the entity's facts, with
  the source's own values winning over the AI and a stage recorded per field.

## Pipeline today

| Stage | Schema | Stored in | Notes |
|---|---|---|---|
| Reader | `{site}.ad.v1` envelope (`olx.ad.v1`, `birbir.ad.v1`, `joymee.ad.v1`, `domtut.ad.v1`, `hata.ad.v1`) | `Capture.Structured[1].sourceFields`, copied to `extras.source` | per-site names and types; a reader-built schema.org `Product` beside it |
| Rules | `wow2.post.v1` envelope (21 fields) + `wow2.listing.v1` projection (33 fields, OLX and Joymee only) | `harvest_link_readings.fields`, `harvest_posts.base` | the projection is never shown to the AI and never read by the entity |
| AI | `extract-listing@2` answer (21 top-level, 64 paths; v3 adds 10) | `harvest_post_extractions.answer` | sees title, text (6000 chars), prices, place, section, and attributes + seller for OLX, Joymee, Hata only |
| Entity | `harvest_entities` row + `facts` jsonb (16 keys) | `harvest_entities`, `harvest_entity_relations.offer` | first non-null wins per leaf; `api/entities` returns no facts |

What the AI never sees: author name, contacts, media, links, map points, engagement, the `wow2.listing.v1` projection,
schema.org extras, field sources, and Domtut's and BirBir's attributes.

## Coverage matrix

Codes: `AI+R` the AI sees a structured line and rules map it too · `AI` the AI sees a structured line · `R` rules
projection only (the AI and the entity never get it) · `S` stored in the envelope only · `T` text only (the site gives no
structured value; the AI reads the description) · `—` not on this site. `*` = only when the site's grid shows that label.

| Field | OLX | BirBir | Joymee | Domtut | Hata |
|---|---|---|---|---|---|
| price amount, currency | AI+R | AI | AI+R | AI (a "from" range) | AI |
| rent period | AI+R (`Период аренды`) | T | T | — | T |
| negotiable | R | T | T | S (price on request) | T |
| offer type | R (category) + section | S (route constant) + section | AI+R | section | AI (reader constant) |
| property kind | R (category) + section | S (route constant) + section | AI+R | T (a ЖК title) | AI (reader constant) |
| rooms | AI+R | S | AI+R | S (per layout) | AI |
| total area | AI+R | S | AI+R | S (per layout, "от 67 м²") | AI |
| living, kitchen area | AI+R | T | T | — | T |
| floor | AI+R | S | AI+R | — | AI |
| building floors | AI+R | S | AI+R | S | AI* |
| year built | AI+R | T | T | S (completion date) | S |
| building material | AI+R | T | T | T | AI* |
| renovation | AI+R | T | S (repair code) | S | AI* |
| furnished | AI+R | T | T | — | AI* |
| unit amenities | AI+R | T | T | S (lifts) | AI* |
| nearby amenities | AI+R | T | T | S | T |
| city | AI+R | AI | R | AI | AI |
| district | R | AI (location label) | R | AI | AI |
| address, street | AI (`pathName`) | S | R | AI | AI |
| map point | R | — | R | S | S |
| metro, landmarks | T | AI (location label) | T | S (`Метро` with distance) | T |
| seller class | AI+R (badge) | S (name only) | AI (`advertiserType`) | S (developer line) | — |
| photos | S | S | S | S | S |
| published at | S (prompt context) | S (sometimes) | S (prompt context) | — | — |

## Final schema — `wow2.listing.v2` (proposal)

One listing schema after all processing: the reader's envelope, rules, the AI answer, the entity merge and the Places
step. It replaces `wow2.listing.v1` and the entity's 16-key `facts`. Stored as the listing entity's `facts` (typed
columns for id, status and seen times). REMI's own computations (USD price, monthly rent, inferred material) stay in REMI.

Filled by: `src` the source's structured value through a rules mapping · `ai` the extract-listing answer · `src>ai`
source first, the AI fills the gap, a disagreement is a flag · `calc` SCFD computes it · `places` the Places step ·
`entity` the entity layer. Null rule: `null` = not stated; lists are never null (`[]`); booleans marked "signal" are
never null (`false` = the post is silent).

### Identity and lifecycle

| Field | Type | Null? | Filled by | Holds |
|---|---|---|---|---|
| `schema` | string | never | calc | `wow2.listing.v2` |
| `id` | uuid | never | entity | the listing entity's id; a merged id reads as its survivor |
| `status` | enum `active` · `gone` · `sold` · `withdrawn` | never | entity | `gone` when every bound post is gone; `sold`/`withdrawn` from an update post |
| `firstSeenAt` | timestamptz | never | entity | earliest sighting across bound posts |
| `lastSeenAt` | timestamptz | never | entity | latest sighting of any live post |
| `lastChangedAt` | timestamptz | never | entity | the last time any fact value changed |
| `publishedAt` | timestamptz | null | src | earliest publish time a source states (OLX, Joymee, BirBir; Domtut and Hata state none) |
| `posts[]` | array of `{postId, source, externalKey, url, live, firstSeenAt, lastSeenAt, authorKey}` | never (`[]`) | entity | one row per bound ad, across sites and authors |

### Text

| Field | Type | Null? | Filled by | Holds |
|---|---|---|---|---|
| `title` | string ≤200 | never | ai>src | the newest live post's title, contacts scrubbed |
| `titleEn` | string | null | ai | English title from the post-tags pass |
| `description` | string | null | src | the newest live post's text, phones scrubbed, for display and search |
| `language` | string, BCP 47 with script | null | src | `ru`, `uz-Latn`, `uz-Cyrl` |
| `categoryPath` | string[] ≤6 | never (`[]`) | src | the site's category path |

### Offer

| Field | Type | Null? | Filled by | Holds |
|---|---|---|---|---|
| `offer.type` | enum `rent` · `sale` · `rent-or-sale` · `exchange` · `rent-to-own` | null | src>ai | what is offered |
| `offer.price.amount` | decimal | null | src>ai | the asking amount as published |
| `offer.price.min` | decimal | null | src | lower bound of a "from" or range price |
| `offer.price.max` | decimal | null | src | upper bound of a range price |
| `offer.price.currency` | enum ISO 4217 `USD` · `UZS` · `EUR` · `RUB` | null | src>ai | currency as published |
| `offer.price.period` | enum `hour` · `night` · `day` · `week` · `month` · `year` | null | src>ai | rent period; null for a sale |
| `offer.price.basis` | enum `whole` · `per-m2` · `per-person` · `per-sotka` | never (`whole`) | ai | what one amount buys |
| `offer.price.negotiable` | bool | null | src>ai | stated negotiable or fixed; null when silent |
| `offer.price.onRequest` | bool | never (`false`) | src | the site shows "price on request" |
| `offer.price.previousAmount` | decimal | null | src | an earlier price the site shows |
| `offer.price.evidence` | string | null | ai | verbatim quote behind an AI-read price |
| `offer.priceSpread[]` | array of `{currency, period, min, max, offers}` | never (`[]`) | calc | per band, over each author's latest whole-unit price |
| `offer.terms.{deposit, advanceRent, utilities, minimumStay, commission}` | object `{status: present · absent · conflict, value, evidence}` | null per term | ai (OLX commission: src) | what the post states about each term; null = not stated |

### Property (the building)

| Field | Type | Null? | Filled by | Holds |
|---|---|---|---|---|
| `property.kind` | enum `apartment` · `house` · `room` · `bed-space` · `commercial` · `land` · `basement` | null | src>ai | the kind of property |
| `property.use` | enum `residential` · `commercial` · `mixed` | null | ai | advertised use |
| `property.level` | enum `basement` · `semi-basement` | null | ai | a below-ground unit |
| `property.commercialKind` | enum `office` · `retail` · `warehouse` · `industrial` · `food-service` | null | ai | commercial subtype |
| `property.market` | enum `new-build` · `secondary` | null | src>ai | new-build or resale |
| `property.buildingType` | enum `brick` · `panel` · `monolithic` · `block` · `wooden` | null | src>ai | wall material |
| `property.series` | enum `khrushchevka` · `stalinka` · `czech` · `improved` · `other` | null | ai | a named Soviet series |
| `property.yearBuilt` | int | null | src>ai | build year, or a range's start |
| `property.yearBuiltEnd` | int | null | src>ai | a range's end, or "before YYYY" |
| `property.completion` | date, month precision | null | src | handover date of a new build |
| `property.building` | string ≤80 | null | src>ai | complex or building name as written |
| `property.floors` | int | null | src>ai | storeys in the building; a house's storeys too |

### Unit

| Field | Type | Null? | Filled by | Holds |
|---|---|---|---|---|
| `unit.rooms` | int | null | src>ai | room count |
| `unit.layout` | enum `separate` · `adjacent-separate` · `adjacent` · `studio` · `multi-level` · `penthouse` · `small-family` | null | src>ai | room layout |
| `unit.areaM2.total` | decimal | null | src>ai | total area, m² |
| `unit.areaM2.living` | decimal | null | src>ai | living area, m² |
| `unit.areaM2.kitchen` | decimal | null | src>ai | kitchen area, m² |
| `unit.lotAreaM2` | decimal | null | src>ai | lot area in m² (sotka ×100, hectare ×10,000) |
| `unit.floor` | int | null | src>ai | the unit's floor |
| `unit.ceilingM` | decimal | null | src>ai | ceiling height, m |
| `unit.bathrooms.count` | int | null | src>ai | bathroom count |
| `unit.bathrooms.type` | enum `separate` · `combined` · `mixed` | null | src>ai | bathroom arrangement |
| `unit.renovation` | enum `shell` · `rough-finish` · `needs-renovation` · `with-renovation` · `euro` · `designer` | null | src>ai | condition |
| `unit.furnished` | enum `yes` · `partly` · `no` | null | src>ai | furnishing |

### Features

| Field | Type | Null? | Filled by | Holds |
|---|---|---|---|---|
| `features.unit[]` | enum[] (24 slugs) | never (`[]`) | src>ai | what the unit has |
| `features.building[]` | enum[] `gas` · `water` · `electricity` · `heating` · `sewerage` | never (`[]`) | src | building utilities (OLX `Коммуникации`) |
| `features.nearby[]` | enum[] (14 slugs) | never (`[]`) | src>ai | what is nearby |

### Location

| Field | Type | Null? | Filled by | Holds |
|---|---|---|---|---|
| `location.region` | string | null | src>ai | region as written |
| `location.city` | string | null | src>ai | city as written |
| `location.district` | string | null | src>ai | district as written |
| `location.address` | string | null | src>ai | street address as written |
| `location.regionId` · `cityId` · `districtId` · `metroId` | uuid, FK to `harvest_places` | null | places | the bound place ids |
| `location.point` | `{lat, lon}` | null | src, else places | the listing's map point |
| `location.pointMethod` | enum `source-map` · `landmark` · `trilateration` · `district-centroid` | null | places | how the point was found |
| `location.landmarks[]` | array ≤10 of `{type, name, placeId, distance{value, unit}}` | never (`[]`) | ai + places | named places the post mentions, bound when matched |

### Author, signals, tenants

| Field | Type | Null? | Filled by | Holds |
|---|---|---|---|---|
| `author.kind` | enum `owner` · `agent` · `agency` · `developer` · `management-company` | null | ai | who offers, by the post's words |
| `author.accountClass` | enum `business` · `private` | null | src | the site's seller badge |
| `author.verified` | bool | null | src | the site's verification mark |
| `author.key` | string, 32 hex | null | calc | hash of source + seller handle; no name or phone |
| `signals.noAgents` | bool (signal) | never | ai | the post refuses agents |
| `signals.urgent` | bool (signal) | never | ai | the post calls itself urgent |
| `tenants.accepted[]` | enum[] (15 slugs) | never (`[]`) | ai | tenants the post welcomes |
| `tenants.excluded[]` | enum[] (15 slugs) | never (`[]`) | ai | tenants the post refuses |

### Media, quality, provenance

| Field | Type | Null? | Filled by | Holds |
|---|---|---|---|---|
| `media[]` | array of `{url, fileRef, position, width, height}` | never (`[]`) | src | photos; `fileRef` once Files copied them |
| `quality.invalid` | enum `not-a-property` · `multi-listing` | null | ai | why the post is not a usable offer |
| `quality.flags[]` | array of `{field, reason, proposed, stage}` | never (`[]`) | all | data-quality notes from every stage, uncapped |
| `provenance` | map field path → `{stage: src · ai · calc · places, postId, version}` | never (`{}`) | entity | where each value came from |

## Improvements, ranked

1. **One listing schema, two fillers.** Today one listing has three shapes (`wow2.listing.v1`, the AI answer, the entity
   facts) with different enums, and the entity reads only the AI answer. → `wow2.listing.v2` above: the rules mapping
   writes what the source states, the AI fills the rest, the entity stores the result. `wow2.listing.v1` retires.
2. **The source's own values win.** Rooms, area, floor, price and district that a site states structured come in by
   rules with stage `src`. The AI fills gaps only, and a disagreement becomes a flag, never an overwrite.
3. **Stop dropping structured data.** BirBir area, rooms, floor, floors; Domtut floors, renovation, metro distance,
   completion, layouts; Hata year built; OLX district, map point and `params`; Joymee repair code and map point. → a
   rules branch for all five sources; the AI sees `attributes` for every listing source, not a hard-coded three; OLX's
   `place` render includes the district.
4. **Section facts, not fake attributes.** Hata and Joymee inject `Тип сделки: Долгосрочная аренда` as page attributes;
   BirBir's `transaction: rent` is stored only. No source emits a rent period, and the mapper reads `pricing.period` and
   `isNegotiable`, which no reader writes. → each source section declares `offer.type`, `property.kind` and the period
   (long-term rent → `month`) once, with stage `src`.
5. **One way to say unknown.** Five spellings today: `null`, `unsure`, `unknown`, `false`, `[]`; the entity omits
   `propertyKind` when unsure. → `null` = not stated; lists never null; `unsure` stays inside the AI answer and becomes
   `null` + a flag; booleans split into facts (nullable) and signals (`false` = silent).
6. **One enum set.** Currency is ISO in the envelope, `usd` in the answer, `USD` in the entity; `monolith` vs
   `monolithic`; `newBuild` vs `new-build`; 12 property kinds vs 8. → kebab-case enums from v3, ISO 4217 currency, one
   kind list.
7. **A price shape for every case.** Domtut's "from" price, Joymee's range and previous price, price on request and
   per-m² rates are lost on the way to the entity. → `offer.price` with `min`, `max`, `onRequest`, `previousAmount`,
   `basis`.
8. **Keep map points and photos.** Four of five sources give a map point or coordinates; none reach the entity. Photos
   stop at the post. → `location.point` with `pointMethod: source-map`, which beats trilateration; `media[]` with Files
   refs.
9. **The entity holds the full listing, refreshed.** First-wins facts mean a price change never lands; most fields are
   dropped; the read API returns no facts. → the newest live post wins per field (a source value beats an AI value),
   status `gone`, facts in `api/entities`. (Open ask, 2026-11-26.)
10. **A stage on every value.** The entity records no provenance. → `provenance` per field path: stage, post, version. It
    lets REMI trust `src` over `ai`, and a prompt change re-runs only AI-filled fields.
11. **Domtut is a complex, not a listing.** One page is a ЖК with layouts and a "from" price. → either a `development`
    entity with `layouts[]` (rooms, area from, price from) linked from `property.building`, or Domtut stays out of
    market numbers. Needs the developer's call.
12. **Small fixes.** Locale without a script subtag (OLX, BirBir) or null (Joymee); flags cut at 20 and kept in three
    shapes; BirBir's doc says 30 images, the code keeps 32; Hata's description loses its line breaks.

## Decisions this needs

- Adopt `wow2.listing.v2` as the one listing schema, stored as the entity's facts
- Source values win over AI values, and a disagreement is a flag
- Domtut: a `development` entity with layouts, or out of market numbers
- The entity fix: full listing in facts, newest live post wins, status `gone`, no projection table (open since
  2026-11-26)
