# CashbackPilot: data formats and tooling (48-hour hackathon build)

Researched 2026-11-19. Scope: formats, parsers, validators, libraries only. Legal rules and market are covered by sibling agents.

Evidence labels used below:
- **[read]** a page or repo file was fetched and read in this session
- **(snippet)** the claim comes only from a search-result summary; not verified on the source page
- **(prior)** general knowledge, not re-verified in this session
- **(inference)** my conclusion from the evidence

---

## 0. Summary

**What the application needs, and what is actually checkable by a machine today**

| Evidence class | Documents | Reality in 48 h |
|---|---|---|
| Machine-verifiable against a state or public source | Fiscal receipts (ofd.soliq.uz) · CBU FX rate · passport MRZ internal consistency (ICAO check digits) · IKPU code existence (undocumented public API) | Receipts work only from an Uzbekistan IP through a headless browser. FX and MRZ are easy. |
| Verifiable only with operator/state credentials | E-invoices (Didox JSON API needs a partner token) · TIN/VAT-status lookup | Demo cannot rely on it. Fall back to PDF extraction plus a manual "status checked" step. |
| OCR/LLM-only (no verification path for a third party) | Bank payment orders and statements · cost estimate · event programme · participant list · entry/exit evidence (stamps, boarding passes, e-visa) · passport photo authenticity | Extract, check arithmetic and cross-document consistency, label "unverified at source". |

**Biggest technical risks (ranked)**

1. **No official, documented verification API for the two documents that carry the VAT.** The ofd.soliq.uz receipt data comes from an undocumented, header-signed API behind a JavaScript app, reachable only from Uzbekistan IPs; e-invoice access needs a Didox partner token issued by an account manager.
2. **Entry/exit data is state-held.** The participant can only supply secondary evidence. The Tourism Committee checks against state systems.
3. **Exact filing format unknown.** The text of Cabinet Resolution No. 373 (8 Jul 2026) and its annexes (list of MICE IKPU codes, application form) was not read; the Tourism platform's upload format is unknown.
4. **Personal-data handling of passport scans** (see 4.4).

**Design consequence (inference):** build the app as an evidence ledger with verification levels per document: L0 uploaded, L1 internally consistent (arithmetic, check digits, VAT math), L2 cross-matched (estimate line to e-invoice to payment to receipt), L3 confirmed at the source. Claim L1/L2 for everything and L3 only where a source exists (FX, receipts, optional Didox).

---

## 1. E-invoices (электрон счёт-фактура, ЭСФ)

### How the system is organised
- ЭСФ are issued on the Tax Committee's own portal (my.soliq.uz / SoliqOnline) or through a private operator linked by a central roaming operator. The ID of an ЭСФ is "a unique number set automatically by the roaming operator's information system". [read: [gov.uz ESF page](https://gov.uz/ru/soliq/pages/elektron-hisobvaraq-fakturalar)]
- gov.uz lists about 20 operators (Didox Tech, SPACE ONLINE GENESIS = Faktura.uz, SOLIQ-SERVIS, NEW INVOICE SERVICE, FIDES SOLUTIONS, REALSOFT, UZEX INNOVATION, UZPAYNET, ...). [read: same page]
- buxgalter.uz compares 15 operators (Soliqservis, Faktura.uz, Didox, E-docs, 1UZ Courier, Hujjat.uz, E-invoice, The mind, Uzcardtrade, L-Factura, MEXM, Hippo, Contracts, ERA EDO, UDOCS). Only price, free tier and mobile app are tabulated; API and 1C support are not. [read: [operator table](https://buxgalter.uz/publish/doc/text171838_kak_opredelitsya_s_operatorom_esf_sravnitelnaya_tablica)]

### Format
- **JSON, not XML, on the Didox API.** Draft creation is `POST /v1/documents/002/create` (type code 002 = ЭСФ); the body follows Didox's 1C library: `FacturaDoc`, `ContractDoc`, `Seller`/`Buyer`, `ProductList.Products[]`, totals; money handled in tiyin by that client. [read: [1C_integration PR 39](https://github.com/odiljonjamoliddinov39-cloud/1C_integration/pull/39)]
- Line field names seen in an unofficial MIT SDK: `catalogCode`, `catalogName`, `name`, `measureId`, `count`, `price`, `vatRate`, `deliverySum`; party fields `tin`, `name`, `account`, `bankId`, `address`, `director`, `accountant`; header `contractNumber`, `contractDate`. [read: [mirzaevoff/didox](https://github.com/mirzaevoff/didox), MIT, "unofficial SDK"]
- Per-line origin code: `1` made by the company, `2` bought in Uzbekistan, `3` imported. [read: [PR 82](https://github.com/odiljonjamoliddinov39-cloud/1C_integration/pull/82)]
- Document type codes: `000` free document, `002` ЭСФ, `005` act, `007` contract, `052` reconciliation act; status codes `0` draft, `1` awaiting partner signature, `3` signed by both, `4` rejected. [read: [smixs/didox-skill](https://github.com/smixs/didox-skill)]
- Conflicting third-party claims: one compliance site says XML ("e-Faktura schema"), another says JSON. [snippet: [e-invoice.app](https://www.e-invoice.app/country/UZ), [vatupdate](https://www.vatupdate.com/2024/06/21/how-does-e-invoicing-works-in-uzebekistan/)]. The Didox API evidence above is JSON, so treat JSON as the working assumption.
- Not found anywhere public: an official JSON schema, a sample ЭСФ JSON, a sample ЭСФ PDF. Fields I expect on the PDF (prior, unverified): ESF number and date, contract number/date, seller and buyer (name, 9-digit TIN/STIR, 12-digit VAT registration code, 20-digit account, 5-digit MFO, address), lines (name, 17-digit IKPU, package code, unit, quantity, price, VAT rate, VAT sum, total with VAT, origin), totals, the operator's unique ID and a QR code.

### API access
- Didox: production `https://api-partners.didox.uz`, test `https://testapi3.didox.uz` (a 1C project names `api.didox.uz`/`testapi2` instead; treat hosts as unconfirmed). Headers `user-key` (user token, valid 360 minutes) and `Partner-Authorization` (partner JWT "issued by a Didox account manager"). Login by password `POST /v1/auth/{TIN|PINFL}/password/{ru|uz}` or by E-IMZO signature. Company lookup `GET /v1/utils/info/{TIN|PINFL}` returns name, legal form, status, address, OKED, director, VAT status. [read: [didox-check](https://github.com/fullstack-Maestro/didox-check), [didox-skill](https://github.com/smixs/didox-skill)]
- Read endpoints reported by a third-party client: `GET /v1/documents/{id}` (data) and `GET /v1/documents/{id}/file/true` (print form, base64). [read: [PR 38](https://github.com/odiljonjamoliddinov39-cloud/1C_integration/pull/38)]
- Official Didox docs page `api-partners.didox.uz` answered HTTP 500 to my fetch; unofficial npm SDK `didox` (MIT, 0.0.x) exists. No public Faktura.uz docs reachable: `api.faktura.uz/help` refused the connection; a third-party connector says OAuth2 password grant at `account.faktura.uz/token`. (snippet: [dltHub Fakturo](https://dlthub.com/context/source/fakturo))
- No official API from the Tax Committee itself was found. (snippet)
- **Hackathon consequence:** the demo cannot depend on a live operator API. Ask Didox's account manager for a test partner token on day 0 (long shot); otherwise use PDFs.

### Verification by QR or ID
- The Tax Committee's Telegram bot `@Efactura_Bot` checks a document when the user uploads "the document with a QR code or an image of the QR code" and returns the current status (active, corrected, cancelled) plus the original PDF in Uzbek or Russian; it covers ЭСФ, e-contracts, waybills, acts, reconciliation acts. Setup needs the user's Telegram ID entered in my.soliq.uz. [read: [spot.uz, 2023-11-29](https://www.spot.uz/ru/2023/11/29/efactura/)]
- This proves the PDF printout carries a QR. What the QR encodes (URL or ID) and whether an anonymous web verifier exists were **not found**. First task for the team: decode the QR of one real ЭСФ PDF from their own or a partner's business.
- Risk scoring: since 1 Jan 2026 each ЭСФ gets a low/medium/high risk level at creation; the supplier's risk status is shown to the buyer; the tool runs in test mode; VAT offset on high-risk ЭСФ happens only after the supplier has paid the VAT. [read: [Tax Committee press release](https://api-portal.gov.uz/uploads/29/2025/10/15/c7718552-6251-3fa2-edce-37e6ce61372f_media_25051.docx), [anhor.uz](https://anhor.uz/news/invoices-uzb/)] The register is under "ЭХФ хавф даражаси" in the my3.soliq.uz cabinet. (snippet) Relevant because the refund covers VAT "actually paid"; the app cannot see the supplier's payment, so it should ask for a screenshot of the status (OCR-only).

### Parse in 48 h
- ЭСФ PDFs from operators are generated documents (text layer expected, prior) → extract text with PdfPig, send text (or the PDF) to the LLM with a strict JSON schema, then recompute the arithmetic in C#. Realistic.
- If a team member can get Didox JSON from a test account, map `FacturaDoc`/`ProductList` directly. Optional bonus.

---

## 2. Fiscal receipts (чек онлайн-ККТ, ofd.soliq.uz)

### URL structure (confirmed from provider docs)
- Examples: `https://ofd.soliq.uz/check?t=UZ170703100597&r=2421&c=20230104121801&s=514343190161` [read: [Uzum fiscalization doc](https://dev.fbox.uz/pages/api-reference/endpoint/payment/uzum/fiscalization)] and `https://ofd.soliq.uz/epi?t=EZ000000000102&r=2121&c=20220929013159&s=420808230750` [read: [OCTO](https://help.octo.uz/en/fiscal-data.html)].
- Meaning of parameters, from OCTO's `/fiscal-data` response mapping the same values: `t` = `terminalID` (fiscal module / terminal id, e.g. `EZ000000000102`), `r` = `receiptId` (receipt sequence number), `c` = `dateTime` as `YYYYMMDDHHMMSS`, `s` = `fiscalSign` (12 digits). [read: OCTO]
- Prefix variants exist: `/check`, `/epi`, `/epul/`. A Soliq-aware bot tries `/api/check`, `/check`, `/epul/`. [read: [vat-bot soliq.py](https://raw.githubusercontent.com/TashkentFreedom250/vat-bot/main/src/soliq.py)] That bot's docstring labels `s=` "amount"; the code and OCTO show it is the fiscal sign. Trust the code and OCTO.
- A genuine link "starts with https://ofd.soliq.uz/check?t" per a tax-accounting site; some venue QR codes lead to the venue's own site and the Soliq app reports "no tax information"; such receipts are not online-KKT receipts. [read: [buxgalter.uz](https://buxgalter.uz/publish/doc/text188544_pochemu_chek_mojet_ne_soderjat_nalogovoy_informacii)] Advance-payment and instalment receipts carry no QR/fiscal mark. [read: same]
- A receipt must be reachable in the tax database; for a new receipt "not found" can last up to 48 hours. [read: [vat-bot README](https://raw.githubusercontent.com/TashkentFreedom250/vat-bot/main/README.md)]

### What the page shows and whether it is fetchable without login
- No login is needed, but the site is now a JavaScript single-page app: my own plain fetch of a public example link returned only the title "Soliq OFD". [read]
- According to an open-source (MIT) Telegram bot that does this in production for VAT-refund receipts (US Embassy Tashkent staff): since June 2026 the page calls `new-ofd.soliq.uz/api/payment`; "the request is signed with a header we cannot reproduce", so it drives headless Chromium and intercepts the response; ofd.soliq.uz "blocks cloud providers and most foreign IPs"; it must run on an Uzbekistan connection (AWS, Railway, Render do not work); a healthy lookup takes about 0.5 s, some connections hang, so 8 s timeout and 3 tries; the site accepts altered timestamps or leading zeros and returns the same receipt, so identity must come from the answer. [read: [vat-bot README](https://github.com/TashkentFreedom250/vat-bot) and [HANDOVER.md](https://raw.githubusercontent.com/TashkentFreedom250/vat-bot/main/HANDOVER.md)]
- Response fields (normalised by that bot): `data.paymentDate` (`DD.MM.YYYY HH:MM:SS`), `data.paymentNo`, `data.vatTotal`, `data.cashTotal` + `data.cardTotal`, `data.extraInfo.companyName`, `data.extraInfo.address`, `data.tin` (seller TIN), `data.terminalId`, `data.paymentDetails[]` (name, amount as quantity, price, vat). Not shown by that bot: buyer TIN, IKPU per line (unknown whether present). [read: soliq.py]
- Rate limits and terms of use: none published or found. That bot uses at most 3 concurrent receipts. The README has no ToS analysis. (inference) Keep use to receipts the user already holds, low volume, cached.
- Official surfaces: Soliq mobile app registers a receipt for cashback and shows the electronic copy. [read: buxgalter.uz]

### Parse in 48 h
- Parse the QR/URL → trivial (4 query parameters, regex). Decode QR from a phone photo: ZXing quick pass settles about 9 in 10 photos in about 0.1 s in the bot above [read]; a different project measured 60.9% per photo and 81.2% per receipt on its own 16-receipt set. [read: [Adilov001/receipt-ocr](https://github.com/Adilov001/receipt-ocr)] Plan for photos without a readable QR.
- Fetch: Playwright on a team laptop with an Uzbekistan ISP (a local "verifier" process), not in a cloud-hosted backend. **Prepare cached snapshots for the demo receipts** so the demo does not hang on a flaky site.
- OCR-only fallback for a receipt photo with a dead QR: RapidOCR + rules reached 89.6% field accuracy (95% CI 82.9-95.0) on 16 receipts, 63.3% on a holdout of 6 new shops. [read: receipt-ocr README] Label such rows "unverified at source".

---

## 3. Bank payment documents

- Evidence is thin: no Uzbek bank's file-format spec was found. A corporate internet-banking manual (Ipoteka Bank) shows: account statements viewable "for previous day / today / period" with Export and Print; a separate "MT940 Statements" section (SWIFT MT940); payment creation with document number auto-assigned, date, payer account, recipient TIN/PINFL (name and account auto-filled), amount, **Payment Purpose Code** and **Payment Purpose**. [read: [Ipoteka manual PDF](https://www.ipotekabank.uz/dist/manualen.pdf)]
- A second bank document lists recipient MFO (picked from a directory), recipient account, purpose of payment. (snippet: AAB document)
- 1C "Client-Bank" exchange format (`1CClientBankExchange`) exists as a general standard; **no confirmation that Uzbek banks export it** (snippet-level absence of evidence). Ask the bank for the spec if you need it.
- Typical keys for matching a payment to an invoice (inference): payer TIN, payee TIN, amount, payment date within a window after the ЭСФ date, ЭСФ number and date or contract number inside the purpose text, "в т.ч. НДС 12%" phrase. Bank account is 20 digits and MFO 5 digits (prior).

**Parse in 48 h:** statement as Excel or PDF with text layer → deterministic table parse + LLM for the purpose text; payment order PDF → LLM extraction. **Validate:** cross-match only (amount/TIN/invoice number); there is no public way to confirm a payment at source. **Fallback:** manual match screen in the Vue UI. Do not promise MT940 or 1C import.

---

## 4. Passports, entry/exit, privacy

### 4.1 MRZ parsing (ICAO 9303)
| Library | Licence | Notes |
|---|---|---|
| [Mrz.Net](https://www.nuget.org/packages/Mrz.Net) 0.2.0 | MIT | net8.0+, dependency-free, TD1/TD2/TD3/MRV-A/MRV-B, format auto-detect. [read] Young package (359 downloads), pin the version and unit-test it. |
| [Dissimilis.MrzScanner](https://www.nuget.org/packages/Dissimilis.MrzScanner) 1.3.0 | MIT | net8.0 + netstandard2.0; reads the MRZ from a photo with its own managed OCR (no Tesseract; depends on StbImageSharp) plus `MrzParser.ParseText`. [read] |
| [MRZ (GioviQ)](https://www.nuget.org/packages/MRZ) 1.2.0 | Apache-2.0 | netstandard2.0, dependency-free, last update 2023. [read] |
| [`mrz` (cheminfo)](https://cdn.jsdelivr.net/npm/mrz@5.0.2/README.md) | MIT | JS; TD1/TD2/TD3; `valid` flag, per-field `details`, optional `autocorrect` (O to 0) logged in `details`. [read] |

(inference) The check-digit algorithm is about 25 lines of C# (weights 7-3-1; digits as is, A-Z = 10-35, `<` = 0). Write your own validator as the source of truth and use a library only for field layout. I verified the ICAO 9303 specimen below passes all five digits (document no., birth date, expiry, personal no., composite) with that algorithm, so it is a ready unit-test fixture: `P<UTOPIAERIKSSON<<ANNA<MARIA<<<<<<<<<<<<<<<<<<<` / `L898902C36UTO7408122F1204159ZE184226B<<<<<10` (prior: ICAO Doc 9303 specimen).

### 4.2 Vision LLM accuracy on passport photos
- **No independent benchmark of GPT/Claude/Gemini on MRZ fields was found** (searched twice). Vendor-reported numbers: on the MIDV-500 MRZ subset a commercial SDK scored 52.76% exact-match while two open-source Python MRZ libraries scored 0.27% and 7.30% (snippet: [Dynamsoft](https://www.dynamsoft.com/blog/insights/mrz-sdk-performance-comparison), page itself 404 on fetch), so photographed MRZ is hard for classic OCR. Vision LLMs tend to invent content when a field is unreadable (snippet: a PDF-accessibility benchmark, [arXiv 2509.18965](https://arxiv.org/pdf/2509.18965), not MRZ-specific).
- (inference) Use the LLM to transcribe the two MRZ lines as text only, then validate with check digits. Failure → retry on a crop/zoom → else "needs manual entry". Cross-check the MRZ name and number with the visual zone. Check digits prove internal consistency, **not** authenticity.

### 4.3 Entry/exit evidence: participant-side or state-side?
- The MICE application needs "a list of foreign participants with details of their entry into and exit from Uzbekistan"; the Tourism Committee reviews within 5 working days and the Tax Committee's program checks against "state information systems"; no data source is named. [read: [UzDaily](https://www.uzdaily.uz/en/mice-event-organizers-in-uzbekistan-to-receive-50-percent-vat-refund/), [buxgalter.uz](https://buxgalter.uz/publish/doc/text216161_kak_turoperatoru_vernut_50_procentov_nds_za_mice-meropriyatie)]
- State-held: Border Service crossing data. A later decree reportedly integrates border-crossing data into the National Unified Tourism Platform from 1 Jul 2026. (snippet: [anhor.uz](https://anhor.uz/news/turizm-5/)) E-mehmon (UZINFOCOM; hotel guest registration) is a state system fed by hotels, and no public API or developer docs were found. (snippet: [uzinfocom](https://uzinfocom.uz/uz/projects/e-mehmon-uz-latin-11))
- Participant-side evidence an organiser can collect (inference from sources): entry stamp page in the passport (border guards check the entry stamp on exit, snippet: [UK FCDO](https://www.gov.uk/foreign-travel-advice/uzbekistan/entry-requirements)); e-visa PDF from evisa.mfa.uz (shows validity, not actual entry; snippet: [gov.uz](https://gov.uz/ru/mfa/pages/o-zbekiston-respublikasi-vizasi)); flight tickets and boarding passes; hotel registration slip issued after E-mehmon registration (snippet: [kun.uz](https://kun.uz/en/news/2023/02/01/uzbekistan-simplifies-requirements-for-temporary-registration-of-foreigners)); stamped customs declaration (snippet).
- Searches found no "electronic stamp" for foreigners at the Uzbek border (snippet: absence of evidence).
- **Conclusion:** the tool can collect, extract and tabulate secondary evidence and flag each participant "evidence attached / needs state confirmation". It cannot confirm entry or exit.

### 4.4 Privacy: personal-data law and passports
- Original Article 27-1 (2021): servers processing citizens' personal data must be physically in Uzbekistan and registered. (snippet)
- **Amended by Law ZRU-1125 of 26 Mar 2026 (in force 27 Mar 2026):** mandatory localisation now covers biometric and genetic data of natural persons and the data of telecom-service users; other data may be stored/processed abroad if the country is on the Cabinet's adequacy list, or under standard contractual terms or binding corporate rules, or recognised international standards. [read: [kun.uz](https://kun.uz/ru/news/2026/03/28/xraneniye-nekotoryx-personalnyx-dannyx-za-predelami-uzbekistana-razresheno)]
- The amended text says "natural persons", not citizens, so read literally the localisation rule is not limited to Uzbek citizens. The article does not say this outright and does not define "biometric". [read: same]
- The Cabinet approved a list of 49 countries and territories on 29 Jul 2026 (includes Germany, Russia, USA, Japan, South Korea, Canada, UK); a breach in cross-border transfer must be reported within 24 h and causes/measures within 72 h. The article does not say whether foreigners' or passport data are covered. [read: [spot.uz](https://www.spot.uz/ru/2026/08/04/personal-data-abroad/)]
- Separate law ZRU-1115 (21 Jan 2026) creates liability for unlawful processing of personal data using AI. (snippet: [anhor.uz](https://anhor.uz/news/uzbekistan-criminalizes-illegal-ai-use-of-personal-data/))
- **Unresolved (ask a lawyer):** is a passport photo page (facial image) "biometric data" that must stay in Uzbekistan? Sending it to a foreign LLM API is a cross-border transfer.
- **Hackathon rule:** synthetic passports only. Product design (inference): process the MRZ as text, keep only minimal fields, drop the image after extraction, store in an Uzbekistan region, and name the LLM provider's data location in the privacy notice.

---

## 5. Signing and submission

### E-IMZO
- Desktop E-IMZO app runs locally; the browser talks to it over `wss://127.0.0.1:64443` (and `ws://127.0.0.1:64646` for the service endpoint); each site domain needs its own API key; a `localhost` key ships with the SDK for tests only; production keys come from e-imzo.uz; calls time out at 30 s; antivirus or proxies can cause `E_NOT_INSTALLED`. [read: [eimzo-sign-vue README](https://unpkg.com/eimzo-sign-vue/README.md), MIT, bundles the E-IMZO SDK whose own licence is not stated there; [Infostart](https://infostart.ru/public/1674319/)]
- Output is a PKCS#7 (`pkcs7_64`, `signature_hex`, `signer_serial_number`); the **server must verify** the signature, certificate chain and OCSP/CRL, and match the signer's TIN/PINFL to the logged-in user. [read: same README]
- Methods used by integrations: `list_all_certificates`, `create_pkcs7`, `append_pkcs7_attached`, `load_key`. [read: Infostart]
- A mobile app signs documents passed as a QR code; keys are PFX files copied to the phone. (snippet: [App Store listing](https://apps.apple.com/app/id1563416406)) No official integration doc for mobile QR found.

### OneID / MyID
- OneID is the national single sign-on; community clients default to `sso.egov.uz/sso/oauth/Authorization.do` and need credentials issued by OneID. (snippet: [Flask-OneID](https://pypi.org/project/Flask-OneID/)) MyID appears only as a quick-login method inside OneID. (snippet) No official developer docs found.

### What the demo should do
| Item | Mock in demo | Must avoid |
|---|---|---|
| Organizer login | Fake "OneID" screen with a demo user | Real OneID/MyID credentials, real PINFL |
| Signature | A button that simulates the E-IMZO modal and attaches a clearly fake `pkcs7_64` | Real E-IMZO keys or a real company's ЭЦП; claiming a signature is legally valid |
| Submission | Export a "ready-to-file" package (PDF bundle + XLSX/JSON); show where the organizer uploads it (National Unified Tourism Platform first, then the Soliq app or my.soliq.uz for the VAT refund claim, per the buxgalter.uz and UzDaily accounts) | Automating submission to state systems; scraping ofd.soliq.uz at volume; real participants' passports |
| ЭСФ status | Static "status checked" badge from a fixture | Pretending to call Soliq or Didox |

(inference) The legal flow is organiser-signed: the package should be reviewable offline and signed by the organiser in the state portals.

---

## 6. Accounting specifics

- **VAT:** standard rate 12% (snippet: [Papaya](https://www.papayaglobal.com/blog/how-to-pay-independent-contractors-in-uzbekistan/), [Kintsugi 2026](https://trykintsugi.com/sales-tax-guides/europe/uzbekistan), the latter says frozen until 1 Jan 2028, commercial source). Decree UP-100 adds an optional 6% simplified VAT for catering, retail and services; the VAT registration threshold rose to about UZS 5 billion from 1 Jun 2026. (snippet: [kun.uz](https://kun.uz/en/news/2026/05/27/uzbekistan-raises-vat-threshold-for-small-businesses-fivefold-and-eases-tax-burden-356944), [Rödl](https://www.roedl.com/en/insights/uzbekistan-sme-tax-reforms-2026/)) **Validator must accept 12%, 6% and exempt/zero**, not only 12%; some suppliers charge no VAT at all.
- **VAT is shown separately** per line: ЭСФ lines carry `vatRate` and a VAT sum in the Didox payload [read: SDK], and a receipt carries `vatTotal` [read: vat-bot soliq.py]. For VAT-inclusive totals use `vat = total * rate / (100 + rate)`; compute in integers (sum or tiyin).
- **IKPU/MXIK:** 17-digit product/service code (example `00305001001000000`, package code example `1425207`). [read: OCTO] Catalogue at tasnif.soliq.uz (Excel download and search by name, barcode, OKED). [snippet: [buxgalter.uz](https://buxgalter.uz/publish/doc/text191001_kak_nayti_pravilnyy_ikpu_na_tasnif_soliq_uz)] **No documented public API.** An unofficial MIT client `mxik` (azabroflovski) calls the undocumented "public API behind tasnif.soliq.uz" at `https://tasnif.soliq.uz/api/cls-api`, which "may change" and may not answer outside Uzbekistan. [read: [mxik-js](https://github.com/azabroflovski/mxik-js)] The MICE refund needs MICE turnover reported under special IKPU codes; the codes are in the annex to Resolution No. 373, which I did not find. [read: buxgalter.uz MICE article]
- **Central Bank FX (verified live on 2026-11-19):** `GET https://cbu.uz/ru/arkhiv-kursov-valyut/json/USD/2026-11-18/` returned `[{"id":1,"Code":"840","Ccy":"USD","CcyNm_RU":"Доллар США","CcyNm_UZ":"AQSH dollari","CcyNm_UZC":"АҚШ доллари","CcyNm_EN":"US Dollar","Nominal":"1","Rate":"12010.45","Diff":"-13.16","Date":"18.11.2026"}]`. Patterns: `/json/` (last week), `/json/all/{YYYY-MM-DD}/`, `/json/{CCY}/{YYYY-MM-DD}/`; XML equivalents; no terms or rate limits stated. [read: [cbu.uz web masters](https://cbu.uz/ru/arkhiv-kursov-valyut/veb-masteram/)] Numbers are strings, `Date` is `DD.MM.YYYY`, `Nominal` can exceed 1 for some currencies: parse with invariant culture and divide by `Nominal`. Behaviour for weekends/holidays was not tested (include a fixture).

---

## 7. Document matrix

| Document type | Format | Parse in 48 h | Validate how | Fallback |
|---|---|---|---|---|
| E-invoice (ЭСФ), PDF from operator or my.soliq.uz | PDF with text layer + QR (QR payload unknown) | Yes: PdfPig text → LLM JSON schema → C# recompute (high confidence on generated PDFs, prior) | L1: qty × price = line sum; VAT rate in {12, 6, 0/exempt}; totals; buyer TIN = organizer TIN; seller TIN 9 digits; ESF number/date unique. L3 only by manual check via `@Efactura_Bot` or Didox | Manual "status checked in my.soliq.uz" checkbox + screenshot upload |
| E-invoice JSON (Didox API) | JSON `FacturaDoc` / `ProductList.Products[]` | Yes if a test partner token arrives, else skip | Same L1, plus status code 3 (signed by both) from the API | Use PDF |
| Fiscal receipt link / QR | URL with `t`, `r`, `c`, `s` | Parse URL: trivial. Live fetch: hard (SPA, signed request, Uzbekistan IP) | L3: Playwright interception from a UZ IP; compare `vatTotal`, seller TIN, date to what the user typed | Cached JSON snapshot per fixture; photo OCR marked unverified |
| Fiscal receipt photo or PDF (bank/payment-app copy) | JPEG/PNG/PDF | Partly: QR decode 60-90% per photo; LLM vision for the rest | QR present and `ofd.soliq.uz` host; printed VAT vs QR data; arithmetic | Manual entry from the link |
| Bank payment order (платёжное поручение) | PDF export/print from internet banking | Yes via LLM extraction (no format spec) | L2: payer/payee TIN, amount, date, ЭСФ number in purpose, payment code; bank "executed" mark present | Manual match screen |
| Bank statement | Excel, PDF, MT940 (Ipoteka) | Excel/PDF yes; MT940 optional, 1C format unconfirmed | L2: row-level match to invoices; running balance consistent | Upload payment orders instead |
| Cost estimate (смета) | Organiser Excel/Word, free-form | Yes: ClosedXML + LLM column mapping | L1 totals; L2 every line has an ЭСФ/receipt and VAT matches; flag lines without evidence | Template XLSX we provide |
| Event programme | DOCX/PDF, free text, maybe Uzbek/Russian/English | Yes: LLM extracts dates, venue, sessions | Dates inside the event window; days with foreign participants on site | Form fields in the UI |
| Foreign participant list | XLSX/CSV or per-person Telegram form | Yes | Count ≥ 100 foreign (threshold from the legal agent); exclude Uzbek citizens; no duplicate passports | Manual add |
| Passport photo | JPEG/PNG from Telegram or upload | Yes with caveats (4.2) | MRZ check digits; MRZ vs visual zone; passport not expired at entry | Manual entry |
| Entry/exit evidence (stamp, boarding pass, e-visa, hotel slip) | Photos/PDF | OCR/LLM only | L1 date plausibility vs programme and passport expiry; no source check | "Needs state confirmation" flag |
| FX rate | cbu.uz JSON | Yes, trivial | L3 by construction | Cached rates for demo dates |
| IKPU code | tasnif.soliq.uz undocumented API / Excel catalogue | Partly | 17 digits; exists in catalogue; in MICE list (list needed) | Local CSV of the ~30 codes the fixtures use |
| Counterparty TIN/VAT status | Didox `utils/info`, soliq.uz "Business without risks" modules, VAT blacklist with CAPTCHA | No | Format only (9 digits) | Skip; mark unchecked |

---

## 8. Recommended libraries and APIs (with licences)

| Need | Choice | Licence | Source |
|---|---|---|---|
| PDF text extraction (.NET) | PdfPig 0.1.16 | Apache-2.0 | [read: NuGet](https://www.nuget.org/packages/PdfPig) |
| QR decode (.NET) | ZXing.Net 0.16.11 + an image binding package | Apache-2.0 | [read: NuGet](https://www.nuget.org/packages/ZXing.Net) (bindings required on .NET Core+; pick one and check its licence) |
| Headless browser for ofd.soliq.uz | Microsoft.Playwright 1.65 (.NET) | permissive (NuGet page: MIT) | [read: NuGet](https://www.nuget.org/packages/Microsoft.Playwright) |
| MRZ | Own check-digit validator + Mrz.Net 0.2.0 or Dissimilis.MrzScanner 1.3.0 | MIT | [read: NuGet](https://www.nuget.org/packages/Mrz.Net) |
| MRZ in browser | `mrz` | MIT | [read: README](https://cdn.jsdelivr.net/npm/mrz@5.0.2/README.md) |
| E-IMZO (mock or real) | `eimzo-sign-vue` / `eimzo-sign-core` | MIT, bundles E-IMZO SDK (its terms not stated) | [read: README](https://unpkg.com/eimzo-sign-vue/README.md) |
| IKPU lookup | `mxik` npm client against the undocumented API | MIT, unofficial | [read](https://github.com/azabroflovski/mxik-js) |
| Didox (optional) | direct REST per section 1, or `didox` SDK | MIT, unofficial | [read](https://github.com/mirzaevoff/didox) |
| PDF generation (the "ready-to-file" bundle) | Playwright HTML→PDF avoids licence questions; QuestPDF Community v3.0 is free under USD 1M revenue, excludes public-sector and publicly traded companies (snippet: [QuestPDF](https://www.questpdf.com/license/community.html)) | see left | |
| Telegram bot | Telegram.Bot (.NET) | MIT (prior) | Local Bot API server lifts the download cap and allows uploads up to 2000 MB [read: [Bot API](https://core.telegram.org/bots/api#getfile)]; standard cap 20 MB download and photo recompression are (prior): ask users to send passports and receipts "as file" |
| Excel | ClosedXML | MIT (prior); avoid EPPlus 5+ (Polyform noncommercial, prior) | |
| LLM extraction | Claude vision/PDF (request limit 32 MB; page limits conflict between 100 and 600 depending on model context, snippet: [Anthropic docs](https://platform.claude.com/docs/en/build-with-claude/pdf-support)) | commercial | Use structured JSON schema + C# recompute |
| FX | cbu.uz JSON | no terms stated | [read](https://cbu.uz/ru/arkhiv-kursov-valyut/veb-masteram/) |

Reference implementation to study (MIT, not to be run blindly): [TashkentFreedom250/vat-bot](https://github.com/TashkentFreedom250/vat-bot), a Telegram receipt-to-VAT bot with the QR → headless browser → JSON pipeline, and [Adilov001/receipt-ocr](https://github.com/Adilov001/receipt-ocr) for OCR + QR reconciliation (its README states component licences, no project licence).

---

## 9. Demo fixtures to prepare (synthetic only)

Use clearly fake entities and a visible "DEMO" watermark. Do not use real TINs, real companies, real passports or real receipts of third parties. Pick TINs that fail any public lookup (assumption: avoid issued ranges); keep one fixed "organizer" (buyer) across all fixtures. All amounts in UZS (sum); invoice USD values in the contract note only.

| # | Fixture | Fields to put in it |
|---|---|---|
| 1 | ЭСФ PDF, venue hire, clean | ESF no/date; contract no/date; seller (name, TIN, VAT code, account, MFO, address); buyer = organizer; 2-3 lines (hall hire, AV equipment, service fee) with 17-digit IKPU, unit, qty, price, VAT 12%, VAT sum, total; operator ID + QR |
| 2 | ЭСФ PDF, hotel accommodation for ~120 pax | 8-12 lines (room types, nights × rate), large sums with spaces/commas, per-line VAT; one line at 0% VAT |
| 3 | ЭСФ PDF with planted errors | VAT 13% on one line; line sum ≠ qty × price; buyer TIN ≠ organizer; duplicate ESF number; expected: each flagged |
| 4 | Cancelled/corrected ЭСФ pair | Original with "отменённый" status and a corrected one; tests duplicate/superseded handling |
| 5 | Fiscal receipt, coffee-break | Receipt URL (`t` `UZ…`, `r`, `c` 14 digits, `s` 12 digits), cached JSON with `tin`, `terminalId`, `paymentNo`, `paymentDate` (DD.MM.YYYY HH:MM:SS), `vatTotal`, `cashTotal`/`cardTotal`, `extraInfo.companyName/address`, 3-5 `paymentDetails` lines |
| 6 | Receipt photo set | The same receipt as a clean photo, a skewed photo, and one with a damaged QR; plus a "venue website" QR receipt (expected: rejected, no tax info) |
| 7 | Bank payment order PDF | No., date, payer (organizer) name/TIN/account/MFO, payee (hotel from #2), amount equal to a part of #2's total, payment purpose code, purpose text "Оплата по счёт-фактуре № … от … по договору № …, в т.ч. НДС 12%", bank "исполнено" stamp |
| 8 | Bank statement XLSX (about 30 rows) | Debits for fixtures 1, 2 (two instalments), 5; unrelated rows; one refund; one FX conversion; date/amount/purpose/counterparty TIN/balance columns; optional MT940 twin |
| 9 | Cost estimate XLSX | Categories (venue, accommodation, catering, transport, interpretation, marketing); plan amount, VAT, ЭСФ number per line; one line without evidence, one over budget; merged cells, Russian + English headers |
| 10 | Event programme DOCX/PDF | 3-day agenda, dates, venue name/address, session times, speakers; one session dated outside the event window |
| 11 | Participant list XLSX (~120 rows) | Latin name, citizenship, passport no., DOB, entry date, entry point/flight, exit date; 5 incomplete rows, 3 duplicates, 2 Uzbek citizens (must be excluded), 1 passport expiring before the event |
| 12 | Passport and entry/exit evidence images | ICAO specimen TD3 (valid check digits) as a clean scan and as a skewed phone photo with glare; one with a single flipped MRZ character (O/0) to test check-digit failure; synthetic entry stamp page; boarding pass; e-visa PDF; hotel registration slip; plus a CBU rate JSON saved for 3 dates (weekday, Saturday, a holiday) |

---

## 10. Hour-1 checks that retire the biggest unknowns

1. Decode the QR on one real ЭСФ PDF (own or partner business) and record the payload.
2. From an Uzbekistan connection, run a Playwright lookup of one public example receipt and save the `new-ofd.soliq.uz/api/payment` JSON as the canonical fixture.
3. Ask Didox's account manager for a `testapi3.didox.uz` partner token (t.me/Didox_account was named in the SDK README).
4. Obtain the annex of Cabinet Resolution No. 373 (application form, MICE IKPU list, upload format).
5. Ask a lawyer whether the passport photo page is "biometric" and whether to host in Uzbekistan.

---

## Sources not reachable or not conclusive
- `api-partners.didox.uz` (HTTP 500), `api.faktura.uz/help` (connection refused), `v2.aab.uz` (no DNS): one alternative tried each, then moved on.
- `ofd.soliq.uz/check?...` returns an SPA shell to a plain fetch; page content, rate limits and terms of use could not be read.
- No official sample ЭСФ (PDF/JSON), no bank-format spec, no vision-LLM MRZ benchmark, no public ЭСФ verification page were found.
