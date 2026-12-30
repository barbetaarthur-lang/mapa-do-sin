"""Newton-Raphson em coordenadas polares com barras PV ideais"""
import numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl
def ybus(n,f,t,r,x,b,tap,ph,ysh,conv=0):
    y=1/(r+1j*x); bc=1j*b/2; a=tap*np.exp(1j*np.radians(ph))
    if conv==0: yff=(y+bc)/abs(a)**2; yft=-y/np.conj(a); ytf=-y/a; ytt=y+bc
    else: yff=(y+bc)*abs(a)**2; yft=-y*np.conj(a); ytf=-y*a; ytt=y+bc
    m=len(f); i=np.arange(m)
    Yf=sp.csr_matrix((np.r_[yff,yft],(np.r_[i,i],np.r_[f,t])),(m,n)); Yt=sp.csr_matrix((np.r_[ytf,ytt],(np.r_[i,i],np.r_[f,t])),(m,n))
    Cf=sp.csr_matrix((np.ones(m),(i,f)),(m,n)); Ct=sp.csr_matrix((np.ones(m),(i,t)),(m,n))
    return (Cf.T@Yf+Ct.T@Yt+sp.diags(ysh)).tocsr(),Yf,Yt
def jac(Y,V,th,pv,pq,Sl=None,vz=.8):
    pvq=np.r_[pv,pq]; E=np.exp(1j*th); U=V*E; I=Y@U; dU=sp.diags(U)
    dVa=1j*dU@(sp.diags(I)-Y@dU).conj(); dVm=dU@(Y@sp.diags(E)).conj()+sp.diags(np.conj(I))@sp.diags(E)
    if Sl is not None: dVm=dVm+sp.diags(np.where(V<vz,Sl*6*(V/vz)*(1-V/vz)/vz,0))
    return sp.bmat([[dVa[pvq][:,pvq].real,dVm[pvq][:,pq].real],[dVa[pq][:,pvq].imag,dVm[pq][:,pq].imag]],'csc')
def solve(Y,S,V,th,pv,pq,tol=1e-5,it=30,log=0,vmax=.3,Sl=None,vz=.8):
    """Newton-Raphson em coordenadas polares: resolve o subsistema 1 (θ nas PV e PQ, V nas PQ). S em pu; o que não é pv nem pq é referência ou está desligado.
    O passo é encurtado quando o resíduo não cai (multiplicador ótimo aproximado)."""
    V=V.copy(); th=th.copy(); pvq=np.r_[pv,pq]; h=[]; Sl=np.zeros(len(V)) if Sl is None else Sl; n1=len(pvq)
    def res(V,th):
        U=V*np.exp(1j*th); r=V/vz; m=U*np.conj(Y@U)-S+np.where(V<vz,Sl*r**2*(3-2*r),Sl); return np.r_[m[pvq].real,m[pq].imag]
    F=res(V,th)
    for k in range(it+1):
        m=abs(F).max(); h.append(float(m))
        if log: j=abs(F).argmax(); print(k,'%.3e'%m,'P' if j<n1 else 'Q',pvq[j] if j<n1 else pq[j-n1])
        if m<tol: return V,th,True,h
        if k==it or not np.isfinite(m) or m>1e6 or (k>12 and m>.995*min(h[-6:-1])): break
        try: dx=sl.splu(jac(Y,V,th,pv,pq,Sl,vz)).solve(-F)
        except RuntimeError: break
        a=min(1.,vmax/max(abs(dx[n1:]).max() if len(pq) else 0,1e-9),1.2/max(abs(dx[:n1]).max(),1e-9)); n0=F@F; mel=None
        for _ in range(7):
            V2=V.copy(); t2=th.copy(); t2[pvq]+=a*dx[:n1]; V2[pq]=np.maximum(V2[pq]+a*dx[n1:],.05); F2=res(V2,t2); n2=F2@F2
            if mel is None or n2<mel[0]: mel=(n2,V2,t2,F2)
            if n2<n0*(1-.1*a): break
            a/=2
        _,V,th,F=mel
    return V,th,False,h
