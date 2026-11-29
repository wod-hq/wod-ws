#!/bin/zsh
# Session 3 after: build <name> from HEAD + my files (+ the other lane's net files, read-only copies), diag of 12 first
# switches, then GPU high/medium alternating HEAD and <name>, 2 runs each, load-gated.
T=${0:A:h:h}; P=engineering/codebase/wow-two-games-engine; cd $T/scripts; name=$1; shift
OTHER="src/net/SimWorld.ts src/net/index.ts"
./mksnap.sh $name "$@" ${=OTHER} > $T/logs/build-$name.log 2>&1 && SNAP=$T/snap-$name/$P node build.mjs $T/build-$name >> $T/logs/build-$name.log 2>&1 || { echo build failed; tail -5 $T/logs/build-$name.log; exit 1; }
I76_BUILD=$T/build-$name ./quiet.sh diag-$name node diag.mjs $T/diag-$name.json > $T/logs/diag-$name.log 2>&1
[ -n "$NOGPU" ] && { echo diag done; exit 0; }
for n in 1 2; do
  I76_BUILD=$T/build-s3head ./quiet4.sh gpu-s3head-$n node gpu.mjs $T/gpu-s3head-$n.json > $T/logs/gpu-s3head-$n.log 2>&1
  I76_BUILD=$T/build-$name ./quiet.sh gpu-$name-$n node gpu.mjs $T/gpu-$name-$n.json > $T/logs/gpu-$name-$n.log 2>&1
done
echo done
