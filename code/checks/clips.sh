X=/tmp/decathlon_work; N=$X/nine; C=$N/clips; mkdir -p $C; cd /tmp/decathlon
one(){ timeout 1500 $N/slot.sh env ONLY=$(seq -s, $2 $3) $X/bv/bin/python film.py $1 $C/$1 640 268 5 1-1 >$C/$1.log 2>&1 </dev/null; echo "$1 $(ls $C/$1 | wc -l) pictures" >>$C/progress; }
rm -f $C/progress
(one s03 95 135; one s09 78 112; one s07 147 181; one s06 140 192)&
(one s02 118 196; one s08 195 300; one s10 361 400; one s01 75 135)&
wait; echo ALLDONE >>$C/progress
