"""score.py SET : blind reviewers against the hidden key"""
import json,sys,math; X='/tmp/decathlon_work/'; S=sys.argv[1]; K=json.load(open(X+f'blind_key/key_{S}.json')); T=float(sys.argv[2]) if len(sys.argv)>2 else 50
bad={n for n,_,k in K if k}; name={n:f for n,f,_ in K}; good=set(name)-bad; F=[]
def wil(k,n,z=1.96):
    if not n: return (0,1)
    p=k/n; d=1+z*z/n; c=p+z*z/2/n; h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n); return max(0,(c-h)/d),min(1,(c+h)/d)
for r in (('rev1','rev2') if S=='A' else ('rev3','rev4')):
    A=json.load(open(X+f'{r}/{S}.json')); f={}
    for a in A: 
        if a['conf']>=T and (a['n'] not in f or f[a['n']]['conf']<a['conf']): f[a['n']]=a
    F.append(f); h=len(bad&set(f)); q=len(good&set(f)); print(r,'planted found %d of %d (%.0f%%, 95%% range %.0f-%.0f)'%(h,len(bad),100*h/len(bad),*[100*v for v in wil(h,len(bad))]),'| real pictures flagged %d of %d (%.0f%%)'%(q,len(good),100*q/len(good)))
a,b=map(set,F); u=len(bad&(a|b)); print('either found',u,'of',len(bad),'| both flagged real pictures',len(good&a&b)); print('missed by both:',[name[n] for n in sorted(bad-a-b)])
for n in sorted(good&(a|b),key=lambda n:-(F[0].get(n,{'conf':0})['conf']+F[1].get(n,{'conf':0})['conf'])): print(n,name[n],'|',*[f'{f[n]["conf"]} {f[n]["who"]} {f[n]["part"]}: {f[n]["why"][:80]} |' if n in f else '- |' for f in F])
