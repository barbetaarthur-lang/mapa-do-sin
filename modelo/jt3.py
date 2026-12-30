from diag import *
import nr
_s=nr.solve
def sv(Y,S,V,th,pv,pq,**k):
    V1,t1,ok,h=_s(Y,S,V,th,pv,pq,**k)
    print('  est0',ok,['%.1e'%z for z in h[:6]+h[-3:]])
    if not ok:
        U=V*np.exp(1j*th); m_=U*np.conj(Y@U)-S+k['Sl']; g=abs(m_.real); g[pq]=np.maximum(g[pq],abs(m_.imag)[pq]); z=np.ones(NT,bool); z[pv]=False; z[pq]=False; g[z]=0
        for i in np.argsort(-g)[:8]: print('     ini',nmb(i),m_[i].round(1),'V',V[i].round(3),'Y',abs(Y[i,i]).round(1),'S',S[i].round(2),[ (nmb(j),V[j].round(3)) for j in VIZ[i]][:3])
    return V1,t1,ok,h
nr.solve=sv
D=Dia('2026-12-28'); r=foto(D.monta(int(sys.argv[1])),log=1)
