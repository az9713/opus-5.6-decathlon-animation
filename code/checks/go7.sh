X=/tmp/decathlon_work; N=$X/nine; export DEC=$X/work; cd $N; B=$X/bv/bin/python; rm -f o8_*
(timeout 280 ./slot.sh $B w_strip.py s10 366,374,379,384,392,550 t6/s10 >t6/l2 2>&1; echo done >o8_strip)&
(for s in s01 s02 s04 s05 s08; do (cd $DEC; timeout 110 $N/slot.sh $B audit.py $s 2>&1 | grep -E "==|Hero|PHYS|Error" | cut -c1-150 >$N/o8_$s); done; echo done >o8_end)&
wait
