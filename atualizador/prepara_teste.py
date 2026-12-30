import json,sys,os,re,urllib.request,datetime as dt
sys.path.insert(0,'atualizador'); import atualiza as A
modo=sys.argv[1]
if modo=='corta':       # apaga os últimos 8 dias do estado
    k=8
    s=A.le('sistema.json'); s['n']-=k
    for a in('day','ear','ena','it','pq'):
        for q in s[a]: s[a][q]=s[a][q][:-k]
    s['hd0']=A.iso(A.dia_(s['hd0'])-dt.timedelta(k))
    for q in s['hr']: s['hr'][q]=[[None]*24]*k+s['hr'][q][:-k]
    g=A.le('geracao.json'); h=A.le('hidro.json')
    for x in g: x['d']=','.join(x['d'].split(',')[:-k])
    for x in h:
        for a in('vol','niv','afl','def','nat'):
            if x.get(a): x[a]=','.join(x[a].split(',')[:-k])
    for n,o in(('sistema',s),('geracao',g),('hidro',h)): open(f'data/{n}.json','w').write(A.texto(o))
if modo=='virada':      # fabrica 29/12 a 03/01 copiando dias de dezembro
    os.makedirs('mock',exist_ok=True); de={f'2026-12-{29+i}':f'2026-12-{15+i}' for i in range(3)}; p27={f'2027-01-0{1+i}':f'2026-12-{18+i}' for i in range(3)}
    for d,f in (('balanco_energia_subsistema_ho','BALANCO_ENERGIA_SUBSISTEMA'),('intercambio_nacional_ho','INTERCAMBIO_NACIONAL'),('ear_subsistema_di','EAR_DIARIO_SUBSISTEMA'),('ena_subsistema_di','ENA_DIARIO_SUBSISTEMA'),('dados_hidrologicos_di','DADOS_HIDROLOGICOS_RES'),('ear_reservatorio_di','EAR_DIARIO_RESERVATORIOS'),('geracao_usina_2_ho','GERACAO_USINA-2')):
        a='2026_12' if 'GERACAO' in f else '2026'; b='2027_01' if 'GERACAO' in f else '2027'
        L=A.baixa(f'{d}/{f}_{a}.csv').read().split('\n'); L=[l for l in L if l.strip()]; dia=re.compile(r'2026-\d\d-\d\d'); by={}
        for l in L[1:]: by.setdefault(dia.search(l)[0],[]).append(l)
        for x in de: by.pop(x,None)
        o=[L[0]]+[l for x in by for l in by[x]]+[l.replace(y,x) for x,y in de.items() for l in by.get(y,[])]
        open(f'mock/{f}_{a}.csv','w').write('\n'.join(o)); open(f'mock/{f}_{b}.csv','w').write('\n'.join([L[0]]+[l.replace(y,x) for x,y in p27.items() for l in by.get(y,[])]))
