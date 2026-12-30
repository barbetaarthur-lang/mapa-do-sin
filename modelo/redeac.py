"""Rede CA do SIN: nós ≥230 kV do cadastro do ONS (R, X, B, reatores) + rede abaixo de 230 kV, transformadores e controles do caso da EPE"""
import sys,io,contextlib
sys.path.insert(0,'/home/claude/mapa-do-sin/modelo')
with contextlib.redirect_stdout(io.StringIO()): from dia import *
import pwfac; from v5 import reat
CEN={c:pwfac.le(R+f'epe{c}.pwf.gz') for c in(2,4,6)}; DB=CEN[4]
PO=[n for t,n in enumerate(LV) if keep[t]]; iL={n:nN+k for k,n in enumerate(PO)}; NT=nN+len(PO)
def ps(n): return iL[n] if n in iL else e2n.get(n)
# base de tensão
kvo=collections.defaultdict(collections.Counter)
for l in LN: kvo[l['i']][l['kv']]+=1; kvo[l['j']][l['kv']]+=1
KV=np.array([B[m[a]]['kv'] if a in m else kvo[i].most_common(1)[0][0] for i,a in enumerate(NO)]+[B[n]['kv'] for n in PO])
# ramos: f,t,r,x,b,ti,tj,fase
RA=[]
for l in LN:
    i,j,k=l['i'],l['j'],l['kv']; r=l['r']; R_=(fl(r['val_resistencia']) or 0)/100; Bc=(fl(r['val_shunt']) or 0)/100
    if not R_: R_=l['x']/12
    if not Bc and l['km']>20: Bc={230:.17,345:.3,440:.6,500:1.1,525:1.1,765:2.7}.get(int(k),.2)*l['km']/100
    RA.append((i,j,R_,l['x'],Bc,k/KV[i],k/KV[j],0.,1))
nL_=len(RA); trB=collections.Counter()
LTC=[]; LINH=[]
for _n,r in enumerate(DB['L']):
    if not r['on'] or r['ad'] or r['ap'] or r['de'] not in B or r['pa'] not in B or not B[r['de']]['on'] or not B[r['pa']]['on']: continue
    p,q=ps(r['de']),ps(r['pa'])
    if p is None or q is None or p==q: continue
    if p<nN and q<nN and NO[p][1]==NO[q][1]: continue
    x=r['X'] if abs(r['X'])>1e-5 or abs(r['R'])>1e-5 else 1e-5
    if r['tmn'] and r['tmx'] and r['tmx']>r['tmn'] and r['bc'] is not None and ps(abs(r['bc'])) is not None: LTC.append((len(RA),ps(abs(r['bc'])),r['tmn'],r['tmx'],abs(r['bc'])==r['pa'] or abs(r['bc'])!=r['de'],r['tap'] or 1.))
    LINH.append((len(RA),_n,r['tap'] or 1.)); RA.append((p,q,r['R'],x,r['B'],(r['tap'] or 1)*B[r['de']]['kv']/KV[p] if p<nN else (r['tap'] or 1),B[r['pa']]['kv']/KV[q] if q<nN else 1.,-r['ph'],0))
for (p,q),mva in trf.items():
    if p in ix and q in ix and (p[0],p[1],q[1]) in NOVOT: RA.append((ix[p],ix[q],.002*100/mva,12/mva,0.,1.,1.,0.,2))
RA=np.array(RA)
TAPC={}                         # tape de cada transformador em cada cenário da EPE
for c in CEN:
    v=RA[:,5].copy()
    for e,n_,t4 in LINH:
        z=CEN[c]['L'][n_]; assert z['de']==DB['L'][n_]['de'] and z['pa']==DB['L'][n_]['pa']; v[e]=RA[e,5]/t4*(z['tap'] or 1.)
    TAPC[c]=v
nc,lab=connected_components(sp.csr_matrix((np.ones(len(RA)),(RA[:,0].astype(int),RA[:,1].astype(int))),(NT,NT)),directed=False)
gr=np.bincount(lab); PR=lab==gr.argmax()
for a,i in ix.items():
    if a[2] in('UY','AR','VE'): PR[i]=False        # ligações internacionais sem intercâmbio no dia ficam abertas
# reatores e capacitores do cadastro do ONS
q=reat(pickle.load(open('/home/claude/mapa-do-sin/modelo/resq.pkl','rb')),None,{b:B[b]['kv'] for b in B}); FX=np.zeros(nN)
for b,v in q.items():
    i=e2n.get(b)
    if i is None:
        u=[e2n[w] for w,x,_ in adj[b] if w in e2n]
        if not u:
            u=[e2n[z] for w,x,_ in adj[b] for z,_,_ in adj[w] if z in e2n]
        if not u: continue
        i=u[0]
    FX[i]-=v
eq=[r for r in rd('EQP_CONTROLE_REATIVO.csv.gz') if not r['dat_desativacao'] and r['dat_entradaoperacao'] and r['dat_entradaoperacao']<='2026-12-28']
UR=collections.defaultdict(list); UC=collections.defaultdict(list); DIN=np.zeros((nN,2)); semd=[]
subs=collections.defaultdict(list)
for i,a in enumerate(NO): subs[a[0],a[2]].append(i)
for r in eq:
    v=fl(r['val_potreativanominal_mvar'])
    if 'Compensador' in r['nom_tipoequipamento']:
        s=subs.get((r['nom_subestacao'],r['id_estado']))
        if s: i=min(s,key=lambda i:KV[i]); DIN[i]+=[fl(r['val_limiteinferior_mvar']) or 0,fl(r['val_limitesuperior_mvar']) or 0]
        else: semd.append(r['nom_subestacao'])
        continue
    k=re.search(r'(\d{2,3})(?:P\d)?\s*kV',r['nom_equipamento'])
    if not k or not v: continue
    a=(r['nom_subestacao'],nk(float(k[1])),r['id_estado'])
    if a not in ix:
        s=subs.get((a[0],a[2])); 
        if not s: continue
        i=min(s,key=lambda i:KV[i])
    else: i=ix[a]
    (UR if 'eator' in r['nom_tipoequipamento'] else UC)[i].append(v)
FIXO=np.zeros(NT); CHAV=[]     # susceptância fixa (Mvar em 1 pu) e unidades manobráveis (nó, Mvar)
for i in range(nN):
    u=sorted(UR[i],reverse=True); alvo=min(FX[i],sum(u)); s=0
    for v in u:
        if s+v<=alvo+.35*v: s+=v; FIXO[i]-=v
        else: CHAV.append((i,-v))
    CHAV+=[(i,v) for v in UC[i]]
BS={}                          # bancos da rede de baixo, por cenário
for c in CEN:
    z=np.zeros(NT); 
    for k in CEN[c]['bk']:
        e=k['ex'] if k['pa'] and k['ex'] else k['de']; p=ps(e)
        if p is not None and p>=nN: z[p]+=k['q']
    for n,b in CEN[c]['B'].items():
        p=ps(n)
        if b['on'] and b['Sh'] and p is not None: z[p]+=b['Sh']
    BS[c]=z
BLO=np.zeros(NT); BHI=np.zeros(NT)   # bancos abaixo de 230 kV: faixa total instalada (manobrados conforme a tensão)
for k in DB['bk']:
    e=k['ex'] if k['pa'] and k['ex'] else k['de']; p=ps(e)
    if p is not None and p>=nN:
        for u,_,sh in k['g']:
            if sh<0: BLO[p]+=u*sh
            else: BHI[p]+=u*sh
BFX=np.zeros(NT)
for n,b in DB['B'].items():
    p=ps(n)
    if b['on'] and b['Sh'] and p is not None and p>=nN: BFX[p]+=b['Sh']
if __name__=='__main__':
    print('nós',nN,'barras',NT,'ramos',len(RA),'linhas ONS',nL_,'na ilha principal',PR.sum(),'nós fora',[NO[i] for i in range(nN) if not PR[i]][:20])
    print('reatores fixos',round(FIXO.sum()),'manobráveis',round(sum(v for _,v in CHAV if v<0)),'cap',round(sum(v for _,v in CHAV if v>0)),'dinâmicos',DIN.sum(0),'sem subestação',semd)
    print('LTC',len(LTC))
