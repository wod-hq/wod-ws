# Domtut → harvest mapping

## Summary

- Site: domtut.uz, the server-rendered new-build catalog (`/catalog-nedvijimosty`, its sections, `comfort|business|premium-class`, `/uz/` variants). Each detail page is a residential complex (ЖК) under `/nedvizhimost/{slug}`, not a single flat. Its price is a "from" price for the whole complex. The one declared section is "New developments" (`ru`). `/filter/` searches, rent included, are not fetched.
- Fetch method: plain HTML GET through Harvest's robots-aware fetcher, paced at 3 s. Plans: `enumerate` → `detail`, plus `check` for availability. The reader parses JSON-LD `Product`, microdata `meta[itemprop]` and HTML selectors, and expands Vue `<template>` blocks first.
- Envelope: `sourceFields.schema = "domtut.ad.v1"`, `parserVersion = "domtut-html@1"`, reader key `domtut-uz`.
- Where it sits: `Capture.Structured = [normalized Product, metadata]`. `Structured[0]` is a reader-built schema.org `Product` (name, description, url, image, offers, location). `Structured[1]` is `{reader:"page", source, title, text, author, contacts, sourceFields{schema, parserVersion, fields}}`. RulesPostExtractor copies `sourceFields` to `envelope.Extras["source"]` and the Product to `Extras["schemaOrg"]`.
- ExternalKey: the numeric post ID from `.property[data-id]` (`^\d{1,12}$`), e.g. `"7"`. It stays the same when the slug is renamed or the locale changes. OriginKey is `domtut.uz:ad:{id}`.
- Deterministic listing mapping: none. `ListingSchemaMapper` handles only `olx.ad.v1` and `joymee.ad.v1`, and the extract-listing prompt renders `attributes` only for OLX, Joymee and HATA. So no v3 field is set by `rules` for Domtut. The AI sees title, text, the `prices` render and the `place` render, and nothing else from this envelope.

Legend for How: `rules` = a deterministic mapper writes the v3 field (none for Domtut). `ai-text (var)` = the value reaches v3 only because the AI reads it in the named prompt variable; for `prices` and `place`, RulesPostExtractor puts the value into the envelope deterministically first. `unused` = stored, but it never reaches the prompt or the schema.

## Envelope fields

| # | Source field (site name/path) | Envelope field | Type | Null? | Example | v3 field | How |
|---|---|---|---|---|---|---|---|
| 1 | `.property[data-id]` | `fields.externalId` | string (digits) | never (the read fails without it) | `"7"` | — | unused |
| 2 | URL path `/nedvizhimost/{slug}` (lower-cased) | `fields.slug` | string | never | `"zhiloj-kompleks-assalom-sohil"` | — | unused |
| 3 | `.object[itemprop='name']`, else `h1`, else JSON-LD `Product.name` | `fields.title`, `Product.name`, `meta.title` → envelope `Title` | string | never (the read fails without it) | `"ЖК «Assalom Sohil»"` | `title`; also hints `item.building`, `propertyKind` | ai-text (`title`) |
| 4 | `#description .description .content` innerHTML, else JSON-LD `Product.description` | `fields.descriptionHtml` | string (raw HTML) | sometimes (no description block and no JSON-LD description) | `"<h3>Жилой комплекс «Assalom Sohil»</h3><p><br />Комплекс из 13 корпусов…"` | — | unused (HTML form) |
| 5 | the same block, flattened one line per `p/li/br/div/h*` | `Product.description`, `meta.text` → envelope `Text` | string | sometimes: `""` in the Product when there is no description; the envelope `Text` is then null | `"Жилой комплекс «Assalom Sohil»\nКомплекс из 13 корпусов переменной этажности в Яшнабадском районе.\nИнфраструктура…"` | all text-read fields: `item.*`, `apartmentAmenities`, `nearbyAmenities`, `landmarks`, `rentalTerms`, `offerType`, `author.kind`, `fieldEvidence.*` | ai-text (`text`, cut to 6000 chars) |
| 6 | `.price-block .main-price` text, or `.label-negotiate` when the block has `price-negotiate` | `fields.priceText` | string | sometimes (no price block) | `"от 1 262 976 300 сум"`; negotiable: `"Цена по запросу"` | (`price.evidence` would want it) | unused |
| 7 | amount: `.main-price .price` → `meta[itemprop=lowPrice]` → `meta[itemprop=price]` → JSON-LD `offers.lowPrice` → `offers.price` (`.price[uzs]` attribute fills an empty span) | `Product.offers.lowPrice` (from-price) or `Product.offers.price` → envelope `Prices[0]` (`Min` or `Amount`, Role `Listed`) | string of digits (`^\d+(\.\d{1,2})?$`, > 0) | sometimes (negotiable or not found; `offers` then has no amount and warning `price_not_extracted`) | `"1262976300"` → render `listed: 1262976300– UZS` | `price.amount` | ai-text (`prices`) |
| 8 | currency: `.main-price .price_postfix` (сум/so'm/uzs → UZS, $/usd/у.е → USD, €/eur → EUR) → `meta[itemprop=priceCurrency]` → JSON-LD `offers.priceCurrency` | `fields.currency`, `Product.offers.priceCurrency` → `Prices[0].Currency` | string, ISO-4217-like (any 3 letters from meta) | sometimes (unknown postfix and no meta) | `"UZS"` | `price.currency` (`uzs` · `usd` · `unsure`) | ai-text (`prices`) |
| 9 | `.main-price .price-from`, or price text starting with `от ` | `Product.offers.@type` | enum `AggregateOffer` · `Offer` | null when there is no amount (the key is then absent) | `"AggregateOffer"` | `price.amount` (range shape: the render shows `min–`) | ai-text (`prices`) |
| 10 | `.price-block > span` that contains `м²`/`m²` | `fields.pricePerMeterText` | string | sometimes | `"18 864 471 сум за м²"` | (`price.basis` per-square-meter) | unused |
| 11 | `.price-block.price-negotiate` class | `fields.priceNegotiable` | boolean | never | `false` (negotiable variant: `true`) | `price.negotiable` | unused |
| 12 | `.price-block meta[itemprop=availability]`, else JSON-LD `offers.availability` | `fields.availability`, `Product.offers.availability` | string (schema.org URL) | sometimes | `"http://schema.org/InStock"` | — | unused |
| 13 | `.updated` | `fields.updatedText` | string (raw, `dd.MM.yyyy` inside) | sometimes | `"Обновлено 12.11.2026"` | — | unused |
| 14 | `nav .author a` | `fields.sellerName`, `Product.offers.seller.name`, `meta.author` → envelope `Author.Name` | string | sometimes | `"Golden House"` | (`author.kind`) | unused (envelope `Author` is set by rules, but no prompt variable renders it; `seller` reads empty for this schema) |
| 15 | `nav .author` (full text) | `fields.authorText` | string | sometimes | `"Объявление от застройщика: Golden House"` | (`author.kind` = developer) | unused |
| 16 | `.slideshow-text address` (full text) | `fields.address`, `Product.location.name` → Location mention (Venue) | string | sometimes | `"Ташкент, Яшнабадский, ул Фаргона йули, д. 6"` | `location.address` | ai-text (`place`) |
| 17 | `address a[href*='city=']` text | `fields.city`, `Product.location.address.addressLocality` → mention (City) | string | sometimes | `"Ташкент"` | `location.city` | ai-text (`place`) |
| 18 | `address a[href]` with a `district=` param, link text | `fields.district`, `Product.location.address.addressRegion` → mention (Region) | string | sometimes | `"Яшнабадский"` | `location.district` (the envelope labels it a Region; `place` is a flat list) | ai-text (`place`) |
| 19 | `district=` query value (unescaped) | `fields.districtKey` | string (site slug) | sometimes | `"yashnobod"` | — | unused |
| 20 | text nodes of `address` (outside links), trimmed of `,`/space, else JSON-LD `address.streetAddress` | `fields.street`, `Product.location.address.streetAddress` → mention (Street) | string | sometimes | `"ул Фаргона йули, д. 6"` | `location.address`; `landmarks` (`street`) | ai-text (`place`) |
| 21 | `#map[v-bind]` → `initMap('lat,lng')` | `fields.coordinates`, `Product.location.geo` → envelope `Location.Geo` | object `{latitude: string, longitude: string}` | sometimes (no map or out of range) | `{"latitude":"41.28287003","longitude":"69.30810179"}` | — (v3 has no coordinates) | unused (the `place` render leaves out geo) |
| 22 | `.property` class `status-*` | `fields.status` | string | sometimes (no status class) | `"publish"` | — | unused (trash/deleted/draft/private/expired/archive fail the read) |
| 23 | `main.gallery-card .line-offers a` text (distinct) | `fields.labels` | array of string | never (can be empty) | `["Ипотека 0%","Готов к заселению","Скидка до 63148816 сум"]` | (`rentalTerms`/financing hints) | unused |
| 24 | `#important .list-imp .stat` (`.gray` → `b`), `#specs .spec-list .item` (`.name` → `.val`), `#location .map-info .item` (`b` → `span`); first label wins, case-insensitive | `fields.attributes` | object string→string | never (can be empty) | `{"Класс жилья":"Комфорт","Срок сдачи":"2026-06-01","Этажность":"9","Ремонт":"Нет","Кол-во корпусов":"13","Лифт":"4","Город":"Ташкент","Район":"Яшнабадский","Адрес":"ул Фаргона йули, д. 6","Метро":"Технопарк на транспорте 1.8 км 7 мин"}` | would feed `item.floors`, `item.renovation`, `item.propertyType`, `landmarks` (metro) | unused (`domtut.ad.v1` is not in the `attributes` render's schema list; the strings only feed the contact rule) |
| 25 | `#layouts .floor-plans .plan-row`: `.plan_title` text nodes, leading digits, `.meter`, `.price-total .price[uzs]`, `.price-meter .price[uzs]`, `.plan-head > a` | `fields.layouts[]` `{title, rooms, area, price, pricePerMeter, offers}` | array of object, every member a string or null | never (can be empty; rows without a title dropped) | `{"title":"3 — комнатные","rooms":"3","area":"от 67 м²","price":"1262976300","pricePerMeter":"18864471","offers":"1 предложение"}` (title and offers derived from the fixture markup) | (`item.rooms`, `item.areaM2.total` per layout) | unused |
| 26 | JSON-LD `Product` whose `url` slug matches the page | `fields.originalProduct` | object (raw JSON-LD) | sometimes (absent, malformed or another slug) | `{"@type":"Product","name":"ЖК «Assalom Sohil»","offers":{"@type":"AggregateOffer","lowPrice":1262976300,"priceCurrency":"UZS",…},…}` | — | unused (only a fallback source for rows 3, 4, 7, 8, 12, 20, 27) |
| 27 | photos: `[data-fancybox=main-gallery][data-src]`, `main.gallery-card img[itemprop=image]`, `og:image`, JSON-LD `image`; only `/resources/uploads/(property|thumbs)/…jpg|png|webp` on domtut hosts; the full photo wins over its `thumbs/` copy | `Product.image` → envelope `Media` | array of string (https URL) | never (can be empty; warning `photos_not_extracted`) | `["https://domtut.uz/resources/uploads/property/zhiloj-kompleks-assalom-sohil/main_0.jpg", "…/main_1.jpg"]` | — | unused |
| 28 | `link[rel=canonical]` when its slug matches, else the final URL; query and fragment stripped | `Product.url` | string (URL) | never | `"https://domtut.uz/nedvizhimost/zhiloj-kompleks-assalom-sohil"` | — | unused |
| 29 | `tel:` / `mailto:` hrefs inside the description | `meta.contacts` → envelope `Contacts` (rule `e164-and-email@3`) | array of string | never (can be empty) | `[]` (the fixture's only description link is https) | — | unused |

## Capture fields

| Capture field | Filled from | Type | Null? | Example |
|---|---|---|---|---|
| ExternalKey | `.property[data-id]` (numeric) | string | never | `"7"` |
| Url | canonical (row 28) | string | never | `"https://domtut.uz/nedvizhimost/zhiloj-kompleks-assalom-sohil"` |
| RequestUrl / FinalUrl | the fetched document | string | never | `"https://domtut.uz/nedvizhimost/zhiloj-kompleks-assalom-sohil"` |
| HttpStatus / ContentType / CapturedAtUtc / Body | the fetched document | int? / string? / DateTimeOffset / bytes | never in practice | `200` / `"text/html"` / no fixture value (test uses `UtcNow`) / page bytes |
| PublishedAtUtc | always `null`: Domtut states no publication time (warning `publication_time_unresolved`) | DateTimeOffset? | always null | `null` |
| Locale | `<html lang>`, else `uz` for `/uz/` paths, else `ru` | string | never | `"ru"` |
| OriginKey | `"domtut.uz:ad:" + id` | string | never | `"domtut.uz:ad:7"` |
| Structured | `[normalized Product, metadata]` (see Summary) | array of JSON | never | 2 nodes |
| Media | row 27, `Kind = Image`, `Position` = index | array of CaptureMedia | never (can be empty) | 2 images, `main_0.jpg`, `main_1.jpg` |
| Links | `a[href]` inside the description body, http(s) only, distinct by URL, `{Url, Text}` | array of CaptureLink | never (can be empty) | `[{Url:"https://gh.uz/sohil/?utm_source=domtut", Text:"Подробнее на сайте"}]` |
| Warnings | `description_not_published`, `price_not_extracted`, `photos_not_extracted`, always `publication_time_unresolved` | array of string | never | `["publication_time_unresolved"]` |
| ContentProjection | JSON `{parserVersion, key, normalized, attributes, layouts, labels, links}`; leaves out `updatedText` and `priceValidUntil` so the daily stamp does not change the hash | string | never | stays the same across a `Обновлено 12.11 → 13.11` change (test) |
| Role / ParentExternalKey | defaults | — | Primary / null | — |

## Dropped

- Per-unit cards inside each layout (`article.card_plan`): exact area (`66.95 м²`), `Корпус: 4`, `Этаж: 12 из 9`, `Отделка: Чистовая`, the per-plan link `?plan=…` and the plan image (`macrocrm.gh.uz`, an off-site host).
- Phone numbers (`[itemprop=telephone] content`), the realtor-offer carousel (`#layouts-realtors`, its `article.property-card` is removed), map markers of nearby complexes (`#location .markers`, removed) and reviews (`#reviews`).
- `meta[itemprop=priceValidUntil]`, `og:description`, the JSON-LD `Organization` and the SEO `SaleEvent` nodes. The `SaleEvent` matters: it is never chosen as the post's structured node, so the post stays a Listing and not an Event.
- Gallery videos (the YouTube `data-src`; the photo regex refuses them) and thumbnails that have a full twin.
- The developer link `Застройщик Golden House` in `.slideshow-text` (only `nav .author a` is read), the bot-only `<template v-if="window.bot">` address table (expanded but not read) and label link targets (`/catalog-nedvijimosty/ipoteka`).
- Catalog cards' own facts (`Сдан 2023`, the class label, the card price); discovery keeps only the detail URL.

## Quirks

- Price: a complex shows a "from" price, so the Product gets `AggregateOffer.lowPrice`. RulesPostExtractor stores it as `Min` with no `Amount`, and the prompt reads `listed: 1262976300– UZS`, an open range. Amounts are whole сум taken from the `uzs` attribute or the digit text. Per-m² and layout prices never reach the prompt.
- Price on request (`price-negotiate`): no amount and no `offers` price, `priceText = "Цена по запросу"`, `priceNegotiable = true`. The prompt gets `prices: none`, and nothing tells the AI the price is negotiable.
- Currency: the visible postfix wins over the microdata. Alias table: сум/сўм/so'm/som/uzs → UZS; $/usd/у.е/y.e → USD; €/eur → EUR. Any 3-letter `priceCurrency` meta value passes as-is, upper-cased.
- Area: kept only as display text with units (`"от 67 м²"` in layouts). No number is parsed, and none reaches the prompt.
- Rooms: only per layout, as leading digits of the `.plan_title` (`"3 — комнатные"` → `"3"`). A complex page has no single room count, so v3 `item.rooms` for a ЖК post comes only from free text.
- Location: city and district come from link texts in `address`, and `districtKey` from the `district=` slug. The envelope labels the district as a Region mention. `place` renders a flat comma list (`ЖК…`, `Ташкент`, `Яшнабадский`, street), so the AI decides city vs district.
- Dates: `updatedText` (`dd.MM.yyyy`) and `Срок сдачи` (completion date, an attribute) are stored as text only. `PublishedAtUtc` is always null, so `postedAt` reads `unknown; first seen …`.
- Length caps: the reader caps nothing. The prompt cuts `text` at 6000 chars (`PostExtractionOptions.MaxTextChars`). The separate `domtut.rental.v1` import path (MarketplaceListingImport) caps the description at 24000, the title at 500, 40 attributes and 30 images. It is a different schema from this reader's.

## Evidence

- Reader identity, ExternalKey, slug, title, description, text flattening: `sources/Domtut/DomtutCaptureReader.cs:22-25, 55-83, 266-275, 441-457`
- Price, currency, from/negotiable, per-m², availability, updated, seller: `DomtutCaptureReader.cs:70-72, 85-101, 400-421`
- Address, city, district, districtKey, street, geo: `DomtutCaptureReader.cs:103-117, 388-398, 500-503`
- Attributes, layouts, labels, media, links, contacts, canonical: `DomtutCaptureReader.cs:119-141, 297-337, 510-513`
- Normalized Product, fields dict, metadata, warnings, Capture, ContentProjection: `DomtutCaptureReader.cs:143-199`
- Original JSON-LD Product selection: `DomtutCaptureReader.cs:339-363`; removed statuses: `:277-283, 492-493`
- Routes, catalog paths, robots-refused filters: `sources/Domtut/DomtutUrls.cs:12-13, 21-25, 100-106`; section and 3 s pacing: `sources/Domtut/DomtutSourceAdapter.cs:19-21, 38-55`; doc: `sources/Domtut/domtut.md:7-12`
- Envelope build (title/text from Product, prices Min vs Amount, location mentions and geo, seller → author, Extras source/schemaOrg, contacts from metadata and attributes): `packages/Module/Extraction/RulesPostExtractor.cs:22-58, 66-101, 117-138, 203-224`
- No deterministic listing mapping for `domtut.ad.v1`: `packages/Module/Extraction/ListingSchemaMapper.cs:37-50`
- Prompt variables (title, text, place, prices; attributes only for olx/joymee/hata; seller empty for others): `packages/Module/PostExtraction/PostExtractionContent.cs:49-55, 80-97, 108-147, 154-175, 194-197`; renders: `packages/Module/Tagging/PostTagsContent.cs:59-81`; 6000-char cut: `packages/Module/PostExtraction/PostExtractionOptions.cs:21`
- Product detection: `packages/Module/Readers/ReaderSupport.cs:171-177`
- Separate import schema `domtut.rental.v1` and its caps: `sources/Module/Marketplace/MarketplaceListingImport.cs:43-98` (schema at :88); profile `sources/Module/Marketplace/MarketplaceProfiles.cs:35-36`
- Examples: `tests/HarvestAdapters.Tests.Unit/Sources/Domtut/DomtutPages.cs:30-57`; asserted values: `tests/HarvestAdapters.Tests.Unit/Sources/Domtut/DomtutCaptureReaderTests.cs:110-200`
- v3 field names: `system/sessions/haven-restart/extract-listing-v3.md:42-112`
