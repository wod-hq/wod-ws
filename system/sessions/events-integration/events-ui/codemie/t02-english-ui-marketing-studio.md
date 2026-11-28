# T02 — English-only interface in Marketing and Studio

*Last updated: 2026-11-20*

Spec for a headless CodeMie run (`codemie-claude`, Sonnet). No human answers mid-run: when this spec does not settle
a choice, stop and end your reply with `QUESTION:`; when finished, end with `DONE:` and the evidence; when a rule
below stops you, end with `BLOCKED:`.

## Goal

Make the Marketing and Studio interfaces English only, as Ocharo Platform's were on 2026-11-20: the rule in
`ocharo-ws/CLAUDE.md` (Working rules, "Every Ocharo app's interface is English only…") already covers them; their
`CLAUDE.md` files say so, and the developer deferred the code until now.

## Inputs

Paths are relative to `~/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/workbench/`.

- Marketing: `ocharo-marketing/engineering/codebase/ocharo-marketing.frontend-services/` -- `apps/web`, `apps/editorial`, `packages/connect` hold locale code (`i18n`, `uiLocale`, `setLocale`, language pickers)
- Studio: `ocharo-studio/` -- find its frontend; it may have no interface-language switch
- Reference implementation: `ocharo-platform` commits of 2026-11-20 that made Desk, Brand, Catalogue and Events English only (`git -C ocharo-platform log --since=2026-11-19 --oneline -i --grep=english`) -- the UI locale fixed to `en`, stored and browser languages ignored, the language picker removed, `uz` and `ru` tables kept untouched

## Rules

- Read first: each repo's `CLAUDE.md`, `ocharo-ws/CLAUDE.md`, `~/.claude/conventions/git.md`
- Interface only: authored content languages (posts, catalogues, digests, a public page's content locale, `?locale=` reader routes) are content and keep their own settings
- Keep the `uz` and `ru` message tables in the code, untouched; new or changed strings are English
- Hard-coded non-English interface strings become English
- Stage explicit paths only; commit messages follow `~/.claude/conventions/git.md`

## Steps

1. Per app, find where the interface language is chosen (stored choice, browser language, picker, server default)
2. Fix it to `en` and remove the picker, following the reference commits
3. Run each workspace's gates from its root: `build`, `typecheck`, `lint`, `test` (whichever scripts exist)
4. Add an entry to each repo's newest version track under `engineering/planning/version-track/`, if the repo has one
5. Commit per repo; do not push -- Marketing serves public pages, and the developer pushes

## Decisions (pre-answered)

| Situation | Do |
|---|---|
| Studio has no interface-language switch | Change nothing there; say so in `DONE:` |
| Unsure whether a language choice is interface or content | Treat it as content and leave it; list it in `DONE:` |
| A gate fails in code this spec did not touch | Stop that repo; `BLOCKED:` with the failing test and its output tail |
| A file you must commit holds changes you did not make | Leave it uncommitted, finish the rest, name it in `DONE:` |

## Done when

- No interface language picker remains (`grep -rn "LanguagePicker" --include='*.vue' --include='*.ts' --include='*.tsx'` outside `node_modules` finds none, or only content pickers you list)
- Each app starts in English with a stored or browser language set to `uz` or `ru` -- cite the test or code line that proves it
- Every gate passed -- quote each command's last lines; one commit per repo, unpushed

## Never

- Pushing; worktrees; `git reset --hard`, `checkout --`, `restore`, `stash` on changes you did not make
- Deleting the `uz` or `ru` tables; changing authored content
- Printing a secret, or writing a host address, token or password into a file, commit or report

## Report

End with `DONE:` then at most 10 lines: per repo the files changed, the commit sha, the gate result lines, and the
choices you left as content.
