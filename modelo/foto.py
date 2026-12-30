"""Uma foto do SIN por hora: fluxo de potência CA por Newton-Raphson"""
from redeac import *; import nr, time
DIN=np.clip(DIN,-1500,1500)
f_,t_=RA[:,0].astype(int),RA[:,1].astype(int)
def Ybarra(RA,ysh,lg=None):
    y=1/(RA[:,2]+1j*RA[:,3]); b=1j*RA[:,4]/2
    if lg is not None: y=y*lg; b=b*lg
    ti=RA[:,5]*np.exp(1j*np.radians(RA[:,7])); tj=RA[:,6]
    yff=(y+b)/abs(ti)**2; ytt=(y+b)/tj**2; yft=-y/(np.conj(ti)*tj); ytf=-y/(ti*tj); m=len(RA); i=np.arange(m)
    Yf=sp.csr_matrix((np.r_[yff,yft],(np.r_[i,i],np.r_[f_,t_])),(m,NT)); Yt=sp.csr_matrix((np.r_[ytf,ytt],(np.r_[i,i],np.r_[f_,t_])),(m,NT))
    Cf=sp.csr_matrix((np.ones(m),(i,f_)),(m,NT)); Ct=sp.csr_matrix((np.ones(m),(i,t_)),(m,NT))
    return (Cf.T@Yf+Ct.T@Yt+sp.diags(ysh)).tocsr(),Yf,Yt
# geradores: capacidade e faixa de reativo por barra
GB={}
for u in eb.values():
    for n,p in u:
        i=ps(n)
        if i is not None and PR[i]: GB[i]=GB.get(i,0)+p
QL={}; VR={c:np.full(NT,np.nan) for c in CEN}; CTRL=np.zeros(NT,bool)
for c,d in CEN.items():
    for n,b in d['B'].items():
        i=ps(n)
        if i is None or not b['on']: continue
        if i>=nN or n==m.get(NO[i]): VR[c][i]=b['V']*(B[n]['kv']/KV[i] if i<nN else 1)
        if b['t'] in(1,2) and i in GB:
            CTRL[i]=True; a=QL.get(i,(0,0)); QL[i]=(min(a[0],b['Qn'] or 0),max(a[1],b['Qm'] or 0))
for i,(a,b) in list(QL.items()):
    p=GB[i]; QL[i]=(max(a,-.6*p) if a else -.2*p,min(b,.7*p) if b else .3*p)
REN={ps(n) for n,nm,c_,t,uf,p in list(wb['Usinas'].iter_rows(values_only=True))[1:] if n in B and re.match(r'(EOL|UFV)',str(c_ or ''))}-{None}
# carga por barra e estado, por cenário. Barra da EPE sem par na rede de hoje: a carga vai para a barra modelada mais próxima.
FUT=re.compile(r'^(H2V|PCVDB|DATPE|MDIREI|SUCURI)')    # consumidores que ainda não existem em 2026, e o Paraguai
def perto_modelo(n,k=5):
    v={n}; f=[n]
    for _ in range(k):
        nx=[]
        for u in f:
            for w,_,_ in sorted(adj[u],key=lambda t:abs(t[1])):
                if w in v: continue
                v.add(w); i=ps(w)
                if i is not None and PR[i]: return i
                nx.append(w)
        f=nx
    return None
WL={}; _pm={}; PERD=collections.Counter(); IND={}
_pl={n:[d['B'][n]['Pl'] if n in d['B'] and d['B'][n]['on'] else 0 for d in CEN.values()] for n in B}
for c,d in CEN.items():
    for n,b in d['B'].items():
        if not b['on'] or b['Pl']<=0 or n not in B: continue
        i=ps(n)
        if i is None or not PR[i]:
            if FUT.match(b['nome']): PERD['futuro ou fora do SIN',c]+=b['Pl']; continue
            if n not in _pm: _pm[n]=perto_modelo(n)
            i=_pm[n]
            if i is None: PERD['sem caminho',c]+=b['Pl']; continue
        u=UFn.get(n) or (arU[b['ar']].most_common(1)[0][0] if arU[b['ar']] else None)
        if not u: PERD['sem estado',c]+=b['Pl']; continue
        w=WL.setdefault((c,u),[{},{}]); w[0][i]=w[0].get(i,0)+b['Pl']; w[1][i]=w[1].get(i,0)+b['Ql']
        z=_pl[n]                                       # grande consumidor: mesma carga em todos os patamares
        if min(z)>=20 and max(z)-min(z)<=.02*max(z): q=IND.setdefault((c,u),[{},{}]); q[0][i]=q[0].get(i,0)+b['Pl']; q[1][i]=q[1].get(i,0)+b['Ql']
for c in CEN:                                          # Alumar: na EPE a carga aparece como retificador, não como carga de barra
    for n,p in((810,288.),(811,284.),(812,208.)):
        i=ps(n) if ps(n) is not None and PR[ps(n)] else perto_modelo(n)
        if i is None: continue
        for z in(WL.setdefault((c,'MA'),[{},{}]),IND.setdefault((c,'MA'),[{},{}])): z[0][i]=z[0].get(i,0)+p; z[1][i]=z[1].get(i,0)+.35*p
def vet(d_): 
    v=np.zeros(NT); v[list(d_.keys())]=list(d_.values()); return v
WL={k:(vet(a),vet(b)) for k,(a,b) in WL.items()}; IND={k:(vet(IND[k][0]),vet(IND[k][1])) if k in IND else (np.zeros(NT),np.zeros(NT)) for k in WL}
cen=lambda h:2 if 7<=h<=17 else 4 if h>=18 else 6
UFS=sorted({u for _,u in WL}); SBU={u:s for s,l in dict(SE='RJ SP MG ES MT MS DF GO AC RO',S='PR SC RS',NE='BA SE AL PE PB RN CE PI',N='TO PA MA AP AM RR').items() for u in l.split()}
def cargaUF(d,campo='val_cargaglobalsmmgd'):
    o=collections.defaultdict(list)
    for a in AR:
        for x in Lc.get(a+d,[]):
            t=dt.datetime.fromisoformat(x['din_referenciautc'][:19])-(dt.timedelta(hours=3,minutes=30) if x['din_referenciautc'][14:16]=='30' else dt.timedelta(hours=4))
            if t.strftime('%Y-%m-%d')==d: o[a,t.hour].append(x[campo] or 0)
    r=collections.defaultdict(float)
    for (a,h),v in o.items():
        us=AR[a].split(); w=[WL[cen(h),u][0].sum() for u in us]
        for u,z in zip(us,w): r[u,h]+=sum(v)/len(v)*z/sum(w)
    return r
A_=sp.csr_matrix((np.ones(2*len(RA)),(np.r_[f_,t_],np.r_[t_,f_])),(NT,NT))
# eólicas, solares e usinas pequenas entram na alta da subestação coletora (sem a rede interna do parque)
ALVO={}; INTERNO=set()
_cg=np.zeros(NT); 
for (c,u),(a,b) in WL.items(): _cg+=a
def coletor(i):
    v={i}; f=[i]
    while f and len(v)<250:
        nx=[]
        for u in f:
            for w in sorted(set(A_.indices[A_.indptr[u]:A_.indptr[u+1]])):
                if w in v: continue
                v.add(w)
                if w<nN or 60<=KV[w]<999: return w,v-{w}
                nx.append(w)
        f=nx
    return i,set()
for i,p in GB.items():
    if (i in REN or p<40) and i>=nN and not 60<=KV[i]<999:
        j,v=coletor(i); ALVO[i]=j
        if i in REN and not any(_cg[w]>0 for w in v): INTERNO|=v
GB2={}; QL2={}
for i,p in GB.items(): j=ALVO.get(i,i); GB2[j]=GB2.get(j,0)+p
for i,(a,b) in QL.items():
    j=ALVO.get(i,i); z=QL2.get(j,(0,0)); 
    if i in REN: a,b=max(a,-.33*GB[i]),min(b,.33*GB[i])
    QL2[j]=(z[0]+a,z[1]+b)
RENP=np.zeros(NT,bool); RENP[[ALVO.get(i,i) for i in REN if i is not None]]=True
for v in(BLO,BHI,BFX): v[sorted(INTERNO)]=0
INTERNO-=set(ALVO.values()); INTERNO={i for i in INTERNO if i>=nN and _cg[i]==0}
_m=np.zeros(NT,bool); _m[sorted(INTERNO)]=True; _m[[i for a,i in ix.items() if a[2] in('UY','AR','VE')]]=True; _c=_m[f_]|_m[t_]; RA[_c,2]=0; RA[_c,3]=1e9; RA[_c,4]=0; PR[_m]=False
_nc,_l=connected_components(sp.csr_matrix((np.ones((~_c).sum()),(f_[~_c],t_[~_c])),(NT,NT)),directed=False); PR&=_l==np.bincount(_l).argmax()
print('coletores',len(set(ALVO.values())),'internas',len(INTERNO))
# elevadores: nº de unidades compatível com a potência instalada (reatância de ~14% na base da usina)
NEL=0
for i,p in GB.items():
    if p<25 or i<nN or i in ALVO: continue
    e=np.where((f_==i)|(t_==i))[0]
    if not len(e): continue
    bt=(1/np.abs(RA[e,3])).sum(); alvo=1/(.14/(p/.9/100))
    if bt<alvo: RA[e,3]*=bt/alvo; RA[e,2]*=bt/alvo; NEL+=1
# compensadores síncronos e estáticos abaixo de 230 kV (EPE), onde o cadastro do ONS não traz um na mesma subestação
VIZ=[[] for _ in range(NT)]
for a,b,c in zip(f_,t_,_c):
    if not c: VIZ[a].append(b); VIZ[b].append(a)
def perto(i,k=3):
    v={i}; f=[i]
    for _ in range(k): f=[w for u in f for w in VIZ[u] if w not in v]; v|=set(f)
    return v
COMP={}
for c,d in CEN.items():
    for n,b in d['B'].items():
        i=ps(n)
        if i is not None and i>=nN and b['on'] and b['t']==1 and i not in GB and re.search('SIN|CER',b['nome']): a=COMP.get(i,(0,0)); COMP[i]=(min(a[0],b['Qn'] or 0),max(a[1],b['Qm'] or 0))
    for z in d['cer']:
        i=ps(z['n'])
        if i is not None and i>=nN: a=COMP.get(i,(0,0)); COMP[i]=(min(a[0],z['qn']*max(z['un'],1)),max(a[1],z['qm']*max(z['un'],1)))
COMP={i:(max(a,-400),min(b,400)) for i,(a,b) in COMP.items() if PR[i] and not any(j<nN and DIN[j].any() for j in perto(i))}
# grupos de nós de alta ligados por impedância desprezível
_g=[e for e in range(len(RA)) if f_[e]<nN and t_[e]<nN and abs(RA[e,3])<6e-4]
_,GRP=connected_components(sp.csr_matrix((np.ones(len(_g)),(f_[_g],t_[_g])),(nN,nN)),directed=False)
# usinas não despachadas (o ONS só publica o total por estado): repartidas pela potência das PCH, CGH e térmicas pequenas sem medição individual
_med={key(g['ceg']) for g in GER if float(g['val_geracao'] or 0)>0 and 'PQU' not in g['nom_usina']}|{q for g in GER for q in cj.get(g['id_ons'],[])}
PEQ=collections.defaultdict(lambda:np.zeros(NT))
for n,nm,c_,t,uf,p in list(wb['Usinas'].iter_rows(values_only=True))[1:]:
    k=key(c_); i=ps(n) if n in B else None
    if k and k not in _med and i is not None and PR[ALVO.get(i,i)] and re.match(r'(PCH|CGH|UTE|UHE)',str(c_)) and float(p or 0)<=60: PEQ[UFn.get(n) or uf][i]+=float(p or 0)
PALV=np.array([ALVO.get(i,i) for i in range(NT)])
def geracao(d):
    P=np.zeros((24,NT)); pq=collections.defaultdict(float); it=np.zeros(24); mad=np.zeros(24); fora=0; sub=collections.defaultdict(float)
    for g in GER:
        if not g['din_instante'].startswith(d): continue
        v=float(g['val_geracao'] or 0); h=int(g['din_instante'][11:13])
        if not v or 'MMGD' in g['nom_usina']: continue
        if g['id_ons']=='PYIT50': it[h]+=v; continue
        if g['id_estado']=='RO' and re.search('JIRAU|S(AN)?TO.? ?ANT',g['nom_usina'].upper()): mad[h]+=v; continue
        if 'PQU' in g['nom_usina']: pq[g['id_estado'],h]+=v; continue
        k=key(g['ceg']); bs=eb.get(k) or [z for q in cj.get(g['id_ons'],[]) for z in eb.get(q,[])]; bs=[(ps(n),p) for n,p in bs]; bs=[(i,p) for i,p in bs if i is not None and PR[ALVO.get(i,i)]]
        if bs: s=sum(p for _,p in bs); 
        else: pq[g['id_estado'],h]+=v; fora+=v/24; continue
        for i,p in bs: P[h,ALVO.get(i,i)]+=v*p/s
    for (u,h),v in list(pq.items()):
        w=PEQ.get(u)
        if w is not None and w.sum()>0: k=min(v/w.sum(),.9); np.add.at(P[h],PALV,k*w); pq[u,h]=v-k*w.sum()
    return P,pq,it,mad,fora
sN=np.array([None]*NT,dtype=object); sN[:nN]=subn
# subsistema das barras de baixo: propaga pela rede
fila=[i for i in range(nN) if sN[i]]
while fila:
    prox=[]
    for i in fila:
        for j in A_.indices[A_.indptr[i]:A_.indptr[i+1]]:
            if sN[j] is None: sN[j]=sN[i]; prox.append(j)
    fila=prox
sN=np.array([x or 'SE' for x in sN]); UFN=np.array([a[2] for a in NO]+[UFn.get(n) or '' for n in PO]); SS=['SE','S','NE','N']
no2=lambda nm,kv,uf:ix[(nm,kv,uf)]
def pega(rx,kv,uf=None): return [i for a,i in ix.items() if a[1]==kv and re.search(rx,a[0]) and (not uf or a[2]==uf)][0]
nARA=pega('^ARARAQUARA 2|ARARAQ.*2',500); 
nXIN,nEMA,nTRI,nIBI,nGAR,nCPV=no2('XINGU',500,'PA'),no2('ESTREITO',500,'MG'),no2('TERMINAL RIO',500,'RJ'),no2('IBIUNA',345,'SP'),no2('CV.GARABI 1',500,'RS'),no2('C.PORTO VELHO',230,'RO'); nARA=no2('ARARAQUARA 2',500,'SP')
FAIXA={765:(.98,1.03),525:(.985,1.035),500:(1.02,1.08),440:(1.0,1.04),345:(1.0,1.045),230:(.985,1.04)}
LIMV={765:(.90,1.046),525:(.95,1.05),500:(1.0,1.10),440:(.95,1.046),345:(.95,1.05),230:(.95,1.05)}
banda=np.array([FAIXA[int(KV[i])] for i in range(nN)])
CH=np.array(CHAV); chn=CH[:,0].astype(int); chq=CH[:,1]
viz2=[set() for _ in range(nN)]
for a,b in zip(f_,t_):
    if a<nN and b<nN: viz2[a].add(b); viz2[b].add(a)
ltc=[(k,b,lo,hi,s) for k,b,lo,hi,s,_ in LTC if not _c[k] and PR[b] and KV[b]>=11]
# tapes que controlam barra remota: descobre de que lado do transformador ela está
_AD=collections.defaultdict(list)
for e,(a,b) in enumerate(zip(f_,t_)): _AD[a].append((b,e)); _AD[b].append((a,e))
def lado(k,b):
    dist={}
    for l0,ini in(('j',t_[k]),('i',f_[k])):
        v={ini:0}; f=[ini]; d=0
        while f and b not in v and d<6:
            d+=1; nx=[]
            for u in f:
                for w,e in _AD[u]:
                    if w not in v and not(u in(f_[k],t_[k]) and w in(f_[k],t_[k])): v[w]=d; nx.append(w)
            f=nx
        dist[l0]=v.get(b,99)
    return dist['j']<=dist['i']
ltc=[(k,b,lo,hi,b==t_[k] or (b!=f_[k] and lado(k,b))) for k,b,lo,hi,s in ltc]
BD=collections.defaultdict(list)
for r in INT: BD[r['din_instante'][:13]].append((r['id_subsistema_origem'],r['id_subsistema_destino'],float(r['val_intercambiomwmed'])))
class Dia:
    def __init__(s,d):
        s.d=d; s.PG,s.pq,s.it,s.mad,s.fora=geracao(d); s.C=cargaUF(d); s.CB=cargaUF(d,'val_cargaglobal'); s.F=fluxoCC(d)
    def monta(s,h):
        c=cen(h); PG=s.PG[h].copy(); PL=np.zeros(NT); QLd=np.zeros(NT); PI=np.zeros(NT); QI=np.zeros(NT)
        for u in UFS:
            if (u,h) not in s.C or (c,u) not in WL: continue
            wp,wq=WL[c,u]; ip,iq=IND[c,u]; rp=wp-ip; rq=wq-iq; C_=s.C[u,h]; f=(C_-ip.sum())/rp.sum(); PL+=ip+rp*f; PI+=ip; QI+=iq
            bruta=C_ if c!=2 else .6*C_+.4*max(s.CB.get((u,h),0),C_); QLd+=iq+rq*np.clip((bruta-ip.sum())/rp.sum(),.3,1.6)
        for (u,hh),v in s.pq.items():
            if hh==h and (c,u) in WL: w=WL[c,u][0]; PG+=v*w/w.sum()
        H=lambda n:s.F.get((n,h),0)
        btb=H('BtB 1 CPV - T2')+H('BtB 2 CPV - T2'); mad=max(0,s.mad[h]-btb)*.955
        e=H('Polo 1 XNG-EST - T2')+H('Polo 2 XNG-EST - T2'); r_=H('Polo 3 Xingu - Terminal Rio - T2')+H('Polo 4 Xingu - Terminal Rio - T2'); g=H('GARABI 1B - T1')+H('GARABI 2B - T1')
        cc=np.zeros(NT); 
        for i,v in((nCPV,btb),(nARA,mad),(nXIN,-e-r_),(nEMA,e),(nTRI,r_),(nIBI,s.it[h]*.97),(nGAR,g)): cc[i]+=v
        M_=collections.defaultdict(float)
        for a,b,v in BD[f'{s.d} {h:02d}']: M_[a,b]=v
        med=lambda a,b:M_[a,b]-M_[b,a]; ne,ns,ts,ss=med('N','NE'),med('N','SE'),med('NE','SE'),med('S','SE')
        exp={'N':ne+ns-(e+r_),'NE':-ne+ts,'SE':-ns-ts-ss+(e+r_),'S':ss}
        sup=PG+cc; s.kc={}
        for z in SS:                                   # carga do subsistema = geração − saldo exportado (balanço do ONS)
            q=(sN==z)&PR; alvo=sup[q].sum()-exp[z]; k=(alvo-PI[q].sum())/(PL[q]-PI[q]).sum(); PL[q]=PI[q]+(PL[q]-PI[q])*k; QLd[q]=QI[q]+(QLd[q]-QI[q])*float(np.clip(k,.7,1.4))**(.5 if c==2 else 1); s.kc[z]=round(float(k),3)
        return dict(h=h,c=c,PG=PG,PL=PL,QL=QLd,cc=cc,exp=exp,med=dict(ne=ne,ns=ns,ts=ts,ss=ss,cc=e+r_))
def sinais(RA=RA): pass
SI=sN[f_]; SJ=sN[t_]; fr=SI!=SJ
def limites(PG):
    qn=np.zeros(NT); qm=np.zeros(NT)
    for i,(a,b) in QL2.items():
        p=PG[i]
        if p<=.5: continue
        k=min(1.,p/max(.25*GB2[i],1)) if RENP[i] else float(np.clip(p/(.75*GB2[i]),.5 if GB2[i]>=250 else .25,1)); qn[i]+=k*a; qm[i]+=k*b
    qn[:nN]+=DIN[:,0]; qm[:nN]+=DIN[:,1]
    for i,(a,b) in COMP.items(): qn[i]+=a; qm[i]+=b
    return qn,qm
def vref(c):
    v=VR[c].copy(); pad=np.array([dict(zip((765,525,500,440,345,230),(1.0,1.01,1.05,1.02,1.02,1.015))).get(int(k),1.02) if i<nN else 1.02 for i,k in enumerate(KV)]); v=np.where(np.isfinite(v),v,pad); v[v<.9]=1.
    v[:nN]=np.clip(v[:nN],banda[:,0],banda[:,1]); return np.clip(v,.94,1.08)
