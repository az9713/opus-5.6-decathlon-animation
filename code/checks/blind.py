"""blind sheets: film pictures every half second + planted faults, shuffled, numbered; key kept apart"""
import glob,random,json,os,sys; from PIL import Image,ImageDraw,ImageFont; X='/tmp/decathlon_work/'; SET=sys.argv[1]; SC=sys.argv[2].split(','); random.seed('20261228'+SET)
inj={os.path.basename(p):p for p in glob.glob(X+'inj/*.jpg') if os.path.basename(p)[:3] in SC}; F=sorted(glob.glob(X+'sweep/*.jpg')); by={}
for p in [f for f in F if os.path.basename(f)[:3] in SC]: by.setdefault(os.path.basename(p)[:3],[]).append(p)
NEW=set('s06_0052 s06_0100 s06_0148 s06_0178 s00_0058 s00_0106 s00_0160 s00_0200 s03_0070 s03_0130 s03_0200 s10_0052 s10_0148 s10_0300 s10_0500 s10_0556 s01_0052 s01_0124 s01_0172 s01_0220'.split())
if SET=='B': inj={k:v for k,v in inj.items() if k[:-4] in NEW}
TB=os.path.getmtime(X+'blind_key/key_B.json') if SET=='C' else 0
if SET=='C': by={s:[p for p in v if os.path.getmtime(p)>TB for _ in (0,1)] for s,v in by.items()}; inj={k:inj[k] for k in random.sample(sorted(inj),12)}
S=[p for s in by for p in by[s][(0 if SET=='A' or s in ('s00','s01','s10') else 1)::2] if os.path.basename(p) not in inj]; L=[(p,0) for p in S]+[(p,1) for p in inj.values()]; random.shuffle(L); O=X+f'blind_{SET}/'; os.makedirs(O,exist_ok=True); [os.remove(f) for f in glob.glob(O+'*')]
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else ImageFont.load_default(22)
for n in range(0,len(L),12):
    W=Image.new('RGB',(1600,1200),(14,14,16))
    for j,(p,_) in enumerate(L[n:n+12]): im=Image.open(p).convert('RGB').resize((398,398)); d=ImageDraw.Draw(im); d.rectangle((0,0,52,28),fill=(0,0,0)); d.text((5,2),str(n+j+1),fill=(255,220,90),font=font); W.paste(im,(j%4*400,j//4*400))
    W.save(O+f'sheet_{n//12+1:02d}.jpg',quality=92)
os.makedirs(X+'blind_key',exist_ok=True); json.dump([(i+1,os.path.basename(p),k) for i,(p,k) in enumerate(L)],open(X+'blind_key/key_'+SET+'.json','w')); print(len(L),'pictures',sum(k for _,k in L),'planted',-(-len(L)//12),'sheets')
