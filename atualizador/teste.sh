B=https://ons-aws-prod-opendata.s3.amazonaws.com/dataset
curl -s $B/newave_resultados_pmo/NEWAVE_RESULTADOS_MEDIA_PMO_2026_12.csv -o n.csv; curl -s $B/cmo_tm/CMO_SEMIHORARIO_2026.csv -o c.csv; curl -s $B/cmo_se/CMO_SEMANAL_2026.csv -o w.csv
curl -s "https://ons-aws-prod-opendata.s3.amazonaws.com/?list-type=2&prefix=dataset/newave_resultados_pmo/" | grep -o "<Key>[^<]*</Key><LastModified>[^<]*" | grep csv | sed 's/<[^>]*>/ /g' | head -3
python3 - <<'P'
import csv,collections
V=collections.Counter(); C=[]
for x in csv.DictReader(open('n.csv',encoding='utf-8-sig'),delimiter=';'):
    V[x['nom_cenario'],x['tip_agregacao'],x['cod_variavel'],x['nom_variavel']]+=1
    if 'CMO' in x['cod_variavel'].upper() or 'MARG' in x['nom_variavel'].upper() or 'GUA' in x['nom_variavel'].upper(): C.append(x)
for k,n in sorted(V.items()): print(k,n)
print(sorted({(x['tip_agregacao'],x['nom_elemento'],x['cod_variavel']) for x in C})[:60])
for s in ('SUDESTE','SUL','NORDESTE','NORTE'):
    print(s,[(x['dat_inicio'][:7],round(float(x['val_variavel']),1)) for x in C if x['nom_elemento'].strip()==s and x['cod_variavel'].startswith('CMO') and x['nom_patamar'].startswith('0')][:26])
H=collections.defaultdict(list)
for x in csv.DictReader(open('c.csv',encoding='utf-8-sig'),delimiter=';'): H[x['id_subsistema'].strip(),x['din_instante'][:13]].append(float(x['val_cmo'] or 0))
mi,mh,me=57.31,1611.04,785.27
P=collections.defaultdict(dict)
for (s,h),v in H.items(): P[s,h[:10]][h[11:13]]=min(mh,max(mi,sum(v)/len(v)))
print('04/11',[(h,round(P['SE','2026-11-04'][h],2)) for h in('00','18','19','20','21')],round(sum(P['SE','2026-11-04'].values())/24,2))
M=collections.defaultdict(list); acima=[]
for (s,d),v in P.items():
    m=sum(v.values())/len(v)
    if m>me: acima.append((s,d,round(m)))
    M[s,d[:7]].append(min(m,me))
for s in('SE','S','NE','N'): print(s,[(m[5:],round(sum(v)/len(v),2)) for (q,m),v in sorted(M.items()) if q==s])
print('dias acima do teto estrutural',acima[:20])
hoje=[d for (s,d) in P if s=='SE']; print(hoje[0],hoje[-1],len(hoje)); import datetime as dt
a=dt.date(2026,1,1); print('faltam',[ (a+dt.timedelta(i)).isoformat() for i in range(364) if (a+dt.timedelta(i)).isoformat() not in hoje])
P
echo "== semanas"; grep "^SE" w.csv | head -5; date -u
