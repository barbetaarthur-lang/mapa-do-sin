set -x
python3 atualizador/atualiza.py; cp -r data /tmp/certo; python3 atualizador/atualiza.py | tail -1
python3 atualizador/prepara_teste.py corta; python3 atualizador/atualiza.py; for f in data/*.json; do cmp $f /tmp/certo/$(basename $f) && echo igual $f; done
python3 atualizador/prepara_teste.py virada; ls -la mock
ONS_DIR=mock HOJE=2027-01-04 python3 atualizador/atualiza.py
python3 - <<'P'
import json
s=json.load(open('data/sistema.json')); print(s['d0'],s['n'],s['hd0'],{k:len(v['SIN']) for k,v in s.items() if isinstance(v,dict) and 'SIN' in v},{k:len(v) for k,v in s['it'].items()},s['mon']['SIN'][-2:],s['eh']['SIN'][-3:],s['ear']['SE'][-4:],s['ena']['SE'][-2:])
h=json.load(open('data/hidro.json')); r=[x for x in h if x['id']=='SFSOBR'][0]; print(r['q'][-44:],r['v'][-44:],len(r['vol'].split(',')),r['vol'][-30:])
c=json.load(open('/tmp/certo/geracao.json')); g=json.load(open('data/geracao.json')); print(len(g[0]['d'].split(',')),g[3]['d'].split(',')[:5],c[3]['d'].split(',')[3:8])
p=json.load(open('data/usinas.json')); print([t[0] for x in p[:400] for t in x['f'] if '12 meses' in t[0]][:3],p[3]['mx'])
q=json.load(open('data/reservatorios.json')); print([(x['id'],x['qx']) for x in q if x.get('qx') and 2026 in x['qx'][::2]][:6],q[2]['ear'])
P
mkdir virada && cp data/*.json virada/; rm -rf mock; cp /tmp/certo/*.json data/; git add -f virada data
