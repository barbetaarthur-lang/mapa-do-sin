B=https://ons-aws-prod-opendata.s3.amazonaws.com/dataset
curl -s -L -m 300 -A "mapa-do-sin/1.0 (+https://github.com/barbetaarthur-lang/mapa-do-sin)" -o /tmp/epe.zip "https://www.epe.gov.br/sites-pt/areas-de-atuacao/energia-eletrica/Documents/Casos%20de%20Refer%c3%aancia.zip"
mkdir -p /tmp/epe rede; unzip -q -o /tmp/epe.zip "*.zip" "*.xlsx" -d /tmp/epe; unzip -q -o /tmp/epe/pwfs.zip "*2030_*" -d /tmp/epe/z || find /tmp/epe -name pwfs.zip -exec unzip -q -o {} "*2030_*" -d /tmp/epe/z \;
python3 - <<'P'
import glob,gzip,os,re
for f in sorted(glob.glob('/tmp/epe/z/**/2030_*.PWF',recursive=True)):
    n=re.search(r'2030_(\d)',f)[1]; L=open(f,encoding='latin-1').read().split('\n'); out=[]; on=False; c=[]
    for l in L:
        k=l.strip()
        if re.fullmatch(r'D[A-Z]{3}( .*)?',k) and not on:
            nome=k[:4]; c.append(nome)
            if nome in('DBAR','DLIN','DGER','DELO','DCBA','DCLI','DCNV','DCCV','DARE','DBSH','DCER','DCSC','DGBT','DGLT','DBRE'): on=True
        if on: out.append(l.rstrip())
        if on and k.startswith('99999'): on=False
    b='\n'.join(out).encode('latin-1'); gzip.open(f'rede/epe{n}.pwf.gz','wb',9).write(b); print(os.path.basename(f),len(L),sorted(set(c)),os.path.getsize(f'rede/epe{n}.pwf.gz'))
P
find /tmp/epe -name "ListaUsinas.xlsx" -exec cp {} rede/ \;
for f in linha_transmissao/LINHA_TRANSMISSAO capacidade-transformacao/CAPACIDADE_TRANSFORMACAO subestacao/SUBESTACAO equipamento_controle_reativo/EQP_CONTROLE_REATIVO usina_conjunto/RELACIONAMENTO_USINA_CONJUNTO programacao_fluxo_controlado/PROGRAMACAO_FLUXO_CONTROLADO_2026_12_28 programacao_fluxo_controlado/PROGRAMACAO_FLUXO_CONTROLADO_2026_12_16; do curl -s "$B/$f.csv" | gzip -9 > rede/$(basename $f).csv.gz; done
curl -s "$B/geracao_usina_2_ho/GERACAO_USINA-2_2026_12.csv" | grep "^din_instante\|^2026-12-28\|^2026-12-16" | gzip -9 > rede/ger.csv.gz
for f in balanco_energia_subsistema_ho/BALANCO_ENERGIA_SUBSISTEMA_2026 intercambio_nacional_ho/INTERCAMBIO_NACIONAL_2026; do curl -s "$B/$f.csv" | grep "^id_sub\|^din_\|2026-12-28\|2026-12-16" | gzip -9 > rede/$(basename $f).csv.gz; done
curl -s "https://ons-aws-prod-opendata.s3.amazonaws.com/?list-type=2&prefix=dataset/restricao_coff_eolica_tm/" | grep -o "<Key>[^<]*csv<" | tail -1
F=$(curl -s "https://ons-aws-prod-opendata.s3.amazonaws.com/?list-type=2&prefix=dataset/restricao_coff_eolica_tm/" | grep -o "<Key>[^<]*csv<" | sed 's/<Key>dataset.//;s/<//' | tail -1); curl -s "$B/$F" | head -2 | cut -c1-600
ls -la rede; git add -f rede
