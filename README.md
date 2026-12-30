# Mapa do Sistema Interligado Nacional

Mapa interativo do SIN: linhas de transmissão de 230 kV ou mais, usinas acompanhadas pelo ONS, geração e carga diárias de 2026, reservatórios, cascatas hidráulicas, crescimento do sistema ano a ano e grandes blecautes e déficits de energia.

Página estática, sem dependências externas. Para rodar no computador:

    python3 -m http.server

e abra http://localhost:8000.

## Dados

- [Dados abertos do ONS](https://dados.ons.org.br/): usinas, linhas, subestações, geração, carga, reservatórios e interrupções de carga
- Webmap da EPE: traçado das linhas e posição das usinas
- Cadastro de hidrelétricas do NEWAVE (HIDR)
- Natural Earth: contornos geográficos

Os dados vão até 28/12/2026. Causas e providências dos blecautes vêm de relatórios e reportagens ligados em cada evento. Os limites de cada conjunto estão descritos dentro do próprio mapa.

A fonte Archivo é distribuída sob a SIL Open Font License (`archivo-LICENSE.txt`).
