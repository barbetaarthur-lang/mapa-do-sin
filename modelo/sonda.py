import sys; from dia import *; import pwfac
D={c:pwfac.le(R+f'epe{c}.pwf.gz') for c in(2,4,6)}
R0=pickle.load(open('resq.pkl','rb')); from v5 import reat
q=reat(R0,None,{b:B[b]['kv'] for b in B})
fx=collections.Counter()
for b,v in q.items():
    if b in e2n: fx[e2n[b]]+=v
semno=[(B[b]['nome'],round(v)) for b,v in q.items() if b not in e2n]; print('reatores EPE em nós',round(sum(fx.values())),'fora',round(sum(v for _,v in semno)),semno[:25])
eq=[r for r in rd('EQP_CONTROLE_REATIVO.csv.gz') if not r['dat_desativacao'] and r['dat_entradaoperacao'] and r['dat_entradaoperacao']<='2026-12-28']
tr=collections.Counter(); fora=collections.Counter()
for r in eq:
    k=re.search(r'(\d{2,3}(?:P\d)?)\s*kV',r['nom_equipamento'])
    if not k or not r['val_potreativanominal_mvar']: continue
    a=(r['nom_subestacao'],nk(float(k[1].replace('P','.'))),r['id_estado']); v=float(r['val_potreativanominal_mvar'])*(-1 if 'eator' in r['nom_tipoequipamento'] else 1)
    (tr if a in ix else fora)[(ix.get(a,a),v>0)]+=v
print('ONS reatores em nós',round(sum(v for k,v in tr.items() if v<0)),'cap',round(sum(v for v in tr.values() if v>0)),'fora',round(sum(v for v in fora.values() if v<0)),round(sum(v for v in fora.values() if v>0)),fora.most_common(4),fora.most_common()[-6:])
print('nó: total ONS × linha EPE'); 
for i,v in sorted(fx.items(),key=lambda t:t[1])[:30]: print('  ',NO[i],round(tr.get((i,False),0)),round(v),'| epe barra',{c:round(sum(b['q'] for b in D[c]['bk'] if e2n.get(b['de'])==i or e2n.get(b['ex'])==i)) for c in D})
kvo=collections.defaultdict(collections.Counter)
for l in LN: kvo[l['i']][l['kv']]+=1; kvo[l['j']][l['kv']]+=1
mt=[(NO[i],dict(kvo[i]),B[m[NO[i]]]['kv'] if NO[i] in m else None) for i in range(nN) if NO[i][1]==500 and (len(kvo[i])>1 or (NO[i] in m and B[m[NO[i]]]['kv'] not in kvo[i]))]; print(len(mt),mt[:12])
# X do ONS × X da EPE nas linhas de 525
rr=collections.defaultdict(list)
for r in O:
    a,b=m.get(r['u']),m.get(r['v'])
    if a and b and r['x']:
        y=prs.get(tuple(sorted((a,b))))
        if y: rr[r['kv'],B[a]['kv'],B[b]['kv']].append(min(y,key=lambda z:abs(z-r['x']))/r['x'])
print({k:(len(v),round(float(np.median(v)),3)) for k,v in rr.items()})
