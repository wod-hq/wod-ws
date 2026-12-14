# Agentic workflow

*Last updated: 2026-12-14*

> Adds to the main workflow, the shared `~/.claude/conventions/agentic-workflow.md` (agents, forks, lanes, models), loaded in every chat; on a conflict the shared file wins, except § *Confirmed first* in a `Prototype` product.
> How parallel Claude chats / agents share one repo without clobbering each other — lane discipline, no-revert, scope containment.
> Purpose — multiple chats edit the same working tree at once; a wrong "cleanup" silently destroys another lane's uncommitted work.
> Use case — reach for this before spawning agents, before touching a tree you didn't just create, and any time you find unexpected changes.

## One tree, many lanes

- Repos are gitignored independent gits; multiple chats / agents operate on the **same working tree, on a single branch, at the same time**.
- **No worktrees** — don't `git worktree add` per agent. Coordinate by splitting files, not trees (worktree sprawl + duplicate `node_modules` + stale branches outweigh the isolation).
- Split work so concurrent agents touch **disjoint file sets** (different projects / folders / layers). Two agents on one file is the thing to design out, not manage.

---

## Assume existing changes are intentional

- A working tree you didn't just clean is **presumed to hold another lane's in-flight work**. Uncommitted ≠ scratch.
- A change that looks **incomplete, out-of-scope, or "wrong"** is **another agent's lane** or a crashed run mid-task — **not yours to revert**. Assume necessary until the human says otherwise.
- **Never** `git checkout -- .`, `git restore` to the worktree, `git stash`, `git reset --hard`, or delete files to "tidy" changes you didn't author — these silently destroy uncommitted work.
- Found unexpected changes? **Stop and verify with the human** before any destructive op. Provenance by mtime / log is **unreliable** when chats run concurrently (one chat's edit lands inside another's window) — ask, don't infer.

---

## Stay in your lane

- An agent edits **only its assigned files** — state the allowlist in its brief; everything else is read-only to it.
- A build / test failure rooted **outside your lane** → **STOP and report it** as a hand-off; don't "fix" it by editing or deleting another lane's files. A blocked `Api` build because a *library* changed is someone's hand-off, not your repair job.
  - In a `Prototype` product an agent reports a break outside its files with the file and goes on; the chat records
    it as a layer task when the scope's own change caused it → § *Confirmed first*.
  - A writer behind a build gate builds nothing, so it never meets a break mid-run → § *Build gate*.
- Deleting a project, editing a `.sln` / `.csproj`, or rewiring DI is almost never a presentation / frontend lane's job — if your task seems to need it, it's the wrong lane: stop and flag.

---

## Confirmed first

`confirmed-first`: in a `Prototype` product only what the developer named changes; everything else stays as it is,
red or not, and catches up layer by layer, each layer after the ones it references. The product's
[stage](../development/product-stages.md) is the switch. This workspace only.

- `scope`: what the developer named for this change, plus what this section adds to it.
- `gap`: a scope file that misses a decision he set for it, fails its own check, or is unverified.
- `walk`: working this repository's layers that reference a scope, one at a time, until none of its own layer tasks
  is open; `Consumers` tasks never hold it.

### Scope

- must take the scope from the developer's ask -- a shape he set for named code (`update x, y, z`,
  `confirmed - …`) has exactly that code as its scope; a capability he asked for (a feature, a fix) has every file
  it needs added or changed to work, across layers and the repositories he named, listed in one line before the
  first edit.
- must add a file under `### Confirmed files` to the scope only when he names that edit →
  [version track](../planning/version-track/version-track.md#confirmed-files-required).
- must change the scope to its final shape in one step -- adds, renames, retypes and removals together, with no
  `[Obsolete]` shim, alias, or expand → switch callers → contract phases.
- must edit nothing outside the scope except the active version doc, for any reason -- a caller, host, test,
  migration, frontend field, doc, CI file or consumer repository the scope does not hold stays as it is.
- may read whatever crosses the scope, only to decide the scope's own shape.
- must build a generic piece the scope needs and the SDK lacks in the product, generic from the start -- under
  `to-extract/` where the solution has one; it joins the scope, and its extraction goes to the backlog
  ([extract, keep, remove](../development/sdk-extraction.md) § *Decision*).
- must stop a scope whose gap needs a change in something it references -- an earlier layer of this repository, a
  domain repository or the SDK -- and ask the developer in one line to name that change; never start it unnamed.
- must open a new scope for an ask that arrives mid-walk, and resume the walk after it.
- must read any line that edits, builds or tests past the scope, or keeps an old shape alive for callers -- same
  pass, every consumer, keep it green, the whole suite -- as naming a layer task; in a `Prototype` product this
  section outranks it wherever it sits: these conventions and rules, a `CLAUDE.md`, the shared conventions, a
  skill or the product's own docs.

### Order

- must close the scope's gaps first; none of its layer tasks is listed or built while one is open.
- must then list what the rest of the product needs because of the scope as
  [layer tasks](../planning/version-track/version-track.md#layer-tasks-required) in the active version doc, and
  build none of them then.
- must record a break the scope caused outside itself the same way -- never ask about it or repair it before the
  walk reaches its layer.
- must walk the layers that reference the scope one at a time, each before the layers that reference it --
  reference order by the repository's layer tables
  ([domain](../development/repo/structure/domain-structure.md#layers),
  [service](../development/backend/dotnet/shapes/service/architecture/clean/clean.md#layers),
  [frontend](../development/frontend/shapes/app/architecture/architecture.md#layers-required)), never a table's
  row order; then test projects, the HTTP contract with its clients and frontend, docs.
- must place a project no table names right after the last layer it references; a row another repository owns
  (kernel, core) is not walked.
- must state the order in one line when the walk starts, wherever the tables leave two orders open.
- must bring a layer's tasks into that layer's analysis when the walk reaches it, and present the analysis to the
  developer, mechanical tasks included -- what he confirms there is the next scope; no task is built before, and
  no reply asks whether to start the layer.

### Checks

- must scope every check, and every agent brief's `Done when`, to the scope -- its projects' build output filtered
  to the scope's files, and the tests the scope itself holds; never the solution, the full suite or "all tests pass".
- must treat an error located in a file outside the scope as expected -- a layer task, never a failed check.
- must report a scope project that did not compile because a referenced project failed as unverified, never a pass.
- must give each agent a disjoint part of the scope's files as its allowlist -- one of them also the active version
  doc -- and name the rest of the repository in its `Never:` line.
- must name the product's stage and this section in the `Rules:` line of every agent brief.
- must have a fresh `checker` review each scope against its spec before its commit.
- must not run the solution build or the full suite per scope -- they run when the walk ends, in the version's
  `Verification`, and as a publishing repository's own gates.

### Commits

- must commit each scope on its own once it has no open gap, with the layer tasks it produced, whether or not the
  solution builds (developer, 2026-12-14).
- may push those commits under an ON push flag while the solution is red -- except in a repository whose `main` CI
  publishes packages other repositories pin, which pushes only a commit that passes its own gates.
- must say in one line, when a scope first leaves the solution red, that it and its CI stay red until the walk
  ends -- Rider and other chats on the repository see the breaks.

---

## Build gate

`build-gate`: writers that run at once edit the shared tree without building, and one build runs when the last of
them reports; the tree may stay red until then. It applies whenever 2+ writers share a tree; a lone writer runs its
own checks.

- must give each writer a disjoint file allowlist and have it edit the tree directly -- no work copy, no build, no
  test run; it reports `edits done, unverified` with its file list.
- must not stop on a red tree -- a writer builds nothing, so another writer's break never reaches it; § *Stay in your
  lane*'s stop-and-report applies from the gate on.
- must keep the gate closed while its writers are in flight; a writer dispatched after the gate's first report
  joins the next gate.
- must open the gate once the last writer reports: that writer, resumed by `SendMessage`, or a fresh `builder`
  builds the projects the writers changed and runs the tests their files hold, filtered to their files in
  `Prototype` -- the solution and the full suite only outside it.
- must route each failure in a writer's file to that writer, resumed by `SendMessage`, and gate again after its
  fix; the other writers wait.
- must leave a failure in no writer's file to § *Confirmed first* in a `Prototype` product.
- must hand the spec review to a fresh `checker` once no failure located in a writer's file remains.
- must commit only after the gate is green for the writers' files.
- must say in one line, when the gate starts, that the tree stays red until the last writer reports -- Rider and
  other chats on the repo see the breaks.

---

## Handoff docs — write-once, read-once, delete [REQUIRED]

A handoff (`handoff.md`) exists for exactly one purpose: **loading a fresh chat with the context the previous chat is about to lose.** It is a courier, not a record. The version doc and the backlog are the record ([version-track.md](../planning/version-track/version-track.md)).

- must write it only when a chat is ending with work in flight, and only for the chat that picks that work up.
- must not maintain it. A handoff updated turn by turn has become a second plan doc, and it will disagree with the version doc — the numbering drift that produced a phantom "Iteration 7.5" started exactly this way.
- **the chat that loads a handoff owns its disposal.** On load: move anything durable into the version doc, the backlog or the architecture docs (a settled fork, a measured figure, a trap worth keeping), then **delete the file**. Everything else was transport.
- must not let two chats load the same handoff. Once read, it is spent; a second reader is reading a stale snapshot of a tree that has moved.
- must delete it on load when nothing in it is durable — a handoff carrying only what the version doc already says has already done its job, and keeping it guarantees a later reader trusts the older of two records.
- must never cite a handoff as the source of a decision. If a decision only lives there, it was never recorded — move it first.

**Precedence:** version doc > handoff, always. A handoff that contradicts the version doc is wrong by definition, whichever is newer.

Distinguish it from the version-track's **transient iteration plan** (`v{X.Y}/{iter-slug}.md`), which is also delete-when-done but serves the *current* chat's own build, not the next chat's start.

---

## Silent verification

- must run every product check without sound unless the developer asks for sound — automated tests, headless and
  headed browsers, previews, simulators and emulators.
- must launch test browsers muted — Chromium `--mute-audio` in Playwright `launchOptions.args`; Firefox
  `media.volume_scale: "0.0"` in `firefoxUserPrefs`.
- must start a product's own audio (effects, music, speech) muted in test and verification runs — a test default or a
  launch flag, never a code edit made for the run.
- must not play sound from tooling during a run — `say`, `afplay`, terminal bells, OS notification sounds.
- may enable sound only for the run the developer asked for, and must turn it off again after.

---

## Live consoles

- must drive live consoles, Wheelhouse dev and prod included, as the developer does — navigate, read, click, type,
  save, deploy — through Claude in Chrome or the built-in browser; a console step is the agent's, never a handover.
- must not run JavaScript on a tailnet (`*.ts.net`) host: the app asks the developer on every call there, even with
  permissions bypassed. Read the page, find elements, screenshot or zoom instead; JavaScript is fine on localhost.
- must keep subagents' browsers off tailnet hosts, since each of their actions asks the developer; a subagent verifies
  on localhost and hands the live check back to the main session.
- must never type a password, secret or token into a page; the developer enters those.

---

## Manual work

- must do one-time operational work by hand, as the developer would: a data move, an import, a seed or bootstrap
  row, a console step; never write code that runs once (developer, 2026-11-10: "you need to be able to handle any
  manual work yourself - just we don't need to implement code for any one time stuff ( like migrating from sql lite
  to pgsql, but cloning from one server to another is fine - since wheelhouse needs to be able to handle that )").
- must build it as code only when it recurs or is a product's job: moving data between servers is Wheelhouse's, so
  it ships there.
- must hand the developer only what stays theirs: a password, a passkey, a 2FA prompt, a final account-settings
  submit.

---

## Wheelhouse deploys and promotion

- may set settings, run one-offs, deploy and promote every product in Wheelhouse, prod included, without asking
  (developer, 2026-11-03: "this is why claude extension exists - you have full access to all products in wheelhouse,
  even for prod env"); a product reaches prod only on the release that passed on its dev target.
- may promote Wheelhouse's own prod without asking (developer's grant, 2026-10-24): until self-deploy is active,
  dispatch `promote-prod.yml` with an empty release and approve its `prod` environment; after, the prod console's
  Ready to promote with `wheelhouse-prod` typed and a reason.
- must promote only the newest release that succeeded on `wheelhouse-dev`; a rollback waits for the developer's ask.
- must not promote while a Wheelhouse deployment or infrastructure job runs, since the console restarts for about a
  minute.
- must confirm afterwards that prod answers and runs the promoted release, then report the release in one line.
- must treat the dispatch and the approval as GitHub writes, so the repository's push flag stays the switch.
- must expect auto mode to refuse a prod Deploy click (`Production Deploy`) until `~/.claude/settings.json` carries
  the `WoW2 Wheelhouse Deploys` allow rule; until then fill the dialog and hand over that one click.

---

## Fan-out

- must check `list_sessions` for a live chat on a product before spawning an agent on it; a parallel agent collides
  with the developer's own chat.
- must brief agents to stop a server by its port, never `pkill -f` a pattern that kills other lanes' previews.
- must bound a fan-out by machine load, not by the agent count the task allows: 18 agents drove load to ~200 on
  2026-10-20, E2E reruns turned flaky and Docker images filled the VM disk.
- must plan a fan-out around the one human reviewer, the scarce resource: decisions serialize through the developer,
  whatever the agent throughput.

---

## Commit discipline

- must stage, commit and push per [git](../development/repo/version-control/git.md) § *Protocol*; the repository
  git flags decide who commits and who publishes.
- must treat the index as shared — one per repo, not per lane; two agents staging at once produce one index
  holding both.
- must report foreign staged paths and preserve them; the lane check and the unstaging rules are
  [git](../development/repo/version-control/git.md) § *Discipline*.
- must run the empty-index check as its own call and read it before `git add` -- a check chained into the add staged
  docs on top of another lane's 5 staged files, and auto mode then refused the agent's `restore --staged`, so both
  lanes' commits waited for the developer (2026-11-30, SCFD audit docs).
- must flag large uncommitted work in a shared tree for a commit — a later agent or a careless revert can lose it.
- must push a commit that passed its own checks under an ON push flag -- in `Prototype`, § *Confirmed first* names
  the checks and says when a red commit stays local -- without holding it for the developer's code review — he reviews
  code, architecture and docs together only once the product runs stable in prod (developer, 2026-11-30: "we'll get
  everything working and deployed first, iterate dozens of times in prod as well").
- must run commits on a `builder` agent, Sonnet `medium`, never on `haiku-mech` — a `haiku-mech` agent's
  `git -C <repo> commit -m "…"` was blocked by the git guard while the repository's commit flag read `ON`, and a
  `builder` agent's identical command passed, as did the chat's own (2026-11-25, fe SDK, 15 commits); the shared
  routing in `~/.claude/conventions/agentic-workflow.md` § *Delegation tables* says the same.

---

## Release gate (fe SDK)

- lifted (developer, 2026-11-28 evening): Playwright and vitest browser runs are allowed again when a check needs them
  ("can run playwright too if needed, at home now so battery isn't problem"); a pause that morning had stopped them
- must know what each gate mode does: by default it runs natively (`linux/arm64` on Apple Silicon), typecheck, lint
  and format at once, and only the tests the change affects (`vitest related` across all projects, vs
  `git merge-base HEAD origin/main`); `--full-tests` runs the whole suite, `--arch amd64` reproduces CI's exact
  platform (with `--ref` for a red run, which always runs the whole suite), `--plan` prints the plan and runs nothing
- must not make a builder wait on a long run — the full suite, a CI watch or a push-and-watch loop; a builder runs
  targeted tests only, reports, and ends
- must run one gate at a time on the host — `pnpm gate` takes the lock `${TMPDIR:-/tmp}/fe-gate.lock` and a
  second run refuses with the holder's pid
- must have a `checker` run `pnpm gate` in `engineering/codebase/wod-sdk-beta-fe/` once, at medium effort, before
  a push touching the package; the chat pushes only on `GATE PASS step=all`, with any `tests=affected|full|none`,
  never on a `partial=yes` line
- must hand a red run's whole log to ONE agent, from the path in the summary line, and never start a new agent per
  run — each new agent re-reads the same context and the same log
- why: four consecutive red `release-fe` runs (45574221347, 45581132548, 45592858155, 45603146898) cost $11.77 over
  8 agents and about 4.5 hours; each failed on a Linux-only cause the Mac could not show (forced-colors Chromium,
  touch emulation leaving `hover: none`, WebKit timing, the playground smoke at 430x900), and the gate runs those
  locally in Docker (2026-11-25); the command and its options are `wod-sdk-beta.fe`
  `engineering/development/rules.md` § *Pre-push gate*
