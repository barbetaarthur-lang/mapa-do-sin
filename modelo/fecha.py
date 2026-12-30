"""junta as 24 fotos em data/fluxo.json e data/pv.json"""
import sys; sys.path.insert(0,'/home/claude/mapa-do-sin/modelo')
from exporta_ca import *
R_=pickle.load(open('/tmp/ac/saida.pkl','rb')); PB=pickle.load(open('/tmp/ac/barras.pkl','rb')) if __import__('os').path.exists('/tmp/ac/barras.pkl') else {}
HS=range(24); ruim=[h for h in HS if R_.get(h) is None]; print('horas sem solução',ruim)
velho=json.load(open('/tmp/ac/fluxo_cc2.json'))                    # região de segurança térmica (fluxo linearizado)
cnt=collections.defaultdict(collections.Counter)                     # número da barra no caso do ONS, pelas linhas que chegam nela
for r in O:
    if r['a']: cnt[r['u']][r['a']]+=1
    if r['b']: cnt[r['v']][r['b']]+=1
num={a:c.most_common(1)[0][0] for a,c in cnt.items()}
nos=[]
for i,a in enumerate(NO):
    v=velho['nos'][i]; assert v[1]==a[1] and v[2]==a[2]; e=m.get(a); nos.append([v[0],a[1],a[2],v[3],v[4],B[e]['nome'] if e else None,num.get(a),int(KV[i])])
O_=[R_[h] for h in HS]
reg=json.load(open('/tmp/ac/reg.json')); c2l={k:q for q,ks in enumerate(KS) if ks for k in ks}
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
J_=dict(dia=D0,nos=nos,V=[o['V'] for o in O_],A=[o['A'] for o in O_],P=[o['P'] for o in O_],Q=[o['Q'] for o in O_],B=[o['B'] for o in O_],C=[o['C'] for o in O_],lin=lin,res=[o['res'] for o in O_],ref=int(REFB),cv=[int(i) for i in(nCPV,nARA,nXIN,nEMA,nTRI,nIBI,nGAR)],reg=reg)
for h,o in enumerate(O_):                          # reativo da referência: o que fecha o balanço da barra
    J_['C'][h][REFB]=int(sum((x['q'][h] if x['a']==REFB else 0)+(x['r'][h] if x['b']==REFB else 0) for x in lin if x and x.get('q'))-o['Q'][REFB]-o['B'][REFB])
PB.pop(int(REFB),None)                             # na referência a tensão é fixa e o reativo não tem limite: a curva não vale
w=lambda n,j:(open(DT+n,'w').write(json.dumps(j,ensure_ascii=False,separators=(',',':')).replace('NaN','null')),print(n,round(len(open(DT+n).read())/1e6,2),'MB'))
w('fluxo.json',J_)
def critica(z,b):
    """barra onde o colapso acontece: a que segue caindo depois do nariz; sem ramo de baixo, a que mais caiu até ele"""
    v=np.array(z['v']); n=z['n'] if z['n'] is not None else v.shape[1]-1; q=v[:,n]-v[:,-1]
    return b[int(q.argmax())] if q.max()>=30 else b[int((v[:,0]-v[:,n]).argmax())]
pv={}
for u in UFS:
    hs=[o['pv'].get(u) for o in O_]; z=next((h for h in hs if h),None)
    if z: pv[u]=dict(b=z['b'],h=[dict(p=h['p'],l=h['l'],n=h['n'],k=critica(h,z['b']),v=h['v']) if h else None for h in hs])
w('pv.json',dict(uf=pv,hb=HB,barra={str(i):v for i,v in PB.items() if v}))
V=np.array([[x if x is not None else np.nan for x in o['V']] for o in O_])/1000; print('V',np.nanmin(V),np.nanmax(V)); print('menor folga por hora',[(h,min((max(p['l'])/(max(p['l'])+p['p']),u) for u,p in o['pv'].items())) for h,o in enumerate(O_)][::4])
