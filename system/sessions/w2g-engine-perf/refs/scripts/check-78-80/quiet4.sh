#!/bin/zsh
# Waits (up to 20 min) until the 1-minute load is under LOAD (default 4) on 3 checks 10 s apart, then runs quiet.sh.
max=${LOAD:-4}; calm=0; n=0
load1() { uptime | sed -E 's/.*load averages?: ([0-9.]+).*/\1/'; }
while [ $calm -lt 3 ] && [ $n -lt 120 ]; do if (( $(load1) < max )); then calm=$((calm + 1)); else calm=0; fi; n=$((n + 1)); sleep 10; done
exec ${0:A:h}/quiet.sh "$@"
