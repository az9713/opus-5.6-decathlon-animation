X=/tmp/decathlon_work; N=$X/nine; export DEC=$X/work; cd $N; B=$X/bv/bin/python; rm -f o5_*
(SCENE=s03 ./slot.sh timeout 90 $B imp.py shot .72 109 119 .5 2>&1 | grep -E "^I|Err" >o5_i3)&
(SCENE=s07 ./slot.sh timeout 90 $B imp.py discus .78 167 176 .5 2>&1 | grep -E "^I|Err" >o5_i7)&
(SCENE=s09 ./slot.sh timeout 90 $B imp.py jav .526 97 104 .5 2>&1 | grep -E "^I|Err" >o5_i9)&
(SCENE=s09 ./slot.sh timeout 90 $B ang.py 94 106 1 2>&1 | grep -E "^A|Err" >o5_a9)&
for s in s03 s07 s09; do (cd $DEC; $N/slot.sh timeout 100 $B audit.py $s 2>&1 | grep -E "==|Hero|PHYS" | cut -c1-140 >$N/o5_u$s)& done
wait; echo done > o5_end
