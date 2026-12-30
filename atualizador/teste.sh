sudo apt-get install -y -qq poppler-utils >/dev/null 2>&1
A="https://www.ons.org.br/AcervoDigitalDocumentosEPublicacoes"
for n in "RELATORIO-PMO-24_10_26%20a%2030_10_26" "RELATORIO-PMO-03_10_26%20a%2009_10_26" "RELATORIO-PMO-19_12_26%20a%2025_12_26" "RELATORIO-PMO-26_12_26%20a%2001_01_27" "RELATORIO-PMO-26_12_26%20a%2001_01_2027" "RELATORIO-PMO-02_01_27%20a%2008_01_27" "RELATORIO-PMO-05_12_26%20a%2011_12_26" "Informe%20do%20PMO%20-%20SET_2026%20-%20RV2" "Informe%20do%20PMO%20-%20DEZ_2026%20-%20RV3" "Informe%20do%20PMO%20-%20JAN_2027%20-%20RV0"; do c=$(curl -s -m 60 -o p.pdf -w '%{http_code} %{size_download} %{content_type}' "$A/$n.pdf"); echo "#### $n -> $c"; if head -c4 p.pdf | grep -q PDF; then pdftotext -layout p.pdf p.txt; grep -n -i -A28 "Custo Marginal de Opera..o *. *CMO" p.txt | grep -v "^[0-9]*-\s*$" | cut -c1-170 | tail -45; fi; done
echo "== valor da agua"; B=https://ons-aws-prod-opendata.s3.amazonaws.com/dataset
curl -s $B/newave_resultados_pmo/NEWAVE_RESULTADOS_MEDIA_PMO_2026_12.csv -o n.csv
python3 - <<'P'
import csv
for x in csv.DictReader(open('n.csv',encoding='utf-8-sig'),delimiter=';'):
    if x['cod_variavel']=='VAGUA' and x['tip_agregacao']=='REE' and x['dat_inicio'][:7] in('2026-12','2027-02','2027-06','2027-09','2028-09'): print(x['dat_inicio'][:7],x['nom_elemento'],x['nom_patamar'],x['val_variavel'])
P
