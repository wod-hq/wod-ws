# OLX → harvest mapping

## Summary

- Site: OLX Uzbekistan (`www.olx.uz`, RU and `/oz/` UZ routes). There are seven Tashkent real-estate sections: apartments, houses, daily rentals and commercial premises, each for rent and for sale, all sorted newest first. Every section implies the `listing` tag and a real-estate node, so its ads go straight to `extract-listing`.
- Fetch: a paced (2 s), robots-aware HTML GET of public catalog pages and ad pages. Nothing runs JavaScript and nothing calls an API. The reader parses three things: the DOM (`data-testid` selectors), the JSON-LD `Product` node, and the `ad.ad` object of the `window.__PRERENDERED_STATE__` literal. Catalog pages only discover ad URLs and the next page. No phone-reveal or account endpoint is used.
- Envelope: source fields `olx.ad.v1` with `parserVersion` `olx-html@2`. The post envelope is `wow2.post.v1`. The deterministic projection is `wow2.listing.v1` under rule `housing-listing@1`.
- Placement in the capture: `Capture.Structured[1]` is the metadata node (`reader:"page"`) and holds `sourceFields = {schema, parserVersion, fields}`. `RulesPostExtractor` copies it to `envelope.Extras["source"]`. `Structured[0]` is a normalized schema.org `Product` (copied to `Extras["schemaOrg"]`), and that node is where the envelope's title, text, prices, author and location come from.
- ExternalKey: the alphanumeric ad id after `-ID` in the ad path (regex `…/(obyavlenie|elon)/<slug>-ID<id>.html`). Fixture value: `Ab12`. It stays the same across locale and slug changes. It is not the native numeric `id` (fixture: `1234`).
- "How" below: `rules` means `ListingSchemaMapper` or `RulesPostExtractor` writes the field into `wow2.listing.v1` or the post envelope, which corresponds to the v3 field. That projection is a parallel output: it is not injected into the v3 answer or the prompt. `ai-text` means the value reaches the model only through a rendered prompt variable (`title`, `text`, `attributes`, `seller`, `prices`, `place`, `postedAt`).

## Envelope fields

Paths: `f.` = `sourceFields.fields`; `ad.` = `__PRERENDERED_STATE__.ad.ad` (copied verbatim into `f.<name>` only when `ad.url` carries the same ad id); `attr[...]` = one key of `f.attributes`.

| # | Source field (OLX name/path) | Envelope field | Type | Null? | Example | v3 field | How |
|---|---|---|---|---|---|---|---|
| 1 | Ad URL path `-ID<id>.html` | `f.externalId` | string | never | `Ab12` | — | unused |
| 2 | DOM `[data-testid='offer_title'] h4`, `[data-cy='ad_title']`, `h1`; else JSON-LD `name`; else `ad.title` | `f.title` → `Product.name` → `envelope.Title` | string | never (the read fails without a title) | `Oak desk` | `title` | ai-text |
| 3 | DOM `[data-testid='ad_description'] > div:last-child` innerHTML; else JSON-LD `description`; else `ad.description` | `f.descriptionHtml` (raw HTML); line text → `Product.description` → `envelope.Text` | string (HTML) | sometimes (no description; warning `description_not_published`) | `<p>Full description.</p><p>Second paragraph. Телефон (+998) 71−205−1414.</p>` | all text-only fields (`landmarks`, `rentalTerms`, `noAgents`, `urgent`, tenants, `item.series`, `item.building`, `space.*`, `price.basis`, …) | ai-text |
| 4 | DOM `[data-testid='ad-price-container'] h3` text | `f.priceText`; parsed into `Product.offers.price/priceCurrency` only when JSON-LD has no offer price | string | sometimes | `700 USD`; `1 234,56 у.е.`; `Цена договорная` | `price.amount`, `price.currency`, `price.evidence` | rules (display fallback + `price.raw`) + ai-text (only as the parsed `prices` render, e.g. `listed: 700 USD`) |
| 5 | DOM `[data-testid='ad-posted-at']`, `time[datetime]` | `f.postedAtText` | string | sometimes | `Today 10:00` | — | unused |
| 6 | DOM `[data-testid='user-profile-user-name']` | `f.sellerName` → `offers.seller.name` → `envelope.Author.Name` | string | sometimes | `Public seller`; `+998 90 123 45 67` | — (`author.kind` never gets the name) | unused (the phone rule reads it; no prompt does) |
| 7 | DOM `[data-testid='ad-parameters-container'] p`, `[itemprop='additionalProperty']`, split at the first `:` | `f.attributes` (object string→string; a line with no colon maps label→label) | object<string,string> | never (empty `{}` when absent) | `{"Condition":"Used"}` | see rows 8–28 | ai-text (`attributes` variable, ≤40 lines) |
| 8 | `attr[Количество комнат \| Xonalar soni \| Xonalar]` | `f.attributes.*` | string (integer text) | sometimes | `3` | `item.rooms` | rules + ai-text |
| 9 | `attr[Общая площадь \| Общая площадь, м² \| Umumiy maydon \| Maydon]` | `f.attributes.*` | string (number + `м²`) | sometimes | `98,25 м²` | `item.areaM2.total` | rules + ai-text |
| 10 | `attr[Жилая площадь \| Yashash maydoni]` | `f.attributes.*` | string | sometimes | `60` | `item.areaM2.living` | rules + ai-text |
| 11 | `attr[Площадь кухни \| Oshxona maydoni]` | `f.attributes.*` | string | sometimes | no fixture | `item.areaM2.kitchen` | rules + ai-text |
| 12 | `attr[Площадь участка \| Yer maydoni \| Uchastka maydoni]` | `f.attributes.*` | string (m² or sotka) | sometimes | no fixture | `item.lotArea` | rules (m², or sotka ×100) + ai-text |
| 13 | `attr[Этаж \| Qavat]` | `f.attributes.*` | string (integer text) | sometimes | `5` | `item.floor` | rules + ai-text |
| 14 | `attr[Этажность дома \| Qavatlar soni]` | `f.attributes.*` | string (integer text) | sometimes | `9` | `item.floors` | rules + ai-text |
| 15 | `attr[Высота потолков \| Shift balandligi]` | `f.attributes.*` | string | sometimes | `280` (→ 2.8 m); `2 850` (rejected) | `item.ceilingM` | rules + ai-text |
| 16 | `attr[Планировка \| Rejalashtirish \| Joylashuvi]` | `f.attributes.*` | string, label enum: Раздельная · Смежная · Смежно-раздельная · Alohida · Студия · Studiya · Многоуровневая · Пентхаус · Малосемейка | sometimes | `Смежно-раздельная` | `item.layout` | rules + ai-text |
| 17 | `attr[Санузел \| Sanuzel]` | `f.attributes.*` | string, label enum: Раздельный · Совмещенный · `2 санузла и более` / `2 и более` | sometimes | `2 санузла и более` | `item.bathrooms.type`, `item.bathrooms.count` (min 2) | rules + ai-text |
| 18 | `attr[Ремонт \| Ta’mir \| Ta'mir \| Ta'mirlash]` | `f.attributes.*` | string, label enum: Черновая / Предчистовая / Чистовая отделка · Евроремонт · Yevrota'mir · Авторский проект · Средний · Требует ремонта | sometimes | no fixture | `item.renovation` | rules + ai-text |
| 19 | `attr[Тип жилья \| Uy-joy turi]` | `f.attributes.*` | string, label enum: Новостройки · Новостройка · Вторичный рынок · Ikkilamchi bozor | sometimes | `Вторичный рынок` | `item.propertyType` | rules + ai-text |
| 20 | `attr[Тип строения \| Материал стен \| Qurilish turi \| Devor materiali]` | `f.attributes.*` | string, label enum: Кирпичный · Панельный · Монолитный · Блочный · Деревянный · G'ishtli · Panel · Monolit | sometimes | `Кирпичный` | `item.buildingType` | rules + ai-text |
| 21 | `attr[Год постройки \| Qurilgan yili]`, then `attr[Год постройки/сдачи]` | `f.attributes.*` | string (year, range, or `до`/`старше` YYYY) | sometimes | `1990 – 2000`; `2019` | `item.yearBuilt`, `item.yearBuiltEnd` | rules + ai-text |
| 22 | `attr[Меблирована \| Меблирован \| Mebelli]` | `f.attributes.*` | string (Да/Нет/Ha/Yo'q) | sometimes | no fixture | `furnished` | rules (yes/no only) + ai-text |
| 23 | `attr[Комиссионные \| Komissiya]` | `f.attributes.*` | string (Да/Нет) | sometimes | `Нет` | `rentalTerms.commission` | rules (`hasCommission` bool) + ai-text (a quote from the attribute lines can back the term) |
| 24 | `attr[Период аренды]` | `f.attributes.*` | string, label enum: месяц · сутки · oyiga · kuniga · month · day · night · week · hour · year | sometimes | no fixture | `price.period` | rules + ai-text |
| 25 | `attr[В квартире есть \| Kvartirada bor]` | `f.attributes.*` | string, comma list (Кухня, Интернет, Балкон, Холодильник, Кондиционер, Стиральная машина, Телевизор, Кабельное ТВ, Телефон) | sometimes | no fixture | `apartmentAmenities` (and the `apartment` kind fallback) | rules + ai-text |
| 26 | `attr[Рядом есть \| Yaqinida]` | `f.attributes.*` | string, comma list of 10 labels | sometimes | `Парк, зелёная зона, Школа` | `nearbyAmenities` | rules + ai-text |
| 27 | `attr[Коммуникации]` | `f.attributes.*` | string, comma list (Газ, Вода, Электричество, Отопление, Канализация) | sometimes | no fixture | — (no v3 field; building-scope features in `wow2.listing.v1`) | rules + ai-text |
| 28 | `attr[Бизнес \| Частное лицо \| Biznes \| Jismoniy shaxs]` (mapper: label key; prompt: label or value) | `f.attributes.*` | string | sometimes | `Бизнес` (label-only line) | `author.kind` | rules (`publisher.accountClass`) + ai-text (`seller` variable) |
| 29 | JSON-LD `Product` node whose `url` has the same ad id | `f.originalProduct`; its `offers` are copied into `Product.offers` | object | sometimes | `{"@type":"Product","name":"Structured title","offers":{"price":700,"priceCurrency":"USD","areaServed":{"name":"Tashkent"}}}` | `price.amount`, `price.currency`, `location.*` (areaServed, only when `ad.location` is missing) | rules (`envelope.Prices`, `schemaOrg` cross-check) + ai-text (`prices`, `place`) |
| 30 | `ad.category.url`/`.path`, else breadcrumb `[data-testid='breadcrumbs'] a[href]`, kept only under `/nedvizhimost` (deepest wins) | `f.categoryPath` | string | sometimes (not real estate, or no breadcrumb) | `/nedvizhimost/kvartiry/arenda-dolgosrochnaya` | `propertyKind`, `offerType` | rules only (the AI's `sourceCategory`/`section` come from the harvest section, not from this field) |
| 31 | `ad.id` | `f.id` | integer or string | sometimes (no matched native data) | `1234` | — | unused |
| 32 | `ad.category` | `f.category` | object | sometimes | no fixture | — (read to build #30) | unused |
| 33 | `ad.map.lat`, `ad.map.lon` | `f.map` | object (numbers) | sometimes | no fixture | — (v3 has no lat/lon; `wow2.listing.v1` `place.latitude/longitude`) | rules only |
| 34 | `ad.isBusiness` | `f.isBusiness` | boolean | sometimes | `true` | `author.kind` | rules (`publisher.accountClass`) + ai-text (`seller` = business/private) |
| 35 | `ad.url` | `f.url` | string | sometimes | `https://www.olx.uz/d/oz/obyavlenie/desk-IDAb12.html` | — (identity check only) | unused |
| 36 | `ad.createdTime` | `f.createdTime` → `Capture.PublishedAtUtc` → `envelope.PostedAt` | string (ISO 8601 with offset) | sometimes | `2026-10-08T21:26:22+05:00` | — (prompt `postedAt` is context only) | unused (ai-text context only) |
| 37 | `ad.lastRefreshTime` | `f.lastRefreshTime` | string (ISO 8601) | sometimes | `2026-10-26T05:01:46+05:00` | — | unused (also left out of the content hash) |
| 38 | `ad.validToTime` | `f.validToTime` | string (ISO 8601) | sometimes | `2026-10-26T05:01:46+05:00` | — | unused (left out of the hash) |
| 39 | `ad.isActive` | `f.isActive` | boolean | sometimes | `true` | — (availability gate: `false` rejects the read) | unused |
| 40 | `ad.status` | `f.status` | string (`active`; `inactive`/`removed`/`deleted`/`expired` reject the read) | sometimes | `active` | — | unused |
| 41 | `ad.params` | `f.params` | array of `{key, value}` | sometimes | `[{"key":"floor","value":4}]` | — (the mapper reads the visible attributes instead) | unused (only the content hash `facts` uses it) |
| 42 | `ad.itemCondition` | `f.itemCondition` | string | sometimes | no fixture | — | unused |
| 43 | `ad.price.regularPrice.value` | `f.price.regularPrice.value` | number | sometimes | `800` | `price.amount` | rules only (the AI's `prices` come from #4/#29) |
| 44 | `ad.price.regularPrice.currencyCode` | `f.price.regularPrice.currencyCode` | string (USD · UZS · EUR · RUB · KZT recognized) | sometimes | `USD` | `price.currency` | rules only |
| 45 | `ad.price.negotiable` | `f.price.negotiable` | boolean | sometimes | no fixture | `price.negotiable` | rules only |
| 46 | `ad.price.free` | `f.price.free` | boolean | sometimes | no fixture | `price.amount` (decides whether a zero is kept) | rules only |
| 47 | `ad.salary` | `f.salary` | any | sometimes (non-housing categories) | no fixture | — | unused |
| 48 | `ad.isJob` | `f.isJob` | boolean | sometimes | `false` | — (`true` blocks the whole listing projection) | rules (gate) |
| 49 | `ad.photos` | `f.photos` (also feeds `Capture.Media`) | array of string or `{url}` | sometimes | `https://frankfurt.apollo.olxcdn.com/v1/files/cover-UZ/image;s=1000x750` | — | unused |
| 50 | `ad.location.cityName` | `f.location.cityName`; also `Product.location.address.addressLocality` | string | sometimes | no fixture | `location.city` | rules + ai-text (`place`) |
| 51 | `ad.location.regionName` | `f.location.regionName`; also `Product.location.address.addressRegion` | string | sometimes | no fixture | `location.region` | ai-text only (`place`; the mapper has no region) |
| 52 | `ad.location.pathName` | `f.location.pathName`; also `Product.location.name` | string | sometimes | no fixture | `location.*` (the model chooses) | ai-text only (`place`) |
| 53 | `ad.location.districtName` | `f.location.districtName` | string | sometimes | no fixture | `location.district` | rules only (the normalized `Product.location` leaves it out, so the AI never sees it) |
| 54 | Description `a[href^=tel:\|mailto:]`, `[data-testid='phones-container'] a[href^=tel:]` | metadata `contacts` → `envelope.Contacts` (with seller name, attributes and text, rule `e164-and-email@3`) | array of string | sometimes | `+998901234567` | — | unused (phones are scrubbed from every prompt) |
| 55 | (not a source field) `isNegotiable`, `pricing.period` | — | — | always null today: `olx.ad.v1` has neither key | — | `price.negotiable`, `price.period` | untraced (the mapper reads keys the OLX reader never writes) |

## Capture fields

| Capture field | Filled from | Type | Null? | Example |
|---|---|---|---|---|
| ExternalKey | Ad id parsed from `FinalUrl` (it must equal the id in `RequestUrl`) | string | never | `Ab12` |
| Url | `link[rel=canonical]` if it carries the same id, else `FinalUrl`; query and fragment removed | string | never | `https://www.olx.uz/d/oz/obyavlenie/desk-IDAb12.html` |
| RequestUrl / FinalUrl | Fetched document | string | never | same as Url in the fixtures |
| HttpStatus / ContentType / CapturedAtUtc / Body | Fetched document, unchanged | int? / string? / date-time / bytes | never for HTTP | `200` / `text/html` |
| PublishedAtUtc | `ad.createdTime` when native data matched, else JSON-LD `datePosted`. Only an ISO string with `Z` or an offset counts; it is converted to UTC | date-time | sometimes (warning `publication_time_unresolved`) | `2026-10-08T16:26:22Z` (from `+05:00`) |
| Locale | `<html lang>`, else `uz` for a `/oz/` path, else `ru` | string (a bare `ru`/`uz` as the page gives it, not BCP 47 with script) | never | `ru` |
| Media | `ad.photos`, then JSON-LD `image`, then DOM `[data-testid='swiper-image']`, `.swiper img`, `meta[og:image]`. Only https `*.olxcdn.com` is kept, deduplicated by path without `;s=`, and the unsized URL is preferred. `Kind=Image`, `Position` 0.. | array of `CaptureMedia` | never (empty `[]`; warnings `photos_not_extracted` / `photos_incomplete`) | `https://frankfurt.apollo.olxcdn.com/v1/files/desk-UZ/image` |
| Links | `a[href]` inside the description body (http/https, deduplicated), `{Url, Text}` | array of `CaptureLink` | never (empty `[]`) | no fixture |
| OriginKey | `"olx.uz:ad:" + ExternalKey` | string | never | `olx.uz:ad:Ab12` |
| Structured | `[0]` normalized schema.org `Product` {name, description (line text), url, image[], offers (JSON-LD offers or parsed priceText, plus `seller.name`), location (from `ad.location`)}; `[1]` metadata {reader:`page`, source:`olx-uz`, title, text, author, contacts, sourceFields} | array of JSON | never (always 2 nodes) | `offers.price` `700`, `priceCurrency` `USD` |
| ContentProjection | JSON {parserVersion, key, normalized (volatile keys removed: lastRefreshTime, validToTime, priceValidUntil, validThrough, stats, viewCount, views), attributes, published, links, categoryPath, priceText, facts (11 stable native fields), contacts (sorted)} | string (JSON) | never | no fixture (the test only proves that a refresh-time change keeps the hash and a `params` change alters it) |
| Role / ParentExternalKey | Not set (default `Primary` / null) | enum / string | ParentExternalKey always null | — |
| Warnings | `description_not_published`, `price_not_extracted`, `photos_not_extracted`, `photos_incomplete`, `phone_reveal_required`, `publication_time_unresolved` | array of string | never (may be empty) | `publication_time_unresolved`, `price_not_extracted` |

## Dropped

- Native `ad.ad` keys outside the 17 copied names. `title` and `description` are read only as fallbacks; any user, contact or promotion object is not kept.
- The hidden phone behind `[data-testid='show-phone']`: it is never revealed, only flagged `phone_reveal_required`.
- The page's visible location block and any map text. Location comes only from `ad.location` and `ad.map`.
- `ad.location.districtName` and `ad.map` are stored, but the normalized `Product.location` leaves them out. The AI's `place` therefore never shows the district or the point.
- The relative date text (`Today 10:00`) and `lastRefreshTime`/`validToTime` are stored but feed nothing. The view counts (`viewCount`, `views`, `stats`) are removed from the content hash.
- Recommended and related ads (`listing-grid`, `ad-card`, `property-card`) are removed from the DOM before reading.
- Breadcrumbs and `ad.category` outside `/nedvizhimost` give no `categoryPath`. Non-real-estate ads keep a null path.
- Photos past the first six are listed in Media, but the Files worker copies only the first six into storage.
- `ad.params` (the structured attribute codes) is stored but never mapped. The rules read the visible label text instead.

## Quirks

- Currency: when JSON-LD has no offer price, the reader parses `priceText` with `^amount (USD|UZS|EUR|$|€|so'm|сўм|сум)?`. `$`/`USD` becomes USD, `€`/`EUR` becomes EUR, and any other matched unit becomes UZS. An unrecognized unit such as `у.е.` keeps the amount with no currency, which the mapper flags as `unresolvedCurrency`. The envelope uses upper case (`USD`) while v3 uses `usd`/`uzs`.
- A zero price is dropped when `ad.price.free` is false or the text says `договорн`/`kelish`/`обмен` (no free offer is made up). The mapper also nulls a zero amount that is not confirmed free (`unconfirmedZeroPrice`). Disagreements between the native price, JSON-LD and the visible price raise `priceAmountConflict`/`priceCurrencyConflict`, and the native value wins.
- Areas use a comma decimal plus `м²`/`кв. м`/`m2` (`98,25 м²` reads as 98.25). Lot area in `соток`/`sotka` is converted at ×100 m², and any other unit is rejected as `ambiguousLotUnit`. A ceiling with no unit reads as metres for 2–6 and centimetres for 200–600 (`280` becomes 2.8); anything else is rejected.
- Room and label matching is by alias key (lower case, `ё`→`е`, apostrophes unified) over RU and UZ label variants. The mapper looks the seller badge up by label key only, while the prompt's `seller` also matches it as a value. `Объявление от: Частное лицо` therefore reaches the AI but not the rules.
- `propertyKind` comes from `categoryPath` (`kvartiry`→apartment, `doma`→house, `komnaty`→room, `zemlya`→land). The `/link/url` fallback never fires for OLX because ad URLs are `/d/obyavlenie/...`. Without a category, the kind falls back to apartment if `В квартире есть` exists, or if both `Этаж` and `Этажность дома` exist. Otherwise no projection is made at all. Commercial paths map to no kind.
- `offerType` comes from the path segments `arenda-dolgosrochnaya`/`arenda`/`posutochno_pochasovo`/`ijara` (rent) and `prodazha`/`sotish`/`sotuv` (sale). The AI is never shown `categoryPath`; it sees only the section key (e.g. `apartments-rent`).
- Dates: only `createdTime`/`datePosted` with an explicit offset become `PublishedAtUtc` (`+05:00` is converted to UTC). The prompt receives `postedAt` as `yyyy-MM-dd`.
- Length caps: the prompt text is cut to 6000 characters (`MaxTextChars`). The attributes variable holds at most 40 lines of 200 characters each and is phone-scrubbed. `place` holds at most 5 mentions and `prices` at most 10.

## Evidence

- Reader identity, title, description, price, seller, posted, attributes, media, links, contacts, canonical, locale, sourceFields assembly, warnings and Capture: `sources/Olx/OlxCaptureReader.cs:19-24, 65-152, 154-161`
- Normalized Product (offer copy, priceText parse, zero-price guard, seller, location without district): `sources/Olx/OlxCaptureReader.cs:234-282`
- categoryPath, stable facts, volatile keys, inactive/removed: `sources/Olx/OlxCaptureReader.cs:25-32, 289-339`
- Attribute split, image filter and dedup, timestamp regex, price and negotiation regexes: `sources/Olx/OlxCaptureReader.cs:346-378, 432-436, 467-478`
- Native state and JSON-LD lookup: `sources/Olx/OlxEmbeddedData.cs:10-63`
- `olx.ad.v1` schema (field list and nullability): `sources/Olx/OlxSourceFields.cs:8-59`
- ExternalKey regex, DetailUrl, real-estate path: `sources/Olx/OlxUrls.cs:21-46, 96-103`
- Sections, media limit 6, 2 s pacing: `sources/Olx/OlxSourceAdapter.cs:13-55, 78-81`; doc `sources/Olx/olx.md:1-25`
- Capture record: `packages/Abstractions/Readers/Capture.cs:9-66`
- Envelope build (title, text, author from Product, prices from offers, location, extras source/schemaOrg, contacts, postedAt): `packages/Module/Extraction/RulesPostExtractor.cs:22-58, 66-90, 117-158, 172-180, 203-224`
- OLX rules (kind, layout, bath, finish, unit counts and areas, transaction, price, negotiable, commission, publisher, place): `packages/Module/Extraction/ListingSchemaMapper.cs:37-148, 194-266, 270-303`
- Area, lot, ceiling, year, place, features, label aliases: `packages/Module/Extraction/ListingSchemaMapper.Values.cs:94-157, 175-247, 289-355`
- What the AI sees (variables, attributes render, seller, caps): `packages/Module/PostExtraction/PostExtractionContent.cs:57-59, 80-147, 154-175`; `packages/Module/PostExtraction/PostExtractionDefinitions.cs:26-35`; `packages/Module/Tagging/PostTagsContent.cs:12-13, 76-81`; `packages/Module/PostExtraction/PostExtractionOptions.cs:21`
- Fixtures: `tests/HarvestAdapters.Tests.Unit/Sources/Olx/OlxCaptureReaderTests.cs:17, 143-166, 189-194, 226-230, 262-290, 368-396`; `tests/HarvestAdapters.Tests.Unit/Sources/Olx/OlxSellerPhonesTests.cs:22-32, 67`; `tests/Harvest.Tests.Unit/Extraction/ListingSchemaMapperTests.cs:13-30, 61-72, 107`; `tests/Harvest.Tests.Unit/PostExtraction/PostExtractionContentTests.cs:21-28, 66-74, 92-97`
- v3 target fields: `system/sessions/haven-restart/extract-listing-v3.md` § Fields
