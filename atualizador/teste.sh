B=https://ons-aws-prod-opendata.s3.amazonaws.com
for p in programacao_fluxo_controlado balanco_dessem_detalhe cophi ind_qualid_dfp_regime programacao_diaria; do echo "== $p"; curl -s "$B/?list-type=2&prefix=dataset/$p/" | grep -o "<Key>[^<]*</Key><LastModified>[^<]*</LastModified>.\{0,120\}<Size>[^<]*" | sed 's/<[^>]*>/ /g;s/&quot;[^ ]*//g' | grep -v parquet | tail -5 | cut -c1-170; F=$(curl -s "$B/?list-type=2&prefix=dataset/$p/" | grep -o "<Key>[^<]*csv<" | sed 's/<Key>//;s/<//' | tail -1); [ -n "$F" ] && curl -s "$B/$F" -o x.csv && head -3 x.csv | cut -c1-600 && tail -2 x.csv | cut -c1-600; done
F=$(curl -s "$B/?list-type=2&prefix=dataset/programacao_fluxo_controlado/" | grep -o "<Key>[^<]*csv<" | sed 's/<Key>//;s/<//' | tail -1); curl -s "$B/$F" -o f.csv; python3 - <<'P'
import csv,collections
R=list(csv.DictReader(open('f.csv',encoding='utf-8-sig'),delimiter=';')); print(len(R),list(R[0]))
for c in R[0]:
    v=collections.Counter(r[c] for r in R)
    if len(v)<80: print(c,len(v),list(v)[:80])
P
curl -s "$B/dataset/linha_transmissao/LINHA_TRANSMISSAO.csv" -o l.csv; python3 - <<'P'
import csv,collections
R=[{k:(v or '').strip() for k,v in r.items()} for r in csv.DictReader(open('l.csv',encoding='utf-8-sig'),delimiter=';')]; A=[r for r in R if not r['dat_desativacao']]
print(len(R),'linhas',len(A),'ativas; com barra',sum(bool(r['num_barra_de'] and r['num_barra_para']) for r in A),'com x',sum(bool(r['val_reatancia']) for r in A),'com limite',sum(bool(r['val_capacoperlongasemlimit']) for r in A)); print(collections.Counter(r['val_niveltensao_kv'] for r in A)); print(collections.Counter(r['nom_tipoderede'] for r in A))
P
