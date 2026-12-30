from resolve import *
nmb=lambda i: str(NO[i][0])+'/'+str(NO[i][1]) if i<nN else B[PO[i-nN]]['nome']
if __name__=='__main__':
    D=Dia('2026-12-28'); x=D.monta(int(sys.argv[1]) if len(sys.argv)>1 else 19)
    P=(x['PG']+x['cc']-x['PL']*.96)/100; P[MORTA]=0; P-=P.sum()*x['PL']/x['PL'].sum(); th=np.zeros(NT); th[kdc]=LUdc.solve(P[kdc]); a=np.degrees(th)
    print('ângulo DC',a[PR].min(),a[PR].max()); d=abs(th[f_]-th[t_])
    for e in np.argsort(-d)[:40]: print(nmb(f_[e]),nmb(t_[e]),'%.0f°'%np.degrees(d[e]),'x',round(RA[e,3],4),'P',round((th[f_[e]]-th[t_[e]])/RA[e,3]*100))
