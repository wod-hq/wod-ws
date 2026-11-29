#!/bin/zsh
T=${0:A:h:h}; cd $T/scripts
while pgrep -f run-before.sh >/dev/null; do sleep 10; done
I76_BUILD=$T/build-fix1 ./quiet.sh diag-fix1 node diag.mjs $T/diag-fix1.json > $T/logs/diag-fix1.log 2>&1
VIEWS=spawn,sightline-crown I76_BUILD=$T/build-fix1 ./quiet.sh gpuiso-fix1 node gpuiso.mjs $T/gpuiso-fix1.json > $T/logs/gpuiso-fix1.log 2>&1
I76_BUILD=$T/build-fix1 ./quiet.sh profile-fix1 node profile.mjs $T/profile-fix1.json > $T/logs/profile-fix1.log 2>&1
echo chain1 done
