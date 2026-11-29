#!/bin/zsh
# Usage: run.sh <label> <base> [engine files...]: isolates the engine at base plus files, builds play, runs 2 solo,
# 2 Stillwater room and 2 Fallen Star room walks of 30 s with profiles; logs under logs/.
set -e
D=/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/01f46cbe-a128-41c1-acea-61177a10163b/scratchpad/phase1/simworld
label=$1; base=$2; shift 2
mkdir -p $D/logs
cd $D/scripts
BASE=$base ./isolate.sh $label "$@" > $D/logs/$label.log 2>&1
BUILD=$label node build-iso.mjs >> $D/logs/$label.log 2>&1
for t in s1 s2; do echo "uptime $(uptime)" >> $D/logs/$label.log; BUILD=$label node walkroom.mjs $t --seconds 30 --profile >> $D/logs/$label.log 2>&1 || echo "FAIL $t" >> $D/logs/$label.log; done
for t in r1 r2; do echo "uptime $(uptime)" >> $D/logs/$label.log; BUILD=$label node walkroom.mjs $t --room --seconds 30 --profile >> $D/logs/$label.log 2>&1 || echo "FAIL $t" >> $D/logs/$label.log; done
for t in fs-r1 fs-r2; do echo "uptime $(uptime)" >> $D/logs/$label.log; SCENARIO_ID=fallen-star-walk BUILD=$label node walkroom.mjs $t --room --seconds 20 --profile >> $D/logs/$label.log 2>&1 || echo "FAIL $t" >> $D/logs/$label.log; done
echo DONE >> $D/logs/$label.log
