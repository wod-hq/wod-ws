#!/bin/bash
# UserPromptSubmit hook: shared format pulse + local pulse, then chat markers.
# The full ruleset loads once at startup through ~/.claude/CLAUDE.md and survives
# compaction; this per-turn pulse keeps the core rules recent.
#
# HARD RULE -- NO QUOTED PROSE IN THIS FILE.
# Injected text lives in the shared format pulse, local style-pulse.md and style-pulse-event.md.
# Reason: an apostrophe inside an inline `echo '...'` ends the quote -> bash parse error
# -> exit 2, and UserPromptSubmit treats exit 2 as "block the prompt AND erase it".
# Edit the .md, never inline the text back into this script.

# Never exit non-zero: UserPromptSubmit treats exit 2 as "block AND erase the prompt".
# Failure is reported as a loud stdout line instead -- silence would hide a dead hook.
cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || {
  printf 'STYLE HOOK BROKEN: cannot cd to "%s" -- style enforcement OFF this turn.\n' "${CLAUDE_PROJECT_DIR:-.}"
  exit 0
}

input=$(cat)

pulse=.claude/hooks/style-pulse.md
format="$HOME/.claude/conventions/response-format-pulse.md"

if [ -f "$format" ] && [ -f "$pulse" ]; then
  cat "$format"
  cat "$pulse"
else
  printf 'STYLE HOOK BROKEN: missing shared format or local pulse -- style enforcement OFF this turn.\n'
fi

# EVENT TURN: one line appended after the pulse, only when the prompt was opened by an
# agent return, a session note or another automated message. Detection: system-reminder
# blocks are cut first; a prompt of nothing else is an event, and so is any of the
# markers below inside the first 600 characters of what remains. The prompt is read the
# way expand-markers.sh reads it: the `prompt` field of the hook JSON, or the whole raw
# payload when that field is absent. The injected line lives in style-pulse-event.md and
# is NOT part of style-pulse.md, which loads on every turn. Other turns are unchanged.
# A missing event file or a dead python3 prints a loud line and never fails the hook.
# On an event turn the held asks follow (`check-style.py asks`), counted by the reply, never repeated.
event=.claude/hooks/style-pulse-event.md
checker=.claude/hooks/check-style.py
event_markers=('<task-notification' '[SYSTEM NOTIFICATION' '<side-sessions-event' '[Subagent hand-back]' 'Another Claude session sent a message' '<cross-session-message' '<ci-monitor-event' '<scheduled-task')
if hit=$(printf '%s' "$input" | python3 -c 'import json, re, sys
raw = sys.stdin.read()
try:
    data = json.loads(raw)
except ValueError:
    data = None
prompt = data.get("prompt") if isinstance(data, dict) else None
text = prompt if isinstance(prompt, str) else raw
rest = re.sub(r"(?is)<system-reminder\b[^>]*>.*?</system-reminder\s*>", " ", text).strip()
bare = isinstance(prompt, str) and bool(prompt.strip()) and not rest
print("event" if bare or any(m in rest[:600] for m in sys.argv[1:]) else "plain")' "${event_markers[@]}" 2>/dev/null); then
  if [ "$hit" = event ]; then
    if [ -f "$event" ]; then
      cat "$event"
    else
      printf 'STYLE HOOK BROKEN: missing "%s" -- event-turn line OFF this turn.\n' "$event"
    fi
    # Held asks: every ask already shown since the developer's last message, listed after
    # the event line. The wording lives in the `asks` section of check-style.md, never here.
    # The python side prints nothing when no ask is held and never exits non-zero.
    if [ -f "$checker" ]; then
      printf '%s' "$input" | python3 "$checker" asks || printf 'STYLE HOOK BROKEN: open-asks scan failed -- open asks not listed this turn.\n'
    else
      printf 'STYLE HOOK BROKEN: missing "%s" -- open asks not listed this turn.\n' "$checker"
    fi
  fi
else
  printf 'STYLE HOOK BROKEN: event-turn detection failed -- event-turn line OFF this turn.\n'
fi

# Chat markers land LAST, so their rule text outranks the pulse they override.
# Tail-called from here and never wired as a second settings.json entry: matching hooks
# run in parallel with nondeterministic order, and that order is load-bearing.
# The `||` guard plus the child's own `exit 0` keep a broken marker hook from ever
# propagating a non-zero status -- exit 2 here would block AND erase the prompt.
markers=.claude/hooks/expand-markers.sh
if [ -f "$markers" ]; then
  printf '%s' "$input" | bash "$markers" || printf 'MARKER HOOK BROKEN: "%s" failed -- chat markers OFF this turn.\n' "$markers"
fi

exit 0
