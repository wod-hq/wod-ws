#!/usr/bin/env python3
"""Stop + UserPromptSubmit hook: mechanical shape check of Claude's own last reply.

Two modes, dispatched on the payload's hook_event_name:

  Stop              -- measure the reply, write a verdict file; then the compose
                       backstop below. Prints nothing unless that fires.
  UserPromptSubmit  -- read the verdict file, delete it, print it (stdout on this
                       event is appended to the model's context).

Why advisory and not blocking: a Stop hook can only reach the model by continuing
the turn (decision=block / additionalContext / exit 2), which makes Claude emit a
second reply the user also has to read -- the opposite of what the ruleset is
for -- and risks a correction loop. The verdict instead lands before the next
reply is written, which is the only place a style rule can still change anything.

Sizing (`compact` finding, advisory like the bullet cap): the turn-start user row is the
question the reply answers. When its own words -- pasted blocks and system reminders cut --
run COMPACT_WORDS or fewer, hold no DEPTH_CUES substring, and the reply runs past
COMPACT_LINES readable lines, the verdict says so. An event-opened turn, or a question that
cannot be found, skips the check silently; it never reaches the compose backstop.

The one exception is the compose backstop (`Consolidated answer` in the ruleset),
on a turn the developer opened or typed into; any other event turn is never continued.
When text written before a tool call this turn was reply-shaped (a `### Queue` /
`### Plan` block, or more than MIDTURN_LINES lines), the user saw -- or, in the
desktop app, never saw -- superseded replies, and only the final block is read.
There the extra message IS the fix: the hook continues the turn once with
hookSpecificOutput.additionalContext (Claude Code >= 2.1.163; labelled hook
feedback, not a hook error) so Claude writes one composed final answer. At most
once per turn: skipped while stop_hook_active, and latched on the turn's first
row uuid in case that flag ever fails. The measurement still runs on the
continued reply, so the composed answer is the one the verdict judges.

Held asks (event turns hold and mark). Every agent return opens a turn; an ask
already shown since the developer's last message is on screen and is not posted
again. held_asks() reads the transcript backwards to the developer's last message and
returns each ask shown since, once, as first shown. Only a turn's final text (after its
last tool call) counts as shown. Two uses:
  `check-style.py asks`  -- CLI mode, called by style-pulse.sh on an event turn;
                            prints the config's `asks` section plus the first
                            ASK_HEAD_WORDS words of each held ask, and nothing
                            when none is held.
  repeat_findings()      -- advisory verdict lines for an event turn's reply that
                            repeats a held ask or lacks the `open above` marker.

HARD RULE -- NO USER-FACING PROSE IN THIS FILE.
The injected wording and the per-workspace exemption patterns live in
.claude/hooks/check-style.md. Code comments are fine; message text is not.

HARD RULE -- NEVER EXIT NON-ZERO.
UserPromptSubmit treats exit 2 as "block AND erase the prompt", and Stop treats
exit 2 as "block the stop". An internal bug must never do either. Every failure
path reports a loud stdout line and exits 0.
"""

import json
import os
import re
import sys
import tempfile

CAP = 15            # whitespace-separated words per bullet, status excluded
LINE1_CAP = 20      # the first content bullet, which may merge status and verdict
LINE_TARGET = 15    # per-reply aim from the ruleset's `Length` section
LINE_CAP = 20       # hard cap; only complain past this
PLAN_MIN, PLAN_MAX = 4, 6
STATUSES = ("✅", "\U0001f504", "⬜", "✗")
VERBATIM_RUN = 24             # backtick/quote span this long reads as verbatim
MAX_SHOWN = 3                 # never list more than this many over-cap bullets
MIDTURN_LINES = 2             # mid-turn text past this many lines is reply-shaped
TAIL_CAP = 64 * 1024 * 1024   # bytes of transcript searched back for the turn start
TAIL_CHUNK = 1024 * 1024
ASK_MAX = 3                   # asks read from one reply
ASK_CHARS = 300               # one ask, trimmed
ASK_CHILD_MAX = 6             # indented lines kept under an ask
ASK_CHILD_CHARS = 160         # one child line, trimmed
ASK_TOTAL_CHARS = 500         # an ask plus its children, in total
ASK_WORD_MIN = 3              # only words this long count when two asks are compared
ASK_SAME_SHARE = 0.6          # share of the shorter ask's content words both must hold
ASK_SAME_MIN = 2              # below this many content words the whole line must match
# Words any two questions share; dropped before the share is taken.
ASK_STOPWORDS = frozenset((
    "about all also and any are been being both but can could did does done each either for from "
    "had has have her here his how into its just let like may might more most must need neither "
    "nor not now off okay once one only onto other our out over own per same shall she should some "
    "still such than that the their them then there these they this those too under very via want "
    "was were what when where which who whose why will with would yes yet you your").split())
ASK_HEAD_WORDS = 10           # words of a held ask shown in the list, never the whole line
HUMAN_HEAD = 400              # characters of a prompt searched for event markers
COMPACT_WORDS = 25            # a question this short, asking for no depth, wants a compact reply
COMPACT_LINES = 5             # readable reply lines past this answer such a question too long
# Case-insensitive substrings of the developer's own words that ask for depth.
DEPTH_CUES = ("-how", "-leaves", "-dump", "-plan", "-compose", "explain", "analy", "expand",
              "deep", "walk me through", "go over", "all of it", "full list", "in detail", "why")
# A turn-start text opened by one of these was injected by the app, not typed.
INJECTED_HEADS = ("<command-name>", "<local-command", "[Request interrupted", "[Image:")
# A prompt opened by one of these is an event turn, not the developer typing. Used only
# for rows that carry no `origin` tag (older transcripts).
EVENT_MARKERS = ("<task-notification", "[SYSTEM NOTIFICATION", "<side-sessions-event",
                 "[Subagent hand-back]", "Another Claude session sent a message",
                 "<cross-session-message", "<ci-monitor-event", "<scheduled-task")

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, "check-style.md")

BULLET = re.compile(r"^(\s*)([-*+])\s+(.*)$")
FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^\s*#{1,6}\s")
PLAN_HDR = re.compile(r"^\s*#{2,4}\s*Plan\s*$", re.I)
QUEUE_HDR = re.compile(r"^\s*#{2,4}\s*Queue\s*$", re.I)
COUNTER = re.compile(r"^(\d+) / (\d+)(?: \(\+\d+\))? from \S")
# Text the developer pasted or the app injected into a prompt is not his own words.
PASTED = re.compile(r"<pasted_content\b[^>]*>.*?</pasted_content\b[^>]*>", re.S | re.I)
REMINDER = re.compile(r"<system-reminder\b[^>]*>.*?</system-reminder\s*>", re.S | re.I)
ROW_KIND = re.compile(rb'"type"\s*:\s*"(?:user|assistant)"')
ASK_BULLET = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$")
ASK_WORD = re.compile(r"[^\W_]{%d,}" % ASK_WORD_MIN)
# A `?` closing a sentence mid-line; code spans and quoted text are masked before the search.
MID_ASK = re.compile(r"[^\s?]\?[)\]*_]*(?=\s|$)")
QUOTED_SPAN = re.compile(r"`[^`]*`|\"[^\"]*\"|“[^”]*”")
HELD_MARKER = re.compile(r"·[^\n]*\bopen above\b", re.I)
# The question a Queue counter line names; `open: none ...` names no question.
OPEN_TEXT = re.compile(r"\bopen:\s*(?!\s|(?:none|nothing)\b|[-—–]+\s*$)(.*\S)", re.I)
LONG_RUN = re.compile(
    r"`[^`]{%d,}`|\"[^\"]{%d,}\"|'[^']{%d,}'|“[^”]{%d,}”"
    % (VERBATIM_RUN, VERBATIM_RUN, VERBATIM_RUN, VERBATIM_RUN)
)


# ---------------------------------------------------------------- config

def load_config():
    """Parse check-style.md into {section: [lines]}. Missing file is survivable."""
    sections, key = {}, None
    try:
        with open(CONFIG, encoding="utf-8") as fh:
            for raw in fh:
                line = raw.rstrip("\n")
                m = re.match(r"^##\s+([a-z0-9-]+)\s*$", line)
                if m:
                    key = m.group(1)
                    sections[key] = []
                elif key is not None:
                    sections[key].append(line)
    except OSError:
        return {}
    return {k: [x for x in v if x.strip()] for k, v in sections.items()}


def walkthrough_patterns(cfg):
    out = []
    for pat in cfg.get("walkthrough-markers", []):
        try:
            out.append(re.compile(pat))
        except re.error:
            continue
    return out


# ---------------------------------------------------------------- scanning

def classify(lines):
    """Return per-line flags: in_fence, is_table, is_quote."""
    in_fence = False
    flags = []
    for line in lines:
        if FENCE.match(line):
            flags.append((True, False, False))
            in_fence = not in_fence
            continue
        stripped = line.lstrip()
        flags.append((in_fence, stripped.startswith("|"), stripped.startswith(">")))
    return flags


def bullet_text(line):
    m = BULLET.match(line)
    return m.group(3) if m else None


def exempt_bullet(text):
    """Exemptions from the cap, stated in the ruleset. Bias hard toward silence."""
    if LONG_RUN.search(text):      # verbatim quote / error string / long identifier
        return True
    return False


def first_content_bullet(lines, flags, blocks=()):
    """Index of the reply's first top-level bullet outside the given (start, end) blocks."""
    for i, (line, (fence, table, quote)) in enumerate(zip(lines, flags)):
        if fence or table or quote or any(s <= i < e for s, e in blocks):
            continue
        m = BULLET.match(line)
        if m and not m.group(1):
            return i
    return None


def over_cap(lines, flags, skip=(), first=None):
    hits = []
    for i, (line, (fence, table, quote)) in enumerate(zip(lines, flags), start=1):
        if fence or table or quote or (i - 1) in skip:
            continue
        text = bullet_text(line)
        if text is None:
            continue
        text = text.rstrip()
        words = text.split()
        if words and words[0] in STATUSES:
            words = words[1:]
        cap = LINE1_CAP if (i - 1) == first else CAP
        if len(words) <= cap or exempt_bullet(text):
            continue
        hits.append((i, len(words), text))
    return hits


def heading_block(lines, flags, header):
    """Return (start, end, [(index, bullet_text)]) for a `### X` block, or (None, None, []).

    The block runs from its header to the next heading or `---` rule; `end` is the
    index of that boundary, or len(lines) when the block closes the reply.
    """
    start = None
    for i, (line, (fence, _t, _q)) in enumerate(zip(lines, flags)):
        if fence:
            continue
        if header.match(line):
            start = i
            break
    if start is None:
        return None, None, []
    bullets, end = [], len(lines)
    for i in range(start + 1, len(lines)):
        line = lines[i]
        if HEADING.match(line) or line.strip().startswith("---"):
            end = i
            break
        text = bullet_text(line)
        if text is not None:
            bullets.append((i, text.rstrip()))
    return start, end, bullets


def plan_block(lines, flags):
    """Return (start_index, bullet_texts) for the ### Plan block, or (None, [])."""
    start, _end, bullets = heading_block(lines, flags, PLAN_HDR)
    return start, [t for _i, t in bullets]


def queue_findings(lines, flags):
    """Shape of a rendered ### Queue block, plus the line indices its counters occupy.

    Its absence is never a finding: whether points are held is invisible here.
    """
    start, end, bullets = heading_block(lines, flags, QUEUE_HDR)
    if start is None:
        return [], set()
    findings = []
    if not bullets:
        findings.append("`### Queue`: empty block (rule: render only while points are held)")
    counters = [(i, COUNTER.match(t)) for i, t in bullets]
    bad = [i for i, m in counters if m is None]
    if bad:
        findings.append("`### Queue`: %d line(s) not `{remaining} / {total} from {pool}`" % len(bad))
    if any(m and m.group(1) == "0" for _i, m in counters):
        findings.append("`### Queue`: a pool at 0 rendered (rule: drop it the turn it empties)")
    before = [l for l in lines[:start] if l.strip()]
    if before:
        findings.append("`### Queue`: not the reply's first block (%d line(s) precede it)" % len(before))
    # On a `-plan` turn the Plan block sits between the Queue and the rule.
    if end < len(lines) and PLAN_HDR.match(lines[end]):
        _s, end, _b = heading_block(lines, flags, PLAN_HDR)
    rest = [l for l in lines[end:] if l.strip()]
    if rest and not rest[0].strip().startswith("---"):
        findings.append("`### Queue`: no `---` rule between it and the body")
    return findings, {i for i, m in counters if m is not None}


def unbulleted_lines(lines, flags):
    """Find chat text outside bullets or approved structural Markdown."""
    hits = []
    for i, (line, (fence, table, quote)) in enumerate(zip(lines, flags), start=1):
        stripped = line.strip()
        if (not stripped or fence or table or quote or HEADING.match(line)
                or bullet_text(line) is not None or stripped.startswith('---')
                or stripped.startswith('::')):
            continue
        hits.append((i, stripped))
    return hits


def nested_lines(lines, flags):
    """1-based numbers of indented bullets outside fences, tables and quotes."""
    hits = []
    for i, (line, (fence, table, quote)) in enumerate(zip(lines, flags), start=1):
        m = BULLET.match(line)
        if m and m.group(1) and not (fence or table or quote):
            hits.append(i)
    return hits


# ---------------------------------------------------------------- verdict

def compact_finding(question, line_count):
    """The `compact` finding, or "" when the reply fits the question.

    `question` is the developer's own text (pasted and injected blocks already out). The
    finding is advisory like every other one here: it only joins the verdict file.
    """
    words = len(question.split())
    if words > COMPACT_WORDS or line_count <= COMPACT_LINES:
        return ""
    low = question.lower()
    if any(cue in low for cue in DEPTH_CUES):
        return ""
    return ("compact: the question ran %d words and asked for no depth; the reply ran %d lines "
            "-- default 1-3" % (words, line_count))


def measure(reply, cfg, question=None):
    """Findings for one reply. `question` is a callable returning the developer's own
    words the reply answers, or None to skip the compact check; it is called only
    when the reply is long enough for the check to matter."""
    lines = reply.split("\n")
    flags = classify(lines)
    # A table row is denser than the bullets it replaces, and a `---` rule is free.
    # Counting either against the reading-cost cap punishes the sanctioned format.
    readable = [l for l, (f, t, _q) in zip(lines, flags)
                if l.strip() and not f and not t and not l.strip().startswith("---")]

    walkthrough = any(p.search(reply) for p in walkthrough_patterns(cfg))

    findings = []

    # A counter line is a fixed format, exempt from the word cap like a table cell.
    queue, counters = queue_findings(lines, flags)

    # A walkthrough turn is exempt from the bullet cap and the line cap by name,
    # "on the same ground as a deliverable". Skip the shape checks, keep the
    # structural ones -- those the ruleset never exempts.
    # Line 1 may run to LINE1_CAP when it merges status and verdict. Queue counters and
    # Plan bullets sit above the body, so the first bullet outside them is line 1.
    blocks = [(s, e) for s, e, _b in (heading_block(lines, flags, QUEUE_HDR),
                                      heading_block(lines, flags, PLAN_HDR)) if s is not None]
    first = first_content_bullet(lines, flags, blocks)
    hits = [] if walkthrough else over_cap(lines, flags, counters, first)
    if hits:
        detail = ["  L%d  %d words  %s" % (i, n, t[:120] + "…" if len(t) > 120 else t)
                  for i, n, t in hits[:MAX_SHOWN]]
        more = "" if len(hits) <= MAX_SHOWN else "  (+%d more)" % (len(hits) - MAX_SHOWN)
        findings.append("bullet cap %d words: %d bullet(s) over" % (CAP, len(hits)))
        findings.extend(detail)
        if more:
            findings.append(more)

    # Plan is hidden by default and rendered only on an asked turn, so its absence
    # is never a finding; a rendered block is still held to its shape.
    start, plan_bullets = plan_block(lines, flags)
    if start is not None:
        if not (PLAN_MIN <= len(plan_bullets) <= PLAN_MAX):
            findings.append("`### Plan`: %d bullets (rule: %d-%d)"
                            % (len(plan_bullets), PLAN_MIN, PLAN_MAX))
        bad = [b for b in plan_bullets if not b.lstrip().startswith(STATUSES)]
        if bad:
            findings.append("`### Plan`: %d bullet(s) carry no status from %s"
                            % (len(bad), " ".join(STATUSES)))

    findings.extend(queue)

    if not walkthrough and len(readable) > LINE_CAP:
        findings.append("reply length: %d lines, tables and fences already excluded (aim %d, cap %d)"
                        % (len(readable), LINE_TARGET, LINE_CAP))

    # Sizing to the question: advisory only, never a compose finding. A walkthrough turn is
    # exempt from the line cap by name, so it is exempt here too.
    if question is not None and not walkthrough and len(readable) > COMPACT_LINES:
        text = question()
        found = compact_finding(text, len(readable)) if text else ""
        if found:
            findings.append(found)

    plain = unbulleted_lines(lines, flags)
    if plain and not walkthrough:
        findings.append("chat text outside bullets at line(s): %s" %
                        ', '.join(str(i) for i, _ in plain[:MAX_SHOWN]))

    nested = nested_lines(lines, flags)
    if nested and not walkthrough:
        findings.append("nested bullet(s) at line(s): %s -- name the group with a ### header "
                        "and keep bullets one level" % ', '.join(map(str, nested[:MAX_SHOWN])))

    return findings


# ---------------------------------------------------------------- transcript

def reply_from_transcript(path):
    """Fallback when last_assistant_message is absent. Skips subagent sidechains."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            rows = fh.readlines()
    except OSError:
        return ""
    for raw in reversed(rows[-400:]):
        raw = raw.strip()
        if not raw:
            continue
        try:
            row = json.loads(raw)
        except ValueError:
            continue
        # A JSONL line can legally parse to a bare string / list / number when the
        # path is not a transcript at all. Only a dict is a transcript row.
        if not isinstance(row, dict):
            continue
        if row.get("type") != "assistant" or row.get("isSidechain"):
            continue
        message = row.get("message")
        blocks = message.get("content") if isinstance(message, dict) else None
        if not isinstance(blocks, list):
            continue
        text = "".join(b.get("text", "") for b in blocks
                       if isinstance(b, dict) and b.get("type") == "text")
        if text.strip():
            return text
    return ""


def is_turn_start(row):
    """A user row that starts a model turn: a prompt, a task notification, a resume.

    Tool results, injected meta rows (image notes, skill bodies) and subagent rows
    are mid-turn. Current transcripts tag a turn-starting row with `origin`; rows
    from older versions fall back to "not meta and not only tool results".
    """
    if row.get("type") != "user" or row.get("isSidechain"):
        return False
    if row.get("origin"):
        return True
    if row.get("isMeta"):
        return False
    message = row.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(content, str):
        return bool(content.strip())
    if isinstance(content, list):
        return any(isinstance(b, dict) and b.get("type") != "tool_result" for b in content)
    return False


def parse_row(raw):
    raw = raw.strip()
    if not raw or not (ROW_KIND.search(raw) or b'"queued_command"' in raw):
        return None
    try:
        row = json.loads(raw.decode("utf-8", errors="replace"))
    except ValueError:
        return None
    return row if isinstance(row, dict) else None


def reverse_rows(path):
    """Yield the transcript's user/assistant and queued-message rows newest first.

    Reads backwards in chunks and stops after TAIL_CAP bytes, so a long session costs
    only the bytes the caller walks. An unreadable file just ends the iteration.
    """
    try:
        with open(path, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            pos = fh.tell()
            carry = b""
            spent = 0
            while pos > 0 and spent < TAIL_CAP:
                step = min(TAIL_CHUNK, pos)
                pos -= step
                spent += step
                fh.seek(pos)
                lines = (fh.read(step) + carry).split(b"\n")
                # The first piece may be a partial line until the file start is reached.
                carry = lines.pop(0) if pos > 0 else b""
                for raw in reversed(lines):
                    row = parse_row(raw)
                    if row is not None:
                        yield row
    except OSError:
        return


def current_turn(path):
    """(turn-start row, the turn's later user/assistant rows oldest first).

    Walks the transcript backwards and stops at the turn start, so a long session
    costs one turn's bytes. Returns (None, []) when the file is unreadable or no
    turn start lies within TAIL_CAP bytes -- the caller then stays silent rather
    than guess where the turn began.
    """
    rows = []
    for row in reverse_rows(path):
        if is_turn_start(row):
            rows.reverse()
            return row, rows
        rows.append(row)
    return None, []


def row_text(row):
    """The text of a user row: a plain string or its text blocks joined."""
    message = row.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text") or "" for b in content
                         if isinstance(b, dict) and b.get("type") == "text")
    return ""


def only_reminders(row):
    """True when the row's content is nothing but `<system-reminder>` blocks."""
    message = row.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(content, list) and any(not isinstance(b, dict) or b.get("type") != "text"
                                         for b in content):
        return False
    text = row_text(row)
    return bool(text.strip()) and not REMINDER.sub("", text).strip()


def is_human_prompt(row):
    """True when the developer typed this turn-start row; False for an event turn.

    Current transcripts tag it: origin {"kind": "human"}, versus "peer",
    "task-notification" and the like. A row without a tag is an event when it holds
    only system reminders, else falls back to the event markers in the first
    HUMAN_HEAD characters of its text once the reminders are cut.
    """
    origin = row.get("origin")
    kind = origin.get("kind") if isinstance(origin, dict) else origin
    if kind:
        return kind == "human"
    if only_reminders(row):
        return False
    head = REMINDER.sub(" ", row_text(row)).lstrip()[:HUMAN_HEAD]
    return not any(marker in head for marker in EVENT_MARKERS)


def typed_mid_turn(row):
    """True for a message the developer typed while a turn ran (a `queued_command` row)."""
    queued = row.get("attachment")
    if row.get("type") != "attachment" or row.get("isSidechain") or not isinstance(queued, dict):
        return False
    origin = queued.get("origin")
    kind = origin.get("kind") if isinstance(origin, dict) else origin
    return queued.get("type") == "queued_command" and kind == "human"


def typed_turn(start, rows):
    """True when the developer opened the turn or typed into it."""
    return is_human_prompt(start) or any(typed_mid_turn(row) for row in rows)


def turn_question(transcript_path):
    """The developer's own words that this turn's reply answers, or None to skip the check.

    The turn-start row is the last real user entry: tool results, meta rows and subagent
    rows never start a turn. A turn opened by an event (task notification, agent message,
    session note) is skipped, as is one whose text the app injected or that holds no
    words of his own once pasted blocks and system reminders are cut. Never raises.
    """
    try:
        start = next((r for r in reverse_rows(transcript_path) if is_turn_start(r)), None)
        if start is None or not is_human_prompt(start):
            return None
        text = REMINDER.sub(" ", PASTED.sub(" ", row_text(start))).strip()
        if not text or text.startswith(INJECTED_HEADS):
            return None
        return text
    except Exception:   # noqa: BLE001 -- an unreadable transcript just skips the check
        return None


class Ask(str):
    """One ask line. `children` holds the lines indented under it, never matched;
    `shows` counts the replies that held it."""
    children = ()
    shows = 1


def indent_of(line):
    expanded = line.expandtabs(4)
    return len(expanded) - len(expanded.lstrip())


def child_text(line):
    """A child line without its own bullet marker; a plain text line stays as it is."""
    m = ASK_BULLET.match(line)
    return (m.group(1) if m else line).strip()


def is_question(text):
    """True when a bullet asks: it ends in `?` once trailing spaces and backticks are
    dropped, or a `?` closes a sentence mid-line. A `?` inside a code span, quoted
    text or a URL query never counts mid-line."""
    if text.rstrip(" \t`").endswith("?"):
        return True
    return bool(MID_ASK.search(QUOTED_SPAN.sub("x", text)))


def ask_lines(text):
    """The asks of one reply: up to ASK_MAX, each trimmed to ASK_CHARS.

    An ask is a bullet (`-`, `*`, `+` or numbered) outside a code fence whose text
    asks (is_question()), or a plain line ending in `?` that is no heading or table
    row. Never an ask: a line in the `### Queue` block, a counter line, a `>` quote.
    A reply with no such ask yields what its counter lines name after `open:`.
    The lines under an ask
    that are indented deeper -- up to a blank line, a fence or a line at the ask's
    own indent or less -- are its children: they carry the values the ask needs, so
    they travel with it (ASK_CHILD_MAX lines of ASK_CHILD_CHARS, ASK_TOTAL_CHARS with
    the ask) and are not asks of their own.
    """
    lines = text.split("\n")
    flags = classify(lines)
    queue_start, queue_end, _bullets = heading_block(lines, flags, QUEUE_HDR)
    asks, i = [], 0
    while i < len(lines):
        m = ASK_BULLET.match(lines[i])
        body = (m.group(1) if m else lines[i]).strip()
        queued = queue_start is not None and queue_start < i < queue_end
        if m:
            asking = is_question(body)
        else:
            asking = (not flags[i][1] and not HEADING.match(lines[i])
                      and body.rstrip(" \t`*_").endswith("?"))
        if flags[i][0] or queued or body.startswith(">") or COUNTER.match(body) or not asking:
            i += 1
            continue
        ask = Ask(body[:ASK_CHARS])
        indent = indent_of(lines[i])
        children, budget = [], ASK_TOTAL_CHARS - len(ask)
        i += 1
        while (i < len(lines) and lines[i].strip() and not flags[i][0]
               and indent_of(lines[i]) > indent):
            child = child_text(lines[i])[:ASK_CHILD_CHARS][:max(budget, 0)]
            if child and len(children) < ASK_CHILD_MAX:
                children.append(child)
                budget -= len(child)
            i += 1
        ask.children = children
        asks.append(ask)
    return (asks or open_texts(lines, flags))[:ASK_MAX]


def open_texts(lines, flags):
    """The `open: ...` text of each counter line: the question, never the counter itself."""
    found = []
    for line, (fence, _table, _quote) in zip(lines, flags):
        m = ASK_BULLET.match(line)
        body = (m.group(1) if m else line).strip()
        named = OPEN_TEXT.search(body) if not fence and COUNTER.match(body) else None
        if named:
            found.append(Ask(named.group(1)[:ASK_CHARS]))
    return found


def held_asks(transcript_path, before_uuid=None):
    """Every ask shown since the developer's last message, oldest first, one entry each.

    Walks backwards from the end of the transcript -- or from the rows older than the
    row whose uuid is `before_uuid` -- and stops at the developer's last message, one
    that opened a turn or was typed into it: it answered every ask above it. Event turns
    (agent returns, session notes) are walked through, since nobody answered anything
    there. Text before a turn's last tool call was never on screen for him and is
    skipped, as are sidechain rows. A later reply's re-ask (same_ask()) never replaces an entry: the
    earliest showing is kept and its `shows` count grows. Returns [] when no ask was
    shown or the transcript is unreadable.
    """
    replies = []   # the asks of each text block, newest first
    midturn = False   # a tool call lies between this row and its turn's end
    skipping = before_uuid is not None
    for row in reverse_rows(transcript_path):
        if row.get("isSidechain"):
            continue
        if skipping:
            skipping = row.get("uuid") != before_uuid
            continue
        if typed_mid_turn(row):
            break
        if row.get("type") == "user":
            if is_turn_start(row):
                if is_human_prompt(row):
                    break
                midturn = False
            continue
        if row.get("type") != "assistant":
            continue
        message = row.get("message")
        blocks = message.get("content") if isinstance(message, dict) else None
        if not isinstance(blocks, list):
            continue
        for block in reversed(blocks):
            if not isinstance(block, dict):
                continue
            if (block.get("type") or "").endswith("tool_use"):
                midturn = True
            elif block.get("type") == "text" and not midturn:
                replies.append(ask_lines(block.get("text") or ""))
    held = []
    for asks in reversed(replies):
        # Matched against earlier replies only: two bullets of one reply are two asks.
        earlier = list(held)
        for ask in asks:
            first = next((h for h in earlier if same_ask(h, ask)), None)
            if first is None:
                held.append(ask)
            else:
                first.shows += 1
                earlier.remove(first)
    return held


def words_of(text):
    """Distinct lowercase words of ASK_WORD_MIN+ characters; punctuation and backticks drop out."""
    return set(ASK_WORD.findall(text.lower()))


def same_ask(ask, other):
    """True when two ask lines put one question.

    Stopwords aside, ASK_SAME_SHARE of the shorter line's content words must occur in
    the longer one, so a compressed re-ask and one with new values both count. Under
    ASK_SAME_MIN content words the shorter line's words must all occur in the longer.
    """
    a, b = words_of(ask), words_of(other)
    x, y = a - ASK_STOPWORDS, b - ASK_STOPWORDS
    if ask == other or (x and x == y):
        return True
    shortest = min(len(x), len(y))
    if shortest >= ASK_SAME_MIN:
        return len(x & y) >= ASK_SAME_SHARE * shortest
    short, longer = sorted((a, b), key=len)
    return len(short) >= ASK_SAME_MIN and short <= longer


def ask_head(ask):
    """The first ASK_HEAD_WORDS words of an ask: enough to recognise it, not to re-post it."""
    return " ".join(ask.split()[:ASK_HEAD_WORDS]).rstrip(" ?.,;:")


def midturn_texts(rows):
    """Assistant text closed by a later tool call this turn -- never the final block.

    Text after the last tool call is the final answer (and may not be flushed to
    the transcript yet); it is never returned here.
    """
    closed, pending = [], []
    for row in rows:
        if row.get("type") != "assistant" or row.get("isSidechain"):
            continue
        message = row.get("message")
        blocks = message.get("content") if isinstance(message, dict) else None
        if not isinstance(blocks, list):
            continue
        for block in blocks:
            if not isinstance(block, dict):
                continue
            kind = block.get("type") or ""
            if kind == "text":
                pending.append(block.get("text") or "")
            elif kind.endswith("tool_use"):
                text = "\n".join(pending)
                if text.strip():
                    closed.append(text)
                pending = []
    return closed


def reply_shape(text):
    """(has a Queue/Plan block, readable line count) for one mid-turn text."""
    lines = text.split("\n")
    flags = classify(lines)
    blocks = any(not fence and (QUEUE_HDR.match(l) or PLAN_HDR.match(l))
                 for l, (fence, _t, _q) in zip(lines, flags))
    readable = [l for l, (fence, _t, _q) in zip(lines, flags)
                if l.strip() and not fence and not l.strip().startswith("---")]
    return blocks, len(readable)


def compose_findings(rows):
    """Findings for reply-shaped mid-turn text, or [] when the turn is clean."""
    texts = midturn_texts(rows)
    shapes = [reply_shape(t) for t in texts]
    shaped = [(b, n) for b, n in shapes if b or n > MIDTURN_LINES]
    if not shaped:
        return []
    return ["mid-turn text: %d of %d message(s) before the last tool call were reply-shaped "
            "(`### Queue` / `### Plan` in %d, longest %d lines; rule: <=1 line, no block)"
            % (len(shaped), len(texts), sum(1 for b, _n in shaped if b),
               max(n for _b, n in shaped))]


def verdict_path(session_id):
    return os.path.join(tempfile.gettempdir(), "claude-style-verdict-%s" % session_id)


def latch_path(session_id):
    return os.path.join(tempfile.gettempdir(), "claude-compose-latch-%s" % session_id)


# ---------------------------------------------------------------- modes

def final_reply(payload):
    """The turn's final reply: the payload's last_assistant_message, else the transcript's."""
    reply = payload.get("last_assistant_message")
    reply = reply if isinstance(reply, str) else ""
    if not reply.strip():
        reply = reply_from_transcript(payload.get("transcript_path") or "")
    return reply


def repeat_findings(reply, transcript_path):
    """Findings for an event turn's reply against the asks held before the turn, else [].

    Two slips: an ask line that repeats a held one, and no `open above` marker. An ask
    not shown before is no repeat. Advisory: a turn the developer opened or typed into,
    a turn with nothing held or an unreadable transcript is silent.
    """
    start, rows = current_turn(transcript_path)
    if not start or not start.get("uuid") or typed_turn(start, rows):
        return []
    held = held_asks(transcript_path, before_uuid=start["uuid"])
    if not held:
        return []
    findings = []
    for ask in ask_lines(reply):
        first = next((h for h in held if same_ask(h, ask)), None)
        if first is not None:
            findings.append("event turn: ask re-posted (already shown %d time(s)): %s…"
                            % (first.shows, ask_head(first)))
    if not HELD_MARKER.search(reply):
        findings.append("event turn: %d held ask(s), no `· {n} open above` at the end" % len(held))
    return findings


def write_verdict(payload, cfg):
    """Measure the final reply into the verdict file. Returns a failure line or ""."""
    reply = final_reply(payload)
    if not reply.strip():
        return ""
    transcript = payload.get("transcript_path")
    transcript = transcript if isinstance(transcript, str) else ""
    findings = measure(reply, cfg, (lambda: turn_question(transcript)) if transcript else None)
    if transcript:
        findings += repeat_findings(reply, transcript)
    path = verdict_path(payload.get("session_id") or "global")
    if not findings:
        try:
            os.remove(path)
        except OSError:
            pass
        return ""
    try:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(findings))
    except OSError:
        return "STYLE CHECK BROKEN: cannot write %s -- shape check OFF this turn." % path
    return ""


def compose_context(payload, cfg):
    """The compose backstop's additionalContext, or "" when the turn needs none.

    Fires at most once per turn: never while stop_hook_active (this turn already
    continued from a Stop hook), and never twice for the same turn-start row.
    Never on an event turn the developer did not type into: a continuation there
    posts the reply, asks included, a second time.
    """
    if payload.get("stop_hook_active"):
        return ""
    start, rows = current_turn(payload.get("transcript_path") or "")
    turn_id = start.get("uuid") if start else None
    if not turn_id or not typed_turn(start, rows):
        return ""
    findings = compose_findings(rows)
    if not findings:
        return ""
    latch = latch_path(payload.get("session_id") or "global")
    try:
        with open(latch, encoding="utf-8") as fh:
            if fh.read().strip() == turn_id:
                return ""
    except OSError:
        pass
    message = cfg.get("compose", [])
    if not message:
        print("STYLE CHECK BROKEN: no compose section in %s -- compose backstop OFF this turn."
              % CONFIG)
        return ""
    try:
        with open(latch, "w", encoding="utf-8") as fh:
            fh.write(turn_id)
    except OSError:
        pass   # stop_hook_active still guards the loop; the latch is the second lock
    return "\n".join(message + findings)


def do_stop(payload, cfg):
    # The verdict runs even while stop_hook_active: a continued reply -- the
    # composed answer above all -- is the one the user reads next.
    broken = write_verdict(payload, cfg)
    context = compose_context(payload, cfg)
    if context:
        if broken:
            context += "\n" + broken
        # Stop stdout is parsed as JSON; this object must be the only stdout line.
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "Stop",
                                                 "additionalContext": context}}))
    elif broken:
        print(broken)


def do_prompt(payload, cfg):
    path = verdict_path(payload.get("session_id") or "global")
    try:
        with open(path, encoding="utf-8") as fh:
            body = fh.read().strip()
    except OSError:
        return
    try:
        os.remove(path)
    except OSError:
        pass
    if not body:
        return
    header = cfg.get("header", [])
    footer = cfg.get("footer", [])
    if not header:
        print("STYLE CHECK BROKEN: no header in %s -- emitting bare findings." % CONFIG)
    for line in header:
        print(line)
    print(body)
    for line in footer:
        print(line)


def do_asks(raw, cfg):
    """CLI mode `asks`: print the held asks of the transcript named in the payload.

    Prints the config's `asks` section, then one `- <first words>…` line per ask -- and
    nothing at all when no ask is held. Never raises.
    """
    try:
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            raise ValueError("payload is not an object")
        path = payload.get("transcript_path")
        asks = held_asks(path if isinstance(path, str) else "")
        if not asks:
            return
        heading = cfg.get("asks", [])
        if not heading:
            print("STYLE CHECK BROKEN: no asks section in %s -- held-asks list OFF this turn."
                  % CONFIG)
            return
        print("\n".join(heading + ["- %s…" % ask_head(ask) for ask in asks]))
    except Exception as exc:   # noqa: BLE001 -- a bug here must never wedge a prompt
        print("STYLE CHECK BROKEN: held-asks scan: %s: %s -- held-asks list OFF this turn."
              % (type(exc).__name__, exc))


def main():
    try:
        raw = sys.stdin.read()
    except Exception:
        raw = ""
    if not raw.strip():
        return
    if sys.argv[1:2] == ["asks"]:
        do_asks(raw, load_config())
        return
    try:
        payload = json.loads(raw)
    except ValueError:
        print("STYLE CHECK BROKEN: hook payload is not JSON -- shape check OFF this turn.")
        return
    if not isinstance(payload, dict):
        print("STYLE CHECK BROKEN: hook payload is not an object -- shape check OFF this turn.")
        return
    cfg = load_config()
    event = payload.get("hook_event_name")
    if event == "Stop":
        do_stop(payload, cfg)
    elif event == "UserPromptSubmit":
        do_prompt(payload, cfg)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:   # noqa: BLE001 -- a bug here must never wedge a session
        print("STYLE CHECK BROKEN: %s: %s -- shape check OFF this turn."
              % (type(exc).__name__, exc))
    sys.exit(0)
