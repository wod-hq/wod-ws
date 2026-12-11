# Registry eval, A vs B: state

*Last updated: 2026-12-11, evening (chat `w2 - package registry eval · ian`, packed up for archive)*

Developer's ask, 2026-12-11: "let's eval A for speed - test with 1-3 packages for 1-3 pushes then with a table here for speed stats then we'll decide and move our whole fleet to either A or B based on that".

- A = GitHub Packages, NuGet + npm, org `wod-sdk-beta`
- B = BaGetter + Verdaccio on the Wheelhouse VPS
- `docs/package-registries.md` stays untouched until the developer decides

## Status

- ✅ Timing script written; probes packed; offline self-test passed (NuGet A and B restore, npm install)
- ✅ nuget.org baseline recovered
- ⬜ Blocked: the `sulton-max` token had no `write:packages` / `read:packages`; the developer was asked to run `gh auth refresh -h github.com -s write:packages,read:packages` (`sulton-max` was `gh`'s active account) and has not answered
- ⬜ No push has run, so this eval created no package
- ⬜ A or B: undecided; fleet-move plan only if the developer asks

## Resume

Script copy: `ian-registry-eval/eval.py` beside this file. It writes next to itself, so copy it into a fresh scratchpad folder first (the original folder `/private/tmp/claude-501/s/903715223554/scratchpad/registry-eval/` is temp and may be cleared).

```bash
python3 eval.py prepare
```

```bash
GH_PKG_TOKEN="$(gh auth token -u sulton-max)" python3 eval.py preflight
```

```bash
GH_PKG_TOKEN="$(gh auth token -u sulton-max)" python3 eval.py run
```

- `preflight` stops if the scope is still missing; `run` goes in the background and prints the table
- Probes it publishes, for the developer to delete later: `WoD.Eval.Probe.A`, `WoD.Eval.Probe.B`, `@wod-sdk-beta/eval-probe`, versions `0.0.1`-`0.0.3`
- Untested: that GitHub Packages accepts the `gh` OAuth token (its docs name a classic PAT)
- Untested: that it accepts a NuGet push with no `RepositoryUrl`

## nuget.org baseline

`wod-sdk-beta.be` run `48724988138`, version `11.0.11-beta`, 2026-12-11; t0 = end of the publish step.

| Point | UTC | After t0 |
|---|---|---|
| publish step ends (t0) | 06:05:44 | 0 |
| first of 8 packages downloadable (CI polled every ~15 s) | 06:09:38 | 3m54s |
| `wod.sdk.beta.be` listed in flat container (`Last-Modified`) | 06:10:34 | 4m50s |
| all 8 packages downloadable (CI verify step) | 06:11:41 | 5m57s |

No clean restore was timed for this baseline.
