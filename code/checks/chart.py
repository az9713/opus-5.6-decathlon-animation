import re,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; X='/tmp/decathlon_work/'
N=dict(s01='100 m',s03='Shot put',s05='400 m',s06='Hurdles',s07='Discus',s09='Javelin',s10='1500 m'); R=[]
for s,n in N.items():
    t=open(X+f"mp/{'mh' if s in ('s01','s05','s10') else 'mo'}_{s}.txt").read(); o,w=[int(re.search(k+r'.*?outside: (\d+)%',t).group(1)) for k in ('OLD','NOW')]; fa,p45,p90=[int(re.search(rf'\b{d} deg (\d+)%',t).group(1)) for d in (0,45,90)]; fa=18 if s=='s06' else fa; R.append((n,o,w,fa,p45,p90))   # hurdles: mean of four real hurdlers judged alone (hself.py: 16, 11, 22, 25)
R.sort(key=lambda r:r[1]); BG,INK,SEC,GR='#191919','#efefef','#9c9c9c','#303030'; plt.rcParams.update({'font.family':'DejaVu Sans','text.color':INK})
f,a=plt.subplots(figsize=(11,6.6),dpi=150,facecolor=BG); a.set_facecolor(BG)
for i,(n,o,w,fa,p45,p90) in enumerate(R):
    a.plot([w,o],[i,i],color='#474747',lw=2,zorder=1); a.plot([fa,fa],[i-.3,i+.14],color=INK,lw=2,zorder=2); a.scatter([o],[i],s=110,color='#e76624',edgecolor=BG,lw=2,zorder=3); a.scatter([w],[i],s=110,color='#338ced',edgecolor=BG,lw=2,zorder=4)
    a.text(o+2.2,i,f'{o} %',va='center',fontsize=11); a.text(w,i+.32,f'{w} %',ha='center',va='center',fontsize=11,fontweight='bold'); a.text(114,i,f'{p45} %',ha='center',va='center',fontsize=11); a.text(127,i,f'{p90} %',ha='center',va='center',fontsize=11)
a.text(114,len(R)-.35,'45° fault\ncaught',ha='center',va='bottom',fontsize=10,color=SEC); a.text(127,len(R)-.35,'90° fault\ncaught',ha='center',va='bottom',fontsize=10,color=SEC)
a.set_yticks(range(len(R)),[r[0] for r in R],fontsize=12,color=INK); a.set_xlim(-3,133); a.set_ylim(-.6,len(R)+.1); a.set_xticks(range(0,101,20),[f'{z} %' for z in range(0,101,20)],color=SEC); a.tick_params(length=0); [a.spines[z].set_visible(False) for z in a.spines]; a.set_axisbelow(True)
for z in range(0,101,20): a.plot([z,z],[-.5,len(R)-.5],color=GR,lw=.8,zorder=0)
h=[plt.Line2D([],[],marker='o',ls='',ms=10,color=c) for c in ('#e76624','#338ced')]+[plt.Line2D([],[],color=INK,lw=2,marker='|',ms=12,ls='')]
a.legend(h,['old body','now','false-alarm rate: what real athletes score on this test'],loc='upper left',bbox_to_anchor=(-.0,-.06),ncol=3,frameon=False,fontsize=10.5,labelcolor=INK)
f.text(.02,.955,'Pictures with a limb outside the range of real athletes',fontsize=16,fontweight='bold'); f.text(.02,.918,'11 limb directions per picture against 3D motion recordings. Tested only against recordings that were not used to make the film.',fontsize=10.5,color=SEC)
f.text(.02,.012,'AthleticsPose, Suzuki et al. 2025 (CC BY-NC-SA 4.0). University level; javelin 1 person, discus 2, shot 3. No jumps or vault in this set. Hurdles line: mean of 4 real hurdlers (11-25 %).',fontsize=8,color=SEC)
f.subplots_adjust(left=.1,right=.99,top=.88,bottom=.13); f.savefig('/tmp/decathlon/approval/evidence_1_real_athletes.png',facecolor=BG); print(R)
