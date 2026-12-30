import sys; sys.path.insert(0,'/home/claude/mapa-do-sin/modelo'); import pwf,gzip,csv,collections
R='/home/claude/mapa-do-sin/rede/'
rd=lambda f:[{k:(v or '').strip() for k,v in r.items()} for r in csv.DictReader(gzip.open(R+f,'rt',encoding='utf-8-sig'),delimiter=';')]
fl=lambda s:float(s) if s not in('',None) else None
S,B,L,G,A=pwf.le(R+'epe4.pwf.gz')
for _c in '26':                      # barra existe se está ligada em algum dos cenários usados (dia, noite, madrugada)
    for _n,_b in pwf.le(R+f'epe{_c}.pwf.gz')[1].items():
        if _b['on'] and _n in B and not B[_n]['on']: B[_n]['on']=True
O=[r for r in rd('LINHA_TRANSMISSAO.csv.gz') if not r['dat_desativacao'] and r['dat_entradaoperacao'] and r['dat_entradaoperacao']<='2026-12-28' and float(r['val_niveltensao_kv']) not in(600.,800.)]
VAZIAS=[r['nom_linhadetransmissao'] for r in O if not r['nom_subestacao_de'] or not r['nom_subestacao_para']]; O=[r for r in O if r['nom_subestacao_de'] and r['nom_subestacao_para']]
for r in O: r['a'],r['b']=[int(float(r[k])) if r[k] else None for k in('num_barra_de','num_barra_para')]; r['kv']=float(r['val_niveltensao_kv']); r['x']=fl(r['val_reatancia']); r['lim']=fl(r['val_capacoperlongasemlimit']); r['limc']=fl(r['val_capacopercurtasemlimit'])
SE=[r for r in rd('SUBESTACAO.csv.gz')]
TR=[t for t in rd('CAPACIDADE_TRANSFORMACAO.csv.gz') if not t['dat_desativacao']]
for t in TR: t['a'],t['b']=[int(float(t[k])) if t[k] else None for k in('num_barra_primario','num_barra_secundario')]
