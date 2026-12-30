#!/usr/bin/env python3
"""Atualiza os dados diários do Mapa do SIN com os dados abertos do ONS.

Refaz: geração por usina, balanço (geração, carga, curva horária e médias mensais),
intercâmbio entre subsistemas, energia armazenada e afluente e dados dos reservatórios.
Não mexe no cadastro (usinas, linhas, subestações), no histórico nem nos blecautes.

Uso:  python3 atualizador/atualiza.py            grava em data/
      python3 atualizador/atualiza.py --confere  só compara o que já está gravado com o ONS
Só usa a biblioteca padrão do Python.
"""
import collections, csv, datetime as dt, io, json, os, re, shutil, sys, tempfile, time, urllib.error, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(RAIZ, 'data')
BASE = 'https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/'
LOCAL = os.environ.get('ONS_DIR')          # pasta com os mesmos arquivos, para testar sem rede
JANELA = 365                               # dias mostrados no mapa
HORAS = 60                                 # dias com curva horária
SUBS = ['N', 'NE', 'SE', 'S']
S5 = ['SIN'] + SUBS
TIPO = {'HIDROELÉTRICA': 'h', 'EOLIELÉTRICA': 'e', 'FOTOVOLTAICA': 's', 'TÉRMICA': 't', 'NUCLEAR': 'n'}
JUNTA = {'PRIT60': 'ITAIPU', 'PYIT50': 'ITAIPU', 'SPHBS': 'HBORDEN', 'SPHBE': 'HBORDEN'}
PARTES = {'ITAIPU': ['PRIT60', 'PYIT50'], 'HBORDEN': ['SPHBS', 'SPHBE']}
FONTE = 'Cálculo sobre dados abertos do ONS'
CEG_BIO = {'AI', 'FL', 'RU', 'RA', 'BL'}   # classes da ANEEL: agroindustrial, floresta, resíduos urbanos e animais, líquidos


def classe(nome, tipo, modalidade, comb, ceg):
    """Fontes que o balanço do ONS não separa: MMGD (na solar), biomassa e pequenas térmicas (na térmica).

    O ONS chama de resíduo industrial tanto o gás de siderurgia, que é fóssil, quanto o licor negro das
    fábricas de celulose, que é biomassa. O código da ANEEL (CEG) desfaz a dúvida.
    """
    if 'MMGD' in nome or 'MMGD' in modalidade: return 'mmgd'
    if tipo != 'TÉRMICA': return None
    if 'PQU' in nome or modalidade.startswith('Pequenas'): return 'pct'
    c = (ceg or '').split('.')
    if comb == 'Biomassa' or (len(c) > 1 and c[1] in CEG_BIO): return 'bio'
    return 'bio' if comb.startswith('Resíduos Ind') and re.search('KLABIN|FIBRIA|SUZANO|CELULOSE', nome.upper()) else None


def erro(msg):
    sys.exit('ERRO: ' + msg)


def baixa(chave):
    """Devolve um arquivo de texto aberto, ou None se o ONS ainda não publicou."""
    if LOCAL:
        c = os.path.join(LOCAL, os.path.basename(chave))
        return open(c, encoding='utf-8-sig', newline='') if os.path.exists(c) else None
    for t in range(4):
        try:
            req = urllib.request.Request(BASE + chave, headers={'User-Agent': 'mapa-do-sin (github)'})
            f = tempfile.TemporaryFile()
            with urllib.request.urlopen(req, timeout=120) as r:
                shutil.copyfileobj(r, f, 1 << 20)
                tam = r.headers.get('Content-Length')
            if tam and int(tam) != f.tell():
                raise IOError('arquivo cortado')
            f.seek(0)
            return io.TextIOWrapper(f, encoding='utf-8-sig', newline='')
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return None
            ult = e
        except Exception as e:
            ult = e
        time.sleep(5 * 3 ** t)
    erro(f'não consegui baixar {chave}: {ult!r}')


def linhas(chave):
    f = baixa(chave)
    if f is None:
        print('  sem arquivo:', chave)
        return
    with f:
        for x in csv.DictReader(f, delimiter=';'):
            yield {k: (v.strip() if isinstance(v, str) else v) for k, v in x.items() if k}


def num(x):
    try:
        v = float(x)
        return v if v == v else None
    except (TypeError, ValueError):
        return None


def le(nome):
    return json.load(open(os.path.join(DATA, nome), encoding='utf-8'))


def texto(obj):
    d = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    return '[\n' + ',\n'.join(map(d, obj)) + '\n]' if isinstance(obj, list) else d(obj)


def csvn(s):
    return [None if v in ('', 'null') else float(v) for v in s.split(',')] if s else []


def fmt(v, n):
    if v is None:
        return ''
    t = f'{v:.{n}f}'
    t = t.rstrip('0').rstrip('.') if '.' in t else t
    return '0' if t in ('-0', '') else t


def f1(v):                                 # geração: inteiro a partir de 20 MW, uma casa abaixo
    return '' if v is None else (str(round(v)) if abs(v) >= 20 else fmt(round(v, 1), 1))


def br(v, n=0):
    return f'{v:,.{n}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


iso = lambda d: d.isoformat()
dia_ = dt.date.fromisoformat


def coleta(anos):
    """Lê os arquivos do ONS e devolve tudo por dia."""
    C = {}
    # balanço por subsistema, hora a hora
    B = collections.defaultdict(lambda: [0.0] * 6 + [0]); Hr = {}; M = collections.defaultdict(lambda: [0.0] * 5 + [0])
    col = ['val_gerhidraulica', 'val_gertermica', 'val_gereolica', 'val_gersolar', 'val_carga', 'val_intercambio']
    for a in anos:
        for x in linhas(f'balanco_energia_subsistema_ho/BALANCO_ENERGIA_SUBSISTEMA_{a}.csv'):
            s, t = x['id_subsistema'], x['din_instante']
            v = [num(x[c]) or 0 for c in col]; b = B[s, t[:10]]; m = M[s, t[:7]]
            for i in range(6): b[i] += v[i]
            for i in range(5): m[i] += v[i]
            b[6] += 1; m[5] += 1
            Hr[s, t[:10], int(t[11:13])] = [round(z) for z in v]
    if not B: erro('o ONS não devolveu o balanço de energia')
    C['bal'], C['hora'], C['mes'] = B, Hr, M
    completo = [d for (s, d), v in B.items() if s == 'SIN' and v[6] >= 24]
    # intercâmbio líquido
    I = collections.defaultdict(float); In = collections.Counter()
    for a in anos:
        for x in linhas(f'intercambio_nacional_ho/INTERCAMBIO_NACIONAL_{a}.csv'):
            o, d, t, v = x['id_subsistema_origem'], x['id_subsistema_destino'], x['din_instante'][:10], num(x['val_intercambiomwmed'])
            if v is None: continue
            par, sinal = (f'{o}>{d}', 1) if f'{o}>{d}' in ('N>NE', 'N>SE', 'NE>SE', 'S>SE') else (f'{d}>{o}', -1)
            I[par, t] += sinal * v; In[t] += 1
    C['it'] = I
    # energia armazenada e afluente
    E = {}; Emax = {}; En = {}
    for a in anos:
        for x in linhas(f'ear_subsistema_di/EAR_DIARIO_SUBSISTEMA_{a}.csv'):
            p = num(x['ear_verif_subsistema_percentual'])
            if p is None: continue
            E[x['id_subsistema'], x['ear_data'][:10]] = (p, num(x['ear_max_subsistema']) or 0, num(x['ear_verif_subsistema_mwmes']) or 0)
        for x in linhas(f'ena_subsistema_di/ENA_DIARIO_SUBSISTEMA_{a}.csv'):
            v, p = num(x['ena_bruta_regiao_mwmed']), num(x['ena_bruta_regiao_percentualmlt'])
            if v is not None: En[x['id_subsistema'], x['ena_data'][:10]] = [round(v, 0), round(p, 0) if p is not None else None]
    C['ear'], C['ena'] = E, En
    ear_ok = [d for d in {d for _, d in E} if all((s, d) in E for s in SUBS)]
    ate = min(max(completo), max(ear_ok), max(In))
    # geração por usina: mês corrente e o anterior, que o ONS ainda corrige
    f = dia_(ate); ant = f.replace(day=1) - dt.timedelta(1)
    G = collections.defaultdict(lambda: [0.0, 0]); vistos = set()
    Hx = collections.defaultdict(lambda: [[0.0, 0.0] for _ in range(24)]); Mx = collections.defaultdict(collections.Counter); Nh = collections.defaultdict(set)
    for y, m in ((ant.year, ant.month), (f.year, f.month)):
        for x in linhas(f'geracao_usina_2_ho/GERACAO_USINA-2_{y}_{m:02d}.csv'):
            v = num(x['val_geracao'])
            if v is None: continue
            t = x['din_instante'][:10]; vistos.add(t); g = G[x['id_ons'], x['nom_usina'], x['nom_tipousina'], x['cod_modalidadeoperacao'], x['nom_tipocombustivel'], x['ceg'], t]
            g[0] += v; g[1] += 1; Nh[t[:7]].add(x['din_instante'])
            c = classe(x['nom_usina'], x['nom_tipousina'], x['cod_modalidadeoperacao'], x['nom_tipocombustivel'], x['ceg'])
            if c: Mx[t[:7]][c] += v; Hx[t][int(x['din_instante'][11:13])][c != 'mmgd'] += v
    if not vistos: erro('o ONS não devolveu a geração por usina')
    U = collections.defaultdict(float); Pq = collections.defaultdict(float); Parte = collections.defaultdict(float); Bio = collections.defaultdict(float)
    for (i, nm, tp, mod, cb, ceg, t), (s, n) in G.items():
        k = TIPO.get(tp)
        if classe(nm, tp, mod, cb, ceg) == 'bio': Bio[t] += s / n
        if not k: continue
        if 'PQU' in nm or mod.startswith('Pequenas'):
            Pq[('MMGD' if 'MMGD' in mod else 'T3') + k, t] += s / n
        else:
            U[JUNTA.get(i, i), k, t] += s / n
            if i in JUNTA: Parte[i, t] += s / n
    C['usina'], C['peq'], C['parte'], C['dias_ger'] = U, Pq, Parte, vistos
    C['bio'], C['hx'] = Bio, Hx; C['mx'] = {m: [round(v[c] / len(Nh[m])) for c in ('mmgd', 'bio', 'pct')] for m, v in Mx.items()}
    C['fim'] = min(ate, max(vistos))
    # reservatórios
    R = {}; dr = set()
    for a in anos:
        for x in linhas(f'dados_hidrologicos_di/DADOS_HIDROLOGICOS_RES_{a}.csv'):
            t = x['din_instante'][:10]; dr.add(t)
            R[x['id_reservatorio'], t] = [num(x[c]) for c in ('val_volumeutilcon', 'val_nivelmontante', 'val_vazaoafluente', 'val_vazaodefluente', 'val_vazaonatural')]
    C['res'], C['dias_res'] = R, dr
    Er = {}
    for a in anos:
        for x in linhas(f'ear_reservatorio_di/EAR_DIARIO_RESERVATORIOS_{a}.csv'):
            c = int(num(x['cod_resplanejamento']) or 0); t = x['ear_data'][:10]
            if c not in Er or t >= Er[c][0]:
                r = lambda k, n: (lambda v: None if v is None else round(v, n))(num(x[k]))
                Er[c] = [t, r('ear_reservatorio_percentual', 1), r('ear_total_mwmes', 0), r('ear_maxima_total_mwmes', 0)]
    C['ear_res'] = Er
    return C


def monta(C, limite=None):
    sis, ger, hid, usi, rsv = (le(n + '.json') for n in ('sistema', 'geracao', 'hidro', 'usinas', 'reservatorios'))
    d0, n0 = dia_(sis['d0']), sis['n']; velho = [iso(d0 + dt.timedelta(i)) for i in range(n0)]; pos = {d: i for i, d in enumerate(velho)}
    fim = min(C['fim'], limite or '9999')
    if fim < velho[-1]: erro(f'o ONS só tem dados até {fim}, antes do que já está no mapa ({velho[-1]})')
    ini = max(d0, dia_(fim) - dt.timedelta(JANELA - 1)); dias = [iso(ini + dt.timedelta(i)) for i in range((dia_(fim) - ini).days + 1)]; n = len(dias)

    def une(lista, novo, coberto):
        """Usa o valor novo nos dias que o arquivo cobre e mantém o antigo nos demais."""
        return [novo.get(d) if d in coberto else (lista[pos[d]] if d in pos and pos[d] < len(lista) else None) for d in dias]

    # ---- sistema
    bal = {d for s, d in C['bal'] if s == 'SIN'}
    sis['day'] = {s: une(sis['day'][s], {d: [round(z / v[6]) for z in v[:6]] for (q, d), v in C['bal'].items() if q == s and v[6]}, bal) for s in S5}
    hd = dias[-HORAS:]; h0 = dia_(sis['hd0']); hv = {iso(h0 + dt.timedelta(i)): i for i in range(len(sis['hr']['SIN']))}
    sis['hr'] = {s: [[C['hora'].get((s, d, h)) for h in range(24)] if d in bal else (sis['hr'][s][hv[d]] if d in hv else [None] * 24) for d in hd] for s in S5}
    # MMGD e biomassa com pequenas térmicas, hora a hora
    sis['hx'] = [[[round(a), round(b)] for a, b in C['hx'][d]] if d in C['dias_ger'] else (sis['hx'][hv[d]] if d in hv else None) for d in hd]
    sis['hd0'] = hd[0]
    meses = lambda m0, k: [f'{int(m0[:4]) + (int(m0[5:]) - 1 + i) // 12}-{(int(m0[5:]) - 1 + i) % 12 + 1:02d}' for i in range(k)]
    tot = (int(fim[:4]) - int(sis['m0'][:4])) * 12 + int(fim[5:7]) - int(sis['m0'][5:]) + 1
    for s in S5:
        a = sis['mon'][s]; a += [None] * (tot - len(a))
        for i, m in enumerate(meses(sis['m0'], tot)):
            v = C['mes'].get((s, m))
            if v and v[5]: a[i] = [round(z / v[5]) for z in v[:5]]
    sis['mx'] += [None] * (tot - len(sis['mx']))
    for i, m in enumerate(meses(sis['m0'], tot)):
        if m in C['mx']: sis['mx'][i] = C['mx'][m]
    ed = {d for _, d in C['ear']}
    sis['ear'] = {s: une(sis['ear'][s], {d: round(v[0], 1) for (q, d), v in C['ear'].items() if q == s}, ed) for s in SUBS}
    sis['ena'] = {s: une(sis['ena'][s], {d: v for (q, d), v in C['ena'].items() if q == s}, {d for _, d in C['ena']}) for s in SUBS}
    for s in SUBS: sis['emax'][s] = round(C['ear'][s, fim][1], 0)
    tot = (int(fim[:4]) - int(sis['eh0'][:4])) * 12 + int(fim[5:7]) - int(sis['eh0'][5:]) + 1; ult = {}
    for (s, d), v in C['ear'].items():
        if d <= fim and d > ult.get((s, d[:7]), ('',))[0]: ult[s, d[:7]] = (d, v)
    for s in SUBS + ['SIN']:
        a = sis['eh'][s]; a += [None] * (tot - len(a))
        for i, m in enumerate(meses(sis['eh0'], tot)):
            q = [ult[k, m][1] for k in (SUBS if s == 'SIN' else [s]) if (k, m) in ult]
            if q and len(q) == (4 if s == 'SIN' else 1) and sum(z[1] for z in q): a[i] = round(100 * sum(z[2] for z in q) / sum(z[1] for z in q), 1)
    di = {d for _, d in C['it']}
    for p in sis['it']: sis['it'][p] = une(sis['it'][p], {d: round(v / 24) for (q, d), v in C['it'].items() if q == p}, di)
    for k in sis['pq']: sis['pq'][k] = une(sis['pq'][k], {d: round(C['peq'].get((k, d), 0)) for d in C['dias_ger']}, C['dias_ger'])
    sis['bio'] = une(sis['bio'], {d: round(C['bio'].get(d, 0)) for d in C['dias_ger']}, C['dias_ger'])
    sis['d0'], sis['n'] = dias[0], n

    # ---- geração por usina
    porus = collections.defaultdict(dict)
    for (i, k, d), v in C['usina'].items(): porus[i, k][d] = v
    conhecidas = {(p['id'], p['t']) for p in usi}; fora = [(k, max(v.values())) for k, v in porus.items() if k not in conhecidas and max(v.values()) > 5]
    per = 'nos últimos 12 meses'
    for p, g in zip(usi, ger):
        if p['id'] != g['id']: erro('usinas.json e geracao.json fora de ordem')
        d = une(csvn(g['d']), porus.get((p['id'], p['t']), {}), C['dias_ger']); g['d'] = ','.join(map(f1, d))
        d = csvn(g['d']); val = [v for v in d if v is not None]; mw = p['mw']; f = [q for q in p['f'] if not re.match(r'No melhor dia d|Ficou desligada em|Não gerou em nenhum dia', q[0])]; nv = []
        if p.get('parts'): p['parts'] = [[a[0], round(C['parte'].get((i, fim), 0), 1)] for a, i in zip(p['parts'], PARTES[p['id']])]
        if val:
            topo = max(val); i = max(range(n), key=lambda j: d[j] if d[j] is not None else -9)
            p['inc'] = int(bool(mw) and topo > 5 and topo / mw > {'s': .5, 'e': 1.02}.get(p['t'], 1.1))
            if topo > .5:
                p['mx'] = [i, round(topo)]; p['fc'] = round(100 * sum(val) / len(val) / mw) if mw and len(val) > 300 and not p['inc'] else None
                if p['t'] in 'es' and not p['inc'] and mw > 50 and .5 < topo / mw < 1.05:
                    nv.append([f'No melhor dia dos últimos 12 meses ({dias[i][8:]}/{dias[i][5:7]}) entregou em média {round(100 * topo / mw)}% da potência instalada, 24 horas somadas.', FONTE, ''])
                z = sum(1 for v in val if v < .5)
                if p['t'] == 't' and mw > 50 and len(val) > 300 and z > 60:
                    nv.append([f'Ficou desligada em {z} dos {len(val)} dias com registro {per}: papel de reserva do sistema.', FONTE, ''])
            else:
                p['mx'] = None
                if 'fc' in p: p['fc'] = None
                if len(val) > 300: nv.append([f'Não gerou em nenhum dia com registro no ONS {per}.', FONTE, ''])
        else: p['mx'] = None
        j = next((q for q, t in enumerate(f) if t[0].startswith('Entre a primeira e a última')), len(f)); p['f'] = f[:j] + nv + f[j:]

    # ---- reservatórios
    dr = {d for d in C['dias_res'] if d <= fim}; anos = sorted({d[:4] for d in dr}); por = collections.defaultdict(dict)
    for (r, d), v in C['res'].items():
        if d <= fim: por[r][d] = v
    for h in hid:
        x = por.get(h['id'], {})
        if not x: print('  reservatório sem dado novo:', h['id'])
        for j, (k, c) in enumerate((('vol', 1), ('niv', 2), ('afl', 0), ('def', 0), ('nat', 0))):
            if h.get(k): h[k] = ','.join(fmt(v, c) for v in une(csvn(h[k]), {d: v[j] for d, v in x.items()}, dr))
        if h.get('v'):
            v = collections.OrderedDict(t.split(':') for t in h['v'].split(','))
            for d in sorted(x):
                if x[d][0] is not None: v[d[:7]] = f'{x[d][0]:.1f}'
            h['v'] = ','.join(f'{a}:{b}' for a, b in v.items())
        if h.get('q'):
            q = collections.OrderedDict((t.split(':')[0], t) for t in h['q'].split(','))
            for a in anos:
                w = [v[4] for d, v in x.items() if d[:4] == a and v[4] is not None]
                if w: q[a] = f'{a}:{round(sum(w) / len(w))}:{len(w)}'
            h['q'] = ','.join(q.values())
    H = {h['id']: h for h in hid}
    for r in rsv:
        if r.get('ear') and r['cod'] in C['ear_res']: r['ear'] = C['ear_res'][r['cod']]
        q = [(int(a), float(b)) for a, b, m in (t.split(':') for t in (H.get(r['id'], {}).get('q') or '').split(',') if t) if int(m) >= 360]
        if len(q) > 60:
            w, s = max(q, key=lambda t: t[1]), min(q, key=lambda t: t[1]); r['qx'] = [w[0], round(w[1]), s[0], round(s[1])]
            for t in r['f']:
                if t[0].startswith('Desde 1931, '): t[0] = f'Desde 1931, {w[0]} foi o ano mais molhado aqui ({br(w[1])} m³/s de vazão natural média) e {s[0]}, o mais seco ({br(s[1])} m³/s).'

    # ---- conferência antes de gravar
    b = sis['day']['SIN'][-1]
    if None in b or not 40000 < b[4] < 200000: erro(f'carga do SIN fora do esperado em {fim}: {b}')
    if abs(sum(b[:4]) - b[4] - b[5]) > 8000: print(f'  aviso: o balanço de {fim} não fecha, dado incompleto no ONS: {b}')
    soma = sum(v or 0 for g in ger for v in csvn(g['d'])[-1:]) + sum(v[-1] for v in sis['pq'].values()); total = sum(b[:4])
    if not .85 < soma / total < 1.1: erro(f'a soma das usinas ({soma:.0f} MW) não bate com o balanço ({total} MW) em {fim}')
    if any(sis['ear'][s][-1] is None for s in SUBS): erro('energia armazenada incompleta no último dia')
    mm, bi = sis['pq']['MMGDs'][-1], sis['bio'][-1] + sis['pq']['T3t'][-1]
    if mm > 1.05 * b[3] + 300 or bi > b[1]: print(f'  aviso: MMGD ({mm}) ou biomassa ({bi}) maior que a solar ({b[3]}) ou a térmica ({b[1]}) do balanço')
    print(f'período {dias[0]} a {fim}, {n} dias; carga {b[4]} MW médios; usinas {soma:.0f} de {total} MW')
    if fora: print('  usinas do ONS que ainda não estão no mapa:', sorted(((k[0], round(v)) for k, v in fora), key=lambda t: -t[1]))
    return dict(sistema=sis, geracao=ger, hidro=hid, usinas=usi, reservatorios=rsv), fim


def confere(novo):
    """Compara o recálculo com o que está gravado."""
    def anda(a, b, c, out):
        if isinstance(a, dict) and isinstance(b, dict):
            for k in a.keys() | b.keys(): anda(a.get(k), b.get(k), f'{c}.{k}', out)
        elif isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b): out.append((c, f'{len(a)} itens', f'{len(b)} itens'))
            for i, (x, y) in enumerate(zip(a, b)): anda(x, y, f'{c}[{i}]', out)
        elif isinstance(a, str) and isinstance(b, str) and a != b and ',' in a and len(a) > 200:
            anda(a.split(','), b.split(','), c, out)
        elif a != b: out.append((c, a, b))
    for k, v in novo.items():
        out = []; anda(le(k + '.json'), v, k, out); nums = [(c, a, b) for c, a, b in out if num(a) is not None and num(b) is not None]
        gr = [t for t in nums if abs(num(t[1]) - num(t[2])) > max(1.01, .01 * abs(num(t[1])))]
        print(f'{k}: {len(out)} diferenças, {len(nums)} numéricas, {len(gr)} acima de 1%'); [print('   ', c, str(a)[:110], '->', str(b)[:110]) for c, a, b in (gr[:12] or out[:6])]


def principal():
    hoje = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).date() if not os.environ.get('HOJE') else dia_(os.environ['HOJE'])
    # em janeiro e fevereiro também relê o ano anterior, que o ONS ainda corrige
    anos = sorted({hoje.year, (hoje - dt.timedelta(60)).year})
    print('anos lidos:', anos); novo, fim = monta(coleta(anos), os.environ.get('LIMITE'))
    if '--confere' in sys.argv: return confere(novo)
    mudou = []
    for k, v in novo.items():
        t = texto(v); c = os.path.join(DATA, k + '.json')
        if open(c, encoding='utf-8').read() != t:
            open(c, 'w', encoding='utf-8').write(t); mudou.append(k)
    print('arquivos alterados:', ', '.join(mudou) or 'nenhum')
    s = os.environ.get('GITHUB_OUTPUT')
    if s: open(s, 'a').write(f'fim={fim[8:]}/{fim[5:7]}/{fim[:4]}\n')


if __name__ == '__main__':
    principal()
