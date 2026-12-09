# check-style — message text + per-workspace config

*Last updated: 2026-12-09 05:36 PM*

> Read by `.claude/hooks/check-style.py`. The script holds no user-facing prose;
> every word it emits comes from a `## section` below.
> Sections are parsed by exact `## name` headers — rename one and the script
> degrades to a bare findings list plus a loud stdout line.
> `header` / `footer` wrap the next turn's verdict; `compose` is the Stop-path
> continuation sent once a turn when mid-turn text was reply-shaped or an open ask
> missed the final block; `asks` heads the open-asks list printed on an event turn.

## header
STYLE CHECK — mechanical measurement of your PREVIOUS reply against `~/.claude/conventions/response-style.md`.
Advisory: nothing was blocked, the reply already shipped. Apply the fix to THIS turn's reply.

## footer
Counting rule: whitespace-separated bullet words; `- ` and status symbols excluded.
The compression floor outranks the cap: keep scope / causality / negation words and run over rather than collapse into a noun stack.
A finding here can be wrong — exemptions the checker cannot see (a verbatim quote, a deliverable) win over its count.

## compose
COMPOSE CHECK — the developer reads only the final block of this turn; it must hold everything he needs to reply.
Write ONE composed final answer now, per `Consolidated answer` in `~/.claude/conventions/response-style.md`:
- `### Queue` first while points are held, then the verdict, what changed, what failed or stays unverified
- then every open ask -- this turn's and each unanswered one from earlier replies, listed below when the hook found any -- re-asked as its one ask line with its values inline (sizes, ids, names, options); a new ask waits while an older one is open
- superseded lines dropped; self-contained, never "see above"; aim 20 lines, cap 25 when carried asks need the room
- no tool calls, no new work, no mention of this check
- when your last message already is that answer, reply only: `- composed: the answer above stands`
From here on, mid-turn text is <=1 line with no `### Queue` / `### Plan`.

## asks
OPEN ASKS (unanswered -- the developer has not replied since you asked): the final block of this turn re-asks each one as its single ask line with the values it needs inline, before any new ask; the reading, example or options that framed it are not repeated unless this turn's result changed them.

## walkthrough-markers
