# Hata → harvest mapping

## Summary

- Site: hata.uz, the Tashkent long-term apartment rental catalog only (`/listings/rent/flats/tashkent`, `?page=N`), section `apartments-rent` (`ru`), implied tags `listing`, `real-estate/apartments`. Detail pages are `/listings/object/{slug}-{id}`.
- Fetch method: plain HTML GET, robots-aware, paced at 5 s. Plans: `enumerate` → `detail`, with no availability check. The reader parses JSON-LD `RealEstateListing` (with `about: Apartment` and `offers`) and `BreadcrumbList`, plus two HTML blocks under `.property-detail h2` ("Описание", "Характеристики").
- Scope gate: a detail page is saved only when the listing `url` carries the same id, `about.@type = Apartment`, `addressLocality` ∈ {Ташкент, Tashkent, Toshkent}, a breadcrumb points under `/listings/rent/`, and `name` is present.
- Envelope: `sourceFields.schema = "hata.ad.v1"`, `parserVersion = "hata-html@1"`, reader key `hata-uz`.
- Where it sits: `Capture.Structured = [product, metadata]`. `Structured[0]` is a reader-built `Product` (name, description, url, image, offers{price, priceCurrency}, location{address = the raw JSON-LD address object, geo}). `Structured[1]` is `{reader:"page", source, sourceFields{schema, parserVersion, fields}}`, with no `title`, `text`, `author` or `contacts`. ExternalKey is the numeric suffix after the slug's last `-` (`apartment-123` → `"123"`, leading zeros dropped); OriginKey is `hata.uz:ad:{id}`.
- Deterministic listing mapping: none. `ListingSchemaMapper` returns null for `hata.ad.v1`, so no v3 field is `rules`. Hata is the one non-OLX/Joymee schema whose `attributes` the extract-listing prompt renders, so its specs reach the AI as `label: value` lines.

Legend for How: `rules` = a deterministic mapper writes the v3 field (none for Hata). `ai-text (var)` = the value reaches v3 only because the AI reads it in the named prompt variable; for `prices` and `place`, RulesPostExtractor puts the value into the envelope deterministically first. `unused` = stored, but it never reaches the prompt or the schema.

## Envelope fields

| # | Source field (site name/path) | Envelope field | Type | Null? | Example | v3 field | How |
|---|---|---|---|---|---|---|---|
| 1 | URL `/listings/object/{slug}-{id}` (numeric suffix) | `fields.externalId` | string (digits) | never | `"123"` | — | unused |
| 2 | JSON-LD `RealEstateListing.name` | `fields.title`, `Product.name` → envelope `Title` | string | never (the read fails without it) | `"Two rooms"` | `title` | ai-text (`title`) |
| 3 | `.property-detail h2` "Описание" → next sibling `TextContent`, trimmed; else JSON-LD `description` | `fields.description`, `Product.description` → envelope `Text` | string | sometimes (no block and no JSON-LD description) | `"Full rental description with the deposit and lease terms."` (the JSON-LD `"Short summary"` is dropped) | all text-read fields: `rentalTerms.*`, `acceptedTenants`, `excludedTenants`, `apartmentAmenities`, `nearbyAmenities`, `landmarks`, `furnished`, `noAgents`, `urgent`, `author.kind`, `price.period`, `fieldEvidence.*` | ai-text (`text`, cut to 6000 chars) |
| 4 | JSON-LD `offers.price` (string or number, raw text) | `Product.offers.price` → envelope `Prices[0].Amount` (Role `Listed`) | string (numeric) | sometimes (no offer price; RulesPostExtractor then falls back to the price rule over the text) | `"600"` → render `listed: 600 USD` | `price.amount` | ai-text (`prices`) |
| 5 | JSON-LD `offers.priceCurrency` | `Product.offers.priceCurrency` → `Prices[0].Currency` | string (as published) | sometimes | `"USD"` | `price.currency` | ai-text (`prices`) |
| 6 | built from rows 4 and 5: `"{price} {currency}"` | `fields.priceText` | string | sometimes (null when no price) | `"600 USD"` | — | unused (built by the reader, not the site's display text) |
| 7 | JSON-LD `about.address.addressLocality` | `fields.city`, `Product.location.address.addressLocality` → mention (City) | string | never (the gate requires a Tashkent spelling) | `"Ташкент"` | `location.city` | ai-text (`place`) |
| 8 | JSON-LD `about.address.addressRegion` | `fields.district`, `Product.location.address.addressRegion` → mention (Region) | string | sometimes | `"Чиланзарский район"` | `location.district` (labelled Region in the envelope) | ai-text (`place`) |
| 9 | JSON-LD `about.address.streetAddress` | `fields.addressLine`, `Product.location.address.streetAddress` → mention (Street) | string | sometimes | no fixture | `location.address`; `landmarks` (`street`) | ai-text (`place`) |
| 10 | JSON-LD `about.image[]` (https, default port, no userinfo, distinct) | `fields.imageUrls`, `Product.image` → envelope `Media` | array of string | never (can be empty) | `["https://hata.uz/photo.jpg"]` | — | unused |
| 11 | "Характеристики" grid: each child's first element = label, the remaining children joined by a space = value | `fields.attributes[label]` | object string→string (insertion order kept) | never (always holds the two constants below) | `{"Ремонт":"Хороший"}` | `item.renovation`, `furnished`, `item.layout`, `item.bathrooms.*`, `item.buildingType`, `apartmentAmenities`, … whatever labels the site shows | ai-text (`attributes`) |
| 12 | reader constants, not the page | `fields.attributes["Тип сделки"]`, `["Тип объекта"]` | string | never | `"Долгосрочная аренда"`, `"Квартира"` | `offerType`, `propertyKind` | ai-text (`attributes`) |
| 13 | JSON-LD `about.numberOfRooms` | `fields.rooms`; also `attributes["Количество комнат"]` when the grid has no such label | string (raw number text) | sometimes | `"2"` | `item.rooms` | ai-text (`attributes`) |
| 14 | JSON-LD `about.floorLevel` | `fields.floor`; also `attributes["Этаж"]` when absent from the grid | string | sometimes | `"3"` | `item.floor` | ai-text (`attributes`) |
| 15 | JSON-LD `about.floorSize.value` | `fields.areaM2`; also `attributes["Общая площадь, м²"]` when absent from the grid | string | sometimes | `"54"` | `item.areaM2.total` | ai-text (`attributes`) |
| 16 | JSON-LD `about.yearBuilt` | `fields.yearBuilt` | string | sometimes | no fixture | `item.yearBuilt` | unused (not copied into `attributes`; reaches the prompt only if the grid shows it) |
| 17 | JSON-LD `offers.availability` | `fields.availability` | string | sometimes | no fixture | — | unused |
| 18 | JSON-LD `about.geo` (whole object) | `Product.location.geo` → envelope `Location.Geo` | object (raw JSON-LD) | sometimes (the fixture has none → `null`) | no fixture | — (v3 has no coordinates) | unused (the `place` render leaves out geo) |
| 19 | JSON-LD `RealEstateListing.url` (resolved, must carry the same id) | `Product.url` | string (URL) | never | `"https://hata.uz/listings/object/apartment-123"` | — | unused |

## Capture fields

| Capture field | Filled from | Type | Null? | Example |
|---|---|---|---|---|
| ExternalKey | numeric suffix of the last URL segment (`long` > 0) | string | never | `"123"` |
| Url | JSON-LD listing `url`, resolved | string | never | `"https://hata.uz/listings/object/apartment-123"` |
| RequestUrl / FinalUrl | the fetched document; must name the same id (a redirect to another listing fails) | string | never | `"https://hata.uz/listings/object/apartment-123"` |
| HttpStatus / ContentType / CapturedAtUtc / Body | the fetched document (only status 200 is read) | int? / string? / DateTimeOffset / bytes | never | `200` / `"text/html"` / `1970-01-01T00:00:00Z` (test epoch) / page bytes |
| PublishedAtUtc | never set: the displayed update date is kept out on purpose | DateTimeOffset? | always null | `null` |
| Locale | JSON-LD `RealEstateListing.inLanguage` | string | sometimes (null when absent; the language then comes from the `language-script@1` rule) | no fixture (absent → `null`) |
| OriginKey | `"hata.uz:ad:" + id` | string | never | `"hata.uz:ad:123"` |
| Structured | `[product, metadata]` (see Summary) | array of JSON | never | 2 nodes |
| Media | row 10, `Kind = Image`, `Position` = index | array of CaptureMedia | never (can be empty) | 1 image |
| Links | not set | array | always empty | `[]` |
| Warnings | not set | array | always empty | `[]` |
| ContentProjection | JSON `{parserVersion, fields, product}` | string | never | no fixture value asserted |
| Role / ParentExternalKey | defaults | — | Primary / null | — |

## Dropped

- The JSON-LD `description` whenever the HTML "Описание" block has text (in the fixture the short `"Short summary"` is replaced by the full description).
- The publisher or seller: no name, role, agency or verification is read, and no phone or contact either. `metadata` has no `author` or `contacts`, and the prompt `seller` reads empty.
- HATA's displayed update date, any view counters and any catalog-card facts (discovery keeps only the URL and the id).
- JSON-LD `floorSize` unit (`unitCode`/`unitText`) and any other `offers` members (price specification, period) beyond `price`, `priceCurrency` and `availability`.
- `BreadcrumbList` contents (used only for the rental gate), `@type` values, `about.geo` inside `fields` (kept only in the Product).
- `yearBuilt` and `availability` are stored in `fields` but are not rendered anywhere in the prompt.

## Quirks

- Price text: `fields.priceText` is built by the reader (`"600 USD"`), not taken from the site. The prompt `prices` line reads `listed: 600 USD` with no period. Rent per month must come from the free text, since nothing structured says "month".
- Currency: passed through exactly as JSON-LD states it, with no alias table on the reader side. RulesPostExtractor copies it into `PostPrice.Currency` unchanged.
- Area: the JSON-LD `floorSize.value` is taken as square metres with no unit check, and stored under the label `Общая площадь, м²`. Numbers stay raw text (`"54"`, possibly decimals).
- Room, floor and area labels: the JSON-LD values are added only when the site's grid lacks the exact label (`TryAdd`, ordinal match). If the grid shows `Комнат` instead of `Количество комнат`, both lines appear in the prompt.
- Constant attributes: every Hata post carries `Тип сделки: Долгосрочная аренда` and `Тип объекта: Квартира`, whatever the page says. They are the Joymee mapper's own labels, but `ListingSchemaMapper` has no `hata.ad.v1` branch, so they serve only as AI hints.
- Location: city is always a Tashkent spelling (gated), and district is `addressRegion` as written (`"Чиланзарский район"`, with the word "район"). The envelope labels it a Region mention, and `place` renders a flat comma list.
- Description text: `TextContent.Trim()` of one element, so block boundaries inside it lose their line breaks (Domtut keeps one line per block).
- Length caps: none in the reader. The prompt cuts `text` at 6000 chars and renders at most 40 attribute lines of 200 chars each, phone-scrubbed.

## Evidence

- Reader key, scope gate, title, description, price, address, rooms/floor/area, images, attributes merge, fields, metadata, Product, Capture: `sources/Hata/HataCaptureReader.cs:16-20, 79-168`
- Characteristics grid and the two constant attributes: `HataCaptureReader.cs:170-196`
- Rental breadcrumb gate, URL rules, catalog paging, ExternalKey parsing: `HataCaptureReader.cs:198-240`; scalar reading (numbers kept as raw text): `:266-275`
- Catalog path, section, implied tags, 5 s pacing, plans: `sources/Hata/HataSourceAdapter.cs:11-16, 42-70`; doc: `sources/Hata/hata.md:3-5`
- Envelope build (title/text from Product, price → Amount, address → mentions, geo, Extras source/schemaOrg, Locale → language, no author): `packages/Module/Extraction/RulesPostExtractor.cs:22-58, 66-101, 117-130, 203-224`
- No deterministic listing mapping for `hata.ad.v1`: `packages/Module/Extraction/ListingSchemaMapper.cs:37-50` (the Joymee branch reading the same labels: `:150-170`)
- Prompt renders `attributes` for `hata.ad.v1`, caps of 40 lines × 200 chars, seller empty: `packages/Module/PostExtraction/PostExtractionContent.cs:55-59, 108-147, 154-175`; title/text/place renders: `packages/Module/Tagging/PostTagsContent.cs:59-81`; 6000-char cut: `packages/Module/PostExtraction/PostExtractionOptions.cs:21`
- Examples: `tests/HarvestAdapters.Tests.Unit/Sources/Hata/HataCaptureReaderTests.cs:11, 36-55, 81-99`
- v3 field names: `system/sessions/haven-restart/extract-listing-v3.md:42-112`
