import sys; sys.path.insert(0,'/home/claude/mapa-do-sin/modelo'); import pwf,dc,numpy as np,math
R='/home/claude/mapa-do-sin/rede/'
for c in '12345678':
    S,B,L,G,A=pwf.le(R+f'epe{c}.pwf.gz')
    if c=='1': print(S['DCSC'])
    P={n:b['Pg']-b['Pl'] for n,b in B.items() if b['on']}
    ac={int(l[0:4]):int(l[5:12]) for l in S['DCNV']}; tp={int(l[0:4]):l[21:23].strip() or l[23] for l in S['DCNV']}
    for l in S['DCNV']:
        i=int(l[0:4]); v=next(x for x in S['DCCV'] if int(x[0:4])==i); w=float(v[10:15]); bar=int(l[4:12]); ret=' R ' in l[20:28]
        P[bar]=P.get(bar,0)+(-w if ret else w)
    br=[]; ac_=[]
    for l in S['DCSC']:
        pass
    for r in L:
        a,b=B[r['de']],B[r['pa']]
        if not r['on'] or not a['on'] or not b['on'] or abs(r['X'])<1e-7: 
            if r['on'] and a['on'] and b['on']: r['X']=1e-5
            else: continue
        br.append((r['de'],r['pa'],r['X'],r['tap'],math.radians(r['ph'])))
        z=complex(r['R'],r['X']); y=1/z; tp_=(r['tap'] or 1)*np.exp(1j*math.radians(-r['ph'])*-1 if False else 1j*math.radians(r['ph'])); Vi=a['V']*np.exp(1j*math.radians(a['A'])); Vj=b['V']*np.exp(1j*math.radians(b['A']))
        I=(Vi/tp_-Vj)*y+1j*r['B']/2*Vi/tp_; ac_.append((Vi/tp_*np.conj(I)).real*100)
    # perdas: repartidas pela carga
    s=sum(P.values()); car=sum(b['Pl'] for b in B.values() if b['on'] and b['Pl']>0)
    for n,b in B.items():
        if b['on'] and b['Pl']>0: P[n]-=s*b['Pl']/car
    bs=[n for n,b in B.items() if b['on']]; th,fl,mk,K=dc.resolve(bs,br,P); ac_=np.array(ac_)
    sel=np.array([B[r[0]]['kv']==B[r[1]]['kv'] and 230<=B[r[0]]['kv']<999 and abs(r[2])>.004 for r in br])&~np.isnan(fl); d=fl[sel]-ac_[sel]; q=np.abs(ac_[sel])
    big=q>300
    print(c,'perdas',round(s),'ilha principal',mk.sum(),'de',len(bs),'| linhas',sel.sum(),'erro médio abs',round(np.abs(d).mean(),1),'mediana',round(np.median(np.abs(d)),1),'p95',round(np.percentile(np.abs(d),95)),'fluxo médio',round(q.mean()),'corr',round(np.corrcoef(fl[sel],ac_[sel])[0,1],4),'| >300MW: erro %',round(100*np.median(np.abs(d[big])/q[big]),1),round(100*np.percentile(np.abs(d[big])/q[big],90),1))
    if c=='1':
        i=np.argsort(-np.abs(d))[:8]; w=np.where(sel)[0][i]; print([(B[br[j][0]]['nome'],B[br[j][1]]['nome'],round(fl[j]),round(ac_[j]),round(br[j][2],4)) for j in w])
