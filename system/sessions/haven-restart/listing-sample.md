# Listing sample — 500 posts per source

*Started 2026-11-27 by `ian`. Developer: "find the top sources we need, make sure registeries for them fixed and
harvesting locally now, get 500 posts from each source". The sample feeds the schema analysis from the posts' own
fields, with no AI processing.*

## Sources

| Source | Reader | Local posts (`harvest-listing-sample`) | Route to 500 | Status |
|---|---|---|---|---|
| OLX | `olx.ad.v1` | 3,499 | done | ✅ |
| Joymee | `joymee.ad.v1` | 560 | done | ✅ |
| Hata | `hata.ad.v1` | 500 | done; no registry entry yet | ✅ |
| BirBir | `birbir.ad.v1` | 0 | Cloudflare challenge on the catalog (2026-11-27); bot-block access goes to the developer's ChatGPT lane, outside this sample (developer, 2026-11-28) | ⬜ other lane |
| Domtut | `domtut.ad.v1` | not registered | robots.txt answers 403 to our agent (2026-11-27); bot-block access goes to the developer's ChatGPT lane, outside this sample (developer, 2026-11-28) | ⬜ other lane |
| Uybor | `uybor.ad.v1` (`uybor-api@1`) | — | API catalog `limit=20&page=N`: rent 10,102, sale 1,873 (live, 2026-11-27); 27 tests pass; the ad page also has district/street names, seller type and amenities, but the engine follows same-host links only, and uybor.uz's sitemap lists 21 landing pages and no ads (probe, 2026-11-28), so the full post needs a cross-host follow in `packages/Module` | ✅ reader (API only) |
| Realting | `realting.ad.v1` | 1,000 | `?page=N`, 30 cards a page: sale `/tashkent` 10,789, rent `/tashkent/property-to-rent` 4,125 (live, 2026-11-27); rent ads carry no property JSON-LD, so fields read from the page; 29 tests pass | ✅ reader |
| Etagi | `etagi.ad.v1` | 54 | `?page=N`, 30 ads a page from the embedded `var data` state: sale 3,530 (118 pages), rent 74 (3 pages) (live, 2026-11-27, no challenge); 31 tests pass; no publish date (updated-at only); phones in descriptions masked | ⬜ blocked: rent detail pages answered hCaptcha in the sample run (2026-11-27 20:0x UTC); out of the driver at 54 posts; bot-block access goes to the developer's ChatGPT lane |
| Immo | `immo.ad.v1` | 1,070 | `?page=N` to `last_page`: apartments 845 (43 pages of 20, taken from the catalog; ad URLs redirect), complexes 578 (58 pages of 10, own pages) (live, 2026-11-27, no challenge); 29 tests pass; zero prices become null with a warning | ✅ reader |
| Realt24 | `realt24.ad.v1` | 1,000 | `?page=N` (robots allows): rent 638 ads / 43 pages, sale 504 / 34 (live, 2026-11-27); 17 tests pass; phone kept out (`hasPhone` only) | ✅ reader |

Scan of the five new sites: `ian` scratchpad `listing-sites.md` (2026-11-27).

## Steps

1. ✅ Wired the 5 new reader projects (slnx, `sources/Module`, `MarketplaceProfile.cs` site entries); the `listings` profile is step 4
2. ✅ Built the 5 readers: Realt24 17, Realting 29, Uybor 27, Etagi 31, Immo 29 tests pass (2026-11-28)
3. ✅ BirBir and Domtut handed to the developer's ChatGPT lane (2026-11-28); the sample runs on the other 8
4. ✅ Instance `harvest-listing-sample` on 127.0.0.1:18460 (`SCFD.Api`, image `harvest:listing-sample`, AI off); `listings` profile, 17 searches, MaxItems 500; scratch `listing-run/driver.sh` chains discover → harvest per search, up to 6 h (started 2026-11-27 19:41 UTC); Uybor not in it
   - 2026-11-28 01:44 UTC, driver at its 6 h deadline: OLX 3,499 · Realting 1,000 · Immo 720 · Realt24 500 · Hata 415 (harvest still running) · Joymee 381 (discover hit its time limit; a new discover queued 01:45 by scratch `finish.sh`) · Etagi 54 (hCaptcha)
   - 2026-11-28 03:24 UTC, scratch `finish.sh` done: every reachable source at 500+ (local posts column); containers stopped 08:59 UTC by a sweep outside this chat, volume `harvest-listing-sample_sources-database` kept
5. ⬜ Hand the sample to the schema analysis -- the developer picks it up later ("then we'll work later")

## Lanes on the tree

- `w2 - scfd source page ui · ian` owns the fe, `packages/*/Sources/**`, and the Olx and Afisha adapters; it allowed
  edits to `sources/{BirBir,Domtut,Hata}` and `sources/Module/Marketplace` (2026-11-27)
- `ana` owns the container removal
- `w2 - scfd search endpoint`, a Codex (ChatGPT) chat, writes `*/Search/`, the `PostSearch*` tests and probably
  `service/SCFD.RealEstate.Api` and `SCFD.Infrastructure` (developer, 2026-11-28: "one is chatgpt and one is claude");
  it cannot be messaged from here, so the sample runs on `SCFD.Api`, not the half-built real-estate host
