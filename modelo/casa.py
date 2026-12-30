import sys,re; sys.path.insert(0,'/home/claude/mapa-do-sin/modelo'); from rede0 import *
import unicodedata,difflib,numpy as np
EST=dict(ACRE='AC')
nk=lambda k:500 if k in(500.,525.) else int(k)
def limpa(s):
    s=unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().upper(); s=re.sub(r'\bSE\b','',s); return s
import re
ROM={'I':'1','II':'2','III':'3','IV':'4','V':'5','VI':'6','VII':'7'}
def toks(s):
    return [ROM.get(t,t) for t in re.split(r'[^A-Z0-9]+',limpa(s)) if t]
def sim(o,e):
    """o: nome do ONS por extenso; e: abreviação de 6 letras da EPE"""
    t=toks(o); 
    if not t: return 0
    e0=re.sub(r'[^A-Z0-9]','',e); c=''.join(t); ini=''.join(x[0] if i<len(t)-1 else x for i,x in enumerate(t)); 
    cs=[c,ini]+[''.join(x[:k] if i==0 else x for i,x in enumerate(t)) for k in(2,3,4)]
    if t[-1].isdigit(): cs+=[c[:5]+t[-1],''.join(x[0] for x in t[:-2])+(t[-2] if len(t)>1 else '')[:5]+t[-1]]
    def subseq(a,b):
        i=0
        for ch in b:
            if i<len(a) and a[i]==ch: i+=1
        return i/len(a) if a else 0
    m=max(difflib.SequenceMatcher(None,x[:len(e0)+1],e0).ratio() for x in cs); q=subseq(e0,c)*(e0[:1]==c[:1])
    ne=re.findall(r'\d',e0); no=re.findall(r'\d',c); pen=.15 if (ne and no and ne[-1]!=no[-1]) or (no and not ne and len(e0)<6) else 0
    return max(m,.92*q)-pen
# nós ONS
UF={}; N1={}; E1=collections.defaultdict(list)
for r in O:
    r['u']=(r['nom_subestacao_de'],nk(r['kv']),r['id_estado_terminalde']); r['v']=(r['nom_subestacao_para'],nk(r['kv']),r['id_estado_terminalpara'])
    for a,b in((r['u'],r['v']),(r['v'],r['u'])): E1[a].append((b,r['x']))
# nós EPE
def pn(b):
    m=re.match(r'^(.{6})(.)(..)(\d{3})$',b['nome']); return (m[1],m[3]) if m else (b['nome'][:6],'')
E2=collections.defaultdict(list); hv=lambda n:B[n]['on'] and 230<=B[n]['kv']<999
for r in L:
    if r['on'] and hv(r['de']) and hv(r['pa']) and nk(B[r['de']]['kv'])==nk(B[r['pa']]['kv']):
        for a,b in((r['de'],r['pa']),(r['pa'],r['de'])): E2[a].append((b,r['X']*100))
byk=collections.defaultdict(list)
for n in B:
    if hv(n): byk[nk(B[n]['kv'])].append(n)
s0={}; 
for a in E1:
    for u in byk[a[1]]:
        nm,uf=pn(B[u]); 
        if uf and a[2] and uf!=a[2]: continue
        q=sim(a[0],nm)
        if q>.25: s0.setdefault(a,{})[u]=q
s=s0
for it in range(6):
    n={}
    for a in s0:
        n[a]={}
        for u,q in s0[a].items():
            tot=0;ne=0
            for b,x in E1[a]:
                if not x: continue
                ne+=1; best=0
                for v,y in E2[u]:
                    if abs(x-y)<=max(.03*x,.02): best=max(best,.35+s.get(b,{}).get(v,0)/2)
                    elif abs(x-y)<=max(.12*x,.05): best=max(best,.6*s.get(b,{}).get(v,0)/2)
                tot+=best
            n[a][u]=q+1.2*tot/max(ne,1)
        z=max(n[a].values(),default=1)
        n[a]={u:w/2.2 for u,w in n[a].items()}
    s=n
par=[(w,a,u) for a in s for u,w in s[a].items()]; par.sort(key=lambda t:-t[0]); M={}; usado={}
for w,a,u in par:
    if a in M or u in usado: continue
    M[a]=(u,w); usado[u]=a
if __name__=='__main__':
    print('nós ONS',len(E1),'casados',len(M)); ks=[(a,B[u]['nome'],round(w,2)) for a,(u,w) in M.items()]
    prs=collections.defaultdict(list)
    for r in L:
        if r['on']: prs[tuple(sorted((r['de'],r['pa'])))].append(r['X']*100)
    ok=bx=nd=0; ruim=[]
    for r in O:
        a,b=M.get(r['u']),M.get(r['v'])
        if not a or not b: nd+=1; continue
        y=prs.get(tuple(sorted((a[0],b[0]))))
        if y and r['x'] and min(abs(q-r['x']) for q in y)<=max(.06*r['x'],.05): ok+=1
        elif y: bx+=1
        else: ruim.append((r['nom_subestacao_de'],B[a[0]]['nome'],round(a[1],2),r['nom_subestacao_para'],B[b[0]]['nome'],round(b[1],2),r['x']))
    print('linhas: ramo com mesma X',ok,'ramo com outra X',bx,'sem barra',nd,'sem ramo',len(ruim)); print(*ruim[:45],sep='\n')
    lo=sorted(ks,key=lambda t:t[2]); print(lo[:40]); print('sem par',[a for a in E1 if a not in M][:60])
