"""Leitor de casos no formato ANAREDE (bancos, compensadores e limites)"""
import gzip,re,collections
import numpy as np
def f(s,imp=0):
    s=s.strip()
    if not s: return None
    try: v=float(s)
    except ValueError: return None
    return v/10**imp if '.' not in s else v
F0=lambda s,imp=0:(f(s,imp) or 0.)
def le(p):
    S=collections.defaultdict(list); nome=None; bk=[]
    for l in gzip.open(p,'rt',encoding='latin-1'):
        l=l.rstrip('\r\n'); k=l.strip()
        if nome is None:
            if re.fullmatch(r'D[A-Z]{3}( .*)?',k): nome=k[:4]
            continue
        if k.startswith('99999'): nome=None; continue
        if nome=='DBSH':
            if k.startswith('(NFr'): modo=0; continue
            if k.startswith('(G'): modo=1; continue
            if k=='FBAN': continue
            l=l.ljust(60)
            if modo==0:
                bk.append(dict(de=int(l[0:5]),pa=int(l[8:13]) if l[8:13].strip() else None,nc=l[14:16].strip(),c=l[17:18],vmn=f(l[19:23],3),vmx=f(l[24:28],3),ctl=int(l[29:34]) if l[29:34].strip() else None,q=F0(l[35:41]),ex=int(l[46:51]) if l[46:51].strip() else None,g=[]))
            elif l[6]!='D': bk[-1]['g'].append((int(F0(l[8:11])),int(F0(l[12:15])),F0(l[16:22])))
            continue
        if k.startswith('('): continue
        S[nome].append(l.ljust(120))
    G={l[0:2].strip():f(l[3:8]) for l in S['DGBT']}; GL={l[0:2].strip():(f(l[3:8]),f(l[9:14]),f(l[15:20]),f(l[21:26])) for l in S['DGLT']}
    B={}
    for l in S['DBAR']:
        n=int(l[0:5]); B[n]=dict(n=n,on=l[6]!='D',t=int(l[7]) if l[7].strip() else 0,gb=l[8:10].strip(),nome=l[10:22].strip(),gl=l[22:24].strip(),V=f(l[24:28],3) or 1.,A=F0(l[28:32]),ea=.5*10**-(len(l[28:32].strip().split('.')[1]) if '.' in l[28:32] else 0),Pg=F0(l[32:37]),Qg=F0(l[37:42]),Qn=f(l[42:47]),Qm=f(l[47:52]),bc=int(l[52:58]) if l[52:58].strip() else None,Pl=F0(l[58:63]),Ql=F0(l[63:68]),Sh=F0(l[68:73]),ar=int(l[73:76]) if l[73:76].strip() else 0,vf=f(l[76:80],3) or 1.)
        B[n]['kv']=G.get(B[n]['gb'],1.) or 1.
    L=[]
    for l in S['DLIN']:
        L.append(dict(de=int(l[0:5]),pa=int(l[10:15]),c=l[15:17].strip(),on=l[17]!='D',ad=l[5]=='D',ap=l[9]=='D',R=F0(l[20:26],2)/100,X=F0(l[26:32],2)/100,B=F0(l[32:38],3)/100,tap=f(l[38:43],3),tmn=f(l[43:48],3),tmx=f(l[48:53],3),ph=F0(l[53:58]),bc=int(l[58:64]) if l[58:64].strip() else None,cn=f(l[64:68]),ce=f(l[68:72])))
    for l in S['DCSC']:
        L.append(dict(de=int(l[0:5]),pa=int(l[9:14]),c=l[14:16].strip(),on=True,ad=False,ap=False,R=0.,X=F0(l[37:43])/100,B=0.,tap=None,tmn=None,tmx=None,ph=0.,bc=None,cn=f(l[60:64]),ce=f(l[64:68]),csc=1,raw=l))
    C=[dict(n=int(l[0:5]),un=F0(l[11:13]),kb=int(l[14:19]) if l[14:19].strip() else None,inc=F0(l[20:26]),q=F0(l[27:32]),qn=F0(l[32:37]),qm=F0(l[37:42]),c=l[43:44],e=l[45:46]) for l in S['DCER']]
    A={int(l[0:3]):l[18:60].strip() for l in S['DARE'] if l[0:3].strip().isdigit()}
    return dict(S=S,B=B,L=L,G=G,GL=GL,A=A,bk=bk,cer=C)
