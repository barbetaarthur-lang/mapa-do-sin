import sys; sys.path.insert(0,'/home/claude/mapa-do-sin/modelo'); from val3 import *
lim=np.array([l['lim'] or np.nan for l in LN]); limc=np.array([l['limc'] or l['lim'] or np.nan for l in LN]); kv=np.array([l['kv'] for l in LN]); C_=np.sqrt(3)*kv*lim/1000; Ce=np.fmax(np.sqrt(3)*kv*limc/1000,C_)
At=np.zeros((nN,ml)); At[I,range(ml)]=1; At[J,range(ml)]-=1
Hm=np.asarray(Fm@At)            # fluxo na linha l por 1 MW entre os terminais de k
den=1-np.diag(Hm); rad=(den<1e-3)|np.isnan(den); LO=Hm/np.where(rad,np.nan,den)[None,:]; LO[range(ml),range(ml)]=-1
if __name__=='__main__':
    print('radiais',rad.sum(),'limite curta>longa',np.nanmean(limc/lim))
    for d in('2026-12-28','2026-12-16'):
        P,F_,th,info,sob=resolve(d); tot=collections.Counter(); pior={}
        for h in range(24):
            f=F_[h]; post=np.abs(f[:,None]+LO*f[None,:]); pc=post/Ce[:,None]*100; pc[:,rad]=np.nan; np.fill_diagonal(pc,np.nan); v=np.nanmax(pc,1); k=np.nanargmax(np.nan_to_num(pc),1); tot[h]=(v>100).sum()
            for a in np.where(v>100)[0]:
                if v[a]>pior.get(a,(0,))[0]: pior[a]=(v[a],k[a],h,f[a])
        print(d,'linhas que passariam do limite de emergência em alguma perda, por hora',list(tot.values()),'no dia',len(pior))
        for a,(v,k,h,f) in sorted(pior.items(),key=lambda t:-t[1][0])[:28]: print('  ',round(v),'%',LN[a]['nome'][:52],'| perda',LN[k]['nome'][:52],h,'h | antes',round(100*abs(f)/C_[a]),'%')
