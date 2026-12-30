import sys; H=int(sys.argv[1]); UU=sys.argv[2].split(','); sys.argv=['x']
from exporta_ca import *
import exporta_ca as E
D=Dia('2026-12-28'); REFU.update({u:.3*max(D.C.get((u,h),0) for h in range(24)) for u in UFS}); x=D.monta(H); r=foto(x)
V=r['V']; at=r['at']; ct=(((r['qm']-r['qn'])>.5)&at); ct[REFB]=False; pv_=np.where(ct)[0]; pq_=r['nb'][~ct[r['nb']]]; Vp=np.ones(NT); Vp[pv_]=V[pv_]; Vp[REFB]=V[REFB]
Sl=r['Sl']/100; tp=np.zeros(NT); tp[kdc]=LUdc.solve((r['PP']/100-Sl.real*(r['PP'].sum()/r['Sl'].real.sum())+PSH)[kdc])
for nome,V_,vm in(('DC',Vp,9.),('DC amort',Vp,.3),('nivel',np.where(ct,Vp,nivel(np.where(r['at'],Vp,1.),r['RAx'],at)),9.),('nivel am',np.where(ct,Vp,nivel(np.where(r['at'],Vp,1.),r['RAx'],at)),.3)):
    V_[REFB]=V[REFB]; V9,_,okp,hp=nr.solve(r['Y'],r['PP']/100+1j*np.where(ct,0,r['q']),V_,tp,pv_,pq_,tol=1e-7,it=30,vmax=vm,Sl=Sl); d=abs(V9-V)*at; print(nome,okp,['%.1e'%z for z in hp[:9]],'dif',d.max(),nmb(d.argmax()))
for u in UU:
    obs=np.array([i for i in range(nN) if NO[i][2]==u and PR[i]]); dS,P0=direcao(r,u); T=time.time(); L,VV,nc_,k=continuado(r,dS,obs); j=int(L.argmax())
    print(u,round(P0),'pts',len(L),'fat',nc_,'%.1fs'%(time.time()-T),'margem',round(L.max()*P0),'nariz' if j<len(L)-1 else 'SEM',nmb(k),VV[j][list(obs).index(k)].round(3),'fim',L[-1].round(2))
