X=/tmp/decathlon_work; cd $X/work; until grep -q "REDO s08" $X/mp/redo2.log; do sleep 2; done; for a in 1 2; do $X/bv/bin/python $X/nine/sweep.py s08:0/1 2>&1 | grep -E "^W|Error"; done; echo REDO3
