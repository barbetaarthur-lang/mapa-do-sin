from diag import *
D=Dia('2026-12-28'); x=D.monta(19); r=foto(x); V=r['V']
for a in(('EXTREMOZ II',230,'RN'),('CEARA MIRIM 2',230,'RN'),('CEARA MIRIM 2',500,'RN'),('NATAL III',230,'RN'),('NATAL II',230,'RN'),('PARAISO',230,'RN')):
    i=ix.get(a)
    if i is None: print('não tem',a); continue
    print(a,'V',V[i].round(3),'PP',r['PP'][i].round(),'carga',r['Sl'][i].real.round(),'casada',B[m[a]]['nome'] if a in m else None)
    for e in np.where((f_==i)|(t_==i))[0]:
        if abs(r['Sf'][e])>8: j=t_[e] if f_[e]==i else f_[e]; print('     ',nmb(j),(r['Sf'][e] if f_[e]==i else r['St'][e]).round(),'ONS' if e<nL_ else 'EPE','lim',round(np.sqrt(3)*230*(LN[e]['lim'] or 0)/1000) if e<nL_ else '')
z=[i for i in range(NT) if UFN[i]=='RN' and r['PP'][i]>40]; print([(nmb(i),round(r['PP'][i])) for i in sorted(z,key=lambda i:-r['PP'][i])][:25]); print('carga RN',round(sum(r['Sl'].real[UFN=='RN'])))
