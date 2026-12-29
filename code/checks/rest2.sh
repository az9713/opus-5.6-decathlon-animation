X=/tmp/decathlon_work; cd $X/work
until grep -q RESTDONE $X/look/rest.log; do sleep 3; done
ONLY=60,75,90,100,150,250,300 $X/bv/bin/python film.py s01 $X/key2 960 402 9 1-999 2>&1 | grep -E "FRAME|Error"; echo REST2DONE
