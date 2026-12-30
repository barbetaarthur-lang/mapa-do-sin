import sys; sys.path.insert(0,'/home/claude/mapa-do-sin/modelo'); import dia; from dia import *
dia.ARA=no('ARARAQUARA 2',500,'SP'); dia.XIN=no('XINGU',500,'PA'); dia.EST=no('ESTREITO',500,'MG'); dia.TRIO=no('TERMINAL RIO',500,'RJ'); dia.GAR=no('CV.GARABI 1',500,'RS')
I=np.array([l['i'] for l in LN]); J=np.array([l['j'] for l in LN]); b=np.array([1/l['x'] for l in LN]); ml=len(LN)
A=sp.csr_matrix((np.r_[np.ones(ml),-np.ones(ml)],(np.r_[range(ml),range(ml)],np.r_[I,J])),(ml,nN))
BB=(A.T@sp.diags(b)@A).toarray()+Beq; nc,lab=connected_components(sp.csr_matrix(np.abs(BB)>1e-9),directed=False); g=np.argmax(np.bincount(lab)); vivo=np.where(lab==g)[0]
Zb=np.zeros((nN,nN)); k=vivo[1:]; Zb[np.ix_(k,k)]=np.linalg.inv(BB[np.ix_(k,k)])
Fm=(sp.diags(b)@A)@Zb       # PTDF linhas x nós
def resolve(d,imp=True):
    G,LD,F,perd=injecoes(d); M_=collections.defaultdict(float)
    for r in INT:
        if r['din_instante'].startswith(d): h=int(r['din_instante'][11:13]); v=float(r['val_intercambiomwmed']); M_[r['id_subsistema_origem'],r['id_subsistema_destino'],h]=v
    P=np.zeros((24,nN)); info=[]
    med=lambda a,b_,h:M_.get((a,b_,h),0)-M_.get((b_,a,h),0)
    H=lambda n,h:F.get((n,h),0)
    for h in range(24):
        ne=med('N','NE',h); ns=med('N','SE',h); ts=med('NE','SE',h); ss=med('S','SE',h); cc=H('Polo 1 XNG-EST - T2',h)+H('Polo 2 XNG-EST - T2',h)+H('Polo 3 Xingu - Terminal Rio - T2',h)+H('Polo 4 Xingu - Terminal Rio - T2',h)
        exp={'N':ne+ns-cc,'NE':-ne+ts,'SE':-ns-ts-ss+cc,'S':ss}
        L_=LD[h].copy(); fs={}
        for s in exp:
            q=(subn==s); alvo=G[h][q].sum()-exp[s]; f_=alvo/L_[q].sum(); fs[s]=round(f_,3)
            if imp: L_[q]*=f_
        if not imp: L_*=G[h].sum()/L_.sum()
        P[h]=G[h]-L_; P[h]-=P[h].sum()/len(vivo)*0; info.append((fs,ne,ns,ts,ss,cc))
    fora=[a for a in range(nN) if a not in set(vivo)]; P[:,fora]=0; sob=P.sum(1); 
    for h in range(24): P[h]-=sob[h]*LD[h]/LD[h].sum()
    fl_=(Fm@(P.T/100)).T*100; th=(Zb@(P.T/100)).T
    return P,fl_,th,info,sob
SSl=np.array([l['ss'][0]+'>'+l['ss'][1] for l in LN])
if __name__=='__main__':
    print('nós vivos',len(vivo),'de',nN,'| fora:',[NO[a][0] for a in range(nN) if a not in set(vivo)][:30])
    for d in('2026-12-28','2026-12-16'):
        P,F_,th,info,sob=resolve(d); print(d,'fator de carga por subsistema às 14h',info[14][0],'sobra máx',round(np.abs(sob).max()))
        def cor(a,b_): return F_[:,SSl==f'{a}>{b_}'].sum(1)-F_[:,SSl==f'{b_}>{a}'].sum(1)
        for nm,c,j in(('N>NE',cor('N','NE'),1),('N>SE (CA)',cor('N','SE'),2),('NE>SE',cor('NE','SE'),3),('S>SE',cor('S','SE'),4)):
            m_=np.array([x[j]-(x[5] if j==2 else 0) for x in info]); print(f'  {nm:10} medido',m_[[2,8,14,19]].round().astype(int),'calculado',c[[2,8,14,19]].round().astype(int),'erro médio',round(np.abs(c-m_).mean()),'corr',round(np.corrcoef(c,m_)[0,1],3))
    lim=np.array([l['lim'] or np.nan for l in LN]); kv=np.array([l['kv'] for l in LN]); cg=np.abs(F_)/(np.sqrt(3)*kv*lim/1000)*100
    m14=np.nanmax(cg,0); print('acima de 100%',(m14>100).sum(),'80-100',((m14>80)&(m14<=100)).sum(),'sem limite',np.isnan(lim).sum())
    for a in np.argsort(-np.nan_to_num(m14))[:45]: h=np.nanargmax(cg[:,a]); print(LN[a]['nome'][:58],round(m14[a]),'%',h,'h',round(F_[h,a]),'MW lim',LN[a]['lim'],'x',round(LN[a]['x']*100,3))
