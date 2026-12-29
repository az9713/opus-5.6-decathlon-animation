#!/bin/bash
# preview.sh SCENE FRAMES COLS : contact sheet of quick low-quality pictures
cd "$(dirname "$0")"; X=${WORK:-$PWD/work}; D=$X/pv_$1; mkdir -p $D; find $D -name '*.jpg' -delete
timeout ${T:-110} ${PY:-python3} film.py $1 $D 400 168 4 $2 2>&1 | grep -E "Error|File .*(film|act|stage|athlete|human|rig).py|built|DONE" | tail -8
ffmpeg -v error -y -pattern_type glob -i "$D/*.jpg" -vf "tile=${3:-4}x8:padding=3" -frames:v 1 $X/pv_$1.png
