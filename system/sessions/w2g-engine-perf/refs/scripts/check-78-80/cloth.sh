#!/bin/zsh
# tier/scripts/cloth.sh with the check-78-80 snapshots: the studio's flag at `high`, node clock pinned, 240 fixed frames,
# before (74fd8e5) and after (3943d1e). The studio's node_modules are copies of the working tree's relative links, so
# @wow-two-games/engine resolves inside each snapshot (the original linked the working tree's folder).
C=/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/01f46cbe-a128-41c1-acea-61177a10163b/scratchpad/phase1/check-78-80
P=engineering/codebase/wow-two-games-engine
mkdir -p $C/cloth
EVAL='(async () => { const b = window.__engine, e = b.engine; b.step(1, 1 / 60); const nf = e.renderer._nodes.nodeFrame; let t = 200; nf.update = function () { this.frameId++; this.deltaTime = 1 / 60; this.lastTime = performance.now(); this.time = t; }; for (let i = 0; i < 240; i++) { t = 200 + i / 60; e.frame(1 / 60); if (i % 30 === 29) await b.gpuIdle(); } await b.gpuIdle(); return { quality: e.quality, features: e.systems.find((s) => s.name === "render-pipeline")?.features }; })()'
for pair in before:74fd8e5 after:3943d1e; do
  name=${pair%%:*}; rev=${pair#*:}
  S=$C/snap-$rev/$P
  echo "$(date +%T) $name uptime $(uptime | sed 's/.*averages: //')"
  (cd $S && node scripts/shot.mjs --app apps/studio --url "/?view=asset&id=flag-bamboo&quality=high" --out $C/cloth/flag-$name.png --size 1512x982 --eval "$EVAL" --wait 300) > $C/logs/cloth-$name.log 2>&1
  echo "$name rev $rev exit $? $(tail -c 400 $C/logs/cloth-$name.log | tr '\n' ' ')"
done
