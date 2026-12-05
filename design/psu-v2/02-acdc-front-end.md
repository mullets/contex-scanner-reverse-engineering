# 02 - Estágio de entrada AC-DC para o substituto da PPQ-1003D (barramento intermediário + PCB própria de trilhos)

English version: [02-acdc-front-end.en.md](02-acdc-front-end.en.md)

## Resumo (pt-BR)

- **Barramento intermediário: 24 V.** Os 24 V do scanner saem direto do barramento (com fusível e filtro LC); os 12 V / 3,3 V / 5,3 V saem de conversores buck na placa própria. A corrente no barramento cai pela metade (cerca de 5 A no teto de 117 W, contra cerca de 10 A em 12 V) e não é preciso boost. A perda de eficiência dos bucks 24 V -> 3,3 V é de poucos pontos e, com a carga real provavelmente bem abaixo de 117 W, custa poucos watts.
- **Principal: Mean Well HRP-150-24** - 156 W, PFC ativo, 85-264 Vca sem chave, hold-up de 16 ms, sem carga mínima, limitação de corrente constante, 159 x 97 x 38 mm (cabe dentro do envelope da PPQ, 177,8 x 108 x 40 mm), garantia de 5 anos. **R$ 539,78, 6 unidades em pronta entrega** na Mean Well Brasil (05/12/2026).
- **Alternativa: Mean Well UHP-200-24** - 201,6 W, 94 %, PFC, sem ventilador, 194 x 55 x 26 mm; precisa ser parafusada numa chapa metálica grande para entregar a potência nominal. R$ 474,97 (45 dias úteis) na Mean Well Brasil ou R$ 731,09 (chegada por volta de 23/12) na fontesmeanwell.
- Opções em estoque se o espaço for maior: RSP-200-24 (R$ 467,76, 4 un., mas hold-up de só 8 ms e 215 x 115 mm). Opção econômica: LRS-150F-24 (R$ 241,02, sem PFC). **Evitar a LRS-150-24 comum**: tem chave 115/230 V, com risco de queimar se ligada em 220 V na posição 115.
- Antes de comprar, medir o compartimento (comprimento, largura, altura livre, furos, distância até a entrada IEC) e a corrente real nos quatro trilhos.
- Instalação: fusível de ação retardada na entrada (ex.: T4A 250 V para 127 V), terra (FG) ligado ao chassi com terminal olhal, saída -V ligada ao chassi em um ponto só; corrente de fuga da fonte < 1 mA (HRP/RSP-200) e < 0,75 mA (UHP/LRS).

| Modelo | Potência (convecção) | PFC | Hold-up (plena carga) | Dimensões (mm) | Preço visto em 05/12/2026 | Estoque |
|---|---|---|---|---|---|---|
| **HRP-150-24** (principal) | 156 W | sim | 16 ms | 159 x 97 x 38 | R$ 539,78 | 6 un. |
| **UHP-200-24** (alternativa) | 201,6 W (com chapa) | sim | 10 ms | 194 x 55 x 26 | R$ 474,97 / R$ 731,09 | 45 d.u. / ~23/12 |
| RSP-200-24 | 201,6 W | sim | 8 ms | 215 x 115 x 30 | R$ 467,76 | 4 un. |
| RSP-150-24 | 151,2 W | sim | 16 ms | 199 x 99 x 30 | R$ 444,83 | 4 un. |
| LRS-150F-24 | 156 W | não | 12 ms @115 V | 159 x 97 x 30 | R$ 241,02 | 20 d.u. |
| LRS-150-24 | 156 W | não (chave 115/230) | 35 ms @115 V | 159 x 97 x 30 | R$ 219,27 | 46 un. |

---

Data da pesquisa: 5 dez. 2026. Rótulos: **VERIFICADO** = lido na página ou no PDF indicado; **NÃO VERIFICADO** = só trecho de resultado de busca, ou conhecimento geral de engenharia não conferido aqui com uma fonte; **ANÁLISE** = meu raciocínio. Os preços são preços de tabela vistos naquele dia, sem frete. 21 buscas na web mais cerca de 20 leituras de páginas/PDFs.

Contexto de entrada (de `research/psu/09-replacement-options-brazil.md`): trilhos da PPQ-1003D 3,3 V 10 A, 5 V 10 A (ajustado para 5,3 V), 12 V 2 A, 24 V 0,3 A, 114,2 W nominais, quadro aberto de 177,8 x 107,95 x 40 mm, conectores JST VH.

## 1. Barramento intermediário de 12 V ou de 24 V

**Decisão: 24 V.** Todos os pontos são ANÁLISE, salvo quando uma fonte é indicada.

| Fator | Barramento de 24 V | Barramento de 12 V |
|---|---|---|
| Trilho de 24 V do scanner (0,3 A) | Direto do barramento, por fusível + filtro LC. As unidades Mean Well de 24 V mantêm +/-1 % a +/-1,5 % (VERIFICADO, datasheets na seção 2), mais apertado que os +/-6 % da PPQ. | Precisa de um conversor boost. Um boost simples tem caminho DC entrada -> indutor -> diodo -> saída, então não consegue limitar um curto na saída; precisa de fusível ou de chave de carga. |
| Trilho de 12 V do scanner (2 A) | Buck 24 -> 12 V, ciclo de trabalho de cerca de 50 %, fácil, tipicamente 93-96 % de eficiência. | Direto do barramento. O barramento passa então a carregar toda a corrente de entrada dos bucks de alta corrente mais a carga de 12 V. |
| 3,3 V / 5,3 V até 10 A cada | Buck com ciclo de trabalho de 14-22 %. As perdas de chaveamento são maiores que com entrada de 12 V; esperar eficiência cerca de 2-4 pontos menor na mesma frequência. | Buck com ciclo de trabalho de 28-44 %, o caso "clássico" de ponto de carga, com muitos componentes. |
| Corrente no barramento no teto de 117 W (conversores com cerca de 90 %) | cerca de 5,4 A | cerca de 10,8 A |
| Disponibilidade de componentes | Muitos bucks síncronos e controladores com entrada de 36-65 V. Exemplo: TI LM706x0, entrada de 65 V, 10 A / 6 A, saída fixa de 3,3/5/12 V ou ajustável (NÃO VERIFICADO, trecho de busca de https://www.ti.com/lit/ds/symlink/lm70660.pdf). Controladores com FETs externos (qualquer componente de 40-60 V) cobrem 10 A com folga. | A maior variedade, incluindo muitos componentes integrados de 10 A com entrada de 17-20 V que **não** funcionam a partir de 24 V. |
| Fiação / conectores | Metade da corrente: com 2 pinos por polaridade, é fácil ficar dentro do limite do JST VH no estilo da PPQ (cerca de 7-10 A de especificação por família de pino). | 11 A exige 2-3 pinos por polaridade ou um borne de parafuso. |
| Falha: chave do lado alto em curto no buck de 3,3 V | 24 V na lógica de 3,3 V: destrutivo. | 12 V na lógica de 3,3 V: também destrutivo. |

Raciocínio:

- As perdas que importam são definidas pela carga real, provavelmente bem abaixo de 117 W. Com, digamos, 40 W de carga em 3,3/5,3 V, uma diferença de 3 pontos de eficiência dá cerca de 1,5 W. Isso é menos que a perda do próprio estágio boost que foi evitado, e não é um problema térmico.
- Um projeto só com bucks (24 -> 12, 24 -> 5,3, 24 -> 3,3) tem um único tipo de conversor, saídas com limitação de curto-circuito em todos os trilhos (bucks em modo corrente com hiccup) e um ponto de fusível por trilho. Um barramento de 12 V precisaria de um boost (o estágio mais fraco diante de falhas) e colocaria a tolerância e o ruído de 12 V da própria fonte do barramento direto no trilho de 12 V.
- O risco de "chave em curto" existe para **qualquer** tensão de barramento, então a PCB própria precisa de proteção de sobretensão por trilho de qualquer forma (crowbar com SCR ou TVS + fusível, ou um fusível eletrônico/corte por OV em cada trilho). Isso é um requisito do projeto da PCB, não um motivo para escolher 12 V.
- Cargas de motor ou de lâmpada no trilho de 24 V do scanner (se houver) puxam seus picos direto da fonte do barramento de 24 V, que tem folga de sobrecarga de 105-140 % (VERIFICADO, datasheets da seção 2), e não de um boost pequeno.
- Desvantagem a administrar: o trilho de 24 V do scanner compartilha o barramento com o ripple de entrada dos bucks. Colocar um LC pequeno (ou ferrite + capacitor de volume) e um fusível (cerca de 1 A) entre o barramento e o pino de 24 V do scanner.

## 2. Lista curta (vendidas no Brasil, vistas em 5 dez. 2026)

Vendedores: **Mean Well Brasil / LRI** (meanwellbrasil.com.br, distribuidor oficial, 3 % de desconto no PIX, frete grátis acima de R$ 500) e **fontesmeanwell.com.br** (MCEIG). Textos de estoque e preços VERIFICADOS nas páginas de produto listadas. A faixa de corrente de saída de todas as unidades abaixo começa em 0 A, então **não há carga mínima** (VERIFICADO em cada datasheet/tabela de produto, exceto a UHP-200, cujo datasheet não tem linha de faixa de corrente; a página do produto também não mostra nenhuma - tratar "sem carga mínima" como NÃO VERIFICADO para a UHP-200, embora as unidades Mean Well de saída única normalmente não tenham).

### 2.1 Mean Well HRP-150-24 (principal recomendada)

Datasheet: https://www.meanwell.com/Upload/PDF/HRP-150/HRP-150-SPEC.PDF (VERIFICADO). Loja: https://www.meanwellbrasil.com.br/fontes-acdc/fonte-acdc-saida-unica-24v-6-5a-156w (VERIFICADO: R$ 539,78, PIX R$ 523,59, "Pronta entrega: 6 unidades").

- 24 V 6,5 A, 156 W, faixa de 0-6,5 A, ajuste de 21,6-28,8 V, ripple de 150 mVp-p, tolerância de +/-1,5 %.
- 85-264 Vca em faixa completa (sem chave), PFC ativo (PF > 0,99 em 115 Vca), eficiência de 88 %.
- Hold-up de 16 ms em 115 e 230 Vca; tempo de estabelecimento de 3000 ms, subida de 50 ms.
- Corrente de inrush de 35 A em 115 Vca / 70 A em 230 Vca (partida a frio); fuga < 1 mA em 240 Vca.
- Sobrecarga 105-135 %, **limitação de corrente constante** (não hiccup); OVP 30-34,8 V com travamento; OTP com recuperação automática.
- Convecção em ar livre, sem ventilador. Redução de potência: 100 % até 40 C, 75 % a 50 C, 50 % a 60 C; 75 % com entrada de 85 Vca, 100 % a partir de 100 Vca.
- Segurança UL62368-1, TUV EN62368-1, AS/NZS62368.1. EMC EN55032 classe B, imunidade para indústria pesada.
- 159 x 97 x 38 mm, 0,61 kg, 6 x M3 (dos dois lados), régua de bornes de parafuso (L, N, FG, 2x -V, 2x +V), conector de sensoriamento remoto (HRS DF11).
- Garantia de 5 anos.
- ANÁLISE: a limitação de corrente constante se comporta melhor que o hiccup quando vários conversores buck com capacitores de entrada grandes partem juntos; o sensoriamento remoto permite regular o barramento na entrada da PCB.

### 2.2 Mean Well UHP-200-24 (alternativa recomendada)

Datasheet: https://meanwell.lri.com.br/docs/datasheets/uhp/uhp-200-spec.pdf (VERIFICADO, arquivo datado de 2025-08-01). Lojas: https://www.meanwellbrasil.com.br/fontes-acdc/fonte-slim-com-caixa-fechada-chaveada-24v-8-4a-201w-com-pfc (VERIFICADO: R$ 474,97, PIX R$ 460,72, "Sob encomenda: 45 dias úteis"); https://www.fontesmeanwell.com.br/fontes-fechadas-colmeia/uhp/uhp-200/uhp-200-24-fonte-chaveada-fechada-202w-90-264vca127-370vcc-saida-24v-8-4a-mean-well (VERIFICADO: R$ 731,09, chegada por volta de 23/12).

- 24 V 8,4 A, 201,6 W, ajuste de 22,8-25,2 V, ripple de 240 mVp-p, tolerância de +/-1 %.
- 90-264 Vca, PFC, eficiência de 94 %.
- Hold-up de 10 ms; tempo de estabelecimento de 3000 ms em 115 Vca.
- Inrush de 40 A em 115 Vca / 80 A em 230 Vca em partida a frio (tolerância de 10 %); fuga < 0,75 mA.
- Sobrecarga 110-140 %, hiccup; OVP 26,4-31,2 V com travamento.
- Sem ventilador, 200 W por convecção; redução de potência: 100 % até 50 C, 80 % a 60 C, 62 % a 70 C; 74 % em 90 Vca, 100 % a partir de 110 Vca.
- **Condição de montagem**: a curva de redução de potência e a característica estática supõem a unidade parafusada no centro de uma chapa plana de alumínio de cerca de 300 x 300 mm (ou um painel de gabinete do mesmo tamanho). Sem a chapa, vale outra curva, mais baixa (VERIFICADO, página de instalação do datasheet).
- Segurança UL 62368-1, TUV EN62368-1, EN60335-1, EN61558; IEC 60950-1 via BIS.
- 194 x 55 x 26 mm, 0,468 kg, 4 furos M3 (diâmetro 3,3), bornes de parafuso DEGSON (CA) e bornes barreira Mean Well (CC); opcional UHP-200R com DC-OK.
- ANÁLISE: se o compartimento da fonte for uma parede de aço do chassi do scanner, essa parede faz o papel da chapa; mesmo assim, medir a temperatura da carcaça (ponto Tc marcado na carcaça) na pior carga.

### 2.3 Mean Well RSP-200-24 (em estoque, maior)

Datasheet: https://www.meanwell.com/Upload/PDF/RSP-200/RSP-200-SPEC.PDF (VERIFICADO). Lojas: https://www.meanwellbrasil.com.br/fontes-acdc/fonte-chaveada-acdc-com-caixa-fechada-saida-unica-e-funcao-pfc-24v-8-4a-201-6w (VERIFICADO: R$ 467,76, PIX R$ 453,73, "só restam 4 unidades"); fontesmeanwell R$ 655,80, sob encomenda, por volta de 23/12 (VERIFICADO, bloco de produtos relacionados na página da UHP acima).

- 24 V 8,4 A, 201,6 W, faixa de 0-8,4 A, ajuste de 20-26,4 V, ripple de 150 mVp-p.
- 88-264 Vca, PFC, eficiência de 89,5 %.
- **Hold-up de só 8 ms**; tempo de estabelecimento de 3000 ms em 115 Vca.
- Inrush de 20 A em 115 Vca / 40 A em 230 Vca; fuga < 1 mA.
- Convecção em ar livre; 100 % até 45 C, 95 % a 50 C, 70 % a 60 C; 75 % em 88 Vca, 100 % a partir de 100 Vca.
- Segurança UL62368-1, TUV EN62368-1, IEC 60950-1 (BIS).
- 215 x 115 x 30 mm, 0,72 kg, 4 x M4 dos dois lados, régua de bornes de 9 posições.

### 2.4 Mean Well RSP-150-24

Loja com tabela de especificações completa: https://www.meanwellbrasil.com.br/fontes-acdc/fonte-chaveada-acdc-com-caixa-fechada-e-funcao-pfc-24v-6-3a-151-2w (VERIFICADO: R$ 444,83, PIX R$ 431,49, "só restam 4 unidades").

- 24 V 6,3 A, 151,2 W, ajuste de 22,8-26,4 V, 85-264 Vca, PFC, 89 %.
- Hold-up de 16 ms; tempo de estabelecimento de 600 ms.
- Inrush de 45 A em 230 Vca; **fuga < 2 mA** (a maior da lista).
- Sobrecarga com corrente constante; ON/OFF remoto (CN1).
- 199 x 99 x 30 mm. Curva de redução de potência não lida (NÃO VERIFICADO).

### 2.5 Mean Well LRS-150F-24 e LRS-150-24 (econômicas, sem PFC)

- LRS-150F-24: https://www.meanwellbrasil.com.br/fontes-acdc/driver-de-led-de-tensao-constante-156w-24v-60-5a-perfil-1u (VERIFICADO: R$ 241,02, PIX R$ 233,79, 20 dias úteis). 85-264 Vca em faixa completa, sem PFC, 89 %, hold-up de 16 ms em 230 / 12 ms em 115 Vca, inrush de 60 A em 230 Vca, fuga < 0,75 mA, sobrecarga em hiccup, 159 x 97 x 30 mm.
- LRS-150-24: https://www.meanwellbrasil.com.br/fontes-acdc/fonte-com-caixa-fechada-154w-24v-60-5a-perfil-1u (VERIFICADO: R$ 219,27, PIX R$ 212,69, 46 unidades prontas). Datasheet https://meanwell.lri.com.br/docs/datasheets/lrs/lrs-150-spec.pdf (VERIFICADO): entrada de **85-132 / 170-264 Vca selecionada por chave**, hold-up de 35 ms em 115 Vca, fuga < 0,75 mA, 100 % até 50 C, 75 % a 60 C, 159 x 97 x 30 mm.
- ANÁLISE: a chave seletora é um risco real num prédio que tem tomadas de 127 V e de 220 V; uma unidade deixada em "115" e ligada em 220 V é destruída. Preferir a LRS-150F se for desejada uma unidade econômica.

### 2.6 Vistas, mas fora da lista curta

| Unidade | Por que não | Fonte |
|---|---|---|
| EPP-200-24 (quadro aberto, PFC, 94 %, 101,6 x 50,8 x 29 mm, JST VH, fusíveis internos T4A) | "Indisponível" na LRI; só 141,6 W por convecção, 201,6 W exige 10 CFM; hold-up de 12 ms | https://www.meanwellbrasil.com.br/fontes-acdc/fonte-chaveada-acdc-24v-8-4a-202w e https://meanwell.lri.com.br/docs/datasheets/epp/epp-200-spec-spec.pdf (VERIFICADO) |
| EPP-150-24 (quadro aberto) | "Indisponível"; 100,8 W por convecção, 150 W exige 20 CFM; fuga < 2 mA | https://www.meanwellbrasil.com.br/fontes-acdc/driver-de-led-de-tensao-constante-24v-6-25a-150w-com-funcao-pfc-de-saida-unica-de-chassi-aberto (VERIFICADO) |
| HRP-200-24 | R$ 695,63 na LRI (texto de estoque não lido); R$ 1.049,28 na fontesmeanwell | Página de busca da LRI https://www.meanwellbrasil.com.br/loja/busca.php?loja=1288259&palavra_busca=HRP-200-24 (preço VERIFICADO) |
| HRPG-200-24 (com 5 VSB) | R$ 734,95 na LRI; preço | mesma família de busca da LRI (VERIFICADO) |
| MSP-200 / MPS-200-24 (médicas) | R$ 839,66 (MSP-200-12) / R$ 758,95; nenhum benefício aqui | https://www.meanwellbrasil.com.br/loja/busca.php?loja=1288259&palavra_busca=200-12 (VERIFICADO) |
| Delta PMT-24V150W2CA | R$ 631,99 na Auriomtec, 0 em estoque local, prazo de 15 dias; sem PFC, 85,8 % | https://auriomtec.com.br/produtos/86389 (VERIFICADO) |
| TDK-Lambda (LS150/LS200, CUS200M), Phoenix, Siemens SITOP | Nenhuma página de varejo brasileira com preço apareceu para tipos de chassi de 150-200 W; as unidades Phoenix/SITOP de trilho DIN encontradas são de 480-960 W | só buscas (NÃO VERIFICADO) |

As versões de 12 V têm o mesmo preço: a RSP-200-12 custa R$ 467,76 na LRI, 45 dias úteis (VERIFICADO, https://www.meanwellbrasil.com.br/fontes-acdc/fonte-de-saida-unica-de-200w-com-funcao-pfc). O preço não decide a tensão do barramento.

## 3. Encaixe no compartimento

Envelope de referência: quadro aberto da PPQ-1003D, 177,8 x 107,95 x 40 mm (VERIFICADO, arquivo 09).

| Unidade | C x L x A (mm) | Cabe no envelope da PPQ? | Fixação |
|---|---|---|---|
| HRP-150-24 | 159 x 97 x 38 | sim (sobram 18,8 mm de comprimento, 11 mm de largura, 2 mm de altura) | 6 x M3, dos dois lados |
| LRS-150(F)-24 | 159 x 97 x 30 | sim | furos de parafuso na lateral/no fundo (detalhe não lido) |
| UHP-200-24 | 194 x 55 x 26 | não: 16 mm mais comprida, mas com metade da largura | 4 x M3 na base, precisa de contato com chapa |
| RSP-150-24 | 199 x 99 x 30 | não: 21 mm mais comprida | não lido |
| RSP-200-24 | 215 x 115 x 30 | não: 37 mm mais comprida, 7 mm mais larga | 4 x M4 dos dois lados |
| EPP-200-24 | 101,6 x 50,8 x 29 | sim, com espaço para a PCB de trilhos ao lado | 4 furos de 3,3 mm nos cantos da PCB |

ANÁLISE: a PCB própria de trilhos também precisa de espaço (estimativa de 100 x 80 mm para quatro bucks com conectores). A HRP-150 na área ocupada pela PPQ deixa pouco espaço, então a PCB provavelmente vai precisar de outro lugar, ou de um suporte empilhado.

**O que o dono deve medir (com fotos e régua):**
1. Comprimento, largura e altura úteis do compartimento, incluindo a folga até a tampa e até qualquer cabo que passe por ele.
2. Posições dos furos dos espaçadores de fixação da PPQ (centro a centro) e se ficam numa superfície de aço ou de plástico.
3. Se o fundo do compartimento é metal nu (para a exigência de chapa da UHP e para o aterramento).
4. Distância e trajeto da entrada IEC / chave geral até o compartimento, e onde o fio de terra atual está parafusado.
5. Um lugar para a PCB de trilhos (cerca de 100 x 80 x 25 mm) a até 20-30 cm dos conectores de alimentação do scanner.
6. Fluxo de ar: se há ventilador perto do compartimento, e para que lado ele sopra; a temperatura ambiente dentro do scanner fechado depois de uma hora digitalizando (um termopar colado com fita na região da PPQ).
7. Corrente real em cada trilho (alicate amperímetro ou shunt) em standby, em repouso e durante a digitalização; isso decide entre 150 W e 200 W.

## 4. Instalação: inrush, fuga, aterramento, fusível, entrada IEC

- **A rede em São Paulo** costuma ser de 127 V (arquivo 09). Todas as unidades acima são especificadas em 115 Vca, com potência total a partir de 100-110 Vca (VERIFICADO, tabelas de redução por tensão de entrada), então 127 V serve; usar os valores de inrush em 115 Vca: 20 A (RSP-200), 35 A (HRP-150), 40 A (UHP-200). Os valores em 230 Vca (40-80 A) valem em circuitos de 220 V.
- **Fusível**: a Mean Well observa que a fonte é um componente a ser instalado num equipamento final (VERIFICADO, nota 5 dos datasheets da RSP-200/HRP-150), então o fusível da entrada do próprio scanner continua sendo o fusível do equipamento. A corrente de entrada típica em 115 Vca com plena carga é de 1,7-2,5 A (VERIFICADO). ANÁLISE: um fusível de 5 x 20 mm **de ação retardada (T)**, T3.15A ou T4A 250 V, na gaveta de fusível da entrada IEC, serve para uma unidade de 150-200 W em 127 V; conferir o I2t de fusão do fusível escolhido contra o pulso de inrush (cerca de 35-40 A por alguns ms), já que guias de seleção de fusíveis recomendam comparar o I2t nominal de fusão com o inrush (trecho NÃO VERIFICADO, https://nationalfuse.com/wp-content/uploads/2023/03/Fuseology-Design-Guide.pdf; e fusíveis de ação retardada são adequados ao inrush de fontes, trecho NÃO VERIFICADO, https://my.avnet.com/abacus/resources/article/five-criteria-for-fuse-selection/). Não usar fusível rápido (F). Ler a especificação já impressa na entrada do scanner antes de trocar qualquer coisa.
- **Entrada IEC**: manter a entrada C14 existente do scanner (com gaveta de fusível e filtro, se houver). Ligar L e N com fio para rede de 0,75-1,0 mm2, terminais olhal ou forquilha crimpados na régua de bornes da fonte, e isolar com espaguete os terminais da entrada. Manter a fiação de rede longe do chicote de baixa tensão.
- **Aterramento**: ligar o borne FG da fonte ao ponto de terra de proteção do chassi com fio verde/amarelo, terminal olhal e arruela dentada, o mais curto possível; o fio de terra da rede do scanner deve continuar ligado ao mesmo prisioneiro. ANÁLISE: a carcaça da fonte não é um terra confiável só pelos parafusos de fixação.
- **Terra da saída**: as saídas Mean Well são flutuantes, com isolação O/P-FG de 0,5 kVca (RSP, HRP, EPP) ou 1,25 kVca (UHP, LRS) (VERIFICADO). ANÁLISE: ligar -V ao chassi em **um** ponto (de preferência onde o COM original da PPQ encontrava o chassi, se encontrava) para que a referência da lógica do scanner seja a mesma de antes; não criar uma segunda ligação na PCB.
- **Corrente de fuga (de toque)**: < 0,75 mA (UHP, LRS), < 1 mA (HRP, RSP-200), < 2 mA (RSP-150, EPP-150) em 240 Vca (VERIFICADO). ANÁLISE: em 127 V esses valores caem mais ou menos pela metade. A fuga de qualquer filtro de linha do scanner soma-se a isso; o terra de proteção deve estar íntegro antes de ligar. Para equipamento classe I conectável por plugue, a IEC 62368-1 permite corrente no condutor de proteção de até 3,5 mA sem marcação especial (NÃO VERIFICADO, conhecimento geral).
- **Hold-up**: os valores do datasheet são em plena carga. ANÁLISE: com carga real mais leve, o capacitor de volume dura mais, então até os 8 ms da RSP-200 se estenderiam; os 16 ms da HRP-150 em plena carga são a escolha confortável para quedas breves da rede.
- **Atraso de partida**: HRP-150, UHP-200 e RSP-200 informam 3000 ms de tempo de estabelecimento em 115 Vca (VERIFICADO). A PCB própria parte depois que o barramento sobe, então o scanner vê os trilhos cerca de 3 s depois da chave, contra cerca de 1-2 s com a PPQ (NÃO VERIFICADO para a PPQ). Conferir se o firmware do scanner não dá timeout.
- **Proteções a coordenar**: a OVP do barramento tem travamento em todas as unidades (VERIFICADO); a PCB de trilhos precisa de fusíveis e OVP por trilho (seção 1).

## 5. Recomendação

- **Principal: Mean Well HRP-150-24.** Em estoque no Brasil hoje por R$ 539,78. PFC ativo, entrada em faixa completa sem chave, hold-up de 16 ms, sem carga mínima, sobrecarga com corrente constante, sensoriamento remoto, garantia de 5 anos, e a única unidade com PFC que cabe dentro da área ocupada pela própria PPQ. Limite: os 156 W caem para 75 % (117 W) com 50 C de ambiente, então ela só serve se a carga medida mais as perdas dos conversores ficar abaixo de cerca de 110 W na temperatura do compartimento. Isso é provável, dada a especificação de 114 W da PPQ.
- **Alternativa: Mean Well UHP-200-24.** Escolher se a medição mostrar mais de cerca de 100 W, ou um compartimento quente, e se o compartimento tiver 194 mm de comprimento e uma superfície metálica onde parafusar: 94 % de eficiência, 201,6 W sem ventilador, fuga < 0,75 mA. O prazo é de 45 dias úteis na LRI (R$ 474,97), ou por volta de 23/12 na fontesmeanwell (R$ 731,09).
- Reserva em estoque, se o espaço permitir: RSP-200-24 (R$ 467,76, 4 unidades), aceitando o hold-up de 8 ms.

## 6. Não confirmado

- Correntes reais dos trilhos e dimensões do compartimento (o dono deve medir, seção 3).
- Carga mínima da UHP-200 (sem linha de faixa de corrente no datasheet), curvas de redução de potência da RSP-150 e da LRS-150F, posições dos furos de fixação da LRS.
- Estoque da HRP-200-24 na LRI; qualquer unidade TDK-Lambda / XP / Cosel de 150-200 W com preço de varejo no Brasil.
- A especificação exata do fusível e o tipo de entrada instalados hoje no HP 815mfp / Contex GB67M.
- O exemplo do LM706x0 vem só de um trecho de busca; os componentes buck reais são escolhidos na etapa de projeto da PCB.
