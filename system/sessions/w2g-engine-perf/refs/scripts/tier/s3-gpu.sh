#!/bin/zsh
T=${0:A:h:h}; cd $T/scripts; name=$1
for n in 1 2; do
  I76_BUILD=$T/build-s3head ./quiet4.sh gpu-s3head-$n node gpu.mjs $T/gpu-s3head-$n.json > $T/logs/gpu-s3head-$n.log 2>&1
  I76_BUILD=$T/build-$name ./quiet4.sh gpu-$name-$n node gpu.mjs $T/gpu-$name-$n.json > $T/logs/gpu-$name-$n.log 2>&1
done
echo done
