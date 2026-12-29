X=/tmp/decathlon_work; N=$X/nine; export DEC=$X/work; cd $DEC; rm -f $N/o9_*
for s in s08 s01 s02 s03 s04 s05 s06 s07 s09 s10; do ( timeout 200 $N/slot.sh $X/bv/bin/python audit.py $s 2>&1 | grep -E "==|Hero|Helper|PHYS|Error" | cut -c1-150 >$N/o9_$s )& done; wait; echo done >$N/o9_end
