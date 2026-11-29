#!/bin/zsh
# Makes an isolated engine package at $BASE under engine-<label>/, with the listed package-relative files copied over
# from the working tree (my changes only), so another lane's uncommitted work stays out of the measured builds.
# Usage: isolate.sh <label> [package-relative file ...]
set -e
I=/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/01f46cbe-a128-41c1-acea-61177a10163b/scratchpad/phase1/simworld
R=/Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/wow-two-games/wow-two-games.engine
C=$R/engineering/codebase/wow-two-games-engine
label=$1; shift; BASE=${BASE:-74fd8e5}
dst=$I/engine-$label
rm -rf $dst
mkdir -p $dst
git -C $R archive $BASE engineering/codebase/wow-two-games-engine/src engineering/codebase/wow-two-games-engine/package.json \
  | tar -x -C $dst --strip-components=2
pkg=$dst/wow-two-games-engine
ln -s $C/node_modules $pkg/node_modules
for f in "$@"; do mkdir -p ${pkg}/${f:h}; cp $C/$f $pkg/$f; done
echo "isolated $label: $BASE + $# files at $pkg"
