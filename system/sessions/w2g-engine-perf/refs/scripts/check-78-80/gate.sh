#!/bin/zsh
# SFG-90 from the play snapshot's apps/web (engine through the snapshot's link): <label> [FreezeGate args...]
C=/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/01f46cbe-a128-41c1-acea-61177a10163b/scratchpad/phase1/check-78-80
label=$1; shift
mkdir -p $C/gate
cd $C/ws/wow-two-games.play/engineering/codebase/play.frontend-services/apps/web
pnpm exec tsx perf/FreezeGate.ts -- "$@" --out $C/gate/$label
