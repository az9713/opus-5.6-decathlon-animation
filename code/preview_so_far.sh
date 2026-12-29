#!/bin/bash
# preview_so_far.sh OUT.mp4 : joins the finished pictures of every scene, with the film look and the matching sound. Only reads frames/.
cd "$(dirname "$0")"; X=${WORK:-$PWD/work}; mkdir -p $X; T=$X/final/pv; mkdir -p $T; rm -f $T/*; OUT=$1
F=$(fc-match -f '%{file}' "DejaVu Sans:bold"); t0=0
while read s sec name; do
  a=1; [ -f frames/$s/${s}_0001.jpg ] || a=97   # a scene whose first shot (96 pictures) is still being redone starts after it
  n=0; while [ -f frames/$s/${s}_$(printf %04d $((a+n))).jpg ]; do n=$((n+1)); done
  if [ $n -ge 24 ]; then d=$(python3 -c "print($n/24)"); ss=$(python3 -c "print($t0+($a-1)/24)")
    nice ffmpeg -nostdin -v error -y -framerate 24 -start_number $a -i frames/$s/${s}_%04d.jpg -ss $ss -i $X/film.wav -filter_complex "[0:v]trim=end_frame=$n,scale=1280:536:flags=lanczos,unsharp=5:5:.35,eq=contrast=1.05:saturation=.94,colorbalance=rs=-.015:bs=.03:rh=.02:bh=-.02,vignette=PI/5.5,drawtext=fontfile=$F:text='$name':fontsize=20:fontcolor=white@0.8:x=24:y=20[v]" -map "[v]" -map 1:a -t $d -threads 1 -c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 160k -ar 48000 $T/$s.mp4 && echo "file '$T/$s.mp4'" >>$T/list && echo "$s $n pictures, $d s, film time $ss s"; fi
  t0=$((t0+sec))
done <<<"s00 10 OPENING
s01 13 100 M
s02 12 LONG JUMP
s03 11 SHOT PUT
s04 13 HIGH JUMP
s05 12 400 M
s06 12 110 M HURDLES
s07 13 DISCUS
s08 16 POLE VAULT
s09 11 JAVELIN
s10 24 1500 M
s11 5 MEDAL"
ffmpeg -nostdin -v error -y -f concat -safe 0 -i $T/list -c copy -movflags +faststart $OUT; ffprobe -v error -show_entries format=duration,size:stream=codec_name,nb_frames -of csv=p=0 $OUT
