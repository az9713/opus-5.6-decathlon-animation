#!/bin/bash
# key pictures of every event in the real scenes, two lanes (heavy scenes alone in lane A)
X=/tmp/decathlon_work; cd $X/work; O=$X/key; mkdir -p $O
r(){ ONLY=$2 $X/bv/bin/python film.py $1 $O 960 402 9 1-999 2>&1 | grep -E "FRAME|Error|DONE"; }
A(){ r s10 200,300,400,463,500,560; r s01 30,90,150,206,250,300; r s05 40,110,180,230,275; r s06 40,72,100,150,220; r s00 40,110,200; }
B(){ r s02 70,125,155,175,195,260; r s03 40,95,110,117,124,200; r s04 80,104,118,130,140,280; r s07 72,115,130,150,172,185; r s09 20,60,95,103,110,220; r s11 60; }
A & B & wait; echo KEYSDONE
