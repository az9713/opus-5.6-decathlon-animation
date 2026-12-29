X=/tmp/decathlon_work; cd $X/work; for s in s00 s10 s01; do $X/bv/bin/python $X/nine/sweep.py $s:0/1 2>&1 | grep -E "^W|Error"; echo "REDO5 $s"; done
