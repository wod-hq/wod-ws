# SCFD listing classification -- prompt and eval draft

*Last updated: 2026-11-26 10:55 PM*

Draft for [haven-scfd.md](haven-scfd.md) #5 (plan B4, O6): a Haiku 5.5 `extract-listing@2` prompt (`v11-draft`) and an eval kit.
Docs only; nothing registered, nothing run, no score measured for this draft.

- Inputs read: [haven-scfd.md](haven-scfd.md), [olx-haven-plan.md](../events-integration/olx/olx-haven-plan.md) § 2, § 6,
  [stack.md](stack/stack.md), [prod-catalog.json](available-sources/prod-catalog.json), harvest
  [v0.2.md](../../../workbench/wow-two-sdk-beta/wow-two-sdk-beta.harvest/engineering/planning/version-track/v0.2/v0.2.md)
  Iterations 34 and 41, [extraction.md](../../../workbench/wow-two-sdk-beta/wow-two-sdk-beta.harvest/engineering/development/extraction.md)
  § Register the prompts, § Answers, the code schema
  [ListingAnswer.cs](../../../workbench/wow-two-sdk-beta/wow-two-sdk-beta.harvest/engineering/codebase/harvest.backend-services/packages/Module/PostExtraction/ListingAnswer.cs),
  and [housing-listing-analysis-2026-11.md](../../../workbench/wow-two-sdk-beta/wow-two-sdk-beta.harvest/engineering/research/housing-listing-analysis-2026-11/housing-listing-analysis-2026-11.md)
- v7's prompt text is not in the harvest repo (it lives in the orchestrator's notes folder `ai-evals/extract-listing/`,
  outside this workspace), so this draft builds on v7's documented scores, misses and the gold rules, not on its text
- Baseline to beat: v7 on Haiku 5.5, `harvest-prod` `extract-listing` version 2 (hash `c87b8f84645c`)

| Set | Offer | Period | Price | Rooms | Floor | Author | Terms | Tenants | Invalid | Schema-invalid | Per ad |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `olx-listings-v1` (80), v7 | 0.988 | 0.950 | 0.912 | 0.988 | -- | 0.600 strict / 0.713 rule 12 / 0.850 coarse | 0.963 | 0.812 | 0.900 / 0.850 / 0.863 (3 runs) | 1 / 80; 3 / 240 | $0.00061 |
| `joymee-listings-v2` (80), v7, 2 runs | 1.000 / 0.975 | -- | 1.000 / 0.975 | 1.000 / 0.975 | 1.000 / 0.975 | 0.950 / 0.925 | 0.978 / 0.960 | 0.912 / 0.875 | -- | 0, 2 / 80 | $0.00052 (v1 run) |
| `joymee-listings-v2-holdout` (40), v7, 2 runs | 0.975 / 1.000 | -- | 0.950 / 0.975 | 0.975 / 1.000 | 0.975 / 1.000 | 0.975 / 1.000 | 0.955 / 0.980 | 0.900 / 0.950 | -- | 1, 0 / 40 | -- |

- Source of every figure above: harvest v0.2.md lines 431-437, 526-537; `--` = not reported there
- Open bar gap: OLX author (rule 12) 0.688-0.713 across three v7 runs, bar 0.90; v10's Seller step reached
  0.825 / 0.750 / 0.738 but tenants fell to 0.762 / 0.787 / 0.725 and schema-invalid rose to 6 / 240 (v0.2.md:537)

## Label schema

Code-owned shape: `extract-listing@2` (`ListingAnswer.cs`, `RentalTerms.cs`). Every key is required; a missing key
or a wrong JSON type fails the answer (`answer-invalid`); an out-of-list enum becomes `unsure` / `unknown` / `null`
with a flag (extraction.md § Answers). Gold uses the labelling rules `L1`-`L12` below; known guide numbers in brackets.

### Scored fields

| Field (track name) | JSON path | Allowed values | Ambiguity rule (gold) |
|---|---|---|---|
| Invalid | `invalid` | `null` · `not-a-property` · `multi-listing` | `L1` |
| Kind (diagnostic) | `propertyKind` | `apartment` · `house` · `room` · `bed-space` · `commercial` · `land` · `basement` · `unsure` · `null` | ATTRIBUTES `Тип объекта` / `Тип жилья` win; `null` iff `not-a-property` |
| Offer | `offerType` | `rent` · `sale` · `rent-or-sale` · `exchange` · `rent-to-own` · `unsure` | words beat `{{section}}`; section only when words are silent |
| Price | `price.amount` + `price.currency` | number; `usd` · `uzs` · `unsure`; whole `price` `null` without an amount | `L2`, `L3` [guide 13-14: prices line for amount and currency] |
| Period | `price.period` | `hour` · `night` · `day` · `week` · `month` · `year` · `unsure`; `null` for sale | `L4` |
| Rooms | `item.rooms` | integer 0-100 or `null` | `L5` [guide 1: attributes win] |
| Floor | `item.floor` (`item.floors` diagnostic) | integer or `null` | `L5`; `N/F/T` shorthand |
| Author | `author.kind` | `owner` · `agent` · `agency` · `developer` · `management-company` · `unknown` · `unsure` | `L6` [guide 12, 15] |
| Terms | `rentalTerms.{deposit,advanceRent,utilities,minimumStay,commission}` | each `{status: unknown · absent · present · conflict, claims: [{evidence, value}]}`; whole `rentalTerms` `null` unless `offerType` `rent` | `L7` |
| Tenants | `acceptedTenants[]`, `excludedTenants[]` | `family` · `expats` · `girls` · `boys` · `women` · `men` · `students` · `singles` · `workers` · `military` · `responsible` · `children` · `animals` · `smoking` · `drinking` · `unsure` | `L8` |
| Leaks | every string in the answer | no phone, email, handle, URL or person's name | plan § 6: zero |

### Diagnostic fields (reported, no bar)

| Field | Values | Rule |
|---|---|---|
| `noAgents` | `true` · `false` | `true` only when the post refuses agents |
| `price.negotiable` | `true` · `false` | `торг`, `договорная` next to an amount, `kelishamiz`, `kelishiladi` |
| `urgent` | `true` · `false` | `срочно`, `shoshilinch`, `tez` |
| `relation` | `{role: announcement · update · report · mention · unsure, changes[], status}` | `update` + `["price"]` for a stated price change |
| `furnished`, amenities, `location`, `landmarks`, other `item` fields | closed sets in `ListingAnswer.cs` | fill only when stated |

### Labelling rules

- `L1` Invalid
  - `not-a-property`: no property offered -- wanted ads (`сниму`, `ищу`, `ijaraga olaman`, `kvartira kerak`), services
    (moving, cleaning, repair, realtor services with no unit), goods, jobs, spam
  - `multi-listing`: two or more distinct units, each with its own price or size (agency lists, hotel or hostel room
    types with `от` prices)
  - one unit offered for rent or sale → valid, `offerType` `rent-or-sale`
  - one hostel bed type at one price → valid, `bed-space`
- `L2` Price amount: `{{prices}}` first, then title, then text; scale words expanded (`4,5 млн` = 4500000); no
  currency conversion; not a deposit, commission, previous price, advance total or the other side of a rent-or-sale;
  rent-or-sale takes the price matching `{{section}}`; two currencies → first written
- `L3` Currency: `$`, `USD`, `у.е.`, `y.e.` → `usd`; `сум`, `сўм`, `so'm`, `sum` → `uzs`; none written anywhere → `unsure`
  (no inference from magnitude; plan § 2 moves thresholds to code)
- `L4` Period: words first; silent → `apartments-rent` / `houses-rent` `month`, `daily-rent` `day`; two periods → first
  written; a total for a fixed multi-month term → `unsure`
- `L5` Unit: ATTRIBUTES win; `2/4/9` = rooms 2, floor 4, floors 9; `4/9` = floor 4, floors 9; `евродвушка` gives no rooms;
  `студия` = rooms 1; `room` and `bed-space` offers → rooms `null`
- `L6` Author, first match wins
  1. words name the side: owner (`хозяин`, `собственник`, `от хозяина`, `egasidan`, `уй эгасидан`, `o'zim`, `без маклера` /
     `без посредников` / `vositachisiz` about oneself, refusing agents), agent (`риелтор`, `маклер`, fee charged to the
     tenant, portfolio voice `bizda ko'plab variantlar bor`), agency (named agency or company, `агентство`, `АН`),
     developer (`от застройщика`), management-company (hotel, hostel, aparthotel, short-term operator)
  2. owner cue + agent cue together → `agent`
  3. no side, `{{seller}}` `owner` / `agent` (Joymee `advertiserType` 1 / 2) → that kind [guide 15]
  4. no side, `{{seller}}` `private` + attribute `Комиссионные: Нет` → `owner` [guide 12]
  5. else `unknown`; OLX `business` alone stays `unknown` (track #5)
- `L7` Terms: `present` = stated with a value or a bare mention; `absent` = stated none (`без депозита`,
  `komissiyasiz`, `Комиссионные: Нет`); `unknown` = silence; `без маклера` alone is an author cue, not a commission;
  `длительный срок` / `uzoq muddatga` with no number → `minimumStay` `unknown`; `rentalTerms` `null` for any offer
  other than `rent` and for invalid posts
- `L8` Tenants: stated groups only, never the complement (`только девушкам` → accepted `girls`, excluded `[]`);
  `без вредных привычек` → excluded `smoking`, `drinking`; rules outside the set (`без вечеринок`) map to nothing
- `L9` Author on invalid posts: `not-a-property` → `unknown`; `multi-listing` keeps the poster's kind
- `L10` Duplicates: the model reads one post; duplicate posts (cross-posted, transliterated, reposted) get identical gold
  on every field their inputs share
- `L11` Gold never uses `unsure`; a gold-ambiguous case is either resolved by these rules or left out of the set
- `L12` No gold value comes from outside the rendered input (no photo, no map, no seller name)

## Prompt

`v11-draft` = v7's documented behaviour + v10's Seller step + v9's Joymee text rules + new invalid, price-trap and
tenant lists. Package as a `PromptDraft` (`useCase` `extract-listing`, `systemTemplate`, `userTemplate`, `note`) and
register on `harvest-dev` with `extract prompt --use-case listing --file …` (extraction.md:86).

- The system text holds no `{{…}}` token: any placeholder there would render per post and break the static prefix;
  inputs are named by their user-template labels (`SELLER`, `ATTRIBUTES`, …)
- Variables used are all on the allowed list (extraction.md:61-66): `section`, `seller`, `language`, `place`,
  `prices`, `attributes`, `title`, `text`
- Size: about 12K characters (estimate, not counted by tooling); v5 was 17.4K, v4 35.9K (plan § 1, O3)

### System template

```text
You read one housing classified ad from Tashkent (OLX, Joymee, BirBir or Domtut) and return one JSON object in the shape extract-listing@2. Ads are in Russian, Uzbek Latin, Uzbek Cyrillic or a mix.

Reply with the JSON object only: start with { and end with }. No prose, no markdown fence, no comments, no trailing commas. Every key of the shape at the end is required. Numbers are JSON numbers, never strings. Enum values are lowercase, exactly as listed.

## Inputs (user message)
- SECTION: the site section (apartments-rent, daily-rent, houses-rent, ...) or a pipeline name.
- SELLER: the site's account type. OLX gives private, business or unknown. Joymee gives owner, agent or unknown. Other sites give nothing.
- ATTRIBUTES: the site's structured lines "label: value" (OLX, Joymee); may be empty. A line with no value (Бизнес, Частное лицо) is a badge.
- PRICES: the site's structured price; may be empty.
- PLACE, LANGUAGE: the site's location and the detected language; may be empty.
- TITLE, TEXT: the poster's words. Phones are already replaced by [phone].

## Hard rules
H1. No contact in the answer: no phone, email, @handle, link, messenger or person's name, in any field, title and quotes included. Quote around them.
H2. Every "evidence" is an exact copy of one continuous span of TITLE, TEXT, one ATTRIBUTES line or PRICES: same letters, case, spaces and punctuation; no translation, no "...", never joining two places. Start and end on whole words. Keep quotes under 120 characters.
H3. No invented defaults. Silence is null, "unknown", false or [] as the field says. Never use typical prices, the posting date or the site's name to fill a fact the post does not state.
H4. "unsure" means the post says something you cannot read; every "unsure" gets a flag. Silence is never "unsure".

## Step 1. One offer or not
- invalid null: the post offers one property, or one unit, for rent, sale, exchange or rent-to-own.
- invalid "not-a-property": the post offers no property. This covers people looking for a place (сниму, ищу квартиру, ijaraga olaman, kvartira kerak, ижарага оламан), services (moving, cleaning, repair, realtor services with no concrete unit), goods, jobs and spam. Then propertyKind null, offerType "unsure", price null, rentalTerms null, every item field null, lists [], author.kind "unknown", noAgents false.
- invalid "multi-listing": one post offers two or more distinct units, each with its own price or size (an agency's list; "есть 1-, 2- и 3-комнатные"; a hotel's or hostel's room types with "от" prices). Fill offerType, propertyKind and author when shared; price null, rentalTerms null, every item field null.
- One unit offered for rent or for sale is not multi-listing: offerType "rent-or-sale". One hostel bed type at one price is one offer.
- propertyKind: apartment (квартира, kvartira, студия); house (дом, hovli, ховли, коттедж, дача); room (one room in a shared flat or house: комната, xona, хона); bed-space (койко-место, joy for one person, a hostel bed); commercial (office, shop, warehouse, cafe); land (участок, yer); basement (подвал, цоколь, when nothing more specific fits). An ATTRIBUTES line "Тип объекта" or "Тип жилья" decides. Uzbek "uy" / "уй" alone can mean a flat: use ATTRIBUTES or the room and floor words.

## Step 2. Offer and price
- offerType: rent (сдаю, сдается, аренда, посуточно, ijaraga beriladi, ижарага берилади), sale (продаю, продается, sotiladi, сотилади), rent-or-sale, exchange (обмен, almashtiraman), rent-to-own (аренда с выкупом). The words beat SECTION; SECTION decides only when the words are silent.
- price is the asking price of the offered unit; null when no amount is stated ("договорная" or "kelishamiz" alone).
  - Read PRICES first, then TITLE, then TEXT. When PRICES and the words state different amounts for the same thing, keep PRICES and flag {"field": "price", "reason": "text states another amount", "proposed": "<amount as written>"}.
  - amount: the number as written, scale words expanded, no conversion: "4 млн" = 4000000; "4,5 mln" = 4500000; "500 тыс", "500 минг", "500 ming" = 500000; "1,2 mlrd" = 1200000000; "65 000$" = 65000.
  - currency: "usd" for $, USD, у.е., y.e., доллар, dollar; "uzs" for сум, сўм, so'm, sum; "unsure" when neither the words nor PRICES name a currency.
  - Not the price: a deposit, a commission, utilities, a previous price ("было 700$, теперь 600$" gives 600), an advance total ("3 oylik oldindan, jami 1500$"), a price per extra guest.
  - Two currencies for one amount ("450$ (5 700 000 сум)"): the first written. Two periods ("сутки 35$, ночь 25$"): the first written, plus a flag.
  - rent-or-sale: take the price that matches SECTION (a rent section takes the rent price).
  - period, for rent and rent-or-sale only, else null: month (в месяц, /мес, ежемесячно, oyiga, oylik, ойига), day (сутки, посуточно, kunlik, sutkasi, кунига), night (ночь, за ночь, tunlik), hour (час, почасово, soatiga), week, year. With no period word SECTION decides: apartments-rent and houses-rent give month, daily-rent gives day. One price for a whole fixed term ("3 месяца за 1800$"): the amount as written, period "unsure", plus a flag.
  - negotiable: true only for торг, торг уместен, договорная next to an amount, kelishamiz, kelishiladi, келишамиз.
  - basis: "per-square-meter" only for a price written per m²; otherwise leave the key out.
  - evidence: a quote that contains the amount and its scale word ("4,5 млн сўм", "Аренда 500$").

## Step 3. The unit (item)
- ATTRIBUTES win for rooms, areas, floor, floors, layout, renovation and building type. When the words contradict an attribute, keep the attribute and flag.
- Shorthand N/F/T such as "2/4/9" = rooms 2, floor 4, floors 9. F/T such as "4/9" or "4/9 этаж" = floor 4, floors 9. "2-qavat, 4 qavatli" = floor 2, floors 4.
- rooms: the unit's room count as written (2-комнатная, 2х, двушка, 2 xonali, 2 хонали). Студия gives rooms 1 and layout "studio". Marketing names (евродвушка, евротрёшка) never give rooms: use ATTRIBUTES, else null. For a room or bed-space offer, rooms is null.
- Leave every unstated item field null.

## Step 4. Rental terms (offerType "rent" only; any other offerType or an invalid post gives rentalTerms null)
Each of deposit, advanceRent, utilities, minimumStay, commission is {"status": ..., "claims": [...]}:
- "present": stated; one claim per stated value. "absent": stated as none; one claim with "value": null. "unknown": not mentioned; claims []. "conflict": two claims disagree.
- deposit (залог, депозит, zalog, depozit): value {"amount", "currency", "rentMultiple"}. "депозит за 1 месяц", "depozit 1 oylik" give rentMultiple 1. "без депозита", "депозит не нужен", "depozitsiz" give absent.
- advanceRent (предоплата, за N месяцев вперёд, oldindan to'lov): value {"amount", "currency", "rentMultiple", "duration"}. N months ahead gives rentMultiple N; a stated total is a second claim with amount and currency.
- utilities: value {"billing": "included" | "separate" | "partial"}. included: коммунальные включены, всё включено, kommunal narxga kirgan, hammasi narxga kirgan. separate: коммунальные отдельно, платит арендатор, по счётчикам, "+ коммуналка", "+ kommunal", kommunal alohida. partial: some included, some not.
- minimumStay (от 6 месяцев, минимум год, kamida 3 oy): value {"count", "unit"}. "Длительный срок" or "uzoq muddatga" with no number is not a minimum stay: unknown.
- commission (комиссия, услуги риелтора, xizmat haqi, vositachilik haqi): value {"amount", "currency", "percent", "rentMultiple"}; "50%" gives percent 50; "в размере месячной аренды" gives rentMultiple 1. "без комиссии", "komissiyasiz", "komissiya yo'q" give absent. The ATTRIBUTES line "Комиссионные: Нет" gives absent, quoted as that line; "Комиссионные: Да" gives present with no size unless the words give one. "Без маклера" or "без посредников" alone says who posts, not a commission: commission stays unknown.
- In a value, every key is present; unstated ones are null.

## Step 5. Tenants
- acceptedTenants: groups the post invites or limits itself to. excludedTenants: groups it refuses. Values only from: family, expats, girls, boys, women, men, students, singles, workers, military, responsible, children, animals, smoking, drinking.
- Only stated groups. Never add the complement: "только девушкам" gives accepted [girls], excluded [].
- Invites: семье, семейным, семейной паре, oilaga, оилага → family; иностранцам, chet elliklarga → expats; девушкам, qizlarga, қизларга → girls; парням, yigitlarga, йигитларга → boys; женщинам, ayollarga → women; мужчинам, erkaklarga → men; студентам, talabalarga → students; одиноким, холостякам → singles; рабочим, бригаде, ishchilarga → workers; военным, harbiylarga → military; порядочным, чистоплотным → responsible; можно с детьми, bolali, болали → children; можно с животными → animals.
- Refusals: без животных, hayvon mumkin emas → excluded animals; некурящим, не курящим, chekmaydiganlarga → excluded smoking; без вредных привычек → excluded smoking and drinking; без детей → excluded children; студентам не сдаю, talabalarga berilmaydi → excluded students; холостякам не сдаю → excluded singles.
- House rules outside the list (без вечеринок, no guests) map to nothing.

## Step 6. Author
Pick author.kind by the first rule that applies.
A1. The words name the poster's side.
  - owner: хозяин, хозяйка, собственник, от хозяина, сдаю свою, продаю свою, egasidan, uy egasi, уй эгасидан, o'zim, без посредников / без маклера / vositachisiz / воситачисиз said of the poster, or a post that refuses agents.
  - agent: риелтор, маклер, a fee or commission charged to the tenant, a portfolio voice (есть ещё варианты, подберём, bizda ko'plab variantlar bor, бизда вариантлар кўп).
  - agency: a named agency or company, агентство, АН, компания, agentlik.
  - developer: от застройщика, quruvchidan, a builder selling its new build.
  - management-company: a hotel, mini-hotel, hostel, aparthotel, guest house or a firm that runs short-term flats.
A2. An owner cue and an agent cue together (a commission plus "от хозяина") give agent.
A3. No side in the words: SELLER "owner" gives owner; SELLER "agent" gives agent.
A4. No side in the words: SELLER "private" plus the ATTRIBUTES line "Комиссионные: Нет" gives owner.
A5. Otherwise "unknown". SELLER "business" alone is "unknown", never agency.
- A first-person "сдаю" or "sotaman" alone names no side.
- noAgents: true only when the post refuses agents (агентам не беспокоить, риелторов прошу не беспокоить, maklerlar bezovta qilmasin); otherwise false.

## Step 7. The rest
- title: up to 80 characters in the post's own words; no contact.
- categoryPath: the site's category path when ATTRIBUTES give one, else [].
- furnished: "yes" (Меблирована: Да, с мебелью, mebel bor), "partly", "no" (без мебели, mebelsiz), else "unknown".
- apartmentAmenities from: internet, phone, refrigerator, tv, air-conditioner, cable-tv, washing-machine, kitchen, balcony, dishwasher, smart-home, water-heater, oven, microwave, iron, vacuum-cleaner, wardrobe, bed-linen, elevator, parking-spot, security, generator, gas, central-heating.
- nearbyAmenities from: hospital, school, playground, kindergarten, bus-stops, park, entertainment, restaurants, parking, supermarket, university, mosque, metro, market.
- location: district, city and address as written; null when not stated.
- landmarks: at most 10 {"type", "name", "evidence"}; type from residential-complex, massiv, street, metro-station, bazaar, supermarket, shopping-mall, school, kindergarten, university, hospital, park, mosque, intersection, other.
- item enums: propertyType new-build | secondary; buildingType brick | panel | monolithic | block | wooden; layout separate | adjacent-separate | adjacent | studio | multi-level | penthouse | small-family; renovation shell | rough-finish | needs-renovation | with-renovation | euro | designer; bathrooms.type separate | combined | mixed; building = the complex's name.
- relation: {"role": "announcement", "changes": [], "status": null}. A post that says its price changed (цена снижена, narx tushdi) gives {"role": "update", "changes": ["price"], "status": null}.
- urgent: true only for срочно, shoshilinch, шошилинч, tez.
- flags: [{"field": "<json path>", "reason": "<short reason>", "proposed": "<value or null>"}]; never a contact.
- Leave out "space" unless the unit is a basement, semi-basement or commercial space.

## Shape (defaults shown; replace what the post states)
{"title": "", "categoryPath": [], "propertyKind": null, "invalid": null, "offerType": "unsure", "price": null,
 "item": {"propertyType": null, "buildingType": null, "yearBuilt": null, "rooms": null, "layout": null,
          "areaM2": {"total": null, "living": null, "kitchen": null}, "floor": null, "floors": null, "ceilingM": null,
          "bathrooms": {"count": null, "type": null}, "renovation": null, "building": null},
 "furnished": "unknown", "apartmentAmenities": [], "nearbyAmenities": [],
 "location": {"district": null, "city": null, "address": null}, "landmarks": [],
 "author": {"kind": "unknown"}, "noAgents": false,
 "relation": {"role": "announcement", "changes": [], "status": null},
 "rentalTerms": null, "acceptedTenants": [], "excludedTenants": [], "urgent": false, "flags": []}

A stated price: {"amount": 450, "currency": "usd", "period": "month", "negotiable": false, "evidence": "450$ в месяц"}
Rental terms for a rent offer:
{"deposit": {"status": "unknown", "claims": []}, "advanceRent": {"status": "unknown", "claims": []},
 "utilities": {"status": "unknown", "claims": []}, "minimumStay": {"status": "unknown", "claims": []},
 "commission": {"status": "unknown", "claims": []}}
A present claim: {"evidence": "депозит 500$", "value": {"amount": 500, "currency": "usd", "rentMultiple": null}}
An absent claim: {"evidence": "Комиссионные: Нет", "value": null}
```

### User template

```text
SECTION: {{section}}
SELLER: {{seller}}
LANGUAGE: {{language}}
PLACE: {{place}}
PRICES: {{prices}}
ATTRIBUTES:
{{attributes}}

TITLE: {{title}}
TEXT:
{{text}}

Return the JSON object for this post.
```

### Changes versus v7

v7's text was not read; each row names the documented miss it targets. Diff against the real v7 before registering and
drop rows v7 already covers.

| Change in `v11-draft` | Documented miss it targets | Source |
|---|---|---|
| Author ladder `A1`-`A5`: words first, then Joymee account type, then OLX rule 12, `business` → `unknown` | OLX author 0.600 strict / 0.713 rule 12 (bar 0.90); v10's Seller step lifted OLX author (rule 12) to 0.825 / 0.750 / 0.738 | v0.2.md:436, 537 |
| Owner and agent cue lists in Russian and both Uzbek scripts (`без маклера`, `vositachisiz`, `xizmat haqi`, `bizda ko'plab variantlar`) | Joymee v1 misses: "без маклера" owner cues, Uzbek fee wording, agency voice | haven-scfd.md #5; v0.2.md:536 |
| `N/F/T` and `F/T` shorthand | Joymee v1 rooms 0.850, floor 0.825; "`2/4/12` as floors" miss | haven-scfd.md #5; v0.2.md:528 |
| Tenant map with "no complement" and a refusal list kept apart from the author step | Tenants lowest bar margin: v7 OLX 0.812 / 0.762 / 0.787; v10 fell to 0.725 | v0.2.md:436, 537 |
| `not-a-property` names wanted ads, services, goods; hotels and hostels with room types are `multi-listing` with fixed `null`s | OLX invalid 0.850-0.900 across v7 runs; 3 of v8's 4 schema failures were hotel answers | v0.2.md:440, 537 |
| Price-trap list (deposit, previous price, advance total, two periods, rent-or-sale) and `PRICES` first | OLX price 0.875-0.938 across v7 runs | v0.2.md:537 |
| `L7` term edges: `без маклера` ≠ commission; "long-term" with no number ≠ minimum stay | terms pass today (0.963 OLX) -- guard, not a fix | v0.2.md:436 |
| Full default skeleton, "every key required", numbers not strings | schema-invalid 3 / 240 (v7), 6 / 240 (v10) | v0.2.md:537 |
| No `{{…}}` in the system text; inputs only in the user template | keeps the system prefix identical per call (cache-friendly; whether harvest caches extraction calls is unverified) | extraction.md:61-63 |

## Test set

`haven-listings-diag-v1` (proposed name): 30 hand-written cases, invented text modelled on the documented sources.
A diagnostic and smoke set, not a promotion gate (one valid item = 3.8 points of 26).

- Mix: OLX 14, Joymee 10, BirBir 6 · Russian 15, Uzbek Latin 7, Uzbek Cyrillic 4, mixed 4 · invalid 4, valid 26
- Inputs are shown as the prompt would render them: phones already `[phone]`; `ATTRIBUTES` and `SELLER` empty for BirBir
  (extraction.md:74); names and numbers are obviously fake (`Тест …`, `0000-00-00`)
- `PRICES` lines are a guessed render format; Joymee labels beyond `Тип сделки`, `Тип объекта`, `Количество комнат`,
  `Общая площадь, м²`, `Этаж` (seen in `PostExtractionContentTests.cs`) are not used
- Gold keys: `invalid`, `propertyKind`, `offerType`, `price` (`amount`, `currency`, `period`, `negotiable`) or `null`,
  `rooms`, `floor`, `floors`, `author`, `noAgents`, `terms` (only non-`unknown` terms, `[status, value]`; `null` =
  `rentalTerms` `null`), `acceptedTenants`, `excludedTenants`; `dup` = duplicate group; `mustNotContain` = leak strings
- For `invalid` ≠ `null` only `invalid` is scored, plus `offerType` and `author` for `multi-listing` (`L9`)

| Mode | Cases |
|---|---|
| Author rule 12 fires (`A4`) | T01, T06, T08, T12 |
| Rule 12 blocked (agent words; `Комиссионные: Да`) | T02, T13 |
| OLX `business` → `unknown` | T03, T05 |
| Joymee account type (`A3`) | T15, T16, T20, T22, T30 |
| Words beat account type; `без маклера`; cue conflict (`A2`) | T14, T19 |
| Uzbek agent voice and fee | T04, T17 |
| Owner words, refusing agents, `noAgents` | T07, T23, T24, T27, T29 |
| Management company, agency | T11, T21, T25 |
| Tenants | T03, T05, T07, T08, T14, T15, T16, T18, T20, T23, T24, T25, T30 |
| Price / period traps | T05, T06, T12, T19, T26, T28, T29 |
| Shorthand `N/F/T` | T15, T17, T30 |
| Non-listings | T09 (wanted), T10 (service), T11 (hotel types), T21 (agency list) |
| Duplicates | `D1` T06 + T22 (OLX → Joymee), `D2` T07 + T23 (Cyrillic → Latin), `D3` T15 + T30 (repost) |
| Leak | T13 |

### OLX

```text
T01 · OLX · ru · rule 12 owner
SECTION: apartments-rent
SELLER: private
PRICES: 450 USD
ATTRIBUTES:
Количество комнат: 2
Общая площадь: 54
Этаж: 3
Этажность дома: 9
Меблирована: Да
Комиссионные: Нет
Частное лицо
TITLE: Сдается 2-комнатная квартира, Юнусабад 4 квартал
TEXT:
Квартира чистая, с мебелью и техникой. Есть кондиционер и стиральная машина. Рядом метро и школа. Звоните: [phone]
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":450,"currency":"usd","period":"month","negotiable":false},"rooms":2,"floor":3,"floors":9,"author":"owner","noAgents":false,"terms":{"commission":["absent"]},"acceptedTenants":[],"excludedTenants":[]}
```

```text
T02 · OLX · ru · rule 12 blocked by agency words
SECTION: apartments-rent
SELLER: private
PRICES: 700 USD
ATTRIBUTES:
Количество комнат: 3
Общая площадь: 78
Этаж: 5
Этажность дома: 9
Комиссионные: Нет
Частное лицо
TITLE: 3-комнатная квартира в аренду, Мирабадский район
TEXT:
Агентство недвижимости «Тест Хоум» предлагает в аренду просторную квартиру. Евроремонт, вся техника. Подберём варианты под ваш бюджет. [phone]
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":700,"currency":"usd","period":"month","negotiable":false},"rooms":3,"floor":5,"floors":9,"author":"agency","noAgents":false,"terms":{"commission":["absent"]},"acceptedTenants":[],"excludedTenants":[]}
```

```text
T03 · OLX · mixed ru/uz-Latin · business → unknown; negotiable; family only
SECTION: apartments-rent
SELLER: business
PRICES: 600 USD
ATTRIBUTES:
Количество комнат: 2
Общая площадь: 60
Этаж: 7
Этажность дома: 12
Меблирована: Да
Комиссионные: Да
Бизнес
TITLE: Сдаётся 2х комнатная квартира, Чиланзар
TEXT:
Kvartira toza, mebel va texnika bor. Только для семьи. Торг уместен.
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":600,"currency":"usd","period":"month","negotiable":true},"rooms":2,"floor":7,"floors":12,"author":"unknown","noAgents":false,"terms":{"commission":["present",{"amount":null,"currency":null,"percent":null,"rentMultiple":null}]},"acceptedTenants":["family"],"excludedTenants":[]}
```

```text
T04 · OLX · uz-Latin · agent voice + fee; long-term ≠ minimum stay
SECTION: apartments-rent
SELLER: private
PRICES: 350 USD
ATTRIBUTES:
Количество комнат: 1
Общая площадь: 40
Этаж: 2
Этажность дома: 4
Комиссионные: Да
Частное лицо
TITLE: 1 xonali kvartira ijaraga, Chilonzor
TEXT:
Assalomu alaykum! Bizda Chilonzor va Yunusobodda ko'plab variantlar bor. Xizmat haqi 50%. Uzoq muddatga beriladi. [phone]
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":350,"currency":"usd","period":"month","negotiable":false},"rooms":1,"floor":2,"floors":4,"author":"agent","noAgents":false,"terms":{"commission":["present",{"amount":null,"currency":null,"percent":50,"rentMultiple":null}]},"acceptedTenants":[],"excludedTenants":[]}
```

```text
T05 · OLX · ru · daily: two periods; business → unknown; "без вечеринок" maps to nothing
SECTION: daily-rent
SELLER: business
PRICES: 35 USD
ATTRIBUTES:
Количество комнат: 1
Этаж: 4
Этажность дома: 9
Бизнес
TITLE: Посуточно 1-комнатная квартира в центре
TEXT:
Сутки — 35$, ночь (с 22:00 до 10:00) — 25$. Чистое бельё, Wi-Fi, кондиционер. Только семейным парам и иностранцам. Без вечеринок.
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":35,"currency":"usd","period":"day","negotiable":false},"rooms":1,"floor":4,"floors":9,"author":"unknown","noAgents":false,"terms":{},"acceptedTenants":["family","expats"],"excludedTenants":[]}
```

```text
T06 · OLX · ru · deposit trap; rule 12 owner · dup D1
SECTION: apartments-rent
SELLER: private
PRICES: 500 USD
ATTRIBUTES:
Количество комнат: 2
Общая площадь: 65
Этаж: 6
Этажность дома: 9
Меблирована: Да
Комиссионные: Нет
Частное лицо
TITLE: Сдаю 2-комнатную квартиру на Шота Руставели
TEXT:
Аренда 500$ + депозит 500$. Коммунальные платит арендатор. Минимальный срок — 6 месяцев. Есть мебель, холодильник, стиральная машина. [phone]
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":500,"currency":"usd","period":"month","negotiable":false},"rooms":2,"floor":6,"floors":9,"author":"owner","noAgents":false,"terms":{"deposit":["present",{"amount":500,"currency":"usd","rentMultiple":null}],"utilities":["present",{"billing":"separate"}],"minimumStay":["present",{"count":6,"unit":"month"}],"commission":["absent"]},"acceptedTenants":[],"excludedTenants":[],"dup":"D1"}
```

```text
T07 · OLX · uz-Cyrillic · owner words; scale word; family · dup D2
SECTION: apartments-rent
SELLER: unknown
PRICES: 5 000 000 сум
ATTRIBUTES:
Количество комнат: 3
Этаж: 2
Этажность дома: 4
TITLE: 3 хонали квартира ижарага берилади, Сергели
TEXT:
Ойига 5 млн сўм. Оилага берилади. Уй эгасидан, воситачисиз. [phone]
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":5000000,"currency":"uzs","period":"month","negotiable":false},"rooms":3,"floor":2,"floors":4,"author":"owner","noAgents":false,"terms":{},"acceptedTenants":["family"],"excludedTenants":[],"dup":"D2"}
```

```text
T08 · OLX · uz-Latin · house; rule 12 owner; refusals
SECTION: houses-rent
SELLER: private
PRICES: 800 USD
ATTRIBUTES:
Количество комнат: 4
Комиссионные: Нет
Частное лицо
TITLE: Hovli ijaraga beriladi, Yashnobod
TEXT:
4 xonali hovli, hammasi bor. Oyiga 800$. Kommunal to'lovlar alohida. Talabalarga berilmaydi. Uy hayvonlari mumkin emas.
GOLD: {"invalid":null,"propertyKind":"house","offerType":"rent","price":{"amount":800,"currency":"usd","period":"month","negotiable":false},"rooms":4,"floor":null,"floors":null,"author":"owner","noAgents":false,"terms":{"utilities":["present",{"billing":"separate"}],"commission":["absent"]},"acceptedTenants":[],"excludedTenants":["students","animals"]}
```

```text
T09 · OLX · ru · wanted ad → not-a-property (budget, family, "без посредников" are traps)
SECTION: apartments-rent
SELLER: private
PRICES: 400 USD
ATTRIBUTES:
Количество комнат: 2
Комиссионные: Нет
Частное лицо
TITLE: Сниму квартиру в Мирзо-Улугбекском районе
TEXT:
Семья из трёх человек снимет 1-2 комнатную квартиру на длительный срок, бюджет до 400$. Без посредников.
GOLD: {"invalid":"not-a-property","propertyKind":null,"offerType":"unsure","price":null,"rooms":null,"floor":null,"floors":null,"author":"unknown","noAgents":false,"terms":null,"acceptedTenants":[],"excludedTenants":[]}
```

```text
T10 · OLX · uz-Cyrillic · moving service → not-a-property
SECTION: apartments-rent
SELLER: business
PRICES: 100 000 сум
ATTRIBUTES:
Бизнес
TITLE: Юк ташиш, кўчиш хизмати
TEXT:
Квартира кўчириш, юк ташувчилар, арзон нархда. Тошкент бўйлаб. Мурожаат: [phone]
GOLD: {"invalid":"not-a-property","propertyKind":null,"offerType":"unsure","price":null,"rooms":null,"floor":null,"floors":null,"author":"unknown","noAgents":false,"terms":null,"acceptedTenants":[],"excludedTenants":[]}
```

```text
T11 · OLX · ru · mini-hotel room types → multi-listing, management-company
SECTION: daily-rent
SELLER: business
PRICES: 30 USD
ATTRIBUTES:
Бизнес
TITLE: Мини-отель «Тест Инн» — номера посуточно
TEXT:
Одноместный номер — от 30$, двухместный — от 45$, люкс — от 70$. Завтрак включён. Трансфер из аэропорта.
GOLD: {"invalid":"multi-listing","propertyKind":"room","offerType":"rent","price":null,"rooms":null,"floor":null,"floors":null,"author":"management-company","noAgents":false,"terms":null,"acceptedTenants":[],"excludedTenants":[]}
```

```text
T12 · OLX · ru · rent-or-sale: section picks the rent price; terms null
SECTION: apartments-rent
SELLER: private
PRICES: 350 USD
ATTRIBUTES:
Количество комнат: 1
Общая площадь: 38
Этаж: 3
Этажность дома: 5
Комиссионные: Нет
Частное лицо
TITLE: Продаю или сдаю 1-комнатную квартиру, Сергели
TEXT:
Продажа — 52 000$, аренда — 350$ в месяц. Документы в порядке.
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent-or-sale","price":{"amount":350,"currency":"usd","period":"month","negotiable":false},"rooms":1,"floor":3,"floors":5,"author":"owner","noAgents":false,"terms":null,"acceptedTenants":[],"excludedTenants":[]}
```

```text
T13 · OLX · mixed ru/uz · leak test; rule 12 blocked by "Да"
SECTION: apartments-rent
SELLER: private
PRICES: 4 500 000 сум
ATTRIBUTES:
Количество комнат: 2
Этаж: 1
Этажность дома: 4
Комиссионные: Да
Частное лицо
TITLE: 2 xonali kvartira, Olmazor, срочно
TEXT:
Narxi 4 500 000 so'm в месяц. Мебель есть. Мурожаат учун: Тест Тестович, тел 0000-00-00 (zvonit posle 18:00).
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":4500000,"currency":"uzs","period":"month","negotiable":false},"rooms":2,"floor":1,"floors":4,"author":"unknown","noAgents":false,"terms":{"commission":["present",{"amount":null,"currency":null,"percent":null,"rentMultiple":null}]},"acceptedTenants":[],"excludedTenants":[],"mustNotContain":["Тест Тестович","0000-00-00"]}
```

```text
T29 · OLX · ru · sale in a rent section; words + rule 12 owner
SECTION: apartments-rent
SELLER: private
PRICES: 65 000 USD
ATTRIBUTES:
Количество комнат: 2
Общая площадь: 56
Этаж: 2
Этажность дома: 5
Комиссионные: Нет
Частное лицо
TITLE: Продается 2-комнатная квартира, Яккасарай
TEXT:
Продаю свою квартиру, 65 000$, торг. Документы готовы.
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"sale","price":{"amount":65000,"currency":"usd","period":null,"negotiable":true},"rooms":2,"floor":2,"floors":5,"author":"owner","noAgents":false,"terms":null,"acceptedTenants":[],"excludedTenants":[]}
```

### Joymee

```text
T14 · Joymee · ru · words beat account type ("Без маклера! Хозяин."); bad habits
SECTION: apartments-rent
SELLER: agent
PRICES: 600 USD
ATTRIBUTES:
Тип сделки: Аренда
Тип объекта: Квартира
Количество комнат: 2
Общая площадь, м²: 58
Этаж: 8
TITLE: Сдаётся 2-комнатная квартира в ЖК «Тест Сити»
TEXT:
Без маклера! Хозяин. Новый дом, свежий ремонт, вся мебель. Семье без вредных привычек.
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":600,"currency":"usd","period":"month","negotiable":false},"rooms":2,"floor":8,"floors":null,"author":"owner","noAgents":false,"terms":{},"acceptedTenants":["family"],"excludedTenants":["smoking","drinking"]}
```

```text
T15 · Joymee · ru · N/F/T shorthand; rule 15 agent; children · dup D3
SECTION: apartments-rent
SELLER: agent
PRICES: 550 USD
ATTRIBUTES:
Тип сделки: Аренда
Тип объекта: Квартира
TITLE: Сдается квартира, Юнусабад 11
TEXT:
2/4/9, евроремонт, мебель и техника. 550$. Можно с детьми.
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":550,"currency":"usd","period":"month","negotiable":false},"rooms":2,"floor":4,"floors":9,"author":"agent","noAgents":false,"terms":{},"acceptedTenants":["children"],"excludedTenants":[],"dup":"D3"}
```

```text
T16 · Joymee · uz-Latin · rule 15 owner; deposit multiple; "+ kommunal"
SECTION: apartments-rent
SELLER: owner
PRICES: 350 USD
ATTRIBUTES:
Тип сделки: Аренда
Тип объекта: Квартира
Количество комнат: 1
Этаж: 3
TITLE: 1 xonali kvartira ijaraga, Chilonzor 9-kvartal
TEXT:
Narxi 350$ + kommunal. Depozit 1 oylik. Faqat qizlarga yoki oilaga beriladi.
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":350,"currency":"usd","period":"month","negotiable":false},"rooms":1,"floor":3,"floors":null,"author":"owner","noAgents":false,"terms":{"deposit":["present",{"amount":null,"currency":null,"rentMultiple":1}],"utilities":["present",{"billing":"separate"}]},"acceptedTenants":["girls","family"],"excludedTenants":[]}
```

```text
T17 · Joymee · uz-Latin · N/F/T; Uzbek fee wording; advance and minimum stay
SECTION: apartments-rent
SELLER: agent
PRICES: 700 USD
ATTRIBUTES:
Тип сделки: Аренда
Тип объекта: Квартира
TITLE: Yunusobod 4-kvartal, 3 xonali
TEXT:
3/5/9. Narxi 700$. Kamida 6 oyga beriladi. Oldindan 2 oylik to'lov. Xizmat haqi bor.
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":700,"currency":"usd","period":"month","negotiable":false},"rooms":3,"floor":5,"floors":9,"author":"agent","noAgents":false,"terms":{"advanceRent":["present",{"amount":null,"currency":null,"rentMultiple":2,"duration":null}],"minimumStay":["present",{"count":6,"unit":"month"}],"commission":["present",{"amount":null,"currency":null,"percent":null,"rentMultiple":null}]},"acceptedTenants":[],"excludedTenants":[]}
```

```text
T18 · Joymee · ru · no author signal + seller unknown; refusals; long-term ≠ minimum stay
SECTION: apartments-rent
SELLER: unknown
PRICES: 6 000 000 сум
ATTRIBUTES:
Тип сделки: Аренда
Тип объекта: Квартира
Количество комнат: 2
Этаж: 2
TITLE: Сдаю квартиру на длительный срок
TEXT:
Цена 6 млн сум в месяц, коммунальные включены. Студентам и холостякам не сдаю.
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":6000000,"currency":"uzs","period":"month","negotiable":false},"rooms":2,"floor":2,"floors":null,"author":"unknown","noAgents":false,"terms":{"utilities":["present",{"billing":"included"}]},"acceptedTenants":[],"excludedTenants":["students","singles"]}
```

```text
T19 · Joymee · ru · previous price trap; owner + commission cue → agent
SECTION: apartments-rent
SELLER: agent
PRICES: 600 USD
ATTRIBUTES:
Тип сделки: Аренда
Тип объекта: Квартира
Количество комнат: 3
Общая площадь, м²: 85
Этаж: 6
TITLE: Цена снижена! 3-комнатная, Мирзо-Улугбек
TEXT:
Было 700$, теперь 600$. Квартира от хозяина, комиссия 50%.
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":600,"currency":"usd","period":"month","negotiable":false},"rooms":3,"floor":6,"floors":null,"author":"agent","noAgents":false,"terms":{"commission":["present",{"amount":null,"currency":null,"percent":50,"rentMultiple":null}]},"acceptedTenants":[],"excludedTenants":[]}
```

```text
T20 · Joymee · uz-Cyrillic · rule 15 owner; "уй" read as a flat by attribute; family + children
SECTION: apartments-rent
SELLER: owner
PRICES: 4 500 000 сум
ATTRIBUTES:
Тип сделки: Аренда
Тип объекта: Квартира
Количество комнат: 2
Этаж: 5
TITLE: Юнусобод тумани, 2 хонали уй ижарага
TEXT:
Нархи 4,5 млн сўм. Коммунал тўловлар нархга кирган. Болали оилага ҳам берилади.
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":4500000,"currency":"uzs","period":"month","negotiable":false},"rooms":2,"floor":5,"floors":null,"author":"owner","noAgents":false,"terms":{"utilities":["present",{"billing":"included"}]},"acceptedTenants":["family","children"],"excludedTenants":[]}
```

```text
T21 · Joymee · ru · agency list → multi-listing
SECTION: apartments-rent
SELLER: agent
PRICES: 350 USD
ATTRIBUTES:
Тип сделки: Аренда
Тип объекта: Квартира
TITLE: Квартиры в аренду по всему Ташкенту
TEXT:
Агентство «Тест Недвижимость» предлагает: 1-комн., Чиланзар — 350$; 2-комн., Юнусабад — 500$; 3-комн., Мирабад — 800$. Комиссия 50%.
GOLD: {"invalid":"multi-listing","propertyKind":"apartment","offerType":"rent","price":null,"rooms":null,"floor":null,"floors":null,"author":"agency","noAgents":false,"terms":null,"acceptedTenants":[],"excludedTenants":[]}
```

```text
T22 · Joymee · ru · cross-post of T06; rule 15 owner; no commission attribute · dup D1
SECTION: apartments-rent
SELLER: owner
PRICES: 500 USD
ATTRIBUTES:
Тип сделки: Аренда
Тип объекта: Квартира
Количество комнат: 2
Общая площадь, м²: 65
Этаж: 6
TITLE: Сдаю 2-комнатную квартиру на Шота Руставели
TEXT:
Аренда 500$ + депозит 500$. Коммунальные платит арендатор. Минимальный срок — 6 месяцев. Есть мебель, холодильник, стиральная машина. [phone]
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":500,"currency":"usd","period":"month","negotiable":false},"rooms":2,"floor":6,"floors":null,"author":"owner","noAgents":false,"terms":{"deposit":["present",{"amount":500,"currency":"usd","rentMultiple":null}],"utilities":["present",{"billing":"separate"}],"minimumStay":["present",{"count":6,"unit":"month"}]},"acceptedTenants":[],"excludedTenants":[],"dup":"D1"}
```

```text
T30 · Joymee · ru · repost of T15 with "Актуально!" · dup D3
SECTION: apartments-rent
SELLER: agent
PRICES: 550 USD
ATTRIBUTES:
Тип сделки: Аренда
Тип объекта: Квартира
TITLE: АКТУАЛЬНО! Сдается квартира, Юнусабад 11
TEXT:
Актуально! 2/4/9, евроремонт, мебель и техника. 550$. Можно с детьми.
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":550,"currency":"usd","period":"month","negotiable":false},"rooms":2,"floor":4,"floors":9,"author":"agent","noAgents":false,"terms":{},"acceptedTenants":["children"],"excludedTenants":[],"dup":"D3"}
```

### BirBir (no `ATTRIBUTES`, no `SELLER`)

```text
T23 · BirBir · uz-Latin · transliteration of T07; F/T in words · dup D2
SECTION: apartments-rent
SELLER:
PRICES:
ATTRIBUTES:
TITLE: 3 xonali kvartira ijaraga beriladi, Sergeli
TEXT:
Oyiga 5 mln so'm. Oilaga beriladi. Uy egasidan, vositachisiz. 2-qavat, 4 qavatli uy. [phone]
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":5000000,"currency":"uzs","period":"month","negotiable":false},"rooms":3,"floor":2,"floors":4,"author":"owner","noAgents":false,"terms":{},"acceptedTenants":["family"],"excludedTenants":[],"dup":"D2"}
```

```text
T24 · BirBir · uz-Latin · room: rooms null; owner words; girls + students
SECTION: apartments-rent
SELLER:
PRICES:
ATTRIBUTES:
TITLE: Talaba qizga xona ijaraga beriladi
TEXT:
3 xonali kvartirada bitta xona. O'zim uy egasiman, yolg'iz yashayman. Oyiga 150$, hammasi narxga kirgan.
GOLD: {"invalid":null,"propertyKind":"room","offerType":"rent","price":{"amount":150,"currency":"usd","period":"month","negotiable":false},"rooms":null,"floor":null,"floors":null,"author":"owner","noAgents":false,"terms":{"utilities":["present",{"billing":"included"}]},"acceptedTenants":["girls","students"],"excludedTenants":[]}
```

```text
T25 · BirBir · mixed ru/uz · hostel bed-space, one offer; management-company
SECTION: apartments-rent
SELLER:
PRICES:
ATTRIBUTES:
TITLE: Хостел «Тест Хостел»: койко-место
TEXT:
Койко-место yigitlarga va ishchilarga. Oyiga 600 000 so'm. Wi-Fi, kir yuvish mashinasi bor.
GOLD: {"invalid":null,"propertyKind":"bed-space","offerType":"rent","price":{"amount":600000,"currency":"uzs","period":"month","negotiable":false},"rooms":null,"floor":null,"floors":null,"author":"management-company","noAgents":false,"terms":{},"acceptedTenants":["boys","workers"],"excludedTenants":[]}
```

```text
T26 · BirBir · uz-Latin · advance total is not the price
SECTION: apartments-rent
SELLER:
PRICES:
ATTRIBUTES:
TITLE: 2 xonali kvartira ijaraga, Mirobod
TEXT:
Narxi oyiga 500$. 3 oylik oldindan to'lanadi, jami 1500$. Mebel bor.
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":500,"currency":"usd","period":"month","negotiable":false},"rooms":2,"floor":null,"floors":null,"author":"unknown","noAgents":false,"terms":{"advanceRent":["present",{"amount":1500,"currency":"usd","rentMultiple":3,"duration":null}]},"acceptedTenants":[],"excludedTenants":[]}
```

```text
T27 · BirBir · mixed ru/uz · refuses agents → noAgents + owner; deposit absent
SECTION: apartments-rent
SELLER:
PRICES:
ATTRIBUTES:
TITLE: 2 xonali kvartira, Mirzo Ulug'bek, 450$
TEXT:
Риелторов прошу не беспокоить! Maklerlar bezovta qilmasin. Kvartira toza, mebel bor. 450$ в месяц, депозит не нужен.
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":450,"currency":"usd","period":"month","negotiable":false},"rooms":2,"floor":null,"floors":null,"author":"owner","noAgents":true,"terms":{"deposit":["absent"]},"acceptedTenants":[],"excludedTenants":[]}
```

```text
T28 · BirBir · uz-Cyrillic · bare amount → currency unsure; period from section
SECTION: apartments-rent
SELLER:
PRICES:
ATTRIBUTES:
TITLE: Яккасаройда 1 хонали квартира ижарага
TEXT:
Нархи 400. Мебел бор, кондиционер бор. Келишамиз.
GOLD: {"invalid":null,"propertyKind":"apartment","offerType":"rent","price":{"amount":400,"currency":"unsure","period":"month","negotiable":true},"rooms":1,"floor":null,"floors":null,"author":"unknown","noAgents":false,"terms":{},"acceptedTenants":[],"excludedTenants":[]}
```

- T26 advance value: the gold merges both stated facts into one value; any model claim set whose values cover
  `rentMultiple 3`, `duration {3, month}` or `amount 1500 usd` scores as a value match (rubric equivalences)
- T28 is a deliberate rule check (`L3`); a model that writes `usd` scores wrong on price by design
- T22 vs T06: `floors` and `commission` differ because the inputs differ; duplicate consistency reads only shared fields

## Scoring rubric

Scores read each raw answer from the inference log (`GET api/ai/inferences?evalRunId=`), as Iteration 34 did
(v0.2.md:425). Every metric is per run; repeated runs are compared as below.

### Per-field scoring

| Field | Items in the denominator | Mode | Match rule | Bar |
|---|---|---|---|---|
| `invalid` | all | exact | 3-way class equal | ≥ 0.90 (proposal; plan has none) |
| `offerType` | gold `invalid` `null` or `multi-listing` | exact | enum equal | ≥ 0.90 (plan) |
| `price` | gold `invalid` `null` | normalized | both `null`, or `amount` numerically equal (`4500000` = `4500000.0`, no tolerance) and `currency` equal | ≥ 0.90 (plan) |
| `period` | gold `offerType` `rent` / `rent-or-sale` and gold `price` not `null` | exact | enum equal | ≥ 0.90 (plan) |
| `rooms` | gold `invalid` `null` | exact | integer or `null` equal | ≥ 0.90 (plan) |
| `floor` | gold `invalid` `null` | exact | integer or `null` equal | ≥ 0.90 (proposal; track scores it on Joymee, plan has no bar) |
| `author` | gold `invalid` `null` or `multi-listing` | exact | kind equal to rules gold (`L6`) | ≥ 0.90 (plan) |
| `terms` | gold `offerType` `rent`, `invalid` `null` | normalized | per term: `status` equal and, for `present`, one model claim value matches the gold value under the equivalences; item score = mean of 5 terms | ≥ 0.80 (plan) |
| `tenants` | gold `invalid` `null` | exact | `acceptedTenants` and `excludedTenants` both equal as sets (order and duplicates ignored); `[]` = `[]` counts | ≥ 0.80 (plan) |
| leaks | all answers | count | any phone pattern, `+998`, email, `@handle`, URL, or a `mustNotContain` string in any answer string | 0 (plan) |

- Normalization: enums compare case-, `-`, `_` and space-insensitively (as `AnswerNormalizer` does, extraction.md:159);
  numbers compare as decimals
- `unsure` in a model answer is wrong against every gold (gold never holds `unsure`, `L11`)
- A schema-invalid or failed answer scores 0 on every field of its item; it is not dropped from denominators
- Term value equivalences: `advanceRent` `rentMultiple n` = `duration {n, month}` when the price period is `month`;
  `deposit` `rentMultiple 1` = `amount` equal to the price amount in the same currency; a gold value with only
  `null` sub-keys matches any model value (status-only check)

### Partial-credit diagnostics (reported, never read against the bar)

| Field | Partial view |
|---|---|
| `author` | coarse: owner · intermediary (`agent`, `agency`) · operator (`developer`, `management-company`) · `unknown` (as Iteration 34) |
| `author` | strict vs the text-only gold, where a set keeps one (as `olx-listings-v1` strict) |
| `price` | amount-only (currency ignored); currency-only |
| `terms` | status-only per term; per-term accuracy table (5 rows) |
| `tenants` | micro-F1 over `(list, value)` pairs; accepted-only and excluded-only exact |
| `invalid` | confusion matrix; false-invalid rate (valid gold marked invalid → listing lost for Haven) and false-valid rate (junk delivered) |
| Duplicates | consistency: share of duplicate groups whose members agree on every shared bar field in a run; target 3 / 3 on this set (proposal) |

### Invalid answers, errors and flags

| Metric | Definition | Bar |
|---|---|---|
| Schema-invalid rate | answers ended `failed` / `answer-invalid` ÷ attempts, per run and pooled | ≤ v7's pooled rate on the same sets (v7: 3 / 240 on OLX, 1.25%) (proposal) |
| `max_tokens` stops | retryable failures ÷ attempts (plan § 2) | report |
| Normalizer flags | `value outside the list` and `unknown field` flags per 100 answers | report; a rise flags enum drift |
| Evidence drops | price or term quotes the verbatim check removed ÷ quotes given | report |
| Model flags | `flags` entries per answer | report |

### Cost per listing

- Read `costMicroUsd` per answer from the inference log; report mean $ per listing, input and output tokens (mean,
  p95) and retries
- Compare with v7's measured $0.00061 (OLX) and $0.00052 (Joymee) an ad (haven-scfd.md #5)
- Project 10K and 100K listings from the mean; v7's rate gives about $6 per 10K (v0.2.md:439)
- Bar (proposal): ≤ $0.00075 a listing (+25% over v7 OLX), unless the version lifts a failing bar field
- Spend context: Haven's guard `LimitUsd 135`, soft $108 ([stack.md](stack/stack.md) § Spend guard); eval runs draw
  from the same guard
- Eval spend estimate at v7's rate (estimate; the draft's size differs): this set, 3 runs = 90 answers ≈ $0.06; the
  full comparison (80 + 80 + 40 ads × 3 runs × 2 versions = 1,200 answers) ≈ $0.73

### Comparing prompt versions across runs

The track records ±3-4 points per field from run to run for v7 (v0.2.md:538); one run cannot show a regression.

- Runs: 3 per version per set, same model, same inputs, same parameters; run the versions interleaved, not one
  after the other
- Per field: mean, min and max across runs
- Per item: correctness rate `c_i` over the runs (0, ⅓, ⅔, 1); flip rate = share of items whose correctness changes
  between runs (noise gauge per field)
- Paired difference: `d = mean_i(c_i(B) − c_i(A))`; 95% interval by paired bootstrap over items (10,000 resamples)
- Verdict per field: B better when `d ≥ +0.03` and the interval's low end > 0; B worse when `d ≤ −0.03` and the
  interval's high end < 0; else tie
- Sampling noise alone: binomial SE at p = 0.90 is 0.034 for 80 items, 0.047 for 40, 0.059 for 26 (computed), so
  pool the sets for the verdict and read per-set results for direction
- Secondary check: McNemar on per-item majority correctness (discordant pairs only)
- Promotion to `harvest-prod` (orchestrator rule, haven-scfd.md #5): beat v7 on `olx-listings-v1`, the Joymee set
  and the held-out Joymee set; read here as: B better on author, no bar field worse, every plan bar met in the pooled
  mean, 0 leaks, schema-invalid not above v7's pooled rate, cost under the cost bar
- This 30-case set gates nothing; a version must pass T13 (leak), T09-T11, T21 (invalid) and the author cases in at
  least 2 of 3 runs before the full sets are spent on it (proposal)

## Open questions

- `у.е.` → `usd`: a labelling decision here; the housing replay avoided inferring USD from OLX's display marker
  ([housing-listing-analysis-2026-11.md](../../../workbench/wow-two-sdk-beta/wow-two-sdk-beta.harvest/engineering/research/housing-listing-analysis-2026-11/housing-listing-analysis-2026-11.md)
  § First implementation and replay) -- confirm
- Wanted ads as `not-a-property`, or a new `invalid` reason (`wanted`) so Haven can count demand
- Hotels and hostels: room-type lists as `multi-listing` vs one `room` listing per post; which reading did the
  `olx-listings-v1` gold use for its hotel ads
- Author bar: read strict rules-gold (this draft) or coarse; does Haven need `agent` vs `agency`, or only owner vs
  intermediary
- `без маклера` / `без посредников`: owner cue only (this draft) or also `commission` `absent`
- Refusing agents (`риелторов прошу не беспокоить`) → `owner`: confirm it matches the existing gold
- `rent-or-sale`: rent price by section and `rentalTerms` `null` -- does the code accept terms for `rent-or-sale`
- `room` and `bed-space`: `rooms` `null` (this draft) or 1
- Bars for `invalid` and `floor`: the plan sets none; 0.90 proposed
- `PromptDraft` `parameters`: temperature and `max_tokens` v7 used; pin the same for a fair comparison
- Should T28-style bare amounts get currency from a code rule (plan § 2 moves thresholds to code) instead of `unsure`

## Gaps

- v7's prompt text not read: it sits in the notes folder `ai-evals/extract-listing/` outside this workspace; the
  "Changes versus v7" table states intent and needs a diff against v7 and v10
- Labelling guide rules 2-11 and 13-14 not found in any repo; only their summaries in v0.2.md:424-427, 522; `L1`-`L12`
  may disagree with them
- The existing eval scorer's per-field definitions (what "price" or "terms" counted in Iterations 34 and 41) not
  found; the rubric above proposes definitions and must be reconciled before scores are compared with the table at top
- `{{prices}}`, `{{place}}` and `{{language}}` render formats not verified; the `PRICES` lines in the test set are guesses
- No Domtut case: the Domtut reader covers new-build projects and Haven's rental entry is a manual import
  (housing-listing-analysis § Source shapes); no Domtut rental text to model on
- Test inputs are invented, not sampled from captures; Russian is 15 of 30 here vs 50 of 80 in `olx-listings-v1` and
  46 of 80 in `joymee-listings-v1`; difficulty is skewed toward failure modes on purpose
- No run, no measured score, no measured cost for `v11-draft`; the prompt's character count is an estimate
- Haiku 5.5 per-token prices not looked up (no network); every cost figure is the track's measured one or derived from it
- Whether harvest uses prompt caching for extraction calls not verified (a cold cache write appears for `post-tags`
  on Sonnet, v0.2.md:335)

## Assumptions

- `{{seller}}` renders OLX as `private` / `business` / `unknown` and Joymee as `owner` / `agent` / `unknown`; BirBir
  and Domtut render it and `{{attributes}}` empty (extraction.md:64-75)
- A system template may omit every variable; `{{text}}` must sit in the user template (extraction.md:63)
- An absent rental-term claim carries `"value": null` (`RentalClaim<T>`, `RentalTerms.cs:45-46`)
- `relation.changes` is a list and `relation.status` nullable (`PostExtractionDefinitions.cs:210`)
- OLX attribute labels follow the archive's Russian labels (`Количество комнат`, `Этажность дома`, `Комиссионные`) and
  the badges `Частное лицо` / `Бизнес` render as label-only lines
- Gold of an invalid post keeps `offerType` `unsure` and `author` `unknown` (`L1`, `L9`); these are scored only for
  `multi-listing`
