#!/bin/zsh
# Waits (up to 10 min) for 3 quiet checks 5 s apart (no other headless Chrome, tests, builds), then runs the command,
# counting 2 s samples in which another headless Chrome ran. Usage: quiet.sh <label> <command...>
label=$1; shift
busy() { pgrep -f -- '--disable-field-trial-config' >/dev/null || pgrep -f 'vitest|vue-tsc|tsc --noEmit|eslint|vite build|capture.mjs' >/dev/null; }
calm=0; n=0
while [ $calm -lt 3 ] && [ $n -lt 120 ]; do if busy; then calm=0; else calm=$((calm + 1)); fi; n=$((n + 1)); sleep 5; done
echo "$(date +%T) start $label quiet=$calm after $((n * 5)) s; uptime: $(uptime)"
"$@" &
me=$!; foreign=0; samples=0
while kill -0 $me 2>/dev/null; do
  f=$(ps -Ao pid,ppid,command | grep -- '--disable-field-trial-config' | grep -v grep | awk -v me="$me" '$2 != me {print $1}' | head -1)
  [[ -n "$f" ]] && foreign=$((foreign + 1)); samples=$((samples + 1)); sleep 2
done
wait $me; rc=$?
echo "$(date +%T) end $label exit $rc foreign-chrome-samples=$foreign/$samples; uptime: $(uptime)"
