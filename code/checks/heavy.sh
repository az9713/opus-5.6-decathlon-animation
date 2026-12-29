X=/tmp/decathlon_work; cd $X/work; until grep -q "DONE s06" $X/mp/sweep_all.log; do sleep 5; done
for s in s01 s10; do $X/bv/bin/python $X/nine/sweep.py $s:0/1 2>&1 | grep -E "^W|Error"; echo "DONE2 $s"; done; echo HEAVYDONE
