"""side.py REALDIR OURSDIR OUTDIR : joins real/<name>.jpg and ours/<name>.jpg to side_<name>.jpg (1280x360)"""
import sys,os
from PIL import Image
r,o,d=sys.argv[1:4]
for n in sorted(os.listdir(r)):
    if not n.endswith('.jpg') or not os.path.exists(f'{o}/{n}'): continue
    S=Image.new('RGB',(1280,360)); 
    for k,p in enumerate((f'{r}/{n}',f'{o}/{n}')): im=Image.open(p).convert('RGB'); q=min(640/im.width,360/im.height); im=im.resize((round(im.width*q),round(im.height*q))); S.paste(im,(k*640+(640-im.width)//2,(360-im.height)//2))
    S.save(f'{d}/side_{n}',quality=92); print('side',n)
