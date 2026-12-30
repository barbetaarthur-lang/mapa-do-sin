#!/usr/bin/env python3
"""Fluxo de potência do SIN: 24 fotos do último dia fechado, por Newton-Raphson, e curvas PV.

Lê a operação do dia nos dados abertos do ONS, a rede de 230 kV ou mais no cadastro do ONS e a rede de baixo,
os transformadores e os limites de reativo no caso de referência do PDE 2036 da EPE (formato ANAREDE).
Grava data/fluxo.json e data/pv.json. Se a conta não reproduzir o dia medido, deixa os arquivos como estão.

Uso:  python3 atualizador/fluxo/fluxo.py [AAAA-MM-DD]     sem data: último dia fechado em data/sistema.json
Precisa de numpy, scipy e openpyxl. Leva de 20 a 40 minutos em dois processadores.
"""
import datetime as dt, json, os, sys
import cam
def principal():
    s=json.load(open(cam.DT+'sistema.json',encoding='utf-8')); ult=(dt.date.fromisoformat(s['d0'])+dt.timedelta(s['n']-1)).isoformat()
    arg=[a for a in sys.argv[1:] if a[0]!='-']; d=arg[0] if arg else ult
    try: feito=json.load(open(cam.DT+'fluxo.json',encoding='utf-8'))
    except (OSError,ValueError,KeyError): feito=None
    if not arg and feito and (feito['dia'],feito.get('ver'))==(d,cam.VER): print('as fotos de',d,'já estão no site'); return
    os.environ['FLUXO_DIA']=d; cam.D0=d; import baixa; baixa.dia(d)
    import grava; R_,PB,hb=grava.calcula(d,int(os.environ.get('FLUXO_CPU') or os.cpu_count() or 2))
    try: grava.grava(d,R_,PB,hb)
    except grava.Reprovado as e: print('::warning::Fluxo de potência de',d,'não publicado:',e); return
    g=os.environ.get('GITHUB_OUTPUT')
    if g: open(g,'a').write(f'dia={d[8:]}/{d[5:7]}/{d[:4]}\n')
if __name__=='__main__': principal()
