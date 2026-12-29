X=/tmp/decathlon_work; N=$X/nine; C=$N/clips2; rm -rf $C; mkdir -p $C; cd /tmp/decathlon
one(){ timeout 1500 $N/slot.sh env ONLY=$(seq -s, $2 $3) $X/bv/bin/python film.py $1 $C/$1 640 268 5 1-1 >$C/$1.log 2>&1 </dev/null; echo "$1 $(ls $C/$1 | wc -l)" >>$C/progress; }
(one s08 236 312)&
(one s02 150 192; one s09 8 44)&
wait; one s01 50 92; echo ALLDONE >>$C/progress
