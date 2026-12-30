from foto import *
import nrc,nr
MA=np.where(PR)[0]; REFB=ps(2041)                            # referência angular (Vθ): geradores da UHE Ilha Solteira, a mesma da rede principal no caso da EPE
assert REFB is not None and PR[REFB]
MORTA=~PR
kdc=np.setdiff1d(MA,[REFB])
Bdc=sp.csr_matrix((np.r_[1/RA[:,3],1/RA[:,3],-1/RA[:,3],-1/RA[:,3]],(np.r_[f_,t_,f_,t_],np.r_[f_,t_,t_,f_])),(NT,NT)).tocsc(); LUdc=sl.splu(Bdc[kdc][:,kdc])
PSH=np.bincount(f_,np.radians(RA[:,7])/RA[:,3],minlength=NT)-np.bincount(t_,np.radians(RA[:,7])/RA[:,3],minlength=NT)
UN=collections.defaultdict(list)                     # unidades manobráveis por nó
for j in range(len(CH)): UN[chn[j]].append(j)
QLO=np.zeros(NT); QHI=np.zeros(NT)
for i,J in UN.items(): QLO[i]=chq[J][chq[J]<0].sum(); QHI[i]=chq[J][chq[J]>0].sum()
for i in range(nN):
    if not PR[i]: QLO[i]=QHI[i]=0
LB=np.array([LIMV[int(KV[i])] for i in range(nN)])+np.array([.003,-.003]); ss_=np.array([SS.index(s) if s in SS else 0 for s in sN]); _ram={}
for e,(a,b) in enumerate(zip(f_,t_)): _ram[a,b]=e; _ram[b,a]=e
def escolhe(i,alvo):
    """unidades cuja soma mais se aproxima do alvo (nunca reator e capacitor juntos)"""
    J=sorted([j for j in UN[i] if chq[j]*alvo>0],key=lambda j:-abs(chq[j])); s=0; o=[]
    for j in J:
        if abs(s+chq[j]-alvo)<abs(s-alvo): s+=chq[j]; o.append(j)
    return o
def no_alta(i):
    v={i}; f=[i]
    while f:
        nx=[]
        for u in f:
            for w in VIZ[u]:
                if w in v: continue
                if w<nN and PR[w]: return w
                v.add(w); nx.append(w)
        f=nx
    return i
def apara(MV,V,g=None,piso=.86):
    """bolsões abaixo de 230 kV que a rede de hoje não alimenta com a carga de 2030 da EPE: carga e geração passam ao nó de alta mais próximo"""
    L=[i for i in np.where(PR&(V<piso))[0] if i>=nN]
    if len(L)>150: L=sorted(L,key=lambda i:V[i])[:150]
    if g is not None: L+=[i for i in np.argsort(-g)[:6] if i>=nN and g[i]>1e-3]
    L=set(L)|{w for i in L for w in VIZ[i] if w>=nN}; n=0
    for i in L:
        if MV[i]==i: MV[i]=no_alta(i); n+=1
    return n
SENS={}
def sens_tap(args,RAx,V,th,nb):
    """dV na barra controlada por unidade de tape, pela jacobiana"""
    pa=np.full(NT,-1); pa[nb]=np.arange(len(nb)); n=len(nb); lu=sl.splu(nrc.jac(*args,V,th,nb)); U=V*np.exp(1j*th); o=np.zeros(len(ltc))
    for k0 in range(0,len(ltc),200):
        bl=ltc[k0:k0+200]; Rr=np.zeros((2*n,len(bl)))
        for c,(e,*_) in enumerate(bl):
            i,j=f_[e],t_[e]; y=1/(RAx[e,2]+1j*RAx[e,3]); a=RAx[e,5]*np.exp(1j*np.radians(RAx[e,7])); tj=RAx[e,6]
            di=U[i]*np.conj(-2*(y+1j*RAx[e,4]/2)/abs(a)**3*U[i]+y/(np.conj(a)*tj)/abs(a)*U[j]); dj=U[j]*np.conj(y/(a*tj)/abs(a)*U[i])
            for q,d in((i,di),(j,dj)):
                if pa[q]>=0: Rr[pa[q],c]-=d.real; Rr[n+pa[q],c]-=d.imag
        X=lu.solve(Rr)
        for c,(e,b,*_) in enumerate(bl): o[k0+c]=X[n+pa[b],c] if pa[b]>=0 else 0
    return o
_z=[e for e in range(len(RA)) if PR[f_[e]] and PR[t_[e]] and np.hypot(RA[e,2],RA[e,3])<6e-4 and abs(RA[e,5]/RA[e,6]-1)<.004 and RA[e,7]==0]
_,GR=connected_components(sp.csr_matrix((np.ones(len(_z)),(f_[_z],t_[_z])),(NT,NT)),directed=False)
def junta(qn,qm,a,b):
    """soma as faixas de reativo de barras coladas em uma só delas (a de maior faixa manobrável)"""
    o=[]; n=GR.max()+1; w=(qm-qn)+(b-a)*3+np.where(np.arange(NT)==REFB,1e9,0); ordem=np.lexsort((-w,GR)); rep=np.zeros(n,int); vis=np.zeros(n,bool)
    for i in ordem:
        if not vis[GR[i]]: rep[GR[i]]=i; vis[GR[i]]=True
    for v in(qn,qm,a,b): z=np.zeros(NT); np.add.at(z,rep[GR],v); o.append(z)
    return o
def nivel(V,RAx,at):
    """partida: tensões coerentes entre si (mínimos quadrados ponderados pela admitância, perto da referência)"""
    w=np.minimum(1/np.hypot(RAx[:,2],RAx[:,3]),1e5)*(at[f_]&at[t_]); r=np.log(RAx[:,5]/RAx[:,6]); m=len(w); i=np.arange(m)
    A=sp.csr_matrix((np.r_[np.ones(m),-np.ones(m)],(np.r_[i,i],np.r_[f_,t_])),(m,NT)); g=np.full(NT,2.); M=(A.T@sp.diags(w)@A+sp.diags(g)).tocsc()
    return np.exp(sl.spsolve(M,A.T@(w*r)+g*np.log(V)))
_tb={e:tp for e,b,lo,hi,s,tp in LTC}
def foto(x,log=0,maxr=26,rec=0,MV=None):
    """resolve a hora: carga por subsistema (perdas e intercâmbio medido), faixa de reativo, reatores/capacitores reais e tapes"""
    MV=np.arange(NT) if MV is None else MV; c=x['c']; Vr=vref(c); x0=x; x=dict(x)
    for k in('PG','PL','QL'): x[k]=np.bincount(MV,x0[k],minlength=NT)
    CCV=x['cc'].copy(); dcc=0.; bip=x['med']['cc']; q0n,q0m=limites(x['PG']); qn=q0n-.5*abs(CCV); qm=q0m+.1*abs(CCV); g_=(qm-qn>.5)&PR; qn=np.where(g_,qn+BLO,0)*PR; qm=np.where(g_,qm+BHI,0)*PR; bk=~g_&(BHI-BLO>.5)&PR; bk[REFB]=False; bk[:nN]=False; RAx=RA.copy(); RAx[:,5]=TAPC[c]; on=np.zeros(len(CH),bool); lin=BFX; fs={s:.965 for s in SS}
    PP=(x['PG']+x['cc'])/100; PP[MORTA]=0; w_=np.array([max(-x['cc'][nXIN],0)]+[max(x['cc'][nEMA],0),max(x['cc'][nTRI],0)]); expx=dict(x['exp'])
    def carga(): Sl=(x['PL']+1j*x['QL'])*np.array([fs[s] for s in SS])[ss_]/100; Sl[MORTA]=0; return Sl
    tem=(abs(PP)>1e-9)|(x['PL']>0)|(x['QL']!=0)|(qm-qn>.5)|bk|(abs(lin)>1e-9)|(abs(FIXO)>1e-9); tem[:nN]=True; at=PR.copy(); par=np.zeros(NT,int)-1; ordem=[]
    uni=[set(v) for v in VIZ]; fila=[i for i in range(nN,NT) if PR[i] and not tem[i] and len(uni[i])<=1]
    while fila:
        i=fila.pop()
        if not at[i]: continue
        at[i]=False; j=next(iter(uni[i]),-1); par[i]=j; ordem.append(i)
        if j>=0:
            uni[j].discard(i)
            if j>=nN and at[j] and not tem[j] and len(uni[j])<=1: fila.append(j)
    lg=at[f_]&at[t_]; nb=np.where(at)[0]; nb=nb[nb!=REFB]
    Sl=carga(); k=PP.sum()/Sl.real.sum(); th=np.zeros(NT); th[kdc]=LUdc.solve((PP-Sl.real*k+PSH)[kdc]); V=np.where(at,Vr,1.); V=nivel(V,RAx,at); H=[]; fase=1; man=np.zeros(NT)
    qn,qm,qa,qb=junta(qn,qm,QLO*PR,QHI*PR); c1=(qm-qn>.5)|(qb-qa>.5); c1[REFB]=False; c2_=(qm-qn>.5); c2_[REFB]=False; ruim=0; mex=collections.Counter(); q=None; refaz=False; EP=np.where(bk,.03,.01)
    esc=[1,.5,.25,.1,.03,0]
    for it in range(maxr):
        ysh=(FIXO+lin+np.bincount(chn[on],chq[on],minlength=NT))/100*1j*at; Y,Yf,Yt=Ybarra(RAx,ysh,lg); Sl=carga(); cc_=c1 if fase==1 else c2_; V[REFB]=Vr[REFB]
        lo=np.where(cc_,qn,0)/100; hi=np.where(cc_,qm,0)/100; lo2=np.where(bk,BLO,qa if fase==1 else 0)/100; hi2=np.where(bk,BHI,qb if fase==1 else 0)/100
        if it==0:                                            # partida: PV ideais, sem limite
            pv=np.where(c1&at)[0]; pq=nb[~c1[nb]]; V0=V.copy(); V0[pv]=Vr[pv]; V1,t1,ok,h=nr.solve(Y,PP+1j*np.where(bk,BS[c],0)/100,V0,th,pv,pq,tol=1e-3,it=30,vmax=.3,Sl=Sl)
            if ok: V,th=V1,t1; U=V*np.exp(1j*th); q=(U*np.conj(Y@U)).imag+nrc.cargaV(V,Sl)[0].imag
        if it>0 or ok:
            k=1. if it==0 or refaz else 0.; dk=.5
            while True:                                      # aperta os limites aos poucos, com passo adaptativo
                v2=V*V; l2=(np.where(cc_|bk,lo-k*np.maximum(lo+lo2*v2-q+.05,0),0),lo2); h2=(np.where(cc_|bk,hi+k*np.maximum(q-hi-hi2*v2+.05,0),0),hi2); a_=l2[0]+l2[1]*v2; b_=h2[0]+h2[1]*v2; u=np.clip((q-a_)/np.maximum(b_-a_,1e-9),.02,.98); Vr2=np.where(bk,np.clip(Vr,.99,1.03),Vr+EP*np.log(u/(1-u)))
                arg=(Y,PP+0j,Sl,l2,h2,Vr2,EP); V1,t1,ok,h=nrc.solve(*arg,V,th,nb,it=14)
                if ok:
                    V,th=V1,t1; q,_=nrc.qctl(V,l2,h2,Vr2,EP)
                    if k==0: break
                    k0=k; k=max(0.,k-dk) if k>.02 else 0.; dk=min(dk*1.5,.5)
                else:
                    if k>=1 or dk<.004: break
                    dk/=3; k=max(0.,k0-dk)
            refaz=False
        H.append((ok,len(h)-1,h[-1]))
        if not ok or (ok and it>=4 and (V1[nN:][at[nN:]]<.86).any() and rec<10):
            g=(abs(nrc.residuo(*arg,V1,t1)) if q is not None else np.zeros(NT))*at; g[REFB]=0; n=apara(MV,V1,None if ok else g) if rec<10 else 0
            if log: print(it,'ok' if ok else 'resíduo %.2f'%h[-1],'barras levadas para a alta',n,[str(B[PO[i-nN]]['nome']) if i>=nN else str(NO[i][0]) for i in np.argsort(-g)[:4]],'V<.86',(V1[at]<.86).sum())
            if n: return foto(x0,log,maxr,rec+1,MV)
            if not ok: return dict(ok=False,V=V1,th=t1,H=H,it=it)
        for i in reversed(ordem):
            j=par[i]
            if j>=0: e=_ram[i,j]; sg=1 if f_[e]==i else -1; V1[i]=V1[j]*(RAx[e,5]/RAx[e,6])**sg; t1[i]=t1[j]+np.radians(RAx[e,7])*sg
        V,th=V1,t1; U=V*np.exp(1j*th); S=U*np.conj(Y@U); Sf=U[f_]*np.conj(Yf@U); St=U[t_]*np.conj(Yt@U)
        ex={s:(Sf.real[fr&(SI==s)].sum()+St.real[fr&(SJ==s)].sum())*100 for s in SS}; pes={s:Sl.real[sN==s].sum()*100 for s in SS}
        folga=(S.real+Sl.real-PP)[REFB]*100; dif={s:ex[s]-expx[s] for s in SS}; dif['SE']=-folga-sum(dif[s] for s in SS if s!='SE'); gr=max(abs(dif[s]) for s in SS)
        for s in SS: fs[s]*=1+np.clip(dif[s]/pes[s],-.05,.05)
        # bipolos de Xingu: potência ajustada para o intercâmbio N→SE calculado bater com o medido
        nsAC=(Sf.real[(SI=='N')&(SJ=='SE')].sum()+St.real[(SI=='SE')&(SJ=='N')].sum())*100; er=nsAC+bip+dcc-x['med']['ns']
        if 1<=it<=9 and abs(er)>15 and bip>300:
            d_=float(np.clip(-er/.6,-700,700)); d_=float(np.clip(dcc+d_,-.95*bip,7900-bip))-dcc; dcc+=d_; fE=w_[1]/max(w_[1]+w_[2],1); PP[nXIN]-=d_/100; PP[nEMA]+=d_*fE/100; PP[nTRI]+=d_*(1-fE)/100; expx['N']-=d_; expx['SE']+=d_
        qr=(S.imag+Sl.imag)[REFB]*100; xr=qr-float(np.clip(qr,q0n[REFB],q0m[REFB]))     # reativo da referência além da faixa das máquinas: muda a tensão dela
        if it>=2 and abs(xr)>10: Vr[REFB]=float(np.clip(Vr[REFB]-np.clip(xr/12e3,-.008,.008),.93,1.05))
        nt=ns=0
        if it>=6 and it<maxr-3:
            if c not in SENS: SENS[c]=sens_tap(arg,RAx,V,th,nb)
            tot=collections.defaultdict(float)
            for (e,b,*_),z in zip(ltc,SENS[c]): tot[b]+=abs(z)
            for (e,b,l_,h_,s),z in zip(ltc,SENS[c]):
                if not at[b] or abs(z)<.08 or tot[b]<.25: continue
                d=min(max(V[b],.98),1.04)-V[b]
                if abs(d)>.004:
                    a=RAx[e,5]; k=RA[e,5]/_tb[e]; n=np.clip(a+np.sign(z)*np.clip(.7*d/tot[b],-.02,.02),l_*k,h_*k)
                    if abs(n-a)>1e-3: RAx[e,5]=n; nt+=1
        if fase==1 and it>=7 and gr<60 and (nt<=25 or it>=13):    # troca o ajuste contínuo pelas unidades reais mais próximas
            sobra=(q*100-np.clip(q*100,qn,qm)) if False else None
            for i in np.where((qa<0)|(qb>0))[0]:              # o que couber nos bancos fica nos bancos; o resto, nos compensadores
                al=float(np.clip(q[i]*100/V[i]**2,qa[i],qb[i])) if qm[i]-qn[i]<1 else float(np.clip((q[i]*100-.5*(max(qn[i],-60)+min(qm[i],60))*0)/V[i]**2,qa[i],qb[i]))
                gi=[w for w in range(nN) if GR[w]==GR[i] and w in UN]; J=sorted([j for w in gi for j in UN[w] if chq[j]*al>0],key=lambda j:-abs(chq[j])); s_=0
                for j in J:
                    if abs(s_+chq[j]-al)<abs(s_-al): s_+=chq[j]; on[j]=True
            q=np.where(bk,q,np.where(c2_,np.clip(0,qn,qm)/100,0)); refaz=True
            fase=2; ns=1
        elif fase==2:
            vi=np.maximum(LB[:,0]-V[:nN],V[:nN]-LB[:,1]); vi[~PR[:nN]]=-1; bl=set()
            for i in np.argsort(-vi):
                if vi[i]<=1e-4 or ns>=30: break
                if i in bl or mex[i]>=4: continue
                J=[j for z in [i]+[w for w in range(nN) if w!=i and (GRP[w]==GRP[i] or w in viz2[i])] for j in UN[z]]
                baixo=V[i]<LB[i,0]; J1=[j for j in J if on[j] and (chq[j]<0)==baixo] or [j for j in J if not on[j] and (chq[j]>0)==baixo]
                if not J1: continue
                j=min(J1,key=lambda j:abs(chq[j])); on[j]=~on[j]; ns+=1; mex[i]+=1; bl|={i}|viz2[i]
        if log: print(it,'fase',fase,'NR',len(h)-1,'folga %.0f'%folga,{s:round(float(dif[s])) for s in dif},'tap',nt,'manobra',ns)
        if fase==2 and ns==0 and gr<15 and nt<=10 and abs(xr)<40: break
    qg=q*100; qg[REFB]=(S.imag+Sl.imag)[REFB]*100
    return dict(ok=True,dcc=dcc,bip=bip,er=er,MV=MV,V=V,th=th,H=H,it=it,on=on,qg=qg,qn=qn,qm=qm,Sf=Sf*100,St=St*100,Sl=Sl*100,PP=PP*100,fs=fs,S=S*100,RAx=RAx,Y=Y,Yf=Yf,Yt=Yt,Vr=Vr2,ep=EP,folga=folga,dif=dif,h=h,ysh=ysh,at=at,nb=nb,arg=arg,q=q,lo=l2,hi=h2,x=x,ordem=ordem,par=par)
