# 44 · Adaptador ATX aberto para a comunidade (atx-adapter-product)

Madrugada de 6/dez/2026. Só leitura e pesquisa. Nada foi montado nem medido.
Base lida: `docs/pt-BR/solucao-barata-fonte.md`, `design/psu-v2/01, 07, 08, 10, 12, 13`, `research/psu/04 e 12`, `research/projetos-abertos/hackaday*.md`, relatórios 08, 10, 11, 12, 24, 25 e 28 desta pasta. Não repito o que está lá. Só aponto onde está.

Rótulos: **FATO** (com fonte), **DEDUÇÃO** (raciocínio meu), **IDEIA** (sem prova, com o primeiro teste barato), **NÃO VERIFICADO**, **ESTIMATIVA** (conta minha).

## Resumo

1. Existe um público real, mas pequeno: a mesma fonte da HP (Q1278-60072) serve a 815mfp, 4200, 4500, 5500mfp e cc800ps. Hoje ela custa US$ 217 nova lá fora e R$ 2.056 no Brasil. Ninguém publicou uma substituta aberta.
2. A ideia que mais vale: uma placa com **saídas JST VH iguais às da PPQ (CN2 de 5 vias e CN3 de 8 vias) e a mesma furação**. Assim ela encaixa no chicote original de qualquer scanner com essa fonte, sem precisar saber a pinagem do J18.
3. Proposta em 3 níveis: (0) só a "receita" documentada; (1) placa portadora simples, de 2 camadas, para módulos prontos; (2) placa montada (PCBA) completa. Fazer o nível 1 só depois dos testes E0/E1. O nível 2 só se houver procura.
4. Distribuição sem estoque: GitHub + Hackaday.io + **Projeto Compartilhado na PCBWay** (o autor recebe 10 % de cada pedido) + certificação OSHWA, que é grátis. Tindie: só se outra pessoa quiser vender. Para a CAMP, vender e exportar a partir do Brasil não compensa (DEDUÇÃO).
5. Bloqueios antes de qualquer PCB: corrente de cada trilho (E0), 20 partidas com a ATX (E1) e a ordem física dos pinos do CN2/CN3 na nossa unidade.

---

## Achados

### A. Existe público? (mercado e precedentes)

| Item | Rótulo e fonte |
|---|---|
| A fonte HP Q1278-60072 é vendida **nova por US$ 217,53**. A loja a lista para cc800ps, 4500 (impressora, PS e mfp), scanner 4500, 815mfp, scanner 4200 e 5500mfp | FATO: [Wide Image Solutions](https://wideimagesolutions.com/products/power-supply-for-the-hp-designjet-815mfp-5500mfp-4200-cc800-series-q1278-60072-new) (a página não cita Mean Well/PPQ) |
| No Brasil, a mesma peça custa R$ 2.055,90 na Printertec. É a única oferta achada | FATO: relatório 08 |
| O adendo do manual Contex dá a PPQ-1003D para GN67D, GP67D, GQ67D e GR67D. O manual cobre Cougar/Chameleon/Premier Tx 36, Chroma/Crystal Tx 40 e Magnum XL 54 | FATO: `research/psu/04` §1 |
| Na Copytechnet há um caso de 815mfp quase igual ao nosso (só liga reconectando o conector da placa principal). Sem desfecho. Um técnico chama a fonte de "notoriously bad" | FATO (relato): `research/psu/04` §2.1 |
| Uma oficina espanhola consertou quatro PPQ-1003-R4 de 815mfp | FATO (relato): `research/psu/12` §2 |
| Não achei nenhuma substituta aberta ou comercial (de terceiros) para a PPQ-1003D. Nenhum projeto Contex/HP no hackaday.io | FATO (ausência): busca desta noite; `research/projetos-abertos/hackaday.md` |
| Precedente direto: **ATX4VC** (dekuNukem, Reino Unido). Adaptador de ATX para computadores antigos com +12, +5, +3,3, −5 e −12 V. Vende por **US$ 39,99** na Tindie. O projeto está aberto no GitHub | FATO: [Tindie](https://www.tindie.com/products/dekunukem/atx4vc-atx-power-on-retro-computers/), [GitHub](https://github.com/dekuNukem/ATX4VC) |
| Há outros adaptadores de ATX para máquinas antigas à venda na Tindie (Mac SE, Apple IIgs, SGI Fuel) | FATO: resultados de busca na Tindie (ex.: [SGI Fuel](https://www.tindie.com/products/kubatyszko/sgi-fuel-atx-power-supply-adapter-board-two-piece)) |
| Quantos 815mfp/4200/Tx ainda funcionam no mundo | NÃO VERIFICADO (tema 66). Não invento número |

DEDUÇÃO: a procura existe porque há conserto e revenda dessa fonte. Mas o público é de dezenas a poucas centenas de máquinas, não de milhares. Isso favorece "arquivos abertos + quem quiser encomenda", e não lote próprio.

### B. Requisitos da placa (o que ela precisa fazer)

Requisitos novos em relação à "solução barata". O resto (faixas, proteções) já está em `design/psu-v2/01` e `12-decisoes.md`.

| # | Requisito | Por quê | Rótulo |
|---|---|---|---|
| R1 | **Saídas = JST B5P-VH + B8P-VH, com a mesma ordem física da PPQ** (3,3 ×3, GND ×5, 5,3 ×3, 12, 24) | O chicote original de todos esses scanners encaixa sem mudança. O usuário não precisa saber a pinagem do J18, que não está publicada em lugar nenhum | Ordem física: FATO nos dois desenhos (relatório 12 §A). Na placa real: NÃO VERIFICADO |
| R2 | Contorno de 177,8 × 107,95 mm e furos em 165,1 × 95,25 mm, iguais aos da PPQ | Parafusa no lugar da fonte original | FATO como decisão do projeto (`12-decisoes.md` item 9). Que as medidas batam com a PPQ: medir |
| R3 | Entrada pelo conector ATX de 24 pinos (12 V, terra, PS_ON, PWR_OK). A ATX fica **fora** do scanner | A rede elétrica fica na ATX certificada. A placa só trabalha em baixa tensão | DEDUÇÃO (mesma lógica do psu-v2, R-SAFE) |
| R4 | 5,3 V e 3,3 V com conversores redutores ajustáveis, de faixa estreita (5,10–5,35 / 3,15–3,39 V), e entrada para sensor remoto | Faixas do manual. A queda no cabo tira o trilho da janela | FATO para as faixas (`12-decisoes.md` itens 2 e 5) |
| R5 | **12 V regulado, não direto da ATX** | O 12 V da ATX pode ficar entre 11,4 e 12,6 V. O scanner pede 12,0–13,0 V (ou ±0,5 V pela Fig. 3-1). Um conversor de subir/descer tensão (buck-boost) de 2–3 A resolve | Faixas: FATO (`01` R-V-03). Solução: DEDUÇÃO |
| R6 | 24 V por conversor elevador (boost) de 0,3 A contínuos e ~1 A de pico | Só o motor de passo usa | FATO para a carga (`01` §2, R-I-04) |
| R7 | Subida monotônica de 2–20 ms. 5,3 V e 12 V nunca abaixo do 3,3 V. 24 V por último. Descarga ativa ao desligar | Igual à ATX, com a qual o scanner liga sempre | FATO para o ATX (relatório 24 §B1). Requisito: DEDUÇÃO |
| R8 | Sobretensão com crowbar + fusível no 3,3 V e no 5,3 V. TVS e fusível em todos os trilhos | Um conversor em curto põe 12 V na placa principal, que não tem reposição | DEDUÇÃO (`01` R-PROT-03; `solucao-barata-fonte.md`) |
| R9 | Espaço (footprint) para uma **chave de partida atrasada** (load switch ou relé), não montada por padrão | Teste T8 do relatório 24 / tema 43. Se o atraso resolver, já vem na placa | IDEIA |
| R10 | Um LED por trilho, ponto de teste com GND ao lado, barra para o monitor ESP32 (sem pino de alimentação) | Lição dos projetos do Hackaday (`13-licoes`) | FATO como lição |
| R11 | Variante "Hawk" por troca de componentes (BOM): 3,3 V não montado, 12 V em ~12,5 V | O Hawk G36 usa outra fonte, sem 3,3 V (relatório 16) | DEDUÇÃO. Conector do Hawk: NÃO VERIFICADO |
| R12 | Etiqueta na placa: "Nunca ligar o P4/EPS da ATX nas placas do scanner" | O J2 da IMDB e o J18 aceitam fisicamente esses plugues de 12 V | FATO/DEDUÇÃO forte (relatório 12 §F) |

Conflito a resolver: o `12-decisoes.md` (item 13) escolheu Mini-Fit na saída e um chicote novo. **Para a comunidade, a saída VH compatível é melhor.** DEDUÇÃO: deixar os dois footprints na placa (VH montado; Mini-Fit opcional para quem refizer o chicote).

### C. Três níveis de produto

| Nível | O que é | Custo para a CAMP | Quem monta | Rótulo |
|---|---|---|---|---|
| 0 · Receita | Guia ilustrado da "solução barata" (ATX + módulos + fusíveis + TVS) com fotos e medições, em português e inglês | R$ 0 a mais (o material já existe, ~R$ 120) | Qualquer pessoa com ferro de solda | FATO para o custo: `solucao-barata-fonte.md` |
| 1 · Placa portadora | PCB de 2 camadas, cobre de 2 oz, só peças grandes (PTH): ATX 24 pinos de entrada, VH de saída, porta-fusíveis, TVS, SCR de crowbar, LEDs, bornes para os fios dos módulos prontos (buck de 20 A, boost 12→24 V) | ESTIMATIVA: placa nua barata (dezenas de US$ por 5–10 unidades). Com frete e ~60 % de imposto mais ICMS, vira algumas centenas de reais. Confirmar cotação | Usuário. Sem SMD fino | Regra de imposto: FATO (`08` §2.4; `10` §2.1) |
| 2 · PCBA completa | Placa montada na PCBWay com conversores próprios (sem módulos), sequenciamento, sobretensão e sensor remoto. Na prática, uma "psu-v2 com entrada de 12 V" | Referência: a psu-v2 sai por ~US$ 1.204 entregue para 5 placas (~R$ 6.850), mais uma provável revisão 2 | PCBWay | FATO como estimativa do repositório (`08` §2.5; `10` §2.1 G) |

DEDUÇÃO: o nível 1 é o ponto ideal para a comunidade. Ele padroniza a parte perigosa (proteção, conectores, furação) e deixa a parte que muda (módulos) com peças fáceis de achar em qualquer país. O nível 2 só se paga se aparecerem pelo menos uns 10 interessados. Ele repete o trabalho da psu-v2, hoje pausada.

Atenção ao nível 1: a capacidade real dos módulos baratos fica abaixo da anunciada, e o ripple deles é maior (FATO como risco: `solucao-barata-fonte.md`). Por isso a placa precisa de proteção própria e não pode confiar no módulo.

### D. Publicação e distribuição

| Canal | O que oferece | Rótulo e fonte |
|---|---|---|
| GitHub (o repositório já existe) | Arquivos KiCad, Gerber, lista de peças, guia de montagem. Licença de hardware ainda não definida: o repositório tem MIT (código) e CC BY 4.0 (documentos) | FATO: `LICENSE-CODE`, `LICENSE-DOCS` |
| Licença de hardware | Sugestão: CERN-OHL (versão permissiva "P" ou recíproca "S") para os arquivos da placa | DEDUÇÃO. Texto da licença não lido nesta sessão |
| Certificação OSHWA | Registro grátis, um por projeto e por versão. Aceita peças não abertas, desde que não exijam acordo de sigilo (NDA). Pode ser provisória, antes do lançamento | FATO: [OSHWA FAQ](https://certification.oshwa.org/basics/faq.html) |
| Hackaday.io | O rascunho da página já existe e já pede ajuda a donos de 4200/cc800ps/Tx | FATO: `research/projetos-abertos/hackaday-pagina-rascunho.md` |
| **PCBWay Projetos Compartilhados** | Qualquer pessoa encomenda a placa direto da página do projeto. O autor recebe **10 % do valor da PCB e 10 % da montagem (SMT)**, pagos quando o cliente confirma o recebimento | FATO: [PCBWay, Details of Shared Project Earnings](https://www.pcbway.com/blog/help_center/Details_of_Shared_Project_Earnings_4f78854f.html). Forma de saque: não informada na página |
| Tindie | Loja de quem fabrica e despacha. Exemplo: ATX4VC a US$ 39,99 + frete | FATO para o exemplo (seção A). Taxas da Tindie e se aceita vendedor no Brasil: NÃO VERIFICADO (a página de ajuda pede login) |

DEDUÇÃO sobre vender: para a CAMP, vender pela Tindie significa estoque, nota fiscal de exportação, Correios para o mundo, devoluções e responsabilidade por um produto ligado a máquinas caras. A PCBWay Compartilhada tira tudo isso: o comprador encomenda e recebe direto da China, e a CAMP recebe uma pequena comissão. Se um revendedor de fora quiser vender montado, a licença aberta permite.

### E. Riscos

- **Responsabilidade:** um erro de pinagem queima uma placa principal que não tem reposição. A placa precisa de aviso claro, roteiro de teste com carga falsa e checagem com multímetro antes do primeiro uso (DEDUÇÃO; lição do Roland MKS-80 em `research/projetos-abertos/hackaday.md`).
- **Revisão de esquema:** as revisões 09, 10 e 11 acharam pinos trocados (MOSFET, BAT54) que o ERC não pega (FATO). O nível 1, só com peças PTH, reduz muito esse risco (DEDUÇÃO).
- **Solução que talvez não resolva:** se a ATX falhar em alguma das 20 partidas (E1), o defeito está na placa principal ou no J18, e nenhuma fonte resolve (FATO como lógica do `10` §1.3). Aí o produto perde o motivo de existir.
- **Variedade de unidades:** a placa de lâmpada LME ou LMF muda o caminho do 3,3 V (FATO, `01` C-5). A placa precisa servir aos dois casos sem mudança. Com saída VH igual à da PPQ, serve, porque não mexe no chicote (DEDUÇÃO).

---

## O que isso muda para a CAMP (ações concretas)

1. **Não desenhar nada antes de:** E0 (corrente de cada trilho), E1 (20 partidas a frio com a ATX) e foto/medição da **ordem física dos pinos do CN2/CN3** da nossa PPQ. Isso cabe na bancada de segunda.
2. **Ver se a 4200/cc800ps usa a mesma PPQ:** perguntar no Hackaday/Copytechnet (só o Rafael, quando quiser). Uma foto da etiqueta da fonte de outro dono confirma o público. Também medir a furação da nossa PPQ com paquímetro (5 min).
3. **Nível 0 já:** quando a solução barata passar nas 30 partidas, publicar o guia ilustrado no repositório e na página do Hackaday. Custo zero.
4. **Nível 1 em seguida:** placa portadora de 2 camadas, só PTH, saída VH igual à da PPQ, mesma furação, ATX 24 pinos na entrada, crowbar + fusíveis + TVS, LEDs, footprint da partida atrasada. Desenhar em KiCad (grátis, relatório 25). Pedir 5 placas nuas à PCBWay e testar com carga falsa antes do scanner.
5. **Publicar** como Projeto Compartilhado na PCBWay, registrar na OSHWA (grátis) e escolher a licença CERN-OHL para os arquivos de hardware.
6. **Nível 2 (PCBA)** só se aparecerem pedidos. Reaproveitar os blocos revisados da psu-v2.
7. **Não vender pela Tindie** a partir da CAMP. Se alguém de fora pedir placa montada, indicar a PCBWay ou um revendedor que use a licença aberta.

Primeiro teste barato da ideia toda (IDEIA): ligar a solução barata ao scanner **pelos plugues VH originais**, com terminais SVH crimpados de verdade, e não por pinos de jumper (relatório 12 §B). Se passar nas 30 partidas, a interface "saída VH = PPQ" está provada na prática.

## Fontes

- Wide Image Solutions, fonte HP Q1278-60072: https://wideimagesolutions.com/products/power-supply-for-the-hp-designjet-815mfp-5500mfp-4200-cc800-series-q1278-60072-new
- PCBWay, ganhos de Projetos Compartilhados: https://www.pcbway.com/blog/help_center/Details_of_Shared_Project_Earnings_4f78854f.html
- OSHWA, perguntas frequentes da certificação: https://certification.oshwa.org/basics/faq.html
- ATX4VC (dekuNukem): https://www.tindie.com/products/dekunukem/atx4vc-atx-power-on-retro-computers/ e https://github.com/dekuNukem/ATX4VC
- Tindie, adaptador SGI Fuel: https://www.tindie.com/products/kubatyszko/sgi-fuel-atx-power-supply-adapter-board-two-piece
- Repositório: `docs/pt-BR/solucao-barata-fonte.md`; `design/psu-v2/01-requirements.md`, `07`, `08-pcbway-layout-cost.md`, `10-alternatives-and-critical-review.md`, `12-decisoes.md`, `13-licoes-hackaday-e-conectores.md`; `research/psu/04-contex-scanner-psu-reports.md`, `12-schematic-hunt-and-siblings.md`; `research/projetos-abertos/hackaday.md`, `hackaday-pagina-rascunho.md`; `LICENSE-CODE`, `LICENSE-DOCS`.
- Relatórios desta pasta: 08, 10, 11, 12, 16, 24, 25, 28.
