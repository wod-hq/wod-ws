#!/bin/zsh
# Engine test counts at the commits whose [x] lines claim one: vitest run in each clean snapshot.
C=/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/01f46cbe-a128-41c1-acea-61177a10163b/scratchpad/phase1/check-78-80
for rev in c55239e adf105d d9b1b49 0e90d38; do
  echo "$(date +%T) start test-$rev; uptime $(uptime | sed 's/.*averages: //')" >> $C/logs/counts.log
  (cd $C/snap-$rev/engineering/codebase/wow-two-games-engine && node node_modules/vitest/vitest.mjs run) > $C/logs/test-$rev.log 2>&1
  echo "$(date +%T) end test-$rev exit $?: $(grep -E '^ +Tests ' $C/logs/test-$rev.log | tr -s ' ')" >> $C/logs/counts.log
done
echo DONE >> $C/logs/counts.log
