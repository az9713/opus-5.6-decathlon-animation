X=/tmp/decathlon_work; cd $X/work; until grep -q REDO3 $X/mp/redo3.log; do sleep 2; done; $X/bv/bin/python $X/nine/sweep.py s04:0/1 2>&1 | grep -E "^W|Error"; echo REDO4
