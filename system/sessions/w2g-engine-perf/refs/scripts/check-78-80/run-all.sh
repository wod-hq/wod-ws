#!/bin/zsh
# The exits, one run at a time on the check-78-80 build: each waits through quiet4.sh (1-min load under 4 on 3 checks,
# then no other headless Chrome, tests or builds) and logs uptime at its start and end.
C=/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/01f46cbe-a128-41c1-acea-61177a10163b/scratchpad/phase1/check-78-80
cd $C/scripts; L=$C/logs/runs.log
q() { local label=$1; shift; LOAD=4 ./quiet4.sh $label "$@" > $C/logs/$label.log 2>&1; grep -E 'start|end' $C/logs/$label.log | grep -E '^[0-9]{2}:' >> $L; tail -3 $C/logs/$label.log | grep -v '^[0-9][0-9]:.*end' >> $L; }
q walk78-w1 node walk78.mjs w1
q diag-d1 env I76_BUILD=$C/build node diag.mjs $C/diag-d1.json
q gpu-g1 env I76_BUILD=$C/build VARIANTS=base TIERS=high,medium node gpuiso.mjs $C/gpu-g1.json
q calls-c1 node calls.mjs
q walk79-s1 node walk79.mjs s1
q walk79-r1 node walk79.mjs r1 --room
q walkroom-s1 node walkroom.mjs s1 --seconds 30 --profile
q walkroom-r1 node walkroom.mjs r1 --room --seconds 30 --profile
q walkroom-fs1 env SCENARIO_ID=fallen-star-walk node walkroom.mjs fs1 --room --seconds 20 --profile
q probe-p1 node probe.mjs p1
q gpu-g2 env I76_BUILD=$C/build VARIANTS=base TIERS=high,medium node gpuiso.mjs $C/gpu-g2.json
q diag-d2 env I76_BUILD=$C/build node diag.mjs $C/diag-d2.json
q walk78-w2 node walk78.mjs w2
q cloth ./cloth.sh
echo "$(date +%T) DONE" >> $L
