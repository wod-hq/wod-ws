#!/bin/zsh
# Session 3 isolation: HEAD build and a no-velocity experiment (MRT without velocity, FXAA on every tier); gpuiso on
# The other lane's uncommitted net files, read-only copies, so play's working tree (room code) builds.
OTHER="src/net/SimWorld.ts src/net/index.ts"
# HEAD, gpu.mjs on the experiment, back to back.
T=${0:A:h:h}; P=engineering/codebase/wow-two-games-engine; cd $T/scripts
./mksnap.sh s3head ${=OTHER} > $T/logs/build-s3head.log 2>&1 && SNAP=$T/snap-s3head/$P node build.mjs $T/build-s3head >> $T/logs/build-s3head.log 2>&1 || { echo head build failed; exit 1; }
./mksnap.sh s3novel ${=OTHER} > $T/logs/build-s3novel.log 2>&1
F=$T/snap-s3novel/$P/src/render/Pipeline.ts
sed -i '' 's/{ output, normal: vec4(normalView, output.a), velocity }/{ output, normal: vec4(normalView, output.a) }/' $F
sed -i '' "s/return option === 'auto' ? (q.temporalAA ? 'taau' : 'fxaa') : option/return 'fxaa'/" $F
grep -c "return 'fxaa'" $F; grep -c 'output.a) }' $F
SNAP=$T/snap-s3novel/$P node build.mjs $T/build-s3novel >> $T/logs/build-s3novel.log 2>&1 || { echo novel build failed; exit 1; }
I76_BUILD=$T/build-s3head ./quiet.sh gpuiso-s3head node gpuiso.mjs $T/gpuiso-s3head.json > $T/logs/gpuiso-s3head.log 2>&1
I76_BUILD=$T/build-s3novel ./quiet.sh gpu-s3novel node gpu.mjs $T/gpu-s3novel.json > $T/logs/gpu-s3novel.log 2>&1
echo done
