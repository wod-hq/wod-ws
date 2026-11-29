#!/bin/zsh
# Supplementary checks after the gate: 79.10 at its own commit (engine 0e90d38 + play e4e1084), the Fallen Star room
# again at HEAD, 77.7 at its own commit (engine 74fd8e5 + play ba3bb9f), and the switches with autoQualitySample.
C=/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/01f46cbe-a128-41c1-acea-61177a10163b/scratchpad/phase1/check-78-80
W=/Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/wow-two-games
EP=engineering/codebase/wow-two-games-engine; PP=engineering/codebase/play.frontend-services
L=$C/logs/supp.log
mk() { # mk <ws> <engine rev> <play rev>
  local ws=$1
  rm -rf $ws; mkdir -p $ws/wow-two-games.engine $ws/wow-two-games.play
  git -C $W/wow-two-games.engine archive $2 $EP | tar -x -C $ws/wow-two-games.engine
  git -C $W/wow-two-games.play archive $3 $PP | tar -x -C $ws/wow-two-games.play
  ln -s $W/wow-two-games.engine/$EP/node_modules $ws/wow-two-games.engine/$EP/node_modules
  ln -s $W/wow-two-games.play/$PP/node_modules $ws/wow-two-games.play/$PP/node_modules
  for a in apps/web apps/room-server packages/content packages/mode-arena; do [ -d $W/wow-two-games.play/$PP/$a/node_modules ] && rsync -a --exclude '.vite*' --exclude '.cache' --exclude '.ck' $W/wow-two-games.play/$PP/$a/node_modules/ $ws/wow-two-games.play/$PP/$a/node_modules/; done
  echo "$(date +%T) $ws = engine $2 + play $3 (git archive)" >> $L
}
cd $C/scripts
mk $C/ws-b 0e90d38 e4e1084
mk $C/ws-c 74fd8e5 ba3bb9f
WS=$C/ws-b node build2.mjs $C/build-b >> $L 2>&1; echo "build-b exit $?" >> $L
WS=$C/ws-c node build2.mjs $C/build-c >> $L 2>&1; echo "build-c exit $?" >> $L
q() { local label=$1; shift; LOAD=4 ./quiet4.sh $label "$@" > $C/logs/$label.log 2>&1; grep -E '^[0-9]{2}:.*(start|end)|^\[' $C/logs/$label.log >> $L; }
q walkroom-b-s1 env BUILD=b I76_BUILD=$C/build-b node walkroom.mjs s1 --seconds 30 --profile
q walkroom-b-fs1 env BUILD=b I76_BUILD=$C/build-b SCENARIO_ID=fallen-star-walk node walkroom.mjs fs1 --room --seconds 20 --profile
q walkroom-fs2 env SCENARIO_ID=fallen-star-walk node walkroom.mjs fs2 --room --seconds 20 --profile
q walkroom-b-r1 env BUILD=b I76_BUILD=$C/build-b node walkroom.mjs r1 --room --seconds 30 --profile
q calls-c env BUILD=c74 I76_BUILD=$C/build-c node calls.mjs
q diag-probe env I76_BUILD=$C/build PROBE=1 node diag.mjs $C/diag-probe.json
echo "$(date +%T) DONE" >> $L
