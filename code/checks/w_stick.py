"stick.py SCENE OUT.jpg f1 f2 a-b/step .. : side view of the hero's skeleton, one cell per picture. HALF=metres across, VIEW=side|front"
import sys,os; sys.dont_write_bytecode=True; sys.path.insert(0,os.environ.get('DEC','/tmp/decathlon')); import film,bpy,numpy as np; from rig import Rig; from PIL import Image,ImageDraw
N=['hip','neck','fx','fz','hipL','kneeL','ankL','toeL','hipR','kneeR','ankR','toeR','shL','elL','wrL','shR','elR','wrR']
class A:
    def __init__(a,name,**k): a.rig=Rig(name); a.nm=name
    def show(a,d,look=(0,0),mood=None,key=None):
        if a.nm!=os.environ.get('WHO','Hero'): return
        a.rig.set(d); bpy.context.view_layer.update(); A.q={n:np.array(p) for n,p in zip(N,a.rig.joints())}
class S(film.Stadium):
    def __init__(a,**k): super().__init__(crowd=0)
    def cheer(a,*k): pass
film.Athlete=A; film.Stadium=S; sec,mk=film.SCENES[sys.argv[1]]; f=mk(); fr=[]
for a in sys.argv[3:]:
    if '-' in a: b,s=(a.split('/')+['1'])[:2]; p,q=map(float,b.split('-')); fr+=list(np.arange(p,q+.01,float(s)))
    else: fr.append(float(a))
W=int(os.environ.get('CELL',220)); H=float(os.environ.get('HALF',2.4)); C=min(len(fr),1760//W); R=-(-len(fr)//C); im=Image.new('RGB',(C*W,R*W),(18,20,24)); dr=ImageDraw.Draw(im); ax=0 if os.environ.get('VIEW','side')=='side' else 1
Z0=float(os.environ.get('FLOOR',-.15))
for n,x in enumerate(map(float,fr)):
    f((x-1)/24); q=A.q; cx=q['hip'][ax]; ox,oy=(n%C)*W,(n//C)*W; pt=lambda p:(ox+W/2+(p[ax]-cx)*W/H,oy+W-(p[2]-Z0)*W/H); L=lambda ks,c,w:dr.line([pt(q[k]) for k in ks],fill=c,width=w,joint='curve')
    dr.line([(ox,pt((0,0,0))[1]),(ox+W,pt((0,0,0))[1])],fill=(90,60,50)); 
    for m in range(-3,4):
        gx=(np.floor(cx)+m); u=pt((gx,gx,0)); 
        if ox<u[0]<ox+W: dr.line([u,(u[0],u[1]+6)],fill=(160,120,90))
    for h in getattr(film,'BARS',[]):
        u=pt((h,0,1.067)); 
        if ox<u[0]<ox+W: dr.line([u,pt((h,0,0))],fill=(200,200,90),width=2)
    L(['shR','elR','wrR'],(230,120,60),3); L(['hipR','kneeR','ankR','toeR'],(230,120,60),4); L(['hip','neck'],(230,230,230),6); hd=q['neck']+(q['fz']-q['hip']*0)*0; u=pt(q['neck']+np.array([0,0,.17])); dr.ellipse([u[0]-8,u[1]-10,u[0]+8,u[1]+10],outline=(230,230,230)); L(['hipL','kneeL','ankL','toeL'],(80,170,255),4); L(['shL','elL','wrL'],(80,170,255),3); dr.text((ox+4,oy+3),f'{x:g}',fill=(255,255,120)); dr.rectangle([ox,oy,ox+W,oy+W],outline=(45,48,54))
im.save(sys.argv[2])
