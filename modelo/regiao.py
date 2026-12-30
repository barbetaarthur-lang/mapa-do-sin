import sys; sys.path.insert(0,'/home/claude/mapa-do-sin/modelo'); from seg import *
NT=72; ang=np.arange(NT)*2*np.pi/NT
def regiao(G,f,corte=.03):
    pos_=np.maximum(G,0); w=lambda s:(pos_*(subn==s))/max((pos_*(subn==s)).sum(),1)
    dx=w('NE')-w('SE'); dy=w('N')-w('SE'); px=Fm@dx; py=Fm@dy
    px=np.asarray(px).ravel(); py=np.asarray(py).ravel(); out={}
    U=np.cos(ang)[:,None]*px[None]+np.sin(ang)[:,None]*py[None]     # NT x ml
    alta=kv>=345; M_=(np.maximum(np.abs(px),np.abs(py))>=corte)&alta
    def raio(f0,U0,L,ok):
        with np.errstate(divide='ignore',invalid='ignore'): t=np.where(U0>1e-6,(L-f0)/U0,np.where(U0<-1e-6,(-L-f0)/U0,np.inf))
        t=np.where(ok&~np.isnan(L),np.maximum(t,0),np.inf); return t
    t=raio(f[None],U,C_[None],M_[None]); out['n']=(t.min(1),t.argmin(1))
    best=np.full(NT,np.inf); arg=np.zeros(NT,int); viol=0
    for k in np.where(~rad)[0]:
        lo=LO[:,k]; f1=f+lo*f[k]; p1=px+lo*px[k]; p2=py+lo*py[k]; ok=(np.maximum(np.abs(p1),np.abs(p2))>=corte)&~np.isnan(lo)&alta; ok[k]=False
        U1=np.cos(ang)[:,None]*p1[None]+np.sin(ang)[:,None]*p2[None]; t=raio(f1[None],U1,Ce[None],ok[None]); mn=t.min(1); ar=t.argmin(1); z=mn<best; best[z]=mn[z]; arg[z]=ar[z]
    out['n1']=(best,arg); return out
if __name__=='__main__':
    for d in('2026-12-28','2026-12-16'):
        G,LD,F,_=injecoes(d); P,F_,th,info,sob=resolve(d)
        for h in(2,9,14,19):
            o=regiao(G[h],F_[h]); exNE=-info[h][1]+info[h][3]; exN=info[h][1]+info[h][2]
            for k_ in('n','n1'):
                r,a=o[k_]; print(d,h,k_,'export NE',round(exNE),'N',round(exN),'| folga +NE',round(r[0]),LN[a[0]]['nome'][:44],'| -NE',round(r[36]),LN[a[36]]['nome'][:40],'| +N',round(r[18]),LN[a[18]]['nome'][:40],'| -N',round(r[54]),LN[a[54]]['nome'][:40])
