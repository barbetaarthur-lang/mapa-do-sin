B=https://ons-aws-prod-opendata.s3.amazonaws.com
for p in newave_resultados_pmo newave_matriz_pmo newave_previsao_unsi_pmo dessem_operacaohidro balanco_dessem_geral balanco_dessem_detalhe previsaocargasemanal previsaocargaglobalpmo programacao_diaria cvu_usitermica_se dados_gt_novomodelo_ct_pmo_pld; do echo "== $p"; curl -s "$B/?list-type=2&prefix=dataset/$p/" > l.xml; python3 - <<'P'
import re
r=re.findall(r'<Key>(.*?)</Key><LastModified>(.*?)</LastModified>.*?<Size>(.*?)</Size>',open('l.xml').read()); print(len(r),'arquivos'); c=[x for x in r if x[0].endswith(('.csv','.json','.pdf','.txt'))]
for k,m,s in sorted(c,key=lambda x:x[1])[-7:]: print(m[:16],s,k)
P
F=$(python3 - <<'P'
import re
r=re.findall(r'<Key>(.*?)</Key><LastModified>(.*?)</LastModified>',open('l.xml').read()); c=[x for x in r if x[0].endswith('.csv')]; print(sorted(c,key=lambda x:x[1])[-1][0] if c else '')
P
); [ -n "$F" ] && curl -s "$B/$F" -o x.csv && head -4 x.csv | cut -c1-600 && echo ... && tail -2 x.csv | cut -c1-600; done
echo "== CMO"; curl -s "$B/dataset/cmo_se/CMO_SEMANAL_2026.csv" | grep "^SE" | tail -14; python3 - <<'P'
import csv,io,urllib.request,collections
B='https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/cmo_tm/CMO_SEMIHORARIO_2026.csv'
t=io.TextIOWrapper(urllib.request.urlopen(B),encoding='utf-8-sig'); D=collections.defaultdict(list); M=collections.defaultdict(list)
for x in csv.DictReader(t,delimiter=';'):
    v=float(x['val_cmo'] or 0); D[x['din_instante'][:10],x['id_subsistema'].strip()].append(v); M[x['din_instante'][:7],x['id_subsistema'].strip()].append(v)
for d in sorted({k[0] for k in D})[-6:]: print(d,{s:(round(sum(D[d,s])/len(D[d,s]),1),max(D[d,s]),len(D[d,s])) for s in('SE','S','NE','N')})
for d in sorted({k[0] for k in M}): print(d,{s:(round(sum(M[d,s])/len(M[d,s]),1),round(max(M[d,s]),1),len(M[d,s])) for s in('SE','S','NE','N')})
P
