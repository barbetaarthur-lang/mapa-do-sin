time python3 atualizador/semeia.py; cp data/sistema.json /tmp/a.json; cp data/usinas.json /tmp/u.json
time python3 atualizador/atualiza.py; python3 - <<'P'
import json
a=json.load(open('/tmp/a.json')); b=json.load(open('data/sistema.json'))
for k in ('bio','hx','mx'): print(k,len(a[k]),len(b[k]),'diferentes',sum(x!=y for x,y in zip(a[k],b[k])),[(x,y) for x,y in zip(a[k],b[k]) if x!=y][:2] if k!='hx' else '')
print(sum(p.get('bio',0) for p in json.load(open('data/usinas.json'))),b['bio'][-5:],b['mx'][-3:],b['hx'][-1][12])
P
git add -f data/sistema.json data/usinas.json; rm -rf atualizador/__pycache__
