echo "== CCEE identificado"; curl -s -m 40 -A "mapa-do-sin/1.0 (+https://github.com/barbetaarthur-lang/mapa-do-sin)" -o c.json -w '%{http_code} %{size_download} %{content_type}\n' "https://dadosabertos.ccee.org.br/api/3/action/package_show?id=pld_horario"; head -c 1500 c.json | tr '\n' ' '; echo
B=https://ons-aws-prod-opendata.s3.amazonaws.com/dataset
curl -s $B/newave_resultados_pmo/NEWAVE_RESULTADOS_MEDIA_PMO_2026_12.csv -o n.csv
python3 - <<'P'
import csv,json,collections
A=collections.defaultdict(dict); N={}
for x in csv.DictReader(open('n.csv',encoding='utf-8-sig'),delimiter=';'):
    if x['tip_agregacao']=='UHE' and x['cod_variavel'] in('VAGUA','VAGUAI','VARPI'): A[int(x['cod_elemento']),x['cod_variavel']][x['dat_inicio'][:7]]=float(x['val_variavel'] or 0); N[int(x['cod_elemento'])]=x['nom_elemento']
ms=['2026-12','2027-02','2027-05','2027-08','2027-09','2028-02','2028-09','2030-09']
for c in sorted(N): print(c,N[c],'|',[round(A[c,'VAGUA'].get(m,0)) for m in ms],'|',[round(A[c,'VAGUAI'].get(m,0)) for m in ms] if (c,'VAGUAI') in A else '-')
P
