"""região de segurança térmica a partir dos fluxos ativos das fotos CA: PTDF e LODF do modelo linearizado"""
import sys; sys.path.insert(0,'/home/claude/mapa-do-sin/modelo'); from regiao import *
D0=sys.argv[1] if len(sys.argv)>1 else '2026-12-28'; R_=pickle.load(open('/tmp/ac/saida.pkl','rb')); G,LD,F,_=injecoes(D0); reg=[]
for h in range(24):
    f=np.array(R_[h]['fl']); assert len(f)==ml; md=R_[h]['res']['med']; o=regiao(G[h],f)
    reg.append(dict(p=[round(-md[0]+md[2]),round(md[0]+md[1])],n=[round(float(min(v,3e4))) for v in o['n'][0]],s=[round(float(min(v,3e4))) for v in o['n1'][0]],q=[int(o['n1'][1][k]) for k in(0,18,36,54)]))
json.dump(reg,open('/tmp/ac/reg.json','w')); 
for h in(3,9,14,19): r=reg[h]; print(h,r['p'],'N-1 +NE',r['s'][0],LN[r['q'][0]]['nome'][:46],'| +N',r['s'][18],LN[r['q'][1]]['nome'][:46])
