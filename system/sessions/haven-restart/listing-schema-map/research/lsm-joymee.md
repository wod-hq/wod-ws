# Joymee → harvest mapping

## Summary

- Site Joymee, read through its public JSON API `api.joymee.uz/api/v1/announcement/`; one category: Tashkent (`region=59`) long-term rent (`deal_type=2`) apartments (`property_type=1`), newest first, 5 per page.
- Fetch: plain HTTP JSON, 3 s minimum delay; plan `enumerate` (catalog `results[].id`, follows `next` to page+1) then `detail` (`/api/v1/announcement/{id}/`). Reader key `joymee-uz`, parser `joymee-json@2`. A detail that is not active, not long-term rent, not an apartment or not Tashkent returns no capture and no error.
- Envelope `joymee.ad.v1`, hand-built anonymous object `{schema, parserVersion, fields}`; its JSON Schema is the literal in `JoymeeSourceFields`. Provider codes are kept as sent (`providerScalar` = string, number or null).
- Where it sits: `Capture.Structured[1]` = `{reader:"page", source:"joymee-uz", title, text, sourceFields:<envelope>}`; `Structured[0]` is a reader-built schema.org `Product`. `ContentProjection` = `{externalKey, product, metadata}`. `RulesPostExtractor` copies the envelope to `PostEnvelope.Extras["source"]`.
- ExternalKey: the numeric listing ID (`long` > 0) as invariant text, e.g. `1842`; the capture URL is the public page `https://joymee.uz/announcements/{id}`, not the API URL that was fetched.
- Schema reach: `ListingSchemaMapper` has a `joymee.ad.v1` branch, so rooms, area, floors, price, offer type, property kind and place map by rules. The listing prompt also renders the `attributes` lines and a `seller` value (`owner`/`agent`) from `advertiserType`.

## Envelope fields

Fixture: the synthetic detail JSON in `JoymeeCaptureReaderTests` (ID 1842). "no fixture" = the fixture does not supply that input.

| # | Source field (site name/path) | Envelope field | Type | Null? | Example | v3 field | How |
|---|---|---|---|---|---|---|---|
| 1 | (constant) | `schema` | string const | never | `joymee.ad.v1` | — (selects the mapper branch and the prompt's attribute/seller render) | rules |
| 2 | (constant) | `parserVersion` | string | never | `joymee-json@2` | — (stamped in the projection's `mapping`) | rules |
| 3 | `title` | `fields.title` | string | never (no title → rejected) | `Apartment for rent` | `title` (via Product `name`) | ai-text |
| 4 | `description` | `fields.description` | string | sometimes (missing or blank) | `Synthetic apartment listing` | all text-derived fields (layout, renovation, amenities, rentalTerms, landmarks, …) | ai-text |
| 5 | `pricing.price` + code of `pricing.currency` | `fields.priceText` | string | sometimes (null when `pricing.price` is missing) | `450.25 USD` | `price.amount` / `price.currency` fallback and the raw value (`/offers/0/price/raw`) | rules |
| 6 | `ads_at` (raw) | `fields.postedAtText` | string | sometimes | `2026-11-14T08:10:00+05:00` | — (the parsed value becomes Capture.PublishedAtUtc → prompt `postedAt` context) | unused |
| 7 | `seller.first_name` + `seller.last_name` | `fields.sellerName` | string | never null; `""` when both are missing | `Sample Publisher` | — (no Product seller, so no Author; never in the prompt) | unused |
| 8 | `region.name` | `fields.city` | string | sometimes | `Toshkent` | `location.city` (the prompt's `place` reads `unknown`: Product has no areaServed) | rules |
| 9 | `district.name` | `fields.district` | string | sometimes | `District` | `location.district` | rules |
| 10 | `media[].file.url` on `cdn.joymeemedia.uz`, https, distinct | `fields.imageUrls` | array of string (uri) | never (may be empty) | `https://cdn.joymeemedia.uz/listing.jpg` | — (Capture.Media) | unused |
| 11 | reader constants + `detail.*` | `fields.attributes` | object string→string | never (always ≥2 keys) | `{"Тип сделки":"Долгосрочная аренда","Тип объекта":"Квартира","Количество комнат":"2","Общая площадь, м²":"54.25","Этаж":"3","Этажность дома":"9"}` | `offerType`, `propertyKind`, `item.rooms`, `item.areaM2.total`, `item.floor`, `item.floors` (rendered as `label: value` lines; also the mapper's fallback) | ai-text |
| 12 | `id` | `fields.externalId` | string | never | `1842` | — | unused |
| 13 | `address_line` | `fields.addressLine` | string | sometimes (any JSON string kept, even blank) | `Synthetic street, Tashkent` | `location.address` | rules |
| 14 | `advertiser_type` | `fields.advertiserType` | providerScalar (1 owner, 2 agent as read by the prompt) | sometimes | `2` | `author.kind` (prompt `seller` = `agent`); the mapper logs it as an unknown `providerCode` | ai-text |
| 15 | `seller.is_verified` | `fields.publisherVerified` | boolean | sometimes | `false` | — (projection `publisher.verified`; no v3 field) | rules |
| 16 | `previous_price` | `fields.previousPrice` | providerScalar | sometimes | `"500.20"` | — (projection `offers[0].previousPrice.amount`, no currency; no v3 field) | rules |
| 17 | `category` | `fields.category` | providerScalar | sometimes | `4` | — | unused |
| 18 | `deal_type` | `fields.dealType` | providerScalar (2 = long-term rent) | never (gated to 2) | `2` | `offerType` = `rent` | rules |
| 19 | `property_type` | `fields.propertyType` | providerScalar (1 = apartment) | never (gated to 1) | `1` | `propertyKind` = `apartment` | rules |
| 20 | `detail` | `fields.detail` | object | sometimes (null when `detail` is not an object) | object | — (container) | rules |
| 21 | `detail.apartment_type` | `fields.detail.apartment_type` | providerScalar | sometimes | `99` | — (logged as unknown `providerCode` against `/property`) | unused |
| 22 | `detail.area_m2` | `fields.detail.area_m2` | providerScalar (m², no unit) | sometimes | `"54.25"` | `item.areaM2.total` | rules |
| 23 | `detail.floor_number` | `fields.detail.floor_number` | providerScalar | sometimes | `3` | `item.floor` (range -20..300) | rules |
| 24 | `detail.floors_count` | `fields.detail.floors_count` | providerScalar | sometimes | `9` | `item.floors` (1..300) | rules |
| 25 | `detail.repair` | `fields.detail.repair` | providerScalar | sometimes | `4` | — (`item.renovation` not fed: logged as unknown `providerCode`, not rendered to the AI) | unused |
| 26 | `detail.room_quantity` | `fields.detail.room_quantity` | providerScalar | sometimes | `2` | `item.rooms` (0..250) | rules |
| 27 | `pricing` | `fields.pricing` | object | sometimes (null when not an object) | object | — (container) | rules |
| 28 | `pricing.currency` | `fields.pricing.currency` | providerScalar (1 → UZS, 2 → USD, else unknown) | sometimes | `2` | `price.currency` (also in the Product → `prices` render) | rules |
| 29 | `pricing.currency_display` | `fields.pricing.currency_display` | string | sometimes | `USD` | — | unused |
| 30 | `pricing.price` | `fields.pricing.price` | providerScalar | sometimes | `"450.25"` | `price.amount` (also in the Product → `prices` render `listed: 450.25 USD`) | rules |
| 31 | `pricing.price_from` | `fields.pricing.price_from` | providerScalar | sometimes | `null` | — (projection `price.min`; no v3 field) | rules |
| 32 | `pricing.price_to` | `fields.pricing.price_to` | providerScalar | sometimes | `null` | — (projection `price.max`; no v3 field) | rules |
| 33 | `location` | `fields.location` | object | sometimes (null when not an object) | object | — (container) | rules |
| 34 | `location.latitude` | `fields.location.latitude` | providerScalar | sometimes | `41.115` | — (projection `place.latitude`, only with a valid pair; no v3 field) | rules |
| 35 | `location.longitude` | `fields.location.longitude` | providerScalar | sometimes | `null` | — (projection `place.longitude`; no v3 field) | rules |
| 36 | `media[]` (cdn host only) → `{file:{id,url}, order, is_cover}` | `fields.media` | array of object (`file.id` scalar, `file.url` uri, `order` scalar, `is_cover` bool) | never (may be empty) | `{"file":{"id":45,"url":"https://cdn.joymeemedia.uz/listing.jpg"},"order":5,"is_cover":true}` | — | unused |

## Capture fields

| Capture field | Filled from | Type | Null? | Example |
|---|---|---|---|---|
| `ExternalKey` | listing `id` as invariant text | string | never | `1842` |
| `Url` | `https://joymee.uz/announcements/{id}` (public page, no trailing slash) | string | never | `https://joymee.uz/announcements/1842` |
| `RequestUrl` / `FinalUrl` | fetched API URL; both must carry the same ID | string | never | `https://api.joymee.uz/api/v1/announcement/1842/` |
| `HttpStatus` | fetched document (must be 200) | int | never | `200` |
| `ContentType` | fetched document (not checked) | string | sometimes | `application/json` |
| `CapturedAtUtc` | `FetchedAtUtc` | date-time | never | `2026-11-14T12:00:00Z` |
| `Body` | raw JSON bytes | bytes | never | the fixture JSON |
| `PublishedAtUtc` | `ads_at` parsed by `DateTimeOffset.TryParse`, then UTC | date-time | sometimes | `2026-11-14T03:10:00Z` |
| `Locale` | not set (section language is `und`) | string | always null | — |
| `OriginKey` | `joymee.uz:ad:{id}` | string | never | `joymee.uz:ad:1842` |
| `Structured[0]` | reader-built `{@type:"Product", name, description, url, image[], offers:{price, priceCurrency}}` | object | never | `offers.price` = `"450.25"`, `priceCurrency` = `USD` |
| `Structured[1]` | `{reader:"page", source:"joymee-uz", title, text, sourceFields:<joymee.ad.v1 envelope>}` | object | never | see Envelope fields |
| `ContentProjection` | `{externalKey, product, metadata}` serialized (view counters and private fields excluded, so they do not version) | string (JSON) | never | — |
| `Media` | `imageUrls`, each `Kind = Image` | array of CaptureMedia | never (may be empty) | `https://cdn.joymeemedia.uz/listing.jpg` |
| `Links` | not set | array | always empty | — |
| `Role` / `ParentExternalKey` / `Warnings` | defaults | enum / string / array | Primary / always null / always empty | — |

## Dropped

- Gate-only, not stored: `status` (must be 1), `region.id` (must be 59); `deal_type` and `property_type` are stored but also gate.
- Never read (fixture shows them): `stats.views`, `phone_number`, `is_liked`, `seller.username`, `district.id`, and the extra keys inside `pricing`, `detail`, `location` and `media[].file`.
- Media entries off `cdn.joymeemedia.uz`, non-https, or without a URL (fixture: `https://other.example/…jpg` dropped).
- Stored but never reaching v3: `sellerName`, `category`, `currency_display`, `detail.repair`, `detail.apartment_type`, `imageUrls`/`media`, `postedAtText`; `publisherVerified`, `previousPrice`, `price_from/to` and lat/lon reach only the projection, which has no matching v3 field.
- No rent period is emitted: the mapper looks for `pricing.period` or attribute `Период аренды`, neither of which the reader writes, so `price.period` is left to the AI's reading of the text.

## Quirks

- Price: `pricing.price` arrives as a string (`"450.25"`); currency is a code (1 UZS, 2 USD, anything else null, so `priceText` is just the amount). `currency_display` is kept but ignored; the mapper flags a conflict if the Product price or currency disagrees.
- `priceText` is reader-synthesized (`450.25 USD`), not site display text.
- Area: `area_m2` is a bare number or numeric string in m²; the attribute label carries the unit (`Общая площадь, м²`).
- Rooms/floors are integers; the mapper rejects non-whole or out-of-range values into `unknownValues`.
- Attributes `Тип сделки: Долгосрочная аренда` and `Тип объекта: Квартира` are reader constants, not site data, but the AI sees them as listing attributes.
- Location: city `region.name` is in Latin Uzbek (`Toshkent`); district `district.name` as given. Neither reaches the AI (the Product has no `areaServed`), so `location.*` come from rules only. Lat/lon are kept only as a valid non-zero pair.
- Dates: `ads_at` is ISO with an offset (`+05:00`), converted to UTC; the raw text is kept. Capture.Locale is null, so the language comes from the text rules.
- No length caps in the Joymee reader (unlike BirBir); the prompt cuts each attribute line to 200 chars and the list to 40 lines.

## Evidence

- Site, catalog URL, plan, pacing, section: `sources/Joymee/JoymeeSourceAdapter.cs:11-14,36-60`.
- Catalog filters, discovery, gate, ID parsing: `sources/Joymee/JoymeeCaptureReader.cs:13-22,56-91,224-262`.
- Envelope build and field sources: `sources/Joymee/JoymeeCaptureReader.cs:93-154`; attributes `:173-189`; images/media `:191-219`; scalar helpers `:264-291`.
- Capture build, Product node, OriginKey, ContentProjection: `sources/Joymee/JoymeeCaptureReader.cs:155-170`; contract `packages/Abstractions/Readers/Capture.cs:9-66`.
- Envelope JSON Schema and types: `sources/Joymee/JoymeeSourceFields.cs:8-101`.
- Envelope into `Extras["source"]`, Product into prices: `packages/Module/Extraction/RulesPostExtractor.cs:22-30,47-58,78-101`.
- Joymee mapper branch (kind, deal, rooms, area, floors, currency, price, previous price, place, verified, rejections): `packages/Module/Extraction/ListingSchemaMapper.cs:45-49,150-192`; money and period `:212-266`; count/area/price/place helpers `packages/Module/Extraction/ListingSchemaMapper.Values.cs:80-108,159-173,207-228`.
- Prompt attributes and seller for `joymee.ad.v1`: `packages/Module/PostExtraction/PostExtractionContent.cs:53,108-147,154-157,187-197`.
- Fixture values: `tests/HarvestAdapters.Tests.Unit/Sources/Joymee/JoymeeCaptureReaderTests.cs:12-73,88-96`; mapper and prompt tests `tests/Harvest.Tests.Unit/Extraction/ListingSchemaMapperTests.cs:83-102`, `tests/Harvest.Tests.Unit/PostExtraction/PostExtractionContentTests.cs:156-200`.
- v3 field names: `system/sessions/haven-restart/extract-listing-v3.md:42-112`.
