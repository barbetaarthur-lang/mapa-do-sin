from diag import *
import nrc
_s=nrc.solve
def sv(*a,**k):
    V,th,ok,h=_s(*a,**k); Y,Sg,Sl,lo,hi,Vr,ep,V0,t0,nb=a
    F=nrc.residuo(*a[:7],V0,t0); print('  k: início %.2e'%abs(F[nb]).max(),nmb(nb[abs(F[nb]).argmax()]),'fim',ok,len(h),['%.1e'%z for z in h[:4]+h[-3:]],'maior dV',nmb(abs(V-V0).argmax()),round(V0[abs(V-V0).argmax()],3),round(V[abs(V-V0).argmax()],3))
    if not ok:
        F=nrc.residuo(*a[:7],V,th); 
        for i in nb[np.argsort(-abs(F[nb]))[:6]]: print('     ',nmb(i),F[i].round(3),'V',V[i].round(3),'Vr',Vr[i].round(3),'lo',lo[i].round(2),'hi',hi[i].round(2),'Q',nrc.qctl(V,lo,hi,Vr,ep)[0][i].round(2))
    return V,th,ok,h
nrc.solve=sv
D=Dia('2026-12-28'); r=foto(D.monta(int(sys.argv[1])),log=1)
