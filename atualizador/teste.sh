python3 - <<'P'
import urllib.request,json,gzip
U='https://apicarga.ons.org.br/prd/cargaverificada?dat_inicio={d}&dat_fim={d}&cod_areacarga={a}'
o={}
for a in 'SECO S NE N RJ SP MG ES MT MS DF GO AC RO PR SC RS BASE BAOE ALPE PBRN CE PI TON PA MA AP AM RR'.split():
    for d in('2026-12-16','2026-12-28'):
        try:
            r=urllib.request.urlopen(urllib.request.Request(U.format(d=d,a=a),headers={'User-Agent':'mapa-do-sin (github)'}),timeout=60); j=json.loads(r.read()); o[a+d]=j
            if d>'2026-12-2': print(a,len(j),{k:v for k,v in j[28].items()} if a in('SP','ALPE') and len(j)>28 else round(sum(x.get('val_cargaglobal') or 0 for x in j)/max(len(j),1)))
        except Exception as e: print(a,d,repr(e)[:120])
gzip.open('rede/carga.json.gz','wt').write(json.dumps(o))
P
rm -f rede/carga.csv.gz; git add -f -A rede
