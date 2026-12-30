"""Confere as fotos e grava data/fluxo.json e data/pv.json"""
from fotos import *
from dia import injecoes
import regiao
class Reprovado(Exception): pass
def confere(R_):
    """as fotos têm de reproduzir o dia medido; se não, ficam no site as do dia anterior"""
    ok=[h for h in range(24) if R_[h]]; ruim=[]
    if len(ok)<18: raise Reprovado(f'só {len(ok)} das 24 horas fecharam')
    for h in ok:
        o=R_[h]; V=np.array([v for v in o['V'] if v is not None])/1000; er=max(abs(a-b) for a,b in zip(o['res']['cal'],o['res']['med'])); fora=((V<.88)|(V>1.13)).sum()
        if er>150 or fora>12: ruim.append((h,round(er),int(fora)))
    if len(ruim)>3: raise Reprovado(f'horas longe do medido (hora, erro de intercâmbio, barras com tensão absurda): {ruim}')
    for h,*_ in ruim: R_[h]=None
    bom=[h for h in range(24) if R_[h]]
    for h in range(24):                                # hora sem solução: repete a mais próxima, e o mapa avisa
        if not R_[h]: k=min(bom,key=lambda z:abs(z-h)); R_[h]=json.loads(json.dumps(R_[k])); R_[h]['res']['de']=k; print('hora',h,'repete a hora',k)
    return R_
def critica(z,b):
    """barra onde o colapso acontece: a que segue caindo depois do nariz; sem ramo de baixo, a que mais caiu até ele"""
    v=np.array(z['v']); n=z['n'] if z['n'] is not None else v.shape[1]-1; q=v[:,n]-v[:,-1]
    return b[int(q.argmax())] if q.max()>=30 else b[int((v[:,0]-v[:,n]).argmax())]
def grava(d,R_,PB,hb):
    R_=confere(R_); O_=[R_[h] for h in range(24)]
    cnt=collections.defaultdict(collections.Counter)   # número da barra no caso do ONS, pelas linhas que chegam nela
    for r in O:
        if r['a']: cnt[r['u']][r['a']]+=1
        if r['b']: cnt[r['v']][r['b']]+=1
    num={a:c.most_common(1)[0][0] for a,c in cnt.items()}; nm={(a,b,c):z for a,b,c,*z in json.load(open(R+'nomes.json',encoding='utf-8'))}; nos=[]
    for i,a in enumerate(NO):
        z=nm.get(tuple(a)) or [str(a[0]).title(),None,None]; e=m.get(a); nos.append([z[0],a[1],a[2],z[1],z[2],B[e]['nome'] if e else None,num.get(a),int(KV[i])])
    G,*_=injecoes(d); reg=regiao.regioes(G,R_); c2l={k:q for q,ks in enumerate(KS) if ks for k in ks}
    for r in reg: r['q']=[c2l.get(k) for k in r['q']]
    lin=[]
    for q,M1 in enumerate(ML):
        if M1['dc']:
            tx=' '.join(M1['o']+M1['n']).upper(); k_='mad' if 'PORTO VELHO' in tx else 'ita' if 'IBI' in tx else 'est' if 'ESTREITO' in tx else 'rio' if 'RIO' in tx else None
            s=1 if re.search('PORTO VELHO|IGUA|XING',M1['o'][0].upper()) else -1; lin.append(dict(p=[o['cc'][k_]*s for o in O_]) if k_ else None); continue
        ks=KS[q]
        if ks is None: lin.append(None); continue
        s0=NO[f_[ks[0]]][0]==M1['o'][0]; a,b=(f_[ks[0]],t_[ks[0]]) if s0 else (t_[ks[0]],f_[ks[0]]); L_=[o['lin'][q] for o in O_]
        cap=np.nansum(CAPM[ks]); lin.append(dict(p=[z[0] for z in L_],q=[z[1] for z in L_],r=[z[2] for z in L_],d=[z[3] for z in L_],g=[z[4] for z in L_] if L_[0][4] is not None else None,c=int(round(cap)) if not np.any(np.isnan(CAPM[ks])) else None,a=int(a),b=int(b),n=len(ks)))
    J_=dict(dia=d,nos=nos,V=[o['V'] for o in O_],A=[o['A'] for o in O_],P=[o['P'] for o in O_],Q=[o['Q'] for o in O_],B=[o['B'] for o in O_],C=[o['C'] for o in O_],lin=lin,res=[o['res'] for o in O_],ref=int(REFB),cv=[int(i) for i in(nCPV,nARA,nXIN,nEMA,nTRI,nIBI,nGAR)],reg=reg)
    for h,o in enumerate(O_):                          # reativo da referência: o que fecha o balanço da barra
        J_['C'][h][REFB]=int(sum((x['q'][h] if x['a']==REFB else 0)+(x['r'][h] if x['b']==REFB else 0) for x in lin if x and x.get('q'))-o['Q'][REFB]-o['B'][REFB])
    PB.pop(int(REFB),None)                             # na referência a tensão é fixa e o reativo não tem limite: a curva não vale
    pv={}
    for u in UFS:
        hs=[o['pv'].get(u) for o in O_]; z=next((h for h in hs if h),None)
        if z: pv[u]=dict(b=z['b'],h=[dict(p=h['p'],l=h['l'],n=h['n'],k=critica(h,z['b']),v=h['v']) if h and h['b']==z['b'] else None for h in hs])
    for n,j in(('fluxo.json',J_),('pv.json',dict(uf=pv,hb=hb,barra={str(i):v for i,v in PB.items() if v}))):
        s=json.dumps(j,ensure_ascii=False,separators=(',',':')).replace('NaN','null'); json.loads(s); open(DT+n,'w',encoding='utf-8').write(s); print(n,round(len(s)/1e6,2),'MB')
    V=np.array([[x if x is not None else np.nan for x in o['V']] for o in O_])/1000; E_=np.array([[abs(a-b) for a,b in zip(o['res']['cal'],o['res']['med'])] for o in O_])
    print('tensões de',np.nanmin(V),'a',np.nanmax(V),'pu | maior erro de intercâmbio',E_.max(),'MW | referência',nos[REFB][:2]); print('menor folga por hora',[(h,)+min((round(max(p['l'])/(max(p['l'])+p['p']),3),u) for u,p in o['pv'].items()) for h,o in enumerate(O_) if o['pv']][::4])
