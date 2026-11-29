#!/bin/zsh
# Waits (up to 20 min) until no other headless Chrome, test run, type check, lint or build is running for two checks
# in a row, then walks the given builds in order. Usage: quiet-walks.sh <tag> <build> [<build> ...]
cd ${0:h}
tag=$1; shift
busy() {
  pgrep -f -- '--disable-field-trial-config' >/dev/null || pgrep -f 'vitest|vue-tsc|tsc --noEmit|eslint|vite build|/i77/scripts/' >/dev/null
}
calm=0; n=0
while [ $calm -lt 2 ] && [ $n -lt 240 ]; do
  if busy; then calm=0; else calm=$((calm + 1)); fi
  n=$((n + 1)); sleep 5
done
echo "quiet after $((n * 5)) s at $(date +%T), load $(uptime | sed 's/.*averages: //')"
for build in "$@"; do
  BUILD=$build node walk.mjs $tag 2>&1 | tail -1 | sed -E 's/spikes>=50 ([0-9]+) \([^)]*\)/spikes>=50 \1/'
done
