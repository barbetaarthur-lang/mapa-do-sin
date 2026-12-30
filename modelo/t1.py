from diag import *
D=Dia('2026-12-28')
for h in map(int,sys.argv[1:]):
    x=D.monta(h); T=time.time(); r=foto(x,log=0); print(h,r['ok'],'rodadas',r['it'],round(time.time()-T,1),'s',r['H'][-1])
    if not r['ok']: continue
    V=r['V']; z=PR[:nN]
    for k in(765,525,500,440,345,230): q=z&(KV[:nN]==k); print('  ',k,q.sum(),'V',np.percentile(V[:nN][q],[0,5,50,95,100]).round(3),'fora da faixa',((V[:nN][q]<LIMV[k][0])|(V[:nN][q]>LIMV[k][1])).sum())
    m2=x['med']; f=lambda a,b:(r['Sf'].real[(SI==a)&(SJ==b)].sum()+r['St'].real[(SI==b)&(SJ==a)].sum())
    print('  N>NE',round(m2['ne']),round(f('N','NE')),'N>SE CA',round(m2['ns']-m2['cc']),round(f('N','SE')),'NE>SE',round(m2['ts']),round(f('NE','SE')),'S>SE',round(m2['ss']),round(f('S','SE')))
    pe=(r['Sf'].real+r['St'].real); print('  perdas',round(pe.sum()),'nas linhas',round(pe[:nL_].sum()),'carga',round(r['Sl'].real.sum()),'reat lig',round(chq[r['on']&(chq<0)].sum()),'cap',round(chq[r['on']&(chq>0)].sum()),'fs',{k:round(v,3) for k,v in r['fs'].items()},'baixa V',(V[PR]<.9).sum(),'lim',(r['lim']!=0).sum())
