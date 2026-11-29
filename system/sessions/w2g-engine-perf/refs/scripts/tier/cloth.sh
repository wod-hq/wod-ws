#!/bin/zsh
# Cloth under TAAU: the studio's flag at `high`, node clock pinned, 240 fixed frames, before (74fd8e5) and after (HEAD).
T=${0:A:h:h}; P=engineering/codebase/wow-two-games-engine; W=/Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/wow-two-games/wow-two-games.engine/$P
mkdir -p $T/cloth
EVAL='(async () => { const b = window.__engine, e = b.engine; b.step(1, 1 / 60); const nf = e.renderer._nodes.nodeFrame; let t = 200; nf.update = function () { this.frameId++; this.deltaTime = 1 / 60; this.lastTime = performance.now(); this.time = t; }; for (let i = 0; i < 240; i++) { t = 200 + i / 60; e.frame(1 / 60); if (i % 30 === 29) await b.gpuIdle(); } await b.gpuIdle(); return { quality: e.quality, features: e.systems.find((s) => s.name === "render-pipeline")?.features }; })()'
for pair in before:74fd8e5 after:HEAD; do
  name=${pair%%:*}; rev=${pair#*:}
  REV=$rev ${0:A:h}/mksnap.sh cloth-$name > /dev/null
  S=$T/snap-cloth-$name/$P
  ln -sfn $W/apps/studio/node_modules $S/apps/studio/node_modules
  (cd $S && node scripts/shot.mjs --app apps/studio --url "/?view=asset&id=flag-bamboo&quality=high" --out $T/cloth/flag-$name.png --size 1512x982 --eval "$EVAL" --wait 300) > $T/logs/cloth-$name.log 2>&1
  echo "$name rev $rev exit $? $(tail -c 400 $T/logs/cloth-$name.log | tr '\n' ' ')"
done
