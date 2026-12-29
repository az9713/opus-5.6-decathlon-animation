import sys,os; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from film import *
HX=[13.72+9.14*i for i in range(10)]; h=Hurdler(18,8.0,HX,8,0); a,b,f=h.fl[0] if len(h.fl[0])==3 else 0; print('a.z',f.a.z,'v',f.v,'top',f.top)
for i in range(13,20):
    t=(i-1)/24; d=h.pose(t); print(i,'dx %.2f Pz %.3f com %.3f'%(d['P'].x-HX[1],d['P'].z,com(d).z))
