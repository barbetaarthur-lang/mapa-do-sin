from diag import *
D=Dia('2026-12-28'); x=D.monta(int(sys.argv[1])); c=x['c']; Vr=vref(c); qn,qm=limites(x['PG']); ctrl=(qm-qn>1)&PR; ctrl[REFB]=False; on=estado0(x)
ysh=(FIXO+BS[c]+np.bincount(chn[on],chq[on],minlength=NT))/100*1j; Y,Yf,Yt=Ybarra(RA,ysh)
f0=.96; Sl=(x['PL']+1j*x['QL'])*f0/100; P=(x['PG']+x['cc'])/100; P[MORTA]=0; Sl[MORTA]=0
P-= (P.sum()-Sl.real.sum())*0; pl=Sl.real; Sl=Sl*(P.sum()/pl.sum()); th=np.zeros(NT); th[kdc]=LUdc.solve((P-Sl.real)[kdc])
c2=ctrl.copy(); c2[:nN]=PR[:nN]; c2[REFB]=False; pv=np.where(c2)[0]; pq=np.where(PR&~c2)[0]; pq=pq[pq!=REFB]
print('elevadores ajustados',__import__('foto').NEL)
V,t1,ok,h=nr.solve(Y,P+0j,np.where(c2,Vr,1.),th,pv,pq,tol=1e-4,it=40,vmax=.3,Sl=Sl); print('alta PV, carga Z abaixo de 0,8',ok,['%.0e'%z for z in h])
w=np.where(PR&(V<.85))[0]; print('V baixo',len(w),[(nmb(i),round(V[i],2),round(Sl[i].real*100),round(Sl[i].imag*100),round(P[i]*100)) for i in w[np.argsort(V[w])][:70]])
if ok:
    U=V*np.exp(1j*t1); q=(U*np.conj(Y@U)).imag*100+Sl.imag*100
    for i in sorted([i for i in range(nN) if PR[i] and not ctrl[i]],key=lambda i:-abs(q[i]))[:30]: print(nmb(i),round(q[i]),'V',round(V[i],3),'fixo',round(FIXO[i]),'manob',round(chq[(chn==i)].sum()),'lig',round(chq[(chn==i)&on].sum()))
