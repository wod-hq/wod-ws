# extract-listing v3 answer schema

This file gives the `extract-listing@3` answer that SCFD's Layer 2 extraction produces for one listing post. It folds in
every property, offer, terms, location and data-quality field the old Haven classifier captured. SCFD harvests the
listing's facts in one pass. REMI (real-estate market intelligence) reads SCFD's listing entities and does every
computation and classification on top of them. The v2 baseline is `ListingAnswer.cs` and `extraction.md` § Answers in
`wow-two-sdk-beta.harvest`. Haven's side is `classify-prompt.md`, `ClassificationOutputSchema.cs` and the Haven
`listings*` tables.

## Summary

- v3 only adds to v2: 10 fields added, 3 changed, none removed. Every v2 name and shape stays, so the entity layer's
  `ListingFactsJson` (`EntityResolver.cs`) and the delivered `extras.listingAi` read v3 answers without a change.
- Each Haven field that describes the property, the offer, its terms, the location or the data quality has a home. Most
  already sit in v2. The rest are added: `item.yearBuiltEnd`, `item.series`, `location.region`, `landmarks[].distance`
  and the `fieldEvidence` quotes. Any other Haven field appears under `## Out of the schema` with its reason.
- Not limited to apartments: `item.lotArea` (houses and land) and the `price.basis` members `per-person` and `per-sotka`
  are new. `rentalTerms` now covers every offer type, so a sale's commission has a field. The prompt stops rejecting
  houses, commercial space and land, which Haven marked `notAProperty`.
- Location comes out as signals for the location resolver. `location.{region, city, district}` and
  `landmarks[{type, name, evidence}]` map 1:1 onto Haven.Location's `(Type, Value, RawValue)`. `landmarks[].type` now
  uses 28 more `landmark_types` seed slugs. SCFD's location step binds district and metro ids: Haven.Location becomes
  an SCFD component (developer, 2026-11-26). The model never outputs an id, a coordinate or a confidence.
- Facts only. Haven's inferences move to REMI: rent or sale from the price level, a default monthly period, a default
  one-month deposit, material and ceiling height from a Soviet series name, and two bathrooms from "раздельный". The
  model records only what the post states, such as `item.series` or a `null` period.
- Haven's confidence numbers and its `listingTypeSignals` / `contactTypeSignals` become verbatim `fieldEvidence` quotes
  that SCFD checks like every other quote.
- No contacts, as in v2: no name, phone, username or account registration date. Haven's `authorName`, `phoneNumbers`,
  `authorRegisteredAt` and `listing_phones` stay out.
- Source notes (from the brief's stop rule):
  - The resolver's signal kinds are snake_case (`metro_station`, `residential_complex`, `SignalVocabularyConstants.cs`).
    Landmark slugs and Haven's classifier output are kebab-case (`metro-station`). Haven sent kebab kinds, so the
    preferred-type boost never applied to metro stations or complexes. v3 sends the kebab slugs. When the component
    moves into SCFD, its `PreferredTypes` keys should switch to kebab-case.
  - The v2 records live in `ListingAnswer.cs`. `PostExtractionDefinitions.cs` only builds the schema from them.
  - `ClassificationRulesProvider.cs` holds only the candidate time window, not extraction rules. Nothing from it
    belongs in this schema.
  - The brief put district and metro binding in REMI. The 2026-11-26 correction moves it to SCFD's location step, and
    this file follows the correction.

## Fields

Status: `kept` means same name and shape as v2. `added` is new in v3. `changed` keeps the name but widens an enum or a
gate. Haven names refer to `ClassificationOutputSchema.cs` unless the row says otherwise.

| Field | Type and enum | Status | Origin | REMI use |
|---|---|---|---|---|
| `title` | string | kept | v2 | display, search |
| `categoryPath` | string[] (≤6) | kept | v2 | source segment; entity dedup facts |
| `propertyKind` | `apartment` · `house` · `room` · `bed-space` · `commercial` · `land` · `basement` · `unsure` · null | kept | v2 (Haven took apartments only) | market segment |
| `invalid` | `not-a-property` · `multi-listing` · null | kept | v2 · Haven `invalidReason` (`notAProperty`, `multiListingCatalog`) | excludes the post from market numbers |
| `offerType` | `rent` · `sale` · `rent-or-sale` · `exchange` · `rent-to-own` · `unsure` | kept | v2 · Haven `listingType` (`unresolved` becomes `unsure`) | rent and sale markets |
| `space.use` | `residential` · `commercial` · `mixed` · null (block optional) | kept | v2 | commercial segment |
| `space.level` | `basement` · `semi-basement` · null | kept | v2 | below-ground discount |
| `space.commercialKind` | `office` · `retail` · `warehouse` · `industrial` · `food-service` · null | kept | v2 | commercial segment |
| `space.levelEvidence` | string, optional | kept | v2 | audit |
| `price` | object · null | kept | v2 | headline price input |
| `price.amount` | number | kept | v2 · Haven `priceAmount` | REMI converts to the headline USD price |
| `price.currency` | `usd` · `uzs` · `unsure` | kept | v2 · Haven `priceCurrency` | USD conversion |
| `price.period` | `hour` · `night` · `day` · `week` · `month` · `year` · `unsure` · null | kept | v2 · Haven `pricePeriod` (`total` is null for a sale; no default `monthly`) | monthly-rent normalization; REMI fills a missing rent period |
| `price.negotiable` | boolean | kept | v2 · Haven `priceIsNegotiable` | negotiation share |
| `price.evidence` | string, verbatim | kept | v2 | audit |
| `price.basis` | `per-square-meter` · `per-person` · `per-sotka`, optional | changed: adds `per-person`, `per-sotka` | v2 · Haven flag `price_is_per_person_not_per_apartment` | keeps rate prices out of whole-unit spreads; converts to a unit price |
| `item.propertyType` | `new-build` · `secondary` · `unsure` · null | kept | v2 · Haven `propertyType` | new-build vs resale market |
| `item.buildingType` | `brick` · `panel` · `monolithic` · `block` · `wooden` · `unsure` · null | kept | v2 · Haven `buildingType` | building segment |
| `item.series` | `khrushchevka` · `stalinka` · `czech` · `improved` · `other` · `unsure` · null | added | Haven prompt rule on хрущёвка / сталинка / чешка / улучшенка, which set `buildingType`, ceiling and `layout` | REMI infers material, era and ceiling |
| `item.yearBuilt` | integer · null | kept | v2 · Haven `yearBuilt` | building age |
| `item.yearBuiltEnd` | integer · null | added | Haven `yearBuiltEnd` | age band for a range or a "before YYYY" year |
| `item.rooms` | integer · null | kept | v2 · Haven `rooms` | segment; dedup |
| `item.layout` | `separate` · `adjacent-separate` · `adjacent` · `studio` · `multi-level` · `penthouse` · `small-family` · `unsure` · null; apartments and rooms only | kept | v2 · Haven `layout` | segment |
| `item.areaM2.total` | number · null | kept | v2 · Haven `totalAreaM2` | price per m²; dedup |
| `item.areaM2.living` | number · null | kept | v2 · Haven `livingAreaM2` | unit profile |
| `item.areaM2.kitchen` | number · null | kept | v2 · Haven `kitchenAreaM2` | unit profile |
| `item.lotArea` | `{value, unit: m2 · sotka · hectare · unsure}` · null; houses and land | added | new: Haven covered apartments only; `wow2.listing.v1` already has `LotAreaM2` for structured lots | land price per sotka; house segment |
| `item.floor` | integer · null; a unit in a building | kept | v2 · Haven `floor` | floor premium; dedup |
| `item.floors` | integer · null; a house's storeys too | kept | v2 · Haven `totalFloors` | building height |
| `item.ceilingM` | number · null | kept | v2 · Haven `ceilingHeightM` | unit profile |
| `item.bathrooms.count` | integer · null | kept | v2 · Haven `bathroomsCount` (no longer inferred from the type) | unit profile |
| `item.bathrooms.type` | `separate` · `combined` · `mixed` · `unsure` · null | kept | v2 · Haven `bathroomType` | unit profile |
| `item.renovation` | `shell` · `rough-finish` · `needs-renovation` · `with-renovation` · `euro` · `designer` · `unsure` · null | kept | v2 · Haven `renovation` | condition segment |
| `item.building` | string · null | kept | v2 (Haven kept ЖК names only as location signals) | complex-level stats; dedup |
| `furnished` | `yes` · `partly` · `no` · `unknown` · `unsure` | kept | v2 · Haven `isFurnished` | rent segment |
| `apartmentAmenities` | 24 slugs + `unsure`; any unit kind | kept | v2 · Haven `apartmentAmenities` | feature filters |
| `nearbyAmenities` | 14 slugs + `unsure` | kept | v2 · Haven `nearbyAmenities` (also reads unnamed text mentions now) | neighborhood profile |
| `location.region` | string · null, as written | added | Haven mandatory `region` signal (OLX `region`) | SCFD location step: signal `region`; REMI region filter |
| `location.city` | string · null, as written | kept | v2 | SCFD location step: signal `city`; dedup |
| `location.district` | string · null, as written | kept | v2 · Haven `subregion` and `district` signals | SCFD location step: signal `district`, bound to `DistrictId`; dedup |
| `location.address` | string · null, as written | kept | v2 | display only; its street goes to `landmarks` as `street` |
| `landmarks` | array ≤10 of `{type, name, evidence, distance}` | kept | v2 · Haven `locationSignals` | SCFD location step: one resolver signal each, so `MetroId`, `DistrictId` and lat/lon land on the entity; REMI reads the bound ids |
| `landmarks[].type` | 44 values: v2's 16 plus 28 seed slugs (below) | changed: 28 slugs added | v2 · Haven `signalType` · `landmark_types` seed `007-landmark-types.json` | resolver `Type` |
| `landmarks[].name` | string, as written, type words kept | kept | v2 · Haven `landmarkName` | resolver `Value` |
| `landmarks[].evidence` | string, verbatim mention with context | kept | v2 · Haven `landmarkMention` | resolver `RawValue`; audit |
| `landmarks[].distance` | `{value, unit: meters · kilometers · minutes-walk · minutes-drive · minutes · stops · unsure}` · null | added | new: Haven left it inside `landmarkMention` | metro and landmark proximity |
| `author.kind` | `owner` · `agent` · `agency` · `developer` · `management-company` · `unknown` · `unsure` | kept | v2 · Haven `contactType` (`realtor` becomes `agent`) | owner vs agent share; REMI weighs it against the account class |
| `noAgents` | boolean | kept | v2 · Haven `isRealtorsNotAllowed` | owner-direct supply |
| `relation.role` · `relation.changes` · `relation.status` | v2 enums | kept | v2 | SCFD entity layer; REMI reads the entity |
| `rentalTerms` | object · null | changed: filled for every real-estate offer type; sale and exchange state only `commission` | v2 · Haven `commission*`, which Haven took for every listing type | lease-cost profile |
| `rentalTerms.deposit` | `{status, claims[{evidence, value{amount, currency, rentMultiple}}]}` | kept | v2 · Haven `depositType`, `depositAmount`, `depositCurrency` | move-in cost |
| `rentalTerms.advanceRent` | `{status, claims[{evidence, value{amount, currency, rentMultiple, duration}}]}` | kept | v2 · Haven `prepaidMonths` | move-in cost |
| `rentalTerms.utilities` | `{status, claims[{evidence, value{billing}}]}` | kept | v2 · Haven `utilitiesIncluded` | all-in rent |
| `rentalTerms.minimumStay` | `{status, claims[{evidence, value{count, unit}}]}` | kept | v2 (Haven had none) | lease length |
| `rentalTerms.commission` | `{status, claims[{evidence, value{amount, currency, percent, rentMultiple}}]}` | kept | v2 · Haven `commissionType`, `commissionAmount`, `commissionCurrency` | agent fee share |
| `acceptedTenants` | 15 slugs + `unsure` | kept | v2 · Haven `acceptedTenants` | tenant-policy profile |
| `excludedTenants` | 15 slugs + `unsure` | kept | v2 · Haven `excludedTenants` | tenant-policy profile |
| `urgent` | boolean | kept | v2 · Haven `isUrgent` | distress supply |
| `fieldEvidence.offerType` | string · null, verbatim | added | Haven `listingTypeSignals` | audit of the rent and sale split |
| `fieldEvidence.propertyKind` | string · null, verbatim | added | new (Haven: apartments only) | audit of the segment |
| `fieldEvidence.author` | string · null, verbatim, never a name | added | Haven `contactTypeSignals` | audit; owner vs agent weighting |
| `fieldEvidence.noAgents` | string · null, verbatim | added | Haven keyword list for `isRealtorsNotAllowed` | audit |
| `fieldEvidence.urgent` | string · null, verbatim | added | Haven keyword list for `isUrgent` | audit |
| `flags` | `[{field, reason, proposed}]` | kept | v2 · Haven `dataQualityFlags` (`dataPoint` becomes `field`, `qualityFlag` becomes `reason`; `severity` stays out) | data-quality review |

Landmark types:

- v2: `residential-complex` · `massiv` · `street` · `metro-station` · `bazaar` · `supermarket` · `shopping-mall` · `school`
  · `kindergarten` · `university` · `hospital` · `park` · `mosque` · `intersection` · `other` · `unsure`
- added, each a `landmark_types` seed slug: `bus-stop` · `railway-station` · `airport` · `market` · `college` · `clinic` ·
  `church` · `stadium` · `sports-complex` · `water-park` · `amusement-park` · `cinema` · `theater` · `museum` ·
  `exhibition-center` · `restaurant` · `cafe` · `hotel` · `business-center` · `tech-park` · `embassy` ·
  `government-office` · `monument` · `square` · `tv-tower` · `bridge` · `canal` · `highway`
- the seed holds about 100 slugs; the rest (ATM, tailor, car wash, …) are rarely a listing's reference point and read as
  `other`. Adding a seed slug later only adds to the enum.

How SCFD's location step builds the resolver's `ResolutionRequestContract` from one answer (no model output is an id):

| Answer field | Resolver `Type` | `Value` | `RawValue` |
|---|---|---|---|
| `location.region` | `region` | the text | the text |
| `location.city` | `city` (a seed slug; the resolver has no preferred-type key for it) | the text | the text |
| `location.district` | `district` | the text | the text |
| `landmarks[]` | `type`, with `unsure` sent as `other` | `name` | `evidence` |

## Schema

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "extract-listing@3",
  "description": "Facts of one real-estate listing read from the post's title, text and attribute lines. Unstated facts are null, [] or false; a stated fact the model cannot read is unsure and gets flagged. No field holds a name, phone, username, link or any contact.",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "title", "categoryPath", "propertyKind", "invalid", "offerType", "price", "item", "furnished",
    "apartmentAmenities", "nearbyAmenities", "location", "landmarks", "author", "noAgents", "relation",
    "rentalTerms", "acceptedTenants", "excludedTenants", "urgent", "fieldEvidence", "flags"
  ],
  "properties": {
    "title": {
      "type": "string",
      "description": "A short title in the post's own words."
    },
    "categoryPath": {
      "type": "array",
      "maxItems": 6,
      "items": { "type": "string" },
      "description": "The source's own category path, as given."
    },
    "propertyKind": {
      "enum": ["apartment", "house", "room", "bed-space", "commercial", "land", "basement", "unsure", null],
      "description": "What kind of property the listing offers; null for a post that offers no property."
    },
    "invalid": {
      "enum": ["not-a-property", "multi-listing", null],
      "description": "Why the post is no usable offer; null for a usable one."
    },
    "offerType": {
      "enum": ["rent", "sale", "rent-or-sale", "exchange", "rent-to-own", "unsure"]
    },
    "space": {
      "type": "object",
      "additionalProperties": false,
      "description": "Optional. Advertised use, below-ground level and commercial subtype of the space offered. A below-ground level needs a verbatim quote about the offered unit.",
      "required": ["use", "level", "commercialKind"],
      "properties": {
        "use": { "enum": ["residential", "commercial", "mixed", null] },
        "level": { "enum": ["basement", "semi-basement", null] },
        "commercialKind": { "enum": ["office", "retail", "warehouse", "industrial", "food-service", null] },
        "levelEvidence": { "type": "string" }
      }
    },
    "price": {
      "type": ["object", "null"],
      "additionalProperties": false,
      "description": "The asking price as written; null when the post states no amount or the post is invalid.",
      "required": ["amount", "currency", "period", "negotiable", "evidence"],
      "properties": {
        "amount": { "type": "number" },
        "currency": { "enum": ["usd", "uzs", "unsure"] },
        "period": {
          "enum": ["hour", "night", "day", "week", "month", "year", "unsure", null],
          "description": "The period a rent price covers; null for a sale, and for a rent that states no period."
        },
        "negotiable": { "type": "boolean" },
        "evidence": {
          "type": "string",
          "description": "Verbatim quote stating the amount, from the title, the text or the prices render."
        },
        "basis": {
          "enum": ["per-square-meter", "per-person", "per-sotka"],
          "description": "Optional. Set only when the quote states the price as a rate per square metre, per person or per sotka. Omit for a whole-unit amount."
        }
      }
    },
    "item": {
      "type": "object",
      "additionalProperties": false,
      "description": "The offered unit and its building.",
      "required": [
        "propertyType", "buildingType", "series", "yearBuilt", "yearBuiltEnd", "rooms", "layout", "areaM2",
        "lotArea", "floor", "floors", "ceilingM", "bathrooms", "renovation", "building"
      ],
      "properties": {
        "propertyType": { "enum": ["new-build", "secondary", "unsure", null] },
        "buildingType": { "enum": ["brick", "panel", "monolithic", "block", "wooden", "unsure", null] },
        "series": {
          "enum": ["khrushchevka", "stalinka", "czech", "improved", "other", "unsure", null],
          "description": "A named building series or era as written (хрущёвка, сталинка, чешка, улучшенка); null when none is named. Never implies a material, ceiling or layout."
        },
        "yearBuilt": { "type": ["integer", "null"], "description": "The construction or handover year, or the first year of a range." },
        "yearBuiltEnd": { "type": ["integer", "null"], "description": "The last year of a range, or the bound of 'before YYYY'." },
        "rooms": { "type": ["integer", "null"] },
        "layout": {
          "enum": ["separate", "adjacent-separate", "adjacent", "studio", "multi-level", "penthouse", "small-family", "unsure", null],
          "description": "Apartments and rooms only."
        },
        "areaM2": {
          "type": "object",
          "additionalProperties": false,
          "required": ["total", "living", "kitchen"],
          "properties": {
            "total": { "type": ["number", "null"] },
            "living": { "type": ["number", "null"] },
            "kitchen": { "type": ["number", "null"] }
          }
        },
        "lotArea": {
          "type": ["object", "null"],
          "additionalProperties": false,
          "description": "The land plot of a house or a land offer, in the unit written.",
          "required": ["value", "unit"],
          "properties": {
            "value": { "type": "number" },
            "unit": { "enum": ["m2", "sotka", "hectare", "unsure"] }
          }
        },
        "floor": { "type": ["integer", "null"], "description": "The unit's floor in a building; negative for a stated basement level." },
        "floors": { "type": ["integer", "null"], "description": "The building's floor count; a house's storeys." },
        "ceilingM": { "type": ["number", "null"] },
        "bathrooms": {
          "type": "object",
          "additionalProperties": false,
          "required": ["count", "type"],
          "properties": {
            "count": { "type": ["integer", "null"], "description": "Only a stated number; never inferred from the type." },
            "type": { "enum": ["separate", "combined", "mixed", "unsure", null] }
          }
        },
        "renovation": {
          "enum": ["shell", "rough-finish", "needs-renovation", "with-renovation", "euro", "designer", "unsure", null]
        },
        "building": { "type": ["string", "null"], "description": "The residential complex and block as written, without the ЖК prefix." }
      }
    },
    "furnished": { "enum": ["yes", "partly", "no", "unknown", "unsure"] },
    "apartmentAmenities": {
      "type": "array",
      "description": "What the offered unit has; any property kind.",
      "items": {
        "enum": [
          "internet", "phone", "refrigerator", "tv", "air-conditioner", "cable-tv", "washing-machine", "kitchen",
          "balcony", "dishwasher", "smart-home", "water-heater", "oven", "microwave", "iron", "vacuum-cleaner",
          "wardrobe", "bed-linen", "elevator", "parking-spot", "security", "generator", "gas", "central-heating",
          "unsure"
        ]
      }
    },
    "nearbyAmenities": {
      "type": "array",
      "description": "Kinds of places near the building, from the 'Рядом есть' line or an unnamed mention in the text.",
      "items": {
        "enum": [
          "hospital", "school", "playground", "kindergarten", "bus-stops", "park", "entertainment", "restaurants",
          "parking", "supermarket", "university", "mosque", "metro", "market", "unsure"
        ]
      }
    },
    "location": {
      "type": "object",
      "additionalProperties": false,
      "description": "Where the offered property is, as written, in the original language and script. Never an id or a coordinate.",
      "required": ["region", "city", "district", "address"],
      "properties": {
        "region": { "type": ["string", "null"] },
        "city": { "type": ["string", "null"] },
        "district": { "type": ["string", "null"] },
        "address": { "type": ["string", "null"] }
      }
    },
    "landmarks": {
      "type": "array",
      "maxItems": 10,
      "description": "Named places the post points to, one per place. Each maps 1:1 onto a location-resolver signal: type -> Type, name -> Value, evidence -> RawValue.",
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": ["type", "name", "evidence", "distance"],
        "properties": {
          "type": {
            "enum": [
              "residential-complex", "massiv", "street", "metro-station", "bazaar", "supermarket", "shopping-mall",
              "school", "kindergarten", "university", "hospital", "park", "mosque", "intersection",
              "bus-stop", "railway-station", "airport", "market", "college", "clinic", "church", "stadium",
              "sports-complex", "water-park", "amusement-park", "cinema", "theater", "museum", "exhibition-center",
              "restaurant", "cafe", "hotel", "business-center", "tech-park", "embassy", "government-office",
              "monument", "square", "tv-tower", "bridge", "canal", "highway",
              "other", "unsure"
            ]
          },
          "name": {
            "type": "string",
            "description": "The place's full name as written, type words kept (Oybek metro, Korzinka supermarket), original script."
          },
          "evidence": {
            "type": "string",
            "description": "Verbatim mention with its distance or direction context (300м до Корзинки)."
          },
          "distance": {
            "type": ["object", "null"],
            "additionalProperties": false,
            "description": "A stated distance or travel time to the place; the evidence quote must contain it. Null when none is stated.",
            "required": ["value", "unit"],
            "properties": {
              "value": { "type": "number" },
              "unit": { "enum": ["meters", "kilometers", "minutes-walk", "minutes-drive", "minutes", "stops", "unsure"] }
            }
          }
        }
      }
    },
    "author": {
      "type": "object",
      "additionalProperties": false,
      "description": "Who offers the listing, by kind only.",
      "required": ["kind"],
      "properties": {
        "kind": { "enum": ["owner", "agent", "agency", "developer", "management-company", "unknown", "unsure"] }
      }
    },
    "noAgents": { "type": "boolean", "description": "Whether the post refuses agents or intermediaries; false when it says nothing." },
    "relation": {
      "type": "object",
      "additionalProperties": false,
      "required": ["role", "changes", "status"],
      "properties": {
        "role": { "enum": ["announcement", "update", "report", "mention", "unsure"] },
        "changes": {
          "type": "array",
          "items": { "enum": ["dates", "place", "price", "program", "registration", "deadline", "results", "status", "unsure"] }
        },
        "status": { "enum": ["cancelled", "postponed", "sold-out", "withdrawn", null] }
      }
    },
    "rentalTerms": {
      "type": ["object", "null"],
      "additionalProperties": false,
      "description": "Terms of a real-estate offer. Filled for every offer type: a sale or an exchange may only state a commission, its other terms stay unknown. Null outside the real-estate domain.",
      "required": ["deposit", "advanceRent", "utilities", "minimumStay", "commission"],
      "properties": {
        "deposit": { "$ref": "#/$defs/depositTerm" },
        "advanceRent": { "$ref": "#/$defs/advanceTerm" },
        "utilities": { "$ref": "#/$defs/utilitiesTerm" },
        "minimumStay": { "$ref": "#/$defs/minimumStayTerm" },
        "commission": { "$ref": "#/$defs/commissionTerm" }
      }
    },
    "acceptedTenants": { "type": "array", "items": { "$ref": "#/$defs/tenant" } },
    "excludedTenants": { "type": "array", "items": { "$ref": "#/$defs/tenant" } },
    "urgent": { "type": "boolean", "description": "Whether the post presses for a quick deal; false when it says nothing." },
    "fieldEvidence": {
      "type": "object",
      "additionalProperties": false,
      "description": "For each field, a short verbatim quote (title, text or one attribute line) of the cue that decided it; null when no cue decided it. Never a name or a contact.",
      "required": ["offerType", "propertyKind", "author", "noAgents", "urgent"],
      "properties": {
        "offerType": { "type": ["string", "null"] },
        "propertyKind": { "type": ["string", "null"] },
        "author": { "type": ["string", "null"] },
        "noAgents": { "type": ["string", "null"] },
        "urgent": { "type": ["string", "null"] }
      }
    },
    "flags": {
      "type": "array",
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": ["field", "reason", "proposed"],
        "properties": {
          "field": { "type": "string", "description": "The JSON path of the flagged field, such as item.floor." },
          "reason": { "type": "string" },
          "proposed": { "type": ["string", "null"], "description": "The competing or rejected value, at most 40 characters; never a contact." }
        }
      }
    }
  },
  "$defs": {
    "currency": { "enum": ["usd", "uzs", "unsure", null] },
    "termStatus": { "enum": ["unknown", "absent", "present", "conflict"] },
    "tenant": {
      "enum": [
        "family", "expats", "girls", "boys", "women", "men", "students", "singles", "workers", "military",
        "responsible", "children", "animals", "smoking", "drinking", "unsure"
      ]
    },
    "duration": {
      "type": "object",
      "additionalProperties": false,
      "required": ["count", "unit"],
      "properties": {
        "count": { "type": "number" },
        "unit": { "enum": ["hour", "night", "day", "week", "month", "year", "unsure"] }
      }
    },
    "deposit": {
      "type": "object",
      "additionalProperties": false,
      "required": ["amount", "currency", "rentMultiple"],
      "properties": {
        "amount": { "type": ["number", "null"] },
        "currency": { "$ref": "#/$defs/currency" },
        "rentMultiple": { "type": ["number", "null"] }
      }
    },
    "advance": {
      "type": "object",
      "additionalProperties": false,
      "required": ["amount", "currency", "rentMultiple", "duration"],
      "properties": {
        "amount": { "type": ["number", "null"] },
        "currency": { "$ref": "#/$defs/currency" },
        "rentMultiple": { "type": ["number", "null"] },
        "duration": { "anyOf": [{ "$ref": "#/$defs/duration" }, { "type": "null" }] }
      }
    },
    "utilities": {
      "type": "object",
      "additionalProperties": false,
      "required": ["billing"],
      "properties": {
        "billing": { "enum": ["included", "separate", "partial", "unsure"] }
      }
    },
    "commission": {
      "type": "object",
      "additionalProperties": false,
      "required": ["amount", "currency", "percent", "rentMultiple"],
      "properties": {
        "amount": { "type": ["number", "null"] },
        "currency": { "$ref": "#/$defs/currency" },
        "percent": { "type": ["number", "null"] },
        "rentMultiple": { "type": ["number", "null"] }
      }
    },
    "depositTerm": {
      "type": "object",
      "additionalProperties": false,
      "required": ["status", "claims"],
      "properties": {
        "status": { "$ref": "#/$defs/termStatus" },
        "claims": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["evidence", "value"],
            "properties": {
              "evidence": { "type": "string" },
              "value": { "anyOf": [{ "$ref": "#/$defs/deposit" }, { "type": "null" }] }
            }
          }
        }
      }
    },
    "advanceTerm": {
      "type": "object",
      "additionalProperties": false,
      "required": ["status", "claims"],
      "properties": {
        "status": { "$ref": "#/$defs/termStatus" },
        "claims": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["evidence", "value"],
            "properties": {
              "evidence": { "type": "string" },
              "value": { "anyOf": [{ "$ref": "#/$defs/advance" }, { "type": "null" }] }
            }
          }
        }
      }
    },
    "utilitiesTerm": {
      "type": "object",
      "additionalProperties": false,
      "required": ["status", "claims"],
      "properties": {
        "status": { "$ref": "#/$defs/termStatus" },
        "claims": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["evidence", "value"],
            "properties": {
              "evidence": { "type": "string" },
              "value": { "anyOf": [{ "$ref": "#/$defs/utilities" }, { "type": "null" }] }
            }
          }
        }
      }
    },
    "minimumStayTerm": {
      "type": "object",
      "additionalProperties": false,
      "required": ["status", "claims"],
      "properties": {
        "status": { "$ref": "#/$defs/termStatus" },
        "claims": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["evidence", "value"],
            "properties": {
              "evidence": { "type": "string" },
              "value": { "anyOf": [{ "$ref": "#/$defs/duration" }, { "type": "null" }] }
            }
          }
        }
      }
    },
    "commissionTerm": {
      "type": "object",
      "additionalProperties": false,
      "required": ["status", "claims"],
      "properties": {
        "status": { "$ref": "#/$defs/termStatus" },
        "claims": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["evidence", "value"],
            "properties": {
              "evidence": { "type": "string" },
              "value": { "anyOf": [{ "$ref": "#/$defs/commission" }, { "type": "null" }] }
            }
          }
        }
      }
    }
  }
}
```

- `space`, `space.levelEvidence` and `price.basis` stay optional, as in v2. Every other property is required, and an
  unstated one is `null`, `[]` or `false`.
- The SCFD normalizer still repairs a value outside its enum to `unsure`, else `unknown`, else `null`, and flags it.
  `$defs.currency` is nullable for rental-term claims only; `price.currency` is not nullable.

## Prompt changes

General:

- Sources and priority. Read the title, the text, the attribute lines (`{{attributes}}`), `{{place}}`, `{{prices}}`,
  `{{section}}` and `{{seller}}`. When the text and an attribute line disagree, take the text, since sellers forget to
  update site fields. Flag it as `{field, reason: "text and attributes disagree", proposed: <attribute value>}`. Take the
  attribute instead when the text value is impossible, and flag that too. `item.floor` / `item.floors` and
  `item.renovation` have their own exceptions, given below.
- Facts only. Do not infer from the price level, market conventions or series names. Haven did, and its implicit rules
  stop here: no rent or sale from price thresholds (`priceAbove10kUsd`, `priceBelowFiveKUsd`), no `kadastr` → sale, no
  default monthly period, no default one-month deposit, no material or ceiling height from хрущёвка, no bathroom count
  from "раздельный". REMI computes these.
- `null` vs `unsure`. Use `null` (or `unknown` where the enum has it) when the post says nothing. Use `unsure` when it
  says something the model cannot map. Haven's `unresolved` becomes `unsure`.
- Language. Posts are in Russian, Uzbek Latin, Uzbek Cyrillic or a mix, with slang, typos and transliteration. Keep
  Haven's multilingual keyword lists from `classify-prompt.md` for each field below, as compact lines.
- Real estate in general. Houses, rooms, bed spaces, commercial space and land are valid offers; Haven rejected anything
  but apartments. Mark apartment-only rules as such (`item.layout`, `item.series`).

Per field:

- `invalid`: Haven's multi-listing test, applied before anything else. A table or list of 2+ units with their own
  prices, rooms or areas, or several "от X$ до Y$" ranges for unit types, is `multi-listing`; this is an agency selling a
  building's whole inventory in one post. A single unit described several ways, or a mention of neighboring flats, is
  not. `not-a-property` covers posts that offer no property (cars, services, spam, garbled text).
- `offerType`:
  - keywords: Haven's lists for rent (сдается, ijaraga, посуточно, …), sale, exchange and rent-to-own; both rent and
    sale cues give `rent-or-sale`
  - `{{section}}` (`apartments-rent`, `commercial-sale`, daily rent) is a cue the text can override
  - template override: a sale keyword in the title wins over an agency template line such as "Цена аренды:"
  - put the deciding keyword in `fieldEvidence.offerType`
- `price.amount` / `price.currency`:
  - strip separators; convert word numbers ("besh million" → 5000000) and scale words
  - `у.е.` / `ue` / `$` → `usd`; `сум` / `so'm` → `uzs`
  - one price in two currencies ("500$ / 6 500 000 сум"): take the amount whose currency `{{prices}}` states, else the
    first one written
  - a range ("300-500$"): the lower bound, flagged `price range` with the upper bound as `proposed`
  - "Договорная" next to an amount: keep the amount and set `negotiable`
- `price.negotiable`: Haven's list ("торг", "договорная", "narxi kelishiladi", "qilib beriladi", …).
- `price.period`:
  - Haven's daily, weekly, monthly and yearly keyword lists; a daily-rent section gives `day`
  - a rent with no period cue is `null` (REMI applies the market default); a sale is `null`
- `price.basis`:
  - `per-person`: "с человека", "за человека", "на человека", "1 кишига", "har bir kishi uchun", "бир кишига"
  - `per-sotka`: "за сотку", "sotixi"
  - the quote must state the rate. Today the check sets `basis` only for `per-square-meter` (`PostExtractionValidation.cs`
    `ListingPrice`); the code needs the two new members
- `item.propertyType` / `item.buildingType` / `item.renovation` / `furnished`: Haven's keyword lists. For renovation, the
  most specific value wins over source priority: "Евроремонт" in attributes beats "новый ремонт" in the text.
- `item.series`: хрущёвка / xrushyovka → `khrushchevka`; сталинка → `stalinka`; чешка / cheshka → `czech`; улучшенка /
  улучшенная планировка → `improved`; another named series → `other`. It sets nothing else.
- `item.yearBuilt` / `item.yearBuiltEnd`: "2024" → 2024 / null; "1980 - 1989" → 1980 / 1989; "старше 1960" → null /
  1960. "Год постройки/сдачи" fills the same fields.
- `item.rooms`, `item.floor`, `item.floors` (Haven's rules, which worked well):
  - "N/N/N" is rooms / floor / floors, in the title and in the text ("-Этаж: 2/4/8")
  - when N/N/N is ambiguous, the attribute lines decide: title "2/8/8" + "Этаж: 8, Этажность дома: 8" → 2 / 8 / 8
  - a number before N/N/N may be a block ("корпус 3/12/20"); read the text to tell
  - a duplex "N-M этаж" → floor N, floors null, layout `multi-level`; "Дуплекс/N-M/T" → floor N, floors T
  - text "9-10 этаж" beats attributes "Этаж: 9, Этажность: 10"
  - "N в M", "из 2 сделали 3", "N xona M xona qilingan" → rooms M
  - "1,5", "евродвушка", "euro 2" → rooms 1, layout `studio`
- `item.layout`: Haven's lists. "лофт" / "loft" → `studio`; "спецплан" → `adjacent-separate`; a penthouse with a
  mezzanine stays `penthouse`.
- `item.areaM2`:
  - a single area number is `total`
  - `living` needs an explicit "жилая" with its own number
  - `living` equal to `total`: set `living` null and flag it
  - Haven's plausibility thresholds (area under 10 or over 500, rooms over 10, kitchen 3–50, area per room) are not
    model work any more; REMI applies them
- `item.lotArea`: "6 соток" → {6, `sotka`}; "0,5 га" → {0.5, `hectare`}; "участок 600 м²" → {600, `m2`}; houses and
  land only.
- `item.ceilingM`: a value ≤10 is metres; a value >10 is centimetres ("280" → 2.8); strip inner spaces ("2 80"). Flag a
  unit that stays ambiguous.
- `item.bathrooms`: "Раздельный" → `separate`; "Совмещенный" → `combined`; both kinds named → `mixed`. Set `count` only
  from a stated number ("2 санузла", "3 санузла"). A count in the text overrides the attribute.
- `item.building`: the ЖК name and its block as written, without "ЖК" ("Skyline Tower, корпус 3"). The same place also
  goes into `landmarks` as `residential-complex`.
- `apartmentAmenities`: split the OLX "В квартире есть" line on commas and map each label with Haven's list, then add
  text mentions. Applies to houses and commercial units too.
- `nearbyAmenities`: split the "Рядом есть" line on commas. Also take an unnamed mention in the text ("рядом школа").
  Haven read only the attribute and dropped such mentions; a named place goes to `landmarks` instead.
- `location`:
  - `region`, `city` and `district` come from `{{place}}` and the text, as written, in the original language and script,
    never translated
  - `address` is the unit's address line
  - skip an agency office's address: "наш офис", "приезжайте к нам", "наш адрес"
- `landmarks` (Haven's location-signal rules):
  - named places only; a generic noun ("рядом супермаркет", "школа", "остановка") goes to `nearbyAmenities`
  - everything after "Ориентир" / "mo'ljal" / "orientir" is a location reference; "Ориентир: Корзинка на Навои" gives
    Корзинка as `supermarket` and Навои as `street`
  - "ЖК Name" → `residential-complex`; a корпус belongs to the complex name
  - "махалля" alone is skipped; "махалля Кукча" → `massiv` "Кукча"
  - one entry per place, using its most descriptive mention
  - `name` keeps type words ("Oybek metro") and the original script; casing may be fixed
  - `evidence` is the verbatim mention with its distance or direction context
  - `other` for a known place of a type outside the list; `unsure` when the type cannot be read
  - never read landmarks from the "Рядом есть" line
  - `distance` only when stated ("300м", "5 минут пешком", "2 остановки"), and the quote must contain it
- `author.kind`:
  - text cues first: Haven's owner, agent, agency, developer and management-company lists ("от собственника",
    "без посредников", "uy egasi", "риелтор", "makler", "агентство недвижимости", "от застройщика", "апарт-отель", …)
  - with no text cue, the attribute badge decides: "Частное лицо" → `owner`, "Бизнес" → `agent`; `{{seller}}` mirrors it
  - negations such as "маклерам не звонить" set `noAgents` but not the kind, since agencies use them too
  - the prompt has no author name, so Haven's name-keyword signals are gone
  - quote the cue in `fieldEvidence.author`, never a person's or company's name
- `noAgents` / `urgent`: Haven's lists ("без маклеров", "maklersiz", "dallolsiz", … ; "СРОЧНО", "shoshilinch",
  "srochna", …), with the cue in `fieldEvidence`.
- `rentalTerms` (keeps the `rental-terms@2` claim rules):
  - "Комиссионные: Нет" → commission `absent`; "Да" with no amount → `present`, value null
  - "50%" → `percent` 50; "половина месячной" → `rentMultiple` 0.5
  - "залог 2 месяца" → deposit `rentMultiple` 2; "залог 50%" → `rentMultiple` 0.5
  - "залог" alone → `present`, value null (no default of one month)
  - "первый и последний месяц оплаты заранее" → `advanceRent` `rentMultiple` 2; REMI decides whether the last month
    acts as a deposit
  - "предоплата за 3 месяца" → `advanceRent` 3 months; "предоплата" alone → `present`, value null
  - utilities: Haven's "коммуналка включена / отдельно" and "komunalka alohida" lists
  - a sale or exchange fills only `commission`
- `acceptedTenants` / `excludedTenants` (Haven's rules):
  - "berilmaydi" negates the nouns before it; "beriladi" accepts them
  - qizlar / девушки → `girls`; bollar / yigitlar / парни → `boys`; ayollar → `women`; erkaklar → `men`
  - "student qizlarga" → `girls` (and `students` when stated)
  - quality adjectives (порядочным, tartibli, …) add `responsible`, but "yaxshi" never does
  - misspellings ("для сымя" → `family`, "inastranlaga" → `expats`)
  - several values in one phrase are all extracted
  - `[]` for a sale or an exchange
- `relation`: a post saying the unit is rented or sold ("сдано", "продано") is `update` with `changes: ["status"]`,
  `status: "withdrawn"`.
- `flags`: the model's own flags are for: sources that disagree, a price range, `living` equal to `total`, and an
  ambiguous ceiling unit. One flag per affected field, with `field` as a JSON path. Never correct a source value
  silently.

## Out of the schema

REMI computes these:

- Headline price and USD conversion: Haven `listings.price_usd` and `exchange_rates`. The model keeps the price as
  written.
- Market defaults: a rent's period when none is stated, a deposit's size when unstated, and whether "last month" is a
  deposit.
- Plausibility checks: Haven's area, rooms, kitchen, ceiling and area-per-room guards, and the rent < 100 USD and
  sale < 10 000 USD flags. These are market thresholds, not facts in the post.
- Haven's implicit offer type (`pricePeriodImpliesRent`, `priceAbove10kUsd`, `priceBelowFiveKUsd`, `kadastrImpliesSale`)
  and the inferences from series names.
- Confidence: Haven `listingTypeConfidence`, `contactTypeConfidence` and each signal's `confidence`. `fieldEvidence` and
  `unsure` flags replace them.
- Validity and severity: Haven `is_valid` and flag `severity` (`warning`, `error`) as a publish gate. REMI maps flag
  reasons to its own severity. The shared flag record (`PostTagsFlag`) also serves `extract-event` and `post-tags`.
- Owner vs agent weighting: business accounts run by individuals, and Haven's "personal name + Бизнес" rule.
- Market numbers, ranking, client-request fits (Haven 010 `client_request_fits`) and review state (Haven flag
  `is_resolved`, signal `is_false_positive`).

SCFD's location step (Haven.Location as an SCFD component):

- District and metro binding: Haven `landmarkId` (the model picked district ids from a KNOWN DISTRICTS table) and
  `match_version`. The step sends the answer's signals (mapping table under `## Fields`) and stores `DistrictId`,
  `MetroId`, lat/lon, radius and method on the listing entity.
- Reference data: `landmarks` and `landmark_types`, and the seeds `007`–`011`.
- Provider coordinates and place labels from `extras.listing` (`wow2.listing.v1`, `ListingPlace`) can feed the same
  step. They are not model output.

SCFD post, entity and run metadata:

- Haven `postedAt`: the post's own `postedAt` and first capture.
- Haven `external_status`: liveness, an entity-level SCFD job.
- Haven `listing_images`: post media from the source capture.
- Merging facts across posts, duplicates, price history and the previous price: the entity layer and `extras.listing`.
- Haven `externalListingId` and the `listing_classification_results` run fields (prompt version, attempts, cost,
  `processed_at`): the `harvest_post_extractions` row (`prompt_version`, `inference_id`, `model`, `attempts`) and the
  inference log.

Contacts and account metadata (never in the answer):

- Haven `authorName`, `phoneNumbers` and `authorRegisteredAt`.
- `listing_phones` (008) and `SharedPhoneFlagger` (one phone across listings).
- `scheduled_posts.agent_name` / `agent_phone` (016).
- Cross-listing same-author detection uses SCFD's `authorKey` (the site account key) at the entity layer, never a phone.

Haven product workflow (REMI or product concerns, not listing facts):

- triage stages and positions (003, 004), `published_at`, `edited_at`, `edited_by` (003), publish templates and
  scheduled posts (016).

Not yet asked (not Haven fields; each would only add to the schema):

- financing (installment, mortgage), the new-build handover date or stage, guest capacity for a daily rent, and a
  parking or garage property kind.

## ChatGPT brief

```text
You are updating the prompt of SCFD's `extract-listing` AI use case to answer schema version 3. The file above this brief holds the v3 JSON Schema (section "Schema"), the field table, and the prompt changes. I will paste the current v2 system and user templates after this brief. Keep every v2 instruction that still holds and add or change what the "Prompt changes" section lists.

Task 1. Write a new prompt draft as one JSON object:
{"useCase": "extract-listing", "systemTemplate": "...", "userTemplate": "...", "note": "extract-listing@3: <one line on what changed>"}
- The system template carries the rules, enum definitions and edge cases. The user template carries the post's variables and asks for the answer.
- The answer must be one JSON object that matches the v3 schema exactly: every required property present, enum values spelled exactly as in the schema, no extra properties. Do not change the schema.

Allowed template variables (the registry refuses any other {{placeholder}}):
- {{title}}, {{text}} (user template only), {{sourceCategory}}, {{language}}, {{dates}}, {{place}}, {{prices}}, {{postedAt}}, {{entityType}}, {{domains}} (taxonomy nodes, primary first), {{about}}, {{timeframe}}, {{titleEn}}
- extract-listing only: {{attributes}}, {{section}}, {{seller}}
- {{attributes}}: the ad's attribute lines as "label: value", or the label alone for a badge such as "Бизнес"; at most 40 lines; empty for sources other than OLX and Joymee.
- {{section}}: the harvest section key (apartments-rent, commercial-sale, …), else the pipeline's name.
- {{seller}}: the site's account type: OLX business / private / unknown, Joymee owner / agent / unknown; empty for other sources.
- {{prices}}, {{dates}}, {{place}}: the source's structured price, date and place renders ("none" or "unknown" when absent).
- Do not use {{eventFormats}}; it belongs to extract-event.

Hard rules the prompt must state:
1. Contact-free: no name, phone, username, handle, email, link or any contact in any field or quote. Phones arrive as [phone]; never quote one. Agency or person names never go into fieldEvidence or flags.
2. Facts only, from the title, the text, the attribute lines and the place, prices and section renders. No inference from price levels, market conventions or building series names (the "Prompt changes" section lists Haven's old inferences to drop).
3. Quotes are verbatim: copied exactly from the title, the text or one attribute line, starting and ending on whole words, never spanning two sources, and inside the text the model received. A price quote must state the amount (scale words such as тыс, mln, mingdan are fine) and may come from {{prices}}. A landmark quote must contain its distance when one is given. Rental-term quotes follow the rental-terms rules: the cue word (комиссия, залог, kommunal, …) is in the quote, and an "absent" claim's quote negates it ("Комиссионные: Нет", "без комиссии").
4. null, [] or false for anything the post does not state; "unsure" for something stated that cannot be mapped; never guess.
5. No ids, coordinates or confidence numbers. Location text stays as written, in its original language and script, never translated. Landmark types come only from the schema's list.
6. When the text and an attribute line disagree, take the text and add a flag {field, reason, proposed: <the other value>}. The exceptions are in "Prompt changes" (floor tiebreaker, renovation specificity, impossible text values).
7. Generic across real estate: rent and sale; apartment, house, room, bed space, commercial, land. Say which rules apply to apartments only.
8. Posts are in Russian, Uzbek Latin, Uzbek Cyrillic or mixed, with slang, typos and transliteration. Give keyword cues for each language, kept as compact lists.
9. The prompt runs on a small, cheap model (Claude Haiku). Keep it short and structured: one block per field group, enums listed once, a few worked examples for the hard cases (N/N/N floors, two currencies, berilmaydi negation, Ориентир landmarks, first-and-last-month advance).

Task 2. After the JSON, list as a checklist the code changes the v3 schema needs in the C# answer records and the evidence check:
- new record members: item.series, item.yearBuiltEnd, item.lotArea, location.region, landmarks[].distance, fieldEvidence
- new enum members: price.basis per-person and per-sotka, the 28 landmark types
- the check rules: verbatim fieldEvidence quotes (drop to null with a flag), the distance inside the landmark quote, the per-person and per-sotka basis quotes, rentalTerms for every offer type with only commission on a sale or exchange
Name each change by field path, not by file.

Output: Task 1 as one JSON object in a code block, then the Task 2 checklist. No other text.

--- current v2 templates follow ---
```
