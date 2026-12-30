from diag import *
D=Dia('2026-12-28'); x=D.monta(19); c=x['c']; Vr=vref(c); qn,qm=limites(x['PG']); ctrl=(qm-qn>1)&PR; ctrl[REFB]=False; on=estado0(x)
ysh=(FIXO+BS[c]+np.bincount(chn[on],chq[on],minlength=NT))/100*1j; Y,Yf,Yt=Ybarra(RA,ysh)
print('reatores ligados',chq[on&(chq<0)].sum(),'cap',chq[on&(chq>0)].sum(),'baixo',BS[c].sum(),'fixos',FIXO.sum(),'linhas B',RA[:nL_,4].sum()*100)
P=(x['PG']+x['cc']-x['PL']*.96)/100; P[MORTA]=0; P-=P.sum()*x['PL']/x['PL'].sum(); th=np.zeros(NT); th[kdc]=LUdc.solve(P[kdc]); Q=-x['QL']/100
pv=np.where(ctrl)[0]; pq=np.where(PR&~ctrl)[0]; pq=pq[pq!=REFB]
for nome,V0 in(('VR',Vr.copy()),('1',np.where(ctrl,Vr,1.))):
    for vm in(.15,.4,2):
        V,t1,ok,h=nr.solve(Y,P+1j*Q,V0,th,pv,pq,tol=1e-4,it=25,vmax=vm); print(nome,vm,ok,['%.0e'%z for z in h])
# todas as barras de alta como PV: onde falta reativo?
c2=ctrl.copy(); c2[:nN]=PR[:nN]; c2[REFB]=False; pv=np.where(c2)[0]; pq=np.where(PR&~c2)[0]; pq=pq[pq!=REFB]
V,t1,ok,h=nr.solve(Y,P+1j*Q,Vr.copy(),th,pv,pq,tol=1e-4,it=25,vmax=.2); print('alta PV',ok,['%.0e'%z for z in h])
U=V*np.exp(1j*t1); S=U*np.conj(Y@U)*100
if ok:
    q=S.imag+x['QL']; z=[i for i in range(nN) if PR[i]]; print('soma Q pedida às barras de alta sem controle',round(q[[i for i in z if not ctrl[i]]].sum()))
    for i in sorted(z,key=lambda i:-abs(q[i]))[:40]: print(nmb(i),round(q[i]),'V',round(V[i],3),'bus',KV[i],'fixo',round(FIXO[i]),'manob',round(chq[chn==i].sum()),'lig',round(chq[(chn==i)&on].sum()))
    w=np.where(PR&(V<.85))[0]; print('V baixo',len(w),[(nmb(i),round(V[i],2)) for i in w[:20]])
else:
    m_=abs(U*np.conj(Y@U)-(P+1j*Q)); m_[pv]=abs((U*np.conj(Y@U)).real-P)[pv]; m_[MORTA]=0; m_[REFB]=0
    for i in np.argsort(-m_)[:20]: print(nmb(i),round(m_[i]*100),round(V[i],3))
print('----')
def viz(i):
    for e in np.where((f_==i)|(t_==i))[0]: j=t_[e] if f_[e]==i else f_[e]; print('     ',nmb(i),'->',nmb(j),'r',round(RA[e,2],4),'x',round(RA[e,3],4),'t',RA[e,5].round(3),RA[e,6].round(3),'V',round(V[j],3),'P',round(P[j]*100,1),'Q',round(Q[j]*100,1),'sh',round(ysh[j].imag*100,1),'pv' if c2[j] else '')
for nm in('B.JARD-CE034','ROLIM--RO013','PEDPLO-PE034'):
    i=[iL[n] for n in PO if B[n]['nome']==nm][0]; print(nm,'V',V[i],'P',P[i]*100,'Q',Q[i]*100,'sh',ysh[i].imag*100,'VR',VR[c][i],c2[i]); viz(i)
gv=[(abs(P[i])*100/ (sum(1/abs(RA[e,2]+1j*RA[e,3]) for e in np.where((f_==i)|(t_==i))[0])*100+1e-9),nmb(i),round(P[i]*100),round(GB.get(i,0))) for i in np.where(abs(P)>.2)[0]]; gv.sort(reverse=True); print(gv[:25])
qv=[(abs(ysh[i].imag+Q[i])*100/ (sum(1/abs(RA[e,2]+1j*RA[e,3]) for e in np.where((f_==i)|(t_==i))[0])*100+1e-9),nmb(i),round(ysh[i].imag*100),round(Q[i]*100)) for i in np.where(PR&(abs(ysh+Q)>.05))[0]]; qv.sort(reverse=True); print(qv[:25])
print('ramos com relação estranha',[(nmb(f_[e]),nmb(t_[e]),RA[e,5],RA[e,6]) for e in range(len(RA)) if not .8<RA[e,5]/RA[e,6]<1.25][:20])
