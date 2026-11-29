#!/bin/zsh
# Typecheck, lint and test at engine 8188de6 and play e4e1084, in the clean snapshots. One log per step in logs/.
C=/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/01f46cbe-a128-41c1-acea-61177a10163b/scratchpad/phase1/check-78-80
E=$C/ws/wow-two-games.engine/engineering/codebase/wow-two-games-engine
P=$C/ws/wow-two-games.play/engineering/codebase/play.frontend-services
L=$C/logs
step() { local name=$1 dir=$2; shift 2; echo "$(date +%T) start $name; uptime $(uptime | sed 's/.*averages: //')" >> $L/checks.log; (cd $dir && "$@") > $L/$name.log 2>&1; local rc=$?; echo "$(date +%T) end $name exit $rc; uptime $(uptime | sed 's/.*averages: //')" >> $L/checks.log; }
step e-tsc $E node node_modules/typescript/bin/tsc --noEmit
step e-lint $E node node_modules/eslint/bin/eslint.js .
step e-test $E node node_modules/vitest/vitest.mjs run
step studio-tsc $E/apps/studio node node_modules/vue-tsc/bin/vue-tsc.js --noEmit
step studio-test $E/apps/studio node node_modules/vitest/vitest.mjs run
step designer-tsc $E/apps/designer node node_modules/vue-tsc/bin/vue-tsc.js --noEmit
step designer-test $E/apps/designer node node_modules/vitest/vitest.mjs run
step web-tsc $P/apps/web node node_modules/vue-tsc/bin/vue-tsc.js --noEmit
step web-lint $P/apps/web node node_modules/eslint/bin/eslint.js .
step web-test $P/apps/web node node_modules/vitest/vitest.mjs run --maxWorkers=2 --minWorkers=1
step room-tsc $P/apps/room-server node node_modules/typescript/bin/tsc --noEmit
step room-lint $P/apps/room-server node node_modules/eslint/bin/eslint.js .
step room-test $P/apps/room-server node node_modules/vitest/vitest.mjs run --maxWorkers=2 --minWorkers=1
step arena-tsc $P/packages/mode-arena node node_modules/typescript/bin/tsc --noEmit
step arena-lint $P/packages/mode-arena node node_modules/eslint/bin/eslint.js .
step arena-test $P/packages/mode-arena node node_modules/vitest/vitest.mjs run --maxWorkers=2 --minWorkers=1
echo DONE >> $L/checks.log
