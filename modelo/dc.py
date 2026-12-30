import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.sparse.csgraph import connected_components
def resolve(barras,ramos,P):
    """barras: lista de ids; ramos: [(de,para,x,tap,fase_rad)]; P: dict MW. Fluxo CC por ilha, com a sobra repartida pela carga/geração já feita antes."""
    ix={b:i for i,b in enumerate(barras)}; n=len(barras); f=np.array([ix[r[0]] for r in ramos]); t=np.array([ix[r[1]] for r in ramos]); b=np.array([1/(r[2]*(r[3] or 1)) for r in ramos]); ph=np.array([r[4] for r in ramos])
    m=len(ramos); A=sp.csr_matrix((np.r_[np.ones(m),-np.ones(m)],(np.r_[range(m),range(m)],np.r_[f,t])),(m,n)); Bf=sp.diags(b)@A; B=(A.T@Bf).tocsc()
    nc,lab=connected_components(B,directed=False); p=np.array([P.get(x,0) for x in barras])/100; p=p+A.T@(b*ph)
    th=np.zeros(n); g=np.argmax(np.bincount(lab)); mk=lab==g; idx=np.where(mk)[0]; s=p[idx].sum(); p[idx]-=s*0
    ref=idx[0]; k=idx[1:]; lu=sl.splu(B[k][:,k]); th[k]=lu.solve(p[k]); fl=(Bf@th-b*ph)*100; fl[~mk[f]]=np.nan
    return th,fl,mk,dict(ix=ix,A=A,Bf=Bf,B=B,lu=lu,k=k,f=f,t=t,b=b,sobra=s*100)
