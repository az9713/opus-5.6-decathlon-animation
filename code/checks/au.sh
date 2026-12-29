X=/tmp/decathlon_work; cd $X/work
for g in "s10" "s01 s00 s11 s02" "s05 s06 s03" "s04 s07 s08 s09"; do timeout 110 $X/bv/bin/python $X/nine/audit2.py $g >$X/look/aud_${g:0:3}.txt 2>&1 & done; wait 2>/dev/null; cat $X/look/aud_*.txt | grep -v "0 findings" | cut -c1-110
