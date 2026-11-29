#!/bin/zsh
T=${0:A:h:h}; cd $T/scripts
I76_BUILD=$T/build-s3head ./quiet4.sh gpuiso-s3head node gpuiso.mjs $T/gpuiso-s3head.json > $T/logs/gpuiso-s3head.log 2>&1
I76_BUILD=$T/build-s3novel ./quiet.sh gpu-s3novel node gpu.mjs $T/gpu-s3novel.json > $T/logs/gpu-s3novel.log 2>&1
echo done
