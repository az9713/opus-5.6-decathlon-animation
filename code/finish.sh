#!/bin/bash
# finish.sh OUT.mp4 : joins every finished frame, adds film look, title and sound. Missing frames are filled from the one before.
cd "$(dirname "$0")"; X=${WORK:-$PWD/work}; mkdir -p $X; OUT=${1:-the_last_chance.mp4}; PY=${PY:-python3}
[ -f $X/film.wav ] || $PY sound_film.py $X/film.wav
python3 - > $X/list.txt <<'P'
import os
S=dict(s00=10,s01=13,s02=12,s03=11,s04=13,s05=12,s06=12,s07=13,s08=16,s09=11,s10=24,s11=5); miss=0; tot=0; last=None
for s,n in S.items():
    d=os.path.abspath('frames/'+s); have=set(os.listdir(d)) if os.path.isdir(d) else set(); last=None
    names=[f'{s}_{i:04d}.jpg' for i in range(1,n*24+1)]; first=next((x for x in names if x in have),None)
    if first is None: import sys; print('no frames for',s,file=sys.stderr); continue
    last=first
    for x in names:
        tot+=1
        if x in have: last=x
        else: miss+=1
        print(f"file '{d}/{last}'\nduration 0.0416666667")
import sys; print(f'{tot} frames, {miss} filled from the frame before',file=sys.stderr)
P
D=$(( $(grep -c ^file $X/list.txt) ))/24; F=$(fc-match -f '%{file}' 'serif:bold'); END=$(python3 -c "print($D)")
ffmpeg -v error -y -f concat -safe 0 -i $X/list.txt -i $X/film.wav -filter_complex "[0:v]fps=24,scale=1280:536:flags=lanczos,unsharp=5:5:.35,eq=contrast=1.05:saturation=.94,colorbalance=rs=-.015:bs=.03:rh=.02:bh=-.02,vignette=PI/5.5,noise=alls=4:allf=t,fade=in:0:14,$(python3 titles.py),drawtext=fontfile=$F:text='THE LAST CHANCE':fontsize=50:fontcolor=white:x=w*.67-tw/2:y=(h-th)/2:alpha='if(lt(t,$END-3.4),0,min(1,(t-$END+3.4)/1.0))',fade=out:st=$(python3 -c "print($END-.9)"):d=0.9[v];[1:a]afade=t=out:st=$(python3 -c "print($END-1.6)"):d=1.6[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -t $END $OUT
ffprobe -v error -show_entries format=duration,size -of csv=p=0 $OUT
