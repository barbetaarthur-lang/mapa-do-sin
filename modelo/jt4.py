from diag import *
import nrc
_s=nrc.solve; ult=[None]
def sv(*a,**k):
    V,th,ok,h=_s(*a,**k)
    if ok: ult[0]=(a,V,th)
    return V,th,ok,h
nrc.solve=sv
D=Dia('2026-12-28'); h=int(sys.argv[1]); x=D.monta(h); r=foto(x,log=0); a,V,th=ult[0]; Y,Sg,Sl,lo,hi,Vr,ep=a[:7]
q=nrc.qctl(V,lo,hi,Vr,ep)[0]*100; c=cen(h); qn,qm=limites(x['PG'])
z=np.array([UFN[i] in 'BA SE AL PE PB RN CE PI MA'.split() for i in range(NT)])
print('V500 NE',np.percentile(V[:nN][z[:nN]&(KV[:nN]==500)&PR[:nN]],[0,50,100]).round(3),'230',np.percentile(V[:nN][z[:nN]&(KV[:nN]==230)&PR[:nN]],[0,50,100]).round(3))
pr=lambda m_: [round(q[m_&z].sum()),round(lo[m_&z].sum()*100),round(hi[m_&z].sum()*100)]
print('Q ctrl NE',pr(np.ones(NT,bool)),'alta',pr(np.arange(NT)<nN),'baixa',pr(np.arange(NT)>=nN))
print('carga NE Q',round(Sl.imag[z].sum()*100),'P',round(Sl.real[z].sum()*100),'fixos',round(FIXO[z].sum()),'manob',round(QLO[z].sum()),'linha B',round(sum(RA[e,4] for e in range(nL_) if z[f_[e]] and z[t_[e]])*100),'BFX',BFX[z].sum())
o=[i for i in np.where(z)[0] if q[i]<lo[i]*100*.9 and lo[i]<-.5]; print('no limite inferior',len(o)); 
ex=[(round((lo[i]*100-0)),nmb(i)) for i in o]; print(sorted(ex)[:12])
# linhas longas sem reator
L_=[(round(RA[e,4]*100),nmb(f_[e]),nmb(t_[e]),round(FIXO[f_[e]]),round(FIXO[t_[e]])) for e in range(nL_) if z[f_[e]] and z[t_[e]] and RA[e,4]>3 and FIXO[f_[e]]>-100 and FIXO[t_[e]]>-100]; print(sorted(L_,reverse=True)[:14])
