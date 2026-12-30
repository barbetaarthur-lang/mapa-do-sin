# Mapa do Sistema Interligado Nacional

Mapa interativo do SIN: linhas de transmissão de 230 kV ou mais, usinas acompanhadas pelo ONS, geração e carga diárias dos últimos 12 meses, reservatórios, cascatas hidráulicas, preços da energia, crescimento do sistema ano a ano e grandes blecautes e déficits de energia.

Página estática, sem dependências externas. Para rodar no computador:

    python3 -m http.server

e abra http://localhost:8000.

## Dados

- [Dados abertos do ONS](https://dados.ons.org.br/): usinas, linhas, subestações, geração, carga, reservatórios e interrupções de carga
- Webmap da EPE: traçado das linhas e posição das usinas
- Cadastro de hidrelétricas do NEWAVE (HIDR)
- Natural Earth: contornos geográficos

Causas e providências dos blecautes vêm de relatórios e reportagens ligados em cada evento. Os limites de cada conjunto estão descritos dentro do próprio mapa.

## Atualização diária

O arquivo `.github/workflows/atualiza.yml` roda `atualizador/atualiza.py` duas vezes por dia, no horário de Brasília:

- 17h07: nessa hora o ONS acaba de publicar os dados dos reservatórios
- 19h23: o ONS publica geração, carga e intercâmbio do dia anterior por volta das 19h

O balanço do ONS junta a MMGD na solar e a biomassa na térmica. O script separa as duas a partir da geração por usina: biomassa são as usinas com esse combustível no ONS ou com código de biomassa na ANEEL (o que inclui o licor negro das fábricas de celulose), e as pequenas centrais térmicas (PCT), sem combustível informado, aparecem somadas a ela.

`atualizador/precos.py` roda em seguida e refaz a aba Preços: CMO do DESSEM (já com o dia seguinte, publicado por volta das 19h), semanas do DECOMP e, do NEWAVE, CMO mensal e valor da água por reservatório. O PLD mostrado é uma estimativa: CMO do ONS limitado pelo piso e pelos tetos da ANEEL. O oficial é o da CCEE. Os limites de cada ano ficam na tabela `LIM` desse arquivo e precisam ser atualizados todo mês de dezembro.

O script principal refaz geração, carga, intercâmbio, curva horária, energia armazenada e níveis dos reservatórios, confere a soma das usinas com o balanço do SIN e só grava se algo mudou. Se o ONS estiver fora do ar ou a conferência falhar, o mapa fica com os dados anteriores. O mapa mostra os últimos 12 meses.

Para rodar fora de hora: aba Actions, "Atualiza os dados do ONS", Run workflow.

Não se atualizam sozinhos: o cadastro de usinas, linhas e subestações, a aba Histórico e a aba Blecautes, que são um retrato de 29/12/2026.

A fonte Archivo é distribuída sob a SIL Open Font License (`archivo-LICENSE.txt`).
