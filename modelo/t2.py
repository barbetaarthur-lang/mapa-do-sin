from diag import *
from multiprocessing import get_context
def um(a):
    d,h=a; x=DD[d].monta(h); T=time.time(); r=foto(x)
    if not r['ok']: return a,None
    V=r['V'][:nN]; z=PR[:nN]; L=np.array([LIMV[int(k)] for k in KV[:nN]]); f=lambda a,b:(r['Sf'].real[(SI==a)&(SJ==b)].sum()+r['St'].real[(SI==b)&(SJ==a)].sum()); m2=x['med']
    kv=np.array([l['kv'] for l in LN]); lm=np.array([l['lim'] or np.nan for l in LN]); mva=np.maximum(abs(r['Sf'][:nL_]),abs(r['St'][:nL_])); I_=np.maximum(abs(r['Sf'][:nL_])/V[f_[:nL_]],abs(r['St'][:nL_])/V[t_[:nL_]])/(np.sqrt(3)*np.where(kv==0,1,kv)*lm/1000)*100
    return a,dict(it=r['it'],t=time.time()-T,alta=np.where(z&(V>L[:,1]))[0],baixa=np.where(z&(V<L[:,0]))[0],V=V,th=r['th'][:nN],c=[(m2['ne'],f('N','NE')),(m2['ns']-m2['cc'],f('N','SE')),(m2['ts'],f('NE','SE')),(m2['ss'],f('S','SE'))],per=(r['Sf'].real+r['St'].real).sum(),car=r['Sl'].real.sum(),I=I_,mv=(np.arange(NT)!=r['MV']).sum(),r=0)
DD={}
if __name__=='__main__':
    ds=sys.argv[1].split(','); hs=[int(h) for h in sys.argv[2].split(',')] if len(sys.argv)>2 else range(24)
    for d in ds: DD[d]=Dia(d)
    T=time.time()
    with get_context('fork').Pool(2) as p: R_=dict(p.map(um,[(d,h) for d in ds for h in hs],chunksize=1))
    print('tempo',round(time.time()-T)); pickle.dump(R_,open('/tmp/ac/r24.pkl','wb'))
    E_=[]
    for (d,h),r in R_.items():
        if r is None: print(d,h,'NÃO CONVERGIU'); continue
        E_.append([b-a for a,b in r['c']]); print(d[8:],h,'it',r['it'],'%.0fs'%r['t'],'alta',len(r['alta']),'baixa',len(r['baixa']),'V',r['V'][PR[:nN]].min().round(3),r['V'][PR[:nN]].max().round(3),'perdas %.1f%%'%(100*r['per']/r['car']),'erro',[round(z) for z in E_[-1]],'carreg máx',round(np.nanmax(r['I'])),'>100',(r['I']>100).sum(),'mv',r['mv'])
    E_=np.array(E_); print('erro médio abs',abs(E_).mean(0).round())
    c=collections.Counter(); 
    for r in R_.values():
        if r: c.update([nmb(i) for i in r['alta']]); 
    print('alta',c.most_common(30)); c=collections.Counter()
    for r in R_.values():
        if r: c.update([nmb(i) for i in r['baixa']])
    print('baixa',c.most_common(20)); c=collections.Counter()
    for r in R_.values():
        if r: c.update([LN[k]['nome'][:45]+' %d'%r['I'][k] for k in np.where(r['I']>95)[0]])
    print('carregadas',list(c)[:30])
