#!/usr/bin/env bash
# D10 of the WoD rename (system/sessions/wod-rename/context.md, `## Phase 5 run`): phase 5, the local folder renames.
# Written 2026-12-11 by otto's phase-5 prep; nothing here has been applied.
#
#   rename-folders.sh            dry run (default): prints the plan, the preflight and the follow-ups; changes nothing
#   rename-folders.sh --apply    refuses while the preflight finds a blocker; otherwise renames, deepest first
#
# Run it from a terminal whose cwd is NOT under the old workspace (cd ~ first), after closing every Claude session,
# Claude desktop chat and IDE window on these folders.
#
# What --apply does, in order:
#   1. every `wow-two*` org folder, repo folder and codebase folder under W/workbench, deepest first (repo name from the
#      repo's `origin`; no origin: the mapping rule, flagged), then the org folders, then `wow-two-ws`, then
#      `engineering/wow-two`, each with a plain `mv`
#   2. the `~/.claude/projects` folders whose encoded name starts with an old path (encoding: `/` and `.` become `-`)
#   3. `~/.claude.json`: timestamped backup, then the `projects` keys that start with an old path, through jq into a temp
#      file, then `mv`
# It never touches the git flag store, any settings file, `~/.claude/hooks` or Warp; the follow-ups at the end are the
# developer's.
set -euo pipefail

E=/Users/max/Projects/10x-ws/workbench/career/engineering
OLD_E=$E/wow-two
NEW_E=$E/wod
OLD_W=$OLD_E/wow-two-ws
BENCH=$OLD_W/workbench
ENGINE=$OLD_W/.claude/hooks/commit_permission.py
CLAUDE_JSON=$HOME/.claude.json
PROJECTS=$HOME/.claude/projects
# Codebase folders the mapping renames that are not repos (the others of the mapping row were renamed by their lanes).
CODEBASE_FOLDERS=" wow-two-sdk-beta-be wow-two-sdk-beta-fe wow-two-front-beta-sdk wow-two-sdk-beta-ios wow-two-games-engine "
# Rewrites a path string: every [old,new] pair, in order, replaces an old path prefix that ends at a `/` or the end.
JQ_REMAP='def remap($pairs): reduce $pairs[] as $p (.; if . == $p[0] or startswith($p[0] + "/") then $p[1] + .[($p[0] | length):] else . end);'

APPLY=0
OPS_OLD=(); OPS_NEWNAME=(); OPS_NEW=(); OPS_KIND=(); OPS_WHY=(); OPS_FLAG=()
N=0
DONE=0
PROBLEMS=0
ROWS=
SKIPPED=(); UNMAPPED=(); DISC_PROBLEMS=()
PROJ_OLD=(); PROJ_NEW=(); PROJ_LEFT=()
ENC_OLD=(); ENC_NEW=()
PAIRS='[]'
CJ_CHANGES=
CJ_LOST=0
GIT_NOTES=(); GIT_DIRECTIVES=()

say() { printf '%s\n' "$*"; }
block() { PROBLEMS=$((PROBLEMS + 1)); printf 'BLOCK  %s\n' "$*"; }
ok() { printf 'ok     %s\n' "$*"; }
note() { printf 'note   %s\n' "$*"; }
rel() {
  case $1 in
    "$E") printf 'E' ;;
    "$E"/*) printf 'E/%s' "${1#"$E"/}" ;;
    *) printf '%s' "$1" ;;
  esac
}
fail() {
  printf '\nSTOPPED: %s\n' "$*" >&2
  printf 'Renames done: %s of %s. The tree is partly renamed: do not rerun --apply; hand this output to the orchestrator chat.\n' "$DONE" "$N" >&2
  exit 1
}
usage() {
  cat <<'EOF'
usage: rename-folders.sh [--apply]
  (no flag)  dry run: prints the plan, the preflight and the follow-ups; changes nothing
  --apply    runs the preflight, then renames the folders, the ~/.claude/projects folders and the ~/.claude.json keys
EOF
}

url_repo() { local u=${1%/}; u=${u%.git}; printf '%s' "${u##*[/:]}"; }
url_owner() { local u=${1%/}; u=${u%.git}; u=${u%[/:]*}; printf '%s' "${u##*[/:]}"; }
# wow-two[-x][.rest] -> wod-hq|wod-x[.rest]; fails for any other name.
rule_name() {
  local n=$1 head=$1 tail=
  case $n in *.*) head=${n%%.*}; tail=.${n#*.} ;; esac
  case $head in
    wow-two) head=wod-hq ;;
    wow-two-?*) head=wod-${head#wow-two-} ;;
    *) return 1 ;;
  esac
  printf '%s%s' "$head" "$tail"
}
# Claude Code's project-folder encoding, read from the names in ~/.claude/projects: `/` and `.` become `-`.
enc() { printf '%s' "$1" | tr '/.' '--'; }

add_row() { # old newname kind why flag
  local old=$1 slashes base=${1##*/}
  slashes=${old//[!\/]/}
  local rank
  case $3 in repo | nested) rank=1 ;; org) rank=2 ;; ws) rank=3 ;; *) rank=4 ;; esac
  ROWS="$ROWS$rank|${#slashes}|${#base}|$old|$2|$3|$4|$5
"
}

# "<count> <owner>" lines for the origins of the repos directly inside an org folder.
org_owners() {
  local c url
  find "$1" -mindepth 1 -maxdepth 1 -type d | while IFS= read -r c; do
    [ -e "$c/.git" ] || continue
    url=$(git -C "$c" remote get-url origin 2>/dev/null || true)
    if [ -n "$url" ]; then url_owner "$url"; printf '\n'; fi
  done | LC_ALL=C sort | uniq -c | sed -E 's/^ *//'
}

discover() {
  local found p name parent new why flag rule url owners nown cnt owner
  found=$(find "$BENCH" \( -name node_modules -o -name .git -o -name bin -o -name obj -o -name dist -o -name .venv \) -prune \
    -o \( -type d -o -type l \) -name 'wow-two*' -print | LC_ALL=C sort)
  while IFS= read -r p; do
    [ -n "$p" ] || continue
    name=${p##*/}; parent=${p%/*}
    case $p in */.local/*) SKIPPED+=("$p"); continue ;; esac
    if [ -L "$p" ]; then UNMAPPED+=("$p (a symlink)"); continue; fi
    why=; flag=-
    if [ "$parent" = "$BENCH" ]; then
      if ! new=$(rule_name "$name"); then UNMAPPED+=("$p (org folder name is not wow-two[-x])"); continue; fi
      owners=$(org_owners "$p")
      nown=$(printf '%s' "$owners" | grep -c . || true)
      if [ "$nown" -eq 0 ]; then
        why="no child origin: mapping rule"; flag=NO-ORIGIN
      elif [ "$nown" -gt 1 ]; then
        DISC_PROBLEMS+=("org folder $(rel "$p"): its repos name several owners: $(printf '%s' "$owners" | tr '\n' ' ')")
        why="rule (owners disagree)"
      else
        cnt=${owners%% *}; owner=${owners#* }
        case $owner in wod-*) ;; *) DISC_PROBLEMS+=("org folder $(rel "$p"): origins still name '$owner' (run D2)") ;; esac
        why="GitHub org of its $cnt child origin(s)"
        if [ "$owner" != "$new" ]; then flag=DIFFERS-FROM-RULE; new=$owner; fi
      fi
      add_row "$p" "$new" org "$why" "$flag"
    elif [ -e "$p/.git" ]; then
      rule=; rule=$(rule_name "$name") || true
      url=$(git -C "$p" remote get-url origin 2>/dev/null || true)
      if [ -z "$url" ]; then
        if [ -z "$rule" ]; then UNMAPPED+=("$p (repo without origin and without a rule name)"); continue; fi
        new=$rule; why="no origin: mapping rule"; flag=NO-ORIGIN
      else
        new=$(url_repo "$url")
        case $new in wod-*) ;; *) DISC_PROBLEMS+=("repo $(rel "$p"): origin still names '$new' (run D2)") ;; esac
        why="origin $(url_owner "$url")/$new"
        if [ "$new" != "$rule" ]; then flag=DIFFERS-FROM-RULE; fi
      fi
      add_row "$p" "$new" repo "$why" "$flag"
    else
      case $CODEBASE_FOLDERS in
        *" $name "*)
          new=$(rule_name "$name")
          add_row "$p" "$new" nested "mapping row: codebase folder, not a repo" - ;;
        *) UNMAPPED+=("$p (not a repo, org or mapped codebase folder)") ;;
      esac
    fi
  done <<< "$found"
  # The workspace folder, named after its own origin, and the engineering folder.
  url=$(git -C "$OLD_W" remote get-url origin 2>/dev/null || true)
  new=wod-ws; why="mapping row"; flag=-
  if [ -n "$url" ]; then
    new=$(url_repo "$url"); why="origin $(url_owner "$url")/$new"
    if [ "$new" != "wod-ws" ]; then flag=DIFFERS-FROM-RULE; fi
  else
    flag=NO-ORIGIN
  fi
  add_row "$OLD_W" "$new" ws "$why" "$flag"
  add_row "$OLD_E" wod engineering "mapping row: .../engineering/wow-two/ -> .../engineering/wod/" -
  local row rank_ depth_ blen_ old_ newname_ kind_ why_ flag_
  while IFS='|' read -r rank_ depth_ blen_ old_ newname_ kind_ why_ flag_; do
    [ -n "$old_" ] || continue
    OPS_OLD+=("$old_"); OPS_NEWNAME+=("$newname_"); OPS_NEW+=("${old_%/*}/$newname_")
    OPS_KIND+=("$kind_"); OPS_WHY+=("$why_"); OPS_FLAG+=("$flag_")
  done <<< "$(printf '%s' "$ROWS" | LC_ALL=C sort -t '|' -k1,1n -k2,2nr -k3,3nr -k4,4)"
  N=${#OPS_OLD[@]}
}

# Applies every rename, in order, to an absolute path (the same function the .claude.json rewrite is built from).
translate_path() {
  local p=$1 i
  for ((i = 0; i < N; i++)); do
    if [ "$p" = "${OPS_OLD[i]}" ]; then
      p=${OPS_NEW[i]}
    else
      case $p in "${OPS_OLD[i]}"/*) p=${OPS_NEW[i]}${p#"${OPS_OLD[i]}"} ;; esac
    fi
  done
  printf '%s' "$p"
}

count_kind() {
  local i c=0
  for ((i = 0; i < N; i++)); do
    if [ "${OPS_KIND[i]}" = "$1" ]; then c=$((c + 1)); fi
  done
  printf '%s' "$c"
}

print_plan() {
  local i k m
  say "== Plan: $N folder renames, deepest first   (E = $E)"
  for ((i = 0; i < N; i++)); do
    printf '%3d  %-11s %s\n' "$((i + 1))" "${OPS_KIND[i]}" "$(rel "${OPS_OLD[i]}")"
    printf '     %-11s -> %s   [%s]\n' '' "${OPS_NEWNAME[i]}" "${OPS_WHY[i]}"
    case ${OPS_FLAG[i]} in
      NO-ORIGIN) printf '     %-11s    ** NO ORIGIN: the mapping rule decided this name **\n' '' ;;
      DIFFERS-FROM-RULE) printf '     %-11s    ** origin name differs from the mapping rule; the origin was used **\n' '' ;;
    esac
  done
  say
  say "Totals: $(count_kind repo) repo folders, $(count_kind nested) nested codebase folder(s), $(count_kind org) org folders, 1 workspace folder, 1 engineering folder = $N"
  k=0
  for ((i = 0; i < N; i++)); do
    if [ "${OPS_FLAG[i]}" = NO-ORIGIN ]; then k=$((k + 1)); fi
  done
  say "Flagged NO-ORIGIN (name from the mapping rule): $k"
  m=0
  for ((i = 0; i < N; i++)); do
    case ${OPS_OLD[i]} in "$BENCH"/maxs-projects/* | "$BENCH"/mfts-projects/*) m=$((m + 1)) ;; esac
  done
  say "Repo folders renamed inside maxs-projects/ and mfts-projects/ (their own names stay): $m"
  say
  say "Left alone on purpose:"
  say "  - ${#SKIPPED[@]} folder(s) named wow-two* under a .local/ backup tree (mirrors of old absolute paths, evidence only)"
  for ((i = 0; i < ${#SKIPPED[@]}; i++)); do say "      $(rel "${SKIPPED[i]}")"; done
  say "  - the .github repos inside the org folders keep their name and move with their org folder"
  say
}

plan_projects() {
  local i d n m
  for ((i = 0; i < N; i++)); do ENC_OLD[i]=$(enc "${OPS_OLD[i]}"); ENC_NEW[i]=$(enc "${OPS_NEW[i]}"); done
  [ -d "$PROJECTS" ] || return 0
  for d in "$PROJECTS"/*; do
    [ -d "$d" ] || continue
    n=${d##*/}; m=$n
    for ((i = 0; i < N; i++)); do
      if [ "$m" = "${ENC_OLD[i]}" ] || [ "${m#"${ENC_OLD[i]}"-}" != "$m" ]; then m=${ENC_NEW[i]}${m#"${ENC_OLD[i]}"}; fi
    done
    if [ "$m" != "$n" ]; then
      PROJ_OLD+=("$n"); PROJ_NEW+=("$m")
    else
      case $n in *wow-two*) PROJ_LEFT+=("$n") ;; esac
    fi
  done
}

plan_claude_json() {
  local i
  PAIRS=$(for ((i = 0; i < N; i++)); do printf '%s\t%s\n' "${OPS_OLD[i]}" "${OPS_NEW[i]}"; done \
    | jq -c -R -s 'split("\n") | map(select(length > 0) | split("\t"))')
  [ -f "$CLAUDE_JSON" ] || return 0
  CJ_CHANGES=$(jq -r --argjson pairs "$PAIRS" "$JQ_REMAP"' (.projects // {}) | keys[] | . as $k | ($k | remap($pairs)) as $n | select($n != $k) | $k + "\t" + $n' "$CLAUDE_JSON")
  CJ_LOST=$(jq --argjson pairs "$PAIRS" "$JQ_REMAP"' (.projects // {}) as $p | ($p | length) - ($p | with_entries(.key |= remap($pairs)) | length)' "$CLAUDE_JSON")
}

print_claude_plan() {
  local i k o n
  say "== ~/.claude/projects: ${#PROJ_OLD[@]} folder(s) to rename (encoded path prefix; / and . become -)"
  for ((i = 0; i < ${#PROJ_OLD[@]}; i++)); do say "  ${PROJ_OLD[i]}"; say "    -> ${PROJ_NEW[i]}"; done
  for ((i = 0; i < ${#PROJ_LEFT[@]}; i++)); do
    say "  left alone: ${PROJ_LEFT[i]}   (holds wow-two, but does not start with a renamed path: a /private/tmp scratch session)"
  done
  say
  if [ -f "$CLAUDE_JSON" ]; then
    k=$(printf '%s' "$CJ_CHANGES" | grep -c . || true)
    say "== ~/.claude.json: $k projects key(s) to rewrite (backup ~/.claude.json.bak-<timestamp> first; githubRepoPaths and other keys are not touched)"
    while IFS=$'\t' read -r o n; do
      [ -n "$o" ] || continue
      say "  $(rel "$o")"; say "    -> $(rel "$n")"
    done <<< "$CJ_CHANGES"
  else
    say "== ~/.claude.json: not found, nothing to rewrite"
  fi
  say
}

# Reads the git flags through the engine's own status command (never the store file) and turns them into directives.
plan_git_flags() {
  local out line key rest flags tok kind state tk newpath newkey nw c_state p_state nl=$'\n'
  local both=() c_only=() p_only=() off_lines=() repo_lines=() dflt=() stale=()
  if [ ! -f "$ENGINE" ] || ! command -v python3 >/dev/null 2>&1; then
    GIT_NOTES+=("flag engine or python3 not found: read the flags with ~git_status * before the move and re-enable them by hand")
    return 0
  fi
  out=$(python3 -B "$ENGINE" status --repo '*' 2>&1 || true)
  case $out in
    "GIT FLAGS in "*) ;;
    *) GIT_NOTES+=("the engine did not print an overview (${out:0:120}); read the flags with ~git_status *"); return 0 ;;
  esac
  nw=$(translate_path "$OLD_W")
  while IFS= read -r line; do
    case $line in "- "*) ;; *) continue ;; esac
    rest=${line#- }; key=${rest%%: *}; rest=${rest#*: }
    flags=${rest% (*}
    case $rest in *"(legacy folder, ignored)"*) continue ;; esac
    c_state=; p_state=
    while IFS= read -r tok; do
      kind=${tok%% *}; state=${tok#* }
      case $kind in commit) c_state=$state ;; push) p_state=$state ;; esac
    done <<< "${flags// · /$nl}"
    case $key in
      '* default')
        if [ "$c_state" = ON ] && [ "$p_state" = ON ]; then dflt+=("commit,push")
        elif [ "$c_state" = ON ]; then dflt+=("commit")
        elif [ "$p_state" = ON ]; then dflt+=("push"); fi ;;
      org:wow-two*)
        stale+=("$key (old owner name; no repository has that origin owner any more)") ;;
      org:*)
        if [ "$c_state" = ON ] && [ "$p_state" = ON ]; then both+=("$key")
        elif [ "$c_state" = ON ]; then c_only+=("$key")
        elif [ "$p_state" = ON ]; then p_only+=("$key"); fi
        if [ "$c_state" = OFF ]; then off_lines+=("~git_off commit $key"); fi
        if [ "$p_state" = OFF ]; then off_lines+=("~git_off push $key"); fi ;;
      *)
        newpath=$(translate_path "$OLD_W/$key")
        newkey=${newpath#"$nw"/}
        if [ "$newkey" = "$newpath" ]; then newkey=$key; fi
        for tk in commit push; do
          if [ "$tk" = commit ]; then state=$c_state; else state=$p_state; fi
          if [ "$state" = ON ]; then repo_lines+=("~git_on $tk $newkey")
          elif [ "$state" = OFF ]; then repo_lines+=("~git_off $tk $newkey"); fi
        done
        if [ "$newkey" != "$key" ]; then repo_lines+=("#   ^ was keyed $key"); fi ;;
    esac
  done <<< "$out"
  GIT_DIRECTIVES+=("~git_off all *")
  if [ ${#dflt[@]} -gt 0 ]; then GIT_DIRECTIVES+=("~git_on ${dflt[0]} *"); fi
  if [ ${#both[@]} -gt 0 ]; then GIT_DIRECTIVES+=("~git_on commit,push ${both[*]}"); fi
  if [ ${#c_only[@]} -gt 0 ]; then GIT_DIRECTIVES+=("~git_on commit ${c_only[*]}"); fi
  if [ ${#p_only[@]} -gt 0 ]; then GIT_DIRECTIVES+=("~git_on push ${p_only[*]}"); fi
  local x
  if [ ${#off_lines[@]} -gt 0 ]; then for x in "${off_lines[@]}"; do GIT_DIRECTIVES+=("$x"); done; fi
  if [ ${#repo_lines[@]} -gt 0 ]; then for x in "${repo_lines[@]}"; do GIT_DIRECTIVES+=("$x"); done; fi
  if [ ${#stale[@]} -gt 0 ]; then for x in "${stale[@]}"; do GIT_NOTES+=("stale org key, not re-created: $x"); done; fi
}

cwd_holders() {
  { lsof -a -d cwd +c 0 -Fpcn 2>/dev/null || true; } | awk -v root="$OLD_E" '
    /^p/ { pid = substr($0, 2) }
    /^c/ { cmd = substr($0, 2) }
    /^n/ { n = substr($0, 2); if (n == root || index(n, root "/") == 1) printf "%s\t%s\t%s\n", pid, cmd, n }'
}

preflight() {
  local i t tool dups holders pid cmd cwd
  say "== Preflight"
  for tool in git jq lsof find sort awk; do
    if ! command -v "$tool" >/dev/null 2>&1; then block "missing tool: $tool"; fi
  done
  if ! command -v python3 >/dev/null 2>&1; then note "python3 missing: the git flag readout is skipped"; fi
  for ((i = 0; i < ${#DISC_PROBLEMS[@]}; i++)); do block "${DISC_PROBLEMS[i]}"; done
  for ((i = 0; i < ${#UNMAPPED[@]}; i++)); do block "no mapping for $(rel "${UNMAPPED[i]}")"; done
  for ((i = 0; i < N; i++)); do
    t=${OPS_NEW[i]}
    if [ ! -d "${OPS_OLD[i]}" ]; then block "source is missing: $(rel "${OPS_OLD[i]}")"; fi
    if [ -e "$t" ] || [ -L "$t" ]; then block "target already exists: $(rel "$t")"; fi
  done
  dups=$(printf '%s\n' "${OPS_NEW[@]}" | LC_ALL=C sort | uniq -d)
  if [ -n "$dups" ]; then block "two folders map to one target: $(printf '%s' "$dups" | tr '\n' ' ')"; fi
  holders=$(cwd_holders)
  if [ -n "$holders" ]; then
    # Only Claude chats break on the move: they keep writing transcripts and ~/.claude.json under the old path.
    # Shells and servers follow the moved folder, so they only warn (developer, 2026-12-11).
    local claude_holders other_holders
    claude_holders=$(printf '%s\n' "$holders" | awk -F'\t' 'tolower($2) ~ /claude|disclaimer/')
    other_holders=$(printf '%s\n' "$holders" | awk -F'\t' 'tolower($2) !~ /claude|disclaimer/')
    if [ -n "$claude_holders" ]; then
      block "$(printf '%s\n' "$claude_holders" | grep -c .) Claude process(es) hold a cwd under $(rel "$OLD_E"): close these chats"
      while IFS=$'\t' read -r pid cmd cwd; do
        printf '         pid %-7s %-14s cwd %s\n' "$pid" "$cmd" "$(rel "$cwd")"
      done <<< "$claude_holders"
    else
      ok "no Claude process holds a cwd under $(rel "$OLD_E")"
    fi
    if [ -n "$other_holders" ]; then
      note "$(printf '%s\n' "$other_holders" | grep -c .) other process(es) hold a cwd under $(rel "$OLD_E"); they follow the move -- cd into the new path afterwards"
      while IFS=$'\t' read -r pid cmd cwd; do
        printf '         pid %-7s %-14s cwd %s\n' "$pid" "$cmd" "$(rel "$cwd")"
      done <<< "$other_holders"
    fi
  else
    ok "no process holds a cwd under $(rel "$OLD_E")"
  fi
  for ((i = 0; i < ${#PROJ_NEW[@]}; i++)); do
    if [ -e "$PROJECTS/${PROJ_NEW[i]}" ]; then block "~/.claude/projects target already exists: ${PROJ_NEW[i]}"; fi
  done
  if [ ${#PROJ_NEW[@]} -gt 0 ]; then
    dups=$(printf '%s\n' "${PROJ_NEW[@]}" | LC_ALL=C sort | uniq -d)
    if [ -n "$dups" ]; then block "two ~/.claude/projects folders map to one name"; fi
  fi
  if [ -f "$CLAUDE_JSON" ]; then
    if ! jq -e '.projects | type == "object"' "$CLAUDE_JSON" >/dev/null 2>&1; then
      block "~/.claude.json is not valid JSON with a projects object"
    elif [ "$CJ_LOST" -ne 0 ]; then
      block "~/.claude.json: $CJ_LOST rewritten key(s) would collide with an existing key"
    else
      ok "~/.claude.json parses and its rewrite has no key collision"
    fi
  fi
  if [ "$PROBLEMS" -eq 0 ]; then ok "no blocker"; else say "$PROBLEMS blocker(s)"; fi
  say
}

apply_renames() {
  local i
  say "== Applying $N folder renames"
  for ((i = 0; i < N; i++)); do
    [ -d "${OPS_OLD[i]}" ] || fail "source vanished: ${OPS_OLD[i]}"
    if [ -e "${OPS_NEW[i]}" ] || [ -L "${OPS_NEW[i]}" ]; then fail "target appeared: ${OPS_NEW[i]}"; fi
    printf '%3d/%s mv %s -> %s\n' "$((i + 1))" "$N" "$(rel "${OPS_OLD[i]}")" "${OPS_NEWNAME[i]}"
    mv -- "${OPS_OLD[i]}" "${OPS_NEW[i]}" || fail "mv failed for ${OPS_OLD[i]}"
    DONE=$((i + 1))
  done
  say
}

apply_projects() {
  local i
  say "== Renaming ${#PROJ_OLD[@]} ~/.claude/projects folder(s)"
  for ((i = 0; i < ${#PROJ_OLD[@]}; i++)); do
    mv -- "$PROJECTS/${PROJ_OLD[i]}" "$PROJECTS/${PROJ_NEW[i]}" || fail "could not rename the projects folder ${PROJ_OLD[i]}"
    say "  ${PROJ_OLD[i]} -> ${PROJ_NEW[i]}"
  done
  say
}

apply_claude_json() {
  local bak tmp mode
  [ -f "$CLAUDE_JSON" ] || { say "== ~/.claude.json not found; skipped"; return 0; }
  bak=$CLAUDE_JSON.bak-$(date +%Y%m%d-%H%M%S)
  cp -p "$CLAUDE_JSON" "$bak" || fail "could not back up ~/.claude.json"
  tmp=$(mktemp "$CLAUDE_JSON.tmp.XXXXXX") || fail "could not create a temp file"
  if ! jq --argjson pairs "$PAIRS" "$JQ_REMAP"' .projects |= with_entries(.key |= remap($pairs))' "$CLAUDE_JSON" > "$tmp"; then
    rm -f "$tmp"; fail "jq failed on ~/.claude.json (backup kept at $bak, file untouched)"
  fi
  if ! jq -e --slurpfile o "$CLAUDE_JSON" '(keys == ($o[0] | keys)) and ((.projects | length) == ($o[0].projects | length))' "$tmp" >/dev/null; then
    rm -f "$tmp"; fail "the rewritten ~/.claude.json lost a key (backup kept at $bak, file untouched)"
  fi
  mode=$(stat -f %Lp "$CLAUDE_JSON")
  chmod "$mode" "$tmp"
  mv -- "$tmp" "$CLAUDE_JSON" || fail "could not replace ~/.claude.json (backup at $bak)"
  say "== ~/.claude.json: projects keys rewritten (backup: $bak)"
  say
}

verify() {
  local i missing=0 left nw
  nw=$(translate_path "$OLD_W")
  for ((i = 0; i < N; i++)); do
    if [ ! -d "$(translate_path "${OPS_OLD[i]}")" ]; then missing=$((missing + 1)); printf 'MISSING %s\n' "$(translate_path "${OPS_OLD[i]}")"; fi
  done
  left=$(find "$nw/workbench" \( -name node_modules -o -name .git -o -name bin -o -name obj -o -name dist -o -name .venv -o -name .local \) -prune \
    -o \( -type d -o -type l \) -name 'wow-two*' -print | grep -c . || true)
  say "== Verified: $((N - missing)) of $N renamed folders exist at their new path; wow-two* folders left under the new workbench (outside .local): $left"
  if [ -d "$nw/.git" ]; then
    say "   workspace: $nw  ($(git -C "$nw" rev-parse --abbrev-ref HEAD 2>/dev/null || echo 'git failed'))"
  fi
  say
}

# Live counts for the follow-ups; read-only. $1 = where the workspace is now.
followups() {
  local w=$1 f n a i listing sys=$HOME/Projects/10x-ws/system
  local prune="-name node_modules -o -name .git -o -name bin -o -name obj -o -name dist -o -name .local"
  local prune_repos="-name node_modules -o -name bin -o -name obj -o -name dist -o -name .local"
  say "== Follow-ups (the developer's; this script changes none of them)"
  say
  say "1. Git flags. The store holds the workspace default, \`org:<origin owner>\` overrides (already the wod-* owners) and repo"
  say "   overrides keyed by the folder path \`workbench/{org}/{repo}\`. It also records the workspace's absolute path, so once the"
  say "   workspace moves the engine reads the store as invalid and EVERY flag is OFF -- orgs and the default included -- until a"
  say "   ~git_off directive resets it. In the first chat opened in the new workspace send these as separate messages, in this"
  say "   order (built from the flags read before the move through the engine's status command; # lines are notes, not messages):"
  if [ ${#GIT_DIRECTIVES[@]} -gt 0 ]; then
    for ((i = 0; i < ${#GIT_DIRECTIVES[@]}; i++)); do say "     ${GIT_DIRECTIVES[i]}"; done
  fi
  if [ ${#GIT_NOTES[@]} -gt 0 ]; then
    for ((i = 0; i < ${#GIT_NOTES[@]}; i++)); do say "   note: ${GIT_NOTES[i]}"; done
  fi
  say "   then check with: ~git_status *"
  say
  say "2. ~/.claude/settings.json: $(grep -c 'wow-two' "$HOME/.claude/settings.json" 2>/dev/null || true) line(s) hold 'wow-two' ($(grep -c '/wow-two' "$HOME/.claude/settings.json" 2>/dev/null || true) with '/wow-two'): auto-mode rule text naming wow-two-ws (D9)."
  say "   See: grep -n wow-two ~/.claude/settings.json | cut -c1-120"
  say "   The workspace .git/config sets core.hooksPath to an absolute path under the old workspace. In the developer's own terminal:"
  say "     see it:  grep -n hooksPath '$w/.git/config'"
  say "     fix it:  git -C '$w' config core.hooksPath '$w/.git/hooks'"
  say
  say "3. Warp: ~/.warp holds $(grep -rIF '/wow-two' "$HOME/.warp" 2>/dev/null | wc -l | tr -d ' ') line(s) with /wow-two ($(find "$HOME/.warp/launch_configurations" -type f 2>/dev/null | wc -l | tr -d ' ') launch configuration file(s)); saved tabs reopen at the old path, so re-save them from the new folder."
  say
  say "4. Absolute paths that hold /wow-two (read-only counts, now):"
  listing=$(grep -rIcF '/wow-two' "$sys" 2>/dev/null | grep -v ':0$' || true)
  say "   ~/Projects/10x-ws/system (~/.claude/hooks is a symlink into it): $(printf '%s' "$listing" | grep -c . || true) file(s), $(printf '%s' "$listing" | awk -F: '{s += $NF} END {print s + 0}') line(s); top files:"
  printf '%s\n' "$listing" | sed -E 's/^(.*):([0-9]+)$/\2 \1/' | LC_ALL=C sort -rn | head -8 | sed -E "s#^([0-9]+) $sys/#     \\1  #" || true
  say "   .claude/launch.json under the workspace (lines with the absolute path / with wow-two; the .local backups are not counted):"
  # shellcheck disable=SC2086
  find "$w" \( $prune \) -prune -o -path '*/.claude/launch.json' -type f -print 2>/dev/null \
    | while IFS= read -r f; do
        a=$(grep -c '/engineering/wow-two' "$f" || true); n=$(grep -c 'wow-two' "$f" || true)
        if [ "${n:-0}" -gt 0 ]; then printf '     %s / %s  %s\n' "${a:-0}" "$n" "${f#"$w"/}"; fi
      done
  say "   docker compose files with wow-two or an absolute /Users path (lines; check whether each is a bind mount or a comment):"
  # shellcheck disable=SC2086
  find "$w" \( $prune \) -prune -o -type f \( -name 'docker-compose*.y*ml' -o -name 'compose*.y*ml' \) -print 2>/dev/null \
    | while IFS= read -r f; do
        n=$(grep -c 'wow-two\|/Users/' "$f" || true)
        if [ "${n:-0}" -gt 0 ]; then printf '     %s  %s\n' "$n" "${f#"$w"/}"; fi
      done
  say "   $w/scripts: $(grep -rIlF '/wow-two' "$w/scripts" 2>/dev/null | wc -l | tr -d ' ') file(s) / $(grep -rIF '/wow-two' "$w/scripts" 2>/dev/null | wc -l | tr -d ' ') line(s) with /wow-two; $(grep -rIlF 'wow-two' "$w/scripts" 2>/dev/null | wc -l | tr -d ' ') file(s) / $(grep -rIF 'wow-two' "$w/scripts" 2>/dev/null | wc -l | tr -d ' ') line(s) with wow-two in any form; $(grep -rIF '/engineering/wow-two' "$w/scripts" 2>/dev/null | wc -l | tr -d ' ') with the absolute path"
  say "   files per repo holding the absolute old path /engineering/wow-two (git grep, tracked and unignored files; top 10):"
  # shellcheck disable=SC2086
  { printf '%s\n' "$w"; find "$w/workbench" \( $prune_repos \) -prune -o -name .git \( -type d -o -type f \) -print 2>/dev/null | sed 's#/\.git$##'; } \
    | while IFS= read -r f; do
        if [ "$f" = "$w" ]; then
          n=$({ git -C "$f" grep -I -l -F --untracked --exclude-standard -e '/engineering/wow-two' -- . ':!workbench' 2>/dev/null < /dev/null || true; } | wc -l | tr -d ' ')
          if [ "${n:-0}" -gt 0 ]; then printf '%s %s\n' "$n" "(the workspace repo itself)"; fi
        else
          n=$({ git -C "$f" grep -I -l -F --untracked --exclude-standard -e '/engineering/wow-two' 2>/dev/null < /dev/null || true; } | wc -l | tr -d ' ')
          if [ "${n:-0}" -gt 0 ]; then printf '%s %s\n' "$n" "${f#"$w"/}"; fi
        fi
      done | LC_ALL=C sort -rn | head -10 | sed 's/^/     /' || true
  say
  say "5. Not covered by the script, still holding the old path: Claude desktop session records (~/Library/Application Support/Claude/claude-code-sessions"
  say "   and local-agent-mode-sessions; resuming such a chat starts in a missing folder), claude_desktop_config.json, ccd-session-presets.json,"
  say "   ~/.claude/scheduled-tasks, the githubRepoPaths key of ~/.claude.json, and the recent-project lists of Rider, WebStorm and DataGrip."
  say
}

main() {
  local arg
  for arg in "$@"; do
    case $arg in
      --apply) APPLY=1 ;;
      -h | --help) usage; return 0 ;;
      *) usage >&2; return 2 ;;
    esac
  done
  # No cwd of this script under the workspace; the developer's own terminal is checked by the preflight.
  cd /
  [ -d "$BENCH" ] || { printf 'not found: %s (already renamed?)\n' "$BENCH" >&2; return 2; }
  if [ "$APPLY" -eq 1 ]; then say "rename-folders.sh --apply"; else say "rename-folders.sh DRY RUN (nothing changes without --apply)"; fi
  say "run at $(date '+%Y-%m-%d %H:%M:%S')"
  say
  discover
  print_plan
  plan_projects
  plan_claude_json
  print_claude_plan
  plan_git_flags
  preflight
  if [ "$APPLY" -eq 0 ]; then
    if [ "$PROBLEMS" -gt 0 ]; then
      say "DRY RUN: $PROBLEMS blocker(s); --apply would refuse. Nothing changed."
    else
      say "DRY RUN: preflight clean; --apply would do $N folder renames, ${#PROJ_OLD[@]} projects folder(s) and the ~/.claude.json rewrite. Nothing changed."
    fi
    say
    followups "$OLD_W"
    [ "$PROBLEMS" -eq 0 ] || return 1
    return 0
  fi
  if [ "$PROBLEMS" -gt 0 ]; then
    say "REFUSED: $PROBLEMS blocker(s); nothing was changed. Fix them and run again."
    return 1
  fi
  apply_renames
  apply_projects
  apply_claude_json
  verify
  say "DONE: the workspace is now $(translate_path "$OLD_W")"
  say
  followups "$(translate_path "$OLD_W")"
}

main "$@"
exit $?
