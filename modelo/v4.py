import sys,pickle; from v2 import *
R={};T={}; G={}
for k in range(1,9):
    d=le(f'/home/claude/mapa-do-sin/rede/epe{k}.pwf.gz'); B=d['B']; ids,ix,L,Y,Yf,Yt,S,f,t=prep(d); n=len(ids)
    V=np.array([B[i]['V'] for i in ids]); th=np.radians([B[i]['A'] for i in ids]); ea=np.radians([B[i]['ea'] for i in ids])
    U=V*np.exp(1j*th); mis=U*np.conj(Y@U)-S; aY=abs(Y)
    tq=aY@np.full(n,.0003)+(abs(Y.real)@ea)*.6+.002; tp=aY@ea*.6+(abs(Y.real)@np.full(n,.0003))+.002
    pqb=np.array([B[i]['t']==0 for i in ids])
    print(k,'P fora',(abs(mis.real)[pqb]>2*tp[pqb]).sum(),'Q fora',(abs(mis.imag)[pqb]>2*tq[pqb]).sum(), 'P piores',[(ids[i],B[ids[i]]['nome'],round(mis.real[i]*100),round(abs(mis.real[i])/tp[i],1)) for i in np.argsort(-abs(mis.real)/tp*pqb)[:8]])
    for i,b in enumerate(ids):
        if pqb[i]: R.setdefault(b,{})[k]=(mis.imag[i]/V[i]**2*100,tq[i]*100)
    G[k]={b:(B[b]['nome'],B[b]['kv']) for b in ids}
pickle.dump(R,open('resq.pkl','wb'))
N={};[N.update(g) for g in G.values()]
sig=[]
for b,r in R.items():
    if len(r)<5: continue
    a=np.array(list(r.values())); w=1/a[:,1]**2; m=(a[:,0]*w).sum()/w.sum(); e=1/np.sqrt(w.sum()); sd=np.sqrt((w*(a[:,0]-m)**2).sum()/w.sum())
    if abs(m)>4*e and abs(m)>3*sd/np.sqrt(len(a)) and abs(m)>1: sig.append((b,*N[b],round(m,1),round(e,1),round(sd,1),[round(x) for x in a[:,0]]))
sig.sort(key=lambda x:x[3]); print(len(sig),sum(s[3] for s in sig)); 
import collections; c=collections.defaultdict(lambda:[0,0]); 
for s in sig: c[s[2]][0]+=1; c[s[2]][1]+=s[3]
print({k:(v[0],round(v[1])) for k,v in sorted(c.items(),reverse=True)})
for s in sig[:25]+sig[len(sig)//2:len(sig)//2+12]+sig[-15:]: print(s)
