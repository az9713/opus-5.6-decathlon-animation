X=/tmp/decathlon_work; cd $X/work; for s in $*; do $X/bv/bin/python $X/nine/sweep.py $s:0/1 2>&1 | grep -E "^W|Error"; echo "REDO $s"; done
