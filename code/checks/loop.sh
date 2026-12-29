# loop.sh s01 s02 ... : poses -> elbows -> joints -> comparison with the athletes + body test
export REC=/tmp/decathlon_work/rec
X=/tmp/decathlon_work; cd $X/work; P=$X/bv/bin/python
for g in $@; do (timeout 150 $P $X/nine/rec.py $g 2>&1 | grep -E "Error|line"; timeout 100 $P fit.py $g 2>&1 | tail -3; $P $X/nine/joints.py $g >/dev/null; timeout 100 $P $X/nine/audit2.py $g > $X/look/a_$g.txt 2>&1) & done; wait
$X/pose/v/bin/python $X/nine/ground.py | grep -E "$(echo $@ | tr ' ' '|')|ALL"; for g in $@; do grep -A9 "Hero" $X/look/a_$g.txt | cut -c1-105; done
