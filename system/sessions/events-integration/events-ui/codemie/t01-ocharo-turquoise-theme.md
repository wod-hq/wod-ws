# T01 — Ocharo theme: Samarkand Turquoise

*Last updated: 2026-11-20*

Spec for a headless CodeMie run (`codemie-claude`, Sonnet). No human answers mid-run: when this spec does not settle
a choice, stop and end your reply with `QUESTION:`; when finished, end with `DONE:` and the evidence; when a rule
below stops you, end with `BLOCKED:`.

## Goal

Ship the palette the developer picked on 2026-11-20, candidate 4 "Samarkand Turquoise" (dome turquoise with
terracotta), as the fe sdk's `ocharo` theme, light and dark, with the Wheelhouse-style ambient gradient and glass;
release the fe sdk, re-pin Ocharo Platform's frontends and deploy them to dev. Dark mode is full colour (deep teal
surfaces), never black or neutral graphite (developer, 2026-11-20).

## Inputs

Paths are relative to the WoW2 root `~/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws`.

- Mock: `workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/docs/design/palette-2026-11/ocharo-blue-candidates.{html,png}`, column 4
- Theme file: `workbench/wow-two-sdk-beta/wow-two-sdk-beta.fe/engineering/codebase/wow-two-sdk-beta-fe/src/foundation/themes/constants/Authored.ts` -- `ocharoLight` (~:337), `ocharoDark` (~:380), `ocharoAmbient` (~:425), `ocharoGlass` (~:442), `ocharo` (~:470), header comment (~:326)
- Pattern to follow: the `platform` theme in the same file (~:115-161) -- approved values verbatim, the open tokens derived, `validateTheme` on both modes
- Picked values, verbatim (mock token -> meaning):

| Mock token | Light | Dark |
|---|---|---|
| bg (background) | `#f5f1ea` | `#062a35` |
| card | `#fffcf7` | `#0c3a48` |
| fg (foreground) | `#13262d` | `#e9f6f8` |
| muted (muted-foreground) | `#55666c` | `#9fc4cc` |
| border | `#e0d8cb` | `#1b5566` |
| primary | `#0e6a86` | `#7fd6e8` |
| soft (primary-soft) | `#dff0f3` | `#12505f` |
| accent (terracotta) | `#b8532e` | `#f0a07c` |
| onprimary (primary-foreground) | `#ffffff` | `#062a35` |
| glowA (ambient, turquoise) | `#0e6a8616` | `#1aa0b840` |
| glowB (ambient, terracotta) | `#d0703c16` | `#d8784a2a` |
| glass surface | `#fffcf7db` | `#0c3a48e0` |
| glass edge | `#13262d1f` | `#b4eef82e` |
| glass highlight | `#ffffffd9` | `#dcf8fc1f` |
| glass shadow | `0 10px 30px #0e6a861c` | `0 12px 32px #01182259` |

## Rules

- Read first: the fe sdk repo's `CLAUDE.md`; the WoW2 root `CLAUDE.md` § SDK doctrine (SDK change loop, SDK release sync); `~/.claude/conventions/git.md`
- The values above are verbatim. Tokens the mock lacks (muted surface, subtle-foreground, inverse, field, input, border-strong, ring, accent-soft and its foreground, primary-soft-foreground, popover, sidebar, status families) are derived in the same hue family, like the `platform` block does
- A value that fails a `validateTheme` pair moves in lightness only, by the least that clears it, with a trailing comment giving the original -- the file's existing convention
- Rewrite the `ocharo` header comment: Samarkand Turquoise approved 2026-11-20, turquoise primary, terracotta accent, deep-teal dark mode; drop the raspberry and ink history. Update the theme's `tags`
- English only in every string and comment
- Stage explicit paths only; commit messages follow `~/.claude/conventions/git.md` (`feat: …` / `docs: …`, past tense, subject only)

## Steps

1. Edit the five blocks above in `Authored.ts`
2. From the fe sdk workspace root run every gate: `pnpm format:check`, `pnpm lint`, `pnpm typecheck`, `pnpm test` (all vitest projects, browser ones included -- a unit-only run let a browser test failure ship on 2026-11-20), `pnpm build`
3. Version track `wow-two-sdk-beta.fe/engineering/planning/version-track/v0.1/v0.1.md`: add an iteration for the theme; also add the Badge note if missing (labels semibold; the `md` icon stays `size-3.5`)
4. Commit, push `main`, wait for CI's release commit, then `git pull --ff-only`; confirm the version with `npm view @wow-two-beta/fe version` (allow up to 15 min of npm lag)
5. Re-pin `@wow-two-beta/fe` to that version in every Ocharo Platform frontend that depends on it -- find them with `package.json` files under `workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/workbench/ocharo-platform/engineering/codebase/` (not `node_modules`); `pnpm install` from each workspace root; run each workspace's `build`, `typecheck` and `test`
6. Ocharo track `ocharo-platform/engineering/planning/version-track/v0.3/v0.3.md`: add an iteration for the theme switch
7. Commit `ocharo-ws/docs/design/palette-2026-11/` (the two mocks, html and png) in the `ocharo-ws` repo, with a short line in the folder's lead doc if one exists
8. Commit and push `ocharo-platform` `main` -- this deploys dev through Wheelhouse; watch its CI to green (`GH_TOKEN="$(gh auth token -u sulton-max)" gh run watch …` from the repo folder)
9. Dev read-back without a browser: from the dev Events app's served HTML, fetch its JS and CSS assets and confirm they contain `0e6a86`; the dev host comes from `ocharo-platform/engineering/deployment/deployment.md` -- never write it into a doc, commit or report

## Decisions (pre-answered)

| Situation | Do |
|---|---|
| A contrast pair fails | Move lightness minimally, comment the original; do not ask |
| A file you must commit holds changes you did not make | Leave that file uncommitted, finish the rest, name it in `DONE:` |
| A gate fails in code this spec did not touch | Stop that step; `BLOCKED:` with the failing test and its output tail |
| CI release or npm publish is slow | Keep waiting: CI up to 30 min, npm up to 15 min |
| A frontend outside `ocharo-platform` uses the `ocharo` theme (Marketing, Studio) | Leave it; name it in `DONE:` |
| An SDK bug blocks the work | Fix it in the SDK (SDK doctrine), in its own commit, then continue |

## Done when

- `npm view @wow-two-beta/fe version` shows the released version, and its `Authored.ts` holds `#0e6a86`
- Every gate in steps 2 and 5 passed -- quote each command's last lines
- Ocharo Platform frontends pin that version; `ocharo-platform` CI green on the pushed `HEAD`
- Dev assets contain `0e6a86`
- Both track entries and the mock commit exist -- give each commit's short sha

## Never

- Worktrees; force pushes; `git reset --hard`, `checkout --`, `restore`, `stash` on changes you did not make
- Production deploys; edits in `wow-two-sdk-beta.events` or `wow-two-sdk-beta.harvest`
- Printing a secret, or writing a host address, token or password into a file, commit or report
- `gh auth switch`, `login`, `logout`

## Report

End with `DONE:` then at most 10 lines: released version, commit shas per repo, CI run ids, the gate result lines,
the dev asset check, anything left uncommitted.
