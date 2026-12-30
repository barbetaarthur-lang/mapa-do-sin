from diag import *
import nr
_s=nr.solve
def sv(Y,S,V,th,pv,pq,**k):
    V1,t1,ok,h=_s(Y,S,V,th,pv,pq,**k)
    if not ok:
        U=V1*np.exp(1j*t1); Sl=k['Sl']; z=V1<.8; m_=U*np.conj(Y@U)-S+np.where(z,Sl*(V1/.8)**2,Sl); g=abs(m_.real); g[pq]=np.maximum(g[pq],abs(m_.imag)[pq]); g[MORTA]=0; g[REFB]=0; z2=np.ones(NT,bool); z2[pv]=False; z2[pq]=False; g[z2]=0
        print(['%.1e'%q for q in h[-8:]])
        for i in np.argsort(-g*r_at(k,S))[:8]: print(nmb(i),(m_[i]*100).round(1),'V',V1[i].round(3),[(nmb(j),round(V1[j],3)) for j in VIZ[i]][:5])
        w=np.where(PR&(V1<.8))[0]; print(len(w),[(nmb(i),round(V1[i],2)) for i in w[np.argsort(V1[w])]][:60])
    return V1,t1,ok,h
r_at=lambda k,S:PR*1.
nr.solve=sv
if __name__=='__main__':
    D=Dia('2026-12-28'); r=foto(D.monta(int(sys.argv[1])),log=1)
