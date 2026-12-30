# Mapa do Sistema Interligado Nacional

Mapa interativo do SIN: linhas de transmissão de 230 kV ou mais, usinas acompanhadas pelo ONS, geração e carga diárias dos últimos 12 meses, reservatórios, cascatas hidráulicas, fluxo de potência hora a hora, preços da energia, crescimento do sistema ano a ano e grandes blecautes e déficits de energia.

Página estática, sem dependências externas. Para rodar no computador:

    python3 -m http.server

e abra http://localhost:8000.

## Dados

- [Dados abertos do ONS](https://dados.ons.org.br/): usinas, linhas, subestações, geração, carga, reservatórios e interrupções de carga
- Webmap da EPE: traçado das linhas e posição das usinas
- [Base de fluxo de potência da EPE](https://www.epe.gov.br/pt/leiloes-de-energia/leiloes-de-transmissao/bases-de-dados) (PDE 2036, caso de 2030, formato ANAREDE): rede abaixo de 230 kV, transformadores e limites de reativo
- Cadastro de hidrelétricas do NEWAVE (HIDR)
- Natural Earth: contornos geográficos

Causas e providências dos blecautes vêm de relatórios e reportagens ligados em cada evento. Os limites de cada conjunto estão descritos dentro do próprio mapa.

## Atualização diária

O arquivo `.github/workflows/atualiza.yml` roda `atualizador/atualiza.py` duas vezes por dia, no horário de Brasília:

- 17h07: nessa hora o ONS acaba de publicar os dados dos reservatórios
- 19h23: o ONS publica geração, carga e intercâmbio do dia anterior por volta das 19h
- 17h38, 19h52, 20h41, 23h13 e 6h49: horários de reserva, porque o GitHub às vezes atrasa ou descarta um disparo agendado. Sem dado novo, a execução não muda nada

O balanço do ONS junta a MMGD na solar e a biomassa na térmica. O script separa as duas a partir da geração por usina: biomassa são as usinas com esse combustível no ONS ou com código de biomassa na ANEEL (o que inclui o licor negro das fábricas de celulose), e as pequenas centrais térmicas (PCT), sem combustível informado, aparecem somadas a ela.

`atualizador/precos.py` roda em seguida e refaz a aba Preços: CMO do DESSEM (já com o dia seguinte, publicado por volta das 19h), semanas do DECOMP e, do NEWAVE, CMO mensal e valor da água por reservatório. O PLD mostrado é uma estimativa: CMO do ONS limitado pelo piso e pelos tetos da ANEEL. O oficial é o da CCEE. Os limites de cada ano ficam na tabela `LIM` desse arquivo e precisam ser atualizados todo mês de dezembro.

`atualizador/fluxo/fluxo.py` roda por último e refaz a aba Fluxos: 24 fotos do último dia fechado, cada uma com um fluxo de potência CA completo (Newton-Raphson em coordenadas polares, cerca de 8.400 barras), e as curvas PV por estado e por barra. Leva cerca de meia hora, então a aba muda por volta das 20h.

- **Referência angular:** geradores da UHE Ilha Solteira (barra Vθ I.SOLTUHE014, nº 2041, θ = 0°), a mesma da rede principal no caso da EPE. É uma só porque a rede simulada forma um único sistema síncrono. Itaipu 50 Hz e o Madeira entram como potência entregue nas conversoras.
- **Medido:** geração por usina, carga por estado e intercâmbio, do ONS. **Suposto:** tensões de controle, tapes, reatores e capacitores ligados.
- **Conferência:** uma hora que não converge, ou cujo intercâmbio se afasta mais de 150 MW do medido, repete a mais próxima, com aviso na aba. Se forem muitas, ficam as fotos do dia anterior.
- `atualizador/fluxo/dados/` guarda o cadastro de rede do ONS e os casos da EPE, de 29/12/2026.

O script principal refaz geração, carga, intercâmbio, curva horária, energia armazenada e níveis dos reservatórios, confere a soma das usinas com o balanço do SIN e só grava se algo mudou. Se o ONS estiver fora do ar ou a conferência falhar, o mapa fica com os dados anteriores. O mapa mostra os últimos 12 meses.

Para rodar fora de hora: aba Actions, "Atualiza os dados do ONS", Run workflow.

Não se atualizam sozinhos: o cadastro de usinas, linhas e subestações, a aba Histórico e a aba Blecautes, que são um retrato de 29/12/2026.

A fonte Archivo é distribuída sob a SIL Open Font License (`archivo-LICENSE.txt`).
