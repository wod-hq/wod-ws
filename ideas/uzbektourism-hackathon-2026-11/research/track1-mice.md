# Track 1 (Business / MICE) -- research and ideas

Written 2026-11-18. Read-only research (web only). Every factual claim carries a link; where a source is weak (advertorial, vendor claim, paywalled, aggregator) it is labelled. "Not found" means I searched and found nothing, not that it does not exist.

Hackathon page ([hackathon.uzbektourism.uz](https://hackathon.uzbektourism.uz/)): track 1 = SaaS for exhibitions, services for conference organizers, corporate travel solutions. No scoring criteria, no datasets or APIs provided, no partners named, 7 mentors listed (AI engineer at Exadel, product leader, marketer, university vice-rector, gallery CEO, health-AI CTO, ex-Apple/Samsung founder).

---

## 1. Scorecard (my own labels -- the parent chat scores)

| # | Idea | Sub-track | Bold | Evidence for the pain | 48h demo | Committee / TITF as first customer |
|---|---|---|---|---|---|---|
| 1 | CashbackPilot -- MICE VAT-refund evidence autopilot | conference organizers | yes | strong (new rule, documented document list) | strong | Committee is the reviewer; strong |
| 2 | Impact Ledger -- verified attendance and impact numbers | exhibitions + gov analytics | yes | strong (official figures conflict) | medium | strong |
| 3 | Delegate Entry Concierge -- visa / registration / invitation planner | conference organizers | yes | medium | strong | medium |
| 4 | Bleisure Extender -- convert delegates into extra-night travellers | conference organizers | yes | medium (one weak source for "leakage") | medium | strong |
| 5 | HostedBuyer DealRoom -- AI matchmaking plus outcome tracking for TITF-style fairs | exhibitions | no | strong (no digital tools, no counts) | strong, testable on the TITF floor | strong |
| 6 | BoothLens -- AI lead capture for exhibitors | exhibitions | no | weak (no local evidence) | strong | weak |
| 7 | Live Interpreter -- UZ/RU/EN live subtitles | conference organizers | no | weak | strong but risky | weak |
| 8 | Date & Capacity Radar -- national MICE calendar and hotel-squeeze forecast | organizers + gov | no | medium (no unified calendar found) | medium | strong |
| 9 | ICCA Bid Copilot -- RFP in, bid book out | destination / organizers | yes | medium | strong | strong (Committee is the ICCA member) |
| 10 | VenueRFP -- Telegram RFP and quote comparison | conference organizers | no | weak | weak (mocked supply) | weak |
| 11 | TripDesk -- Telegram AI travel desk for SMEs | corporate travel | no | medium (competitors exist) | weak (mocked inventory) | weak |

---

## 2. Research digest (what is actually known)

### The event scene
- **TITF 2026** (31st Tashkent International Tourism Fair) runs 25-27 Nov 2026 at CAEx, organizer Iteca Exhibitions; sections include "Digital tourism" and "MICE business tourism" ([TITF 2026 brochure](https://adr-docs.karlerss.com/7Z12VGPd6sjfJeSIHWVOffh0UdyqvpTB/TITF-2026%20Presentation%20Brochure.pdf)). The titf.uz page lists only "Buyer Registration" and "Stand reservation" links and no app ([titf.uz](https://titf.uz)). Same dates and venue as the hackathon (per the task brief).
- **TITF 2025 figures conflict across official sources**: the Tourism Committee's closing note says 15,000+ visitors from 72 countries, 44 stands, "Hosted Buyers" programme with 10 foreign + 30+ domestic companies and 50+ contracts, "thousands of negotiations" with no exact count, no digital tools mentioned, organizers Tourism Committee + National PR Center + Interforum ([gov.uz](https://gov.uz/en/uzbektourism/news/view/106576)). The 2026 brochure gives the same year as 85 companies, 20 countries, 4,000 visitors. The titf.uz stats block (undated) says 300 companies, 60+ countries, 13,500 visitors.
- **Iteca Exhibitions**: UFI member since 2007; spring 2026 season = 12 exhibitions + 4 conferences, 2,981 exhibitors, 77,278 visits (advertorial, organizer's own numbers) ([spot.uz](https://www.spot.uz/ru/2026/06/03/iteca-exhibitions/)).
- **ICTWEEK Uzbekistan** 22-25 Sep 2026 at CAEx: ~25,000 visitors expected, 2,000+ foreign participants from 70 countries ([Times of Central Asia](https://timesca.com/ictweek-uzbekistan-2026-global-tech-tashkent/)). A promotional article says shuttles ran from four nodes, online pre-registration gave a digital access code, officials worry about delegates leaving right after the event ("leakage"), and a hotel price spike was forecast ([nomadlawyer](https://nomadlawyer.org/ictweek-brings-global-visitors-to-tashkent-and-opens-a-new-door-for-uzbekistan-tourism), weak source).
- **Tashkent International Investment Forum** 16-18 Jun 2026: 10,409 registered participants, 3,802 foreign delegates from 102 countries, 166 agreements worth ~$43.1B ([Daryo](https://daryo.uz/2026/06/19/tiif-2026-secures-432bn-in-agreements-as-uzbekistan-sets-new-investment-record/), [Fergana Agency](https://en.fergana.agency/news/147434/)).
- **Venues**: CAEx = 23,000 m2 total, 18,000 m2 indoor; a directory listing says no Wi-Fi, bank/ATM, business centre, café, mobile app or online registration (directory listing, may be stale) ([expomap](https://expomap.ru/places/caex-uzbekistan/)). Palace of International Forums main hall quoted at 1,800-2,200 seats depending on source ([Hire Space](https://hirespace.com/Venues/Tashkent/110014/Palace-Of-International-Forums-Uzbekistan)). Silk Road Samarkand congress centre: 13 rooms, 18,000 m2 ([venue page](https://www.silkroad-samarkand.com/banquets-and-events/congress-centre/)). Hotel halls: JW Marriott up to 600 theatre-style, Hilton Tashkent City 500, Swissotel 450; the editorial list has no prices or booking links ([Afisha.uz](https://www.afisha.uz/ru/gorod/2026/11/15/business-meetings)).
- **Hotel stock**: 51 international-brand hotels, 6,664 rooms nationwide at 1 Aug 2026 ([gov.uz](https://gov.uz/en/uzbektourism/news/view/212955)). No Tashkent or Samarkand room count found.
- **International meetings are few**: UIA counts 9 meetings in 2023 (rank 71) and 70 since 2004 (rank 137) ([UIA](https://uia.org/s/geo/en/1400000242)); UIA is not ICCA. Uzbekistan joined ICCA on 1 Aug 2026 via the tourism-products project office; the notice gives no MICE numbers ([gov.uz](https://gov.uz/ru/uzbektourism/news/view/200780)). The International Astronautical Congress 2028 in Samarkand targets 10,000 participants ([Kun.uz](https://kun.uz/en/news/2026/03/19/government-announces-major-incentives-for-tour-operators-and-airlines-to-boost-tourism)).
- Do not use the "22-fold rise in foreign business visitors" headline as MICE demand ([Daryo](https://daryo.uz/en/2026/01/26/uzbekistan-sees-22-fold-rise-in-foreign-business-visitors-in-2025/), page blocked to me): in H1 2025, 207,536 of 223,600 business entries were Afghan citizens ([Kun.uz](https://kun.uz/en/news/2025/08/06/business-visits-from-afghanistan-to-uzbekistan-surge-amid-termez-trade-zone-reforms), [stat.uz](https://stat.uz/en/press-center/news-of-committee/63019-o-zbekistonga-tijorat-maqsadida-kelgan-xorijliklar-soni-3-4-barobarga-oshgan-3)) -- traders, not delegates.

### Rules and state programmes that create MICE pain right now
- **50% VAT refund for MICE events**: presidential decree PP-348 (19 Nov 2025) set it from 1 Apr 2026 for organizers attracting 100+ foreign participants ([Kun.uz](https://kun.uz/en/news/2025/11/21/government-announces-tax-and-customs-relief-measures-for-tourism-investors)); Cabinet resolution No. 373 (8 Jul 2026) set the procedure. Application within 3 months after the event; documents: programme, cost estimate, e-invoices, online cash-register receipts, bank payment documents, list of foreign participants with entry/exit data; Tourism Committee reviews within 5 working days and sends an electronic opinion to the Tax Committee, which checks by automated system, may audit high-risk cases, pays within 15 working days; refund is capped at 50% of VAT paid and 50% of VAT in the event's cost, only for costs in production cost and deducted for corporate income tax; one application per event ([UzDaily](https://www.uzdaily.uz/en/mice-event-organizers-in-uzbekistan-to-receive-50-percent-vat-refund/), [Kun.uz](https://kun.uz/en/news/2026/07/14/uzbekistan-introduces-50-vat-cashback-for-major-business-tourism-events-dcd9a0), [Zamin](https://zamin.uz/en/uzbekistan/211603-new-tourism-incentive-in-uzbekistan-50-of-vat-to-be-refunded-to-entrepreneurs.html)). Sources disagree on who qualifies (organizers vs licensed tour operators) and on the filing channel (Tourism Platform vs Soliq). Standard VAT is 12% ([Trend](https://www.trend.az/business/4133255.html)).
- **Foreign tour operators**: from 1 Sep 2026 to 31 Dec 2030 the state partially reimburses transport, accommodation and meals of foreign operators invited to Uzbekistan ([Kun.uz](https://kun.uz/en/news/2026/05/01/uzbekistan-to-subsidize-tour-operators-tourism-events-to-boost-inbound-travel)). No mechanics found.
- **Unified National Tourism Platform and app** planned for 1 Jul 2026: itinerary building, single ticket, digital guide, tourist registration from border data with consent, AI and big-data system "before 2027"; no mention of MICE or third-party APIs ([Tashkent Times](https://www.tashkenttimes.uz/national/16477-president-signs-measures-to-digitalize-tourism-sector-decree)). Launch not confirmed; it already slipped once from 2025 ([Kun.uz](https://kun.uz/en/news/2024/12/16/uzbekistan-to-launch-unified-national-tourism-platform-in-2025)).
- **Entry rules are fragmented**: the ICHO 2026 site hands out visa info as a Word file with a 4-tier visa-free list and an "original invitation letter" requirement ([icho2026.uz](https://icho2026.uz/visa-info.docx)); US citizens became visa-free from 1 Jan 2026 per [Kun.uz](https://www.kun.uz/en/news/2025/11/03/uzbekistan-to-introduce-visa-free-regime-for-us-citizens-from-2026), which that file does not list; business visas take 2-3 working days for 15 named countries ([Kun.uz](https://kun.uz/en/news/2025/10/23/uzbekistan-simplifies-business-visa-process-for-15-countries)). Hotels register foreign guests in E-mehmon; a bill raising liability for late submission passed first reading in July 2026 and went back for revision on 11 Aug ([Kun.uz](https://kun.uz/en/news/2026/07/23/uzbekistan-moves-to-strengthen-enforcement-of-foreign-guest-registration-rules), [Daryo](https://daryo.uz/2026/08/12/uzbekistan-lawmakers-send-migration-control-bill-back-for-revision-over-proposed-fines/)). No third-party E-mehmon API found.
- **Business-trip rules** reportedly changed: the 2015 regulation on foreign-trip expenses lapsed 29 Sep 2026, replaced by Cabinet resolution No. 303 (11 Jun 2026); domestic trip norms are advisory for private firms (secondary accounting site, mostly paywalled) ([buxgalter.uz](https://buxgalter.uz/publish/doc/text217601_kak_vyplachivat_komandirovochnye_rashody_pri_komandirovkah_za_predely_uzbekistana11111)).

### Digital context
- Telegram reach: ~76% of the internet audience / ~25M users (Wunder Digital figure) ([UzDaily](https://uzdaily.ru/en/telegram-76-reach-youtube-no-1-e-commerce-on-the-rise-inside-uzbekistans-digital-landscape/)). Telegram bot payments list Payme and Click as providers; UzCard and Humo cards ([Telegram docs](https://core.telegram.org/bots/payments), [Spot.uz 2021](https://www.spot.uz/oz/2021/06/24/telegram-payments/)). Payme and Click have public merchant docs ([example integration repo](https://github.imc.re/PayTechUz)). Payment market: Paynet, Payme, Click lead ([Spot.uz](https://www.spot.uz/ru/2026/08/08/fintech-h1/)).
- Stripe does not onboard Uzbekistan-registered businesses (vendor blogs, not Stripe) ([Osome](https://osome.com/uk/blog/stripe-verified-business-account-uzbekistan)); Cvent advertises 130+ currencies and says nothing country-specific ([Cvent](https://www.cvent.com/en/event-management-software/event-payment-processing)).
- Identity and e-sign: OneID and MyID have no public developer docs I could find ([OneID](https://egov.uz/en/projects/one-id)); E-IMZO signing works by QR to its mobile app, only unofficial npm integration found ([npm](https://www.npmjs.org/package/e-imzo-integration)). Didox (e-invoices) claimed in use by 80%+ of enterprises (secondary) ([the-tech.kz](https://the-tech.kz/kak-startap-iz-uzbekistana-didox-izmenil-rynok-dokumentooborota/)); only an unofficial SDK found ([GitHub](https://github.com/mirzaevoff/didox)). Fiscal receipts are `ofd.soliq.uz` links ([dev.fbox.uz](https://dev.fbox.uz/pages/api-reference/endpoint/payment/click/fiscalization)); no verified public verification API.
- Uzbek speech recognition: Muxlisa reports WER 11.39% (call-centre) and 13.42% (YouTube), vendor-reported ([UZINFOCOM](https://uzinfocom.uz/projects/muxlisa-ai-en-3)); ElevenLabs' Uzbek page shows two inconsistent sets of numbers and lists Whisper Large v3 at 96.7% WER on FLEURS ([ElevenLabs](https://elevenlabs.io/speech-to-text/uzbek)); Aisha claims 90%+ ([Aisha](https://aisha.group/en/uzbek-speech-recognition)). Treat Uzbek ASR as unproven until tested on a real mic.

### Tools that already exist
- Global: [Cvent Supplier Network](https://www.cvent.com/en/supplier-network/event-venue-sourcing) (~340K venues, free basic tier, Pro $299, no Uzbekistan evidence), [Swapcard hosted-buyer meetings](https://www.swapcard.com/blog/swapcard-unveils-hosted-buyer-smart-meetings-exhibitor-marketplace) (does not auto-translate event content ([help](https://help.swapcard.com/en/articles/8158928-making-an-event-available-in-multiple-languages))), [Brella](https://toolradar.com/tools/brella/pricing) (quote-only pricing), [b2match](https://www.capterra.co.uk/software/141828/b2match) (Russian UI listed, from ~EUR 690), [Interprefy AI](https://knowledge.interprefy.com/what-languages-can-interprefy-ai-translate-from-and-to) (lists Uzbek), [Perk](https://www.perk.com/blog/best-corporate-travel-booking-websites/) / Navan (no Uzbekistan inventory evidence either way).
- Local or regional: [Event Tech](https://www.spot.uz/ru/2017/12/20/eventtech/) (2017 QR registration, status unknown), [IjaraSoft](https://www.outsource.gov.uz/media/presentation-of-startup-projects-held-in-namangan) (event announcements and registration, IT Park showcase 2025), ticketing via [iticket.uz](https://iticket.uz/en/venues/palace-of-international-forum), Uniticket, Ticketon; corporate travel: [Triplicity](https://dyninno.com/en/news-room/triplicity-introducing-a-new-era-in-corporate-travel-management/) (Uzbekistan 2024), [BCD Travel](https://www.bcdtravel.com/country/uzbekistan) (Tashkent since 2001), [Travel Code B2B](https://travel-code.com/uz/b2b), [MyBooking.uz](https://www.spot.uz/ru/2021/07/20/mybooking), and [Freedom Business Travel's Telegram/Slack AI agent](https://freedom-travel.kz/business/ai-agent) (beta, Kazakh and Russian, Uzbekistan coverage unconfirmed). Centrum Air has an NDC gateway ([Verteil](https://www.verteil.com/blog/centrum-air-launches-next-generation-airline-retailing-and-distribution-platform-powered-by-verteil)); Uzbekistan Airways runs Amadeus ([Uzbekistan Airways](https://www.uzairways.com/en/press-center/news/uzbekistan-airways-migrates-amadeus-technology-part-strategic-it-agreement)).
- I found no local tool for exhibition lead capture, hosted-buyer matchmaking, event impact audit or VAT-refund evidence, and no published pain-point interviews with Uzbek organizers or corporate travel managers. Demand for items 1-3 is inferred from rules and official documents, not from user complaints -- validate on Day 1.

---

## 3. Ideas

### 1. CashbackPilot -- MICE VAT-refund evidence autopilot
- **One-liner**: turns event registration plus invoices into a ready-to-file application for Uzbekistan's new 50% MICE VAT refund.
- **Sub-track / who pays**: conference organizers, exhibitions. Payers: event organizers, PCOs/DMCs, licensed tour operators. The Tourism Committee benefits as reviewer (5 working days per application) and could sponsor it.
- **Problem and evidence**: the scheme needs a 100+ foreign-participant list with entry/exit data, a cost estimate, e-invoices, cash-register receipts and bank documents inside 3 months (rule details and links in section 2). That is a document-assembly job with eligibility rules (only VAT in production cost and deducted for CIT; 50% cap twice). Illustrative maths (mine): $300K of VAT-bearing net costs at 12% = $36K VAT, refund up to $18K. No source says organizers struggle yet; the scheme is months old.
- **48h demo (jury sees)**: (1) public registration page / Telegram bot in UZ/RU/EN; passport photo is read by a vision model; counter shows "foreign participants 112 / 100". (2) Drop 15 mixed files (invoice PDFs, receipt photos with Soliq links, bank slips); the LLM extracts supplier, VAT, date, flags non-eligible lines. (3) Calculator applies the min-of-two-caps rule. (4) One click exports an application pack: programme, cost estimate xlsx, foreign participants list with entry/exit columns, missing-items checklist. (5) A reviewer screen for the Committee flags duplicates and date mismatches.
- **Innovation vs existing**: nothing found couples attendee proof with tax-evidence assembly; event tools (Cvent, Swapcard) do not know the scheme; accounting and e-invoice tools (Didox, 1C) do not know the foreign-participant side.
- **Uzbekistan fit**: entirely local rule set, Soliq e-invoices and receipts, Telegram, Tourism Committee as reviewer.
- **Closest competitors**: local: Didox and accounting outsourcers (adjacent), registration tools like iticket.uz (not the same job); global: none. No direct competitor could mean no demand yet.
- **Data / API dependencies**: Soliq / Didox API -- official docs not found, demo uses uploads; entry/exit data -- no third-party source found, needs a column the organizer fills or state data later; Tourism Platform submission -- launch and API unverified; OneID/MyID -- no public docs.
- **Monetization**: success fee on the refund (e.g., 1-3%, my assumption) or per-event SaaS; B2G licence for the reviewer side.
- **Top risk**: the entry/exit proof sits in state systems, so the product covers only part of the pack; eligibility rules are described inconsistently across sources, so wrong-advice liability needs a rules-as-data design and a clear disclaimer.

### 2. Impact Ledger -- verified attendance and economic-impact numbers
- **One-liner**: badge-scan-based, audit-style counts (people, nationalities, days, halls) for every MICE event, readable by the Tourism Committee and sponsors.
- **Sub-track / who pays**: exhibitions plus government analytics. Payers: Tourism Committee / tourism-products project office (new ICCA member), exhibition organizers selling sponsorships, sponsors.
- **Problem and evidence**: the same fair's 2025 numbers differ by 3-4x across three official sources (section 2); the ICCA notice has no MICE figures; the VAT scheme needs foreign-participant counts; the unified platform is meant to get an AI and big-data layer before 2027 ([Tashkent Times](https://www.tashkenttimes.uz/national/16477-president-signs-measures-to-digitalize-tourism-sector-decree)).
- **48h demo**: QR badges for hackathon attendees scanned on a phone at the demo table; a live dashboard shows unique people, countries, dwell time, "countable foreign participants" and an exportable event record; a three-event comparison with a defined, documented counting method.
- **Innovation vs existing**: an organizer-independent counting standard that a regulator can read; Cvent/Swapcard analytics are private per event.
- **Uzbekistan fit**: 22 annual Iteca shows ([Iteca via TITF brochure](https://adr-docs.karlerss.com/7Z12VGPd6sjfJeSIHWVOffh0UdyqvpTB/TITF-2026%20Presentation%20Brochure.pdf)), ICCA bidding needs credible stats.
- **Closest competitors**: local: Event Tech (2017 QR registration, status unknown); global: Cvent, Swapcard, Eventbrite analytics (organizer-owned); third-party show audits exist (UFI-type; from background knowledge, not checked).
- **Data / API dependencies**: none external; hotel-night data would need hotel or E-mehmon access (no third-party API found).
- **Monetization**: B2G licence; per-event certificate fee; sponsor-grade reports.
- **Top risk**: a dashboard has little wow in 3 minutes; adoption needs an organizer to enforce scanning; may read as a feature of idea 1.

### 3. Delegate Entry Concierge -- visa / registration / invitation planner
- **One-liner**: upload a delegate list, get a per-person entry plan with deadlines and automated reminders.
- **Sub-track / who pays**: conference organizers. Payers: PCOs/DMCs, associations hosting events, hotels; the Committee for ICCA bids.
- **Problem and evidence**: entry rules differ by nationality (visa-free tiers, e-visa, business visa in 2-3 working days for 15 countries, invitation letters); official event sites publish static documents that age (US visa-free from 2026 vs the ICHO file); hotels carry E-mehmon registration liability that is being tightened (links in section 2). Demand is inferred, not from organizer complaints.
- **48h demo**: upload 30 mock delegates (CSV or passport photos); dashboard splits "visa-free up to 30 days / e-visa / business visa / needs MFA invitation" with dates; one-click drafts the invitation-letter request and a rooming list; Telegram reminders in RU/EN/UZ/ZH; flags passport validity issues.
- **Innovation vs existing**: rules as data from the official lists plus an LLM explainer, tied to an event's delegates in bulk; generic traveller-requirement checkers are per-person and not Uzbekistan-event aware.
- **Uzbekistan fit**: invitation letters, MFA procedure, E-mehmon, frequent regime changes.
- **Closest competitors**: local: visa-support pages of DMCs ([Advantour](https://www.advantour.com/us/uzbekistan/visa-support.htm)); global: requirement checkers such as Sherpa and IATA Timatic (from background knowledge, not checked), Cvent (no such feature found).
- **Data / API dependencies**: official visa-free list (docx / MFA site) -- curate; e-visa and invitation systems -- no third-party API found; E-mehmon -- none found.
- **Monetization**: per-delegate fee ($1-3, assumption) or per-event; DMC white label.
- **Top risk**: legal liability for wrong advice and passport PII handling; rules change.

### 4. Bleisure Extender -- convert delegates into extra-night travellers
- **One-liner**: scan a badge, get itineraries for the free days before or after the event, built around that delegate's own agenda, bookable in Telegram.
- **Sub-track / who pays**: conference organizers (overlaps track 2). Payers: DMCs and tour operators (commission), organizers (revenue share), Committee (conversion dashboard).
- **Problem and evidence**: officials reportedly worry delegates leave right after events (single promotional source, weak); the state is paying to bring in foreign operators and refunding VAT on foreign-delegate events (section 2); post-event tours exist only as manual agency packages ([Apricot Tours](https://www.apricottours.pk/?p=38838), commercial). IAC 2028 in Samarkand shows large-delegate ambitions.
- **48h demo**: badge QR to Telegram mini app; "you have 2 free days after Thursday 17:00"; three itineraries (Samarkand / Bukhara / Tashkent-extra) with a map, static train/flight times and prices; pay via a Click/Payme test link; the DMC sees a lead card; organizer sees "% delegates extended".
- **Innovation vs existing**: personalization from the event programme and delegate profile at the moment of registration; generic planners start from nothing.
- **Uzbekistan fit**: Silk Road circuit, Telegram, Click/Payme, state incentives to bring foreigners.
- **Closest competitors**: local: unified tourism platform (planned itinerary builder, launch unverified), DMCs; global: Viator, GetYourGuide, Booking (background, not checked).
- **Data / API dependencies**: railway tickets -- official portal only, no partner API found ([trvlogue guide](https://www.trvlogue.com/en/uzbekistan-train-booking-guide)); Click/Payme -- available; Telegram -- available.
- **Monetization**: commission on bookings (8-15%, assumption), organizer revenue share.
- **Top risk**: supply is faked in 48h; judges may read it as a track-2 idea.

### 5. HostedBuyer DealRoom -- AI matchmaking plus outcome tracking for B2B tourism fairs
- **One-liner**: Telegram-first matchmaking, meeting scheduling and "did a deal happen" tracking for TITF-style hosted-buyer programmes, UZ/RU/EN.
- **Sub-track / who pays**: SaaS for exhibitions. Payers: fair organizers (Iteca, Tourism Committee, Interforum), plus sellers for premium visibility; the Committee needs ROI on reimbursed foreign operators.
- **Problem and evidence**: TITF 2025 hosted buyers = 10 foreign + 30+ domestic firms, "50+ contracts", "thousands of negotiations" uncounted, no digital tools mentioned ([gov.uz](https://gov.uz/en/uzbektourism/news/view/106576)); TITF 2026 pages show no app ([titf.uz](https://titf.uz)); the state now partly funds foreign operators' trips to Uzbekistan through 2030 ([Kun.uz](https://kun.uz/en/news/2026/05/01/uzbekistan-to-subsidize-tour-operators-tourism-events-to-boost-inbound-travel)), which makes outcome proof valuable.
- **48h demo**: load public TITF exhibitor profiles and invented buyer profiles; a buyer speaks needs, gets top-5 matches with reasons, taps to request, accepts, gets a slot and a table QR; after the meeting two taps record the outcome; a live board shows meetings held, follow-ups, deals. Because TITF runs in the same venue, test with real visitors on Day 2 (assumption: the hackathon hall is in the same building).
- **Innovation vs existing**: outcome tracking tied to state reimbursement logic, Telegram and Uzbek/Russian, LLM reading product catalogues; incumbents are enterprise-priced and not localized.
- **Uzbekistan fit**: Telegram, hosted-buyer programme, Committee funding.
- **Closest competitors**: global: Swapcard, Brella, b2match, Converve, Grip (links in section 2); local: none found.
- **Data / API dependencies**: exhibitor lists are public; Telegram Bot API; no other dependency.
- **Monetization**: per-event SaaS (assumed $3-10K), per-meeting seller fee, B2G licence.
- **Top risk**: cold start -- match quality needs real profiles; the organizer has to adopt a new tool within days.

### 6. BoothLens -- AI lead capture for exhibitors
- **One-liner**: phone photo of a card or badge plus a voice note becomes a scored lead and a follow-up message in the buyer's language.
- **Sub-track / who pays**: SaaS for exhibitions. Payers: exhibitors (per-event pass) or organizers reselling lead retrieval.
- **Problem and evidence**: weak locally -- no source on how Uzbek exhibitors handle leads; Event Tech's 2017 team noted organizers lack visitor data ([Spot.uz](https://www.spot.uz/ru/2017/12/20/eventtech/)); a large addressable pool (2,981 exhibitors in one Iteca spring season, advertorial). Validate on the floor.
- **48h demo**: scan a jury member's card; dictate a note in Russian or Uzbek; the lead appears with product, intent, next step and a Telegram follow-up draft; export to a sheet.
- **Innovation vs existing**: Uzbek/Russian code-switched voice notes and multi-language follow-up; otherwise commodity.
- **Uzbekistan fit**: Telegram follow-up; local language.
- **Closest competitors**: global: Swapcard Exhibitor Lead Center ([comparison](https://toolradar.com/compare/brella-vs-swapcard)), card scanners such as CamCard (background); local: none found.
- **Data / API dependencies**: vision LLM; speech-to-text (Uzbek quality unproven, section 2) -- default to Russian/English plus best-effort Uzbek.
- **Monetization**: per-exhibitor pass ($15-30, assumption) or organizer revenue share.
- **Top risk**: commodity feature, weak local evidence, hard to show business value in 3 minutes.

### 7. Live Interpreter -- UZ/RU/EN live subtitles and translation
- **One-liner**: the speaker talks, attendees read or hear their language on their phone via QR; minutes and searchable Q&A afterwards.
- **Sub-track / who pays**: conference organizers. Payers: organizers, venues (CAEx) as an add-on service.
- **Problem and evidence**: weak -- one freelancer listing shows $100/hour for EN-UZ-RU simultaneous interpretation ([GloberLand](https://globerland.com/user/185192/cv)); no booth/equipment tariffs found. A funded competitor already lists Uzbek (Interprefy AI) and sits in the Cvent marketplace ([press](https://www.interprefy.com/resources/press/companynews/cvent-app-marketplace-adds-interprefy-to-strengthen-multilingual-event-accessibility)).
- **48h demo**: judges speak Uzbek, Russian and English; subtitles in three languages appear on phones in a few seconds; end with AI minutes and a Q&A search.
- **Innovation vs existing**: low versus Interprefy / KUDO / Wordly; only a local glossary and price edge.
- **Uzbekistan fit**: trilingual events are normal; local ASR vendors exist (Muxlisa, Aisha).
- **Closest competitors**: global: Interprefy AI, KUDO, Wordly (Uzbek unconfirmed for the last two); local: Muxlisa and Aisha are speech-to-text only.
- **Data / API dependencies**: streaming speech-to-text and translation APIs; Uzbek streaming support unverified; venue Wi-Fi (CAEx directory listing says none -- verify).
- **Monetization**: per-event or per-hour fee below human interpreters.
- **Top risk**: Uzbek accuracy and latency in a noisy hall; crowded category; not driven by any Uzbek policy.

### 8. Date & Capacity Radar -- national MICE calendar with collision and hotel-squeeze forecast
- **One-liner**: one calendar of Tashkent/Samarkand events with a demand-pressure index, plus a planner that answers "best weeks for 500 people".
- **Sub-track / who pays**: organizers and government. Payers: Tourism Committee, PCOs (subscription), hotel revenue managers.
- **Problem and evidence**: no official unified calendar found; listings sit in Advantour, Spot.uz, Neventum, gov.uz pages ([Advantour](https://www.advantour.com/rus/uzbekistan/exhibitions.htm), [Neventum](https://www.neventum.com/tradeshows/technology/uzbekistan)); overlapping events share CAEx (e.g., Build & Co and Beautyworld 19-21 Nov, then TITF 25-27 Nov, per [expomap](https://expomap.ru/places/caex-uzbekistan/)); a hotel squeeze for ICTWEEK was forecast, not measured (nomadlawyer, weak). No evidence of an actual double-booking incident.
- **48h demo**: heatmap of Nov 2026 - Dec 2027 built from ~60 curated events; natural-language planner returns ranked weeks with reasons (event overlaps, expected foreign delegates, hotel stock context); Telegram alert to a hotel; a Committee view of low-demand weeks to target for bids.
- **Innovation vs existing**: pressure index from attendance x hotel stock; existing calendars list events only.
- **Uzbekistan fit**: fragmented sources, fast hotel growth, seasonality goals.
- **Closest competitors**: local/regional: Expomap, Neventum, Advantour listings; global: hotel revenue systems (property-level, background).
- **Data / API dependencies**: scraping public listings (terms-of-use risk); no occupancy or rate data found.
- **Monetization**: B2G subscription; hotel alerts subscription.
- **Top risk**: thin data, shallow AI, low defensibility.

### 9. ICCA Bid Copilot -- RFP in, bid book out
- **One-liner**: drop an association's congress requirements; get a compliance matrix against Uzbekistan's venues, hotels and visa regime plus a draft bid deck with cited facts.
- **Sub-track / who pays**: destination-side conference services. Payers: Tourism Committee and its tourism-products project office (ICCA member), Silk Road Samarkand, local convention bureaus; per-bid licence.
- **Problem and evidence**: Uzbekistan joined ICCA on 1 Aug 2026 to "prepare more competitive bids" ([gov.uz](https://gov.uz/ru/uzbektourism/news/view/200780)); only 9 international meetings in 2023 by UIA count; facts for a bid are scattered across venue pages and editorial lists (section 2); IAC 2028 shows the ambition.
- **48h demo**: upload a public association RFP PDF; extracted requirements; matrix of ~12 venues and hotel clusters with gaps ("needs 2,500 rooms within 5 km -- gap 600"); visa map for the association's member countries; auto-drafted deck with sources.
- **Innovation vs existing**: bid books are hand-built; an LLM plus a curated Uzbek dataset shortens that; Cvent's tools are generic.
- **Uzbekistan fit**: new ICCA membership, Samarkand congress ambitions, visa liberalization.
- **Closest competitors**: global: Cvent Supplier Network (RFPs to ~340K venues; no Uzbekistan evidence), destination-marketing CRMs and ICCA's member database (background, not checked); local: none found.
- **Data / API dependencies**: hand-curated dataset (venues, halls, rooms, flights); no APIs; seat counts vary by source.
- **Monetization**: annual B2G licence; per-bid fee for private hosts; sponsored venue listings.
- **Top risk**: one buyer and a rare use (few bids per year); dataset curation in 48h may look shallow.

### 10. VenueRFP -- Telegram RFP and quote comparison
- **One-liner**: a voice or text request in Russian/Uzbek becomes a structured RFP sent to venues and hotels, with quotes compared side by side.
- **Sub-track / who pays**: conference organizers. Payers: venues and hotels (lead fee), PCOs (subscription).
- **Problem and evidence**: the Committee-backed list of 10 hotels with halls gives capacities but no prices, booking links or contacts, and advises to ask separately about layouts, AV and coffee breaks ([Afisha.uz](https://www.afisha.uz/ru/gorod/2026/11/15/business-meetings)); that implies manual sourcing, but no source says it hurts.
- **48h demo**: voice message to RFP; three simulated venue replies via a venue-side form; comparison table with all-in cost; proposal PDF.
- **Innovation vs existing**: low; the local supply network would be the moat.
- **Uzbekistan fit**: Telegram, Russian/Uzbek, local venue list.
- **Closest competitors**: global: Cvent Supplier Network (free basic, Pro $299); local: DMCs such as Sanat Travel Experts and Inter MICE Asia ([UzA](https://uza.uz/en/posts/uzbekistan-presented-the-countrys-potential-at-the-meet-global-mice-congress-in-moscow_801051)).
- **Data / API dependencies**: no price database; supply is mocked in a hackathon.
- **Monetization**: lead fee or commission, subscription.
- **Top risk**: chicken-and-egg supply side, weak differentiation, demo is staged.

### 11. TripDesk -- Telegram AI travel desk for Uzbek SMEs
- **One-liner**: an employee asks in Uzbek or Russian, policy is enforced, a manager approves with one tap, and trip order, per-diem and expense report are generated in local form.
- **Sub-track / who pays**: corporate travel. Payers: SMEs and accounting departments, TMCs (white label).
- **Problem and evidence**: a regional AI agent already exists in Telegram/Slack (beta, Kazakh and Russian; Uzbek and Uzbekistan coverage unconfirmed) ([Freedom BT](https://freedom-travel.kz/business/ai-agent)); TMCs are present (Triplicity 2024, BCD since 2001); foreign-trip expense rules reportedly changed in 2026 (secondary source).
- **48h demo**: Telegram chat in Uzbek ("Samarqandga ertaga 2 kunga"); options from mock inventory; approval button; generated order with configurable per-diem; expense report from receipt photos reading the Soliq link.
- **Innovation vs existing**: Uzbek-language and local documents; otherwise a me-too of Freedom BT / Navan flows.
- **Uzbekistan fit**: Telegram, local payments, local documentation.
- **Closest competitors**: local: Triplicity, BCD Travel, Travel Code, MyBooking.uz; regional: Freedom BT AI agent; global: Navan, Perk (Uzbekistan inventory unverified).
- **Data / API dependencies**: airline and hotel inventory -- Centrum NDC and Amadeus need commercial onboarding, no open hotel API found; so mocked.
- **Monetization**: per-employee SaaS or booking commission.
- **Top risk**: no real booking in the demo, crowded field, supply access outside hackathon reach.

---

## 4. My top 3 and why

1. **CashbackPilot (#1)** -- the only idea built on a rule that is months old, has a published document list and a named state reviewer; a vision/LLM demo is natural (passport photo, invoice extraction, refund maths) and the pitch has a number. Biggest weakness: entry/exit data is a state asset, so say plainly that the demo uses an organizer-filled column. Day-1 check: ask a DMC or Iteca staff member on the TITF floor whether anyone has filed yet, and what blocked them.
2. **HostedBuyer DealRoom (#5)** -- the one idea the team can test on real users in the same building during the event: TITF has a hosted-buyer programme with uncounted negotiations and no digital tools, plus new state money for inviting foreign operators. Incumbents are enterprise-priced and not Uzbek-localized. Weakness: cold start; mitigate by pre-loading the public exhibitor list.
3. **ICCA Bid Copilot (#9)** -- ties to this year's ICCA accession, gives the Tourism Committee a first-customer story, and the demo (RFP PDF to matrix to deck) is visibly AI. Weakness: single buyer and rare use; present it as the committee's "bid desk" and the data layer behind ideas 1-2.

Notes for the scorer:
- Ideas 1, 2 and 5 share one core (registration or badge scan plus an event database), so one team could ship one platform with a single flagship feature rather than three products.
- Lowest execution risk if the lead wants a safe demo: #8 (Date & Capacity Radar) or #6 (BoothLens), but both have weaker evidence and weaker Committee pull.
- Not recommended as flagships: #7 (Interprefy AI already lists Uzbek), #10 and #11 (mocked supply, crowded).

## 5. Not verified or weak (do not repeat as fact)
- "22-fold business visitors" headline: article blocked; H1 2025 figures are Afghan-dominated.
- ICTWEEK "leakage" and hotel-spike claims: one promotional article, forecast not measurement.
- Unified National Tourism Platform live status after 1 Jul 2026: no launch report found.
- MICE VAT refund: sources differ on eligible entity and filing channel; check the resolution text on lex.uz before building rules.
- Business-trip regulation dates: secondary, paywalled.
- CAEx missing Wi-Fi / business centre / app: one directory listing, possibly stale.
- Uzbek ASR accuracy: vendor-reported only; Interprefy AI Uzbek support from its own help page.
- Whether the hackathon hall and TITF share the building: from the task brief, not independently confirmed.
- Items marked "background, not checked" (Sherpa, Timatic, Viator, UFI audits, CamCard, hotel revenue systems) come from my own knowledge, not from this research.
