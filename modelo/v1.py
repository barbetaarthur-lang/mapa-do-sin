import sys,time; from caso import *; from nr import *
def dados(d,conv=0):
    ids,ix,L,ysh=monta(d); B=d['B']; n=len(ids)
    f=np.array([ix[l['de']] for l in L]); t=np.array([ix[l['pa']] for l in L])
    r=np.array([l['R'] for l in L]); x=np.array([l['X'] for l in L]); b=np.array([l['B'] for l in L]); tap=np.array([l['tap'] or 1. for l in L]); ph=np.array([l['ph'] for l in L])
    x=np.where((abs(x)<1e-6)&(abs(r)<1e-6),1e-5,x)
    return ids,ix,L,ysh,f,t,r,x,b,tap,ph
if __name__=='__main__':
  for k in(1,6):
    d=le(f'/home/claude/mapa-do-sin/rede/epe{k}.pwf.gz'); B=d['B']
    for conv in(0,1):
        for sg in(1,-1):
            ids,ix,L,ysh,f,t,r,x,b,tap,ph=dados(d); n=len(ids)
            Y,Yf,Yt=ybus(n,f,t,r,x,b,tap,sg*ph,ysh,conv)
            S=np.array([(B[i]['Pg']-B[i]['Pl'])+1j*(B[i]['Qg']-B[i]['Ql']) for i in ids])/100
            for ac,p,q,_ in elos(d):
                if ac in ix: S[ix[ac]]-=(p+1j*q)/100
            for c in d['cer']:
                if c['n'] in ix: S[ix[c['n']]]+=1j*c['q']/100
            V=np.array([B[i]['V'] for i in ids]); th=np.radians([B[i]['A'] for i in ids])
            ty=np.array([B[i]['t'] for i in ids]); ce={ix[c['n']] for c in d['cer'] if c['n'] in ix}
            deg=np.bincount(np.r_[f,t],minlength=n)
            U=V*np.exp(1j*th); mis=U*np.conj(Y@U)-S; q=ty==0
            print(k,conv,sg,'isoladas',(deg==0).sum(),'mis med P %.4f Q %.4f'%(np.median(abs(mis.real[q])),np.median(abs(mis.imag[q]))),'p99 %.2f %.2f'%tuple(np.percentile(abs(np.c_[mis.real[q],mis.imag[q]]),99,axis=0)))
