"""Região de segurança térmica: PTDF e LODF do modelo linearizado, a partir dos fluxos ativos das fotos"""
from modelo import *
subn=np.array([None]*nN,dtype=object)
for l in LN: subn[l['i']],subn[l['j']]=l['ss']
I=np.array([l['i'] for l in LN]); J=np.array([l['j'] for l in LN]); b=np.array([1/l['x'] for l in LN]); ml=len(LN)
A=sp.csr_matrix((np.r_[np.ones(ml),-np.ones(ml)],(np.r_[range(ml),range(ml)],np.r_[I,J])),(ml,nN))
BB=(A.T@sp.diags(b)@A).toarray()+Beq; nc,lab=connected_components(sp.csr_matrix(np.abs(BB)>1e-9),directed=False); g=np.argmax(np.bincount(lab)); vivo=np.where(lab==g)[0]
Zb=np.zeros((nN,nN)); k=vivo[1:]; Zb[np.ix_(k,k)]=np.linalg.inv(BB[np.ix_(k,k)])
Fm=(sp.diags(b)@A)@Zb       # PTDF linhas x nós
lim=np.array([l['lim'] or np.nan for l in LN]); limc=np.array([l['limc'] or l['lim'] or np.nan for l in LN]); kv=np.array([l['kv'] for l in LN]); C_=np.sqrt(3)*kv*lim/1000; Ce=np.fmax(np.sqrt(3)*kv*limc/1000,C_)
At=np.zeros((nN,ml)); At[I,range(ml)]=1; At[J,range(ml)]-=1
Hm=np.asarray(Fm@At)            # fluxo na linha l por 1 MW entre os terminais de k
den=1-np.diag(Hm); rad=(den<1e-3)|np.isnan(den); LO=Hm/np.where(rad,np.nan,den)[None,:]; LO[range(ml),range(ml)]=-1
ND=72; ang=np.arange(ND)*2*np.pi/ND
def regiao(G,f,corte=.03):
    pos_=np.maximum(G,0); w=lambda s:(pos_*(subn==s))/max((pos_*(subn==s)).sum(),1)
    dx=w('NE')-w('SE'); dy=w('N')-w('SE'); px=Fm@dx; py=Fm@dy
    px=np.asarray(px).ravel(); py=np.asarray(py).ravel(); out={}
    U=np.cos(ang)[:,None]*px[None]+np.sin(ang)[:,None]*py[None]     # ND x ml
    alta=kv>=345; M_=(np.maximum(np.abs(px),np.abs(py))>=corte)&alta
    def raio(f0,U0,L,ok):
        with np.errstate(divide='ignore',invalid='ignore'): t=np.where(U0>1e-6,(L-f0)/U0,np.where(U0<-1e-6,(-L-f0)/U0,np.inf))
        t=np.where(ok&~np.isnan(L),np.maximum(t,0),np.inf); return t
    t=raio(f[None],U,C_[None],M_[None]); out['n']=(t.min(1),t.argmin(1))
    best=np.full(ND,np.inf); arg=np.zeros(ND,int); viol=0
    for k in np.where(~rad)[0]:
        lo=LO[:,k]; f1=f+lo*f[k]; p1=px+lo*px[k]; p2=py+lo*py[k]; ok=(np.maximum(np.abs(p1),np.abs(p2))>=corte)&~np.isnan(lo)&alta; ok[k]=False
        U1=np.cos(ang)[:,None]*p1[None]+np.sin(ang)[:,None]*p2[None]; t=raio(f1[None],U1,Ce[None],ok[None]); mn=t.min(1); ar=t.argmin(1); z=mn<best; best[z]=mn[z]; arg[z]=ar[z]
    out['n1']=(best,arg); return out

def regioes(G,R_):
    """uma região por hora, em volta do ponto de operação medido"""
    reg=[]
    for h in range(24):
        f=np.array(R_[h]['fl']); assert len(f)==ml; md=R_[h]['res']['med']; o=regiao(G[h],f)
        reg.append(dict(p=[round(-md[0]+md[2]),round(md[0]+md[1])],n=[round(float(min(v,3e4))) for v in o['n'][0]],s=[round(float(min(v,3e4))) for v in o['n1'][0]],q=[int(o['n1'][1][k]) for k in(0,18,36,54)]))
    return reg
