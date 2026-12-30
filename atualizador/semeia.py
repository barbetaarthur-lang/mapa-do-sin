import sys,json,collections,datetime as dt,os
sys.path.insert(0,'atualizador'); import atualiza as A
from multiprocessing import get_context
sis=A.le('sistema.json'); D0,DF=sis['d0'],A.iso(A.dia_(sis['d0'])+dt.timedelta(sis['n']-1)); H0=sis['hd0']
def le(ch):
    M=collections.defaultdict(collections.Counter); N=collections.defaultdict(set); B=collections.defaultdict(lambda:collections.defaultdict(lambda:[0.0,0])); H={}; cache={}
    f=A.baixa(f'geracao_usina_2_ho/GERACAO_USINA-2_{ch}.csv')
    if f is None: return ch,None
    cab=f.readline().rstrip('\r\n').split(';'); I={k:i for i,k in enumerate(cab)}; a,b,c,d,e,g,v,cg=(I[k] for k in('din_instante','nom_usina','nom_tipousina','cod_modalidadeoperacao','nom_tipocombustivel','id_ons','val_geracao','ceg'))
    for l in f:
        x=l.rstrip('\r\n').split(';')
        if len(x)!=len(cab): continue
        t=x[a]; m=t[:7]; N[m].add(t)
        k=(x[b],x[c],x[d],x[e],x[cg])
        if k not in cache:
            z=[q.strip() for q in k]; cl=A.classe(*z); cache[k]=cl or ('nuc' if z[1]=='NUCLEAR' else 'fos' if z[1]=='TÉRMICA' else 0)
        cl=cache[k]
        if not cl: continue
        w=A.num(x[v])
        if w is None: continue
        M[m][cl]+=w; dia=t[:10]
        if cl=='bio' and D0<=dia<=DF: q=B[dia][k]; q[0]+=w; q[1]+=1
        if dia>=H0 and cl in('mmgd','bio','pct'): H.setdefault(dia,[[0.0,0.0] for _ in range(24)])[int(t[11:13])][cl!='mmgd']+=w
    return ch,({m:dict(v) for m,v in M.items()},{m:len(s) for m,s in N.items()},{d:sum(s/n for s,n in q.values()) for d,q in B.items()},H)
ar=[str(y) for y in range(2000,2022)]+[f'{y}_{m:02d}' for y in range(2022,2027) for m in range(1,13)]
M,N,B,H={},{},{},{}
with get_context("fork").Pool(4) as p:
    for ch,r in p.imap_unordered(le,ar):
        if r is None: print('faltou',ch); continue
        M.update(r[0]); N.update(r[1]); B.update(r[2]); H.update(r[3])
q=len(sis['mon']['SIN']); ms=[f'{2000+i//12}-{i%12+1:02d}' for i in range(q)]
g=lambda m,c:round(M.get(m,{}).get(c,0)/N[m]) if m in N else 0
sis['mx']=[[g(m,c) for c in('mmgd','bio','pct')] if m in N else None for m in ms]
dias=[A.iso(A.dia_(D0)+dt.timedelta(i)) for i in range(sis['n'])]
sis['bio']=[round(B.get(d,0)) for d in dias]
hd=[A.iso(A.dia_(H0)+dt.timedelta(i)) for i in range(len(sis['hr']['SIN']))]; sis['hx']=[[[round(a),round(b)] for a,b in H[d]] if d in H else None for d in hd]
open('data/sistema.json','w',encoding='utf-8').write(A.texto(sis))
print('meses sem arquivo',[m for m in ms if m not in N])
print('ano: térmica balanço | bio pct fos nuc soma | solar balanço | mmgd')
for y in range(2000,2027):
    ix=[i for i,m in enumerate(ms) if m[:4]==str(y)]; av=lambda f:round(sum(f(i) for i in ix)/len(ix)); mo=sis['mon']['SIN']
    b=[av(lambda i:g(ms[i],c)) for c in('bio','pct','fos','nuc')]; print(y,av(lambda i:mo[i][1]),'|',*b,sum(b),'|',av(lambda i:mo[i][3]),'|',av(lambda i:g(ms[i],'mmgd')))
print('piores meses (bio+pct>térmica ou mmgd>solar):',[(m,sis['mon']['SIN'][i][1],sis['mx'][i],sis['mon']['SIN'][i][3]) for i,m in enumerate(ms) if sis['mx'][i] and (sis['mx'][i][1]+sis['mx'][i][2]>sis['mon']['SIN'][i][1] or sis['mx'][i][0]>sis['mon']['SIN'][i][3]+50)][:12])
u=A.le('usinas.json'); lab=[]
for p in u:
    p.pop('bio',None)
    if p['t']=='t' and A.classe(p['n'],'TÉRMICA','',p['cb'] or '',p['ceg'] if isinstance(p['ceg'],str) else '')=='bio': p['bio']=1; lab.append(p['n'])
open('data/usinas.json','w',encoding='utf-8').write(A.texto(u)); print(len(lab),'usinas a biomassa no mapa'); print([p['n'] for p in u if p['t']=='t' and (p['cb'] or '').startswith('Res') and not p.get('bio')])
