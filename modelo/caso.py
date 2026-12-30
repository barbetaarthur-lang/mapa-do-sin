import numpy as np,collections
from pwfac import le
QALU=.6
def elos(d):
    """Conversores: [(barra CA, P carga MW, Q carga Mvar)] com o tape segurando α/γ no valor especificado"""
    S=d['S']; F=lambda s:float(s) if s.strip() else 0.
    vd={int(l[0:4]):F(l[22:28]) for l in S['DCBA']}; cv={int(l[0:4]):(F(l[10:16]),F(l[28:34])) for l in S['DCCV']}
    r=[]
    for l in S['DCNV']:
        n=int(l[0:4]); ac=int(l[7:12]); bc=int(l[12:17]); t=l[23]; N=int(l[25]); vf_=F(l[38:44]); sn=F(l[44:50]); xc=F(l[32:38])/100*vf_**2/sn; P,a=cv[n]
        v=abs(vd[bc]); i=P/v if v else 0; vn=v/N; vdio=(vn+3/np.pi*xc*i)/np.cos(np.radians(a)); c=min(vn/vdio,1) if vdio else 1
        if v<10: c=np.cos(np.arctan(QALU)) # Alumar: retificadores a diodo, base própria
        r.append((ac,P if t=='R' else -P,P*np.tan(np.arccos(c)),n))
    return r
def monta(d):
    B=d['B']; ids=[b for b in B if B[b]['on']]; ix={b:i for i,b in enumerate(ids)}; n=len(ids)
    L=[l for l in d['L'] if l['on'] and not l['ad'] and not l['ap'] and l['de'] in ix and l['pa'] in ix]
    ysh=np.array([B[b]['Sh'] for b in ids])/100*1j
    for k in d['bk']:
        e=k['ex'] if k['pa'] and k['ex'] else k['de']
        if e in ix: ysh[ix[e]]+=1j*k['q']/100
    return ids,ix,L,ysh
