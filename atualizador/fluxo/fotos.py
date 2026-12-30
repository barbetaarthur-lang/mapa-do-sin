"""24 fotos do dia: V, θ, P, Q, carregamento e curvas PV"""
from pv import *
from multiprocessing import get_context
import nr
ML=json.load(open(DT+'linhas.json',encoding='utf-8')); HB=19
por=collections.defaultdict(list)
for k,l in enumerate(LN): z=l['r']; por[frozenset((z['nom_subestacao_de'],z['nom_subestacao_para'])),nk(z['kv'])].append(k)
KS=[]; usados=set()                                       # linhas do mapa → circuitos do modelo
for M1 in ML:
    if M1['dc']: KS.append(None); continue
    ks=por.get((frozenset(M1['o']),nk(M1['kv'])),[]); ks=[k for k in ks if k not in usados] or ks
    if len(M1['o'])<2 or not ks: KS.append(None); continue
    if sum(1 for z in ML if frozenset(z['o'])==frozenset(M1['o']) and nk(z['kv'])==nk(M1['kv']))>1:
        q2=[]
        for c in M1['c']:
            t=[k for k in ks if k not in q2 and abs((LN[k]['km'] or 0)-(c[3] or 0))<.06 and abs((LN[k]['x0'] or 0)-(c[5] or 0))<.006]
            if t: q2.append(t[0])
        ks=q2 or ks
    usados|=set(ks); KS.append(ks)
LIMA=np.array([l['lim'] or np.nan for l in LN]); KVL=np.array([l['kv'] for l in LN]); CAPM=np.sqrt(3)*KVL*LIMA/1000
def amostra(L,vk,n=13):
    """poucos pontos ao longo do arco da curva, sem perder a ponta do nariz"""
    j=int(L.argmax()); s=np.r_[0,np.cumsum(np.hypot(np.diff(L/max(L.max(),1e-9)),np.diff(vk)*2.2))]; ii=set(np.abs(s[:,None]-np.linspace(0,s[-1],n)[None]).argmin(0).tolist())|{0,j}; return sorted(ii)
def hora(h):
    x=DIA.monta(h)
    for c in[x['c']]+[c for c in(2,4,6) if c!=x['c']]:      # se não fechar, parte dos tapes e tensões de outro caso da EPE
        r=foto(dict(x,c=c))
        if r['ok']: break
    if not r['ok']: return h,None
    V=r['V'];th=r['th']; at=r['at']; o=dict(h=h); A=np.degrees(th[:nN]-th[REFB]); vivo=PR[:nN]
    o['V']=[int(round(V[i]*1000)) if vivo[i] else None for i in range(nN)]; o['A']=[round(float(A[i]),1) if vivo[i] else None for i in range(nN)]
    # balanço por barra: o que entra pelos transformadores, pela geração e carga locais, pelos bancos e pelos compensadores
    e2=np.arange(len(RA))>=nL_; Sin=np.zeros(NT,complex); np.add.at(Sin,f_[e2],-r['Sf'][e2]); np.add.at(Sin,t_[e2],-r['St'][e2]); Sin[:nN]+=(r['PP']-r['Sl'])[:nN]
    on=np.bincount(chn[r['on']],chq[r['on']],minlength=NT); ban=(FIXO+on)[:nN]*V[:nN]**2; dyn=np.where(r['qm']-r['qn']>.5,r['qg'],0)[:nN]
    o['P']=[int(round(v)) for v in Sin[:nN].real]; o['Q']=[int(round(v)) for v in Sin[:nN].imag]; o['B']=[int(round(v)) for v in ban]; o['C']=[int(round(v)) for v in dyn]
    I=np.maximum(abs(r['Sf'][:nL_])/V[f_[:nL_]],abs(r['St'][:nL_])/V[t_[:nL_]])/CAPM*100; li=[]
    for q,ks in enumerate(KS):
        if ks is None: li.append(None); continue
        s=np.array([NO[f_[k]][0]==ML[q]['o'][0] for k in ks]); sd=np.where(s,r['Sf'][ks],r['St'][ks]).sum(); sp_=np.where(s,r['St'][ks],r['Sf'][ks]).sum(); g=I[ks]
        li.append([int(round(sd.real)),int(round(sd.imag)),int(round(sp_.imag)),round(float((sd+sp_).real),1),round(float(np.nanmax(g)),1) if not np.all(np.isnan(g)) else None])
    qr=r['qg'][REFB]; o['ref']=[int(round(V[REFB]*1000)),int(round(r['PP'][REFB]+r['folga'])),int(round(qr))]      # o que a barra de referência gera
    o['fl']=[round(float(v),1) for v in r['Sf'].real[:nL_]]; o['lin']=li; fE=max(x['cc'][nEMA],0)/max(x['cc'][nEMA]+x['cc'][nTRI],1); bi=r['bip']+r['dcc']
    o['cc']=dict(mad=round(x['cc'][nARA]),ita=round(DIA.it[h]),est=round(bi*fE),rio=round(bi*(1-fE)))
    # relatório de convergência: da tensão plana até a solução, com os controles já ajustados
    ct=(((r['qm']-r['qn'])>.5)&at); ct[REFB]=False; pv_=np.where(ct)[0]; pq_=r['nb'][~ct[r['nb']]]; Vp=np.ones(NT); Vp[pv_]=V[pv_]; Vp[REFB]=V[REFB]
    Sl=r['Sl']/100; tp=np.zeros(NT); tp[kdc]=LUdc.solve((r['PP']/100-Sl.real*(r['PP'].sum()/r['Sl'].real.sum())+PSH)[kdc]); Vp=np.where(ct,Vp,nivel(np.where(at,Vp,1.),r['RAx'],at)); Vp[REFB]=V[REFB]
    V9,_,okp,hp=nr.solve(r['Y'],r['PP']/100+1j*np.where(ct,0,r['q']),Vp,tp,pv_,pq_,tol=1e-7,it=30,vmax=9.,Sl=Sl); okp=okp and abs(V9-V)[at].max()<.01
    pe=(r['Sf']+r['St']); o['res']=dict(nb=int(at.sum()),nr=int((at[f_]&at[t_]).sum()),conv=[float('%.3g'%(v*100)) for v in hp] if okp else None,per=round(pe.real.sum()),car=round(r['Sl'].real.sum()),qcar=round(r['Sl'].imag.sum()),qlin=round(float((RA[:nL_,4]*100*(V[f_[:nL_]]**2+V[t_[:nL_]]**2)/2).sum())),rea=round(float(ban[ban<0].sum())),cap=round(float(ban[ban>0].sum())),din=round(float(dyn.sum())),dcc=round(r['dcc']),bip=round(r['bip']),med=[round(x['med'][k]) for k in('ne','ns','ts','ss')],mv=int((r['MV']!=np.arange(NT)).sum()))
    f=lambda a,b:(r['Sf'].real[(SI==a)&(SJ==b)].sum()+r['St'].real[(SI==b)&(SJ==a)].sum()); o['res']['cal']=[round(f('N','NE')),round(f('N','SE')+bi),round(f('NE','SE')),round(f('S','SE'))]
    pv={}
    for u in UFS:
        obs=np.array([i for i in range(nN) if NO[i][2]==u and PR[i]]); 
        if not len(obs) or (u,h) not in DIA.C: continue
        try: dS,P0=direcao(r,u); L,VV,_,k=continuado(r,dS,obs)
        except Exception as e: print(h,u,repr(e)[:80]); continue
        j=int(L.argmax()); fim=j<len(L)-1; kk=list(obs).index(k) if k is not None else int((VV[0]-VV[j]).argmax()); ii=amostra(L,VV[:,kk])
        pv[u]=dict(p=round(float(r['Sl'].real[UFN==u].sum())),l=[round(float(L[i])*P0) for i in ii],n=ii.index(j) if fim else None,k=int(obs[kk]),b=[int(i) for i in obs],v=[[int(round(v*1000)) for v in VV[ii][:,z]] for z in range(len(obs))])
    o['pv']=pv
    pickle.dump({k:r[k] for k in r if k not in('Yf','Yt')},open(T+f'foto{h:02d}.pkl','wb'))
    return h,o
def so_barra(i):
    try: L,VV,_,k=continuado(RB,direcao1(RB,i),np.array([i]),lmax=200.,dl=1.,dlm=25.,esc=20.)
    except Exception as e: return i,None
    j=int(L.argmax()); ii=amostra(L,VV[:,0],11); return i,[[round(float(L[z])*100) for z in ii],[int(round(VV[z,0]*1000)) for z in ii],ii.index(j) if j<len(L)-1 else None]
DIA=RB=None
def calcula(d,nc_):
    """fotos das 24 horas, com a curva por estado, e a curva de cada barra na hora HB"""
    global DIA,RB
    t0=time.time(); DIA=Dia(d); REFU.update({u:.3*max(DIA.C.get((u,h),0) for h in range(24)) for u in UFS})
    with get_context('fork').Pool(nc_) as p: R_=dict(p.imap_unordered(hora,range(24)))
    ok=[h for h in range(24) if R_[h]]; print('fotos em',round(time.time()-t0),'s; sem solução:',[h for h in range(24) if not R_[h]] or 'nenhuma',flush=True)
    if not ok: return R_,{},HB
    hb=min(ok,key=lambda h:abs(h-HB)); RB=pickle.load(open(T+f'foto{hb:02d}.pkl','rb')); t0=time.time()
    with get_context('fork').Pool(nc_) as p: PB=dict(p.imap_unordered(so_barra,[i for i in range(nN) if PR[i]],chunksize=8))
    print('curvas de barra em',round(time.time()-t0),'s; sem curva:',sum(v is None for v in PB.values()),flush=True); return R_,PB,hb
