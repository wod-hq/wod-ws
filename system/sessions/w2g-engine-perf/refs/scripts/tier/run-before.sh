#!/bin/zsh
# Before: HEAD build, then trace switches, GPU high vs medium x2, load profile x2.
T=${0:A:h:h}; cd $T/scripts
./mkbuild.sh head > $T/logs/build-head.log 2>&1 || { echo build failed; exit 1; }
I76_BUILD=$T/build-head ./quiet.sh trace-head node trace.mjs $T/trace-head.json > $T/logs/trace-head.log 2>&1
for n in 1 2; do I76_BUILD=$T/build-head ./quiet.sh gpu-head-$n node gpu.mjs $T/gpu-head-$n.json > $T/logs/gpu-head-$n.log 2>&1; done
for n in 1 2; do I76_BUILD=$T/build-head ./quiet.sh profile-head-$n node profile.mjs $T/profile-head-$n.json > $T/logs/profile-head-$n.log 2>&1; done
echo done
