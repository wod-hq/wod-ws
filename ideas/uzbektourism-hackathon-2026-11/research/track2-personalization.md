# Track 2 (personalization and tour routes): research and ideas

Researched 2026-11-18 for the Uzbekistan Tourism Hackathon (25-27 Nov, CAEx Tashkent). Method: web search plus direct page reads. Every link below was either opened or appeared in search results; each claim is labelled `opened` (page read) or `snippet` (seen only in a search summary, not opened). Judging criteria are unpublished, and the hackathon page offers no data or API partners (opened: https://hackathon.uzbektourism.uz/).

---

## 1. Situation (what the evidence says)

### Numbers that frame the pitch
- 2025 inbound: 11.7M foreign tourists, +46.8% on 2024; 81.5% from neighbours (Kyrgyzstan 3.3M, Tajikistan 2.7M, Kazakhstan 2.7M, Russia 0.98M). `opened` https://kun.uz/en/news/2026/01/20/foreign-tourist-arrivals-to-uzbekistan-jump-by-nearly-47-percent-in-2025
- Most arrivals are not leisure: 5.17M of 7.5M arrivals (first 8 months of 2025) were visits to relatives; 1.15M classed as travel. `opened` https://euronews.com/travel/2026/09/15/beyond-the-silk-road-visitors-stay-longer-spend-more-and-venture-further-across-uzbekistan
- Jan-Aug 2026: 9.1M arrivals (+21.1%); spend per tourist $503; average stay ~8 days (May/June survey). Conflict: the Jan 2026 government dialogue cited 3-4 days. `opened` Euronews above; https://kun.uz/en/news/2026/01/19/government-to-review-high-tourism-costs-and-airline-pricing
- Fast-growing long-haul markets in 2026: China x2.3, Malaysia x2, Japan x1.5, Germany +25% (8 months). `opened` Euronews 2026-09-15.
- Supply: 7,440 registered accommodation facilities, 202,000+ guest capacity; 705 new facilities (22,296 beds) opened Jan-Jul 2026. `opened` Euronews 2026-09-15.
- Domestic: 137.7M domestic trips in 2025, 53.7% visiting friends/relatives. `snippet` stat.uz release (page returned 403; summary via search).
- Targets: 20M international visitors a year by 2030, tourism 7% of GDP. `opened` https://euronews.com/2026/10/20/uzbekistan-expands-transport-links-and-eases-travel-rules-to-turn-its-tourism-boom-into-ec

### Government priorities the jury will recognise
- Spread tourists beyond Samarkand/Bukhara/Khiva into regions with longer itineraries; officials name long distances (Tashkent to Karakalpakstan) and transport lagging growth as problems. `opened` https://www.euronews.com/2026/07/04/a-silk-road-destination-wants-tourists-to-stay-longer
- Regions with rising interest, no figures given: Fergana Valley, Kashkadarya, Surkhandarya, Muynak, Nukus. `opened` Euronews 2026-09-15.
- Open Tourism Season (every June-August, decree June 2026): $100 per foreign tourist to airlines on new routes; $5,000 per 1,000 foreign tourists from target countries to resident tour operators; 50% VAT cashback to operators and hospitality; 50 influencers on funded trips. `opened` https://kun.uz/en/news/2026/06/12/uzbekistan-rolls-out-major-tourism-drive-with-subsidies-tax-refunds-and-influencer-campaigns-8aed09
- Draft "siesta" pilot for tourist sites in Tashkent, Samarkand, Bukhara, Khiva, 1 June-31 Aug: open 07:00-13:00 and 17:00-23:00, "Night Museum" evening programmes (article dated 20 July, year not shown; decision status unknown). `opened` https://anhor.uz/news/v-uzbekistane-hotyat-vvesti-siestu-dlya-turisticheskih-obektov-iz-za-letney-zhary/
- Domestic programme "Travel Around Uzbekistan": 24M trips planned for 2026; 4,000 new hotels/guesthouses/hostels by 2030 (1,560 in 2026); tourist villages/streets 100 (2026) to 175 (2030). `snippet` (search summary of Tourism Committee items; not opened).
- Committee asked for festival dates to be finalised "by end of January" and wants regional events in a "unified events calendar". `opened` kun.uz 2026-01-19 above; https://gov.uz/en/uzbektourism/news/view/77824
- 2027 is the UN International Year of Sustainable and Resilient Tourism; opening is scheduled at TITF on 27 Nov 2026. `snippet` (TITF search results).

### The state is building the generic planner itself
- A decree (reported 21 Nov 2025) sets a Unified National Tourism Platform and app for 1 July 2026: eSIM, automatic temporary registration from border data, trip planning, transport and ticket purchase, a Single Ticket for museums. An AI/big-data system for "personalized routes and offers" is due "before 2027". Open API for startups: not mentioned. `opened` https://www.tashkenttimes.uz/national/16477-president-signs-measures-to-digitalize-tourism-sector-decree
- Operator is UZINFOCOM; the platform page lists registration, accommodation booking, visa, statistics, tourist-fee control. `opened` https://uzinfocom.uz/projects/single-national-tourism-platform-en-11
- Launch status unconfirmed: the latest item found is an 8 July 2026 MoU with Mobiuz for an eSIM via the platform, with no date. `opened` https://gov.uz/en/uzbektourism/news/view/190025
- Implication: a generic "AI itinerary planner" runs into the government's own roadmap. Ideas that feed the platform, or cover what it does not (events, capacity, remote logistics, supply onboarding, heat), are safer. Ask the organisers on Day 1 whether the platform is live and whether it has an API.

### How tourists plan and move (pain points with evidence)
- Rail is the binding constraint. Afrosiyob tickets for Bukhara-Tashkent sold out in about 5 minutes (4 Mar 2025 post); Navruz dates 23, 24, 27 Mar 2026 sold out despite two weeks of monitoring; the booking form rejected non-Uzbek phone numbers; Russian cards not accepted. `opened` https://eurasia.travel/forum/transport-uzbekistan/buying-tickets-for-uzbekistan-railways/
- Booking window is reported as 45 or 60 days depending on source. `snippet` https://www.trvlogue.com/en/uzbekistan-train-booking-guide (page returned 429; summary via search).
- Payments: foreign Visa/Mastercard acceptance is limited; Alipay+ went live on HUMO rails on 28 Aug 2026 with merchants able to accept without extra setup. `opened` https://www.trend.az/casia/uzbekistan/4218621.html. Cash VAT refund for foreigners from 1 Feb 2026. `opened` https://bes.media/news/uzbekistan-zapuskaet-cash-taxfree-dlya-turistov-s-1-fevralya2026-f2888a/
- Prices: entrance fees for 12-14 sites cost $130-150, hotels $150-200 a night (Deputy PM and Chamber of Commerce quotes). `opened` kun.uz 2026-01-19.
- Telegram is how locals coordinate transport and news: Fergana shared taxis are coordinated through Telegram groups. `snippet` https://eurasia.travel/uzbekistan/fergana-valley/transport/ (search summary; page not opened). Telegram reach ~76% of the internet audience, ~25M monthly users. `snippet` https://uzdaily.ru/en/telegram-76-reach-youtube-no-1-e-commerce-on-the-rise-inside-uzbekistans-digital-landscape/
- Maps: Google Maps ~65%, Yandex ~34% of site-level map usage (aggregator, method unknown). Yandex digitised detailed roads in Tashkent, Andijan, Namangan only (sponsored content). `snippet` https://www.wmtips.com/technologies/maps/country/uz/; `opened` https://www.spot.uz/ru/2026/09/23/yandex-maps/

### Regions: where supply is thin
- Tour counts on one aggregator (eurasia.travel, not an OTA): Samarkand 48, Bukhara 44, Tashkent 35, Khiva 25, Nukus 12, Termez 10, Nurata 10, Karakalpakstan 5, Fergana 5, Namangan/Andijan/Urgench/Jizzakh/Navoi 0. `opened` https://eurasia.travel/uzbekistan/destinations/
- Karakalpakstan: 405,800 foreign tourists in 2025 (about 3.5% of 11.7M; definitions may differ), 107 accommodation options, 78 tour operators. `opened` https://karakalpakstan.travel/media-and-resources/media-and-resources-59/
- Moynaq: rough road, 4x4 needed, no phone signal on desert trails, lodging mainly at Aral Plaza and BesQala yurt camp. `opened` https://kalpak-travel.com/blog/aral-sea/
- Surkhandarya: 53 hotels, 2,500 beds in 2023, half in Termez; 150+ heritage sites; Boysun-Denau 111 km highway under ADB-backed upgrade. `snippet` search summary of gov.uz/kun.uz items.
- Utour founders state travellers struggle to find guides and routes outside big cities. `opened` http://www.it-park.uz/en/itpark/news/startup-story-the-project-created-for-travel-enthusiasts
- Nuratau community homestays (since 2008) are sold mostly through operators on Expedia, Pelago, TourRadar. `snippet` search results.

### Event tourism
- Festival crowds exceed lodging: Khanabad "Melodies of the World" (Andijan region, 15-17 Aug 2025) drew 600,000+ guests, rural hotels and guesthouses fully booked. `opened` https://gov.uz/en/uzbektourism/news/view/78890
- Khiva Melon Festival 2025: 1M+ guests, ~300,000 foreign, up from 500,000+ in 2024. `opened` https://gov.uz/ru/uzbektourism/news/view/77067
- J.Lo concert, Tashkent (Aug 2025): 67% of tickets to foreigners, 15,330 arrivals, Tashkent hotels +25.7% guests. `opened` https://gov.uz/en/uzbektourism/news/view/76670
- 2026 calendar has many events outside the big three: Boysun Bahori (Surkhandarya, 1-7 May), Namangan flower festival (24 May-12 Jul), 99 Fish Dishes of the Aral (Karakalpakstan, 23-24 Apr), Echo of the Desert (Ellikkala, 25-26 Sep), YONAR (Barsakelmes, 17-19 Sep), Kupkari and Plov festival dates "to be announced". Advantour says schedules change without notice. `opened` https://www.advantour.com/rus/uzbekistan/festivals.htm
- Boysun Bahori 2026: 100+ folklore groups from 40+ countries; organisers are the Committee and the Surkhandarya administration; page gives no accommodation or transport info. `opened` https://gov.uz/en/uzbektourism/news/view/155666
- uzbekistan.travel has an "Events & Festivals" section, 14 languages, no booking tool, no app, no AI. `opened` https://uzbekistan.travel/en/
- Stihia (Moynaq, 29-31 May 2025): tent city, "thousands of guests". `opened` https://www.advantour.com/us/uzbekistan/festivals/stihia.htm

### Accommodation
- Committee monitoring of Booking.com, Ostrovok, MyBooking.uz (data to 15 Jan 2024): 458 violations: 175 unfounded star ratings, 234 operating without certificate or register listing, 49 wrong type/name/address; 232 fixed. `opened` https://www.uzdaily.uz/en/certification-center-for-tourist-services-identifies-cases-of-false-information-on-online-booking-platforms
- Aug 2025: an unregistered Tashkent guesthouse was found after a tourist complaint by cross-checking those platforms against the Unified Registry of family guesthouses and hostels. `opened` https://www.spot.uz/ru/2025/08/19/guesthouse/
- Airbnb and Uzbek officials discussed more listings and recruiting local hosts on 3 Oct 2026; no numbers. `opened` https://dunyo.info/en/turizm/uzbekistan-obsuzhdaet-perspektivnye-napravleniya-sotrudnichestva-s
- Registration rules for foreigners: hotels register guests in E-Mehmon; private hosts use it too; deadline reported as 3 days vs 72 hours on different sources; the new platform is to register foreigners automatically from border data. `snippet` search results; decree `opened` above.

### Heat
- Tourism Committee: domestic travel interest stays strong even at +45 C; it lists mountain, lake and pool destinations (Charvak, Zaamin, Aydarkul, Tudakul, Fergana pools). `opened` https://gov.uz/en/uzbektourism/news/view/199602
- Samarkand July daytime forecast +34..+41 C (Russian travel blog). `snippet` https://travelto.ru/blog/kakoj-bydet-iyul-2026-uzbekistan/

### Conflicts and unverified items
- Average stay: ~8 days (Euronews survey) vs 3-4 days (cited in the Jan 2026 government dialogue).
- Rail booking window 45 vs 60 days; registration deadline 3 days vs 72 hours.
- Platform launch status after 1 July 2026: unconfirmed.
- Siesta pilot adoption: unconfirmed.
- Not reachable: stat.uz (403), Reddit (blocked), trvlogue (429), daryo platform page (403).

---

## 2. Ideas

Legend: BOLD = non-obvious. Feasibility ratings are my estimate for a team led by one strong full-stack dev with AI agents; the parent should rescore.

### Idea 1. Festival Overflow (BOLD)
- One-liner: for each festival, compares forecast guests with registered beds within 90 minutes and dispatches tourists to overflow guesthouses with shuttle slots.
- Sub-track: event tourism + accommodation + digital services for regions.
- Who pays: regional administrations and the Tourism Committee as event organisers (they co-organise Boysun Bahori); guesthouses pay 8-12% commission on dispatched bookings.
- Problem and evidence: festivals outrun lodging. Khanabad hosted 600,000+ guests with rural lodging fully booked (https://gov.uz/en/uzbektourism/news/view/78890); Khiva 1M+ guests (https://gov.uz/ru/uzbektourism/news/view/77067); Surkhandarya had 53 hotels / 2,500 beds in 2023 (`snippet`); Moynaq's Stihia relies on a tent city (https://www.advantour.com/us/uzbekistan/festivals/stihia.htm). The Committee's own Boysun Bahori page lists no lodging or transport info (https://gov.uz/en/uzbektourism/news/view/155666).
- 48h demo: pick a festival (e.g. Boysun Bahori); map shows venue and bed capacity by radius ring; a guests-expected slider turns rings red where beds run out; "Dispatch" assigns 200 simulated travellers to guesthouses plus shuttle slots; each traveller gets a Telegram itinerary, each host a booking notification; an organiser console shows the balance. Bed data is seeded for one event, said so on stage.
- Innovation vs existing: uzbekistan.travel lists events with no booking (https://uzbekistan.travel/en/); Iticket sells tickets, not lodging; Booking and Airbnb have no event-capacity logic. No event-capacity tool for Uzbekistan found.
- Uzbekistan fit: festival-led tourism strategy; village and guesthouse build-out; 1,560 new facilities targeted in 2026 (`snippet`).
- Competitors: local: uzbekistan.travel, Advantour calendar (https://www.advantour.com/rus/uzbekistan/festivals.htm), Iticket (listed in https://weproject.media/en/articles/detail/16-applications-and-services-that-will-simplify-life-and-travel-across-uzbekistan/?amp=y); global: Eventbrite/Booking (generic, not capacity-orchestrating).
- Data and availability: festival dates (public, available); bed counts (registry exists, no API found; seed it, or have hosts self-declare beds through a Telegram bot); transport slots (manual); crowd forecast (past figures above, simple model).
- Monetisation: per-event or per-region licence from administrations; commission on dispatched stays.
- Top risk: capacity and forecast data are not open, so the demo rests on seeded data; B2G sales cycles; the national platform could add an events module.
- Feasibility: high (map, form, bot, admin table). Boldness: high.

### Idea 2. Event Radar
- One-liner: an LLM pipeline reads gov.uz pages, regional sites and public Telegram channels in Uzbek, Russian and English, and turns scattered announcements into a live map and calendar with a "plan a trip around this" button.
- Sub-track: event tourism.
- Who pays: the Tourism Committee and regional departments (the Committee itself wants events in a "unified events calendar"); tour operators for alerts.
- Problem and evidence: dates are fixed late (festival dates finalised "by end of January", https://kun.uz/en/news/2026/01/19/government-to-review-high-tourism-costs-and-airline-pricing); Kupkari and Plov Festival dates "to be announced"; Advantour disclaims changes; the Committee's contest asked for events to be added to a unified calendar (https://gov.uz/en/uzbektourism/news/view/77824); uzbekistan.travel offers an events feed without a calendar view.
- 48h demo: ingest 20+ real public pages live; show extracted events with date, place, confidence and source link; paste a new URL and watch events appear in seconds; a traveller asks "I am in Bukhara 12-15 Aug, what is within 3 hours?" and gets an answer with map pins and an .ics download.
- Innovation vs existing: automated extraction with date-change detection, against manual curation.
- Uzbekistan fit: many events come from regional announcements in three languages.
- Competitors: uzbekistan.travel events section, Advantour calendar, Iticket.
- Data and availability: gov.uz and regional sites (public); Telegram public channel preview pages (usable; terms not checked).
- Monetisation: B2G subscription; operator alerts.
- Top risk: thin moat ("just a calendar"); freshness; the Committee may already be building the unified calendar. Best used as the front end of Idea 1.
- Feasibility: high. Boldness: low-medium.

### Idea 3. Region Route-in-a-Box
- One-liner: a white-label route generator a region owns, grounded in its own sites, guesthouses and guides, that builds circuits from Bukhara, Samarkand or Tashkent and flags logistics gaps honestly.
- Sub-track: digital services for regions.
- Who pays: regional tourism departments (a licence per region); tour operators for the API.
- Problem and evidence: the government wants tourists beyond the big three but names distance and transport as obstacles (https://www.euronews.com/2026/07/04/a-silk-road-destination-wants-tourists-to-stay-longer); aggregator listings show 5 tours for Karakalpakstan and Fergana vs 48 for Samarkand (https://eurasia.travel/uzbekistan/destinations/); Utour's founders cite the same gap (http://www.it-park.uz/en/itpark/news/startup-story-the-project-created-for-travel-enthusiasts); Surkhandarya is drafting a 2026 regional tourism programme (`snippet`).
- 48h demo: choose region, origin, days, interests; three circuits appear on a map with drive times; each night is constrained to real beds; gap flags such as "no lodging in Moynaq, overnight Nukus"; a rail-aware step shows the ticket-release date and a bus or shared-taxi fallback; an admin view lets the region edit sites and see the routes change.
- Innovation vs existing: region-owned ground truth plus logistics honesty; generic planners show template gaps for Uzbekistan (https://layla.ai/itinerary/9-day-uzbekistan-adventure/018fe888-8f3b-73a7-a872-b9aee848e32b).
- Uzbekistan fit: matches the Committee's dispersal goal and the "digital services for regions" focus area.
- Competitors: local: uzbekistan.travel static routes (https://uzbekistan.travel/en/), Utour, the national platform's planned planner; global: Wanderlog, Mindtrip, Layla, Rome2rio.
- Data and availability: sites from OSM and Tourism Committee pages; beds partly from the registry (no API); drive times from OSRM or a similar router (free, not tested here); rail has no public API.
- Monetisation: annual per-region licence; operator API.
- Top risk: reads as "another AI planner", and the national platform's AI planner overlaps; the answer is that the region owns and corrects the data and the tool feeds the platform.
- Feasibility: medium-high. Boldness: low-medium (safest first-customer story).

### Idea 4. Seat-Pool (BOLD)
- One-liner: demand pooling for remote routes; travellers register interest in Moynaq, Nuratau, Boysun for a date, the price drops as seats fill, and a licensed driver or guide confirms in Telegram.
- Sub-track: digital services for regions + personalization of routes.
- Who pays: 10-15% commission from drivers and operators; a regional "seat guarantee" fund as the B2G angle.
- Problem and evidence: Moynaq needs a 4x4, has no signal on trails and thin lodging (https://kalpak-travel.com/blog/aral-sea/); Fergana transport is arranged through Telegram groups (`snippet` https://eurasia.travel/uzbekistan/fergana-valley/transport/); remote-route tours are scarce (https://eurasia.travel/uzbekistan/destinations/); officials cite distance and transport as the limit (Euronews 2026-07-04).
- 48h demo: judges scan a QR and join "Moynaq, Sat 09:00, 4 of 6 seats, price falls from 280k to 190k UZS at 6" (prices illustrative); the counter updates live on a projector; the driver confirms in a Telegram bot; a payment test mode is shown only if a payment provider's sandbox is set up.
- Innovation vs existing: demand-first. GetYourGuide-style platforms need supply built first; this builds the group before the trip, which suits thin routes.
- Uzbekistan fit: Telegram-native, dispersal goal, few operators outside big cities.
- Competitors: local: Telegram taxi groups, regional operators (78 in Karakalpakstan), Utour; global: GetYourGuide, Viator, Klook (listings mainly Tashkent day trips per search; not verified live).
- Data and availability: no external data needed; needs real drivers (phone-call a few before the demo).
- Monetisation: commission; sponsored seats from regions.
- Top risk: marketplace liquidity and driver licensing and insurance; judges may see it as "ride sharing".
- Feasibility: high. Boldness: high.

### Idea 5. Cool Routes: heat- and siesta-aware season planner (BOLD)
- One-liner: builds hour-by-hour itineraries around heat, the proposed 13:00-17:00 siesta and night-museum slots, and swaps stops to cooler mountain or lake regions.
- Sub-track: personalization + digital services for regions.
- Who pays: the Tourism Committee for the June-August Open Tourism Season; tour operators and hotels (evening and mountain upsell).
- Problem and evidence: the Committee drafted a summer siesta pilot (https://anhor.uz/news/v-uzbekistane-hotyat-vvesti-siestu-dlya-turisticheskih-obektov-iz-za-letney-zhary/); the state subsidises operators in June-August (https://kun.uz/en/news/2026/06/12/uzbekistan-rolls-out-major-tourism-drive-with-subsidies-tax-refunds-and-influencer-campaigns-8aed09); it also promotes cool alternatives while domestic interest holds at +45 C (https://gov.uz/en/uzbektourism/news/view/199602); Samarkand July highs +34..+41 C (`snippet`).
- 48h demo: enter July dates, interests, children; a day view shows a heat band chart, outdoor stops at dawn and dusk, indoor stops at midday, a Night Museum slot; a "cool it down" toggle swaps Samarkand for Zaamin or Nuratau and shows the temperature gap from live forecasts.
- Innovation vs existing: Wanderlog and Google show weather but do not re-plan around it; no climate-aware planner for Uzbekistan found.
- Uzbekistan fit: the Committee's siesta draft and summer campaign make this timely; also feeds regional dispersal.
- Competitors: local: none found; global: Wanderlog, Mindtrip, Google Travel (weather display only).
- Data and availability: Open-Meteo free for non-commercial use, 10,000 calls a day, no key (https://open-meteo.com/en/pricing, opened); opening hours manual; the siesta rule is a draft.
- Monetisation: campaign licence; affiliate on tours and hotels.
- Top risk: seasonal (demo with July dates), and it may look like a feature if the siesta rule is dropped; frame it as the personalization layer of Open Tourism Season.
- Feasibility: high. Boldness: medium-high.

### Idea 6. Listing in 5 Minutes
- One-liner: a Telegram bot turns 8 photos and a voice note in Uzbek into a complete multilingual guesthouse listing, ready for any platform.
- Sub-track: accommodation solutions.
- Who pays: regional tourism departments onboarding new hosts; later OTAs and the national platform as supply feed; hosts pay a small subscription.
- Problem and evidence: 705 new facilities and 22,296 beds opened Jan-Jul 2026 (Euronews 2026-09-15); 1,560 new facilities targeted in 2026 (`snippet`); Booking's commission cited as 15% plus VAT (2021, `snippet` https://www.spot.uz/ru/2021/03/03/tourism/); Airbnb and officials discuss recruiting local hosts (https://dunyo.info/en/turizm/uzbekistan-obsuzhdaet-perspektivnye-napravleniya-sotrudnichestva-s).
- 48h demo: send photos and a voice note to the bot; in about a minute a public page appears with room types, amenities detected by vision, descriptions in English, Russian, Chinese, house rules, price suggestion, a QR sticker and a JSON export.
- Innovation vs existing: voice-first Uzbek onboarding for non-digital hosts; vision-extracted amenities.
- Uzbekistan fit: Telegram reach; a flood of new small hosts with no reviews.
- Competitors: local: Maskanlar.uz (proposed facility database, https://gov.uz/en/uzbektourism/news/view/167155), MyBooking.uz, UzTrip; global: Booking extranet, Airbnb listing tools.
- Data and availability: Muxlisa STT API (vendor claim WER 11.39% telephony, 13.42% open domain; https://uzinfocom.uz/en/news/522, opened) or Whisper-based Uzbek models; vision and LLM APIs.
- Monetisation: B2G onboarding fee; host subscription.
- Top risk: commodity (Airbnb and Booking ship AI listing tools); listings get no traffic without a distribution partner.
- Feasibility: high. Boldness: low-medium.

### Idea 7. Listing Truth Engine (BOLD)
- One-liner: continuous check of OTA listings against the official guesthouse and hotel registry, with a "registry-verified" badge for tourists and an inspector dashboard.
- Sub-track: accommodation solutions.
- Who pays: the Certification Center for Tourist Services and the Tourism Committee (they run this check by hand today); OTAs for the badge feed.
- Problem and evidence: 458 violations found on three OTAs: 175 unfounded stars, 234 no certificate or register listing, 49 wrong data; 226 still open at report time (https://www.uzdaily.uz/en/certification-center-for-tourist-services-identifies-cases-of-false-information-on-online-booking-platforms); 2025 case of an unregistered guesthouse found after a complaint (https://www.spot.uz/ru/2025/08/19/guesthouse/).
- 48h demo: paste an OTA listing or pick a sample; the verdict shows registry match, star claim vs registry category, certificate status, with fuzzy-matched name and address; a regional heat map of violations; export an evidence PDF for inspectors.
- Innovation vs existing: continuous, automated regtech replaces manual monitoring; a trust layer the national platform's "registered only" promise needs.
- Uzbekistan fit: the Committee runs the registry and publishes its own violation counts.
- Competitors: local: manual monitoring by the Certification Center; global: none targeting this regulatory set-up found.
- Data and availability: the registry exists in law but no API or open dataset found; OTA public pages (scraping terms not checked); seed with a sample.
- Monetisation: B2G subscription; verified-badge licensing.
- Top risk: no registry access, scraping terms, and political sensitivity of naming violators; not tourist-facing, so it may score lower on "personalization".
- Feasibility: medium. Boldness: high.

### Idea 8. Guesthouse Concierge in Telegram
- One-liner: an AI receptionist that answers foreign guests in their language, replies in Uzbek voice notes, and prepares the registration pack from a passport photo.
- Sub-track: accommodation solutions.
- Who pays: guesthouses, SaaS of about $5-15 a month, sold through regional tourism departments.
- Problem and evidence: hosts register foreigners in E-Mehmon and pay the tourist fee (`snippet`); Telegram dominates local messaging (https://uzdaily.ru/en/telegram-76-reach-youtube-no-1-e-commerce-on-the-rise-inside-uzbekistans-digital-landscape/, `snippet`); 2,365 family guesthouses opened in Jan-Sep 2021 (`snippet`).
- 48h demo: a guest writes in English or Chinese; the host answers by Uzbek voice note and the guest reads a translation; FAQs answered from the host's profile; a passport photo fills a registration form; a simple availability calendar.
- Innovation vs existing: voice-first host workflow in Uzbek; registration prefill.
- Uzbekistan fit: strong, but the national platform is to auto-register foreigners (decree), which erodes the registration value by 2027 and leaves the language and availability value.
- Competitors: local: hotel PMS vendors (not reviewed); global: Booking and Airbnb messaging, Google Translate.
- Data and availability: Uzbek STT via Muxlisa or Whisper; E-Mehmon has no public API found.
- Monetisation: SaaS per property.
- Top risk: handling passport images is sensitive personal data; no E-Mehmon integration, so only a prefilled pack is possible.
- Feasibility: medium-high. Boldness: low-medium.

### Idea 9. Market Persona Packs
- One-liner: itineraries and service checklists tuned to the fastest-growing source markets (China, Malaysia, Japan, Germany) including payment, language and food.
- Sub-track: personalization.
- Who pays: tour operators (the state pays $5,000 per 1,000 tourists from target countries); the Committee for market campaigns.
- Problem and evidence: China x2.3, Malaysia x2, Japan x1.5 in 2026 (Euronews 2026-09-15); Alipay+ live on HUMO since 28 Aug 2026 (https://www.trend.az/casia/uzbekistan/4218621.html); cash VAT refund since 1 Feb 2026 (https://bes.media/news/uzbekistan-zapuskaet-cash-taxfree-dlya-turistov-s-1-fevralya2026-f2888a/); operator subsidy (https://kun.uz/en/news/2026/06/12/uzbekistan-rolls-out-major-tourism-drive-with-subsidies-tax-refunds-and-influencer-campaigns-8aed09).
- 48h demo: choose "Chinese family, 7 days, WeChat"; the plan appears in Chinese with Alipay+ acceptance flags on places (seeded sample), tax-free shopping notes, Chinese-friendly food; switch to "Malaysian Muslim travellers" to get prayer and halal stops.
- Innovation vs existing: market-specific knowledge as a product; none found for Uzbekistan.
- Uzbekistan fit: subsidies reward operators for exactly these markets.
- Competitors: local: operators with Chinese-speaking guides; global: Trip.com (Committee promotes it, https://euronews.com/2026/10/20/uzbekistan-expands-transport-links-and-eases-travel-rules-to-turn-its-tourism-boom-into-ec), Klook, Xiaohongshu.
- Data and availability: Alipay+ merchant list not public (seed it); halal and prayer data from OSM and manual curation.
- Monetisation: operator SaaS; campaign fees.
- Top risk: depends on curated per-market knowledge; a broad scope for 48 hours.
- Feasibility: medium. Boldness: low.

### Idea 10. Heritage Voice for the long tail
- One-liner: scan a QR at an under-visited site and hear a short, sourced narration in your language, working offline.
- Sub-track: digital services for regions (digital infrastructure of tourist sites touches track 3).
- Who pays: regional administrations and the Ministry-level content owners; sponsors.
- Problem and evidence: the decree plans a "Digital Guide" with audio assistants but gives no date (https://www.tashkenttimes.uz/national/16477-president-signs-measures-to-digitalize-tourism-sector-decree); Surkhandarya has 150+ heritage sites (`snippet`); a visitor reported missing museum information (Euronews 2026-10-20); the country has about 1,000 guides against a target of 5,000 (`snippet`, undated).
- 48h demo: scan a printed QR (or select a site on a map); 90-second narration plays in the chosen language, each fact shows its source; works in airplane mode; an editor tool lets a region add a site.
- Innovation vs existing: retrieval from vetted sources with citations, offline first; targets sites with no guide at all.
- Uzbekistan fit: no phone signal on desert trails (https://kalpak-travel.com/blog/aral-sea/).
- Competitors: local: the planned state Digital Guide; global: izi.travel, VoiceMap, Google (not reviewed in this session).
- Data and availability: content must come from Committee or heritage-authority texts; Uzbek TTS unconfirmed (Muxlisa page opened mentions STT only).
- Monetisation: per-site licence; sponsor.
- Top risk: factual errors in cultural content; content licensing.
- Feasibility: medium. Boldness: medium.

### Idea 11. Hafta: domestic weekend Mini App with cashback maths
- One-liner: a Telegram Mini App that plans a weekend from your city and shows how much cashback the trip earns.
- Sub-track: personalization (domestic).
- Who pays: the Tourism Committee's domestic programme; regional tourist villages.
- Problem and evidence: 24M domestic trips planned in 2026; cashback of 15-50% reported through the Soliq app (`snippet` Oct 2025 notice; 2022 origin https://jch.kun.uz/en/news/2022/04/27/tourist-cashback-introduced-for-citizens-of-uzbekistan-from-september-1); tourist villages growing from 100 to 175 by 2030 (`snippet`); more than half of domestic trips are family visits (`snippet`).
- 48h demo: pick city, budget, kids; the app proposes three weekend options with registered guesthouses and shows the expected cashback; share with friends via Telegram.
- Innovation vs existing: ties routing to cashback eligibility; Telegram-native.
- Uzbekistan fit: strong.
- Competitors: local: Soliq cashback app (claims only), UzTrip, regional guides; global: none for Uzbek domestic.
- Data and availability: cashback rules unclear; no data feed on eligible venues.
- Monetisation: B2G; regional promotion.
- Top risk: low novelty; most domestic trips are family visits; the jury may weight foreign-tourist impact more.
- Feasibility: high. Boldness: low.

---

## 3. Side-by-side (my estimates)

| # | Idea | Boldness | 48h feasibility | First-customer story | Data risk |
|---|---|---|---|---|---|
| 1 | Festival Overflow | High | High | Regional administration (strong) | Medium: seeded beds |
| 2 | Event Radar | Low-med | High | Committee (calendar) | Low |
| 3 | Region Route-in-a-Box | Low-med | Med-high | Regional department (strong) | Medium |
| 4 | Seat-Pool | High | High | Operators and region (medium) | Low |
| 5 | Cool Routes | Med-high | High | Committee campaign (medium) | Low |
| 6 | Listing in 5 Minutes | Low-med | High | Regional onboarding (medium) | Low |
| 7 | Listing Truth Engine | High | Medium | Certification Center (strong) | High: registry access |
| 8 | Guesthouse Concierge | Low-med | Med-high | Regional (medium) | Medium: PII |
| 9 | Market Persona Packs | Low | Medium | Operators (medium) | Medium |
| 10 | Heritage Voice | Medium | Medium | Regions (medium) | High: content |
| 11 | Hafta | Low | High | Committee domestic programme | Medium |

Bold ideas (at least 3): 1, 4, 5, 7.

---

## 4. My top 3

1. **Festival Overflow (with Event Radar as its input).** Event tourism is the first named focus area; the Committee and regions run the festivals and already hold the problem (hotels full at Khanabad, thin beds in Surkhandarya, no lodging info on the Boysun Bahori page). It hits three focus areas at once, has a visible map demo, and the regional administration is a natural first customer. Main weakness: seeded bed data; say so openly.
2. **Cool Routes.** It rests on fresh official signals (siesta draft, Open Tourism Season subsidies, the Committee's own "cool destinations" note) that no competitor has used, runs on a free weather API, and is demo-ready in a day. Main weakness: seasonal and feature-sized; position it as the personalization layer of the summer campaign and as a way to move tourists into mountain regions.
3. **Seat-Pool.** The boldest idea whose demo the judges can join from their phones. It addresses the Committee's dispersal goal through the one thing a planner cannot fix, which is getting a group to a remote place. Main weakness: liquidity and licensing; line up two or three real drivers before the pitch.

Fallbacks: Region Route-in-a-Box if the team wants the clearest B2G pitch and accepts the "another planner" objection; Listing Truth Engine if a mentor can get registry access, since its evidence (458 violations) is the strongest official data point found.

Modules combine: Seat-Pool and Cool Routes can both sit inside Region Route-in-a-Box as features, and Event Radar feeds Festival Overflow.

## 5. Questions for Day 1 (cheap checks)

- Is the Unified National Tourism Platform live, and does it expose an API or events data? (affects ideas 2, 3, 5, 6, 8)
- Can the organisers or a mentor share the guesthouse registry or even a sample of 50 rows? (ideas 1, 7)
- Do regional tourism departments have stands at TITF in the same venue to give bed and event data? (not confirmed; TITF is 25-27 Nov at CAEx per https://iteca.uz/en/news/iteca-exhibitions-to-organise-titf-2026, `snippet`)
- Which jury members come from the Committee and what do they score? (criteria unpublished)

## 6. Data and API availability (Uzbekistan)

| Source | Status | Notes |
|---|---|---|
| Open-Meteo | Available | Free for non-commercial use, 10,000 calls a day; commercial plan needed later (opened) |
| Muxlisa STT (UZINFOCOM) | Available via API | Vendor-reported WER 11.39% telephony, 13.42% open domain; pricing unknown; TTS unconfirmed (opened) |
| LLMs in Uzbek | Test on the day | TUMLU benchmark (older models): Claude 3.5 Sonnet 70.1, GPT-4o 66.0, Gemini 1.5 Pro 53.4 on knowledge questions, not generation (`snippet` https://arxiv.org/pdf/2502.11020) |
| OpenStreetMap | Free | POI completeness for Uzbekistan unverified |
| Yandex Maps / 2GIS | Unknown | Detailed roads only in 3 cities (Yandex); API terms for Uzbekistan not confirmed |
| Uzbekistan Railways | No public API found | Ticketing via eticket.railway.uz; foreign card and phone issues |
| Guesthouse and guide registries | Exist, no API found | uzbekistan.travel links guide and operator registries (opened) |
| E-Mehmon | No public API found | Run by UZINFOCOM (https://uzinfocom.uz) |
| Unified National Tourism Platform | Status unclear | Open API for startups not mentioned in the decree summary (opened) |
| Telegram Bot API and Mini Apps | Available | Free; Uzbek reach figures from UzDaily (`snippet`) |
| Payments (Click, Payme) | Not checked | Sandbox access unverified |

## 7. Competitor index

Local: [uzbekistan.travel](https://uzbekistan.travel/en/) (14 languages, no booking, no app); Unified National Tourism Platform (UZINFOCOM, planned); [Utour](http://www.it-park.uz/en/itpark/news/startup-story-the-project-created-for-travel-enthusiasts) (app: routes, guides, drivers; funded by IT Park incubation only); [eaten.uz](https://gov.uz/en/uzbektourism/news/view/77945) (homestay cooking, Samarkand and Urgut); [Maskanlar.uz](https://gov.uz/en/uzbektourism/news/view/167155) (proposed facility database, May 2026); [UzTrip app](https://apps.apple.com/app/id1530406209); MyBooking.uz and Ostrovok (monitored by the Committee); Iticket (events tickets); Doonyo (outbound AI) and TuristX.ai (location unconfirmed) `snippet`.

Global: Wanderlog, Mindtrip, [Layla](https://layla.ai/itinerary/9-day-uzbekistan-adventure/018fe888-8f3b-73a7-a872-b9aee848e32b) (public Uzbekistan itineraries contain template placeholders), GetYourGuide, Viator, Klook, Tripadvisor, Booking.com, Airbnb, Rome2rio, Google and Yandex Maps, Trip.com.

State project to watch: the Ichan-Kala AI flow management project from Tourism Committee staff won first place at South Korea's KOPIST-2026 (https://gov.uz/en/uzbektourism/news/view/175197, opened), showing the Committee is receptive to AI flow-management pitches.
