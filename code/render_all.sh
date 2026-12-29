#!/bin/bash
# Final pictures. Safe to stop and start again: finished scenes and frames are skipped. First every 2nd frame of the whole film, then the rest.
cd "$(dirname "$0")"; PY=${PY:-python3}; mkdir -p frames
declare -A N=([s00]=240 [s01]=312 [s02]=288 [s03]=264 [s04]=312 [s05]=288 [s06]=288 [s07]=312 [s08]=384 [s09]=264 [s10]=576 [s11]=120)
for a in 1 2; do for s in ${ORDER:-s00 s01 s02 s03 s04 s05 s06 s07 s08 s09 s10 s11}; do
  m=0; for ((i=a;i<=N[$s];i+=2)); do [ -f frames/$s/${s}_$(printf %04d $i).jpg ] || m=$((m+1)); done
  [ $m = 0 ] && continue
  echo "$s pass $a: $m to do"
  nice $PY film.py $s frames/$s 960 402 9 $a-9999/2 2>&1 | grep -E "Error|line |built|DONE"
done; done
echo QUEUEDONE
