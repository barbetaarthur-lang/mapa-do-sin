"""Leitor de casos no formato ANAREDE (barras e ramos)"""
import gzip,re,collections
def f(s,imp=0):
    s=s.strip()
    if not s: return None
    try: v=float(s)
    except ValueError: return None
    return v/10**imp if '.' not in s else v
def le(p):
    S=collections.defaultdict(list); nome=None
    for l in gzip.open(p,'rt',encoding='latin-1'):
        l=l.rstrip('\n'); k=l.strip()
        if nome is None:
            if re.fullmatch(r'D[A-Z]{3}( .*)?',k): nome=k[:4]
            continue
        if k.startswith('99999'): nome=None; continue
        if k.startswith('('): continue
        S[nome].append(l.ljust(110))
    B={}
    for l in S['DBAR']:
        n=int(l[0:5]); B[n]=dict(n=n,on=l[6]!='D',t=int(l[7]) if l[7].strip() else 0,gb=l[8:10].strip(),nome=l[10:22].strip(),V=f(l[24:28],3),A=f(l[28:32]) or 0,Pg=f(l[32:37]) or 0,Qg=f(l[37:42]) or 0,Pl=f(l[58:63]) or 0,Ql=f(l[63:68]) or 0,Sh=f(l[68:73]) or 0,ar=int(l[73:76]) if l[73:76].strip() else 0)
    G={l[0:2].strip():f(l[3:8]) for l in S['DGBT']}
    for b in B.values(): b['kv']=G.get(b['gb'],1.0) or 1.0
    L=[]
    for l in S['DLIN']:
        L.append(dict(de=int(l[0:5]),pa=int(l[10:15]),c=l[15:17].strip(),on=l[17]!='D',R=(f(l[20:26],2) or 0)/100,X=(f(l[26:32],2) or 0)/100,B=(f(l[32:38],3) or 0)/100,tap=f(l[38:43],3),ph=f(l[53:58]) or 0,cn=f(l[64:68]),ce=f(l[68:72])))
    A={int(l[0:3]):l[18:60].strip() for l in S['DARE'] if l[0:3].strip().isdigit()}
    return S,B,L,G,A
