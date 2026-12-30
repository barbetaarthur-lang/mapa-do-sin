import sys,io,contextlib; sys.path.insert(0,'/home/claude/mapa-do-sin/modelo')
with contextlib.redirect_stdout(io.StringIO()): from reduz import *
import math,json,openpyxl
UFs=set('AC AL AM AP BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO'.split())
# ---- nós = subestação+tensão do ONS
NO=sorted({r[k] for r in O for k in('u','v')}); ix={a:i for i,a in enumerate(NO)}; nN=len(NO)
e2n={u:ix[inv[c]] for u,c in cl.items() if inv.get(c) in ix}
comp={}
for a,b,x,n in C: comp.setdefault(tuple(sorted((a,b))),[]).append(x)
LN=[]; usou=collections.Counter()
for r in sorted(O,key=lambda r:r['x'] or 0):
    i,j=ix[r['u']],ix[r['v']]
    if i==j or r['x'] is None: continue
    x=max(r['x'],.01); a,b=m.get(r['u']),m.get(r['v']); k=tuple(sorted((a or 0,b or 0)))
    if k in comp:
        l=sorted(comp[k]); z=l[min(usou[k],len(l)-1)]; usou[k]+=1
        if z<x: x=z
    LN.append(dict(i=i,j=j,x=x/100,x0=r['x'],lim=r['lim'],limc=r['limc'],nome=r['nom_linhadetransmissao'],kv=r['kv'],km=fl(r['val_comprimento']) or 0,ss=(r['id_subsistema_terminalde'],r['id_subsistema_terminalpara']),cod=r['cod_equipamento'],r=r))
# ---- rede abaixo de 230 kV e transformadores: redução de Kron
# subestações coletoras de usinas (≥230 kV) fora do cadastro de linhas do ONS: entram quando penduradas em um único nó e com usina em operação
key=lambda c:(re.search(r'(\d{6})-\d',str(c or '')) or [None,None])[1]
wb=openpyxl.load_workbook(R+'ListaUsinas.xlsx'); eb=collections.defaultdict(list)
for n,nm,c,t,uf,p in list(wb['Usinas'].iter_rows(values_only=True))[1:]:
    if key(c): eb[key(c)].append((n,float(p or .1)))
cj=collections.defaultdict(list)
for r in rd('RELACIONAMENTO_USINA_CONJUNTO.csv.gz'):
    if not r['dat_fimrelacionamento'] and key(r['ceg']): cj[r['id_ons_conjunto']].append(key(r['ceg']))
GER=rd('ger.csv.gz'); _op=set()
for g in {(g['ceg'],g['id_ons']) for g in GER if float(g['val_geracao'] or 0)>0}:
    k=key(g[0]); _op|={n for n,_ in eb.get(k,[])}|{n for q in cj.get(g[1],[]) for n,_ in eb.get(q,[])}
_livre=[n for n,b in B.items() if b['on'] and hv(n) and n not in cl and n not in interm_s]; _vis=set(); EXTRA=set()
for n0 in _livre:
    if n0 in _vis: continue
    comp_={n0}; f=[n0]; toca=set()
    while f:
        x=f.pop()
        for y,_,_ in adj[x]:
            if y in cl: toca.add(cl[y]); continue
            if y in interm_s: toca.add(('cap',y)); continue
            if y not in comp_ and B[y]['on'] and (hv(y) or B[y]['kv']<60 or B[y]['kv']>=999): comp_.add(y); f.append(y)
    _vis|=comp_
    if len(toca)==1 and comp_&_op: EXTRA|={y for y in comp_ if hv(y)}
LV=[n for n,b in B.items() if b['on'] and (not hv(n) or n in EXTRA)]; il={n:k for k,n in enumerate(LV)}; nL=len(LV)
rows=[];cols=[];vals=[]; EE=collections.Counter()
def pos(n): return il[n]+nN if n in il else e2n.get(n)
for r in L:
    if not r['on'] or not B[r['de']]['on'] or not B[r['pa']]['on']: continue
    p,q=pos(r['de']),pos(r['pa'])
    if p is None or q is None or p==q: continue
    if p<nN and q<nN and NO[p][1]==NO[q][1]: continue
    x=r['X'] if abs(r['X'])>1e-4 else 1e-4; b=1/(x*(r['tap'] or 1)); rows+=[p,q,p,q];cols+=[q,p,p,q];vals+=[-b,-b,b,b]
Bt=sp.csr_matrix((vals,(rows,cols)),(nN+nL,nN+nL))
nc,lab=connected_components(Bt,directed=False); tem=set(lab[:nN]); keep=np.array([lab[nN+k] in tem for k in range(nL)])
K=np.where(keep)[0]+nN; Bii=Bt[K][:,K].tocsc(); Bei=Bt[:nN][:,K]; Bee=Bt[:nN][:,:nN]
lu=sl.splu(Bii); X=lu.solve(Bei.T.toarray())            # nLk x nN
Beq=Bee.toarray()-Bei@X
# transformadores do cadastro do ONS que a rede da EPE não trouxe (reatância típica de 12% na base própria)
trf=collections.defaultdict(float)
for t in TR:
    try: a,b_=nk(float(t['val_tensaoprimario_kv'])),nk(float(t['val_tensaosecundario_kv']))
    except ValueError: continue
    if a>=230 and b_>=230: trf[(t['nom_subestacao'],a,t['id_estado']),(t['nom_subestacao'],b_,t['id_estado'])]+=float(t['val_potencianominal_mva'] or 0)
NOVOT=[]
for (p,q),mva in trf.items():
    if p in ix and q in ix and mva and p[0]!='C.PORTO VELHO':
        i,j=ix[p],ix[q]; y=mva/12
        if -Beq[i,j]<.25*y: Beq[i,j]-=y; Beq[j,i]-=y; Beq[i,i]+=y; Beq[j,j]+=y; NOVOT.append((p[0],p[1],q[1]))
W=-X                            # participação de cada barra baixa nos nós
pw={LV[k-nN]:W[t] for t,k in enumerate(K)}
def part(n):
    if n in e2n: v=np.zeros(nN); v[e2n[n]]=1; return v
    return pw.get(n)
if __name__=='__main__':
    print('nós',nN,'linhas',len(LN),'barras baixas',nL,'mantidas',keep.sum())
    car=sum(b['Pl'] for b in B.values() if b['on']); per=sum(b['Pl'] for n,b in B.items() if b['on'] and part(n) is None); print('carga EPE sem caminho',round(per),'de',round(car))
    print('participação soma',W.sum(1).min(),W.sum(1).max())
