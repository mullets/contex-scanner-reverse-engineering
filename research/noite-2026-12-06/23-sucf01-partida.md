# 23 - SUCF01: componentes da partida (reset, +5, reguladores, caminho do J18)

Data: 5→6/dez/2026. Só fotos, mapas e datasheets. **Nada foi medido nesta tarefa.**

## Resumo

1. **Novo FATO + DEDUÇÃO forte:** ao lado do IC76 (MIC29302WU) há dois resistores de precisão, **2151 (2,15 kΩ)** e **4751 (4,75 kΩ)**. Com a referência de 1,240 V do datasheet, eles dão **1,801 V**. É o divisor do APEX_SUP. O IC76 gera o núcleo de 1,8 V da APEX, e o valor medido (1,79 V) está certo.
2. **Novo FATO:** há um CI SOT-23 de 5 pernas, sem marcação legível, **colado ao laço APEX_PLL**. É o candidato mais forte a regulador do APEX_PLL (antes, a suspeita era o IC73, que fica longe dali).
3. **Reset:** nenhum supervisor legível. IC57 é SOT-23-5 (3+2 pernas) e fica no canto da CPU **oposto** ao pino 110. Bem em frente ao pino 110 está o CPLD **IC4** e uma fila de resistores e capacitores. Hipóteses: RESET sai do IC4, ou de uma rede RC, ou do IC57 por trilha longa.
4. **Elemento 5V_CAM → +5:** não aparece no lado de cima. Deve estar no verso ou ser outra coisa (fio separado, fusível PTC). Um teste de 2 minutos com multímetro resolve (seção 3).
5. Caminho do J18 até os trilhos: invisível nas fotos (camadas internas). Só continuidade resolve.

---

## 1. Achados

### 1.1 IC76 = regulador do APEX_SUP (1,8 V)

| Afirmação | Rótulo | Fonte |
|---|---|---|
| IC76 é Micrel `MIC 29302WU 0540`, TO-263 de 5 pernas, perto do J19 e dos laços de teste | FATO | foto `4927f9db`, `208ae351`; mapa `hardware/maps/03_J18_J19_IC76.png` |
| Pinagem do MIC29302 em TO-263-5 (vista de cima): 1 EN, 2 IN, 3 GND (aba), 4 OUT, 5 ADJ | FATO | datasheet Microchip DS20005685A, "Package Types" |
| Referência 1,228 / 1,240 / 1,252 V (mín./típ./máx.). Fórmula: Vout = Vref × (R1+R2)/R2 | FATO | mesmo datasheet, Tabela 1-1 e nota 10 |
| Queda (dropout) do MIC2930x: 250 mV típ. a 1,5 A; 370 mV típ. a 3 A. EN: desliga abaixo de 0,8 V, liga acima de 2,4 V | FATO | mesmo datasheet, Tabela 1-1 |
| Na fila de componentes entre as pernas do IC76 e os laços há, da esquerda para a direita: capacitor, resistor **`2151`**, pegada vazia, capacitor, resistor **`4751`** | FATO (lido em duas fotos) | `4927f9db`, `208ae351` (ampliação da região dos laços 12V_CAM/5V_CAM/+5) |
| `2151` e `4751` são códigos EIA de 4 dígitos: 2,15 kΩ e 4,75 kΩ, os dois da série E96 (1 %) | FATO (código) | - |
| Com R1 = 2,15 kΩ (OUT→ADJ) e R2 = 4,75 kΩ (ADJ→GND): 1,240 × 6,90 / 4,75 = **1,801 V**. A faixa pela tolerância da referência dá 1,784 a 1,819 V. O usuário mediu **1,79 V** | Conta: FATO. Que esses dois resistores sejam o divisor do IC76: **DEDUÇÃO forte** (as trilhas não aparecem) | medição em `23c25509`; `docs/pt-BR/hp815mfp-registro-de-testes.md` |
| Resistores de 1 % só fazem sentido em divisor de realimentação. A conta bate com a tolerância do manual (1,8 V ±0,1) | DEDUÇÃO | manual 3.7.1 via `agents/placa/componentes.md` |
| APEX 20KE: VCCINT tem de ser 1,8 V. VCCIO e VCCINT podem subir **em qualquer ordem** | FATO | datasheet Altera APEX 20K, seções "Power Sequencing & Hot Socketing" e MultiVolt |
| Logo, a ordem de subida entre 3,3 V e 1,8 V **não** deve travar a APEX. E o firmware recarrega a APEX e avisa se falhar (`analysis/links/05-boot-flash-reset-serial.md` §2.3) | DEDUÇÃO | - |
| De onde vem a entrada (pino 2) do IC76: +3 ou 5 V? | **NÃO VERIFICADO** | - |
| O pino EN (1) é ligado direto à entrada ou a algum sinal? | **NÃO VERIFICADO** | - |
| Orientação: o texto "MIC" aparece de cabeça para baixo na foto, com as pernas para cima. Então, olhando a placa como na foto `4927f9db` (J18 embaixo à esquerda), a perna **da direita é o pino 1** e a da esquerda é o pino 5 | DEDUÇÃO (confirmar: pino do meio = aba = GND) | `4927f9db` |

### 1.2 APEX_PLL: CI ao lado do laço

| Afirmação | Rótulo | Fonte |
|---|---|---|
| Junto ao laço vermelho "APEX PLL" (perto do TP10 e de três capacitores 100 µF) há um CI de **5 pernas (SOT-23-5)**, sem marcação legível. A referência na serigrafia está parcialmente coberta (parece "IC7x") | FATO (encapsulamento e posição); referência: ilegível | `16a938d3` (região "APEX PLL"), `fd5bb7dd` / mapa 01 |
| O manual exige APEX_PLL 1,8 V ±0,05 V, mais apertado que o APEX_SUP | FATO | manual 3.7.1 via `componentes.md` |
| Um LDO pequeno dedicado, colado ao ponto de teste, é o desenho normal para isso | DEDUÇÃO (média-forte) | - |
| O IC73 (SOT-23-5 ao lado dos LEDs D3-D5, de um 330 µF e de um 22 µF) fica longe do APEX_PLL. A hipótese antiga "IC73 = fonte do APEX_PLL" perde força | DEDUÇÃO | `16a938d3` |
| O APEX_PLL **nunca foi medido** | FATO | `docs/pt-BR/hp815mfp-registro-de-testes.md` |

### 1.3 Reset da CPU

| Afirmação | Rótulo | Fonte |
|---|---|---|
| 386EX PQFP-132: o pino 1 fica no topo do lado esquerdo, junto à marca redonda; 33 pinos por lado, sentido anti-horário. **Pino 110 = RESET**, entre 109 (VCC) e 111. VCC também em 121 e 127; VSS em 100, 116 e 130 | FATO | Intel 272420-004, Fig. 2 (p. 4) e Tabela 1 |
| O mapa `mapa_cpu_foto16a938d3_upright.png` usa essa mesma convenção (pino 1 no canto da marca) | FATO (conferido com a Fig. 2) | `agents/mapa_cpu/gen_map.py` |
| Existem PQFP-132 JEDEC com pino 1 no **meio** de um lado. Por isso a orientação deve ser conferida com o multímetro (seção 3.4) | FATO (variantes existem) | ficha do clipe de teste 132 pinos (Mouser, modelo 5780) |
| 386EX a 25 MHz só com VCC de 4,5 a 5,5 V. RESET tem tempo de preparo de 8 ns e retenção de 4 ns em relação ao CLK2 | FATO | Intel 272420-004, p. 1 e tabela AC (t25/t26) |
| Como o RESET é amostrado pelo CLK2, um projeto limpo costuma sincronizá-lo numa lógica que recebe o mesmo relógio | DEDUÇÃO | - |
| O lado dos pinos 100-132 fica de frente para o **IC4** (CPLD Altera, adesivo `SUC.001-1`) e para o X1 (50 MHz). Entre eles há uma fila de passivos: 10 kΩ (`1002`), rede 4×4,7 kΩ (`4701`), 1 kΩ, 10 kΩ, capacitores, uma pegada vazia, um resistor `22..` e um 220 Ω (`2200`) | FATO (leitura parcial das marcações) | `16a938d3` (abaixo da CPU) |
| **IC57**: 5 pernas (3 de um lado, 2 do outro) = SOT-23-5. Sem marcação legível em duas fotos. Vizinhos: um eletrolítico pequeno, um capacitor SMD e três resistores. Fica no canto da CPU perto dos pinos 66/67, **do lado oposto** ao pino 110, junto aos conectores J11/J17 | FATO | `98adf11a`, `16a938d3`, mapa 01 |
| Por isso IC57 acionar o pino 110 direto fica **menos provável**. Pode ainda ser: supervisor cuja saída vai ao IC4; comparador de um sensor do J11/J17; ou regulador pequeno | DEDUÇÃO | - |
| Supervisores SOT-23-5 da classe TPS382x: pino 1 RESET (ativo baixo), 2 GND, 3 MR ou RESET ativo alto (TPS3824/3825), 4 WDI ou MR, 5 VDD. Atraso típico ~200-250 ms | FATO | TI TPS382x, "Pin Configuration and Functions" e histogramas |
| Portas lógicas simples em SOT-23-5 costumam ter terra no pino 3; LDOs pequenos, no pino 2 | NÃO VERIFICADO (de memória; conferir no datasheet de qualquer peça que a marcação revelar) | - |
| **IC12** (SO-8, sem marcação) é provavelmente a EEPROM I2C da SafeRam, não reset | DEDUÇÃO | `analysis/links/05-boot-flash-reset-serial.md` §1.4 |
| Nenhum watchdog é ligado pelo firmware. CPU travada na partida só sai desligando | FATO (firmware) / DEDUÇÃO | mesmo arquivo, §2.4 |

### 1.4 Elemento entre 5V_CAM e +5

| Afirmação | Rótulo | Fonte |
|---|---|---|
| Medidas: PPQ 5V_CAM 5,27 / +5 5,03 V (queda 0,24 V); painel aceso 5,26 / 5,01 V (0,25 V); ATX 4,98 / 4,65 V (0,33 V) | MEDIDO (pelo usuário) | `23c25509`; registro de testes |
| No lado de cima, perto dos laços e do J18, **não há** diodo de potência, MOSFET nem segundo regulador. O único componente de potência é o IC76 | FATO (ausência, só lado de cima) | `4927f9db`, `208ae351`, mapa 01 |
| Não há foto do verso da SUC | FATO | 61 fotos em `/mnt/user-data/uploads` conferidas |
| Queda quase igual com painel apagado e aceso (0,24 → 0,25 V): o elemento muda pouco com a carga | DEDUÇÃO |  - |
| Queda maior com a ATX (0,33 V). Diodo, resistor ou LDO em queda dariam quase a mesma diferença com a mesma placa. Duas explicações cabem: (a) 5V_CAM e +5 chegam por **fios diferentes** do J18, e cada fio tem seu contato (com a ATX, pinos de jumper frouxos nos plugues VH, ver `12-pinagem-chicote.md`); (b) um **fusível PTC** (resistência sobe com o calor) | DEDUÇÃO (fraca a média). Não dá para separar sem medir | - |
| Diodo Schottky em série continua possível | NÃO VERIFICADO | - |
| O manual diz que o +5 é "derivado do 5,3 V na SUC" | FATO | manual 3.7.1 via `componentes.md` |

### 1.5 Etiquetas dos laços

| Afirmação | Rótulo | Fonte |
|---|---|---|
| A serigrafia "+3" fica ao lado do laço vermelho de cima, e "APEX_SUP" logo à direita dele. O mapa 02 chama o laço de cima de APEX_5V (erro de digitação) e a alça prata de +3 | FATO (posição do texto); qual laço é qual: **ambíguo** | `02_testpoints_tensao.png`, `4927f9db` |
| Teste simples: o laço do APEX_SUP lê ~1,79 V e tem continuidade com o pino 4 do IC76 | - | seção 3.1 |

### 1.6 Caminho do J18

| Afirmação | Rótulo | Fonte |
|---|---|---|
| Nenhuma trilha visível liga o J18 aos laços ou ao IC76: a distribuição está em camadas internas ou no verso | FATO (ausência no lado de cima) | `4927f9db`, `208ae351` |
| Pinagem do J18: desconhecida. Hipótese de fios 2/2/1/3 | NÃO VERIFICADO | `12-pinagem-chicote.md` §G |

---

## 2. Árvore de partida mais provável (DEDUÇÃO, para testar)

```
PPQ -> chicote -> J18 --+-- 12V_CAM -----------------> câmeras
                        +-- 5V_CAM ------------------> câmeras
                        |      \-- [elemento ?] --> +5 --> CPU 386EX (se confirmado), lógica 5 V
                        +-- +3 ----------------------> SRAM, flash, LCX, FLEX, VCCIO da APEX
                        |      \--?--> IC76 MIC29302 (2,15k/4,75k) --> APEX_SUP 1,80 V
                        |      \--?--> SOT-23-5 junto ao laço --> APEX_PLL 1,8 V
                        +-- GND
Reset: [IC57? / RC? ] --> IC4 (CPLD)? --> pino 110 da CPU (ativo alto)
```

---

## 3. O que medir com multímetro

Regras: scanner **fora da tomada** para continuidade e resistência. Para tensão, terra da ponta preta no **pad GND5** ou na **aba do IC76**. Não reencaixe o J18 com tensão. Use ponta fina; não encoste entre dois pinos com a placa ligada.

### 3.1 IC76 e APEX_SUP (10 min)

| # | Medida | Esperado | O que conclui |
|---|---|---|---|
| 1 | Desligado: perna do meio do IC76 ↔ aba ↔ GND5 | ~0 Ω | Confirma GND e a orientação |
| 2 | Desligado: 2ª perna a partir da esquerda (pino 4, OUT) ↔ laço APEX_SUP | ~0 Ω | Confirma IC76 → APEX_SUP. Se for a 2ª da direita, a orientação está invertida |
| 3 | Desligado: resistor `2151` e `4751` medidos nos próprios terminais; depois continuidade de cada ponta até os pinos 4, 5 e GND | ~2,15 kΩ e ~4,75 kΩ (podem ler menos por caminhos em paralelo); uma ponta de cada no pino 5 | Prova o divisor |
| 4 | Ligado: pino 5 (ADJ) | **~1,24 V** | Regulador regulando |
| 5 | Ligado: pino 4 (OUT) | ~1,79-1,80 V | Saída boa |
| 6 | Ligado: pino 2 (IN) | ~3,2 V **ou** ~5,0-5,3 V | Diz de qual trilho vem o 1,8 V |
| 7 | Ligado: pino 1 (EN) | Igual ao pino 2 = sem sequência. Outro valor (>2,4 V) = alguém liga o regulador | Mostra se existe sequenciamento |
| 8 | Desligado: pino 2 ↔ laços +3, +5, 5V_CAM | ~0 Ω com um deles | Confirma o item 6 |

### 3.2 APEX_PLL (5 min)

1. Ligado: tensão no laço APEX_PLL. Esperado 1,75-1,85 V (manual: 1,8 ±0,05).
2. Ligado: tensão nas 5 pernas do SOT-23-5 colado ao laço. Padrão de LDO: uma perna em 3,2 V (ou 5 V), outra igual (EN), uma em 0 V, uma em 1,8 V, uma em ~1,2 V ou em 0 (BYP/ADJ/NC).
3. Desligado: continuidade da perna de 1,8 V até o laço APEX_PLL.

### 3.3 Elemento 5V_CAM → +5 (5 min, o mais importante desta lista)

| # | Medida | Leitura | Conclusão |
|---|---|---|---|
| 1 | Desligado, **cabo do J18 fora**: ohmímetro entre laço 5V_CAM e laço +5, nos dois sentidos | ~0 Ω nos dois | Resistor, ferrite ou fusível PTC (multímetro comum não vê 0,05-0,1 Ω) |
| | | Escala de diodo: 0,15-0,35 V num sentido, aberto no outro | Diodo Schottky (ânodo do lado 5V_CAM) |
| | | 0,4-0,7 V num sentido, aberto no outro | Diodo comum ou diodo interno de MOSFET |
| | | Aberto nos dois | Redes separadas: o +5 tem fio próprio no J18, ou há um regulador |
| 2 | Ligado: ponta vermelha no laço 5V_CAM, preta no laço +5 (medida direta da queda) | Anotar com painel apagado, aceso, e após 10 min ligado | Queda **sobe** ao esquentar = PTC. **Desce** um pouco = diodo. Constante = resistor/ferrite |
| 3 | Desligado, cabo fora: cada uma das 8 cavidades do J18 (lado da placa) ↔ laços 5V_CAM e +5 | - | Se o +5 tiver cavidade própria, a "queda" é de fio/contato, não de componente |

### 3.4 Reset (15 min)

| # | Medida | Esperado | Conclusão |
|---|---|---|---|
| 1 | Desligado: pinos 109, 121, 127 da CPU ↔ laços +5 e +3 | ~0 Ω com **um** deles | Confirma a orientação do mapa **e** fecha a dúvida "CPU no +5 ou no +3" |
| 2 | Desligado: pinos 100, 116, 130 ↔ GND5 | ~0 Ω | Idem |
| 3 | Desligado: pino 110 ↔ cada perna do IC57, do IC12, do IC73, e cada passivo da fila entre a CPU e o IC4 | Uma ligação direta (~0 Ω) | Mostra quem aciona o RESET. Se nada bater, o RESET vem de um pino do IC4 (CPLD) |
| 4 | Desligado: achar a perna de GND e a de alimentação do IC57 | GND na perna 2 e alimentação na 5 = padrão de supervisor (TPS382x) ou LDO. GND na 3 = porta lógica (conferir) | Classifica o IC57 |
| 5 | Ligado, partida **boa**: tensão no pino 110 | ~0 V | Reset liberado, normal |
| 6 | Ligado, partida **ruim** (painel apagado): tensão no pino 110 | ~5 V (alto) = CPU **presa em reset** → culpa do gerador de reset ou de um trilho que ele vigia. ~0 V = reset liberado e CPU travada → rampa, memória ou boot | Este é o teste que o multímetro sozinho consegue fazer. O pulso em si só se vê com osciloscópio (`20-osciloscopio-partida.md`) |
| 7 | Ligado, partida ruim: tensão nas pernas do IC57 | Comparar com a partida boa | Se o IC57 for supervisor, a saída fica no estado de reset |

### 3.5 Contato do J18 (5 min, com tensão, sem mexer no conector)

Ligado, partida ruim e partida boa: meça a diferença de tensão entre o **fio** de cada trilho (por trás do plugue, no crimp) e o laço correspondente na placa. Algumas dezenas de mV é normal. **Centenas de mV** apontam contato ruim no J18 ou no plugue da fonte (DEDUÇÃO; limiar aproximado).

---

## 4. O que isso muda para a CAMP

1. **Pode riscar o APEX_SUP da lista de suspeitos.** O IC76 e seu divisor dão 1,80 V e a placa mede 1,79 V. A APEX também tolera qualquer ordem de subida (datasheet Altera).
2. **Leve o multímetro para a próxima sessão e siga, nesta ordem:** 3.3 (5V_CAM→+5), 3.4 itens 1-2 (orientação da CPU e trilho dela), 3.4 item 6 (pino 110 numa partida ruim), 3.1 item 6 (de onde vem o 1,8 V), 3.2 (APEX_PLL). Leva cerca de 40 minutos.
3. **O teste do pino 110 numa partida ruim é o mais valioso.** Ele separa "reset preso" de "CPU travada". Cada caso aponta para um conserto diferente.
4. **Fotos que faltam** (resolvem metade das dúvidas): verso inteiro da SUC; verso em volta do J18 e do IC76; verso sob o canto da CPU dos pinos 100-115; macro com luz rasante do IC57 e do SOT-23-5 do APEX_PLL (a marcação de 2-4 letras pode aparecer).
5. **Para o projeto da fonte nova (psu-v2):** se o item 3.1-6 mostrar que o IC76 é alimentado pelo +3, o canal de 3,3 V também carrega a corrente do núcleo da APEX. Isso entra no cálculo de carga.
6. Não use estas deduções para trocar peças ainda. Nenhuma peça foi condenada.

---

## 5. Fontes

- Microchip, MIC2915x/2930x/2950x/2975x, DS20005685A (pinagem TO-263-5, Vref, dropout, EN): https://ww1.microchip.com/downloads/en/devicedoc/20005685a.pdf
- Intel, Intel386 EX Embedded Microprocessor datasheet 272420-004 (Fig. 2 p. 4, Tabela 1, faixa de tensão p. 1, t25/t26): http://datasheets.chipdb.org/Intel/x86/386/datashts/27242004.PDF
- Altera, APEX 20K Programmable Logic Device Family Data Sheet (VCCINT 1,8 V; "Power Sequencing & Hot Socketing"): https://www.rxelectronics.id/datasheet/19/EP20K160EQC240-3N.pdf
- Texas Instruments, TPS382x Voltage Monitor With Watchdog Timer (pinagem SOT-23-5, saídas ativo alto/baixo, atraso): https://www.ti.com/lit/gpn/TPS3828
- Clipe de teste JEDEC 132 pinos, modelo 5780 (variantes "pino 1 no centro" e "pino 1 no canto"): https://www.mouser.com/catalog/specsheets/d5780_2_02.pdf
- Fotos: `/mnt/user-data/uploads/4927f9db-image.jpg` e `208ae351-image.jpg` (IC76, resistores 2151/4751, laços); `16a938d3-image.jpg` (CPU, IC4, fila de passivos, APEX_PLL, IC73); `98adf11a-image.jpg` (IC57); `23c25509-image.png` (medidas).
- Mapas: `/home/claude/repo/hardware/maps/01_visao_geral.png`, `02_testpoints_tensao.png`, `03_J18_J19_IC76.png`; `/home/claude/agents/mapa_cpu/mapa_cpu_foto16a938d3_upright.png`.
- Trabalhos anteriores: `/home/claude/agents/placa/componentes.md`; `/home/claude/repo/analysis/links/05-boot-flash-reset-serial.md`; `/home/claude/repo/docs/pt-BR/hp815mfp-achados.md`; `/home/claude/agents/noite/12-pinagem-chicote.md`; `/home/claude/agents/noite/20-osciloscopio-partida.md`.
