import sys; sys.path.insert(0,'/home/claude/mapa-do-sin/modelo'); from regiao import *
D='/home/claude/mapa-do-sin/data/'; ML=json.load(open(D+'linhas.json'))
D0=sys.argv[1] if len(sys.argv)>1 else '2026-12-28'
G,LD,F,_=injecoes(D0); P,F_,th,info,sob=resolve(D0)
n1=np.full((24,ml),np.nan)
for h in range(24):
    f=F_[h]; pc=np.abs(f[:,None]+LO*f[None,:])/Ce[:,None]*100; pc[:,rad]=np.nan; np.fill_diagonal(pc,np.nan); n1[h]=np.nanmax(pc,1)
# circuitos -> ligação do mapa
por=collections.defaultdict(list)
for k,l in enumerate(LN): r=l['r']; por[frozenset((r['nom_subestacao_de'],r['nom_subestacao_para'])),nk(r['kv'])].append(k)
saida=[]; cas=0; usados=set()
for q,M1 in enumerate(ML):
    if M1['dc']:
        t_=' '.join(M1['o']+M1['n']).upper(); k_='mad' if 'PORTO VELHO' in t_ else 'ita' if 'IBI' in t_ else 'est' if 'ESTREITO' in t_ else 'rio' if 'RIO' in t_ else None
        saida.append(dict(f=[int(round(dia.CCF[h][k_]))*(1 if re.search('PORTO VELHO|IGUA|XING',M1['o'][0].upper()) else -1) for h in range(24)],c=None,p=None,s=None,a=None,b=None) if k_ else None); print('CC',M1['o'],k_,saida[-1]['f'][::6] if saida[-1] else None); continue
    ks=por.get((frozenset(M1['o']),nk(M1['kv'])),[]); ks=[k for k in ks if k not in usados] or ks
    if len(M1['o'])<2 or not ks: saida.append(None); continue
    if sum(1 for z in ML if frozenset(z['o'])==frozenset(M1['o']) and nk(z['kv'])==nk(M1['kv']))>1:     # mesmo par em traçados diferentes: separa pelos circuitos
        q2=[]
        for c in M1['c']:
            t_=[k for k in ks if k not in q2 and abs((LN[k]['km'] or 0)-(c[3] or 0))<.06 and abs((LN[k]['x0'] or 0)-(c[5] or 0))<.006]
            if t_: q2.append(t_[0])
        ks=q2 or ks
    usados|=set(ks); cas+=len(ks); s=np.array([1 if NO[I[k]][0]==M1['o'][0] else -1 for k in ks]); fl24=(F_[:,ks]*s).sum(1); cap=C_[ks]
    pc=np.abs(F_[:,ks])/cap*100; tem_=~np.all(np.isnan(cap)); a=I[ks[0]] if s[0]==1 else J[ks[0]]; b1=J[ks[0]] if s[0]==1 else I[ks[0]]
    saida.append(dict(f=[int(round(v)) for v in fl24],c=int(round(np.nansum(cap))) if not np.any(np.isnan(cap)) else None,p=[round(float(v),1) for v in np.nanmax(pc,1)] if tem_ else None,s=[round(float(v),1) for v in np.nanmax(n1[:,ks],1)] if tem_ and not np.all(np.isnan(n1[:,ks])) else None,a=int(a),b=int(b1)))
print('ligações do mapa',len(ML),'com fluxo',sum(x is not None for x in saida),'circuitos',cas,'de',ml); print('sem fluxo',[(M1['o'],M1['kv']) for M1,x in zip(ML,saida) if x is None and not M1['dc']][:20])
xy={}
for r in SE: xy.setdefault((r['nom_subestacao'],r['id_estado']),(float(r['val_longitude'] or 0),float(r['val_latitude'] or 0)))
bon={}
for M1 in ML:
    for o,n in zip(M1['o'],M1['n']): bon.setdefault(o,n)
nos=[]
for i,(nm,k_,uf) in enumerate(NO):
    c=xy.get((nm,uf)); nos.append([bon.get(nm,nm.title()),k_,uf,round(c[0],3) if c else None,round(c[1],3) if c else None])
print('nós sem coordenada',sum(1 for x in nos if x[3] is None))
ref=ix[('IBIUNA',500,'SP')]; A_=np.degrees(th-th[:,[ref]]); viv=set(vivo.tolist())
reg=[]
for h in range(24):
    o=regiao(G[h],F_[h]); e=[round(-info[h][1]+info[h][3]),round(info[h][1]+info[h][2])]; reg.append(dict(p=e,n=[round(float(min(v,3e4))) for v in o['n'][0]],s=[round(float(min(v,3e4))) for v in o['n1'][0]],q=[int(o['n1'][1][k]) for k in(0,18,36,54)]))
l2m={}; 
for q,x in enumerate(saida):
    if x:
        for k in por[frozenset(ML[q]['o']),nk(ML[q]['kv'])]: l2m[k]=q
for r in reg: r['q']=[l2m.get(k) for k in r['q']]
val={}
for nm,a,b_,j in(('N-NE','N','NE',1),('N-SE','N','SE',2),('NE-SE','NE','SE',3)):
    c=corr(th,F_,a,b_); cc=np.array([x[5] for x in info]); m_=np.array([x[j] for x in info],float); val[nm]=dict(m=[int(round(v)) for v in m_],c=[int(round(v+(q if j==2 else 0))) for v,q in zip(c,cc)])
print({k:(round(np.mean(np.abs(np.array(v['m'])-np.array(v['c'])))),round(np.corrcoef(v['m'],v['c'])[0,1],3)) for k,v in val.items()})
J_=dict(dia=D0,nos=nos,ang=[[round(float(v),1) if i in viv else None for i,v in enumerate(l)] for l in A_],lin=saida,reg=reg,val=val,ref=ref)
t=json.dumps(J_,ensure_ascii=False,separators=(',',':')).replace('NaN','null'); open(D+'fluxo.json','w').write(t); print(len(t)/1e6,'MB')
z=np.array([x['p'] for x in saida if x and x['p']]); print('por hora >80%',(z>80).sum(0),'>70',(z>70).sum(0),'mediana 19h',np.nanmedian(z[:,19]))
for h in(3,9,14,19): r=reg[h]; print(h,r['p'],'N-1: +NE',r['s'][0],'+N',r['s'][18],'-NE',r['s'][36],'-N',r['s'][54],[ML[q]['n'] if q is not None else None for q in r['q']])
i=np.argsort(A_[14]); i=[k for k in i if k in viv]; print('ângulos 14h',[(nos[k][0],round(A_[14][k])) for k in i[:5]],[(nos[k][0],round(A_[14][k])) for k in i[-5:]])
