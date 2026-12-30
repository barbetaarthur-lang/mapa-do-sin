import sys; sys.path.insert(0,'/home/claude/mapa-do-sin/modelo'); from val3 import *
import rede0; print('linhas sem subestação',rede0.VAZIAS)
lim=np.array([l['lim'] or np.nan for l in LN]); kv=np.array([l['kv'] for l in LN])
for d in('2026-12-28','2026-12-16'):
    P,F_,th,info,sob=resolve(d); cg=np.abs(F_)/(np.sqrt(3)*kv*lim/1000)*100; m_=np.nanmax(cg,0); print(d,'>100:',(m_>100).sum(),'80-100:',((m_>80)&(m_<=100)).sum(),'60-80',((m_>60)&(m_<=80)).sum(),'ângulo máx',round(np.degrees(np.ptp(th[14][vivo]))),info[14][0])
    print([(LN[a]['nome'][4:55].strip(),round(m_[a]),int(np.nanargmax(cg[:,a]))) for a in np.argsort(-np.nan_to_num(m_))[:26]])
