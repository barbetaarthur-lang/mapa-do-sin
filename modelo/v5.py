import sys,pickle; from v2 import *
R=pickle.load(open('resq.pkl','rb'))
def reat(R,excl=None,kv=None):
    o={}
    for b,r in R.items():
        a=np.array([v for k,v in r.items() if k!=excl])
        if len(a)<4 or kv.get(b,0)<230: continue
        w=1/a[:,1]**2; m=np.median(a[:,0]); e=1/np.sqrt(w.sum()); sd=1.4826*np.median(abs(a[:,0]-m))
        if m<-8 and abs(m)>4*e and sd<.4*abs(m)+3: o[b]=m
    return o
if __name__=='__main__':
  for k in map(int,sys.argv[1:]):
    d=le(f'/home/claude/mapa-do-sin/rede/epe{k}.pwf.gz'); B=d['B']; ids,ix,L,Y,Yf,Yt,S,f,t=prep(d); n=len(ids)
    q=reat(R,k,{b:B[b]['kv'] for b in B}); print(k,'reatores',len(q),round(sum(q.values())))
    ad=np.zeros(n,complex)
    for b,v in q.items():
        if b in ix: ad[ix[b]]=1j*v/100
    Y=(Y+sp.diags(ad)).tocsr()
    V=np.array([B[i]['V'] for i in ids]); th=np.radians([B[i]['A'] for i in ids]); ty=np.array([B[i]['t'] for i in ids]); ty[[ix[i] for i in(810,811,812)]]=1
    deg=np.bincount(np.r_[f,t],minlength=n); ref=np.where((ty==2)|(deg==0))[0]
    pv=np.setdiff1d(np.where(ty==1)[0],ref); pq=np.setdiff1d(np.where(ty==0)[0],ref); hv=np.array([B[i]['kv'] for i in ids])>=230
    for nome,V0,t0 in(('do caso',V,th),('plana',np.where(ty>=1,V,1.),th*0+np.where(ty==2,th,0))):
        T=time.time(); V1,t1,ok,h=solve(Y,S,V0,t0,pv,pq,it=30); print(' ',nome,ok,len(h)-1,['%.0e'%x for x in h[:12]],'%.1fs'%(time.time()-T))
        dv=abs(V1-V); da=abs(np.degrees(t1-th)); print('  dV p50 %.4f p90 %.4f p99 %.4f max %.3f | ≥230 p50 %.4f p90 %.4f p99 %.4f | dang p50 %.2f p99 %.2f | ≥230 %.2f %.2f'%(*np.percentile(dv,[50,90,99,100]),*np.percentile(dv[hv],[50,90,99]),*np.percentile(da,[50,99]),*np.percentile(da[hv],[50,99])))
    for i in np.argsort(-dv*hv)[:10]: print('   ',B[ids[i]]['nome'],ids[i],B[ids[i]]['V'],round(V1[i],3))
