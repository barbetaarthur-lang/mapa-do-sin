"""Fluxo de potência continuado: curva PV de cada barra quando a carga de um estado cresce, até passar da ponta do nariz"""
from diag import *
import nrc
WHV={}
for u in UFS:
    for c in CEN:
        if (c,u) not in WL: continue
        wp,wq=WL[c,u][0]-IND[c,u][0],WL[c,u][1]-IND[c,u][1]; v=np.zeros(nN); q=np.zeros(nN); pt=0
        for i in np.where((wp>0)|(wq!=0))[0]:
            w=part(PO[i-nN]) if i>=nN else np.eye(1,nN,i)[0]
            if w is None: continue
            w=np.clip(w,0,None)*PR[:nN]; s=w.sum()
            if s>0: v+=wp[i]*w/s; q+=wq[i]*w/s
        WHV[c,u]=(v,q)
HID=np.zeros(NT,bool)
for n,nm,c_,t,uf,p in list(wb['Usinas'].iter_rows(values_only=True))[1:]:
    if n in B and str(c_ or '').startswith('UHE') and ps(n) is not None: HID[ALVO.get(ps(n),ps(n))]=True
REFU={}                              # passo mínimo do crescimento quando a MMGD quase zera a carga líquida do estado
def direcao(r,u):
    """vetor de crescimento (pu por 100% da carga do estado): carga nos nós de alta, atendida pela folga das hidrelétricas"""
    c=r['x']['c']; h=r['x']['h']; q_=UFN==u; tot=r['Sl'][q_].sum() if q_.any() else 0; p,q=WHV[c,u]; P0=max(r['Sl'].real[q_].sum()/100,REFU.get(u,0)/100)
    d=np.zeros(NT,complex); d[:nN]=p/p.sum()*P0+1j*p/p.sum()*P0*np.clip(q.sum()/p.sum(),0,.35)
    f=np.where(HID&PR&(r['PP']>1),np.maximum(GB2V-r['PP'],0),0); f[~r['at']]=0; g=f/f.sum()*P0; return d-g,P0*100
def direcao1(r,i):
    d=np.zeros(NT,complex); d[i]=1+.33j; f=np.where(HID&PR&(r['PP']>1),np.maximum(GB2V-r['PP'],0),0); f[~r['at']]=0; return d-f/f.sum()
GB2V=np.zeros(NT); 
for i,p in GB2.items(): GB2V[i]=p
def continuado(*a,**k):
    nrc.VZ=.5
    try: return _continuado(*a,**k)
    finally: nrc.VZ=.8
def _continuado(r,dS,obs,lmax=14.,vfim=.35,dl=.08,dlm=2.,esc=1.):
    Y,Sg,Sl,lo,hi,Vr,ep=r['arg']; nb=r['nb']; n=len(nb); V=r['V'].copy(); th=r['th'].copy(); dF=np.r_[dS[nb].real,dS[nb].imag]; pos=np.full(NT,-1); pos[nb]=np.arange(n)
    obp=pos[obs]; lam=0.; L=[0.]; VV=[V[obs].copy()]; k=None; dl0=dl; ncalc=0; passo=.02
    def corrige(V,th,lam,k,alvo,it=9):
        nonlocal ncalc
        for _ in range(it):
            F=nrc.residuo(Y,Sg-lam*dS,Sl,lo,hi,Vr,ep,V,th)[nb]; F=np.r_[F.real,F.imag]; m=abs(F).max(); falta=0 if k is None else alvo-V[k]
            if m<3e-4 and abs(falta)<1e-6: return V,th,lam,True
            if not np.isfinite(m) or m>1e5: break
            lu=sl.splu(nrc.jac(Y,Sg,Sl,lo,hi,Vr,ep,V,th,nb),permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=.001,options=dict(SymmetricMode=True)); ncalc+=1; x1=lu.solve(-F)
            if k is not None: x2=lu.solve(-dF); d=(falta-x1[n+pos[k]])/x2[n+pos[k]]; x1=x1+d*x2; lam=lam+d
            a=min(1.,.12/max(abs(x1[n:]).max(),1e-9),.6/max(abs(x1[:n]).max(),1e-9)); V=V.copy(); th=th.copy()
            if a<1 and k is not None: lam=lam-d*(1-a)
            th[nb]+=a*x1[:n]; V[nb]=np.maximum(V[nb]+a*x1[n:],.05)
        return V,th,lam,False
    def tangente(V,th):
        """dV/dλ em todas as barras: a que mais cai vira o parâmetro da continuação (parametrização local)"""
        nonlocal ncalc
        lu=sl.splu(nrc.jac(Y,Sg,Sl,lo,hi,Vr,ep,V,th,nb),permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=.001,options=dict(SymmetricMode=True)); ncalc+=1; return lu.solve(-dF)[n:]
    kobs=None; falhas=0
    while len(L)<70:
        if k is None:
            V2,t2,l2,ok=corrige(V,th,lam+dl,None,0,7)
            if ok and abs(V2[nb]-V[nb]).max()<.07:
                queda=(V[nb]-V2[nb])/dl; V,th,lam=V2,t2,l2; L.append(lam); VV.append(V[obs].copy())
                if lam>=lmax: break
                if queda.max()*dl<.012: dl=min(dl*1.7,dlm)
                elif queda.max()*dl>.03: k=nb[queda.argmax()]
            else:
                dl/=3
                if dl<dl0/40: k=nb[abs(tangente(V,th)).argmax()]
        else:
            V2,t2,l2,ok=corrige(V,th,lam,k,V[k]-passo,10)
            if not ok:
                passo/=2; falhas+=1
                if passo<.0015 or falhas>14: break
                if falhas%2==0: k=nb[abs(tangente(V,th)).argmax()]
                continue
            V,th,lam=V2,t2,l2; L.append(lam); VV.append(V[obs].copy()); passo=min(passo*1.4,.03)
            if lam<.6*max(L) or V[k]<vfim or lam<0 or (max(L)>0 and L.index(max(L))<len(L)-14): break
            if len(L)%2==0: k=nb[abs(tangente(V,th)).argmax()]
    j=int(np.argmax(L)); kobs=obs[(VV[0]-VV[j]).argmax()]; k=kobs
    return np.array(L),np.array(VV),ncalc,k
if __name__=='__main__':
    D=Dia('2026-12-28'); x=D.monta(int(sys.argv[1])); r=foto(x); 
    for u in sys.argv[2].split(','):
        obs=np.array([i for i in range(nN) if NO[i][2]==u and PR[i]]); dS,P0=direcao(r,u); T=time.time(); L,VV,nc_,k=continuado(r,dS,obs); j=L.argmax()
        print(u,'carga',round(P0),'pontos',len(L),'fatorações',nc_,'%.1fs'%(time.time()-T),'λmax %.3f'%L.max(),'margem MW',round(L.max()*P0),'passou do nariz',j<len(L)-1,'crítica',nmb(k) if k is not None else None,'V0',VV[0][list(obs).index(k)].round(3) if k is not None else '','Vnariz',VV[j][list(obs).index(k)].round(3) if k is not None else '','fim λ',L[-1].round(2))
