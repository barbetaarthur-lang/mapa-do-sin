import sys; sys.path.insert(0,'/home/claude/mapa-do-sin/modelo'); from casa import *
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl, pickle
from scipy.sparse.csgraph import connected_components
# ---- confiança do casamento: linha vizinha com a mesma reatância, ou nome muito parecido
prs=collections.defaultdict(list)
for r in L:
    if r['on']: prs[tuple(sorted((r['de'],r['pa'])))].append(r['X']*100)
viz=collections.Counter()
for r in O:
    a,b=M.get(r['u']),M.get(r['v'])
    if a and b and r['x']:
        y=prs.get(tuple(sorted((a[0],b[0]))))
        if y and min(abs(q-r['x']) for q in y)<=max(.06*r['x'],.05): viz[r['u']]+=1; viz[r['v']]+=1
FIX={('IVAIPORA FUR',500,'PR'):7760,('F.IGUACU 60HZ',765,'PR'):3642,('F.IGUACU 60HZ',500,'PR'):3633,('ESTREITO',500,'MG'):4302,('ESTREITO',500,'MA'):570,('C.PORTO VELHO',230,'RO'):5198,('JURUPARI',500,'PA'):10009,('B. ESPERANCA',230,'PI'):229,('GRAVATAI',230,'RS'):9110,('L.C.BARRETO',345,'SP'):3809,('CANDIOTA',500,'RS'):50208,('UHE PIMENTAL',230,'PA'):190,('USINA XINGO',500,'AL'):504,('APOLONIO SALES',230,'BA'):302,('B. ESPERANCA',500,'PI'):529,('UB.ESPERANCA',230,'PI'):329,('COTEMINAS',230,'PB'):11033,('FOZ CHAPECO',230,'RS'):7306,('OESTE SERIDO',500,'RN'):80999,('S V PALMAR 2',500,'RS'):8772,('SAO MANOEL',500,'PA'):41173,('TELES PIRES',500,'PA'):41175,('SAO SALVADOR',230,'TO'):4485,('SER TIGRE SUL',500,'RN'):83033,('UTE MARLIM AZUL',500,'RJ'):38952,('UTE GNA I',345,'RJ'):35377,('DO ATLANTICO',500,'RJ'):4537,('MORRO CHAPEU II',230,'BA'):355,('APERAM',230,'MG'):1646,('C. CASTRO',500,'PI'):11012,('RIACHAO II',230,'PB'):58920,('VALE DO ACU',230,'RN'):333}
CLFIX={596:597,200:300}
def bom(a):
    u,w=M[a]; return viz[a]>0 or sim(a[0],pn(B[u])[0])>=.62
m={a:u for a,(u,w) in M.items() if bom(a)}
for a,u in FIX.items():
    if u: 
        for k in [k for k,v in m.items() if v==u]: del m[k]
        m[a]=u
inv={u:a for a,u in m.items()}
# seções de barra e nós ligados por impedância desprezível seguem a barra casada
adj=collections.defaultdict(list)
for r in L:
    if r['on'] and B[r['de']]['on'] and B[r['pa']]['on']: adj[r['de']].append((r['pa'],r['X']*100,r)); adj[r['pa']].append((r['de'],r['X']*100,r))
cl={u:u for u in inv}; cl.update({a:cl[b] for a,b in CLFIX.items() if b in cl}); fila=list(cl)
while fila:
    u=fila.pop()
    for v,x,r in adj[u]:
        if v not in cl and abs(x)<=.03 and hv(v) and nk(B[v]['kv'])==nk(B[u]['kv']): cl[v]=cl[u]; fila.append(v)
print('nós casados com confiança',len(m),'de',len(E1),'| barras de alta agrupadas',len(cl))
# compensação série: caminho casada - nós intermediários - casada
interm=[n for n in B if hv(n) and n not in cl and re.search('CAP|TCS|^IP[0-9]T',B[n]['nome'])]
print('nós de capacitor',len(interm))
def caminhos():
    out=[]; vis=set()
    for u in cl:
        for v,x,r in adj[u]:
            if v in interm_s and (u,v,id(r)) not in vis:
                tot=x; ant=u; at=v; nos=[v]
                for _ in range(8):
                    pr=[(w,y,q) for w,y,q in adj[at] if w!=ant and hv(w)]
                    if len(pr)!=1: break
                    w,y,q=pr[0]; tot+=y; ant,at=at,w
                    if at in cl: 
                        if u<at: out.append((cl[u],cl[at],tot,tuple(nos)))
                        break
                    if at not in interm_s: break
                    nos.append(at)
    return out
# TCSC da interligação Norte-Sul
for l in S['DCSC']:
    a,b=int(l[0:5]),int(l[10:15]); x=float(l[45:51].strip() or 0) if l[45:51].strip() else None
    v=[float(t) for t in re.findall(r'-?\d*\.\d+',l[25:55])]; x=v[-1]; rr=dict(de=a,pa=b,X=x/100,on=True); adj[a].append((b,x,rr)); adj[b].append((a,x,rr))
interm_s=set(interm); C=caminhos(); print('caminhos compensados',len(C)); 
for a,b,x,n in C[:60]: print('  ',B[a]['nome'],B[b]['nome'],round(x,3),end=';')
pickle.dump(dict(m=m,cl=cl,C=C),open('/tmp/ac/m.pkl','wb'))
comp=collections.defaultdict(list)
for a,b,x,n in C: comp[tuple(sorted((a,b)))].append(x)
print(); q=0
for r in O:
    a,b=m.get(r['u']),m.get(r['v'])
    if a and b and tuple(sorted((a,b))) in comp: q+=1; print(r['nom_linhadetransmissao'][:50],r['x'],'->',[round(z,3) for z in comp[tuple(sorted((a,b)))]],end=' | ')
print('\nlinhas ONS com compensação',q)
nm=[a for a in E1 if a not in m]; print('sem casamento',len(nm),[(a[0],a[1],a[2]) for a in nm])
