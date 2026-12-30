"""Caminhos e leitura de arquivos do modelo de fluxo de potência."""
import collections, csv, gzip, json, os, pickle
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
DT = os.path.join(RAIZ, 'data') + '/'                          # arquivos do site
R = os.path.join(AQUI, 'dados') + '/'                          # cadastro do ONS e casos da EPE (fixos)
VER = 2                                                        # muda quando o cálculo muda: refaz o último dia
T = os.environ.get('FLUXO_TMP', '/tmp/fluxo') + '/'            # operação do dia, baixada a cada execução
D0 = os.environ.get('FLUXO_DIA', '2026-12-28')
def _csv(c): return [{k: (v or '').strip() for k, v in r.items()} for r in csv.DictReader(gzip.open(c, 'rt', encoding='utf-8-sig'), delimiter=';')]
rd = lambda f: _csv(R + f)
rdd = lambda f: _csv(T + f)
fl = lambda s: float(s) if s not in ('', None) else None
