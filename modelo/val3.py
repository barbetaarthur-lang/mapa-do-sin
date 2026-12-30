import sys; sys.path.insert(0,'/home/claude/mapa-do-sin/modelo'); from val2 import *
# trocas entre subsistemas por linhas e pela rede equivalente (transformadores e 138 kV)
Q=np.triu(-Beq,1); ei,ej=np.where(np.abs(Q)>1e-6); eb_=Q[ei,ej]
def corr(th,F_,a,b_):
    c=F_[:,SSl==f'{a}>{b_}'].sum(1)-F_[:,SSl==f'{b_}>{a}'].sum(1)
    f=(th[:,ei]-th[:,ej])*eb_*100; s1=(subn[ei]==a)&(subn[ej]==b_); s2=(subn[ei]==b_)&(subn[ej]==a); return c+f[:,s1].sum(1)-f[:,s2].sum(1)
if __name__=='__main__':
    for d in('2026-12-28','2026-12-16'):
        P,F_,th,info,sob=resolve(d); print(d,'sobra',sob.round().astype(int)[::3])
        for nm,a,b_,j in(('N>NE','N','NE',1),('N>SE (CA)','N','SE',2),('NE>SE','NE','SE',3),('S>SE','S','SE',4)):
            c=corr(th,F_,a,b_); m_=np.array([x[j]-(x[5] if j==2 else 0) for x in info]); print(f'  {nm:10} medido',m_[::4].round().astype(int),'calc',c[::4].round().astype(int),'erro médio',round(np.abs(c-m_).mean()),'viés',round((c-m_).mean()),'corr',round(np.corrcoef(c,m_)[0,1],3))
    print('fronteira N-NE:',[(l['nome'][8:52].strip(),l['ss'],round(l['x']*100,2),round(F_[14,k])) for k,l in enumerate(LN) if set(l['ss'])=={'N','NE'}])
    print('fronteira NE-SE:',[(l['nome'][8:52].strip(),l['ss'],round(l['x']*100,2),round(F_[14,k])) for k,l in enumerate(LN) if set(l['ss'])=={'SE','NE'}])
    print('fronteira N-SE:',[(l['nome'][8:52].strip(),l['ss'],round(l['x']*100,2),round(F_[14,k])) for k,l in enumerate(LN) if set(l['ss'])=={'N','SE'}])
    f=(th[14,ei]-th[14,ej])*eb_*100; q=[(NO[i][0],NO[j][0],subn[i],subn[j],round(v)) for i,j,v in zip(ei,ej,f) if subn[i]!=subn[j] and abs(v)>120]; print('equivalentes na fronteira',sorted(q,key=lambda t:-abs(t[4]))[:16])
    print('3h dia 28, Canoas:',[(g['nom_usina'],g['val_geracao']) for g in GER if g['din_instante']=='2026-12-28 03:00:00' and g['id_estado']=='RS' and float(g['val_geracao'] or 0)>150])
    print([(NO[a],round(P[3,a]),round(P[4,a])) for a in np.argsort(-np.abs(P[3]-P[4]))[:8]])
