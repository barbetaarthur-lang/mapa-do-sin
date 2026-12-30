"""Newton-Raphson polar com controle de tensão embutido: o reativo de geradores, compensadores e bancos responde à tensão
da barra dentro da faixa [lo, hi] por uma característica com estatismo (como o CER do ANAREDE), o que dispensa trocas PV↔PQ."""
import numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl
def qctl(V,lo,hi,Vr,ep):
    """lo e hi = (parte constante, parte que varia com V² — bancos de reatores e capacitores)"""
    L=lo[0]+lo[1]*V*V; H=hi[0]+hi[1]*V*V; dL=2*lo[1]*V; dH=2*hi[1]*V
    u=np.clip((Vr-V)/ep,-40,40); s=1/(1+np.exp(-u)); return L+(H-L)*s,dL+(dH-dL)*s-(H-L)*s*(1-s)/ep
VZ=.8                                 # abaixo desta tensão a carga passa de potência para impedância constante
def cargaV(V,Sl,vz=None):
    vz=vz or VZ; r=V/vz; z=V<vz; return np.where(z,Sl*r**2*(3-2*r),Sl),np.where(z,Sl*6*r*(1-r)/vz,0)
def residuo(Y,Sg,Sl,lo,hi,Vr,ep,V,th):
    U=V*np.exp(1j*th); q,_=qctl(V,lo,hi,Vr,ep); l,_=cargaV(V,Sl); return U*np.conj(Y@U)-Sg-1j*q+l
def jac(Y,Sg,Sl,lo,hi,Vr,ep,V,th,nb):
    E=np.exp(1j*th); U=V*E; I=Y@U; dU=sp.diags(U)
    dVa=(1j*dU@(sp.diags(I)-Y@dU).conj()).tocsr()[nb][:,nb]; dVm=(dU@(Y@sp.diags(E)).conj()+sp.diags(np.conj(I)*E)).tocsr()
    dVm=(dVm+sp.diags(cargaV(V,Sl)[1]-1j*qctl(V,lo,hi,Vr,ep)[1])).tocsr()[nb][:,nb]
    return sp.bmat([[dVa.real,dVm.real],[dVa.imag,dVm.imag]],'csc')
def solve(Y,Sg,Sl,lo,hi,Vr,ep,V,th,nb,tol=1e-4,it=30,vmax=.2,log=0):
    V=V.copy(); th=th.copy(); n=len(nb); h=[]
    F=residuo(Y,Sg,Sl,lo,hi,Vr,ep,V,th)[nb]; F=np.r_[F.real,F.imag]
    for k in range(it+1):
        m=abs(F).max(); h.append(float(m))
        if log: j=abs(F).argmax(); print('   ',k,'%.2e'%m,'P' if j<n else 'Q',nb[j%n])
        if m<tol: return V,th,True,h
        if k==it or not np.isfinite(m) or m>1e7 or (k>14 and m>.98*h[-6]): break
        try: dx=sl.splu(jac(Y,Sg,Sl,lo,hi,Vr,ep,V,th,nb)).solve(-F)
        except RuntimeError: break
        a=min(1.,vmax/max(abs(dx[n:]).max(),1e-9),1./max(abs(dx[:n]).max(),1e-9)); n0=F@F; mel=None
        for _ in range(8):
            V2=V.copy(); t2=th.copy(); t2[nb]+=a*dx[:n]; V2[nb]=np.maximum(V2[nb]+a*dx[n:],.05); F2=residuo(Y,Sg,Sl,lo,hi,Vr,ep,V2,t2)[nb]; F2=np.r_[F2.real,F2.imag]; n2=F2@F2
            if mel is None or n2<mel[0]: mel=(n2,V2,t2,F2)
            if n2<n0*(1-.05*a): break
            a/=2
        _,V,th,F=mel
    return V,th,False,h
