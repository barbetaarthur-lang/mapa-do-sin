B=https://ons-aws-prod-opendata.s3.amazonaws.com
echo "== pastas do ONS"; curl -s "$B/?list-type=2&prefix=dataset/&delimiter=/" | grep -o "<Prefix>dataset/[^<]*" | sed 's/<Prefix>dataset.//' | tr '\n' ' '
echo; for p in cmo; do echo "== $p"; curl -s "$B/?list-type=2&prefix=dataset/$p" | python3 -c "
import sys,re
t=sys.stdin.read()
for k,m,s in re.findall(r'<Key>(.*?)</Key><LastModified>(.*?)</LastModified>.*?<Size>(.*?)</Size>',t):
    if '.csv' in k and ('2026' in k or '2025' in k or '_20' not in k): print(m,s,k)"; done
for f in cmo_tm/CMO_SEMIHORARIO_2026.csv cmo_se/CMO_SEMANAL_2026.csv; do echo "== $f"; curl -s "$B/dataset/$f" -o x.csv -w '%{http_code}\n'; head -3 x.csv; tail -3 x.csv; done
echo "== CCEE"; UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/143 Safari/537.36"
curl -s -m 40 -A "$UA" -o c.json -w '%{http_code} %{size_download}\n' "https://dadosabertos.ccee.org.br/api/3/action/package_list"; head -c 6000 c.json; echo
for d in pld_horario pld_media_mensal pld_media_diaria pld_media_semanal pld_horario_submercado; do echo "-- $d"; curl -s -m 40 -A "$UA" "https://dadosabertos.ccee.org.br/api/3/action/package_show?id=$d" | python3 -c "
import sys,json
try:
    j=json.load(sys.stdin)
    for r in j.get('result',{}).get('resources',[]): print(r.get('name'),r.get('format'),r.get('last_modified') or r.get('created'),r.get('url'),r.get('datastore_active'),r['id'])
except Exception as e: print('erro',e)"; done
