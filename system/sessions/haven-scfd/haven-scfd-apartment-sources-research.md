# Tashkent apartment sources -- SCFD research

*Last updated: 2026-11-26 11:17 PM*

Source-by-source research for Haven's SCFD (`harvest-prod`), mapped onto [haven-scfd.md](haven-scfd.md): the `haven`
profile (OLX ×3, Joymee, BirBir ×2, Domtut), `discover` / `harvest` stages with `batch`, `gapMs`, `parallel`, the
sourcing rules in #14 (paced, inside `robots.txt`, no challenge solving, contacts kept out of prompts, evals and logs)
and the D1 egress.

- Method: every web read happened on 2026-11-26 through a one-request-per-URL fetcher (WebFetch: not the VPS, not
  Chrome, not curl), ~60 requests over 14 hosts, at most 11 to one host (`birbir.uz`, mostly `robots.txt` and
  sitemaps); repeat reads only to get verbatim `robots.txt` lines or later offsets of a sitemap; Uysot tried 3 times
  over the session
- WebFetch returns the page converted to markdown, so raw `<script>` contents (`__NEXT_DATA__`, JSON-LD) are mostly
  invisible to it; "not seen" below means not visible through that view, not proven absent
- Anti-bot results describe WebFetch's egress only; they do not predict how sites answer the VPS address or harvest's UA
- Listing counts are what each site displays or what its API returns; none were cross-checked
- Market flow: the Institute for Macroeconomic and Regional Studies counted ~18,100 Tashkent rental ads posted in
  May 2026 and 22,800 in April ([Kun.uz, 2026-06-10](https://kun.uz/en/news/2026/06/09/tashkent-rental-market-sees-10-annual-price-growth-as-housing-supply-drops-00990d));
  the article names no platforms

## Summary

| Source | Listings (Tashkent apartments, rent) | Structure | API | `robots.txt` | Anti-bot | Fit |
|---|---|---|---|---|---|---|
| OLX.uz | page: "более 1 000"; facet "Квартиры 15,743"; API cap 1,000 per query | HTML, 40 per page, 25 pages; JSON `/api/v1/offers/` | site JSON API, undocumented; no read feed | allows `/api/v1/offers/` and `?page=`; disallows `*/search/`, `*/ajax/`, contact paths, `*/i2/*` | CloudFront 403 to the VPS address and to non-browser clients (track); WebFetch was served | in use; high value; API switch is low effort; blocked until D1 |
| Joymee | `filtered_count` 10,181 (83,153 total) | SPA; JSON `api.joymee.uz` | app API, undocumented, used by SCFD | site allows all but `/auth/`, `/profile`, `/favorites`, ...; API host has none (404) | none seen; no challenge from the VPS (track) | in use; high |
| BirBir | unknown (pages 403 to WebFetch) | HTML with a JSON-LD `Product` (SCFD reader) | none found | `Disallow: *?` (every query URL), `*search`; sitemaps open | Cloudflare challenge to the VPS (track); 403 to WebFetch | in use; blocked; medium |
| Domtut | 2,625 offers, 40 per page | server-rendered HTML; date on the detail page | none found | allows `/nedvizhimost/`; disallows `*sort=*` and price, area, floor filters | none seen | medium value; low-medium effort |
| Uybor | API `total` 10,164; SEO page "10 825 объявлений" | Next.js shell; JSON `api.uybor.uz/api/v1/listings` | site JSON API, undocumented | site: only `/admin/`, `/cgi-bin/`, `/tmp/`; API host has none (404) | none seen | high value; low effort; best next add |
| Realting.uz | 2,868 rental apartments (30 per page) | server-rendered HTML | none found | `Disallow: /*?`, `/*=*`, `/*&`; `Allow: /*?page=*` | none seen | medium value; medium effort; agency-heavy |
| Uysot | unknown | unknown | none found (sells a developer CRM) | unknown (429) | HTTP 429 on 3 of 3 single requests | low for rent; new-build sale |
| Immo.uz | not shown | server-rendered; sale and new-build | none; `/api/` disallowed | disallows `/api/`, `/ajax/`, `/*.html$`, `/*location*` | none seen | low for rent |
| Telegram channels | `@kvartira_dom_arenda` 34.2K subscribers, `@arentash` 20.1K | `t.me/s/<channel>` HTML, one listing per post | none | `t.me/robots.txt` 404 | none seen (workspace probe: ~45 requests, no 429) | medium-high value; low effort if Ocharo's Telegram reader fits |

## OLX.uz

- URL: <https://www.olx.uz/nedvizhimost/kvartiry/arenda-dolgosrochnaya/tashkent/>; owner Grupa OLX (App Store publisher,
  per [search result](https://apps.apple.com/uz/app/id665094472?l=en-gb)); languages Russian, Uzbek (`/oz/...`)
- Size: the Tashkent long-term rent page shows "Мы нашли более 1 000 объявлений" and facet counts "Квартиры 15,743",
  "Комнаты 2,647" (scope of the facets not verified) ([page](https://www.olx.uz/nedvizhimost/kvartiry/arenda-dolgosrochnaya/tashkent/))
- Market position: Uzbekistan's competition committee named OLX a dominant operator (search snippet,
  [anhor.uz](https://anhor.uz/news/olx-dominant-rynok-uzbekistan-antimonopoly/), not opened)
- List page: 40 cards; each shows photo, title, price in сум or "Договорная", district and city, date or "Сегодня" with
  a time; rooms and area appear only in the title; filters for currency, rooms, area, furnished, commission, floor,
  floors, seller type `Бизнес` / `Частное`
- JSON API `GET /api/v1/offers/?offset=&limit=&...` answered WebFetch with `data`, `metadata`, `links`
  ([sample](https://www.olx.uz/api/v1/offers/?offset=0&limit=1&query=kvartira)):
  - offer keys: `id`, `url`, `title`, `description`, `created_time`, `last_refresh_time`, `pushup_time`,
    `valid_to_time`, `status`, `offer_type`, `params`, `key_params`, `promotion`, `business`, `user`, `contact`,
    `location`, `map`, `photos`, `category`, `partner`, `shop`, ...
  - `params`: `price` (value, currency `UYE`/UZS, negotiable), `number_of_rooms`, `total_area`, `total_living_area`,
    `floor`, `total_floors`, `house_type`, `wc`, `furnished`, `ceiling_height`, `comission`
  - `metadata.total_elements` and `visible_total_count` both read `1000`; `links.next` gives the next offset
  - a list item already carries description, params, photos, location and the `business` flag, so a list walk may
    replace the 144 KB-compressed detail fetch (track #3) -- untested
- Pagination and freshness:
  - HTML: `?page=N`, 25 pages; default sort "Рекомендованное вам"
  - OLX serves at most 1,000 results per query: the API metadata says 1000, and a third-party scraper documents "OLX
    serves at most 1,000 results per query, however you page" and splits by price bands
    ([Apify actor](https://apify.com/lowlanddata/olx-uz-scraper.md))
  - `sort_by=created_at:desc` with guessed `category_id=1147&region_id=5` returned a Tashkent real-estate offer created
    2026-11-12 first (category `2155`); the sort and the IDs stay unconfirmed (promoted offers may lead)
- `robots.txt` (fetched 2026-11-26, [file](https://www.olx.uz/robots.txt)): `User-agent: *`, no `Crawl-delay`, ends
  `Allow: /`; lines that matter:
  - `Disallow: */search/` · `Disallow: */searchform/` · `Disallow: */ajax/` · `Disallow: */list/next/` ·
    `Disallow: */list/prev/`
  - `Disallow: */obyavlenie/contact/` · `Disallow: */i2/obyavlenie/contact/*` · `Disallow: */i2/*`
  - `Disallow: */api/v1/users/me/` · `Disallow: */api/v1/offers/*/page-views/` ·
    `Disallow: */api/v1/offers/*/suggested/` · `Disallow: */api/v1/targeting/` · `Disallow: */api/v1/offers/metadata/` ·
    `Disallow: /api/open/oauth/token/`
  - so `/api/v1/offers/?...`, `/api/v1/offers/<id>/` and HTML `?page=N` are not disallowed
- Terms: `/terms/` redirects (301) to a help.olx.uz article that renders only with JavaScript; clauses on automated
  access not read (gap)
- Anti-bot:
  - track (own runs): the VPS got 403 after ~40 requests at 2 s and after 10 at 15 s; from the Mac, CloudFront answered
    403 to harvest's UA and to curl while Chrome on the same address was served
  - this session: WebFetch got `robots.txt`, a list page and 2 API calls with no refusal
  - the Apify actor says "Datacenter proxies are sufficient" and retries blocked requests on a fresh session
    ([Apify actor](https://apify.com/lowlanddata/olx-uz-scraper.md); third-party claim)
- API or feed: OLX Group's Partner API serves CRM publishing of ads; no read feed and no sign that olx.uz is enabled
  ([developer.olxgroup.com FAQ](https://developer.olxgroup.com/faq), search snippet)
- SCFD fit:
  - value: the largest supply; `business` flag; structured `params`
  - effort: low -- a JSON list reader on `/api/v1/offers/` next to the HTML reader
  - risks: blocked until D1; the 1,000 cap means discover can only cover the newest 1,000 per query, so a backlog needs
    filter splits (district, rooms, price band); `user` and `contact` objects must be dropped at capture (#14)

## Joymee

- URL: <https://joymee.uz/>; owner "KABIRJANOV IT GROUP, MCHJ" (site footer); App Store provider Javohir Kabirjanov
  ([App Store](https://apps.apple.com/cm/app/joymee/id6743630923), search snippet); web UI in Uzbek only; ads in
  Russian and Uzbek
- Size: the API answers `total_count` 83,153 and `filtered_count` 10,181 for Tashkent long-term apartment rent
  ([API](https://api.joymee.uz/api/v1/announcement/?deal_type=2&property_type=1&region=59&ordering=newest&page=1&perPagePlain=1));
  `sitemap-listings-1.xml` is 6.4 M characters (~45K URLs at ~140 characters each -- estimate)
- Structure:
  - web: client-rendered; the served text of `/announcements/617969` holds only title, price "700 y.e." and district
  - list API `GET https://api.joymee.uz/api/v1/announcement/?deal_type=2&property_type=1&region=59&ordering=newest&page=N&perPagePlain=N`
    (SCFD's catalog, [JoymeeSourceAdapter.cs:13][joymee-adapter]): `page`, `total_pages`, `next`, `previous`,
    `total_count`, `filtered_count`, `results[]`; an item holds `id`, `title`, `pricing{currency, price, price_from,
    price_to, currency_display}`, `status`, `image` (one), `ads_at`, `address_line`, `created_by{... first_name,
    last_name, full_name, avatar}` -- no rooms, area or account type
  - detail API `GET /api/v1/announcement/<id>/` ([sample](https://api.joymee.uz/api/v1/announcement/617969/)):
    `deal_type`, `property_type`, `category`, `advertiser_type`, `advertiser_type_locked`, `description`, `district`,
    `region`, `media[].file.url`, `pricing`, `detail{room_quantity, area_m2, floor_number, floors_count, ...}`,
    `ads_at`, `previous_price`, `mortgage_available`, plus `phone_number`, `seller`, `location`
- Pagination and freshness: `ordering=newest`, `page=N`; `ads_at` is the only date; `perPagePlain=1` still gave
  `total_pages` 2,517 for 10,181 items (~4 per page), so page size is not what `perPagePlain` suggests -- unexplained
- `robots.txt` (fetched 2026-11-26, [file](https://joymee.uz/robots.txt)): `User-agent: *`, `Allow: /`,
  `Disallow: /auth/`, `Disallow: /profile`, `Disallow: /favorites`, `Disallow: /announcements/entity`,
  `Disallow: /seller/search`, `Disallow: /*?*tab=map`, `Disallow: /components`; `api.joymee.uz/robots.txt` answers 404
  ([file](https://api.joymee.uz/robots.txt))
- Terms: `/privacy-policy` ("Ommaviy offerta") loaded; no clause on automated access in its served text
  ([page](https://joymee.uz/privacy-policy))
- Anti-bot: none seen (6 site requests, 3 API requests); track: `harvest-prod` capture and discover/harvest ran with
  no challenge (58 → 178 posts)
- API or feed: the app API above; no documentation or partner feed found
- SCFD fit:
  - value: high -- volume source; `advertiser_type` lifted author accuracy once rendered into `{{seller}}` (track #5)
  - effort: done; check that harvest reads the detail API for `detail.*`, and why the page size ignores `perPagePlain`
  - risks: `phone_number`, `seller`, `location`, `created_by` names -- the open S38 question in
    [tasks-scfd.md][tasks-scfd]; undocumented API may change

## BirBir

- URL: <https://birbir.uz/>; owner ООО DOSKA, brand BirBir, launched 2024
  ([yellowpages.uz](https://www.yellowpages.uz/kompaniya/doska), [Kun.uz 2025-04-10](https://kun.uz/en/news/2025/04/10/uzbekistans-e-commerce-evolution-marketplaces-classifieds-and-birbirs-platform-with-10m-investment));
  company-stated >500K monthly users by May 2025 and ~$10M raised (search summaries of Kun.uz and
  [Forbes.kz](https://forbes.kz/articles/birbir-novyy-klassifayd-v-uzbekistane-game-changer-v-tsentralnoy-azii-ef6b43));
  languages Russian (`/ru/`), Uzbek (`/uz/`)
- Size: rental count unknown -- the category page answered 403 to WebFetch
- Structure (from SCFD's reader, not re-observed):
  - catalog `https://birbir.uz/ru/tashkent/cat/nedvizhimost/arenda/kvartiry`, query-free
    ([BirBirSourceAdapter.cs:14][birbir-adapter]); 3 s minimum delay (`:54`)
  - detail `/uz/toshkent/cat/kochmas-mulk/ijara/kvartiralar/o/<slug>`; the reader parses
    `script[type='application/ld+json']` as a `Product` with attributes and images
    ([BirBirCaptureReader.cs:170][birbir-reader]); images on `img.birbir.uz`
  - no account type: `{{seller}}` and `{{attributes}}` render empty for BirBir
    ([haven-scfd-classification-eval-draft.md](haven-scfd-classification-eval-draft.md))
- Sitemaps: index of 326 sub-sitemaps, all `lastmod` 2026-11-25: 308 category, 12 offer (`offer.ru.xml`,
  `offer.uz.xml`, `.2`-`.6`), region, misc, blog ([index](https://birbir.uz/sitemap.xml)); `offer.ru.xml` exceeds
  10 MB; `category.all.ru.xml` uses `/ru/all/cat/<path>`
- Pagination and freshness: unknown; `robots.txt` rules out `?page=` style URLs, so query-free paths and sitemaps are
  the only compliant discovery
- `robots.txt` (fetched 2026-11-26, [file](https://birbir.uz/robots.txt)): `User-agent: *` · `Disallow: *?` ·
  `Disallow: *search` · `Disallow: *favorites` · `Disallow: /cdn-cgi/` · `Disallow: /ru/similar/` ·
  `Disallow: /uz/similar/` · `Sitemap: https://birbir.uz/sitemap.xml` · `Host: birbir.uz`; no `Crawl-delay`
- Terms: not found (gap)
- Anti-bot:
  - track (own runs): Cloudflare challenge on the first request from the VPS; rentals captures got 0
  - code: the reader detects `#challenge-form, #cf-challenge-running` ([BirBirCaptureReader.cs:45][birbir-reader])
  - this session: 403 on the homepage and the rental category; `robots.txt` and sitemaps served
- API or feed: none found
- SCFD fit:
  - value: medium -- growing general classified, Uzbek-language supply, no structured author kind
  - effort: done; blocked
  - risks: Cloudflare; #14 forbids challenge solving, so BirBir stays off until a D1 exit is served without a
    challenge; sitemap discovery costs >10 MB a file against per-GB billing

## Domtut

- URL: <https://domtut.uz/>; owner "WEBNOW" MChJ, media registration 1649 (footer); languages Russian, Uzbek (`/uz/`);
  Android app `uz.domtut.app` ([home](https://domtut.uz/))
- Size: home counts Купить 30,436 · Снять 2,625 · Новостройки 497 · Дома и участки 6,412 · Для бизнеса 686; the
  long-term apartment rent page reads "2625 предложений"
  ([page](https://domtut.uz/filter/search?format=rent&duration=31&object=apartment))
- Structure:
  - rent URLs: `/filter/search?format=rent`; long-term `&duration=31`; daily `&duration=1`;
    `&object=apartment|house|commercial`
  - list page is server-rendered: 40 cards with "2к квартира, 58 м²", price in UZS, complex name, address and
    district, a description block (floor, metro, rooms, area, monthly USD price), label "Пользователь"; photos
    load lazily (base64 placeholders)
  - detail `/nedvizhimost/<id>-<rooms>komn-kv<area>` ([sample](https://domtut.uz/nedvizhimost/390458-2komn-kv58)):
    UZS price, "Цена по запросу", USD in the description, rooms, area, floor, district, address, metro with
    distance, publication date (29.04.2024 on the sample), poster type and listing count, contacts behind a button
  - data quality: conflicting values on the same ad (floor 7/12 vs 7/10; UZS vs USD; "Этаж: 12 из 4" on a card)
- ✗ refuted: "Domtut serves rent through JavaScript search" ([haven-restart.md:175][haven-restart]) -- the first
  page and `&page=2` came back server-rendered
- Pagination and freshness: no pager in the served text; `&page=2` returned 40 different cards (first IDs `326500`,
  `407047`, `382716`), so `page=` likely works; no date on cards; no compliant sort (`*sort=*` disallowed); the
  2024-dated sample shows old ads stay listed
- `robots.txt` (fetched 2026-11-26, [file](https://domtut.uz/robots.txt)): `User-agent: *` · `Allow: /$` ·
  `Allow: /uz/$` · `Allow: /blog/` · `Allow: /nedvizhimost/` · `Allow: /catalog-nedvijimosty/` · `Disallow: /404` ·
  `Disallow: *sort=*` · `Disallow: *lat=*` · `Disallow: *height=*` · `Disallow: *floor=*` · `Disallow: *max-price=*` ·
  `Disallow: *min-price=*` · `Disallow: *min-area=*` · `Disallow: *max-area=*` · (also `*no_first_floor=*`,
  `*no_last_floor=*`, `*heat_system=*`, `*max-floor=*`, `*min-floor=*`); no `Crawl-delay`; no rule covers
  `/filter/search?format=rent&duration=31&object=apartment&page=N`
- Terms: not read (gap)
- Anti-bot: none seen (6 requests)
- API or feed: none found
- SCFD fit:
  - existing: profile row `domtut-apartments-rent` "Domtut · Tashkent rental imports · Haven" on
    `/filter/search?format=rent` ([MarketplaceProfiles.cs:35-36][profiles]); the reader covers the new-build catalog only
  - value: medium -- 2,625 rentals, metro and district structure, stale share unknown
  - effort: low-medium -- an HTML list reader and a detail reader for `/nedvizhimost/<id>-...`
  - risks: stale ads, conflicting price fields, contacts behind a form

## Uybor

- URL: <https://uybor.uz/>; owner "ИП ООО «Seide International»", Tashkent (footer); languages Russian, Uzbek, English;
  apps iOS `id1667199789`, Android `uz.uybor.real` ([home](https://uybor.uz/)); a workspace note calls it the
  incumbent at ~$7M revenue, source not given ([cadastre-agency-analysis.md:175][cadastre])
- Size: API `total` 10,164 for rent, apartments (`category__eq=7`), Tashkent (`region__eq=13`); the SEO page heading reads
  "Аренда квартир в Ташкенте — 10 825 объявлений" ([page](https://uybor.uz/arenda-kvartir-tashkent))
- Structure:
  - web: Next.js shell (`/_next/image`); list pages show "Загрузка" and load listings client-side
  - list API `GET https://api.uybor.uz/api/v1/listings?limit=&page=&operationType__eq=rent&category__eq=7&region__eq=13`
    → `{total, results[]}` ([sample](https://api.uybor.uz/api/v1/listings?limit=1&page=1&operationType__eq=rent&category__eq=7&region__eq=13))
  - item fields: `price`, `priceCurrency` (`usd`), `pricePeriodUnit` (`month`), `prices[]` (USD and UZS),
    `priceEquivalent`, `room`, `square`, `floor`, `floorTotal`, `districtId`, `streetId`, `zoneId`, `metroId`,
    `lat`/`lng`, `isNewBuilding`, `repair`, `description` (Russian), `media[]{id, fileName, url}`, `createdAt`,
    `upAt`, `updatedAt`, `expiredAt`, `moderationStatus`, `isActive`, `views`, VIP and premium flags, `userId`
  - detail API `GET /api/v1/listings/<id>` returns the same shape; no phone keys, no names, no agency field
    ([sample](https://api.uybor.uz/api/v1/listings/1236756))
  - district, street and metro come as IDs; names need a lookup endpoint (not found)
  - web detail URL `https://uybor.uz/listings/<id>` (from the `@Uybor` channel's links)
  - filter keys on the site: `room__in`, `isNewBuilding__eq`, `order=-priceEquivalent|views|createDate`
- Pagination and freshness: `page` + `limit`; the default order put an ad created the same day first;
  `order=-upAt` returned ads created in May 2024 and bumped 2026-10-13, so sort semantics are unconfirmed;
  `updatedAt` read `2026-11-26T01:00:00.018Z` on both sampled ads (a nightly batch, not a change signal); use `upAt`,
  `isActive`, `expiredAt`
- `robots.txt` (fetched 2026-11-26, [file](https://uybor.uz/robots.txt)): `User-agent: *` · `Disallow: /admin/` ·
  `Disallow: /cgi-bin/` · `Disallow: /tmp/` · `Sitemap: https://uybor.uz/sitemap.xml`;
  `api.uybor.uz/robots.txt` answers 404 ([file](https://api.uybor.uz/robots.txt)); the sitemap lists 21 SEO category
  pages, `lastmod` 2023-05-15, no listings ([sitemap](https://uybor.uz/sitemap.xml))
- Terms: not found (gap)
- Anti-bot: none seen (5 site requests, 4 API requests)
- API or feed: the site's own JSON API above, undocumented; no partner feed found
- SCFD fit:
  - value: high -- ~10K Tashkent rentals with structured price, period, currency, rooms, area, floor and photos
  - effort: low -- one JSON reader; the list item is complete, so `harvest` may need no detail fetch
  - author kind: no account type; counting listings per `userId` could flag agents (inference, untested)
  - risks: stale inventory (2024 ads bumped in 2026), undocumented API, coordinates to drop or coarsen

## Realting.uz

- URL: <https://realting.uz/>; part of the Realting network (header links to realting.com country sites); App Store
  copyright "Realting Central Asia LLC" (search snippet,
  [App Store](https://apps.apple.com/us/app/realting-uzbekistan/id6754913172)); languages Russian, Uzbek
- Size: home counts (Uzbekistan) residential 12,324 · rent 3,588 (long-term residential 3,169, short-term 419) ·
  agencies 293 · agents 348 · landlords 16 ([home](https://realting.uz/)); rental apartments "2 868 объектов найдено"
  ([list](https://realting.uz/property-to-rent/apartments)); all 30 cards on page 1 were in Tashkent
- Structure:
  - server-rendered HTML; cards: title, city, rooms, bedrooms, bathrooms, m², floor, short description, USD price
    "в месяц", badge Premium / TOP / UP, agency or private seller; no date
  - detail `https://realting.uz/property-to-rent/<id>` ([sample](https://realting.uz/property-to-rent/4018342)):
    price, period, rooms, area, floor 3/9, "Район", street, 7 photos, ID and agency reference, agency name; contacts
    behind "Показать контакты"; no posted date
- Pagination and freshness: `?page=N`, 30 per page (~96 pages, estimate); sorts Default, Новые, cheaper, dearer,
  popularity, rating -- but sort URLs fall under `/*=*` / `/*&` disallows; new ads show as new IDs only
- `robots.txt` (fetched 2026-11-26, [file](https://realting.uz/robots.txt)), `User-agent: *` group: `Disallow: /*?` ·
  `Disallow: /*&` · `Disallow: /*=*` · `Disallow: *user` · `Disallow: *account` · `Disallow: *share/*` ·
  `Disallow: */view-counter*` · `Disallow: */get-form-action*` · `Allow: /*?page=*` · `Allow: */view?id*`;
  `facebookexternalhit` gets `Crawl-delay: 0`; none for `*`
- Terms: `/terms` answers 404; terms not found (gap)
- Anti-bot: none seen (5 requests)
- API or feed: none found; a Telegram login bot `t.me/RealtingUzLoginBot` and an AI search
- SCFD fit:
  - value: medium -- mostly agency stock (16 landlords vs 641 agencies and agents), likely duplicated on OLX and
    Telegram (the sample's agency is KupiDom; a Telegram handle `@kvartiri_kupidom` exists -- name match only)
  - effort: medium -- HTML list + detail readers
  - risks: no dates; agency duplicates; card-level price only in USD

## Uysot

- URL: <https://uysot.uz/>; founder Akmal Baxronov; products: the uysot.uz home marketplace, Uysot CRM and
  `b2b.uysot.uz` for developers; claims >100 developer clients (advertorial,
  [Spot 2025-05-22](https://www.spot.uz/oz/2025/05/22/uysot/)); app "Uysot Boss" by Akmal Bakhronov
  ([App Store](https://apps.apple.com/gb/app/uysot/id1619063723), search snippet)
- Size: unknown; Kun.uz built a 2026 Tashkent price dataset from "OLX, Immo, Uysot, and Realting"
  ([Kun.uz 2026-04-08](https://kun.uz/en/news/2026/04/08/how-much-do-apartments-cost-in-tashkent-in-2026))
- Structure, pagination, terms: unknown
- `robots.txt`: HTTP 429 on 2 fetches; the homepage answered 429 too (2026-11-26)
- Anti-bot: 429 on 3 of 3 single requests spread over the session -- rate limiting at least against WebFetch's egress
- API or feed: none found
- SCFD fit: low for Haven's rentals (new-build sale focus, per the advertorial); revisit for REMI sale; do not probe
  further until its `robots.txt` can be read

## Immo.uz

- URL: <https://immo.uz/>; owner "Smart Media Solutions" MChJ, © 2023–2026 (footer); Russian only; Telegram
  `t.me/immo_uz`, ad bot `t.me/immo_uz_bot` ([home](https://immo.uz/))
- Size: no count shown; sections `/tashkent/kupit-kvartiru`, `/tashkent/kupit-kvartiru/new`, `/tashkent/novostroyki`;
  no rent section seen
- Structure: mostly server-rendered; the new-build list loads client-side
- `robots.txt` (fetched 2026-11-26, [file](https://immo.uz/robots.txt)): `Disallow: /ajax/` · `Disallow: /api/` ·
  `Disallow: /*.html$` · `Disallow: /*location*` · `Disallow: /*?sortBy` · `Disallow: *?deadline=*` ·
  `Disallow: /favorites/` · (internal Bitrix-style paths); no `Crawl-delay`
- Anti-bot: none seen (2 requests)
- SCFD fit: low for rent; a sale source for REMI if needed

## Telegram channels

- Access: `t.me/s/<channel>` public previews; `t.me/robots.txt` answers 404 (2026-11-26 and 2026-10-26); workspace
  probe found 20 posts per page, `?before=<id>` for older posts, `?q=` search, ~45 requests with no 429
  ([t1-messaging-sources.md:49, 71, 96][t1])
- Channels read (2026-11-26):

| Channel | Title | Subscribers | Posts | Fields in text | Author signal |
|---|---|---|---|---|---|
| [`@kvartira_dom_arenda`](https://t.me/s/kvartira_dom_arenda) | Аренда в Ташкенте | 34.2K | 12 rent listings on the page, Russian | USD price, rooms, floor/floors, district or landmark, renovation, furniture; no m² | none |
| [`@arentash`](https://t.me/s/arentash) | Аренда Квартиры Ташкент | 20.1K | 3 rent listings + 27 photos, Russian | so'm price (+ USD), rooms, m², floor/floors, district, street | owner or realtor hashtag; realtor fee |
| [`@arendatashkent_uz`](https://t.me/s/arendatashkent_uz) | Аренда квартир в Ташкенте | 3.9K | 3 rent listings, Russian | USD, rooms, sometimes m², floor, district | intermediary; description states 50% of the first month as commission |
| [`@Uybor`](https://t.me/s/Uybor) | Uybor.uz - Aql bilan top! | 2.86K | 4 sale listings | links `uybor.uz/listings/<id>?from=tg_uybor&utm_...` | -- |

- More rent channels from search snippets (cached, unverified): `@arendakvartir_tashkenta` ~895
  ([telemetr.io](https://telemetr.io/en/channels/1871232006-arendakvartir_tashkenta/posts)),
  [`@kvartira_1000`](https://t.me/kvartira_1000) ~1,100, [`@rent_appartment`](https://t.me/s/rent_appartment/204090)
  (realtor, expat stock); `@domtutuz` had 14.7K subscribers on 2026-10-26 ([t1-messaging-sources.md:287][t1])
- Freshness: WebFetch's text showed times without dates; message IDs rise, so the newest ID is the cursor
- Terms: Telegram's terms not reviewed (gap)
- SCFD fit:
  - value: medium-high -- owner-direct supply OLX lacks, author hashtags on `@arentash`
  - effort: low if Ocharo's Telegram reader (harvest `4c10883`, Iteration 37, track #17) reads `t.me/s/` pages; a
    `listing` / `real-estate/apartments` implied tag per channel section like OLX's
  - risks: phones in every post (#14: scrub before prompts and logs); reposts across channels and sites; no
    structured fields, so extraction rests on `extract-listing`

## Recommendations

Order to add:

1. Uybor -- JSON API, ~10K Tashkent rentals, permissive `robots.txt`, no refusal seen
   - test first, one request per step from `harvest-prod` at its 3 s minimum: a `limit=50` list page (bytes, latency,
     answer to the VPS address); the largest `limit` honoured; which `order` value gives newest-first
     (`createDate` is the site's own link); whether `isActive` / `expiredAt` filter stale ads
   - decide whether `harvest` needs the detail call at all (the list item looked complete)
2. Domtut rentals -- replace the import row with a reader on `/filter/search?format=rent&duration=31&object=apartment`
   - test: `page=N` walk to the end (~66 pages at 40), detail publication date as freshness, UZS vs USD conflicts
3. Telegram rent channels -- `@kvartira_dom_arenda`, `@arentash` through the existing Telegram reader
   - test: one `t.me/s/` page through the reader, contact scrubbing on a real post, dedupe against OLX text
4. OLX on its JSON API, once D1 is live
   - test from the D1 exit: does `/api/v1/offers/` pass CloudFront where HTML did not; bytes per 40-offer page vs the
     256 KB-compressed HTML page; real `category_id` / `region_id` for Tashkent long-term apartments (read from a list
     item's `category`); whether `sort_by=created_at:desc` orders newest first; whether list items make the detail
     fetch redundant
   - plan discover around the 1,000-result cap: walk newest pages often, split the backlog by district or price band
5. Realting.uz rentals -- after the first four; HTML list on `?page=N` (no sort parameter), detail by ID
6. Joymee -- keep; confirm the detail API supplies `detail.*` and `advertiser_type`; drop `phone_number`, `seller`,
   `location`, `created_by` at capture; explain the ~4-per-page `total_pages`
7. BirBir -- keep paused; retry only from a D1 exit that is served without a challenge; never solve challenges (#14)
8. Uysot, Immo -- skip for Haven's rentals; revisit for REMI sale

Cross-source:

- Dedupe early: the eval draft already holds an OLX → Joymee cross-post (duplicate case `D1`, T06 + T22, in
  [haven-scfd-classification-eval-draft.md](haven-scfd-classification-eval-draft.md)); agencies post the same flat to
  Realting, OLX and Telegram
- Stale stock: Uybor (10,164) and Joymee (10,181) report standing stock, while IMRS counted ~18,100 new rental ads in
  May 2026 (flow, platforms not named); Uybor ads created in 2024 and a Domtut ad published in 2024 are still listed,
  so measure the unique, recent share before scaling schedules (inference)
- Bytes: JSON sources (Uybor, Joymee, OLX API) should cost a fraction of OLX HTML (expectation, unmeasured); meter
  each with the per-run wire bytes the track added

## Gaps

- No raw HTML or headers: Bash and curl were unavailable, so `__NEXT_DATA__`, JSON-LD, cache headers and response sizes
  were not observed; BirBir's JSON-LD comes from SCFD's reader code
- Terms of use not read for any source: OLX's help-centre page renders only with JavaScript, Realting `/terms` is 404,
  Uybor, Domtut, BirBir, Uysot and Immo terms were not found; Joymee's offer page shows no scraping clause in its
  served text
- Uysot not observed (429 ×3); its listing structure, counts and `robots.txt` are unknown
- BirBir's rental count, pagination and current markup not observed (403 to WebFetch)
- OLX: category and region IDs, `sort_by` behaviour, API byte size and whether CloudFront filters the API like HTML
  from the VPS -- untested; the facet counts' scope is unclear
- Uybor: newest-first `order` value, maximum `limit`, ID-to-name lookups for district and metro -- untested
- Joymee: why `total_pages` ignores `perPagePlain`
- Domtut: `page=` confirmed only by different cards on page 2, not by a pager; last page not reached
- Telegram: post dates not seen in WebFetch's text; subscriber counts change daily; Telegram's terms not reviewed;
  only 4 channels opened
- Not searched in depth: Instagram and Facebook groups, short-term rental sites (Airbnb lists Tashkent monthly stays),
  agency sites such as KupiDom, `uysavdo.uz` (found only as an App Store listing)
- Ownership and size claims for BirBir, Uysot and Realting rest on company statements, advertorials or search
  snippets
- Assumptions: Haven's priority is long-term Tashkent apartment rentals, with sale secondary (REMI); "fit" weighs
  unique supply, structured fields and author kind over raw counts

[joymee-adapter]: ../../../workbench/wow-two-sdk-beta/wow-two-sdk-beta.harvest/engineering/codebase/harvest.backend-services/sources/Joymee/JoymeeSourceAdapter.cs
[birbir-adapter]: ../../../workbench/wow-two-sdk-beta/wow-two-sdk-beta.harvest/engineering/codebase/harvest.backend-services/sources/BirBir/BirBirSourceAdapter.cs
[birbir-reader]: ../../../workbench/wow-two-sdk-beta/wow-two-sdk-beta.harvest/engineering/codebase/harvest.backend-services/sources/BirBir/BirBirCaptureReader.cs
[profiles]: ../../../workbench/wow-two-sdk-beta/wow-two-sdk-beta.harvest/engineering/codebase/harvest.backend-services/sources/Module/Marketplace/MarketplaceProfiles.cs
[haven-restart]: ../haven-restart/haven-restart.md
[tasks-scfd]: ../events-integration/tasks/tasks-scfd.md
[t1]: ../../../ideas/harvest-analysis-2026-10/t1-messaging-sources.md
[cadastre]: ../../../ideas/cadastre-agency-analysis.md
