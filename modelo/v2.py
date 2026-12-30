import sys,time; from v1 import *
def prep(d):
    B=d['B']; ids,ix,L,ysh,f,t,r,x,b,tap,ph=dados(d); n=len(ids)
    Y,Yf,Yt=ybus(n,f,t,r,x,b,tap,-ph,ysh)
    S=np.array([(B[i]['Pg']-B[i]['Pl'])+1j*(B[i]['Qg']-B[i]['Ql']) for i in ids])/100
    for ac,p,q,_ in elos(d):
        if ac in ix: S[ix[ac]]-=(p+1j*q)/100
    for c in d['cer']:
        if c['n'] in ix: S[ix[c['n']]]+=1j*c['q']/100
    return ids,ix,L,Y,Yf,Yt,S,f,t
if __name__=='__main__':
  for k in map(int,sys.argv[1:]):
    d=le(f'/home/claude/mapa-do-sin/rede/epe{k}.pwf.gz'); B=d['B']; ids,ix,L,Y,Yf,Yt,S,f,t=prep(d); n=len(ids)
    V=np.array([B[i]['V'] for i in ids]); th=np.radians([B[i]['A'] for i in ids]); ty=np.array([B[i]['t'] for i in ids]); alu=[ix[i] for i in(810,811,812)]; ty[alu]=1
    deg=np.bincount(np.r_[f,t],minlength=n); ref=np.where((ty==2)|(deg==0))[0]; 
    import scipy.sparse.csgraph as cg
    nc,lab=cg.connected_components(Y); print('ilhas',nc,[ (np.sum(lab==c),[ids[i] for i in np.where((lab==c)&(ty==2))[0]]) for c in range(nc)][:8])
    for c in range(nc):
        if not np.any((lab==c)&(ty==2)): ref=np.r_[ref,np.where(lab==c)[0]]
    ref=np.unique(ref); pv=np.setdiff1d(np.where(ty==1)[0],ref); pq=np.setdiff1d(np.where(ty==0)[0],ref)
    for nome,V0,t0 in(('do caso',V,th),('plana',np.where(ty>=1,V,1.),th*0+np.where(ty==2,th,0))):
        T=time.time(); V1,t1,ok,h=solve(Y,S,V0,t0,pv,pq,log=0,it=40); print(k,nome,ok,len(h),['%.1e'%x for x in h[:14]],'%.1fs'%(time.time()-T))
        U=V1*np.exp(1j*t1); sa=(U*np.conj(Y@U))[alu]*100; print('  alumar',sa.round(1)); dv=abs(V1-V); da=abs(np.degrees(t1-th)); hv=np.array([B[i]['kv'] for i in ids])>=230
        print('  dV p50 %.4f p90 %.4f p99 %.4f max %.3f | ≥230 p50 %.4f p99 %.4f | dang p50 %.2f p99 %.2f | ≥230 %.2f %.2f'%(*np.percentile(dv,[50,90,99,100]),*np.percentile(dv[hv],[50,99]),*np.percentile(da,[50,99]),*np.percentile(da[hv],[50,99])))
        for i in np.argsort(-dv)[:8]: print('   ',B[ids[i]]['nome'],ids[i],B[ids[i]]['V'],round(V1[i],3))
