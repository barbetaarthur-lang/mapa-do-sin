B=https://ons-aws-prod-opendata.s3.amazonaws.com
for p in carga_verificada_tm carga_programada_tm; do curl -s "$B/?list-type=2&prefix=dataset/$p/&max-keys=1000" | grep -o "<Key>[^<]*csv</Key><LastModified>[^<]*" | sed 's/<[^>]*>/ /g' | tail -3; done
F=$(curl -s "$B/?list-type=2&prefix=dataset/carga_verificada_tm/" | grep -o "<Key>[^<]*csv<" | sed 's/<Key>//;s/<//' | grep 2026 | tail -1); curl -s "$B/$F" | head -2; curl -s "$B/$F" | cut -d';' -f1 | sort | uniq -c | head -60
python3 - <<'P'
import urllib.request,re
B='https://ons-aws-prod-opendata.s3.amazonaws.com/'
t=urllib.request.urlopen(B+'?list-type=2&prefix=dataset/carga_verificada_tm/').read().decode(); k=[x for x in re.findall('<Key>([^<]*csv)<',t)]; print(len(k),k[-40:])
import gzip
o=[]; 
for f in k:
    if '2026' in f or not re.search(r'20\d\d',f):
        L=urllib.request.urlopen(B+f).read().decode('utf-8-sig').splitlines(); o+=([L[0]] if not o else [])+[l for l in L if '2026-12-28' in l or '2026-12-16' in l]
gzip.open('rede/carga.csv.gz','wt').write('\n'.join(o)); print(len(o)); print('\n'.join(o[:3]))
P
git add -f rede
