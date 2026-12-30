from diag import *
import nrc
D=Dia('2026-12-28'); x=D.monta(19); r=foto(x); a=r['arg']; nb=r['nb']; print('ativas',len(nb),r['at'].sum())
pickle.dump({k:r[k] for k in r if k not in('x',)},open('/tmp/ac/f19.pkl','wb')); pickle.dump(x,open('/tmp/ac/x19.pkl','wb'))
T=time.time(); 
for _ in range(5): J=nrc.jac(*a,r['V'],r['th'],nb)
print('jac',(time.time()-T)/5,J.nnz)
n=len(nb); p=np.empty(2*n,int); p[0::2]=np.arange(n); p[1::2]=np.arange(n)+n
for nome,Jx in(('normal',J),('intercalada',J[p][:,p].tocsc())):
    for spec,op in(('COLAMD',{}),('MMD_AT_PLUS_A',dict(SymmetricMode=True)),('MMD_AT_PLUS_A',{})):
        T=time.time(); 
        try: lu=sl.splu(Jx,permc_spec=spec,diag_pivot_thresh=.001 if op else 1.,options=op); t1=time.time()-T; T=time.time(); b=lu.solve(np.ones(2*n)); print(nome,spec,op,'fator %.3f solve %.4f nnz %d'%(t1,time.time()-T,lu.L.nnz+lu.U.nnz),'res',abs(Jx@b-1).max())
        except Exception as e: print(nome,spec,op,repr(e)[:80])
