# CashbackPilot — MICE incentive copilot for licensed tour operators

*Updated 2026-11-19.* Flagship idea for the Tourism Hackathon 2026, track 1 (MICE). Hackathon facts and the idea ranking live in [uzbektourism-hackathon-2026-11.md](uzbektourism-hackathon-2026-11.md). Evidence lives in `research/`: [rules](research/cashbackpilot-rules.md), [market](research/cashbackpilot-market.md), [tech](research/cashbackpilot-tech.md).

## Status

- ✅ Flagship picked by the user (2026-11-19)
- ✅ Rules, market and tech researched (2026-11-19)
- ⬜ Positioning: refund-only or every 2026 incentive (OQ-1)
- ⬜ Cap A reading checked with a chief accountant (OQ-2)
- ⬜ TITF-floor validation, 25–26 Nov (#40)
- ⬜ Demo build, 25–27 Nov (#31–#39)

---

## Verdict

1. CashbackPilot stays the strongest hackathon pick: Cabinet resolution No. 373 (8 Jul 2026) is 4 months old, the Tourism Committee reviews every claim, no tool exists, and the demo runs live in 3 minutes.
2. As a refund-only business it is small: the base realistic refund pool is about $1M a year, which yields $20–90K of fee revenue (#14).
3. Cap A can shrink a refund 10x: a thin-margin operator gets UZS 18M instead of UZS 180M on the same event (#8, OQ-2).
4. Pitch the refund as the wedge: one evidence ledger of foreign tourists and costs serves every 2026 tourism incentive a tour operator can claim (#18).

---

## Rules that shape the product

Source: Nizom (regulation) annexed to resolution No. 373, read on lex.uz through a summariser; confirm point numbers against the PDF before encoding (OQ-6). Full table: [research/cashbackpilot-rules.md](research/cashbackpilot-rules.md).

5. Only a legal entity holding a tour-operator licence can apply (Nizom p.2); exhibition organizers and ministries file through a licensed operator or partner.
6. An event qualifies with at least 100 foreign tourists (Nizom p.1); the Nizom never defines "foreign tourist", and the attachment says "foreign participants" (OQ-5).
7. The applicant attaches a list of foreign participants with entry and exit data (Nizom p.5); the Nizom does not say who verifies it or against which system.
8. Refund = MIN(50% of VAT actually paid to the budget, 50% of VAT on costs directly tied to the event) (Nizom p.16–17); only VAT on costs in the event's production cost and deductible for profit tax counts (Nizom p.9).
9. Filing runs in 2 stages: the Tourism Committee via the National Unified Tourism Platform within 3 months of the event's end, reviewed in 5 working days; then a Soliq request within 3 months of the VAT return, paid within 15 working days (Nizom p.5–7, p.21).
10. Late applications, false data, missing Committee conclusion or unpaid VAT mean refusal; excess refunds are clawed back (Nizom p.19, p.22, p.26).
11. One application per event; MICE turnover must show separately in the VAT return (Nizom p.7, p.10–11).
12. No filed or paid MICE refund is public, and the Platform's MICE module, due about 8 Oct 2026 (resolution p.3), has no launch notice.

---

## Market

Source: [research/cashbackpilot-market.md](research/cashbackpilot-market.md). Cost bases, haircuts and filing rates are assumptions.

13. About 100 events a year qualify (range 45–170); the Committee counted about 200 international events in 2025.
14. Refund pool: ceiling $3.3M a year (base), realistic $1M after eligibility and filing haircuts; at 2–5% or $1,500 per filed event that is $20–90K of revenue.
15. About 10 state forums and 35 exhibitions carry about 75% of the pool.
16. First customers: licensed inbound DMCs/PCOs that bring 100+ foreign groups (Dolores, Advantour, Sanat Travel Experts, Inter MICE Asia); then Iteca with a licensed partner; the Committee's project office as pilot sponsor, not payer.
17. Price: $750–2,000 per filed event, or 2–5% of the refund with a floor; the Committee's reviewer view stays free.

### Broadened scope (OQ-1)

18. The same ledger feeds other 2026 incentives for tour operators; mechanics for rows 2–5 are unverified.

| Incentive | Value | Evidence the ledger already holds |
|---|---|---|
| MICE VAT refund (res. 373) | 50% of VAT, ≥100 foreign tourists | participants, entry/exit, invoices, payments |
| Open Tourism Season | $5,000 per 1,000 foreign tourists from target countries | foreign tourist counts by citizenship |
| FAM-trip reimbursement, 2026–2030 | transport, hotel, meals of invited foreign operators | guest list, invoices |
| Marketing subsidy | 25% of promotion spend abroad, cap UZS 500M | promotion invoices, payments |
| General tourism VAT cashback | sector rates, via Soliq | e-invoices, VAT return |

19. Broadening raises the buyer base from about 100 events to 4,348 licensed tour firms; it costs focus, so the demo stays MICE-only and the broader table goes on the business slide.

---

## Product

20. Users: the DMC's MICE manager (event data, participants), its chief accountant (costs, VAT), the Committee reviewer (read-only).

| # | Phase | What it does | Rule it encodes |
|---|---|---|---|
| 21 | Before: estimate | Planned costs by category, supplier VAT status, expected foreign headcount and the operator's VAT position give an expected refund range; the DMC prices the refund into its bid | #8, #5, simplified 6% regime warning |
| 22 | During: prove | Participants register by Telegram or web link: MRZ read as text and check-digit validated, citizenship, entry evidence (boarding pass, stamp, e-visa), consent for state border-data matching; live counter `foreign 112 / 100` | #6, #7 |
| 23 | After: assemble | Drop invoices, receipts, bank documents: extraction, cost classification, cross-matching, cap A/B calculation, completeness score | #8, #10 |
| 24 | After: file | Stage 1 pack (programme, cost estimate, e-invoices, receipts, payments, participant list) plus a deadline tracker for stage 2 | #9, #11 |
| 25 | Reviewer view | Completeness score per pack, duplicate participants or invoices across applications, verified foreign-tourist totals for ICCA reporting | #10, #12 |

26. Every document carries a verification level: L0 uploaded, L1 internally consistent (arithmetic, VAT math, MRZ check digits), L2 cross-matched (estimate line to e-invoice to payment), L3 confirmed at source; claim L3 only where a source exists.
27. The tool never submits to state systems: it prepares a pack the operator signs and files itself.

---

## Tech

Source: [research/cashbackpilot-tech.md](research/cashbackpilot-tech.md).

| Document | Verify how | Level reachable in 48h |
|---|---|---|
| Fiscal receipt (`ofd.soliq.uz` QR) | Playwright from an Uzbekistan IP intercepts `new-ofd.soliq.uz/api/payment`; cloud hosts are blocked | L3, cached for the demo |
| E-invoice (ESF) PDF | PdfPig text → LLM JSON schema → C# recompute; Didox API needs a partner token | L1–L2 |
| Bank payment order or statement | LLM extraction, match by TIN, amount, invoice number | L2 |
| Passport | LLM transcribes the 2 MRZ lines as text, own ICAO 9303 check-digit validator | L1 |
| Entry/exit evidence | OCR of stamps, boarding passes, e-visas; state data stays with the Committee | L1, flagged "needs state confirmation" |
| FX rate | `cbu.uz` JSON, tested live | L3 |

28. Stack: .NET 10 + Vue 3 on the wow-two SDKs, `Telegram.Bot`, Claude vision with strict JSON schemas, `PdfPig`, `ZXing.Net`, `Microsoft.Playwright`, `ClosedXML`, own MRZ validator; rules held as data (YAML in [research/cashbackpilot-rules.md](research/cashbackpilot-rules.md) #7).
29. Privacy: synthetic passports only in the demo; in production keep MRZ text, drop the image after extraction, host in Uzbekistan until a lawyer rules on whether a passport photo is biometric data (Law ZRU-1125, 26 Mar 2026).
30. Fixtures: the 12 synthetic documents listed in [research/cashbackpilot-tech.md](research/cashbackpilot-tech.md) #9, all with a `DEMO` watermark and fake TINs.

---

## Demo and build

### Stage demo, 3 minutes

31. 0:00–0:25 — hook: "Since July a tour operator that brings 100 foreign delegates gets half its event VAT back. We found no public record of a single filing."
32. 0:25–0:55 — estimate: a 150-delegate congress with UZS 3bn of costs shows UZS 180M back, then the same event for a thin-margin operator shows UZS 18M, and the bid price drops by the refund.
33. 0:55–1:35 — prove: a juror scans a QR, registers as a foreign participant in Telegram, and the counter ticks from 99 to 100 with "eligible".
34. 1:35–2:20 — assemble: 15 mixed documents dropped in; the ledger flags a 13% VAT line, a duplicate invoice and 2 Uzbek citizens, then exports the stage 1 pack with its deadline timeline.
35. 2:20–3:00 — business: licensed DMCs first, every 2026 incentive next (#18), pilot ask to the Committee and 3 DMCs met at TITF.

### Build split, 48h

| Role | Owns |
|---|---|
| Lead dev | rules engine, cap calculation, extraction pipeline, ledger API |
| Frontend dev | estimator, ledger and verification levels, pack export, reviewer view |
| Bot dev | Telegram registration, MRZ validation, live counter |
| Non-dev | fixtures, TITF-floor interviews (#40), deck, backup video of the demo |

36. Day 1 (25 Nov) by the 18:00 checkpoint: estimator plus counter working on fixtures.
37. Day 2 (26 Nov): extraction, ledger, pack export; interviews on the TITF floor feed the pitch's numbers.
38. Day 3 (27 Nov) before 10:00: freeze, rehearse twice, record the backup video.
39. Before the event: prepare fixtures and decode one real e-invoice QR; check whether the rules allow code written before 25 Nov (OQ-3).

---

## Validation on the TITF floor

40. Ask the 10 questions in [research/cashbackpilot-market.md](research/cashbackpilot-market.md) #7 to DMCs, Iteca staff, the Committee stand and any chief accountant, 25–26 Nov.
41. Kill signals: 3 of 5 DMCs say they do not qualify or will not file; no organizer can name its licensed operator of record; accountants read cap A as net VAT on margin.
42. Turn each answer into a pitch number: filings so far, person-days per filing, the fee a DMC would pay.

---

## Pitch Q&A prep

| Likely question | Answer |
|---|---|
| How big is the market? | About 100 qualifying events and $1M of refunds a year; the business is the ledger across every 2026 incentive and 4,348 licensed tour firms (#18) |
| Doesn't the state platform do this? | The Platform takes the application; this tool assembles and checks the evidence before it, and the Committee gets cleaner packs (#27) |
| Why would an operator pay? | A missing document or a late filing forfeits the refund; at $1,500 against a UZS 180M refund the fee pays back 10x |
| How do you prove entry and exit? | Participants attach evidence and consent; the Committee confirms against border data; levels show what is proven (#26) |
| Passport data? | MRZ text only, image dropped, hosted in Uzbekistan, synthetic data on stage (#29) |
| What if cap A binds? | The estimator shows both caps before the bid, so the operator knows its real refund and the Committee sees where the incentive under-pays (#32) |

---

## Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Cap A means net VAT on margin | refunds and pool 10x smaller | estimator shows both readings; verify OQ-2 on the floor |
| No uptake, Platform module not live | judges doubt demand | pitch as the tool that makes the incentive work; quote floor interviews |
| Only licensed tour operators qualify | organizers can't file alone | sell to DMCs; organizers via their licensed partner |
| No source verification for VAT documents | "verified" claim fails in Q&A | honest L0–L3 levels (#26) |
| Passport photos as biometric data | legal exposure | #29 |
| Clause numbers read via a summariser | wrong citation on a slide | confirm against the Nizom PDF (OQ-6) |

---

## Open questions

- OQ-1: Pitch refund-only, or the ledger for every 2026 incentive (#18)? Recommendation: broadened business slide, MICE-only demo.
- OQ-2: Does cap A mean VAT paid for the whole period or net VAT tied to the event?
- OQ-3: Do the hackathon rules allow code written before 25 Nov?
- OQ-4: Who is on the team, and does it cover the 4 roles of the 48h build split?
- OQ-5: Who counts as a "foreign tourist": speakers, exhibitors' staff, day visitors, foreign residents?
- OQ-6: Confirm Nizom point numbers against the lex.uz PDF before encoding them.
