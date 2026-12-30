"""Baixa a operação de um dia dos dados abertos do ONS para a pasta temporária do modelo"""
import datetime as dt, gzip, json, os, shutil, sys, time, urllib.request
from cam import T, RAIZ
sys.path.append(os.path.join(RAIZ, 'atualizador'))
import atualiza as A
CARGA = 'https://apicarga.ons.org.br/prd/cargaverificada?dat_inicio={d}&dat_fim={d}&cod_areacarga={a}'
AREAS = 'RJ SP MG ES MT MS DF GO AC RO PR SC RS BASE BAOE ALPE PBRN CE PI TON PA MA AP AM RR'.split()
menos = lambda d, n: (dt.date.fromisoformat(d) - dt.timedelta(n)).isoformat()

def copia(chave, nome, serve):
    f = A.baixa(chave)
    if f is None: raise SystemExit('o ONS ainda não publicou ' + chave)
    n = 0
    with gzip.open(T + nome, 'wt', encoding='utf-8') as s:
        s.write(f.readline())
        for l in f:
            if serve(l): s.write(l); n += 1
    return n

def carga(d):
    o = {}
    for a in AREAS:
        for t in range(4):
            try:
                r = urllib.request.Request(CARGA.format(d=d, a=a), headers={'User-Agent': 'mapa-do-sin (github)'})
                j = json.loads(urllib.request.urlopen(r, timeout=60).read())
                if not j: raise IOError('resposta vazia')
                o[a + d] = [{k: x.get(k) for k in ('din_referenciautc', 'val_cargaglobal', 'val_cargaglobalsmmgd')} for x in j]; break
            except Exception as e:
                if t == 3: raise SystemExit(f'carga de {a} em {d}: {e!r}')
                time.sleep(5 * (t + 1))
    c = [a for a in AREAS if len(o[a + d]) < 46]
    if c: raise SystemExit('carga incompleta em ' + ' '.join(c))
    json.dump(o, gzip.open(T + 'carga.json.gz', 'wt'))
    return len(o)

def dia(d):
    os.makedirs(T, exist_ok=True)
    n = copia(f'geracao_usina_2_ho/GERACAO_USINA-2_{d[:4]}_{d[5:7]}.csv', 'ger.csv.gz', lambda l: l.startswith(d))
    hs = {l[11:13] for l in gzip.open(T + 'ger.csv.gz', 'rt') if l.startswith(d)}
    if len(hs) < 24: raise SystemExit(f'geração por usina de {d} incompleta: {len(hs)} horas')
    i = copia(f'intercambio_nacional_ho/INTERCAMBIO_NACIONAL_{d[:4]}.csv', 'intercambio.csv.gz', lambda l: l.startswith(d))
    if i < 96: raise SystemExit(f'intercâmbio de {d} incompleto: {i} linhas')
    for k in range(8):                                 # sem o programa do dia para os elos, vale o último publicado
        e = menos(d, k); f = A.baixa(f'programacao_fluxo_controlado/PROGRAMACAO_FLUXO_CONTROLADO_{e.replace("-", "_")}.csv')
        if f: break
    else: raise SystemExit('sem a programação dos elos de corrente contínua')
    with gzip.open(T + 'controlado.csv.gz', 'wt', encoding='utf-8') as s: shutil.copyfileobj(f, s)
    print('operação de', d, '| geração', n, 'linhas | intercâmbio', i, '| elos de', e, '| áreas de carga', carga(d), flush=True)
