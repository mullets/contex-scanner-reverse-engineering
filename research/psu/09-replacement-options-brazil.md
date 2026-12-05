# 09 - Opções de substituição e alternativas para a Mean Well PPQ-1003D (Brasil)

English version: [09-replacement-options-brazil.en.md](09-replacement-options-brazil.en.md)

## Resumo (pt-BR)

- Não existe hoje, na linha Mean Well, uma fonte "drop-in" com as mesmas quatro saídas da PPQ-1003D (3,3 V / 5 V / 12 V / 24 V); a PPQ-1003 não aparece nas listas oficiais de EOL/descontinuados, mas não achei nenhuma loja brasileira vendendo.
- Opção mais limpa com estoque no Brasil: **QP-150-3B** (5 V 10 A ajustável 4,75-5,5 V, 3,3 V 10 A ajustável, 12 V 5 A) **+ RS-15-24** para os 24 V: cerca de **R$ 1.016**. Atenção: exige carga mínima de 3 A em 5 V e 0,4 A em 12 V.
- Opção mais barata e mais flexível: **quatro fontes simples** (LRS-50-5 ou EPS-65-5, LRS-50-3.3, RS-25-12, RS-15-24): cerca de **R$ 496**, todas com ajuste e sem carga mínima; a ordem de subida das tensões deixa de ser garantida.
- Opção intermediária: **RT-125D** (5/24/12 V) **+ LRS-50-3.3**: cerca de **R$ 523**, mas os 24 V pedem 0,4 A de carga mínima.
- A fonte ATX nunca vai cumprir o manual sozinha: a norma ATX permite 4,75-5,25 V e 3,135-3,465 V, ou seja, 5,3 V está fora da faixa. Dá para melhorar (fio de sense de 3,3 V ligado no conector da placa, cabos curtos e grossos, conversor buck 12 V -> 5,3 V, boost 12 V -> 24 V), por menos de R$ 100, mas é solução de bancada.
- Quase tudo na Mean Well Brasil (LRI) está "sob encomenda" (20 a 45 dias úteis); em estoque em 05/12/2026: QP-150-3B (3 un.), RS-15-24 (77 un.), RT-125D (1 un.).
- Não confirmei: consumo real do scanner em cada trilho, preço/estoque da PPQ-1003D na Mouser Brasil, e se o CH4 da QP-150 aceita inversão de polaridade.

| Opção | Itens | Preço visto (05/12/2026) | Disponibilidade | 5 V chega a 5,3 V? | Principal risco |
|---|---|---|---|---|---|
| A. PPQ-1003D nova | 1 | não encontrado no Brasil | - | sim (4,75-5,5 V) | sem oferta local |
| B. QP-150-3B + RS-15-24 | 2 | R$ 922,91 + R$ 92,82 = R$ 1.015,73 | ambos em estoque | sim | carga mínima 3 A em 5 V; caixa maior |
| C. 4 fontes simples | 4 | R$ 495,60 | 3 itens sob encomenda | sim | sequência de partida; 4 x mais fiação |
| D. RT-125D + LRS-50-3.3 | 2 | R$ 379,11 + R$ 143,91 = R$ 523,02 | RT-125D 1 un.; LRS 20 dias úteis | sim | carga mínima 0,4 A em 24 V; chave 115/230 V |
| E. ATX + módulos | ATX existente + buck + boost | < R$ 100 em módulos | imediato | só com buck a partir do 12 V | ruído, sem proteção, fora de norma |

---

Data da pesquisa: 5 dez. 2026. Rótulos: **VERIFICADO** = lido numa página baixada; **NÃO VERIFICADO** = só o trecho do resultado de busca; **ANÁLISE** = raciocínio de engenharia meu, não um fato com fonte.
Foram feitas 24 buscas distintas na web (em inglês e em português). Os preços são preços de tabela vistos naquele dia, sem frete.

## 1. Referência: o que a PPQ-1003D realmente é

Fonte: datasheet Mean Well PPQ-1003 (título do arquivo PPQ-1003-20150717), https://onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf - VERIFICADO. O mesmo arquivo ainda é servido em https://www.meanwell.com/Upload/PDF/PPQ-1003/PPQ-1003-SPEC.PDF (VERIFICADO: HTTP 200, mesmo título).

| Canal | Nominal | Faixa de corrente (mín.-máx.) | Ajuste | Tolerância |
|---|---|---|---|---|
| CH1 3,3 V | 10 A | 0-15 A | 3,14-3,63 V | ±3 % |
| CH2 5 V | 10 A | **2**-15 A | 4,75-5,5 V | ±3 % |
| CH3 12 V | 2 A | **0,2**-3 A | nenhum | +7/-2 % (como impresso) |
| CH4 24 V | 0,3 A | 0-1 A | nenhum | ±6 % |

- 114,2 W nominais, 90-264 VCA, PFC ativo, eficiência de 76,5 %.
- A potência total exige 17 CFM de ar forçado; só com convecção dá cerca de 70 % até 40 °C.
- OVP: 3,3 V em 3,6-4,3 V, 5 V em 5,75-6,75 V, com trava (religar a alimentação para recuperar).
- 177,8 x 107,95 x 40 mm, quadro aberto.
- Os conectores são da família JST VH (carcaça de encaixe VHR, terminal SVH-21T-P1.1): CA de 3 pinos, 5 pinos (V2 x3, V3, V4), 8 pinos (V1 x3, COM x5).
- ANÁLISE: o 5 V tem carga mínima de 2 A e o 12 V, mínima de 0,2 A. Um scanner em standby que puxa menos pode empurrar os 12 V / 24 V não regulados para fora da tolerância; vale verificar antes de condenar a unidade.
- ANÁLISE: o ajuste do 5 V chega a 5,5 V, então 5,3 V na placa está dentro da faixa de ajuste, com cerca de 0,45 V de margem abaixo do ponto mais baixo da OVP.

## 2. Orientação oficial de substituição da Mean Well

- PPQ-100 / PPQ-1003 **não consta** na página de Fim de Vida da Mean Well (https://www.meanwell.com/EndOfLife.aspx) nem na página de Descontinuados (https://www.meanwell.com/DiscontinuedProducts.aspx) - VERIFICADO em 5 dez. 2026. A única família quádrupla na página de EOL é a QP-200 (EOL 2025.07, substituta QP-320).
- Não foi encontrada nenhuma referência cruzada oficial para a PPQ-100, porque a série não foi declarada obsoleta. Não consegui abrir a página de produto da própria Mean Well para ler um indicador de status.
- Não encontrei evidência de que exista uma série quádrupla "RPQ". A família médica de quadro aberto com várias saídas é a RPT-60/RPT-75 (tripla), cujas correntes ficam bem abaixo de 10 A (NÃO VERIFICADO, trechos da RS: https://uk.rs-online.com/web/p/switching-power-supplies/0200027).

## 3. Candidatas atuais da Mean Well

### 3.1 Quatro saídas, com PFC (a mais próxima em conceito)

**Série QP-150** - datasheet oficial datado de 2024-09-02, https://www.meanwell.com/Upload/PDF/QP-150/QP-150-SPEC.PDF - VERIFICADO.

| Modelo | CH1 | CH2 | CH3 | CH4 |
|---|---|---|---|---|
| QP-150-3B | 5 V 10 A (3-15 A) | 3,3 V 10 A (0-15 A) | 12 V 5 A (0,4-5 A) | -12 V 0,6 A (0-1 A) |
| QP-150-3D | 5 V 10 A (3-15 A) | 3,3 V 10 A (0-15 A) | 24 V 2,5 A (0,3-3 A) | -12 V 0,6 A (0-1 A) |

- Ajuste: CH1 4,75-5,5 V, CH2 3,14-3,63 V. OVP CH1 5,75-6,75 V, CH2 3,8-4,4 V.
- 90-264 VCA, PFC, sobrecarga por hiccup, 199 x 99 x 50 mm fechada, régua de bornes com parafuso, 0,93 kg, resfriamento por convecção.
- Nenhum modelo QP-150 sozinho dá +12 V e +24 V junto com 3,3 V e 5 V.
- **QP-150-3B + uma fonte pequena de 24 V** cobre todos os trilhos com margem. ANÁLISE: este é o melhor caminho de "uma fonte principal".
- **QP-150-3D sozinha** só funciona se o CH4 puder ser invertido para +12 V e o scanner precisar de menos de cerca de 0,6-1 A em 12 V. O datasheet mais antigo da QP-100 afirma que a polaridade do CH4 é selecionável (VERIFICADO para a QP-100, https://media.soselectronic.com/KatList/Meanwell/QP-100.pdf); a lista de características do PDF da QP-150 ficou ilegível na minha extração, então isso é NÃO VERIFICADO para a QP-150.
- Risco: a carga mínima do 5 V é **3 A** (a PPQ precisa de 2 A) e a mínima do 12 V / 24 V é 0,3-0,4 A.

**Série QP-100-3** (mesma fonte acima, VERIFICADO): a QP-100-3B é 5 V 8 A (2-10 A) / 3,3 V 8 A / 12 V 2,2 A (0,3-3 A) / -12 V 0,6 A; a QP-100-3D é 5 V 8 A / 3,3 V 8 A / 24 V 1,3 A / -12 V 0,6 A; mesmas faixas de ajuste; 199 x 99 x 50 mm. Nominal de 8 A em vez de 10 A. Não encontrada à venda no Brasil.

### 3.2 Tripla/quádrupla sem 3,3 V (precisa de uma fonte extra de 3,3 V)

**RT-125D** - https://www.mouser.com/datasheet/2/260/RT-125-spec-40862.pdf - VERIFICADO.
- 5 V 8 A nominal (faixa 2-15 A), 24 V 3 A (faixa **0,4**-4 A), 12 V 2 A (faixa 0,1-2 A); 136 W no total.
- Só o CH1 é ajustável, 4,75-5,5 V. Tolerância do 5 V ±2 %.
- Entrada 88-132 / 176-264 VCA **selecionada por chave**, sem PFC. 199 x 98 x 38 mm, bornes com parafuso.
- ANÁLISE: a carga de 24 V do scanner (nominal da PPQ 0,3 A) provavelmente fica abaixo do mínimo de 0,4 A, então um resistor de dreno (cerca de 68 Ω para 25 W, dissipando cerca de 8,5 W) ou uma fonte de 24 V separada pode ser necessária.

**RQ-125D** - 5 V 8 A, 12 V 2,5 A, 24 V 2 A, -12 V 0,5 A, 124 W, entrada selecionada por chave (página do vendedor, VERIFICADO para esses números principais: URL da fontesmeanwell na seção 4). Faixa de ajuste e cargas mínimas não foram lidas - NÃO VERIFICADO.

### 3.3 Blocos de saída única

| Modelo | Saída | Faixa de corrente | Ajuste | Tamanho / conector | Fonte |
|---|---|---|---|---|---|
| LRS-50-5 | 5 V 10 A | 0-10 A | 4,5-5,5 V | 99 x 82 x 30 mm, bornes com parafuso | VERIFICADO, https://www.meanwell.com/Upload/PDF/LRS-50/LRS-50-SPEC.PDF |
| LRS-50-3.3 | 3,3 V 10 A | 0-10 A | 2,97-3,6 V | igual | mesma |
| EPS-65-5 | 5 V 11 A | 0-12 A | 4,75-5,5 V | quadro aberto 101,6 x 50,8 x 29 mm, saída JST B4P-VH | VERIFICADO, https://www.meanwell.com/Upload/PDF/EPS-65/EPS-65-SPEC.PDF |
| EPS-65-3.3 | 3,3 V 11 A | 0-12 A | 3,1-3,6 V | igual | mesma |
| RS-25-12 | 12 V 2,1 A | 0-2,1 A | 10,8-13,2 V | 78 x 51 x 28 mm | VERIFICADO na página do vendedor (seção 4) |
| RS-15-24 | 24 V 0,625 A | - | 22-27,6 V | 62,5 x 51 x 28 mm | VERIFICADO na página do vendedor (seção 4) |

- Todas estas **não têm carga mínima**, o que elimina o ponto fraco da PPQ/QP/RT.
- Nota 7 da LRS-50: com 0-50 % de carga, os modelos de 3,3 V e 5 V operam em modo burst e o ripple pode passar da especificação (VERIFICADO). ANÁLISE: para um trilho de câmera CCD, a EPS-65 ou um filtro LC adicional é a escolha mais segura.
- Os modelos de baixa tensão em placa da EPS-65 sofrem redução de potência acima de 30 °C de ambiente (83 % a 40 °C, 67 % a 50 °C) - VERIFICADO.
- A EPS-65 usa a mesma família de conector JST VH da PPQ, então o estilo dos contatos de crimpagem e das carcaças existentes pode ser reaproveitado.
- A página do vendedor brasileiro mostra a faixa de ajuste da EPS-65-5 como 4,75-5,75 V; o datasheet oficial diz 4,75-5,5 V. Confie no datasheet.

## 4. O que realmente é vendido no Brasil (visto em 5 dez. 2026)

Vendedor 1: **Mean Well Brasil / LRI** (meanwellbrasil.com.br) - apresenta-se como distribuidor oficial, emite NF-e brasileira, entrega no país todo, frete grátis a partir de R$ 500, 3 % de desconto no PIX. Tudo VERIFICADO nas páginas de produto baixadas.

| Peça | Preço | Texto de estoque na página | URL |
|---|---|---|---|
| Série PPQ | - | a busca da loja por "PPQ" não devolve produto | https://www.meanwellbrasil.com.br/loja/busca.php?loja=1288259&palavra_busca=PPQ |
| QP-150-3B | R$ 922,91 (PIX R$ 895,22) | pronta entrega, restam 3 unidades | https://www.meanwellbrasil.com.br/fontes-acdc/fonte-chaveada-de-saida-quadrupla-150w-3-3v-10a-5v-10a-12v-5a-12v-0-6a-pfc |
| QP-150-3D | R$ 922,91 (PIX R$ 895,22) | sob encomenda, 45 dias úteis | https://www.meanwellbrasil.com.br/fontes-acdc/fonte-acdc-saida-quadrupla-5v-15a-3-3v-15a-24v-3a-12v-1a-150-2w |
| RT-125D | R$ 379,11 (PIX R$ 367,74) | 1 unidade em estoque | https://www.meanwellbrasil.com.br/fontes-acdc/fonte-acdc-saida-tripla-5v-8a-24v-3a-12v-2a-136w |
| LRS-50-5 | R$ 143,91 (PIX R$ 139,59) | sob encomenda, 45 dias úteis | https://www.meanwellbrasil.com.br/fontes-acdc/fonte-chaveada-de-saida-unica-50w-5v-10a |
| EPS-65-5 | R$ 137,12 (PIX R$ 133,01) | sob encomenda, 45 dias úteis | https://www.meanwellbrasil.com.br/fontes-acdc/driver-de-led-de-tensao-constante-aberto-55w-5v-11a |
| LRS-50-3.3 | R$ 143,91 (PIX R$ 139,59) | 20 dias úteis | https://www.meanwellbrasil.com.br/loja/busca.php?loja=1288259&palavra_busca=LRS-50-3.3 |
| RS-50-3.3 | R$ 180,48 | 45 dias úteis | mesma página de busca |
| RS-25-12 | R$ 114,96 (PIX R$ 111,51) | sob encomenda, 45 dias úteis | https://www.meanwellbrasil.com.br/fontes-acdc/fonte-unica-com-caixa-fechada-12v-20-1a-25w |
| RS-15-24 | R$ 92,82 (PIX R$ 90,04) | pronta entrega, 77 unidades | https://www.meanwellbrasil.com.br/fontes-acdc/fonte-acdc-saida-unica-24v-0-625a-15w |

Vendedor 2: **fontesmeanwell.com.br** - também se diz distribuidor oficial; frete grátis para o Sudeste; impostos calculados no checkout. VERIFICADO nas páginas baixadas.

| Peça | Preço | Texto de estoque | URL |
|---|---|---|---|
| QP-150-3B | R$ 1.413,61 | sob encomenda, chegada por volta de 23/12 | https://www.fontesmeanwell.com.br/qp-150-3b-fonte-chaveada-fechada-150w-90-264vca-127-370vcc-saidas-5v-10a-33v-10a-12v-5a-12v-0-6a-mean-well |
| QP-150-3D | R$ 1.413,61 | sob encomenda, chegada por volta de 23/12 | listada na mesma página |
| RQ-125D | R$ 551,36 | sob encomenda, chegada por volta de 23/12 | https://www.fontesmeanwell.com.br/rq-125d-fonte-chaveada-fechada-124w-88-132-vca-176-264vca-248-373vcc-saida-5v-8a-12v-2-5a-24v-2a-12v-0-5a-mean-well |

Outros canais:
- **Mouser**: existe um anúncio da PPQ-1003D (Mouser nº 709-PPQ1003D). Um trecho de página regional dizia que a Mouser não estava vendendo o item na região daquele visitante. Preço, estoque e disponibilidade para o Brasil não puderam ser lidos (página bloqueada) - NÃO VERIFICADO. https://www.mouser.in/ProductDetail/MEAN-WELL/PPQ-1003D?qs=V9a8iPeg90z%2FAhuwNVkZ8A%3D%3D
- **Mercado Livre**: tem uma loja oficial da marca Mean Well (https://www.mercadolivre.com.br/loja/mean-well), mas nenhum anúncio da PPQ-1003D apareceu nas buscas; as páginas de anúncio ficam atrás de um captcha - NÃO VERIFICADO.
- Farnell/Newark, RS e Proesi: nenhum anúncio brasileiro da PPQ-1003D ou da QP-150 apareceu; não verificado página por página.
- Outros vendedores brasileiros da RS-50-5 vistos nos resultados, mas não baixados: ofertaeletrica.com.br, Kabum, Amazon.com.br (um anúncio na Amazon a R$ 1.041,51 para uma RS-50-5 é claramente importação paralela) - NÃO VERIFICADO.

## 5. Alternativa com várias fontes (opção C) - notas de projeto

Lista de compras: EPS-65-5 ou LRS-50-5 (ajustada em cerca de 5,35-5,4 V na fonte para a placa ver 5,3 V), LRS-50-3.3 ou EPS-65-3.3, RS-25-12, RS-15-24. Total com o par LRS: R$ 143,91 + 143,91 + 114,96 + 92,82 = **R$ 495,60**.

Todos os pontos abaixo são ANÁLISE, salvo quando há fonte indicada.

- **Terra comum**: cada fonte tem saída isolada e flutuante, então os quatro terminais negativos podem ser unidos. Una-os num único ponto em estrela, o mais perto possível do conector do scanner, e não encadeados de fonte em fonte, para que o retorno de 10 A do trilho de 5 V não desloque a referência do 3,3 V.
- **Sequenciamento**: a PPQ tira todos os trilhos de um único conversor, então eles sobem juntos. Quatro unidades independentes têm, cada uma, seu próprio atraso de partida: LRS-50 e EPS-65 informam 1000 ms em 230 VCA e 2000 ms em 115 VCA (VERIFICADO nos datasheets delas), e a rede em São Paulo é normalmente 127 V, então espere o valor longo e variação de unidade para unidade.
- Se a lógica do scanner não gostar de o 5 V chegar bem antes do 3,3 V (ou o contrário), os sintomas seriam partidas com falha intermitentes. Mitigação: ligue as quatro pela mesma chave de CA e, se necessário, controle os trilhos DC com um estágio único de relé ou MOSFET que só fecha depois que o trilho mais lento subiu.
- **Desligamento**: trilhos com pouca carga caem devagar. Um resistor de dreno no 12 V e no 24 V mantém uma ordem de queda razoável.
- **Procedimento de ajuste**: ajuste cada fonte medindo nos pontos de teste do scanner, com carga, e não nos terminais da fonte.
- **Margem da OVP**: 5,4 V na fonte fica abaixo da OVP da LRS-50-5 (5,9-7,3 V) e da OVP da EPS-65-5 (5,6-6,75 V); a margem da EPS é pequena, então não passe de cerca de 5,45 V.
- **Sem PFC e sem gabinete único**: as quatro unidades precisam de uma entrada de CA compartilhada com fusível, terra em cada carcaça/FG e uma tampa, já que as unidades LRS/RS têm terminais de rede expostos.
- **Fiação**: com 10 A, use pelo menos 1,5 mm² (AWG 16) por trilho, com condutores dobrados para 5 V, 3,3 V e terra, como a PPQ faz com três pinos por trilho.

## 6. Melhorando a alternativa com ATX (opção E)

### Por que as tensões ficam baixas na placa

- A norma ATX só exige +5 V dentro de 4,75-5,25 V e +3,3 V dentro de 3,135-3,465 V (VERIFICADO, https://en.wikipedia.org/wiki/ATX). O alvo de 5,3 V do manual fica, portanto, **acima** do máximo ATX; 4,98 V em 5V_CAM é uma fonte ATX saudável, não com defeito.
- ANÁLISE: 3,16 V na placa está só um pouco dentro da janela ATX e abaixo do mínimo de 3,2 V do manual; 4,65 V no "+5" significa que cerca de 0,3 V está se perdendo em algum lugar, seja no chicote adaptador e nos contatos, seja num elemento da placa entre os dois pontos de medição.
- ANÁLISE: a maioria das unidades ATX regula 5 V e 12 V juntos (ou mede principalmente um deles); um scanner que carrega muito o 5 V e o 3,3 V e pouco o 12 V é o oposto de um PC moderno, que puxa a maior parte da potência do 12 V (VERIFICADO para o padrão de carga do PC, mesma página da Wikipedia), então os trilhos de baixa tensão tendem a ficar baixos.
- Uma carga mínima em um ou mais trilhos pode ser exigida, dependendo do modelo; sem ela, uma unidade ATX pode fornecer tensões incorretas ou desligar (VERIFICADO, mesma página).

### Correções, das mais baratas para as mais caras

1. **Use o fio de sense de 3,3 V.** O pino 13 do conector ATX tem um fio extra fino (marrom) para medição remota da queda do 3,3 V (VERIFICADO, mesma página). Estenda esse fio até o pino de 3,3 V do conector Mini-Fit do scanner, em vez de deixá-lo unido no plugue ATX. ANÁLISE: só isso pode levar 3,16 V para cerca de 3,3 V.
2. **Encurte e dobre o chicote.** Coloque em paralelo todos os fios vermelhos, laranja e pretos disponíveis, evite adaptadores de extensão, refaça a crimpagem dos contatos Mini-Fit. O Mini-Fit Jr de 24 pinos é especificado para 9 A por pino (VERIFICADO, mesma página), então 10 A precisam de pelo menos dois pinos por trilho.
3. **Carregue o trilho de 12 V.** ANÁLISE: uma lâmpada automotiva de 12 V 21 W ou um resistor de 6,8 Ω 25 W (cerca de 1,8 A) normalmente puxa para cima um trilho de 5 V com regulação em grupo em 0,1-0,2 V. Meça antes e depois.
4. **Gere 5,3 V a partir do 12 V com um conversor buck ajustável**, em vez de tentar elevar o 5 V. ANÁLISE: elevar 5 V em 0,3 V com até 10 A não é algo que módulos baratos façam bem, enquanto um buck de 12 V para 5,3 V também acrescenta carga útil no 12 V. Módulos baseados no XL4016 "300 W, 9 A" são vendidos no Brasil (https://www.eletrogate.com/modulo-conversor-de-tensao-dc-step-down-xl4016-300w - preço não lido; trechos do Mercado Livre mostram cerca de R$ 33-36 para placas "300 W 20 A" - NÃO VERIFICADO). Trate o valor de 9 A como pico: conte com 5-6 A contínuos por módulo com dissipador, meça primeiro a corrente real de 5 V do scanner e acrescente um filtro LC, porque o ripple importa no trilho da câmera.
5. **Tire o 24 V do 12 V com um pequeno módulo boost.** Uma placa step-up ajustável XL6009 custa R$ 10,90 (PIX R$ 10,36) na AutoCore Robótica (VERIFICADO, https://www.autocorerobotica.com.br/modulo-xl6009-regulador-de-tensao-step-up-ajustavel-dc-dc). ANÁLISE: 24 V a 0,3 A são cerca de 7 W, bem dentro do que esta placa aguenta; ajuste a tensão antes de ligar o scanner e coloque um fusível na saída dela.
6. **Unidades ATX ou de servidor com trilhos ajustáveis**: não encontrei um modelo ATX de consumo com trimpots para o usuário vendido no Brasil. ANÁLISE: algumas unidades têm trimpots internos, mas abrir uma fonte de rede para girá-los não é algo a recomendar como procedimento; uma fonte industrial (seções 3-5) é a resposta adequada.

### Notas de fiação e segurança para o caminho ATX

- PS_ON# (pino 16, verde) tem pull-up para +5 V dentro da fonte e precisa ser ligado ao terra para ela partir; PWR_OK sobe 100-500 ms depois; +5VSB fica energizado sempre que há rede (tudo VERIFICADO, mesma página).
- ANÁLISE: use uma chave entre o verde e o preto, em vez de um jumper permanente, para que o scanner nunca fique meio alimentado pelo +5VSB.
- Uma fonte ATX é uma fonte bruta de energia, não uma fonte de bancada com limite de corrente (VERIFICADO, mesma página). ANÁLISE: o trilho de 12 V dela pode entregar dezenas de ampères num defeito, então coloque fusível em cada trilho perto da fonte (10-15 A no 5 V e no 3,3 V, 3 A no 12 V, 1 A no 24 V).
- ANÁLISE: quando um módulo buck alimenta a entrada de 5 V, o fio de 5 V da ATX não pode estar ligado também a esse pino; e o modo de falha do módulo (chave em curto) coloca 12 V no trilho de 5 V, então acrescente um crowbar ou um TVS de 5,6 V mais fusível nesse trilho.
- Mantenha a carcaça da ATX aterrada e o chassi do scanner ligado ao mesmo terra.

## 7. Comparação de custos (BRL, preços de tabela vistos em 5 dez. 2026, sem frete)

| Opção | Peças | Total | Cumpre os limites do manual? | Esforço |
|---|---|---|---|---|
| A. PPQ-1003D nova | 1 x PPQ-1003D | nenhum preço brasileiro encontrado | sim, por projeto | drop-in |
| B. QP-150-3B + RS-15-24 | R$ 922,91 + R$ 92,82 | **R$ 1.015,73** | sim, se a carga do 5 V for de pelo menos 3 A | chicote novo para bornes com parafuso, gabinete maior |
| B2. QP-150-3D sozinha | R$ 922,91 | R$ 922,91 | só se o CH4 puder virar +12 V e a carga de 12 V for pequena (não confirmado) | como B, 45 dias úteis |
| C. Quatro simples (LRS-50-5, LRS-50-3.3, RS-25-12, RS-15-24) | ver seção 5 | **R$ 495,60** | sim, cada trilho ajustado de forma independente | mais fiação; sequenciamento a validar |
| C2. Igual, com EPS-65-5 para o 5 V | R$ 137,12 em vez de R$ 143,91 | R$ 488,81 | sim | quadro aberto, reaproveita o estilo JST VH |
| D. RT-125D + LRS-50-3.3 | R$ 379,11 + R$ 143,91 | **R$ 523,02** | sim, se o 24 V vir 0,4 A (resistor de dreno) | chave 115/230 V, sem PFC |
| D2. RQ-125D + LRS-50-3.3 | R$ 551,36 + R$ 143,91 | R$ 695,27 | provavelmente; limites não lidos | como D |
| E. ATX + fio de sense + buck + boost | boost R$ 10,90; buck cerca de R$ 35 (não verificado); fio, fusíveis | cerca de R$ 60-100 | 3,3 V e 24 V provavelmente; 5,3 V só via buck | nível de bancada, precisa de proteção |

ANÁLISE - ordem de recomendação se a PPQ original não puder ficar confiável: C2/C pelo menor custo e melhor controle de ajuste (encomende já, por causa do prazo de 20-45 dias úteis), B se uma única unidade principal em estoque hoje importar mais que o preço, E só como ponte temporária enquanto as peças chegam.

## 8. O que não consegui confirmar

- A corrente real do scanner em cada trilho. Isso decide se as cargas mínimas de 3 A (QP-150), 2 A (RT-125, PPQ) e 0,4 A (24 V na RT-125) são atendidas, e se um módulo buck basta.
- O indicador de ciclo de vida da própria Mean Well para a PPQ-1003D (página de produto inacessível); só foi confirmada a ausência dela nas listas de EOL e de Descontinuados.
- Preço, estoque e situação de envio para o Brasil da PPQ-1003D na Mouser; Farnell/Newark, RS e Proesi não foram verificadas individualmente.
- Se a polaridade do CH4 da QP-150 é selecionável como na QP-100.
- Faixa de ajuste e cargas mínimas da RQ-125D; especificações detalhadas da RPT-60/75.
- Qualquer anúncio ou preço no Mercado Livre (captcha), e o preço do módulo buck.
- Se o scanner tolera trilhos chegando em outra ordem ou com até 2 s de diferença.
- O encaixe físico de qualquer alternativa no compartimento da fonte do scanner, e a pinagem do cabo de 4 fios da placa de interface.
