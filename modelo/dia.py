import sys; sys.path.insert(0,'/home/claude/mapa-do-sin/modelo'); from modelo import *
import datetime as dt
key=lambda c:(re.search(r'(\d{6})-\d',str(c or '')) or [None,None])[1]
wb=openpyxl.load_workbook(R+'ListaUsinas.xlsx'); eb=collections.defaultdict(list)
for n,nm,c,t,uf,p in list(wb['Usinas'].iter_rows(values_only=True))[1:]:
    if key(c): eb[key(c)].append((n,float(p or .1)))
cj=collections.defaultdict(list)
for r in rd('RELACIONAMENTO_USINA_CONJUNTO.csv.gz'):
    if not r['dat_fimrelacionamento'] and key(r['ceg']): cj[r['id_ons_conjunto']].append(key(r['ceg']))
# pesos de carga por estado e cenário
UFn={}
for n,b in B.items():
    u=pn(b)[1]; UFn[n]=u if u in UFs else None
arU=collections.defaultdict(collections.Counter)
for n,b in B.items():
    if UFn[n]: arU[b['ar']][UFn[n]]+=1
CARGA={}
for c in '246':
    _,Bc,_,_,_=pwf.le(R+f'epe{c}.pwf.gz'); Z={}
    for n,b in Bc.items():
        if not b['on'] or b['Pl']<=0 or n not in B: continue
        u=UFn.get(n) or (arU[b['ar']].most_common(1)[0][0] if arU[b['ar']] else None); w=part(n)
        if w is None or not u: continue
        Z[u]=Z.get(u,0)+b['Pl']*w
    CARGA[c]=Z
AR={'BASE':'BA SE','BAOE':'BA','ALPE':'AL PE','PBRN':'PB RN','CE':'CE','PI':'PI','TON':'TO','PA':'PA','MA':'MA','AP':'AP','AM':'AM','RR':'RR','RJ':'RJ','SP':'SP','MG':'MG','ES':'ES','MT':'MT','MS':'MS','DF':'DF','GO':'GO','AC':'AC','RO':'RO','PR':'PR','SC':'SC','RS':'RS'}
SUBA={'SE':'RJ SP MG ES MT MS DF GO AC RO','S':'PR SC RS','NE':'BASE BAOE ALPE PBRN CE PI','N':'TON PA MA AP AM RR'}; SU={a:s for s,l in SUBA.items() for a in l.split()}
Lc=json.load(gzip.open(R+'carga.json.gz','rt')); GER=rd('ger.csv.gz'); INT=rd('INTERCAMBIO_NACIONAL_2026.csv.gz'); BAL=rd('BALANCO_ENERGIA_SUBSISTEMA_2026.csv.gz')
no=lambda nm,kv,uf:ix[(nm,kv,uf)]
def carga(d):
    o={}
    for a in AR:
        for x in Lc.get(a+d,[]):
            t=dt.datetime.fromisoformat(x['din_referenciautc'][:19])-dt.timedelta(hours=3,minutes=30) if x['din_referenciautc'][14:16]=='30' else dt.datetime.fromisoformat(x['din_referenciautc'][:19])-dt.timedelta(hours=4)
            if t.strftime('%Y-%m-%d')==d: o.setdefault((a,t.hour),[]).append(x['val_cargaglobalsmmgd'])
    return {k:sum(v)/len(v) for k,v in o.items()}
def fluxoCC(d):
    o=collections.defaultdict(list)
    for r in rd(f'PROGRAMACAO_FLUXO_CONTROLADO_{d.replace("-","_")}.csv.gz'): o[r['nom_elementofluxocontrolado'],(int(r['num_patamar'])-1)//2].append(float(r['val_carga']))
    return {k:sum(v)/len(v) for k,v in o.items()}
subn=np.array([None]*nN,dtype=object)
for l in LN: subn[l['i']],subn[l['j']]=l['ss']
ARA=XIN=EST=TRIO=GAR=0; CCF={}
def injecoes(d):
    C=carga(d); F=fluxoCC(d); S_=[]; cen=lambda h:'2' if 7<=h<=17 else '4' if h>=18 else '6'
    P=np.zeros((24,nN)); pq=collections.defaultdict(float); perd=0; itaipu50=np.zeros(24); mad=np.zeros(24)
    for g in GER:
        if not g['din_instante'].startswith(d): continue
        v=float(g['val_geracao'] or 0); h=int(g['din_instante'][11:13])
        if not v: continue
        if 'MMGD' in g['nom_usina']: continue
        if 'PQU' in g['nom_usina']: pq[g['id_estado'],h]+=v; continue
        if g['id_ons']=='PYIT50': itaipu50[h]+=v; continue
        if g['id_estado']=='RO' and re.search('JIRAU|S(AN)?TO.? ?ANT',g['nom_usina'].upper()): mad[h]+=v; continue
        k=key(g['ceg']); bs=eb.get(k) or [z for q in cj.get(g['id_ons'],[]) for z in eb.get(q,[])]; bs=[(part(n),p) for n,p in bs]; bs=[(w,p) for w,p in bs if w is not None]
        if bs: t=sum(p for _,p in bs); P[h]+=sum(v*p/t*w for w,p in bs)
        else: pq[g['id_estado'],h]+=v; perd+=v/24
    for (u,h),v in pq.items():
        w=CARGA[cen(h)].get(u); 
        if w is None: w=CARGA[cen(h)]['PA']
        P[h]+=v*w/w.sum()
    # corrente contínua
    pv5=no('C.PORTO VELHO',500,'RO') if ('C.PORTO VELHO',500,'RO') in ix else None
    ibi=no('IBIUNA',345,'SP'); P[:,ibi]+=itaipu50
    H=lambda n,h:F.get((n,h),0)
    for h in range(24):
        btb=H('BtB 1 CPV - T2',h)+H('BtB 2 CPV - T2',h); P[h,no('C.PORTO VELHO',230,'RO')]+=btb; P[h,ARA]+=max(0,mad[h]-btb)
        e=H('Polo 1 XNG-EST - T2',h)+H('Polo 2 XNG-EST - T2',h); r_=H('Polo 3 Xingu - Terminal Rio - T2',h)+H('Polo 4 Xingu - Terminal Rio - T2',h)
        CCF[h]=dict(mad=max(0,mad[h]-btb),ita=itaipu50[h],est=e,rio=r_)
        P[h,XIN]-=e+r_; P[h,EST]+=e; P[h,TRIO]+=r_
        P[h,GAR]+=H('GARABI 1B - T1',h)+H('GARABI 2B - T1',h)
    ger=P.copy(); LD=np.zeros((24,nN))
    for (a,h),v in C.items():
        us=AR[a].split(); w=sum(CARGA[cen(h)][u] for u in us if u in CARGA[cen(h)]); LD[h]+=v*w/w.sum()
    return ger,LD,F,perd
def acha(rx,kv):
    q=[a for a in NO if a[1]==kv and re.search(rx,a[0])]; return q
if __name__=='__main__':
    for rx,kv in((r'ARARAQ',500),(r'XINGU',500),(r'ESTREITO',500),(r'T.*RIO$|TERMINAL',500),(r'GARABI',500),(r'PORTO VELHO',500),(r'^ITA$|ITA ',500),(r'COL.*PV',500)): print(rx,acha(rx,kv))
