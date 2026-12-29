X=/tmp/decathlon_work; cd $X/work; r(){ $X/bv/bin/python $X/nine/sweep.py "$@" 2>&1 | grep -E "^W|Error|line"; }
r s10:0/2 s02:0/1 s11:0/1 & r s10:1/2 s03:0/1 s00:0/1 & r s08:0/1 s09:0/1 s05:0/1 & r s01:0/1 s06:0/1 s04:0/1 s07:0/1 & wait; echo SWEEPDONE
