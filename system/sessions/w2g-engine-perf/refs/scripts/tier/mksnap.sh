#!/bin/zsh
# Fresh snapshot of REV (default HEAD) of the engine package with the listed working-tree files copied over it.
# Usage: [REV=<rev>] mksnap.sh <name> <path relative to the package root>...
T=${0:A:h:h}; ENGINE=/Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/wow-two-games/wow-two-games.engine; P=engineering/codebase/wow-two-games-engine
name=$1; shift; rev=${REV:-HEAD}
rm -rf $T/snap-$name; mkdir -p $T/snap-$name
git -C $ENGINE archive $rev $P | tar -x -C $T/snap-$name
ln -sfn $ENGINE/$P/node_modules $T/snap-$name/$P/node_modules
for f in "$@"; do mkdir -p $T/snap-$name/$P/${f:h}; cp $ENGINE/$P/$f $T/snap-$name/$P/$f; echo "overlay $f"; done
echo "$name REV=$(git -C $ENGINE rev-parse --short $rev) + $*" >> $T/snapshots.txt
