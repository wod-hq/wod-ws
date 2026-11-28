# Tourism Hackathon 2026 — idea analysis

*Updated 2026-11-19.* Idea search for the Uzbekistan Tourism Hackathon 2026. The flagship's deep dive is [cashbackpilot.md](cashbackpilot.md); evidence files sit in `research/`.

## Status

- ✅ Rules, tracks and jury context researched (2026-11-18)
- ✅ 33 ideas across 3 tracks scored; MICE track chosen by the user (2026-11-18)
- ✅ 25 MICE ideas ranked; CashbackPilot picked as flagship (2026-11-19)
- ⬜ Selection answer from the organizers, due by 20 Nov
- ⬜ Positioning and demo scope, then the build, 25–27 Nov

---

## Hackathon

1. Tourism Hackathon 2026 ([hackathon.uzbektourism.uz](https://hackathon.uzbektourism.uz/)) runs 25–27 Nov 2026 at CAEx Tashkent, offline, 48 hours, teams of 3–5; organizers: the Tourism Committee and Hackonnect.
2. Registration closed 18 Nov with one application per team; selection answers arrive by 20 Nov.
3. Day 1 has team formation at 11:00 and short idea pitches at 18:00; day 3 has final pitches from 10:00, 3 minutes plus 2 minutes of questions.
4. Each track pays 50M UZS for 1st place; winners present at TITF 2026, the national tourism fair running the same dates in the same venue.
5. Tracks: MICE (exhibition SaaS, conference-organizer services, corporate travel); personalization and routes (event tourism, regional services, accommodation); small-business digitization (provider platforms, B2B tools for agencies, site infrastructure).
6. Judging criteria are unpublished; the inferred rubric weights a real problem with a named buyer and a working demo at 20 each, business model and differentiation at 15 each, impact, pitch and team at 10 each ([research/context-judging.md](research/context-judging.md)).

---

## Decisions

7. MICE track (user, 2026-11-18): it probably draws the fewest teams, while track 2 fills with AI trip planners that the state's own platform already builds.
8. Flagship CashbackPilot (user, 2026-11-19): a refund-filing copilot for the 50% MICE VAT refund; see [cashbackpilot.md](cashbackpilot.md).

---

## MICE top 10

Scores out of 100 on the inferred rubric; the full pool of 25 is in [research/track1-mice-more.md](research/track1-mice-more.md).

| Rank | Idea | Score | One line |
|---|---|---|---|
| 1 | CashbackPilot | 82 | registrations and invoices become a filing pack for the 50% MICE VAT refund |
| 2 | Bid Desk (Ambassador Radar + ICCA Bid Copilot) | 79 | finds Uzbek scientists who can win rotating congresses, drafts the bid book |
| 3 | HostedBuyer DealRoom | 71 | Telegram matchmaking and deal tracking for TITF hosted buyers |
| 4 | HallPulse (absorbs Impact Ledger) | 70 | camera people-counting gives verified attendance and stand ROI |
| 5 | ShuttleSync | 66 | flight list becomes grouped transfers with a driver ↔ delegate language bridge |
| 6 | KomandirovkaDesk | 64 | trip order, per-diem and expense report under the 2026 business-trip rules |
| 7 | Delegate Entry Concierge | 64 | per-delegate visa and invitation plan with reminders |
| 8 | Bleisure Extender | 63 | bookable trips before or after the event, built around the delegate's agenda |
| 9 | Pavilion OS | 63 | shared lead pool and ROI board for national stands at fairs abroad |
| 10 | ProgramSmith | 63 | multilingual abstracts become sessions, programme and certificates |

9. The deep dive moved CashbackPilot's business score down: refunds alone are about $1M a year, so the pitch needs the broadened ledger ([cashbackpilot.md](cashbackpilot.md) #18).

---

## Other tracks

10. Track 2 leaders: Festival Overflow (beds vs festival crowds), Seat-Pool (group-filled remote trips), Cool Routes (heat-aware planning) — [research/track2-personalization.md](research/track2-personalization.md).
11. Track 3 leaders: Voice-to-Listing (Uzbek voice note becomes a bookable listing), Compliance Radar (booking-site listings against the official register), Mehmon Autopilot (passport photo to E-Mehmon record) — [research/track3-smallbiz.md](research/track3-smallbiz.md).

---

## Tourist ↔ local communication (SNEAKO streams)

Source: 4 days of SNEAKO and Professor Jiang's Uzbekistan streams, 8–11 Nov 2026 — [Tashkent](research/sneako-findings-tashkent.md), [Samarkand and Bukhara](research/sneako-findings-samarkand-bukhara.md).

12. Locals failed to understand them in about 5% of 97 coded interactions; about half of the exchanges with strangers and sellers were only partly understood.
13. They used no translation app in about 19 hours; gestures, broken English, fans and the stream chat bridged the gaps.
14. All 3 complete failures were rides; the Bukhara golf-cart owners refused over a "police problem", and Bukhara banned e-rickshaws and scooters from its historic core from 1 Oct 2026.
15. No platform lets an informal provider list in minutes; spoken Uzbek works partly in Gemini live translate and spoken Tajik has no mainstream support ([research/landscape-microservices-translation.md](research/landscape-microservices-translation.md)).
16. The gap is a 30-second deal (where, how much, pay), not a conversation; tap-to-show intent cards plus an instant QR listing would fit track 3, or ShuttleSync in MICE.

---

## Research files

| File | Holds |
|---|---|
| [context-judging.md](research/context-judging.md) | state priorities, numbers, past winners, inferred rubric |
| [track1-mice.md](research/track1-mice.md) | MICE scene digest and the first 11 MICE ideas |
| [track1-mice-more.md](research/track1-mice-more.md) | 14 more MICE ideas and all 25 scored |
| [track2-personalization.md](research/track2-personalization.md) | 11 track 2 ideas |
| [track3-smallbiz.md](research/track3-smallbiz.md) | 11 track 3 ideas |
| [cashbackpilot-rules.md](research/cashbackpilot-rules.md) | resolution No. 373 as rules-as-data |
| [cashbackpilot-market.md](research/cashbackpilot-market.md) | event inventory, sizing, buyers, TITF-floor questions |
| [cashbackpilot-tech.md](research/cashbackpilot-tech.md) | document formats, verification, libraries, fixtures |
| [sneako-findings-tashkent.md](research/sneako-findings-tashkent.md) | stream interactions, days 1–2 |
| [sneako-findings-samarkand-bukhara.md](research/sneako-findings-samarkand-bukhara.md) | stream interactions, days 3–4 |
| [landscape-microservices-translation.md](research/landscape-microservices-translation.md) | service channels and translation support |
