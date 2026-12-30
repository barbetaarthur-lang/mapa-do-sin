B=https://ons-aws-prod-opendata.s3.amazonaws.com
curl -s "$B/?list-type=2&prefix=dataset/geracao_usina_2_ho/&max-keys=1000" | python3 -c "
import sys,re
r=[(k,int(s)) for k,s in re.findall(r'<Key>(.*?)</Key>.*?<Size>(.*?)</Size>',sys.stdin.read()) if k.endswith('.csv')]
print(len(r),'csv',round(sum(s for _,s in r)/1e9,1),'GB'); print([(k.split('USINA-2_')[1],round(s/1e6)) for k,s in r])"
cat > c.py <<'P'
import sys; sys.path.insert(0,'atualizador')
import atualiza as A, collections
for a,m in ((2026,12),(2026,8),(2023,6)):
    F=collections.defaultdict(float); D=collections.defaultdict(float); H=collections.Counter(); Q=collections.defaultdict(float)
    for x in A.linhas(f'geracao_usina_2_ho/GERACAO_USINA-2_{a}_{m:02d}.csv'):
        v=A.num(x['val_geracao'])
        if v is None: continue
        k=(x['nom_tipousina'],x['nom_tipocombustivel'],('PQU/'+x['nom_usina']) if 'PQU' in x['nom_usina'] or x['cod_modalidadeoperacao'].startswith('Pequenas') else 'despachada'); F[k]+=v; H[x['din_instante']]+=1
        if x['nom_tipousina'] in('TÉRMICA','NUCLEAR'): D[x['din_instante'][:10]]+=v
    n=len(H); print(a,m,'horas',n)
    for k,v in sorted(F.items(),key=lambda t:-t[1]): print('  ',k,round(v/n,1))
    if a==2026:
        T=collections.defaultdict(float)
        for x in A.linhas(f'balanco_energia_subsistema_ho/BALANCO_ENERGIA_SUBSISTEMA_{a}.csv'):
            if x['id_subsistema']=='SIN' and x['din_instante'][:7]==f'{a}-{m:02d}': T[x['din_instante'][:10]]+=float(x['val_gertermica'] or 0)
        print('termica balanço x usinas',[(d[8:],round(T[d]/24),round(D[d]/24)) for d in sorted(T)][:12])
P
python3 c.py; rm c.py
