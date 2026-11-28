# CashbackPilot — Uzbekistan MICE 50% VAT refund: rules as data

Research date: 2026-11-19 (read-only web research; no sign-ins, no submissions).

## 0. Method and reliability

- Primary text: Cabinet of Ministers resolution No. 373 of 08.07.2026 on lex.uz (UZ/RU, one registered text, reg. no. `09/26/373/0713`, in force 09.07.2026), including the annexed **Nizom** (Regulation, 32 points in 4 chapters) and the **Ilova** (flow scheme).
  - Read through the WebFetch summariser, **not** raw HTML or the PDF. A `curl` attempt was blocked by the permission classifier and not retried.
  - Clause numbers and quoted fragments agreed across 4 independent fetches (RU, UZ ×3, EN). Quotes below are the short fragments the fetch returned.
  - **Before encoding, re-read the PDF of the Nizom and confirm the point numbers.**
- Legal basis: Presidential decree PP-348 of 19.11.2025, point 8(в) (UZ: 8(v)), read on lex.uz the same way.
- Commentary read: norma.uz (free access worked), buxgalter.uz ×2, UzDaily, Kun.uz, Spot, Zamin, Daryo (403), Soliq Telegram, UZA, investfuture.
- Confidence: **H** = primary text, consistent across fetches · **M** = primary but interpretive, or one commentary source · **L** = inference or secondary only.
- `(snippet)` = seen only in a search-result summary, page not fetched.

Notation: `Nizom p.N` = point N of the Regulation · `Ilova` = annex scheme · `Res. p.N` = point N of resolution No. 373 · `PP-348 p.8(в)` = decree point.

---

## 1. Rules table

Links: [Res. 373 (UZ)](https://lex.uz/uz/docs/8316068) · [Res. 373 (RU)](https://lex.uz/ru/docs/8316068) · [PP-348 (RU)](https://lex.uz/ru/docs/7851792) · [PP-348 (UZ)](https://lex.uz/uz/docs/-7851788)

### 1.1 Legal basis, dates, scope

| # | Rule | Value | Clause / source | Conf. |
|---|---|---|---|---|
| R01 | Legal basis | PP-348 of **19.11.2025** (Tourism Committee decree), point 8(в). Resolves the 18/19/20 Nov conflict: lex.uz header says 19.11.2025. | [PP-348](https://lex.uz/ru/docs/7851792); passport shows 19.11.2025 | H |
| R02 | Decree promise | "from 1 April 2026 a procedure is introduced to refund 50% of VAT" to entrepreneurs that organised international conferences and events (MICE tourism) and attracted at least 100 foreign tourists. Roadmap (Annex 6, item 16): Tourism Committee + Ministry of Finance to draft the regulation by March 2026. | PP-348 p.8(в); Annex 6 item 16 (via UZ fetch) | H / M |
| R03 | Procedure act | Cabinet resolution **No. 373, 08.07.2026**, title: "additional measures to support business entities organising MICE tourism events in the republic that serve to increase the flow of tourists". Approves the Nizom. | [Res. 373](https://lex.uz/uz/docs/8316068) | H |
| R04 | In force | **09.07.2026**. Registration `09/26/373/0713`. No amending acts shown on the page. | lex.uz page footer; [norma.uz](http://www.norma.uz/publish/doc/text216106_kak_pooshchryaetsya_mice-turizm) says 09.07.2026 | H |
| R05 | Events before the resolution | **No transitional clause**; nothing in the Nizom refers to 01.04.2026 or to events before 09.07.2026. See unresolved U05. | Nizom (searched for it) | M |
| R06 | Implementation duty | Tourism Committee + Tax Committee to set up the application procedure on the National Tourism Platform **within 3 months** (≈ 8 Oct 2026). | Res. p.3 | H |
| R07 | Territory | Events organised "in the territory of the Republic of Uzbekistan". No venue type, no minimum duration, no minimum cost, no event-size rule beyond the foreign count. | Nizom p.1 (territory); absence checked | M |

### 1.2 Who qualifies

| # | Rule | Value | Clause / source | Conf. |
|---|---|---|---|---|
| R10 | Applicant type | A **legal entity** (юридик шахс) holding a **tour-operator licence** and providing MICE-organisation services. Not any organiser; not an individual entrepreneur; not an unlicensed PCO or agency. | Nizom p.2 (definition of "business entity") | H |
| R11 | Conflict: "any organiser" | PP-348 p.8(в) says "entrepreneurs / business entities" without a licence. Zamin and Kun.uz also say "entrepreneurs/organisers". The Nizom narrows it to licensed tour operators; UzDaily, buxgalter.uz, UZA, Spot and Anhor agree with the Nizom. **Use the Nizom.** | Nizom p.2 vs PP-348 p.8(в) | H |
| R12 | Licence detail | Law "On Tourism" ZRU-549 art. 20: tour-operator activity is licensed by the authorised state body, licence has no term; travel agents work by notification only (so agents do not qualify). | [Law ZRU-549](https://lex.uz/uz/docs/4428101) art. 20 (via fetch) | M |
| R13 | Soliq post differs | Soliq's Telegram post says the organiser "must hold a valid **MICE event licence**". No such licence exists in the Nizom, which says tour-operator licence. Treat as a loose paraphrase. | [t.me/soliqnews/20044](https://t.me/s/soliqnews?q=MICE) | L |
| R14 | Co-organisers | **Not addressed.** Only "one application per MICE event" (R51). | Nizom p.7; absence checked | M |
| R15 | Simplified 6% VAT regime | Companies that switch to the 6% simplified VAT regime lose earlier VAT privileges and cashback mechanisms (Tourism Committee FAQ, 04.08.2026). The Nizom does not mention it. **Inference:** MICE refund likely unavailable, and "VAT actually paid" is 6% of sales with no input credit. | [gov.uz FAQ](https://gov.uz/oz/uzbektourism/news/view/202054) (decree PF-100 of 26.05.2026) | L |

### 1.3 What counts as a qualifying event

| # | Rule | Value | Clause / source | Conf. |
|---|---|---|---|---|
| R20 | Event types | "MICE event": meetings, incentive trips, conferences, exhibitions "and other business events" (open list). | Nizom p.2 | H |
| R21 | "International" | Nizom p.1 and PP-348 say "international conferences and events" but never define "international". In practice the ≥100 foreign test is the only operative criterion. | Nizom p.1; PP-348 p.8(в) | M |
| R22 | Foreign threshold | At least **100 foreign tourists** ("камида 100 нафар чет эллик сайёҳ") ensured "in the event". Counted per event. | Res. p.1; Nizom p.1; Ilova step 2 | H |
| R23 | Wording mismatch | Condition says "foreign **tourists**"; the application attachment says "foreign **participants**" ("чет эл иштирокчилари"). Neither term is defined in the Nizom. | Nizom p.1 vs p.5; confirmed by a dedicated search of the text | H |
| R24 | "Tourist" in law | Law "On Tourism" art. 3: a tourist is a natural person visiting a place of temporary stay **without taking up an activity there**, for 24 h to 12 months or with at least one overnight stay. Excursionist: ≤ 24 h, no overnight. "Foreign tourist" and "MICE" are not defined there. Applying it to the Nizom is **inference**. | [Law ZRU-549](https://lex.uz/uz/docs/4428101) art. 3, 5 (via fetch) | M / L |

### 1.4 How foreign participation is counted and proven

| # | Rule | Value | Clause / source | Conf. |
|---|---|---|---|---|
| R30 | Organiser supplies | Attach to the Tourism Committee application: **list of foreign participants with their entry-to-Uzbekistan and exit data** ("чет эл иштирокчилари рўйхати ҳамда уларнинг Ўзбекистон Республикасига кириш ва чиқиш маълумотлари"). | Nizom p.5 (item 6) | H |
| R31 | Committee verifies | Ilova step 2: the Committee "studies the event data and sends the Tax Committee the information that **at least 100 foreign tourists** were attracted", within 5 working days; the output is an electronic conclusion. | Nizom p.6; Ilova step 2 | H |
| R32 | Who verifies, from what system | **Not stated.** The Nizom does not say who checks entry/exit data or against which system. | Nizom (asked directly) | H (absence) |
| R33 | State already holds data | State bodies exchange data through integrated systems; the entity need not resubmit documents the state already holds. | Nizom p.30 | H |
| R34 | Likely feed (inference) | PP-348 p.10(а)(i): from **01.07.2026** the National Tourism Platform integrates data collected at the state border crossing, with a tourist e-SIM and registration done with tourist consent. Official inbound-tourist statistics cite the State Security Service Border Troops as source. **Inference:** border data is the intended proof, matched to the organiser's list. | [PP-348](https://lex.uz/ru/docs/7851792) p.10; [stat.uz SIAT](https://siat.stat.uz/data/1066/?lang=en) (snippet) | L |
| R35 | Missing conclusion | No electronic conclusion confirming the event was held → refusal. | Nizom p.19 | H |

### 1.5 Money: rate, caps, eligible costs

| # | Rule | Value | Clause / source | Conf. |
|---|---|---|---|---|
| R40 | Rate | **50%** of VAT, from the republican budget, to the entity's bank account. | Res. p.1; Nizom p.4 | H |
| R41 | Cap A | ≤ 50% of the VAT **actually paid** to the republican budget. | Nizom p.16 (also p.4, p.8) | H |
| R42 | Cap B | ≤ 50% of the **VAT on goods and services directly connected with organising the event** ("MICE туризм тадбирини ташкил этиш билан бевосита боғлиқ"). | Nizom p.8, p.16 | H |
| R43 | Combination | Refund = **MIN(cap A, cap B)** — "the lowest amount that results from these conditions". Calculation order (p.17): VAT paid in the period; VAT on related goods/services; 50% of each; take the smaller. Automatic. | Nizom p.16-17; Soliq post (via fetch) | H |
| R44 | Eligible VAT | Only VAT on costs that are **(a) included in the event's organisation costs (production cost)** and **(b) deductible when computing corporate income (profit) tax**. | Nizom p.9 | H |
| R45 | Exclusions | VAT on costs outside the cost base or non-deductible for profit tax. buxgalter.uz adds "non-target or representation expenses above the norm" (commentary, not in the Nizom text read). No positive list of cost categories is published. | Nizom p.9; [buxgalter.uz](https://buxgalter.uz/ru/publish/doc/text216161_kak_turoperatoru_vernut_50_procentov_nds_za_mice-meropriyatie) | H / L |
| R46 | Amended returns | Overpayments arising from amended (уточнённая) returns are outside the procedure. If an amended return later changes the amount, the excess goes back to the budget. | Nizom p.1, p.14, p.22; [UZA](https://uza.uz/ar/posts/milliy-turizm-yagona-platformasi-orqali-byudzhetga-tolangan-qoshilgan-qiymat-soligining-bir-qismini-qaytarish-boyicha-murozhaat-qilish-tartiboti-zhoriy-etiladi_884764) | H |
| R47 | Debt offset | Tax, penalty and fine arrears are repaid from the refund first; only the remainder is paid out. Payment is subject to budget funds being available. | Ilova step 6; UzDaily; buxgalter.uz | M |
| R48 | Separate bookkeeping | MICE-service turnover must be recorded and shown **separately** in the VAT return. Tax Committee "may, if needed" introduce separate product codes (MXIK/IKPU) for MICE services. No codes published. | Nizom p.10-11 | H |

### 1.6 Deadlines and process

| # | Rule | Value | Clause / source | Conf. |
|---|---|---|---|---|
| R50 | Stage 1 deadline | Apply to the **Tourism Committee via the National (Unified) Tourism Platform** within **3 months from the day the event ends**. Late applications are **not considered**. | Nizom p.5; Ilova step 1 | H |
| R51 | One per event | One application per MICE event. | Nizom p.7 | H |
| R52 | Committee review | **5 working days**; electronic conclusion on compliance sent to the Tax Committee. | Nizom p.6; Ilova step 2 | H |
| R53 | Stage 2 deadline | After the **VAT return** is filed, request the refund through the **Soliq mobile app or the e-government tax portal (my3.soliq.uz)**, no later than **3 months** from filing the return. A request filed after the return but inside 3 months is handled under the Nizom. | Nizom p.7, p.12; Ilova step 3 | H |
| R54 | Calculation | Automatic by the Tax Committee's software; Ilova step 4 gives "by the 25th of each month". Refusal notice goes to the taxpayer's personal account within 1 working day. | Nizom p.13, p.15; Ilova step 4 | H |
| R55 | Payment | Tax Committee → Treasury (1 working day) → bank account (1 working day). Overall: within **15 working days** of receipt of the request ("15 days" in the Ilova). | Nizom p.20-21; Ilova steps 5-7 | H / M |
| R56 | Audit | Tax Committee may run extra checks on **high-risk** applications. Risk criteria not defined. | Nizom p.24 | H |
| R57 | Appeal | To a higher body or court under general law. | Nizom p.29 | H |

### 1.7 Refusal, clawback, penalties

| # | Rule | Value | Clause / source | Conf. |
|---|---|---|---|---|
| R60 | Refusal grounds | (1) Nizom requirements not met; (2) incorrect or forged data; (3) no electronic conclusion confirming the event was held; (4) application after the deadline; (5) VAT not actually paid to the budget; (6) other grounds in legislation. | Nizom p.19 | H |
| R61 | Clawback | Excess or unfounded refunds recovered to the budget after amended returns or control measures. | Nizom p.14, p.22 | H |
| R62 | False data | Refusal; amounts already refunded recovered; responsible persons liable under law. No fine amounts in the Nizom. | Nizom p.26 | H |

### 1.8 Channels and legal status of data

| # | Rule | Value | Clause / source | Conf. |
|---|---|---|---|---|
| R70 | Channel resolved | **Two-step**: Stage 1 Tourism Committee via National Unified Tourism Platform; Stage 2 Soliq app / my3.soliq.uz. The conflict "Platform vs Soliq" is not a conflict: both are used, in that order. | Nizom p.5, p.7; Ilova | H |
| R71 | Secondary-source errors | Kun.uz and Spot say the first application goes to the "Tax Committee" (wrong against the Nizom). Anhor-derived search summary reports "Tourism Committee" correctly. | [Kun.uz](https://kun.uz/en/news/2026/07/14/uzbekistan-introduces-50-vat-cashback-for-major-business-tourism-events-dcd9a0), [Spot](https://www.spot.uz/ru/2026/07/10/mice-tourism-cashback/) | H |
| R72 | E-documents | Electronic conclusions and documents produced by the software have legal force; data exchange Committee / Tax Committee / Treasury is electronic. | Nizom p.23, p.28 | H |

---

## 2. Document checklist and application fields

The Nizom defines **no application form, template or field list**; the form will live in the Tourism Platform and the Soliq service. Items marked *stated* come from Nizom p.5; items marked *derived* are fields the engine needs to compute or support the claim.

### Stage 1 — Tourism Committee application (National Tourism Platform), by event end + 3 months

| # | Item | Status | Fields CashbackPilot should capture |
|---|---|---|---|
| D1 | Information about the MICE event | stated (p.5) | event name, type (meeting / incentive / conference / exhibition / other), start and end date, city, venue address, language, organiser legal name, TIN (STIR), tour-operator licence number and issue date, contact person |
| D2 | Event programme | stated | programme file (agenda per day), dates of each session |
| D3 | Cost estimate or calculation of organisational costs | stated | line items: supplier, cost category, net amount, VAT rate, VAT amount, currency, is-in-production-cost flag, is-deductible-for-profit-tax flag, linked document ids |
| D4 | Electronic invoices (ESF / e-faktura) | stated, "if available" | invoice number, date, supplier TIN, amount, VAT, status in the tax system |
| D5 | Online cash-register receipts | stated, "if available" | fiscal receipt number, date, amount, VAT |
| D6 | Bank payment documents | stated | payment order number, date, amount, payer account, payee, link to invoice |
| D7 | List of foreign participants with entry and exit data | stated | per person: full name, citizenship, passport number, date of birth, role (delegate / speaker / exhibitor / staff / guest), registration id, **entry date and border point, exit date and border point**, hotel or overnight stays (supports the "tourist" definition), consent flag for platform data matching. Field set is **recommended, not mandated** |
| D8 | Other documents required by legislation | stated | unknown; keep an open attachment slot |

### Stage 2 — VAT side

| # | Item | Status | Fields |
|---|---|---|---|
| D9 | VAT return with MICE turnover shown separately | stated (p.11) | return period, MICE turnover amount, output VAT on MICE, MXIK/IKPU codes when introduced (p.10) |
| D10 | Refund request in Soliq app or my3.soliq.uz | stated (p.7) | derived: Committee e-conclusion reference, VAT-return reference, bank account, filing date (must be ≤ return date + 3 months) |

### Engine pre-checks (derived)

- foreign count ≥ 100, deduplicated by passport, entry and exit within the event window
- applicant is a legal entity with an active tour-operator licence, not on the 6% simplified VAT regime (U12)
- event end date + 3 months not passed; event end date ≥ 09.07.2026 (safe) or in the grey window (U05)
- every VAT line is in the cost base and deductible; VAT proven by e-invoice and bank payment
- no earlier application for the same event (one per event)
- cap A input: VAT actually paid for the period; cap B input: eligible related input VAT
- open tax arrears, to show the expected net payout

---

## 3. Worked example

Event: **150 foreign participants** (≥ 100, passes R22). Costs **UZS 3,000,000,000** that bear VAT. Standard VAT rate **12%** (Tax Code, 2026 policy keeps 12%; secondary source, [buxgalter.uz](https://buxgalter.uz/publish/doc/text217887_kosvennye_nalogi_v_uzbekistane_nds_i_akciznyy_nalog)). Assumption: UZS 3bn is the net cost; every cost is in production cost and deductible for profit tax.

Formula: `refund = MIN(0.5 × VAT actually paid to budget, 0.5 × eligible VAT on directly related costs)`.

Input VAT on event costs = 3,000,000,000 × 12% = **360,000,000**. Cap B = 50% × 360,000,000 = **180,000,000** in every scenario where all costs are eligible.

Cap A is not determined by the cost figure. It depends on the operator's net VAT paid to the budget (output VAT minus input VAT), so the example needs an assumption:

| Scenario | VAT actually paid to budget | Cap A (50%) | Eligible input VAT | Cap B (50%) | **Refund** | Binding cap |
|---|---|---|---|---|---|---|
| S1 — large other turnover, VAT paid 600m | 600,000,000 | 300,000,000 | 360,000,000 | 180,000,000 | **180,000,000** | B |
| S2 — only this event, sold at cost + 10% (net sale 3.3bn, output VAT 396m, net payable 36m) | 36,000,000 | 18,000,000 | 360,000,000 | 180,000,000 | **18,000,000** | A |
| S3 — as S1 but 10% of costs non-deductible (eligible costs 2.7bn) | 600,000,000 | 300,000,000 | 324,000,000 | 162,000,000 | **162,000,000** | B |
| S4 — as S1 but UZS 3bn includes VAT (VAT = 3bn × 12/112 = 321,428,571) | 600,000,000 | 300,000,000 | 321,428,571 | 160,714,286 | **160,714,286** | B |
| S5 — as S1 but only 99 foreign participants | 600,000,000 | — | — | — | **0** (R22 fails, Nizom p.19) | eligibility |

- Net payout with UZS 25,000,000 of tax arrears in S1: 180,000,000 − 25,000,000 = **155,000,000** (R47).
- S1 equals 6.0% of net event cost. S2 shows the practical trap: a thin-margin operator with a low net VAT position gets far less than 50% of the input VAT.
- Interpretation flag: cap A as "VAT actually paid" for the period, versus only the VAT tied to this event, is not settled (U08). S2 assumes the period equals the event.

Timeline example (event ends 27 Nov 2026): Stage 1 file by **27 Feb 2027** → Committee conclusion in ≤ 5 working days → VAT return filed on date X → refund request by X + 3 months → Tax Committee calculation (by the 25th of the month) → payment within 15 working days of the request.

---

## 4. Uptake evidence

**No evidence of any filed, approved or paid MICE refund found** (searches in RU, UZ, EN; Nov 2026).

- Rule coverage only: UzDaily 10 Jul 2026, Spot 10 Jul, Zamin 10 Jul, Kun.uz 14 Jul, norma.uz 13 Jul, UZA 21 Jul, investfuture 10 Jul. Pure news summaries; none quote officials or operators.
- Soliq's official Telegram announced the mechanism as "introduced (joriy etildi)", with no start date for filings and no statement that the Soliq or Platform service is live ([post](https://t.me/s/soliqnews?q=MICE); date not shown on the fetched page).
- No confirmation that the Platform's MICE module exists. The 3-month set-up deadline (≈ 8 Oct 2026) has passed with no public launch notice found. Platform history: trial from 1 Sep 2025 (Anhor, 11 Dec 2024 piece); border-data integration planned from 1 Jul 2026 (PP-348 p.10).
- No Tourism Committee statement, FAQ, webinar or operator reaction on the MICE refund found. A Tourism Committee FAQ (04.08.2026) covers the simplified VAT regime only, not MICE.
- Adjacent signals: Uzbekistan joined ICCA in Aug 2026 ([gov.uz](https://gov.uz/en/uzbektourism/news/view/200780)); Tashkent hosts international events in Dec 2026 ([gov.uz](https://gov.uz/en/uzbektourism/news/view/201454), snippet). These show the demand side, not use of the refund.
- General (non-MICE) tourism VAT cashback has real uptake: 41 tour operators UZS 2.1bn, 163 hotels UZS 9.2bn by 26 Nov 2025 (snippet, [VATupdate](https://www.vatupdate.com/2026/09/20/uzbekistan-eases-vat-refund-rules-for-key-sectors/)); 15 tour operators UZS 273.1m as of 6 Apr 2026 (snippet, Spot). This is a different scheme; do not read it as MICE uptake.

---

## 5. Related incentives a filing tool could also cover

| Incentive | Value and conditions | Evidence pack | Source | Conf. |
|---|---|---|---|---|
| General tourism VAT cashback (tour operators, hotels, catering) | Rates by sector, historically 20% for tour operators and hotels; catering 20/40% depending on cashless share; stability-rating tiers removed by presidential decree PF-175 of 27.08.2026, re-applications from 07.09.2026, March–April 2026 applications accepted until 25.09.2026. Apply via Soliq. | e-invoices, VAT return | [gov.uz Soliq](https://gov.uz/oz/soliq/news/view/220746); [VATupdate](https://www.vatupdate.com/2026/09/20/uzbekistan-eases-vat-refund-rules-for-key-sectors/) (snippet) | M / L |
| "Open Tourism Season" package (decree number not found) | Tour operators and hospitality: 50% VAT cashback (conditions unstated); resident tour operators: **USD 5,000 per 1,000 foreign tourists** from target countries; airlines USD 100 per foreign tourist on new routes; financial mechanisms from 01.06.2026. | tourist counts (inferred) | [Kun.uz 12 Jun 2026](https://kun.uz/en/news/2026/06/12/uzbekistan-rolls-out-major-tourism-drive-with-subsidies-tax-refunds-and-influencer-campaigns-8aed09); [Gazeta](https://www.gazeta.uz/en/2026/03/27/tourism/) | M |
| Marketing subsidy | 25% of promotion spend abroad for local tour operators, cap UZS 500m, from Sept 2026 | promotion invoices | [Kun.uz 18 Apr](https://kun.uz/en/news/2026/04/18/govt-to-subsidize-marketing-costs-for-businesses-attracting-foreign-tourists), [1 May](https://kun.uz/en/news/2026/05/01/uzbekistan-to-subsidize-tour-operators-tourism-events-to-boost-inbound-travel) | M |
| Foreign tour-operator famtrips | State reimburses transport, hotel and meals of invited foreign operators, 01.09.2026–31.12.2030, no cap stated | invoices, guest list | Kun.uz 1 May 2026 | M |
| Event-organiser financing | Partial state financing (up to 1 year) of private organisers of cultural, entertainment and concert events for tourists, via the Tourism Support Fund council; limits set by the council | event schedule, venue approval | Kun.uz 1 May 2026 | L |
| Simplified 6% VAT (negative interplay) | Cashback and earlier VAT privileges lost on switch; see R15 | — | [gov.uz FAQ](https://gov.uz/oz/uzbektourism/news/view/202054) | M |

No decree numbers or application channels for rows 2 to 5 were found; verify on lex.uz before building on them.

---

## 6. Unresolved

| # | Question | Why it matters for the engine |
|---|---|---|
| U01 | Is the Platform MICE module and the Soliq refund service live, and what are the real form fields? Res. p.3 deadline (≈ 8 Oct 2026) passed with no launch notice found. | Form schema and export format |
| U02 | Definition of "foreign tourist" / "foreign participant": residents with foreign passports, foreign staff, speakers, exhibitors, day visitors (< 24 h), accompanying persons. Law "On Tourism" art. 3 tourist test is the nearest definition. | The core 100-count |
| U03 | Whether the 100 are counted over the whole event, per day, or unique persons; hybrid and series events. | Count logic |
| U04 | Who verifies entry/exit data and from which system; whether organiser-supplied lists are matched with border data (PP-348 p.10 e-SIM route is only inferred). | Evidence quality, mismatch risk |
| U05 | Events between 01.04.2026 (decree date) and 08.07.2026, or earlier: Nizom has no transitional rule, and the 3-month window from event end may have closed. | Date gate |
| U06 | "International" event: no definition; minimum duration, venue and cost not set. | Eligibility edge cases |
| U07 | Co-organisers, PCO subcontracting, several tour operators on one event; which one files when only one application per event is allowed. | Applicant model |
| U08 | Cap A basis: VAT actually paid for the reporting period vs VAT tied to the event; treatment of VAT credit carry-forward or a negative net position (refund may be zero). | Refund calculation, as in S2 |
| U09 | Cost categories: no positive list. Which costs count as "included in production cost" and "deductible for profit tax" (Tax Code norms for representation, catering, gifts, entertainment). | Cost classifier |
| U10 | MXIK / IKPU codes for MICE services and the VAT-return line for separate reporting (Nizom p.10-11, "if needed"). | Bookkeeping export |
| U11 | Interaction with the general tourism cashback (20%) and the 50% summer cashback: can the same input VAT be claimed twice? Not addressed in the Nizom. | Double-claim guard |
| U12 | Does the 6% simplified-VAT regime exclude MICE refunds (R15 is inference)? | Applicant pre-check |
| U13 | "High-risk" audit criteria (Nizom p.24); penalty amounts for false data; appeal time limits. | Risk warnings |
| U14 | Payment timing: "15 working days" (Nizom p.21) vs "15 days" (Ilova step 7); Tax Committee calculation by the 25th of each month; payment only if budget funds exist. Actual cycle can exceed 15 working days. | User expectations |
| U15 | PP-348 p.8(в) page shows a "previous version" link, i.e. earlier wording, not attributed to an amending act; the amendments listed (PQ-78, PQ-161, PF-175) do not touch the MICE point. | Low risk, confirm on the PDF |
| U16 | Clause numbers were read via a summariser; confirm against the PDF. norma.uz commentary was readable; the earlier `Неверный логин или пароль` results were snippet titles, not a block. | Citation accuracy |

---

## 7. Engine core as data (draft)

```yaml
refund:
  rate: 0.50                       # Res.373 p.1; Nizom p.4
  formula: min(0.5 * vat_actually_paid, 0.5 * eligible_related_input_vat)   # Nizom p.16-17
  eligible_vat_line: in_production_cost AND profit_tax_deductible           # Nizom p.9
  exclude: amended_return_overpayments                                      # Nizom p.1
  offset_arrears_first: true                                                # Ilova step 6
applicant:
  legal_entity: true                                                        # Nizom p.2
  tour_operator_licence_active: true                                        # Nizom p.2
  check_simplified_vat_6pct: warn                                           # inference
event:
  territory: UZ                                                             # Nizom p.1
  foreign_participants_min: 100                                             # Res.p.1; Nizom p.1
  proof: [participants_list_with_entry_exit]                                # Nizom p.5(6)
  one_application_per_event: true                                           # Nizom p.7
deadlines:
  stage1_platform_application: event_end + 3 months                        # Nizom p.5, late = not considered
  committee_review: 5 working days                                          # Nizom p.6
  stage2_soliq_request: vat_return_date + 3 months                          # Nizom p.7
  payment: 15 working days from request                                     # Nizom p.21
refusal: [non_compliance, false_data, no_committee_conclusion, late, vat_not_paid, other_law]  # Nizom p.19
clawback: [amended_return, control_measures, false_data]                    # Nizom p.14, 22, 26
```

---

## 8. Sources

- Primary: [Res. 373 UZ](https://lex.uz/uz/docs/8316068) · [Res. 373 RU](https://lex.uz/ru/docs/8316068) · [Res. 373 EN machine translation](https://lex.uz/docs/8321878) · [PP-348 RU](https://lex.uz/ru/docs/7851792) · [PP-348 UZ](https://lex.uz/uz/docs/-7851788) · [Law ZRU-549](https://lex.uz/uz/docs/4428101)
- Commentary: [norma.uz](http://www.norma.uz/publish/doc/text216106_kak_pooshchryaetsya_mice-turizm) · [buxgalter.uz RU](https://buxgalter.uz/ru/publish/doc/text216161_kak_turoperatoru_vernut_50_procentov_nds_za_mice-meropriyatie) · [buxgalter.uz UZ](https://buxgalter.uz/oz/publish/doc/text216162_turoperatorga_mice_tadbiri_uchun_qqsning_50_foizini_qanday_qaytarish_mumkin) · [UzDaily](https://www.uzdaily.uz/en/mice-event-organizers-in-uzbekistan-to-receive-50-percent-vat-refund/) · [Kun.uz](https://kun.uz/en/news/2026/07/14/uzbekistan-introduces-50-vat-cashback-for-major-business-tourism-events-dcd9a0) · [Spot](https://www.spot.uz/ru/2026/07/10/mice-tourism-cashback/) · [Zamin](https://zamin.uz/en/uzbekistan/211603-new-tourism-incentive-in-uzbekistan-50-of-vat-to-be-refunded-to-entrepreneurs.html) · [UZA](https://uza.uz/ar/posts/milliy-turizm-yagona-platformasi-orqali-byudzhetga-tolangan-qoshilgan-qiymat-soligining-bir-qismini-qaytarish-boyicha-murozhaat-qilish-tartiboti-zhoriy-etiladi_884764) · [investfuture](https://investfuture.ru/articles/uzbekistan-zapuskaet-vozvrat-50-0-nds-dlya-podderzhki-mice-turizma-1182874450) · [Soliq Telegram](https://t.me/s/soliqnews?q=MICE) · [gov.uz Soliq VAT refund](https://gov.uz/oz/soliq/news/view/220746) · [gov.uz tourism FAQ](https://gov.uz/oz/uzbektourism/news/view/202054)
- Not readable: Daryo (403), VATupdate 14 Sep 2026 (403, used its snippet via search).
