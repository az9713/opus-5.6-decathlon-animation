X=/tmp/decathlon_work; cd $X/work
until grep -q KEYSDONE $X/look/keys2.log && grep -q M2DONE $X/look/m2.log; do sleep 4; done
(ONLY=276,284 $X/bv/bin/python film.py s08 $X/key2 960 402 9 1-999 2>&1 | grep -E "FRAME|Error"; $X/bv/bin/python $X/nine/match2.py s01 2>&1 | grep -E "OK|Error") &
ONLY=240,300,400,463,500,560 $X/bv/bin/python film.py s10 $X/key2 960 402 9 1-999 2>&1 | grep -E "FRAME|Error"
wait; echo RESTDONE
