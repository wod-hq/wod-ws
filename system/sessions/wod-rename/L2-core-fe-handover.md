# L2 core-fe — what consumers must change (for L4–L10)

2026-12-10. Versions are released only when ana relays them; this lists the renames.

## `@wod-beta/fe` (from 0.0.88; was `@wow-two-beta/fe` ≤ 0.0.87)

Full table: `engineering/codebase/wod-sdk-beta-fe/MIGRATION.md` § 0.0.88 in `wod-sdk-beta.fe`.

- Imports: `@wow-two-beta/fe…` → `@wod-beta/fe…`
- `wowTwoEnvelope` → `wodEnvelope`
- Default theme id / class / name: `wow` → `wod`, `theme-wow` → `theme-wod`, `WoW` → `WoD`
- Color-mode storage key `wow-color-mode` → `wod-color-mode` — an app's own pre-paint script must use the new key
- Other default storage keys, channel names and injection-key descriptions: `wow-two.*` → `wod.*`

## `WoDSdkBetaIos` (from tag 0.0.10; was `WoW2SdkBetaIos` ≤ 0.0.9)

Full table: `engineering/codebase/wod-sdk-beta-ios/MIGRATION.md` § 0.0.10.

- `.package(url: "https://github.com/wod-sdk-beta/wod-sdk-beta.ios", …)`, products `WoDIos*`
- `.wow2Theme` → `.wodTheme`; Info.plist keys `WoW2*` → `WoD*`; env vars `WOW2_*` → `WOD_*`

## Folder paths (L10: `scripts/active.sh`, launch configs, docs)

- `wod-sdk-beta.fe`: `engineering/codebase/wow-two-sdk-beta-fe` → `wod-sdk-beta-fe`, `wow-two-front-beta-sdk` → `wod-front-beta-sdk`
- `wod-sdk-beta.ios`: `engineering/codebase/wow-two-sdk-beta-ios` → `wod-sdk-beta-ios`
- A consumer with a local `link:` / `file:` override into those folders must repoint it.
