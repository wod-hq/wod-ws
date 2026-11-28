# BirBir → harvest mapping

## Summary

- Site `birbir.uz`, one category: Tashkent apartment rentals, Russian `/ru/tashkent/cat/nedvizhimost/arenda/kvartiry` or Uzbek `/uz/toshkent/cat/kochmas-mulk/ijara/kvartiralar`; ads under `…/o/{slug}-{id}`.
- Fetch: SCFD's direct site fetcher, robots obeyed, 3 s minimum delay; plan `enumerate` (first catalog grid only, no pagination) then `detail` (HTML page: JSON-LD `Product` plus `data-testid` elements). Reader key `birbir-uz`, parser `birbir-html@1`.
- Envelope `birbir.ad.v1` (record `BirBirSourceFields`, camelCase JSON, every field always serialized, unknown values `null`), wrapped as `{schema, parserVersion, fields}`.
- Where it sits: `Capture.Structured[1]` = `{reader:"page", source:"birbir-uz", sourceFields:<envelope>}`; `Structured[0]` is a reader-built schema.org `Product`. `ContentProjection` is the envelope JSON itself. `RulesPostExtractor` copies the envelope to `PostEnvelope.Extras["source"]`.
- ExternalKey: the numeric ad ID from the URL slug's trailing digits, kept as text (≤128 ASCII digits), e.g. `1842`; it must equal the JSON-LD `sku` and the ID in `offers.url`.
- Schema reach today: `ListingSchemaMapper` has no `birbir.ad.v1` branch and the listing prompt renders no BirBir attributes or seller, so only title, description, price amount/currency and the location label reach extract-listing v3, all as AI-read text.

## Envelope fields

Fixture: the one synthetic page in `BirBirCaptureReaderTests` (Uzbek URL, ID 1842). "no fixture" = the fixture does not supply that input.

| # | Source field (site name/path) | Envelope field | Type | Null? | Example | v3 field | How |
|---|---|---|---|---|---|---|---|
| 1 | (constant) | `schema` | string const | never | `birbir.ad.v1` | — (no mapper branch matches) | unused |
| 2 | (constant) | `parserVersion` | string | never | `birbir-html@1` | — | unused |
| 3 | URL slug trailing digits (`…/o/{slug}-{id}`) | `fields.externalId` | string, `^[0-9]+$`, ≤128 | never | `1842` | — | unused |
| 4 | response final URL | `fields.url` | string (uri) ≤2048 | never | `https://birbir.uz/uz/toshkent/cat/kochmas-mulk/ijara/kvartiralar/o/fixture-1842` | — | unused |
| 5 | URL path prefix `/uz/` vs other | `fields.locale` | enum `ru` · `uz` | never (collector); import also always sets it | `uz` | — (Capture.Locale → prompt `language`) | unused |
| 6 | HTML `[data-testid=offer-details_title]`, else JSON-LD `name` | `fields.title` | string ≤500 | never (page rejected without it) | `Sinov kvartirasi` (from JSON-LD `name`) | `title` (and every field the AI reads from it) | ai-text |
| 7 | JSON-LD `description`, else HTML `[data-testid=offer_description] > p` | `fields.description` | string ≤24,000 | sometimes | `Sinov uchun e’lon.` | all text-derived fields (rooms, area, floor, renovation, rentalTerms, landmarks, …) | ai-text |
| 8 | HTML `[data-testid=offer-details_price]`, else synthesized `{offers.price} {offers.priceCurrency}` | `fields.priceText` | string ≤128 | sometimes (no element and no amount+known currency) | `3250000.25 UZS` (synthesized) | — (the prompt's price render is built from the Product node, not this text) | unused |
| 9 | JSON-LD `offers.price` (>0) | `fields.priceAmount` | decimal >0 | sometimes | `3250000.25` | `price.amount` (via Product → `prices` render `listed: 3250000.25 UZS`) | ai-text |
| 10 | JSON-LD `offers.priceCurrency` | `fields.currency` | enum `UZS` · `USD` | sometimes (any other code → null) | `UZS` | `price.currency` (via `prices` render) | ai-text |
| 11 | (constant from route) | `fields.transaction` | enum `rent` | never | `rent` | — (offerType not fed; the AI sees only the section `apartments-rent`) | unused |
| 12 | (constant from route) | `fields.propertyType` | enum `apartment` | never | `apartment` | — | unused |
| 13 | JSON-LD `offers.itemCondition` (`schema.org/NewCondition`/`UsedCondition`) | `fields.condition` | enum `new` · `used` | sometimes | no fixture (null) | — | unused |
| 14 | JSON-LD `offers.availability` (`schema.org/InStock`/`OutOfStock`) | `fields.availability` | enum `inStock` · `outOfStock` | sometimes | no fixture (null) | — | unused |
| 15 | JSON-LD `additionalProperty[name=Площадь\|Kvadrat].value` | `fields.areaSquareMetres` | decimal >0 | sometimes (missing, or value has a unit/space) | `45.5` (from `45,5`) | — (`item.areaM2.total` only if the seller repeats it in the description) | unused |
| 16 | `additionalProperty[name=Комнаты\|xonalar].value` | `fields.roomsText` | string ≤256 | sometimes | `2 xonali` | — | unused |
| 17 | same label, regex `N`, `N-комнатная`, `N xonali` | `fields.roomCount` | int ≥1 | sometimes (label without a number, e.g. a studio) | `2` | — (`item.rooms` only via description) | unused |
| 18 | `additionalProperty[name=Этаж\|Qavat].value` | `fields.floor` | int (sign allowed) | sometimes | `4` | — (`item.floor` only via description) | unused |
| 19 | `additionalProperty[name=Этажность здания\|Qavatlar soni].value` | `fields.buildingFloors` | int ≥1 | sometimes | `9` | — (`item.floors` only via description) | unused |
| 20 | JSON-LD `offers.availableAtOrFrom.address.addressLocality`, else `offers.areaServed.name` | `fields.city` | string ≤256 | sometimes | no fixture (null) | `location.city` only when `locationText` is null (Product `areaServed.name` = locationText ?? city → `place` render) | ai-text |
| 21 | `offers.availableAtOrFrom.address.addressCountry` (2 upper letters) | `fields.countryCode` | string, 2 chars | sometimes | no fixture (null) | — | unused |
| 22 | `locationText` when it ends in ` район` / ` tumani` / ` тумани` | `fields.district` | string ≤256 | sometimes (null for landmark labels) | `null` (fixture label `Metro bekati` is not a district) | — (same text reaches the AI as `locationText`) | unused |
| 23 | HTML `[data-testid=offer_delivery_address] p:last-child` | `fields.locationText` | string ≤256 | sometimes | `Metro bekati` | `location.district` / `landmarks[]` (Product `areaServed.name` → `place` render) | ai-text |
| 24 | HTML `[data-testid=offer_delivery_address] p:first-child` | `fields.addressText` | string ≤256 | sometimes | `Toshkent, metro bekati` | — (`location.address` not fed) | unused |
| 25 | JSON-LD `offers.seller.name`, else HTML `[data-testid=offer-owner_name]` | `fields.sellerName` | string ≤256 | sometimes | no fixture (null) | — (becomes `PostEnvelope.Author` and the contact-rule input; the prompt's `seller` reads empty for BirBir, so `author.kind` is not fed) | unused |
| 26 | HTML `[data-testid=offer_time] > :last-child` | `fields.postedAtText` | string ≤80 | sometimes | no fixture (null) | — | unused |
| 27 | `postedAtText` parsed `dd.MM.yyyy, HH:mm`, Asia/Tashkent → UTC | `fields.publishedAtUtc` | date-time | sometimes (other date formats → null) | `null` | — (Capture.PublishedAtUtc → prompt `postedAt` context only) | unused |
| 28 | JSON-LD `offers.validFrom` (`yyyy-MM-dd`) | `fields.offerValidFrom` | date | sometimes | `2026-11-13` | — | unused |
| 29 | JSON-LD `image` (string or array), hosts `img.birbir.uz` / `cdn-img.birbir.uz`, https only, distinct | `fields.imageUrls` | array of string (uri ≤2048) | never (may be empty) | `https://img.birbir.uz/gallery/photo-1.jpg` | — (Capture.Media) | unused |
| 30 | JSON-LD `additionalProperty[] {name, value}` | `fields.attributes` | object string→string (≤40 keys, name ≤100, value ≤500), sorted by key | never (may be empty) | `{"Kvadrat":"45,5","Qavat":"4","Qavatlar soni":"9","xonalar":"2 xonali"}` | — (the listing prompt renders attributes only for OLX, Joymee, HATA; values only feed the contact rule) | unused |

## Capture fields

| Capture field | Filled from | Type | Null? | Example |
|---|---|---|---|---|
| `ExternalKey` | ad ID from the final URL slug | string | never | `1842` |
| `Url` | `fields.url` (final URL) | string | never | `https://birbir.uz/uz/toshkent/cat/kochmas-mulk/ijara/kvartiralar/o/fixture-1842` |
| `RequestUrl` / `FinalUrl` | fetched document; both must carry the same ID | string | never | same as Url |
| `HttpStatus` | fetched document (must be 200) | int | never | `200` |
| `ContentType` | fetched document (must start `text/html`) | string | never | `text/html; charset=utf-8` |
| `CapturedAtUtc` | `FetchedAtUtc` | date-time | never | `2026-11-14T09:00:00Z` |
| `Body` | raw HTML bytes | bytes | never | the fixture page |
| `PublishedAtUtc` | `fields.publishedAtUtc` | date-time | sometimes | `null` |
| `Locale` | `fields.locale`: `uz` else `ru` (no script subtag) | string | never | `uz` |
| `OriginKey` | `birbir.uz:ad:{id}` | string | never | `birbir.uz:ad:1842` |
| `Structured[0]` | reader-built `{@type:"Product", name, description, offers:{price, priceCurrency (only when UZS/USD), seller:{name}?, areaServed:{name: locationText ?? city}}}` | object | never | `name` = `Sinov kvartirasi`, `offers.price` = `3250000.25` |
| `Structured[1]` | `{reader:"page", source:"birbir-uz", sourceFields:<birbir.ad.v1 envelope>}` | object | never | see Envelope fields |
| `ContentProjection` | `sourceFields.GetRawText()` (envelope only; change detection hashes it) | string (JSON) | never | the envelope JSON |
| `Media` | `fields.imageUrls`, each `Kind = Image` | array of CaptureMedia | never (may be empty) | 32 gallery URLs kept in the gallery test |
| `Links` | not set | array | always empty | no fixture |
| `Role` / `ParentExternalKey` / `Warnings` | defaults | enum / string / array | Primary / always null / always empty | — |

## Dropped

- The whole `attributes` bag never reaches v3: labels seen in fixtures `Kvadrat`, `xonalar`, `Qavat`, `Qavatlar soni`; the reader also recognizes `Площадь`, `Комнаты`, `Этаж`, `Этажность здания` (no fixture). Any other label is kept in the bag only.
- The typed facts promoted from it (`areaSquareMetres`, `roomCount`, `floor`, `buildingFloors`) plus `transaction`, `propertyType`, `condition`, `availability`, `district`, `addressText`, `countryCode`, `offerValidFrom` are stored only: no mapper branch and no prompt variable reads them.
- `additionalProperty` entries past 40, with an empty name, a name >100 chars or a null value; duplicate names after the first.
- Images on any host other than `img.birbir.uz` / `cdn-img.birbir.uz`, non-https, or duplicates.
- Currencies other than UZS/USD (also removed from the Product node); condition/availability codes other than the two each.
- Used for identity only, not stored: JSON-LD `sku`, `offers.url`, HTML `offer_number`. Catalog pages after the first grid, contact reveal and seller phone are never fetched.

## Quirks

- Price: `priceText` prefers the site's formatted text; without it the reader writes `{invariant decimal} {code}` (`3250000.25 UZS`). The prompt's price comes from JSON-LD `offers.price`, not `priceText`.
- Area: `,` becomes `.`, but any unit or thousands space (`45 м²`) makes the area null; the reader expects a bare number.
- Rooms: only `N`, `N-комнатная`, `N xonali` give a count; a studio or other label keeps `roomsText` with `roomCount` null.
- Location: `district` is set only when the label ends in `район`/`tumani`/`тумани`; landmark labels such as `Metro bekati` stay in `locationText` only. City falls back to `areaServed.name`.
- Russian and mapper labels differ: the reader reads `Этажность здания`, while OLX/Joymee mapping uses `Этажность дома`; this does not matter today because BirBir has no mapper branch.
- Dates: only `dd.MM.yyyy, HH:mm` (Tashkent local) parses; relative labels give `publishedAtUtc = null` and leave the raw `postedAtText`.
- Caps: title 500, description 24,000 (the JSON-LD description can be an excerpt), labels 256, priceText 128, date text 80, attributes 40 × 100/500, URL 2048. `birbir.md` says images are capped at 30, but the code has no image cap and the test keeps 32.
- Locale is `uz`/`ru` with no script subtag (`uz-Latn` is not set), although the Capture contract asks for one.

## Evidence

- Site, categories, fetch plan, pacing: `sources/BirBir/BirBirSourceAdapter.cs:11-14,40-68`; `sources/BirBir/BirBirListingUrls.cs:5-30`; `sources/BirBir/birbir.md:3-6`.
- Envelope record, enums, limits, schema build: `sources/BirBir/BirBirSourceFields.cs:14-99,136-170,185-235`.
- Field sources and selectors: `sources/BirBir/BirBirCaptureReader.cs:69-140`; attributes `:191-215`; images `:217-223`; regexes `:249-253`; number parsing `:242-247`.
- Capture build, Product node, OriginKey, Locale, ContentProjection: `sources/BirBir/BirBirCaptureReader.cs:141-165`; contract `packages/Abstractions/Readers/Capture.cs:9-66`.
- Envelope into `Extras["source"]`, Product into prices/location/author, contacts from attributes: `packages/Module/Extraction/RulesPostExtractor.cs:22-30,47-58,78-101,132-141,172-180`.
- No BirBir mapper branch: `packages/Module/Extraction/ListingSchemaMapper.cs:39-50`.
- Prompt reads attributes/seller only for OLX, Joymee, HATA; place/prices renders: `packages/Module/PostExtraction/PostExtractionContent.cs:80-97,108-147,154-175,206-216`; `packages/Module/Tagging/PostTagsContent.cs:76-81`.
- Fixture values: `tests/HarvestAdapters.Tests.Unit/Sources/BirBir/BirBirCaptureReaderTests.cs:12-33,46-53,55-70`.
- Doc says images capped at 30: `sources/BirBir/birbir.md:25-26`.
- v3 field names: `system/sessions/haven-restart/extract-listing-v3.md:42-112`.
