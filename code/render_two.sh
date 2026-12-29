#!/bin/bash
# Final pictures, two lanes: scenes with many athletes (7.6 GB each) in one, scenes with one athlete in the other, so memory is never exceeded.
# Safe to stop and start again: finished frames are skipped.
cd "$(dirname "$0")"; X=${WORK:-$PWD/work}; mkdir -p $X; PY=${PY:-python3}; L=$X/final; mkdir -p frames $L; exec 8>$L/.only; flock -n 8 || { echo "already running"; exit 1; }
declare -A N=([s00]=240 [s01]=312 [s02]=288 [s03]=264 [s04]=312 [s05]=288 [s06]=288 [s07]=312 [s08]=384 [s09]=264 [s10]=576 [s11]=120)
miss(){ m=0; for ((i=1;i<=N[$1];i++)); do [ -f frames/$1/$1_$(printf %04d $i).jpg ] || m=$((m+1)); done; echo $m; }
lane(){ w=$1; shift; for try in 1 2 3 4 5; do t=0; for s in $*; do m=$(miss $s); t=$((t+m)); [ $m = 0 ] && continue; echo "$(date +%H:%M) lane $w: $s, $m to do"; nice $PY film.py $s frames/$s 960 402 9 1-9999 8>&- >$L/$s.log 2>&1 </dev/null; echo "$(date +%H:%M) lane $w: $s ended, code $?, $(miss $s) missing"; done; [ $t = 0 ] && break; done; }
lane A s10 s01 s05 s06 s00 & lane B s08 s02 s03 s04 s07 s09 s11 & wait
rm -f frames/*/*.part.jpg; echo "$(date +%H:%M) QUEUEDONE $(ls frames/*/*.jpg | wc -l) of 3648"
