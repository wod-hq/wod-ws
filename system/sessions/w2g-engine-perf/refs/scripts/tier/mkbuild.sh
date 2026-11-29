#!/bin/zsh
# Snapshot and build: mkbuild.sh <name> [files...]; REV picks the engine revision.
T=${0:A:h:h}; P=engineering/codebase/wow-two-games-engine; name=$1
${0:A:h}/mksnap.sh "$@" && SNAP=$T/snap-$name/$P node ${0:A:h}/build.mjs $T/build-$name
