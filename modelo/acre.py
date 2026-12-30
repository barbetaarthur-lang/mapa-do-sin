from diag import *
D=Dia('2026-12-28'); x=D.monta(19)
sv=DIN.copy(); Z=[i for i in range(nN) if NO[i][2] in('AC','RO')]
for i in Z:
    if DIN[i].any(): DIN[i]=[-999,999]
r=foto(x,maxr=5)
print(r['ok'],r.get('it'))
if r['ok']:
    for i in Z: print(NO[i][:2],'V',round(r['V'][i],3),'ang',round(np.degrees(r['th'][i])),'Qdin',round(r['qg'][i]) if r['ctrl'][i] else '-',sv[i],'fixo',round(FIXO[i]),'man',QLO[i].round(),QHI[i].round(),'lig',round(chq[(chn==i)&r['on']].sum()),'cc',round(x['cc'][i]))
    print('carga',round(sum(x['PL'][UFN==u].sum() for u in('AC','RO'))),'ger',round(sum(x['PG'][UFN==u].sum() for u in('AC','RO'))), 'Qcarga',round(sum(x['QL'][UFN==u].sum() for u in('AC','RO'))))
    for e in range(nL_):
        if f_[e] in Z and t_[e] in Z and abs(r['Sf'][e].real)>40: print(nmb(f_[e]),nmb(t_[e]),r['Sf'][e].round())
