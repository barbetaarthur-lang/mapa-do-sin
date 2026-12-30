from diag import *
import nrc
_s=nrc.solve; _a=apara
def sv(*a,**k):
    k['log']=1; V,th,ok,h=_s(*a,**k)
    Y,Sg,Sl,lo,hi,Vr,ep,V0,t0,nb=a
    J=nrc.jac(Y,Sg,Sl,lo,hi,Vr,ep,V0,t0,nb); n=len(nb); rng=np.random.default_rng(1); d=rng.normal(size=2*n)*1e-7
    f=lambda V,t: (lambda F: np.r_[F.real,F.imag])(nrc.residuo(Y,Sg,Sl,lo,hi,Vr,ep,V,t)[nb])
    V2=V0.copy(); t2=t0.copy(); t2[nb]+=d[:n]; V2[nb]+=d[n:]; e=f(V2,t2)-f(V0,t0); g=J@d; print('jacobiana: erro relativo',abs(e-g).max()/abs(g).max()); sys.exit()
nrc.solve=sv
D=Dia('2026-12-28'); r=foto(D.monta(3))
