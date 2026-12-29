X=/tmp/decathlon_work; cd $X/work; r(){ for s in $@; do $X/bv/bin/python $X/nine/sweep.py $s:0/1 2>&1 | grep -E "^W|Error|Killed"; echo "DONE $s"; done; }
r s10 s01 & r s08 s02 s04 s11 & r s05 s06 s07 s00 & wait; echo SWEEPDONE
