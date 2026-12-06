# Tema 09 — Revisão dos dois conversores LM3150 (blocos B e C da psu-v2)

Data: 5/dez/2026. Base: `design/psu-v2/kicad/gen.py`, `README.md`, `psu-v2.pdf` (folhas B e C), netlist `psu-v2.net`.
Condição analisada: entrada de 24 V (janela de 20 a 28 V, que é a janela do LTC4365), saídas de 3,317 V e 5,265 V, 10 A cada.
Nada aqui foi montado nem medido.

## Resumo

1. **Erro grave de esquema**: os MOSFETs usam o símbolo `Q_NMOS_GDS` (pinos 1-2-3) com o footprint PowerPAK SO-8 (pads 1-3 = fonte, 4 = gate, 5 = dreno). Na placa, gate e dreno cairiam em pads de fonte. Nenhum conversor funcionaria. O mesmo erro existe em Q1, Q2 e Q30 (blocos A e E).
2. A frequência, o Ron, o tempo mínimo ligado e o tempo mínimo desligado estão **corretos** para 20–28 V (cerca de 250 kHz no 3,3 V e 260 kHz no 5,3 V).
3. Precisam mudar: **Cff** (560 pF → 150 pF no 3,3 V e 270 pF no 5,3 V), o **indutor do 3,3 V** (XAL1010-362 não existe), o **soft-start** (68 nF → 150 nF), a **especificação dos capacitores de saída** (ESR definido, 3 por saída) e o **amortecimento da entrada**.
4. **SI7478DP e SI7850DP originais estão praticamente sem estoque.** Proposta: CSD18563Q5A (TI) nas duas posições, com RLIM de 1,40 kΩ mantido.
5. O LM3150 tem referência de ±2 % na temperatura. Isso **não garante** a janela de 5,22–5,30 V do 5,3 V. É preciso usar resistores de 0,1 % e prever um ajuste fino.

## Achados

### A. Pinagem do LM3150 e dos MOSFETs

- **FATO**: a pinagem do LM3150 no esquema confere com o datasheet (1 VCC, 2 VIN, 3 EN, 4 FB, 5 e 9 SGND, 6 SS, 7 RON, 8 ILIM, 10 SW, 11 HG, 12 BST, 13 LG, 14 PGND, EP ligado ao SGND). Fonte: datasheet LM3150, SNVS561G, p. 3. A netlist confere com isso.
- **FATO (Erro 1)**: em `gen.py`, a função `NM()` usa `Device:Q_NMOS_GDS` (pino 1 = G, 2 = D, 3 = S) com o footprint `Package_SO:PowerPAK_SO-8_Single`. Nesse footprint do KiCad, os pads 1, 2 e 3 são a fonte, o pad 4 é o gate e o pad 5 é o dreno. Conferi no arquivo `.kicad_mod` e na pinagem dos datasheets (Si7478DP p. 1, Si7850DP p. 1, CSD18563Q5A p. 1). Na netlist, HG_A vai para o pino 1 do Q10, VBUS para o pino 2 e SW_A para o pino 3. Ou seja, os três sinais cairiam nos três pads de fonte, e os pads de gate e dreno ficariam soltos.
  - **Correção**: usar um símbolo com pinos 1–3 = S, 4 = G, 5 = D. A biblioteca oficial já tem: `Transistor_FET:Si7336ADP` (PowerPAK SO-8) e `Transistor_FET:BSC028N06LS3` (TDSON-8-1). Conferi os dois.
  - Afeta Q10, Q11, Q20 e Q21 (este tema). Afeta também Q1 e Q2 (bloco A) e Q30 (bloco E), que usam `TDSON-8-1` com o mesmo símbolo.
  - **DEDUÇÃO**: a verificação própria pela netlist citada no README ("nenhuma rede com um pino só") não pega esse tipo de erro. Vale incluir uma checagem que compare o número do pino com a função do pad.

### B. Ron, frequência, tempo mínimo ligado e desligado

Fórmulas do datasheet: tON = K·RON/VIN com K = 100 pC (eq. 1, p. 9). Para o RON, há a fórmula simples (eq. 2, p. 9) e a fórmula com correção, RON = (VOUT·VIN − VOUT)/(VIN·K·fS) + ROND, com ROND = −[(VIN − 1)(16,5·VIN + 100)] − 1000 (eq. 60 e 61, p. 20; exemplo nas eq. 26 a 31, p. 16).

| Saída | RON | VIN | fS (eq. 60/61) | tON = D/fS | tOFF | ΔIL |
|---|---|---|---|---|---|---|
| 3,317 V | 115 k | 20 / 24 / 28 V | 254 / 250 / 244 kHz | 654 / 554 / 486 ns | 3,3 / 3,5 / 3,6 µs | 3,0 / 3,2 / 3,3 A (3,6 µH) |
| 5,265 V | 182 k | 20 / 24 / 28 V | 262 / 260 / 256 kHz | 1006 / 845 / 734 ns | 2,8 / 3,0 / 3,2 µs | 3,2 / 3,4 / 3,6 A (4,7 µH) |

- **FATO**: o tempo mínimo ligado é de 200 ns típico, e o tempo mínimo desligado é de 370 ns típico e 525 ns máximo (p. 5). A regra do datasheet pede tOFF ≥ tOFF-MIN + 200 ns = 725 ns (eq. 22 e 23, p. 16; p. 20).
- **DEDUÇÃO**: as duas saídas passam com folga. O menor tON é de cerca de 490 ns (mais que 2× o mínimo), e o menor tOFF é de cerca de 2,8 µs (quase 4× os 725 ns). Na Figura 15 (p. 20), RON = 115 k e VOUT = 3,3 V pedem só cerca de 6 V na entrada.
- **FATO**: a placa de avaliação de 250 kHz (SNVA371, p. 1 e tabela 1 na p. 5) é especificada para entrada de 6 a 36 V. A janela de 20–28 V está dentro dela.
- **DEDUÇÃO**: o RON de 115 k está certo. O de 182 k dá cerca de 260 kHz, não 250 kHz. Isso não é erro. Para 250 kHz exatos, a eq. 60 dá 189 k (usar 191 k). Ponto a decidir: o requisito R-RIP-03 de `01-requirements.md` pede frequência de 300 kHz ou mais (SHOULD). Os 250 kHz desviam desse requisito. Se quiserem 300 kHz, a eq. 60 dá cerca de 93,1 k (3,3 V) e 154–158 k (5,3 V), mas aí indutor, Cout e Cff precisam ser refeitos. Minha sugestão é manter 250 kHz, que é o ponto testado pela TI.
- **DEDUÇÃO**: os dois conversores não são sincronizados (COT). Na entrada comum, vai aparecer um batimento de cerca de 10 kHz (|260 − 250| kHz). Isso não quebra nada, mas é mais um motivo para dar a cada conversor seus próprios capacitores de entrada, colados nele.

### C. Limite de corrente (ILIM, RLIM, Rdson do MOSFET de baixo, valor de vale)

- **FATO**: o limite atua no vale da corrente do indutor, medido no MOSFET de baixo. A relação é ICL = RLIM·ILIM-TH/RDS(ON), com IOCL = ICL + ΔIL/2 (eq. 6 a 8, p. 11). ILIM-TH = 75/85/95 µA, especificado **só a 25 °C** (p. 5). O ILIM-TH cresce 0,33 %/°C com a temperatura do CI (eq. 10, p. 11). A TI dimensiona com o RDS(ON) a 100 °C e com 75 µA (eq. 54, p. 18).
- **FATO**: Si7478DP: RDS(ON) máximo de 8,8 mΩ a 4,5 V e de 7,5 mΩ a 10 V. Curva típica de cerca de 6,8 mΩ a 6 V. Fator de temperatura de cerca de 1,38 a 100 °C (datasheet Vishay 72913, p. 2 e 3).
- **DEDUÇÃO**, com RLIM = 1,40 kΩ e o gate do MOSFET de baixo em cerca de 5,95 V (VCC, p. 5):
  - Pior caso baixo (MOSFET a 100 °C e no máximo, ILIM-TH mínimo, CI a 70 °C): vale de cerca de 10,2 A, ou seja, IOCL de cerca de 11,8 A.
  - Caso típico frio (25 °C): vale de cerca de 17,5 A, IOCL de cerca de 19 A e pico de cerca de 21 A.
  - O R-PROT-04 pede limite entre 12 e 14 A, e o R-I-01/02 pede 13 A por 100 ms. **Com medição pelo RDS(ON), essa janela não pode ser garantida**, porque a dispersão é de quase 2×. Isso é limitação do método, não erro de valor.
  - **Proposta**: manter 1,40 kΩ, que é o valor da placa de avaliação. Com o CSD18563Q5A no lugar do Si7478DP, a conta dá praticamente o mesmo resultado: vale mínimo de cerca de 10,2 A e típico frio de cerca de 19 A (RDS(ON) a 6 V de cerca de 6,3 mΩ a 25 °C e 11 mΩ a 125 °C, CSD18563Q5A p. 1 e 3). O valor fica em 1,40 kΩ. A ressalva é que a leitura das curvas é aproximada (**DEDUÇÃO**).
  - O indutor precisa de Isat de pelo menos cerca de 23 A (pico no caso frio). O XAL1010 atende (ver E).
- **NÃO VERIFICADO**: o comportamento do ILIM-TH abaixo de 25 °C e acima de 125 °C. O datasheet não dá limites fora de 25 °C.

### D. Soft-start

- **FATO**: tSS = 0,6 V·CSS/ISS, com ISS de 7,7 µA típico e faixa de 5,9 a 9,5 µA (eq. 11, p. 12; p. 5). O soft-start também precisa atender tSS ≥ VOUT·COUT/(IOCL − IOUT) (eq. 12, p. 12; exemplo nas eq. 56 e 57, p. 19). Em curto, se o FB ficar abaixo de 0,36 V quando o SS chegar a 0,7 V, o SS é descarregado e a partida recomeça (p. 12). Na partida, o CI trabalha em emulação de diodo, o que permite ligar com a saída já carregada (p. 12). Isso atende o R-RAMP-03.
- **DEDUÇÃO**: com CSS = 68 nF, tSS fica em 5,3 ms típico (4,3 a 6,9 ms). Isso atende os 2–20 ms do R-RAMP-01. Mas o R-RAMP-05 prevê até 4,7 mF de carga externa. Somada aos capacitores da placa, dá cerca de 5,1 mF. A eq. 12 exige então:
  - com 5 A de carga na partida e IOCL mínimo de 11,8 A: 2,6 ms (3,3 V) e 4,2 ms (5,3 V);
  - com 10 A: 11 ms e 18 ms.
  
  Com 68 nF, o caso de 5,3 V já fica no limite. Se a saída não acompanhar, o critério de 0,36 V/0,7 V pode prender o conversor num ciclo de religamento. É provável que seja justamente para evitar isso que a eq. 12 existe.
- **Proposta**: **CSS = 150 nF** (cerâmico, 16 V ou mais) nas duas saídas. Isso dá tSS de 11,7 ms típico (9,5 a 15,3 ms) e rampa de 10–90 % de cerca de 7,5 a 12 ms, ainda dentro dos 2–20 ms.
- **DEDUÇÃO** sobre a ordem de subida: com o mesmo CSS nas duas saídas e o pior descasamento de ISS (9,5 contra 5,9 µA), quando o 3,3 V chega ao valor final o 5,3 V está em cerca de 3,27 V. Isso ainda atende o R-SEQ-01 (5,3 V ≥ 3,3 V − 0,2 V).
- **NÃO VERIFICADO**: ligar os dois pinos SS juntos para forçar o rastreamento. O datasheet não descreve essa ligação.

### E. Indutores

- **FATO (Erro 3)**: a série XAL1010 da Coilcraft tem 3,3 µH e 4,7 µH, mas **não tem 3,6 µH** (site da Coilcraft, tabela de especificações). O "XAL1010-362" do esquema não existe.
- **FATO**: o SER2013-362ML da placa de avaliação (SNVA371, tabela 1, p. 5; também no datasheet, tabela 2, p. 22) tem outro tamanho. A JLCPCB lista esse indutor como 19,2 × 9,3 mm com 3 terminais. Não cabe no footprint `L_Coilcraft_XAL1010-XXX` que está no esquema. Estoque na JLCPCB: 0.
- **FATO**: XAL1010-332MED: 3,3 µH, DCR de 3,7 mΩ típico e 4,1 mΩ máximo, Isat de 27,4 A, Irms de 18,2 A (elevação de 20 °C). XAL1010-472MED: 4,7 µH, DCR de 5,2/5,7 mΩ, Isat de 25,4 A, Irms de 17,5 A (Coilcraft). Na JLCPCB/LCSC, em 5/dez/2026: C3911672 (332) com estoque de 428 e C19271849 (472) com estoque de 153.
- **DEDUÇÃO**: o nomograma (Figura 16, p. 21; ET pela eq. 62) dá ET de cerca de 11,7 V·µs (3,3 V) e 17,1 V·µs (5,3 V) a 10 A. Isso cai na região de cerca de 3,3 µH e 4,7 µH, respectivamente.
- **Proposta**:
  - 3,3 V: **XAL1010-332MED (3,3 µH)**. A ondulação fica em ΔIL de 3,3 a 3,6 A, ou seja, r de cerca de 0,35, dentro da faixa de 0,25 a 0,5 do datasheet (p. 16).
  - 5,3 V: **manter o XAL1010-472MED (4,7 µH)**, com r de cerca de 0,34.
  - Perda no cobre a 10 A: cerca de 0,4 W (3,3 V) e 0,57 W (5,3 V), pela DCR máxima.

### F. Capacitores de saída, ESR e Cff (ondulação emulada)

- **FATO**: o datasheet dá três regras. COmin = 70/(fS²·L) (eq. 63, p. 22). ESRmax = 80 mV·L·Af/ETmin e ESRmin ≥ 15 mV·L·Af/ETmax, com Af = 1 quando há Cff (eq. 64 e 65, p. 22). Cff = VOUT/(VIN-MIN·fS·ZFB), com ZFB = RFB1∥RFB2 (eq. 67 e 68, p. 23; exemplo na eq. 47, p. 17). Na p. 23, o datasheet também avisa que capacitores extras em paralelo não podem atenuar a ondulação da saída.

| | 3,3 V (3,3 µH) | 5,3 V (4,7 µH) |
|---|---|---|
| COmin (24 V) | 341 µF | 221 µF |
| Janela de ESR total | 4,2 a 24 mΩ | 4,1 a 24 mΩ |
| Cff pela eq. 68 com VIN-MIN = 20 V | 162 pF | 278 pF |
| Cff no esquema | 560 pF | 560 pF "(ajustar)" |

- **FATO (Erro 2)**: os 560 pF da placa de avaliação vêm da mesma fórmula com VIN-MIN = 6 V (dá cerca de 540 pF). Aqui o VIN mínimo é 20 V.
  - **Correção**: **150 pF C0G 50 V** no 3,3 V e **270 pF C0G 50 V** no 5,3 V. A placa de avaliação usa X7R (SNVA371, p. 5). Prefiro C0G, para o valor não variar.
  - **DEDUÇÃO**: o datasheet não diz o que acontece com um Cff maior. Por isso, deixar os pads livres para testar 150, 270 e 560 pF na bancada.
- **DEDUÇÃO (Erro 6)**: "220 µF polímero" sem ESR definido é arriscado. Um polímero de ESR muito baixo (por exemplo, 2 × 5 mΩ) ficaria abaixo do ESR mínimo. E com 2 peças de cerca de 15–18 mΩ, a ondulação seria de cerca de ΔIL × ESR ≈ 3,4 A × 8 mΩ ≈ 27–31 mV, no limite do R-RIP-01 (30 mV pico a pico).
  - **Proposta**: **3 capacitores por saída**.
  - 3,3 V: Panasonic 6TPE220MI (220 µF, 6,3 V, 18 mΩ; LCSC C129173, estoque de 3011).
  - 5,3 V: KEMET T520D227M010ATE018 (220 µF, 10 V, 18 mΩ; LCSC C116742, estoque de 397). Segunda opção: Panasonic 10TPE220ML (25 mΩ; C147767, estoque de 3964).
  - Com 3 peças: ESR total de cerca de 6 mΩ (dentro da janela), 660 µF (acima do COmin) e ondulação estimada em cerca de 21 mV + 3 mV.
  - Tensões: 3,3/6,3 V e 5,3/10 V ficam perto de 52 % da nominal, o que atende a regra de 90 % (p. 16).
- **DEDUÇÃO (Erro 11)**: no 5,3 V, o sensor remoto (R25/J7) leva o FBT, e junto com ele o Cff, para depois do chicote. A ondulação vista pelo FB passaria a depender da capacitância da placa do scanner (aviso da p. 23).
  - **Correção**: ligar o Cff direto na saída local (V5V3). Só o RFB2 deve passar pela opção remota. Também vale para o 3,3 V se um dia ganhar sensor remoto.

### G. Tolerância da tensão de saída (Erro 13)

- **FATO**: VFB = 0,588 / 0,600 / 0,612 V na faixa de −40 a 125 °C. A 25 °C, o datasheet dá só o valor típico (p. 5). O comparador de sobretensão interno atua em 0,69–0,748 V no FB e só corta o pulso (p. 5 e p. 10).
- **DEDUÇÃO**: contando só a referência, o 5,265 V pode ficar entre 5,16 e 5,37 V. Com resistores de 1 %, vai a 5,07–5,47 V. O 3,317 V fica entre 3,25 e 3,38 V (com 1 %: 3,20–3,44 V). O manual exige 5,3 V +0/−0,1 e 3,3 V ±0,1 (R-V-01/02). **O pior caso do datasheet não garante isso.** Mesmo com resistores de 0,1 %, o 5,3 V fica em 5,15–5,38 V.
- **Proposta**:
  - Divisores com resistores de 0,1 %.
  - Um resistor de ajuste fino DNP em paralelo com o RFB1, com faixa limitada pelo R-V-07.
  - Medir e ajustar cada placa na bancada, com o ponto de ajuste do 5,3 V em 5,25–5,27 V.
  - **NÃO VERIFICADO**: a dispersão real a 25 °C. Ela provavelmente é bem menor que ±2 %, mas o datasheet não informa.

### H. MOSFETs Si7850DP / Si7478DP e alternativas

- **FATO**:
  - Si7850DP: 60 V; RDS(ON) de 22 mΩ máximo a 10 V e 31 mΩ máximo a 4,5 V; Qg de 18 nC a 10 V; Qgd de 5,3 nC; platô de cerca de 3,8 V (Vishay 71625, p. 1–3).
  - Si7478DP: 60 V; 7,5/8,8 mΩ máximo; Qg de 105 nC típico a 10 V (cerca de 60 nC a 6 V pela curva); platô de cerca de 3,7 V (Vishay 72913, p. 2–3).
- **FATO**: regras do datasheet do LM3150:
  - VDS ≥ 1,2 × VIN, ou seja, 33,6 V para 28 V (p. 23). Os dois atendem.
  - Qg total ≤ IVCCL/fS = 65 mA/250 kHz = 260 nC (eq. 48, p. 17). Os dois juntos somam cerca de 70 nC. Atende.
  - Platô menor que VCC − 0,75 V, ou seja, 5,2 V (p. 18 e 23). Atende.
- **DEDUÇÃO**: a perda no MOSFET de cima, pela eq. 51 (p. 18), a 24 V e 10 A, é de cerca de 1,4 W no 3,3 V e 1,7 W no 5,3 V. A maior parte é perda de chaveamento (Qgd de 5,3 nC), e o gate é acionado com só cerca de 5 V, porque o diodo interno de boost perde 0,7 a 1 V (p. 6). Com os 58 °C/W do Si7850DP em placa de 1" (p. 1), a temperatura subiria cerca de 100 °C. Só funciona com muito cobre e vias, em placa de 4 camadas (a p. 18 do datasheet supõe cerca de 30 °C/W).
- **FATO (estoque JLCPCB/LCSC, 5/dez/2026)**:
  - Si7478DP-T1-E3 original: 3 unidades, cerca de US$ 3,92 (C506598).
  - Si7850DP Vishay original: não apareceu. Só cópias de outras marcas (TECH PUBLIC "SI7850DP" C18197826, MSKSEMI Si7850DP-MS C17702954), com especificações diferentes. **Não usar sem conferir o datasheet de cada uma.**
  - Numa busca rápida em lojas brasileiras, não achei nenhum dos dois (**NÃO VERIFICADO** com profundidade).
- **Proposta (Erro 4)**: trocar os dois.

| Posição | Peça | Dados (fonte) | Estoque JLCPCB/LCSC 5/dez/2026 |
|---|---|---|---|
| Cima e baixo (preferida) | **TI CSD18563Q5A** | 60 V; 8,6/10,8 mΩ a 4,5 V; 5,7/6,8 mΩ a 10 V; Qg de 7,3 nC a 4,5 V; Qgd de 2,9 nC; Vth de 2,0 V; mesma pinagem SON 5×6 (SLPS444C, p. 1 e 3) | C77239, 601 unidades, cerca de US$ 3,5 |
| Cima (segunda fonte) | **Infineon BSC100N06LS3 G** | 60 V; 11,8/17,9 mΩ a 4,5 V; Qg de 15 nC a 4,5 V; Qgd de 3 nC; platô de 4,0 V (datasheet rev. 2.4, p. 4) | C72767, 568 unidades, cerca de US$ 0,83 |
| Evitar | BSC028N06LS3 G | Fim de vida segundo a Infineon; Qg de 59 nC a 4,5 V | — |

- **DEDUÇÃO**: com o CSD18563Q5A em cima, a perda cai para cerca de 0,8 W. Com ele embaixo, a perda fica em cerca de 0,8 W, igual à do Si7478DP. A corrente de gate cai de cerca de 18 mA para cerca de 5 mA, e a dissipação do regulador interno de VCC a 24 V cai de cerca de 0,4 W para cerca de 0,1 W. O RLIM continua em 1,40 kΩ (ver C).
- Compra: só lojas no Brasil ou montagem pela PCBWay (que compra as peças). Os números da LCSC servem só como indicação de disponibilidade.

### I. Entrada, bootstrap, EN

- **FATO**: o datasheet pede CBYP de 0,1 µF junto ao VIN (p. 24), CVCC de 1 a 4,7 µF, CBST de 0,47 µF e CEN de 1 nF (p. 3 e p. 24). Pede também corrente RMS de entrada de cerca de 50 % da carga (p. 23) e um eletrolítico de amortecimento de cerca de 5× a capacitância cerâmica (p. 24; no exemplo, 100 µF para 2 × 10 µF, p. 18). A placa de avaliação de 250 kHz usa 2 × 56 µF eletrolítico + 0,47 µF (SNVA371, p. 5).
- **DEDUÇÃO**: CBYP, CVCC, CBST e CEN estão corretos. Falta indicar a tensão do CBST (16 V ou mais).
- **DEDUÇÃO (Erro 7)**: os 2 × 10 µF de 50 V em 1210 de cada conversor suportam a corrente RMS (cerca de 3,4 A no 3,3 V e 4,1 A no 5,3 V; a p. 18 dá cerca de 3 A por peça). Mas o único eletrolítico é o C2 (100 µF), dividido entre as duas saídas, contra cerca de 50 µF cerâmicos nominais.
  - **Proposta**: um eletrolítico de baixo ESR de 100 µF/50 V por conversor, junto dos cerâmicos dele, ou o C2 com 220 µF. Conferir a corrente de ondulação do eletrolítico escolhido.
- **DEDUÇÃO (Erro 9)**: SNVA371 (p. 3, seção 3.4) prevê um Schottky "Dbst" opcional, porque o diodo interno de boost perde até 1 V (datasheet, p. 6). O esquema não tem esse lugar.
  - **Proposta**: footprint DNP de Schottky (por exemplo, BAT54) entre VCC e BST nos dois conversores.
- **DEDUÇÃO (Erro 10)**: o EN fica solto (pull-up interno para o VIN, p. 13). Quando a trava 4013 dispara, ela só desliga o LTC4365. Os LM3150 continuam regulando com a energia dos capacitores do VBUS enquanto os resistores de descarga já estão ligados. Isso vai contra o espírito do R-SEQ-03 e do R-ACL-02.
  - **Proposta**: um AO3400A dreno aberto em cada EN, acionado pelo LATCH_Q (EN abaixo de 1,02 V desliga, p. 13), mantendo o CEN de 1 nF.

### J. O que está certo

- **FATO/DEDUÇÃO**: estão corretos o divisor de FB (eq. 5, p. 10), o RON do 3,3 V, os tempos mínimos, a tensão dos MOSFETs, o orçamento de carga de gate, o VIN dentro de 6–42 V (p. 4), o CVCC, o CEN, o CBYP e o CBST de 470 nF.

## O que isso muda para a CAMP

1. **Antes de qualquer layout**, corrigir o símbolo de todos os MOSFETs em PowerPAK/TDSON (Q10, Q11, Q20, Q21, Q1, Q2, Q30) para `Transistor_FET:Si7336ADP` ou `Transistor_FET:BSC028N06LS3`, conforme o footprint, e rodar o ERC no KiCad do Mac.
2. Em `gen.py`, alterar:
   - Cff: 150 pF C0G (bloco B) e 270 pF C0G (bloco C);
   - CSS: 150 nF;
   - L1: XAL1010-332MED;
   - Q10/Q11/Q20/Q21: CSD18563Q5A;
   - RLIM: 1,40 kΩ (manter);
   - Cout: 3 × 6TPE220MI (B) e 3 × T520D227M010ATE018 (C);
   - um eletrolítico de 100 µF/50 V por conversor;
   - Dbst DNP;
   - EN ligado à trava;
   - Cff ligado na saída local.
3. Divisores de FB com 0,1 % e ajuste fino DNP. Na bancada, medir cada saída e ajustar o 5,3 V para 5,25–5,27 V.
4. Atualizar o README: o limite de corrente real fica entre cerca de 12 e 19 A. A janela de 12–14 A do R-PROT-04 não é possível só com medição pelo RDS(ON).
5. Bancada (OD-8): medir a rampa com a carga capacitiva real, a ondulação com o método da Mean Well e a temperatura dos MOSFETs a 10 A, e testar Cff de 150/270/560 pF.
6. Decidir se aceitam os 250 kHz, que desviam do R-RIP-03 (300 kHz ou mais).

## Fontes

- TI, LM3150 datasheet, SNVS561G (set/2015): https://www.ti.com/lit/ds/symlink/lm3150.pdf — p. 3 (pinos), 4 (máximos), 5–6 (características), 9–13 (funcionamento, eq. 1–12), 16–19 (exemplo, eq. 16–58), 20–24 (guia, eq. 59–73), 25–26 (layout).
- TI, AN-1900 LM3150 Evaluation Boards, SNVA371D (mai/2013): https://www.ti.com/lit/an/snva371/snva371.pdf — p. 1 (faixas), p. 3 (seções 3.3 e 3.4), p. 5 (tabela 1, 250 kHz), p. 9 (esquema).
- Vishay, Si7478DP, doc. 72913 rev. D: https://www.vishay.com/docs/72913/si7478dp.pdf
- Vishay, Si7850DP, doc. 71625 rev. E (cópia RS): https://docs.rs-online.com/8362/0900766b814ae4aa.pdf
- TI, CSD18563Q5A, SLPS444C: https://www.ti.com/lit/ds/symlink/csd18563q5a.pdf
- Infineon, BSC100N06LS3 G rev. 2.4: https://www.infineon.com/assets/row/public/documents/24/49/infineon-bsc100n06ls3-g-datasheet-en.pdf
- Infineon, página do BSC028N06LS3 G (aviso de fim de vida): https://www.infineon.com/part/BSC028N06LS3-G
- Coilcraft, série XAL1010: https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xal/xal1010/
- Estoques e preços (JLCPCB/LCSC, consultados em 5/dez/2026): C48112 (LM3150MHX/NOPB, 4912 un.), C1519420 (LM3150MH/NOPB, 103 un.), C506598, C18197826, C17702954, C77239, C72767, C3911672, C19271849, C129173, C116742, C147767 — páginas em https://jlcpcb.com/partdetail/…
- Repositório: `design/psu-v2/kicad/gen.py`, `README.md`, `psu-v2.net`, `psu-v2-bom.csv`, `design/psu-v2/01-requirements.md`; footprints do KiCad em `/usr/share/kicad/footprints/Package_SO.pretty/PowerPAK_SO-8_Single.kicad_mod` e `Package_TO_SOT_SMD.pretty/TDSON-8-1.kicad_mod`.
