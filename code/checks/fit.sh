X=/tmp/decathlon_work; cd $X/work; export REC=$X/rec
if [ -n "$1" ]; then for g in $@; do timeout 100 $X/bv/bin/python fit.py $g & done; else for g in "s10" "s01 s00 s11 s02" "s05 s06 s03" "s04 s07 s08 s09"; do timeout 200 $X/bv/bin/python fit.py $g & done; fi; wait
