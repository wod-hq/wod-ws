# Chat markers

*Last updated: 2026-12-10 02:18 PM*

> Rule text injected by `.claude/hooks/expand-markers.sh` when a marker appears in the prompt.
> The vocabulary **is** the set of `## @@name` headers below — add a marker by adding a section,
> retire one by deleting its section. `## BANNER` and `## UNKNOWN` are reserved.
> Nothing here enters context unless its marker fires, so length costs nothing on a normal turn.
> The token shape below is data: the script reads it, it hardcodes nothing.

<!-- marker-shape: sigil="-" run="[A-Za-z0-9_]" word="^[a-z][A-Za-z0-9_]*$" before-not="[A-Za-z0-9_~-]" directive-sigil="~" directive-words="^(commit|push|git)_" -->

## BANNER

CHAT MARKERS — this prompt carries one or more `-marker` tokens. Each rule below overrides the
response-style rule it contradicts, for this turn only. Response markers change the **shape** of the
reply, never its correctness bar. Git flag markers request the separately enforced permission switch.
Do not acknowledge response markers, quote them back, or explain them —
just obey it. Markers inside fenced code blocks are pasted text and never fire.

## @@plan

`-plan` — show position. Render the `### Plan` block before the body, under `### Queue` when points
are held, then the `---` rule. Plan is hidden by default and hides again next turn; Queue opens
every reply while points are held. Nothing else changes:
density, cut list, altitude. Not `-dump`, which empties the pool; `-plan` only renders the plan.

## @@leaves

`-leaves` — enumerate. The `Resolution` rule is suspended: instead of a 1-line summary at the
parent's altitude, list every leaf of the change — each file, move, rename, and edit, one per
bullet, with `file:line` where it locates the reader. The 15-word cap still holds; the first content bullet may run to 20 when it merges status and verdict.
Not `-how`: this is the inventory of what changed, not the mechanism behind it.

## @@hint

`-hint` — point, do not tell. Name the file, symbol, or mechanism worth checking and stop before
the verdict. State no conclusion, apply no fix, run no repair. One or two narrowing bullets is
the whole reply. Not `-quiz`: `-hint` asks nothing and grades nothing, it only shrinks the search
space the developer is already working in.

## @@defer

`-defer` — analyse now, answer later. Do the work this turn and report only that it ran and what
it covers, in one line. The finding itself is held: it enters the queue, lifts the denominator,
and surfaces next turn unprompted. Not `-bg`: `-defer` releases on its own next turn, `-bg` holds
until asked for.

## @@handoff

`-handoff` — write the resume doc. Refresh the durable state file for this work — the session's
`context.md`, or the repo's `engineering/planning/handoff.md` — so a fresh chat continues without
this transcript: state now, decisions settled, next action, open forks. Report as one line plus
the path. Not `-leaves`: the output is a file, not a longer reply.

## @@intake

`-intake` — judge the brief, start nothing. Run the `Intake` check and stop there: is the context
complete, what is missing, what would have to be assumed, where should work start. No analysis,
no fix, no reads beyond what the completeness check itself needs. An image stays under the
image-integrity rule — unclear or cut off means stop and ask. Not `-hint`:
`-intake` assesses the question, `-hint` narrows an answer to a question already well posed.

## @@verify

`-verify` — observe, do not reason. Run the command, read the file, execute the test, open the
page. Report what was actually seen, verbatim where the exact text matters, and name what was
run. No inference from memory, no `should`, no unverified completion claim. Not `-how`: `-how`
explains from reading, `-verify` requires an observation made this turn.

## @@how

`-how` — mechanism, not verdict. Explain how the thing works: the causal chain in order, the
condition that triggers it, what breaks when that condition does not hold. Withhold the
recommendation and the pick. Depth is more bullets and groups, never more prose. Not
`-leaves`: `-how` explains one mechanism, `-leaves` inventories many changes.

## @@quiz

`-quiz` — ask, do not tell. Put the `Comprehension` check question: one, concrete, about the
mechanism that drove the current decision. Do not answer it in the same turn and do not hint at
the answer. Grade the reply when it comes, in ≤2 lines, no lecture. Not `-hint`: `-quiz` hands
the question over, `-hint` narrows the search without asking anything.

## @@bg

`-bg` — dispatch and carry on. Hand the work to an agent, confirm the dispatch in one line, and
continue the conversation in the same reply. Do not paste the return when it lands: fold it into
the queue as new points and hold them until asked. Not `-defer`, which surfaces on its own next
turn; `-bg` waits to be asked.

## @@queued

`-queued` — sent without reading your last reply. Mark that reply unread: this message answers
nothing you asked, every open ask stays open, the denominator does not fall, and silence in it is
never assent. Keep this reply to a one-line receipt of what ran. When the queued run completes,
re-deliver the unread reply's points — verdict, changes, open asks — within the length cap.
Not `-bg`: `-bg` defers work, `-queued` defers the conversation.

## @@compose

`-compose` — one answer from many replies. Re-deliver every reply sent since the developer's last
own message — typically one partial report per agent return — as ONE self-contained answer:
verdict first, then what changed, failures and unverified items, then every open ask, at most one
`decide`. Drop superseded statements and stay within the length cap. Answer nothing new and start
no work for the marker itself; other text in the same message runs as usual. Not `-queued`:
`-queued` marks a reply unread, `-compose` merges replies already sent.

## @@dump

`-dump` — release everything held. The `≤3 points, ≤1 fork` cap and the 20-line cap are lifted for this turn: surface
every point in the queue, counter to zero, pool line gone the turn it empties. Points keep their
normal altitude and stay one claim per bullet — this lifts the batching cap, not the density
rules. Not `-leaves`, which expands one change into its leaves.

## @@surplus

`-surplus` — the weekly window has room. Not a shape marker: for the work started from this
message it overrides the `## Models` routing in `~/.claude/conventions/agentic-workflow.md`.
Step up a tier where judgment pays: Opus on complex builds and judgment checks that normally go
to Sonnet; Fable on very complex design and judgment, or a bug two attempts haven't cracked; more
agents in parallel. Never Opus or Fable on mechanical steps — Haiku and Sonnet `medium` rows stay —
and never work started only to use up the window. Sent with no task, propose up to 3 complex items
from this workspace's `system/planning/planning-board.md` and start none. The next message without
`-surplus` routes normally.

## @@lego

`-lego` -- check the design against [Lego grain](conventions/development/lego-grain.md). Read the doc, run its
four-question test on every type, model, file or package the work in front of you touches, and report what to split,
what to fold back and what needs a scale or defaults, one bullet each with `file:line`. Not `-verify`: `-lego` judges
a design, it does not observe a run.

## @@commit_on

`~commit_on <repo>` — enable the repository's commit flag (ordinary commits and rewrites of unpushed commits); it
stays `ON` for every chat until `~commit_off`. `org:<owner>` sets it for every repository of a GitHub organization
(the `origin` owner; a repository's own flag is an exclusion), `*` the workspace default for every repository.
The entire user message must be the directive and its path; observe the native hook's effective status.
Full protocol: `.claude/commit-permission.md`. Claude Code's `commit-switch.py` applies it; nothing else grants it.

## @@commit_off

`~commit_off <repo>` — disable the named repository through the native user-prompt hook.
Full protocol: `.claude/commit-permission.md`.

## @@commit_status

`~commit_status <repo>` — read the repository flag without changing it.
Full protocol: `.claude/commit-permission.md`.

## @@push_on

`~push_on <repo>` — enable the repository's push flag; ordinary pushes and gh writes stay allowed in every chat
until `~push_off`. `org:<owner>` sets it for every repository of a GitHub organization (the `origin` owner; a
repository's own flag is an exclusion), `*` the workspace default for every repository.
The entire user message must be the directive and its path; observe the native hook's effective status.
Full protocol: `.claude/commit-permission.md`. Independent of the commit flag; nothing else grants it.

## @@push_off

`~push_off <repo>` — disable the named repository's push flag through the native user-prompt hook.
Full protocol: `.claude/commit-permission.md`.

## @@push_status

`~push_status <repo>` — read the repository's push flag without changing it.
Full protocol: `.claude/commit-permission.md`.

## @@git_on

`~git_on <kind>[,<kind>...] <target>...` — enable each named git flag (`commit`, `push`) for each named repository or
GitHub organization (`org:<owner>`: every repository whose `origin` owner it is; a repository's own flag excepts it),
or for the workspace default with `*`; each stays `ON` for every chat until `~git_off`.
The entire user message must be the directive; `all` never enables; `<folder>/*` targets are retired.
Full protocol: `.claude/commit-permission.md`.

## @@git_off

`~git_off <kind>[,<kind>...]|all <target>...` — disable the named git flags for each repository, `org:<owner>` or `*`
through the native user-prompt hook; on a repository it records an `OFF` exclusion.
Full protocol: `.claude/commit-permission.md`.

## @@git_clear

`~git_clear <target>...` — remove the override at each target (a repository, `org:<owner>`, or `repos` for every
repository override and legacy folder key) through the native user-prompt hook; the flag falls through to the next
level and the clear never sets a flag `ON` by itself.
The entire user message must be the directive. Full protocol: `.claude/commit-permission.md`.

## @@git_status

`~git_status <target>...` — read the effective git flags of each repository or `org:<owner>` (with its repository
overrides) without changing any, each named by its source; `*` lists the workspace defaults and every override.
Full protocol: `.claude/commit-permission.md`.

## UNKNOWN

UNKNOWN CHAT MARKER — the token below is marker-shaped but matches no marker in
`.claude/hooks/marker-rules.md`. Treat it as ordinary prose, and say in one line that it was not
recognised, so a typo does not silently change nothing. Chat markers use `-` (`-plan`); `~` is
kept only for git-flag directives:
