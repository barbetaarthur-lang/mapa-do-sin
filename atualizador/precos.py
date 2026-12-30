#!/usr/bin/env python3
"""Preços para o Mapa do SIN: CMO do DESSEM, do DECOMP e do NEWAVE, valor da água e PLD estimado.

- DESSEM: CMO semi-horário do ONS, que já traz o dia seguinte
- DECOMP: CMO semanal do ONS (semanas passadas) e relatório executivo do PMO (próximas semanas)
- NEWAVE: resultados médios do PMO (CMO por mês até o fim do horizonte e valor da água por usina)

O PLD aqui é uma estimativa: CMO de cada hora limitado pelo piso e pelos tetos da ANEEL. O PLD
oficial é calculado e publicado pela CCEE, com uma rodada própria do DESSEM.
Precisa do pdftotext (pacote poppler-utils) para as próximas semanas do DECOMP.
"""
import collections, datetime as dt, json, os, re, subprocess, sys, tempfile, urllib.error, urllib.parse, urllib.request
from atualiza import DATA, JANELA, br, dia_, iso, linhas, num, texto

S4 = ['SE', 'S', 'NE', 'N']
NOME = {'SUDESTE': 'SE', 'SUL': 'S', 'NORDESTE': 'NE', 'NORTE': 'N'}
# piso, teto horário e teto estrutural do PLD em R$/MWh: atualizar todo mês de dezembro
LIM = {'2026': [57.31, 1611.04, 785.27],    # Despacho ANEEL 3.850/2025
       '2027': [46.32, 1688.63, 823.09]}    # Despacho ANEEL 4.815/2026
HORAS = 60
REL = 'https://www.ons.org.br/AcervoDigitalDocumentosEPublicacoes/'
media = lambda l: sum(l) / len(l)


def limites(d):
    if d[:4] in LIM: return LIM[d[:4]]
    print('  aviso: faltam os limites do PLD de', d[:4]); return LIM[max(LIM)]


def pld(horas, d):
    a, h, e = limites(d); v = [min(h, max(a, x)) for x in horas]; m = media(v)
    return [max(a, x * e / m) for x in v] if m > e else v


def dessem(P, hoje):
    H = collections.defaultdict(lambda: collections.defaultdict(list))
    for a in sorted({(hoje - dt.timedelta(60)).year, hoje.year, (hoje + dt.timedelta(1)).year}):
        for x in linhas(f'cmo_tm/CMO_SEMIHORARIO_{a}.csv'):
            v = num(x['val_cmo']); t = x['din_instante']
            if v is not None: H[x['id_subsistema'], t[:10]][int(t[11:13])].append(v)
    if not H: sys.exit('ERRO: o ONS não devolveu o CMO semi-horário')
    ok = {k: [media(v[h]) for h in range(24)] for k, v in H.items() if len(v) == 24}
    fim = max(d for d in {d for _, d in ok} if all((s, d) in ok for s in S4))
    d0 = dia_(P.get('d0', '2026-01-01')); ini = max(d0, dia_(fim) - dt.timedelta(JANELA - 1))
    dias = [iso(ini + dt.timedelta(i)) for i in range((dia_(fim) - ini).days + 1)]
    vel = lambda k, s, d: (lambda i: P[k][s][i] if k in P and 0 <= i < len(P[k][s]) else None)((dia_(d) - d0).days)
    r = lambda v: round(v, 2)
    P['cmo'], P['pld'] = ({s: [r(media(f(ok[s, d], d))) if (s, d) in ok else vel(k, s, d) for d in dias] for s in S4} for k, f in (('cmo', lambda v, d: v), ('pld', pld)))
    hd = dias[-HORAS:]; P['hr'] = {s: [[round(x, 2) for x in ok[s, d]] if (s, d) in ok else None for d in hd] for s in S4}
    P['d0'], P['n'], P['hd0'] = dias[0], len(dias), hd[0]


def decomp(P, hoje):
    W = {x[0]: x for x in P.get('sem', [])}; T = collections.defaultdict(dict)
    for a in sorted({(hoje - dt.timedelta(60)).year, hoje.year}):
        for x in linhas(f'cmo_se/CMO_SEMANAL_{a}.csv'): T[x['din_instante'][:10]][x['id_subsistema']] = num(x['val_cmomediasemanal'])
    for d, v in T.items():
        if all(v.get(s) is not None for s in S4): W[d] = [d] + [v[s] for s in S4]
    P['sem'] = [W[d] for d in sorted(W)][-60:]
    sab = hoje - dt.timedelta((hoje.weekday() + 2) % 7)          # sábado que abriu a semana operativa
    for w in (sab + dt.timedelta(7), sab, sab - dt.timedelta(7)):
        f = w + dt.timedelta(6)
        for nome in (f'RELATORIO-PMO-{w:%d_%m_%y} a {f:%d_%m_%y}.pdf', f'RELATORIO-PMO-{w:%d_%m} a {f:%d_%m}.pdf', f'RELATORIO-PMO-{w:%d_%m_%Y} a {f:%d_%m_%Y}.pdf'):
            url = REL + urllib.parse.quote(nome)
            try:
                b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'mapa-do-sin (github)'}), timeout=90).read()
            except urllib.error.HTTPError: continue
            except Exception as e: print('  relatório do PMO:', e); continue
            if b[:4] != b'%PDF': continue
            r = le_relatorio(b, w)
            if r: r['url'] = url; P['dec'] = r; return
            print('  não consegui ler a tabela de CMO de', nome)
    print('  sem relatório novo do PMO; fica o anterior')


def le_relatorio(b, w):
    with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
        f.write(b); f.flush(); t = subprocess.run(['pdftotext', '-layout', f.name, '-'], capture_output=True, text=True).stdout
    if f'{w:%d/%m}' not in t: return None
    V = {}; br_ = lambda x: float(x.replace('.', '').replace(',', '.'))
    for m in re.finditer(r'^\s*Sem1\s+Sem2.*\n((?:\s*(?:Sudeste|Sul|Nordeste|Norte)\s+[\d.,\s]+\n){4})', t, re.M):
        for l in m[1].strip().split('\n'):
            p = l.split(); V[NOME[p[0].upper()]] = [br_(x) for x in p[1:]]
        break
    pm = re.search(r'PMO\s+(?:DE\s+)?([A-ZÇ]+)\s+(?:DE\s+)?(\d{4})', t)
    M = ['JANEIRO', 'FEVEREIRO', 'MARÇO', 'ABRIL', 'MAIO', 'JUNHO', 'JULHO', 'AGOSTO', 'SETEMBRO', 'OUTUBRO', 'NOVEMBRO', 'DEZEMBRO']
    if len(V) < 4 or not pm or pm[1] not in M or len({len(v) for v in V.values()}) != 1: return None
    d1 = dt.date(int(pm[2]), M.index(pm[1]) + 1, 1); s1 = d1 - dt.timedelta((d1.weekday() + 2) % 7); at = (w - s1).days // 7
    para = re.search(r'SE/CO:.*?(?:para|em)\s+R\$\s*([\d.,]+)/MWh', t)
    # confere a coluna da semana com o valor escrito no texto do relatório
    if not 0 <= at < len(V['SE']) or (para and abs(br_(para[1]) - V['SE'][at]) > .02): print('  semana do relatório não confere', at, V['SE'], para and para[1]); return None
    return {'pmo': f'{d1:%Y-%m}', 'at': at, 'w': [[iso(s1 + dt.timedelta(7 * k + 6))] + [V[s][k] for s in S4] for k in range(len(V['SE']))]}


def newave(P, hoje):
    """Lê o PMO mais novo e, uma vez só, os anteriores ainda não guardados."""
    ant = P.setdefault('ant', {}); mais = lambda m, k: f'{(m0 := int(m[:4]) * 12 + int(m[5:]) - 1 + k) // 12}-{m0 % 12 + 1:02d}'
    cab = f'{hoje:%Y-%m}'; novo = None
    for k in range(1, -13, -1):
        pmo = mais(cab, k)
        if novo and pmo in ant: continue
        C = collections.defaultdict(dict); A = collections.defaultdict(dict)
        for x in linhas(f'newave_resultados_pmo/NEWAVE_RESULTADOS_MEDIA_PMO_{pmo[:4]}_{pmo[5:]}.csv'):
            v = x['cod_variavel']
            if v == 'CMO' and x['tip_agregacao'] == 'SBM' and x['nom_patamar'].startswith('0') and x['nom_elemento'] in NOME: C[NOME[x['nom_elemento']]][x['dat_inicio'][:7]] = num(x['val_variavel'])
            elif v == 'VAGUA' and x['tip_agregacao'] == 'UHE' and not novo: A[int(x['cod_elemento'])][x['dat_inicio'][:7]] = num(x['val_variavel'])
        if len(C) < 4: continue
        ms = sorted(C['SE']); ant[pmo] = [round(C['SE'][m], 1) for m in ms if m >= pmo][:13]
        if not novo:
            novo = pmo; ms = [m for m in ms if m >= pmo]
            P['nw'] = {'pmo': pmo, 'm0': ms[0], 'cmo': {s: [round(C[s][m], 1) for m in ms] for s in S4}}; ag = {}
            for r in json.load(open(os.path.join(DATA, 'reservatorios.json'), encoding='utf-8')):
                a = A.get(r['cod'])
                # em R$/hm³, como sai do NEWAVE; a página converte para R$/MWh pela produtibilidade da cascata
                if r['t'] and a and r['aj'][1]: ag[r['cod']] = [round(max(0, -(a.get(m) or 0))) for m in ms]
            P['agua'] = ag
    for m in sorted(ant)[:-13]: del ant[m]


def principal():
    hoje = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).date() if not os.environ.get('HOJE') else dia_(os.environ['HOJE'])
    c = os.path.join(DATA, 'precos.json'); velho = open(c, encoding='utf-8').read() if os.path.exists(c) else '{}'; P = json.loads(velho)
    dessem(P, hoje); P['lim'] = LIM
    for f in (decomp, newave):                                  # se um falhar, fica a previsão anterior
        try: f(P, hoje)
        except (Exception, SystemExit) as e:
            print(f'  aviso: {f.__name__} falhou e ficou como estava: {e!r}')
            if not P.get('dec' if f is decomp else 'nw'): raise
    fim = iso(dia_(P['d0']) + dt.timedelta(P['n'] - 1)); print('CMO até', fim, {s: P['cmo'][s][-1] for s in S4}, '| semanas', P.get('dec', {}).get('w', [])[:7], '| NEWAVE', P.get('nw', {}).get('pmo'))
    if texto(P) != velho: open(c, 'w', encoding='utf-8').write(texto(P)); print('arquivo alterado: precos')


if __name__ == '__main__':
    principal()
