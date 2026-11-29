#!/bin/zsh
# After: build <name> from HEAD + listed files, then trace (debug and probe), GPU x2, profile x2.
T=${0:A:h:h}; cd $T/scripts; name=$1; shift
./mkbuild.sh $name "$@" > $T/logs/build-$name.log 2>&1 || { echo build failed; cat $T/logs/build-$name.log; exit 1; }
I76_BUILD=$T/build-$name ./quiet.sh trace-$name node trace.mjs $T/trace-$name.json > $T/logs/trace-$name.log 2>&1
PROBE=1 I76_BUILD=$T/build-$name ./quiet.sh trace-$name-probe node trace.mjs $T/trace-$name-probe.json > $T/logs/trace-$name-probe.log 2>&1
for n in 1 2; do I76_BUILD=$T/build-$name ./quiet.sh gpu-$name-$n node gpu.mjs $T/gpu-$name-$n.json > $T/logs/gpu-$name-$n.log 2>&1; done
for n in 1 2; do I76_BUILD=$T/build-$name ./quiet.sh profile-$name-$n node profile.mjs $T/profile-$name-$n.json > $T/logs/profile-$name-$n.log 2>&1; done
echo done
