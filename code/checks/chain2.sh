X=/tmp/decathlon_work; cd $X/work
while pgrep -f "sweep.py s06:0/1" >/dev/null; do sleep 2; done
for a in "s06:52:kneeR s06:100:elbowL s06:148:footR s06:178:handL" "s00:58:kneeL s00:106:footL s00:160:elbowR s00:200:handR" "s03:70:wristL s03:130:kneeR s03:200:elbowR"; do $X/bv/bin/python $X/nine/inj.py $a 2>&1 | grep -E "^W|Error"; done
until grep -q REDO4 $X/mp/redo4.log; do sleep 2; done
rm -f $X/sweep/s10_045[0-9].jpg $X/sweep/s10_04[6-9]*.jpg; $X/bv/bin/python $X/nine/sweep.py s10:0/1 2>&1 | grep -E "^W|Error"
$X/bv/bin/python $X/nine/inj.py s10:52:footL s10:148:kneeR s10:300:elbowR s10:500:wristL s10:556:kneeL 2>&1 | grep -E "^W|Error"
$X/bv/bin/python $X/nine/inj.py s01:52:elbowL s01:124:kneeL s01:172:footR s01:220:handR 2>&1 | grep -E "^W|Error"; echo CHAINDONE
