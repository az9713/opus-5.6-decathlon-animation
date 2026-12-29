N='/tmp/decathlon_work/'
def ed(f,*P):
    s=open(N+f).read()
    for a,b in P: assert s.count(a)==1,(f,a[:80],s.count(a)); s=s.replace(a,b)
    open(N+f,'w').write(s)
ed('nine/mkclip.py',("O['Rh']=np.stack([fw,le,np.cross(fw,le)],-1)","O['Rh']=np.stack([fw,le,np.cross(fw,le)],-1)@np.array([[np.cos(NOD),0,np.sin(NOD)],[0,1,0],[-np.sin(NOD),0,np.cos(NOD)]])"),
 ("OUT={}\n","OUT={}; NOD=np.radians(12)      # the head markers read 12 degrees too high (runners who look straight ahead)\n"),
 ("O['fa'+q]=u(g(p+'w')-g(p+'e'));","fa=u(g(p+'w')-g(p+'e')); ua=O['ua'+q]; cs=(ua*fa).sum(1); per=u(fa-ua*cs[:,None]); FX=np.minimum(np.arccos(np.clip(cs,-1,1)),np.radians(146)); O['fa'+q]=ua*np.cos(FX)[:,None]+per*np.sin(FX)[:,None];"))
ed('work/mocap.py',("        for i,k in enumerate('LR'):\n","""        nk=d['Rh'].col[2].angle(d['Rc'].col[2])                 # a neck bends no further than this (the markers also carry the skin along)
        if nk>rad(50): A=(d['Rh'].col[2].cross(d['Rc'].col[2])).normalized(); d['Rh']=Matrix.Rotation(nk-rad(50),3,A)@d['Rh']
        for i,k in enumerate('LR'):
"""))
ed('work/film.py',("b=sm(q,TR-.01,TR+.05); return f0","b=sm(q,TR-.03,TR+.11); return f0"))
