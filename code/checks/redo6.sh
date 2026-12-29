X=/tmp/decathlon_work; cd $X/work; until grep -q "REDO5 s01" $X/mp/redo5.log; do sleep 2; done
rmv(){ s=$1; shift; for i in $*; do rm -f $X/sweep/${s}_$(printf %04d $i).jpg; done; }
rmv s00 58 64 70 76 82 88; rmv s02 82 220; rmv s03 100 112 118 124 136; rmv s04 82 88 94 100 106 118; rmv s05 112 118 166 172 238 244 250 256 262 268 274 280 286; rmv s06 10 22 76 124 130 178 184; rmv s07 100 106 112 118 124 130 154 160; rmv s09 58 76
(for s in s00 s02 s03 s04; do $X/bv/bin/python $X/nine/sweep.py $s:0/1 2>&1 | grep -E "^W|Error"; echo "R6 $s"; done) &
(for s in s07 s09 s06 s05; do $X/bv/bin/python $X/nine/sweep.py $s:0/1 2>&1 | grep -E "^W|Error"; echo "R6 $s"; done) & wait; echo R6DONE
