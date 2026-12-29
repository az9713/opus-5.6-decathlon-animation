"""inj.py: planted faults, rendered exactly like the sweep pictures. args: scene:picture:fault ..."""
import sys,os; A=sys.argv[1:]; X='/tmp/decathlon_work/'; src=open(X+'nine/sweep.py').read()
import math; os.makedirs(X+'inj',exist_ok=True)
J={}
for a in A: s,p,f=a.split(':'); J.setdefault(s,{})[int(p)]=f
hook='''
import human; FAULT=[None]; ME=[None]; _show=film.Athlete.show; _solve=human.Human.solve
def show(s,d,*a,**k):
    ME[0]=s.nm in ('Hero','Younger')
    try: return _show(s,d,*a,**k)
    finally: ME[0]=False
film.Athlete.show=show
def solve(s,*a,**kw):
    M=_solve(s,*a,**kw); f=FAULT[0]
    if not f or not ME[0]: return M
    k=f[-1]; g=f[:-1]; T=s.T; S,E,W=[np.array(x) for x in s.arm[k]]; H=T['thigh.'+k][0]; K=T['shin.'+k][0]; An=T['foot.'+k][0]; un=lambda v:v/(np.linalg.norm(v)+1e-12)
    def turn(names,o,ax,deg):
        R=human.rodr(un(ax),np.radians(deg))
        for n in names: p,Q,l=T[n+'.'+k]; T[n+'.'+k]=(o+R@(np.array(p)-o),R@Q,l)
    if g=='hand': turn(['hand'],W,W-E,180)
    if g=='wrist': turn(['hand'],W,T['hand.'+k][1][:,1],100)
    if g=='foot': turn(['foot'],An,An-K,150)
    if g=='elbow': x=np.cross(E-S,W-E); fl=np.degrees(np.arccos(np.clip(un(E-S)@un(W-E),-1,1))); turn(['forearm','forearm2','hand'],E,x,-(fl+50))
    if g=='knee': x=np.cross(K-H,An-K); fl=np.degrees(np.arccos(np.clip(un(K-H)@un(An-K),-1,1))); turn(['shin','foot'],K,x,-(fl+45))
    return M
human.Human.solve=solve
'''
src=src.replace("O=X+'sweep/'","O=X+'inj/'").replace("film.Stadium=St\n","film.Stadium=St\n"+hook+"\n",1)
src=src.replace("F=[i for i in range(4,sec*24+1,6)][k::n]","F=sorted(JJ[S])").replace("        t=time.time(); film.human_now(S,i-1); f((i-1)/24)","        t=time.time(); FAULT[0]=JJ[S][i]; film.human_now(S,i-1); f((i-1)/24)")
sys.argv=['x']+[s+':0/1' for s in J]; exec(compile(src,'inj','exec'),{'JJ':J,'__name__':'__main__','__file__':X+'nine/sweep.py'})
