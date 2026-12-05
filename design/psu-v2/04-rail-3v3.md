# Fonte v2, documento 04: o trilho de 3,3 V (teto de 10 A) e a saída protegida para a placa de interface

English version: [04-rail-3v3.en.md](04-rail-3v3.en.md)

Versão 0.1, 5 dez. 2026. Proposta de projeto: não montada, não simulada, não medida.

## Resumo (pt-BR)

- Recomendação: **ADI LT8648S** (Silent Switcher 2, entrada de 3 a 42 V, 15 A, soft-start por capacitor, PG, EN de precisão, compensação externa), a 400 kHz, com indutor de 2,2 µH, 4 × 47 µF + 2 × 100 µF cerâmicos + 330 µF de polímero. Funciona igual com barramento de 12 V ou de 24 V; com 24 V a perda sobe de cerca de 1,8 W para 2,7 W a 10 A.
- Por que não o TI LM61495 (mais barato e com estoque na LCSC): partida fixa de 2,2 ms (fora dos 5 a 20 ms pedidos e insuficiente para 4,7 mF na carga) e 10 A sem margem. Ele fica como plano B, se o trilho de 5,3 V usar a família TI.
- Comunalidade: o datasheet do LT8648S traz um projeto de 5 V/15 A, então o **mesmo CI** pode servir 3,3 V e 5,3 V (sincronizados em 180° pelo CLKOUT). Isso depende da escolha do outro agente.
- Preço: na LCSC o LT8648S está caro e com pouco estoque (US$ 47 a 60); o preço de lista da ADI é US$ 8,19 (1k). Comprar via DigiKey/Mouser ou consignar à PCBWay (estoque não verificado).
- Proteção em dois níveis: o TPS3702 (preciso, lento, 3,51 a 3,58 V) desliga o EN; o comparador TLV3201 + referência LM4040 (40 ns, 3,60 a 3,61 V) aciona um crowbar MOSFET e uma trava que mantém o conversor desligado até religar o barramento.
- Saída protegida para a placa de interface (FireWire): **fusível eletrônico TPS259470A** (28 mΩ, limite de 2 A, OVLO em 3,49 V, bloqueio de corrente reversa, partida em ~3,5 ms) + ferrite e cerâmicos. O polyfuse foi descartado: lento, sem OVP e queda de até 80 mV.
- Conflitos a decidir: o 01-requirements pede OVP de 3,70 a 3,90 V e margem de 5 % entre ajuste e OVP; isso não cabe junto com "OVP abaixo de 3,6 V" e ajuste de ±5 %. Aqui o ajuste ficou em 3,15 a 3,39 V.

## 0. Rótulos, fontes e conflitos

- **VERIFICADO**: lido na página indicada (datasheet ou página de produto do fabricante; "listagem" significa a página de peças da LCSC/JLCPCB, que é dado de distribuidor, não do fabricante).
- **NÃO VERIFICADO**: não lido em página aberta (memória, prática comum ou página não aberta).
- **DEDUÇÃO**: cálculo ou julgamento de engenharia meu a partir de dados VERIFICADOS. Toda a aritmética é mostrada.

Chave das fontes (todas abertas em 5 dez. 2026):

| Chave | Documento | URL |
|---|---|---|
| S1 | Datasheet do LT8648S/LT8648SP, Rev E | https://www.analog.com/media/en/technical-documentation/data-sheets/lt8648s.pdf |
| S2 | Página de produto do LT8648S (status, preço de lista) | https://www.analog.com/en/products/lt8648s.html |
| S3 | Datasheet do LM62460/LM61480/LM61495, Rev A (SNVSBZ4A) | https://www.ti.com/lit/ds/symlink/lm61495.pdf |
| S4 | Página de produto do LM61495 | https://www.ti.com/product/LM61495 |
| S5 | Página de produto do TPSM63610 | https://www.ti.com/product/TPSM63610 |
| S6 | Datasheet do ISL8215M | https://www.mouser.com/datasheet/2/698/REN_isl8215m_DST_20170620-1529275.pdf |
| S7 | Lista de módulos de potência step-down da MPS | https://www.monolithicpower.com/en/products/power-management/power-modules/step-down.html |
| S8 | Datasheet do fusível eletrônico TPS25947xx, Rev C | https://www.ti.com/lit/ds/symlink/tps25947.pdf |
| S9 | Datasheet do TPS3702, Rev A | https://www.ti.com/lit/ds/symlink/tps3702.pdf |
| S10 | Datasheet do comparador TLV320x, Rev C | https://www.ti.com/lit/ds/symlink/tlv3201.pdf |
| Lxx | Listagens LCSC/JLCPCB: URL por peça no BOM (seção 7) | jlcpcb.com/partdetail/... |

Ressalva sobre a extração de texto: S1, S3, S6 e S8 foram lidos com uma ferramenta de PDF para texto. Algumas tabelas saíram com colunas embaralhadas; onde isso importa, há um aviso.

**Conflitos com `01-requirements.md` (a decidir pelo coordenador/dono):**

1. Brief da tarefa: OVP "abaixo de cerca de 3,6 V". Tabela R-PROT-01 do `01-requirements`: disparo do OVP de 3,3 V em 3,70 a 3,90 V. Este projeto segue o brief (OV lenta em 3,51 a 3,58 V, crowbar em 3,60 a 3,61 V). Passar para 3,70 a 3,90 V só muda dois valores de resistor (seção 5.10).
2. O R-V-07 pede 5 % entre o topo da faixa de ajuste e o mínimo do OVP. Com OVP mínimo de 3,51 V, a margem de 5 % coloca o topo do ajuste em 3,34 V. Com ajuste de ±5 %, o topo seria 3,465 V, acima do OVP e da tolerância do manual (3,40 V). Este projeto ajusta de 3,15 a 3,39 V nominal (pior caso 3,10 a 3,42 V), deixando 2,7 % até o mínimo do OVP. DEDUÇÃO.
3. O R-PROT-04 pede limite de sobrecorrente em 120 a 140 % do teto (12 a 14 A). O limite da chave superior do LT8648S é de 24 a 34 A (S1, VERIFICADO), então o CI não consegue fornecê-lo. A seção 5.13 lista opções.

## 1. O que o trilho precisa fazer (recapitulação)

| Item | Valor | Base |
|---|---|---|
| Entrada | Barramento de 24 V (provisório, o `02-acdc-front-end` escolheu 24 V) ou 12 V | Tarefa; doc 02 |
| Saída | 3,30 V, ±0,1 V na placa; janela-alvo de 3,26 a 3,34 V | Tarefa; R-V-01 |
| Ajuste | cerca de ±5 % pedido; limitado aqui a 3,15 a 3,39 V (conflito 2) | Tarefa; R-V-07 |
| Corrente | teto contínuo de 10 A, 13 A por 100 ms na partida | Tarefa; R-I-01 |
| Ripple | ≤ 33 mVpp com banda de 20 MHz (tarefa); ≤ 30 mVpp (R-RIP-01) | |
| Partida | Monotônica, 5 a 20 ms; segura com pré-polarização; carga externa de até 4,7 mF | Tarefa; R-RAMP-03/05 |
| Carga leve | PWM forçado, sem burst | R-I-06 |
| Sinais | EN, PG; OVP abaixo de cerca de 3,6 V | Tarefa |
| Cargas | Placa principal do SUC (lógica, SRAM, E/S FLEX/APEX), placas de câmera, placa de interface (TSB43AA82, cabo separado de 4 fios) | Tarefa; tabela do doc 01 |

## 2. Comparação de candidatos

Pesos usados: (a) funciona com **ambos** os barramentos, 12 V e 24 V; (b) 10 A contínuos com margem e sem ventilação forçada; (c) soft-start ajustável, EN, PG; (d) silencioso (PLL); (e) montagem na PCBWay; (f) preço e estoque; (g) comunalidade de família com o trilho de 5,3 V.

| | **ADI LT8648S** | TI LM61495 | TI TPSM63610 (módulo) | TI LM5146 (controlador) | TI TPS56C215 | Renesas ISL8215M (módulo) |
|---|---|---|---|---|---|---|
| Faixa de entrada | 3 a 42 V (S1, VERIFICADO) | 3 a 36 V, 42 V transitório; 3,7 V para partir (S3, VERIFICADO) | 3 a 36 V (S5, VERIFICADO) | 5,5 a 100 V (listagem L-LM5146, VERIFICADO na listagem) | 4,5 a 17 V (listagem, VERIFICADO na listagem). **Só barramento de 12 V** | 7 a 42 V (S6, VERIFICADO) |
| Corrente | 15 A (S1) | 10 A (S3) | **8 A**, 10 A de pico (S5) | definida pelos FETs externos | 12 A (listagem) | 15 A (S6) |
| Encapsulamento / montagem | LQFN de 36 terminais 7 × 4 mm, footprint QFN, pads expostos (S1) | VQFN-HR 16, 4,5 × 3,5 mm, flancos molháveis (S3) | B3QFN-22 6,5 × 7,5 × 4 mm (S5; listagem) | VQFN-20 3,5 × 4,5 + 2 FETs (listagem) | VQFN-HR 18, 3,5 × 3,5 (listagem) | HDA-22 19 × 13 × 5,3 mm (S6) |
| Soft-start | Pino SS, 2 µA num capacitor (S1) | **Fixo** 1,7 a 2,7 ms (S3) | não conferido (NÃO VERIFICADO) | ajustável (listagem) | ajustável (listagem) | Pino SS/TRK, 2 µA; 1,5 ms se aberto (S6) |
| PG / EN | Janela de PG ±7,75 %; EN/UV 0,98 V subindo (S1) | Janela de RESET (PG) 94 %/112 %; EN de precisão 1,263 V (S3) | PG, EN (S5) | PG, EN (listagem) | PG, EN (listagem) | PGOOD ±12,5 %, EN (S6) |
| Compensação | RC externo no VC (S1) | Interna (S3) | Interna (NÃO VERIFICADO) | Externa (NÃO VERIFICADO) | Interna D-CAP3 (NÃO VERIFICADO) | Pino COMP externo (tabela de pinos do S6) |
| Sensoriamento remoto | Não | Não | Não | Não (NÃO VERIFICADO) | Não (NÃO VERIFICADO) | Pino RS (S6, VERIFICADO) |
| Dados térmicos | θJA 15 °C/W na placa de demonstração, 26 °C/W JEDEC (S1) | θJA 21,6 °C/W na EVM, 51,3 JEDEC (S3) | não lido | espalhado pelos FETs | não lido | θJA 11,7 °C/W (S6) |
| Eficiência 3,3 V / 10 A | 94,8 % a 12 V, 92,5 % a 24 V (curva do S1, ver nota) | Só curvas de saída de 5 V lidas: 93,2 % a 13,5 V, 92,4 % a 24 V, 10 A (S3) | não lido | depende dos FETs | não lido | não lido |
| LCSC (1 pç, 5 dez. 2026) | US$ 59,60, 13 em estoque (EV); JV US$ 14,40, estoque 0 (listagem) | US$ 5,40, 127 em estoque (listagem) | US$ 13,08, 631 em estoque (listagem) | US$ 3,96, 198 em estoque (listagem) | US$ 1,24, 1047 em estoque (listagem) | US$ 48,05, estoque 0, não comprável (listagem) |
| Preço do fabricante | US$ 8,19 a 1k (S2) | US$ 6,78 (1-99), 3,685 (1k+) (S4) | não lido | não lido | não lido | não lido |
| Mouser / DigiKey | NÃO VERIFICADO (não aberto) | NÃO VERIFICADO | NÃO VERIFICADO | NÃO VERIFICADO | NÃO VERIFICADO | NÃO VERIFICADO |
| Ciclo de vida | PRODUCTION (S2) | ACTIVE (S4) | ACTIVE na página da família (S5) | NÃO VERIFICADO | NÃO VERIFICADO | NÃO VERIFICADO |
| Veredito | **Recomendado** | Plano B (família TI) | Corrente baixa demais para teto de 10 A | Funciona, mais peças, maior risco de layout | Só se barramento = 12 V | Grande, sem estoque na LCSC |

Nota sobre o número de eficiência do S1: a tabela "Efficiency at 3.3VOUT" foi lida com as colunas de 12 V e 24 V plausíveis e a coluna de 36 V implausível (embaralhamento da extração), e a frequência de chaveamento dessa curva não apareceu na extração. Considere os números de 12 V e 24 V como VERIFICADOS com essa ressalva.

Outros examinados e deixados de lado:

- **ADI LT8640S** (6 A) e **LT8645S** (8 A, 65 V): mesma família Silent Switcher, corrente baixa demais para um teto de 10 A (LT8640S 6 A; LT8645S 8 A; listagens L-LT8640S, L-LT8645S, VERIFICADO na listagem). Se o agente do 5,3 V escolher um deles, o LT8648S é o membro da família que cobre 10 A com o mesmo estilo de projeto.
- **ADI LTM4641** µModule: 4,5 a 38 V, 10 A, saída de 0,6 a 6 V, BGA-144 15 × 15 × 5 mm, US$ 112,50 na LCSC (listagem L-LTM4641, VERIFICADO na listagem). BGA e preço o descartam.
- **MPS**: o único módulo de 36 V / 10 A da lista (MPM3519) está marcado como PRE-RELEASE; o MPM3685 (15 A, soft-start configurável, sensoriamento remoto diferencial) é limitado a 16 V de entrada (S7, VERIFICADO). O MPM3685 só é atraente se o barramento for de 12 V.
- **TI LM61495 com um truque externo de soft-start** (capacitor de VOUT para FB): possível, mas dá uma cauda exponencial e interage com a malha e com as reinicializações em hiccup. Não recomendado. DEDUÇÃO.

## 3. Recomendação e lógica de comunalidade do BOM

**Usar um LT8648SEV#PBF por trilho de 10 A, a 400 kHz, em modo contínuo forçado, com compensação externa.**

Razões:

1. Mesmo circuito com barramento de 12 V ou de 24 V (3 a 42 V, S1). Tempo mínimo ligado de 25 ns típ. / 40 ns máx. (S1) contra 312 ns necessários em 26,4 V (seção 5.1).
2. Especificação de 15 A contra teto de 10 A: um terço de margem, e a folga de partida de 13 A do R-I-01 fica dentro da especificação.
3. O pino SS dá uma rampa monotônica e ajustável (S1: a saída acompanha a tensão de SS, o capacitor de SS é descarregado com EN em nível baixo, UVLO ou desligamento térmico). Durante o soft-start o FCM fica desabilitado e não se permite corrente negativa no indutor (S1), o que dá o comportamento com pré-polarização que o R-RAMP-03 pede.
4. O Silent Switcher 2, com capacitores de entrada e de boost internos (S1), mantém a malha quente dentro do encapsulamento: o menor ruído de alta frequência entre os candidatos para o PLL do FireWire. DEDUÇÃO a partir da descrição da arquitetura no S1.
5. FCM selecionável (SYNC/MODE flutuando, S1); o espalhamento espectral pode ficar desligado (a modulação triangular de ~3 kHz dele, S1, acrescentaria uma componente de baixa frequência; DEDUÇÃO de que é melhor desligado para o PLL).
6. O CLKOUT fornece um clock defasado de 180° em FCM (S1): se o trilho de 5,3 V usar o mesmo CI, o pino SYNC dele recebe esse clock, e os dois conversores intercalam e compartilham uma frequência (sem produtos de batimento). DEDUÇÃO.
7. O próprio S1 traz um projeto de referência de 5 V / 15 A a 400 kHz (Figura 9) ao lado do de 3,3 V / 15 A (Figura 10), então **um único tipo de CI pode cobrir 3,3 V e 5,3 V**. VERIFICADO que as figuras existem; a adequação para 5,3 V cabe ao documento do 5,3 V confirmar.

Resultados de comunalidade:

| Escolha do agente do 5,3 V | O que este documento faz |
|---|---|
| LT8648S | CI, indutor, capacitores e estilo de compensação idênticos. Melhor caso. |
| LT8640S / LT8645S | Mesma família e estilo de projeto; manter o LT8648S aqui (eles não chegam a 10 A). |
| LM61495 (TI) | O coordenador decide: aceitar duas famílias ou usar o plano B (seção 9) e aceitar a partida fixa de 2,2 ms. |
| TPSM63610 / outro módulo TI | 8 A não basta para o teto deste trilho. O plano B (LM61495) é compatível pino a pino com LM61480/LM62460 (S3), então a mesma família de footprint pode ser compartilhada. |
| LM5146 | O LM5146 também atende este trilho, mas precisa de dois FETs e compensação em modo tensão; não detalhado aqui. |

Compras: estoque e preço das peças ADI na LCSC são ruins (seção 2). Comprar da ADI, DigiKey ou Mouser e deixar a PCBWay comprar de lá ou consignar as peças (NÃO VERIFICADO: o estoque nesses distribuidores não foi conferido). As peças TI e os passivos são baratos e têm estoque na LCSC.

## 4. Diagrama de blocos (seção de 3,3 V da PCB)

```
 BUS (12 or 24 V) ──F1 7 A──┬── Cin ── U1 LT8648S ── L1 2.2 µH ──┬── Cout ──┬── 3V3_MAIN → CN3 (+3.3 V pins)
                            │         EN/UV ← divider + EN_ALL     │          │
                            │         SS ← Css 33 nF               │          ├── U5 TPS259470A eFuse ── FB1 ── 3V3_IF → J_IF (interface lead)
                            │         PG → PG_3V3                  │          │
                            │                                      │          ├── U2 TPS3702CX33 (slow OV) ─→ EN low + FAULT
                            │                                      │          ├── U3 TLV3201 + U4 LM4040 (fast OV) ─→ Q1 crowbar
                            └── latch (Q2/Q3/Q4) ←──────────────────┘          └── trim + optional remote sense to FB
```

(Legenda: BUS = barramento; divider = divisor; interface lead = cabo da interface; slow/fast OV = OV lenta/rápida; latch = trava; trim + optional remote sense to FB = ajuste + sensoriamento remoto opcional no FB.)

## 5. Projeto detalhado (LT8648S)

### 5.1 Pontos de operação e frequência de chaveamento

RT para 400 kHz: o S1 dá RT = 44,8/fSW(MHz) − 5,9 (kΩ) → 44,8/0,4 − 5,9 = 106,1 kΩ; a Tabela 1 do S1 lista 105 kΩ para 0,4 MHz. **RT = 105 kΩ 1 %.** Fórmula e tabela VERIFICADAS, escolha por DEDUÇÃO.

Ciclo de trabalho e tempo ligado (D ideal = VOUT/VIN):

| VIN | D | tON = D/fSW |
|---|---|---|
| 10,8 V (12 V −10 %) | 0,306 | 764 ns |
| 12 V | 0,275 | 687 ns |
| 21,6 V (24 V −10 %) | 0,153 | 382 ns |
| 24 V | 0,137 | 344 ns |
| 26,4 V (24 V +10 %) | 0,125 | 312 ns |

- Maior frequência permitida (S1 eq. 3): fSW(MAX) = (VOUT + VSW(BOT)) / (tON(MIN) · (VIN − VSW(TOP) + VSW(BOT))) = 3,37 / (40 ns × (26,4 − 0,18 + 0,07)) = 3,37 / 1,05 µs = **3,2 MHz** em 26,4 V. 400 kHz está muito abaixo. DEDUÇÃO.
- Menor VIN sem ciclos pulados (S1 eq. 4, tOFF(MIN) = 100 ns máx.): (3,37)/(1 − 0,4 MHz × 100 ns) − 0,07 + 0,18 = 3,37/0,96 + 0,11 = **3,62 V**. Qualquer afundamento do barramento até poucos volts ainda regula. DEDUÇÃO.
- Por que 400 kHz e não 1 a 2 MHz: as curvas de 12 V → 3,3 V do S1 dão 95,3 % (400 kHz), 94,0 % (1 MHz), 90,7 % (2 MHz) a 10 A (VERIFICADO, S1 "12VIN to 3.3VOUT Efficiency vs Frequency"). A diferença de perda a 2 MHz (2,2 W contra 1,2 W com 12 V na entrada) não é aceitável sem ventilação forçada. DEDUÇÃO.

### 5.2 Indutor

Fórmula de primeira escolha do S1 (eq. 5): L = (VOUT + VSW(BOT))/fSW(MHz) × 0,2 = 3,37/0,4 × 0,2 = 1,69 µH. O próprio projeto de 3,3 V / 400 kHz do S1 usa 2,2 µH (Figura 10, Tabela 2). **L = 2,2 µH.** DEDUÇÃO.

Ripple (S1 eq. 8): ΔIL = VOUT/(L·fSW) · (1 − VOUT/VIN(MAX)); VOUT/(L·fSW) = 3,3/(2,2 µH × 400 kHz) = 3,75 A.

| Barramento | VIN(MAX) usado | ΔIL | IL(PEAK) a 10 A = 10 + ΔIL/2 |
|---|---|---|---|
| 12 V | 13,2 V | 3,75 × 0,75 = 2,81 A | 11,4 A |
| 24 V | 26,4 V | 3,75 × 0,875 = 3,28 A | 11,6 A |

ΔIL é de 28 a 33 % de 10 A. Corrente máxima de saída (S1 eq. 7) = ILIM − ΔIL/2, com ILIM de pelo menos 24 A em ciclo de trabalho alto e 30 A típ. em ciclo baixo (S1): ≥ 22 A, muito acima do necessário. DEDUÇÃO.

Seleção (DCR abaixo de 4 mΩ é a orientação do S1 para eficiência; ISAT acima de IL(PEAK)):

| | Bourns **SRP1265A-2R2M** (principal) | Coilcraft XAL7070-222MEC (alternativa, menor) |
|---|---|---|
| L | 2,2 µH ±20 % | 2,2 µH ±20 % |
| ISAT / IRMS | 37 A / 22 A | 19,6 A / 17,8 A |
| DCR | 4,2 mΩ | 6,33 mΩ |
| Tamanho | 13,5 × 12,5 mm | 7,2 × 7,5 mm |
| Fonte | listagem L-SRP1265A, VERIFICADO na listagem | listagem L-XAL7070, VERIFICADO na listagem |

Perda no cobre a 10 A: IRMS = √(10² + ΔIL²/12) = √(100 + 3,23²/12) = √100,87 = 10,04 A; P = 10,04² × 4,2 mΩ = **0,42 W** (SRP1265A) ou × 6,33 mΩ = 0,64 W (XAL7070). A 4 A: IRMS = √(16 + 0,87) = 4,11 A → 0,07 W / 0,11 W. Perda no núcleo não calculada (NÃO VERIFICADO; são necessárias as calculadoras dos fabricantes). DEDUÇÃO.

O R-DER pede ISAT ≥ 1,3 × o ajuste do limite de corrente. Com um limite interno de 24 a 34 A, isso exigiria ≥ 44 A. O S1 afirma que a peça tolera operar com o indutor saturado durante sobrecarga ou curto-circuito, graças à arquitetura de modo corrente de pico (VERIFICADO, S1 "Inductor Selection"). Aceitar o SRP1265A de 37 A e registrar o desvio. DEDUÇÃO.

### 5.3 Capacitores de saída e ripple

Banco escolhido (colocado no conversor, antes do CN3):

- 4 × 47 µF 10 V X7R 1210 (Murata GRM32ER71A476KE15L)
- 2 × 100 µF 6,3 V X7S 1210 (Murata GRM32EC70J107ME15L)
- 1 × 330 µF 6,3 V tântalo-polímero, ESR de 18 mΩ a 100 kHz (Panasonic 6TPE330MIL)
- 2 × 100 nF 0603 junto aos pinos do conector de saída

A redução por polarização DC em 3,3 V não está nas listagens. Suposto: 47 µF/10 V mantém cerca de 60 % (28 µF), 100 µF/6,3 V mantém cerca de 45 % (45 µF). NÃO VERIFICADO; conferir no Murata SimSurfing antes de comprar. C cerâmico efetivo = 4 × 28 + 2 × 45 = 202 µF.

Ripple em 24 V (pior ΔIL, 3,28 A):
- Capacitivo: ΔIL/(8 · fSW · C) = 3,28/(8 × 400 kHz × 202 µF) = 3,28/646 = **5,1 mV**.
- ESR: 6 cerâmicos de cerca de 2 a 4 mΩ cada em paralelo ≈ 0,6 mΩ (valor NÃO VERIFICADO) → 3,28 × 0,6 mΩ = **2,0 mV**.
- Soma de cerca de 7 mVpp mais os picos das bordas de chaveamento. Com a malha quente dentro do encapsulamento (S1), uma estimativa de **≤ 15 mVpp** no ponto de teste é razoável, contra os limites de 33 mVpp (tarefa) e 30 mVpp (R-RIP-01). DEDUÇÃO, precisa ser medido.

Em 12 V: ΔIL de 2,81 A → 4,3 mV + 1,7 mV, menor ainda.

Por que o polímero: ele acrescenta capacitância de volume para degraus de carga, e sua ESR amortece a ressonância formada pela indutância do chicote e pela capacitância da própria placa do scanner (até 4,7 mF, suposto pelo R-RAMP-05). DEDUÇÃO.

### 5.4 Capacitores de entrada

Corrente RMS em Cin: ICIN = IOUT · √(D(1−D)), com D = VOUT/(VIN·η):

| Barramento | η (curva do S1) | D | ICIN(RMS) a 10 A | Corrente do barramento a 10 A |
|---|---|---|---|---|
| 12 V | 94,8 % | 0,29 | 10 × √(0,29 × 0,71) = **4,54 A** | 33/0,948/12 = **2,90 A** |
| 24 V | 92,5 % | 0,149 | 10 × √(0,149 × 0,851) = **3,56 A** | 33/0,925/24 = **1,49 A** |

Banco: 4 × 10 µF 50 V X7R 1210 (Murata GRM32ER71H106KA12L) + 2 × 100 nF 50 V 0603 como COPT1/COPT2, um de cada lado do encapsulamento, como pede o S1 (dois capacitores < 1 µF junto aos pinos VIN mais um ≥ 10 µF próximo; VERIFICADO, S1 "Low EMI PCB Layout"). A tensão de 50 V serve para os dois barramentos.

Ripple de entrada com 14 µF efetivos supostos (4 × 10 µF com polarização de 24 V, cerca de 35 %, NÃO VERIFICADO): ΔVIN = IOUT·D(1−D)/(fSW·C) = 10 × 0,127/(400 kHz × 14 µF) = **0,23 V** em 24 V; 10 × 0,206/(5,6) = **0,37 V** em 12 V. Aceitável para o conversor; um eletrolítico de volume no barramento (documento do estágio de entrada) cuida das frequências mais baixas. DEDUÇÃO.

Divisão da corrente de ripple: 4,54 A em 4 peças 1210 X7R em paralelo dá cerca de 1,1 A cada. As especificações da Murata para isso não foram lidas (NÃO VERIFICADO). Em 12 V, acrescentar um quinto 10 µF se a verificação de autoaquecimento falhar.

Filtro de entrada opcional: a versão EMI do S1 usa uma ferrite no caminho de VIN (o texto da Figura 10 mostra "FB1 BEAD"). Deixar um footprint de 0 Ω/ferrite em série de F1 para Cin. DEDUÇÃO.

### 5.5 Divisor de realimentação e ajuste (3,3 V)

S1: FB regula em 0,600 V; 0,598 a 0,602 V a 25 °C e 0,594 a 0,604 V na faixa de temperatura (VERIFICADO). Corrente de entrada do FB ±20 nA (VERIFICADO). Os projetos do S1 usam R1 = 100 kΩ (VERIFICADO, nota da Tabela 2).

VOUT = 0,6 V × (1 + RTOP/RBOT).

- RTOP = 100 kΩ (fixo).
- RBOT = 21,5 kΩ fixo + trimpot de 2 kΩ (Bourns 3214W-1-202E, 5 voltas) ligado como reostato em série.

| Trimpot | RBOT | VOUT |
|---|---|---|
| 0 Ω | 21,5 kΩ | 0,6 × (1 + 4,651) = **3,391 V** |
| 1 kΩ (meio) | 22,5 kΩ | 0,6 × 5,444 = **3,267 V** |
| 2 kΩ | 23,5 kΩ | 0,6 × 5,255 = **3,153 V** |

Ajustar em 3,30 V com cerca de 0,73 kΩ (RBOT = 100k/(3,3/0,6 − 1) = 22,22 kΩ). Pior caso, VREF em 0,604 V e resistores a 0,1 %: extremo superior 0,604 × (1 + 100/21,5 × 1,002) = **3,419 V**. Extremo inferior com VREF de 0,594 V e o trimpot em +10 % (2,2 kΩ): 0,594 × (1 + 100/23,7) = 3,100 V. DEDUÇÃO.

- Usar resistores de filme fino de 0,1 % e 25 ppm/°C para RTOP e para o de 21,5 kΩ. O erro de razão fica em ±0,2 % × 0,819 = ±0,16 % de VOUT; com VREF de ±1 %, uma placa sem ajuste fica em 3,26 a 3,34 V. Com peças de 1 %, o erro de razão seria de ±1,64 %, 3,21 a 3,39 V. DEDUÇÃO. (MPN de 0,1 % não verificado nesta rodada; qualquer peça 0603 de filme fino 0,1 %/25 ppm.)
- Falha segura: o trimpot fica na perna inferior, ligado de forma que um cursor solto dê a resistência **máxima** (cursor ligado ao extremo que não é o do RBOT fixo). Uma perna inferior aberta leva VOUT para baixo, não para cima. DEDUÇÃO.
- Capacitor de avanço de fase CPL em paralelo com RTOP: o S1 pede um (4,7 a 47 pF) e usa 33 pF em 3,3 V/400 kHz (VERIFICADO). Zero em 1/(2π × 100 kΩ × 33 pF) = 48 kHz. DEDUÇÃO.
- Footprint para injeção na malha: um resistor de 0 Ω (montado) / 20 Ω (para medir o Bode) entre a saída e o topo do RTOP. DEDUÇÃO.

### 5.6 Soft-start (5 a 20 ms)

S1: pull-up interno de 2 µA no SS (1,94 a 1,99 µA na faixa de temperatura, na curva típica); FB segue SS até SS chegar a cerca de 1 V; a curva medida dá FB = 0,18/0,37/0,51/0,59/0,60 V para SS = 0,2/0,4/0,6/0,8/1,0 V (VERIFICADO). SS é puxado ao terra por um FET interno de 200 Ω em desligamento e em falhas (VERIFICADO).

Com **CSS = 33 nF** (Samsung CL10B333KB8NNNC):
- SS chega a 0,6 V após 33 nF × 0,6 V / 2 µA = 9,9 ms (saída em cerca de 0,51/0,60 = 85 %).
- 90 % de VOUT (FB 0,54 V, SS ≈ 0,67 V): 33 nF × 0,67/2 µA = **11,1 ms**.
- 10 % de VOUT (SS ≈ 0,07 V): 1,2 ms. Subida de 10 a 90 % ≈ **9,9 ms**; regulação plena com SS = 1 V após 16,5 ms.
- Corrente de inrush numa carga externa de 4,7 mF: C · ΔV/Δt = 4,7 mF × (0,8 × 3,3 V)/9,9 ms = **1,25 A** além da carga. Nos ~0,5 mF do próprio conversor: 0,19 A. DEDUÇÃO.

Alternativas: 22 nF dá 90 % em 7,4 ms; 47 nF dá 15,7 ms. Ambos dentro de 5 a 20 ms. DEDUÇÃO.

Sequenciamento com os outros trilhos (R-SEQ-01): se 5,3 V e 12 V também usarem conversores com pino SS e o mesmo CSS, todos os pinos FB seguem a mesma forma de rampa, então cada trilho sobe proporcionalmente ao seu ponto de ajuste e o 5,3 V fica acima do 3,3 V o tempo todo. Outra opção é ligar os pinos SS juntos com um único capacitor dimensionado para a soma das correntes de pull-up (o S1 permite acionar o SS externamente para rastreamento, VERIFICADO). DEDUÇÃO.

### 5.7 Compensação

Dados do S1 (VERIFICADO, Electrical Characteristics): gm do amplificador de erro = 1,45 mS típ. (1,1 a 1,8), ganho de VC para corrente da chave de 18 A/V, ganho do amplificador de erro de 600 V/V. Tabela 2 do S1 para 3,3 V/400 kHz com 3 × 47 µF: RC = 6,65 kΩ, CC = 820 pF, CPL = 33 pF.

Este projeto tem mais capacitância de saída (202 µF cerâmicos mais o polímero de 330 µF). C efetivo perto do cruzamento suposto em **420 µF** (cerâmicos mais parte do polímero; o polímero é limitado pela ESR acima de 1/(2π × 18 mΩ × 330 µF) = 27 kHz). DEDUÇÃO.

Cruzamento para um buck em modo corrente: fC ≈ gm · RC · GCS · (VREF/VOUT) / (2π · COUT).
- fC alvo = 25 kHz (fSW/16): RC = 2π · 25 kHz · 420 µF / (1,45 mS × 18 × 0,1818) = 65,97/4,745 m = 13,9 kΩ → **RC = 13,7 kΩ** (conferência: fC = 1,45 m × 13,7 k × 18 × 0,1818 / (2π × 420 µ) = 24,6 kHz).
- Polo da carga a 10 A: 1/(2π × 0,33 Ω × 420 µF) = 1,15 kHz. Colocar o zero do compensador entre isso e fC/5: CC = 1/(2π × 13,7 kΩ × 3 kHz) = 3,87 nF → **CC = 3,9 nF** (fZ = 2,98 kHz).
- Polo de alta frequência CF de VC para GND: **47 pF** (polo em 1/(2π × 13,7 k × 47 p) = 247 kHz, cerca de fSW/2), filtra o ruído de chaveamento no VC.
- CPL = 33 pF, como acima.
- Estimativa de degrau de carga (degrau de 50 %, 5 A): ΔV ≈ ΔI/(2π · fC · C) = 5/(2π × 25 kHz × 420 µF) = **76 mV**, dentro da janela dinâmica de 3,20 a 3,40 V (R-V-05) a partir de 3,30 V. DEDUÇÃO.

Manter footprints para que o conjunto da Tabela 2 do S1 (6,65 kΩ / 820 pF) possa ser montado se o polímero ficar de fora. **Verificar com o modelo LTspice e um Bode em bancada antes de liberar** (disponibilidade do modelo NÃO VERIFICADA). Note que, com o banco maior, o zero da Tabela 2 do S1 (29 kHz) ficaria acima do novo cruzamento (12 kHz) e custaria margem de fase; por isso os valores foram recalculados. DEDUÇÃO.

### 5.8 Pinos EN/UV, PG e de modo

- **EN/UV**: limiar de 0,98 V subindo, 0,94 V descendo (texto do pino no S1; tabela EC 0,93 a 1,03 V, VERIFICADO). Divisor a partir do barramento, RBOT = 10,0 kΩ:
  - Barramento de 24 V: RTOP = 182 kΩ → liga em 0,98 × (1 + 18,2) = **18,8 V** (17,9 a 19,8 V com a dispersão do limiar), desliga em 0,94 × 19,2 = 18,0 V.
  - Barramento de 12 V: RTOP = 86,6 kΩ → liga em 0,98 × 9,66 = **9,47 V** (8,98 a 9,95 V), desliga em 9,08 V.
  - Essa é a **única** diferença de BOM entre barramentos neste trilho (um resistor). DEDUÇÃO.
  - O nó EN é um OU por fio com: EN_ALL (dreno aberto do sequenciador da placa), a saída OV do U2 e o transistor de trava Q4 (seção 5.10). Qualquer um deles puxa o EN para baixo.
- **PG**: dreno aberto, baixo até FB entrar em ±7,75 % (janela de 6 a 9,5 %); também baixo quando EN/UV está baixo, VIN ou INTVCC estão baixos demais ou em desligamento térmico; válido acima de VIN = 3 V; resistência de pull-down de até 2 kΩ (S1, VERIFICADO). Janela em 3,30 V: 3,044 V e 3,556 V nominais. Pull-up de 10 kΩ para 3V3_MAIN (ou para o trilho do supervisor). PG_3V3 também aciona o enable do fusível eletrônico (seção 6).
- **SYNC/MODE**: deixar flutuando para FCM (fuga < 1 µA exigida, S1). Ou acionar pelo CLKOUT do conversor de 5,3 V (o modo sincronizado também é FCM, S1). Não ligar em nível alto (isso seleciona o espalhamento espectral, S1).
- **BIAS**: ligar em VOUT (S1: para saídas de 3,3 V a 25 V) com 100 nF local.
- **INTVCC**: 1 µF X7R para GND, sem carga externa (S1). **BST**: deixar flutuando (S1, o capacitor de boost é interno).
- **CLKOUT**: levar a um jumper de 0 Ω para o SYNC do conversor de 5,3 V; caso contrário, deixar flutuando (S1).

### 5.9 Eficiência e térmica a 10 A e 4 A

Eficiência pela "Efficiency at 3.3VOUT" do S1 (VERIFICADO com a ressalva da seção 2): 12 V: 94,8 % a 10 A, 95,5 % a 4 A; 24 V: 92,5 % a 10 A, 90,5 % a 4 A.

Perda P = POUT × (1/η − 1):

| Caso | POUT | η | Perda total | Cobre do indutor (5.2) | CI + resto (diferença) |
|---|---|---|---|---|---|
| 24 V, 10 A | 33 W | 92,5 % | 33 × 0,0811 = **2,68 W** | 0,42 W | cerca de 2,26 W |
| 24 V, 4 A | 13,2 W | 90,5 % | 13,2 × 0,105 = **1,39 W** | 0,07 W | cerca de 1,32 W |
| 12 V, 10 A | 33 W | 94,8 % | 33 × 0,0549 = **1,81 W** | 0,42 W | cerca de 1,39 W |
| 12 V, 4 A | 13,2 W | 95,5 % | 13,2 × 0,0471 = **0,62 W** | 0,07 W | cerca de 0,55 W |

A curva do S1 foi levantada com o indutor da própria ADI, então a divisão é aproximada. DEDUÇÃO.

Temperatura de junção, usando θJA de 15 °C/W (placa de demonstração do S1) a 26 °C/W (placa JEDEC, S1) e ambiente de 50 °C no compartimento da fonte (suposto, NÃO VERIFICADO):
- 24 V, 10 A: 2,26 W × 15 a 26 °C/W = elevação de 34 a 59 °C → **TJ de 84 a 109 °C** (grau E especificado de −40 a 125 °C, tabela de pedido do S1).
- 12 V, 10 A: 1,39 W → elevação de 21 a 36 °C → TJ de 71 a 86 °C.
- 4 A, qualquer barramento: elevação abaixo de 35 °C.

Conferência com a Figura 8 do S1 (elevação da temperatura do encapsulamento, placa de demonstração, 400 kHz, 2,2 µH; tensão de saída não informada na extração): 24 V: 32 °C a 9 A, 45 °C a 12 A → cerca de 36 °C a 10 A e cerca de 20 °C a 4 A por interpolação; 12 V: 21 °C a 9 A, 34 °C a 12 A → cerca de 25 °C a 10 A e cerca de 8 °C a 4 A. Pontos VERIFICADOS, interpolação por DEDUÇÃO.

Conclusão: operar com resfriamento por convecção no teto de 10 A é plausível numa placa de 4 camadas com cobre externo de 2 oz e um campo de vias sob os pads expostos; 24 V custa cerca de 0,9 W a mais que 12 V a 10 A. A carga real deve ser menor (doc 01, R-BUS-02). DEDUÇÃO.

### 5.10 Proteção de sobretensão (dois níveis mais trava)

Por que dois níveis: uma falha de regulação (divisor defeituoso, trimpot que escorrega) pede um desligamento preciso e suave; uma chave superior em curto coloca o barramento no trilho e pede um crowbar em microssegundos (R-PROT-03). O TPS3702 tem atraso de propagação de alto para baixo de 19 µs típ. (S9, VERIFICADO), lento demais para o segundo caso: com alguns A/µs de corrente de falha em cerca de 0,5 mF, o trilho pode subir volts em dezenas de µs (DEDUÇÃO). Daí um comparador de 40 ns para o crowbar (S10, VERIFICADO).

**Nível 1, lento e preciso: U2 TPS3702CX33DDCR.**
- Fatos (S9, VERIFICADO): VDD de 2 a 18 V; entrada SENSE separada; precisão de limiar de ±0,9 % na faixa de temperatura (±0,25 % típ.); opção "C" = janela de ±4 % com SET alto (±9 % com SET baixo); histerese de 0,55 % típ.; saídas OV e UV em dreno aberto; corrente de entrada do SENSE de 1 µA típ., 1,5 µA máx. a 5 V; tpd(HL) de 19 µs típ.
- Com SET alto, o limiar de OV no SENSE é 3,3 × 1,04 = 3,432 V. Isso colidiria com a faixa de ajuste, então o SENSE é alimentado por um pequeno divisor: Ra = 3,32 kΩ (superior), Rb = 100 kΩ (inferior), 1 %.
  - Disparo em VOUT = 3,432 × (1 + 3,32/100) = **3,546 V**.
  - Faixa: 3,432 × 0,991 × 1,0332 = 3,514 V até 3,432 × 1,009 × 1,0332 + 1,5 µA × 3,32 kΩ = 3,583 V → **3,51 a 3,58 V**. DEDUÇÃO.
  - A saída UV fica então em 3,168 × 1,0332 = 3,27 V e **não é usada** (deixar desconectada; o PG do U1 faz o papel de UV).
- VDD a partir de 3V3_MAIN por 100 Ω com 100 nF. A saída OV vai para alta impedância abaixo do UVLO de VDD (S9, VERIFICADO, nota 3), que é o sentido seguro.
- Saída OV → nó EN/UV do U1 (parada imediata, capacitor de SS descarregado) e → linha FAULT_3V3 para o supervisor. Sozinha, não trava.

**Nível 2, crowbar rápido: U3 TLV3201AIDBVR + U4 LM4040A25IDBZR + Q1 CSD17575Q3.**
- TLV3201 (S10, VERIFICADO): atraso de propagação de 40 ns, saída push-pull, alimentação de 2,7 a 5,5 V.
- LM4040A25 (listagem L-LM4040A25, VERIFICADO na listagem): referência shunt de 2,5 V, ±0,1 %, corrente mínima de catodo de 45 µA.
- CSD17575Q3 (listagem L-CSD17575Q3, VERIFICADO na listagem): MOSFET N de 30 V, 1,9 mΩ com VGS de 10 V, VGS(th) de 1,4 V, 60 A, 23 nC a 4,5 V, 3,3 × 3,3 mm.
- Alimentação: U3 e U4 funcionam a partir de um trilho auxiliar de 5 V que sobe antes do 3,3 V (definido no documento do sequenciador). Razão: abaixo de 2,7 V a saída do comparador não é especificada (o S10 dá 2,7 V de mínimo), e um comparador alimentado pelo trilho que ele vigia poderia dar um pulso espúrio durante a rampa. Se não existir trilho auxiliar, alimentar o U3 a partir de 3V3_MAIN e aceitar que um pulso espúrio na partida terá de ser descartado na bancada. DEDUÇÃO.
- Referência: U4 a partir do trilho auxiliar de 5 V por 4,7 kΩ → (5 − 2,5)/4,7 k = 0,53 mA. DEDUÇÃO.
- Divisor no IN+: 4,42 kΩ (superior) / 10,0 kΩ (inferior), 0,1 %, mais 100 pF para o terra (τ = 3,07 kΩ × 100 pF = 0,3 µs, para ignorar picos do tipo ESD).
  - Disparo: 2,5 × (1 + 0,442) = **3,605 V**. Com referência de ±0,1 %, resistores de ±0,1 % e offset de 1 mV (listagem, ÷0,69 no divisor): **3,60 a 3,61 V**. DEDUÇÃO.
  - Margem até o máximo do nível 1 (3,583 V): ≥ 15 mV, então desvios de regulação disparam primeiro o nível 1. DEDUÇÃO.
- Saída → 10 Ω → portão do Q1 (pull-down de portão de 10 kΩ). Com acionamento de 5 V, o Q1 fica bem saturado (RDS(on) a 4,5 V não lido, NÃO VERIFICADO). Dreno do Q1 em 3V3_MAIN junto aos capacitores de saída, fonte para o terra de potência com retorno curto e largo.
- O Q1 precisa sobreviver até o elemento de entrada abrir. Sua energia é a carga dos capacitores de saída mais a corrente de falha até F1 ou o limite da fonte do barramento agir. Com 20 A em cerca de 3 mΩ, a dissipação é de 1,2 W durante o evento (DEDUÇÃO). Conferir a curva de SOA no datasheet da TI (não aberto; NÃO VERIFICADO).

**Trava (mantém o U1 desligado após um evento de crowbar até o barramento ser religado).**
- Q2 MMBT3904 (NPN) + Q3 MMBT3906 (PNP) como um tiristor de dois transistores alimentado a partir do barramento por 47 kΩ: corrente de manutenção de (24 − 1,4)/47 k = 0,48 mA em 24 V, (12 − 1,4)/47 k = 0,23 mA em 12 V. Resistores base-emissor de 10 kΩ (Q2) e 47 kΩ (Q3) contra disparo por ruído. Disparo: saída do U3 → 4,7 kΩ → base do Q2. O Q4 MMBT3904, acionado pela trava, puxa o EN/UV para baixo e também aciona o FAULT_3V3. VCEO do MMBT3904/3906 de 40 V (listagens, VERIFICADO na listagem), adequado a um barramento de 24 V.
- Rearme: retirada da alimentação do barramento ou uma entrada RESET_LATCH vinda do supervisor (transistor opcional entre base e emissor do Q2). DEDUÇÃO; simular antes do layout.
- Se o supervisor da placa já trava todos os trilhos em FAULT (R-PROT-04), a trava local pode ficar sem montar.

**Elemento de entrada.** F1 = Littelfuse 0451007.MRL, 7 A, 125 V DC, capacidade de interrupção de 50 A, I²t de fusão de 10,32 A²s (listagem L-0451007, VERIFICADO na listagem). Corrente normal do barramento de 2,90 A (12 V) ou 1,49 A (24 V) com 10 A na saída (seção 5.4). Se o F1 de fato abre durante um evento de crowbar depende de quanta corrente a unidade AC-DC fornece antes de a proteção dela agir (doc 02: sobrecarga em corrente constante, 105 a 140 %). Quem garante a interrupção é o fusível eletrônico ou a chave de barramento do estágio de entrada (R-PROT-03). Com barramento de 24 V, uma especificação menor (4 a 5 A) abriria mais rápido; não verificado aqui. DEDUÇÃO.

Para passar à faixa do 01-requirements (3,70 a 3,90 V): usar Ra = 9,09 kΩ no U2 (3,432 × 1,0909 = 3,744 V) e mudar o divisor do crowbar para 5,49 k/10 k (2,5 × 1,549 = 3,87 V). DEDUÇÃO.

### 5.11 Sensoriamento remoto

O LT8648S não tem entrada de sensoriamento diferencial. Opções, em ordem de preferência:

1. **Padrão, sensoriamento local** (jumper de 0 Ω JP1 dos capacitores de saída até o topo do RTOP). Compensar com o ajuste a queda medida no chicote (o doc 07 §2, passo 7, mede isso). O doc 07 estima cerca de 0,2 V de queda no caminho do 5,3 V a 5 A em 1 m de AWG 18 com contatos (DEDUÇÃO lá).
2. **Sensoriamento remoto só do positivo**: retirar o JP1, montar um resistor de reserva de 100 Ω da saída local até o topo do RTOP, montar o JP2 (0 Ω) até um pino SENSE+ num conector de 2 pinos ligado ao laço de teste "+3" do SUC. Os 100 Ω contra 100 kΩ deslocam VOUT em 0,1 %. Isso corrige a queda no fio de alimentação, mas **não** a queda no fio de retorno. DEDUÇÃO.
   - Não levar a base do RBOT a um terra remoto: isso piora o erro. Com um offset de terra remoto VG, a tensão diferencial regulada passa a ser 3,3 V − VG × (RTOP + RBOT)/RBOT = 3,3 V − 5,5 × VG. DEDUÇÃO (álgebra no divisor).
   - Modo de falha: um fio de sensoriamento em curto com o terra leva o conversor à saída máxima. O nível 1 e o crowbar medem o trilho **local**, então eles pegam isso; por isso o OVP precisa continuar com sensoriamento local (também dito no doc 07).
3. **Sensoriamento diferencial verdadeiro**: footprint para um amplificador de diferença de ganho unitário cuja saída alimenta o RTOP, com a faixa de correção limitada a cerca de +150 mV. Peça não selecionada (precisa de um amp-op rail-to-rail de precisão e resistores de 0,1 %). DEDUÇÃO.

### 5.12 Ruído de alta frequência e o PLL do FireWire

- FCM, 400 kHz fixos, espalhamento espectral desligado, opcionalmente sincronizado com o trilho de 5,3 V: toda a energia de chaveamento fica nos harmônicos de 400 kHz (DEDUÇÃO). As frequências do cristal e do PLL do TSB43AA82 não foram lidas aqui (NÃO VERIFICADO); conferir que nenhum harmônico baixo de 400 kHz (ou da frequência do trilho de 5,3 V) cai sobre elas.
- O cabo da interface recebe um pós-filtro próprio depois do fusível eletrônico (seção 6).
- O ponto de teste de +3,3 V e o método de medição de ripple seguem o R-TP-01 (ponta e anel da ponta de prova sobre o capacitor de saída).

### 5.13 Sobrecorrente (lacuna em relação ao R-PROT-04)

O LT8648S limita a corrente de pico da chave em 24 a 34 A (S1), sem temporizador de hiccup. Opções para atender a um limite de 12 a 14 A:

- um shunt de 4 terminais de 1 mΩ no caminho de 3V3_MAIN (também necessário para o R-TP-03) com amplificador de sensoriamento de corrente e comparador para o EN_ALL através de um temporizador de ≥ 200 ms (peça não selecionada);
- ou aceitar o limite interno mais o F1 e o fusível eletrônico do estágio de entrada, e registrar o desvio nos requisitos.

DEDUÇÃO; decisão do coordenador.

## 6. Saída protegida de 3,3 V para a placa de interface (J_IF)

Contexto: no chicote original, o cabo de 4 fios da placa de interface (até o IMD J2, 2 × 2) deriva do chicote principal perto do J18 (doc 07 §1, VERIFICADO lá pelo desenho do manual + fotos). Uma saída protegida separada significa um **novo cabo curto** de um novo conector de placa J_IF até o IMD J2 (tipo Mini-Fit Jr 2 × 2, segundo o doc 07). Esse cabo provavelmente também leva 5,3 V (doc 07, DEDUÇÃO lá); o lado de 5,3 V pertence ao documento do 5,3 V.

### 6.1 Fusível eletrônico vs. polyfuse

| | **Fusível eletrônico TI TPS259470ARPWR** | Polyfuse Bourns MF-MSMF200-2 | Fusível comum |
|---|---|---|---|
| Resistência série | 28,2 mΩ típ. a 25 °C, 45 mΩ máx. na faixa de temperatura (S8) | 20 mΩ mín. inicial, 80 mΩ máx. após disparo (listagem) | baixa |
| Queda a 1 A | 28 a 45 mV | 20 a 80 mV | pequena |
| Limite de corrente | ajustável de 0,5 a 6 A, ±10 % acima de 1 A (S8) | manutenção 2 A / disparo 4 A, tempo de disparo não informado na listagem | atua uma vez |
| Resposta | acomodação do limite de corrente de 400 µs após o temporizador (S8, t_LIM) | lenta (classe de segundos, NÃO VERIFICADO) | depende |
| Sobretensão | desconexão por OVLO ajustável (S8) | nenhuma | nenhuma |
| Corrente reversa | bloqueada ("true reverse current blocking", título do S8) | conduz | conduz |
| Partida suave | capacitor de dVdt (S8) | nenhuma | nenhuma |
| Sinal de falha | FLT em dreno aberto (S8) | nenhum | nenhum |
| Tensão nominal | 2,7 a 23 V (S8) | 8 V máx. (listagem) | |
| Preço / estoque (LCSC) | US$ 1,38, 7651 em estoque (listagem) | US$ 0,06, 5721 em estoque (listagem) | |

**Escolha: fusível eletrônico TPS259470A.** Ele limita um curto no cabo sem perturbar o trilho de 10 A, desconecta o PHY se o 3V3_MAIN entrar em sobretensão (um terceiro caminho de OV independente para a carga mais sensível), bloqueia a realimentação reversa vinda da placa de interface durante o desligamento (preocupação do R-SEQ-03), sobe sua saída devagar e informa falhas. O polyfuse é mais barato, mas lento, não dá proteção de OV, e sua resistência após o disparo consumiria o orçamento de ±0,1 V. DEDUÇÃO.

Escolha da variante (S8 Device Comparison, VERIFICADO): 470A = OVLO ajustável, limite de corrente ativo, saída FLT, religamento automático. 474L = OVLO ajustável, disjuntor (resposta de 2 µs após o temporizador), saída PG, desligamento com trava. Usar o **TPS259470ARPWR**; alternativa compatível em footprint: **TPS259474LRPWR**, se for preferido um disjuntor com trava (LCSC US$ 1,30, 2540 em estoque, listagem). Não usar o TPS259472x aqui: seu grampo fixo de 3,8 V (3,65 a 4,10 V, S8) fica acima do alvo de 3,6 V e ele exige VIN abaixo do grampo.

### 6.2 Projeto do fusível eletrônico

Todos os limiares do S8 (VERIFICADO): EN/UVLO subindo 1,20 V (1,183 a 1,223), descendo 1,09 V; OVLO subindo 1,20 V (1,183 a 1,223), descendo 1,09 V; programação do ILIM R_ILM = 3334/I_LIM (Ω, A), valores de tabela 3,32 kΩ → 1,007 A (0,85 a 1,15 A), 1,65 kΩ → 2,03 A (1,80 a 2,20 A); disparo rápido em 201 % do ILIM; UVP de IN em 2,53 V subindo; pull-up do ITIMER em 2,57 V por 15 kΩ, corrente de descarga de 1,8 µA (1,2 a 2,5 µA), limiar ΔV de 1,51 V (1,286 a 1,741 V); dVdt de 1800 pF → subida de 0,87 V/ms com 2,7 V na entrada, 1,09 V/ms com 12 V.

- **Limite de corrente**: a corrente da placa de interface é desconhecida (OD-1). Começar com **R_ILM = 1,65 kΩ** → 2,03 A (1,80 a 2,20 A). Se a corrente medida ficar abaixo de 0,5 A, trocar para 3,32 kΩ → 1,0 A. DEDUÇÃO.
- **OVLO** (divisor a partir de IN): RTOP 19,1 kΩ, RBOT 10,0 kΩ → 1,20 × 2,91 = **3,49 V** (3,44 a 3,56 V). O disparo mais baixo, 3,44 V, fica acima do maior ponto de ajuste que a placa deve ver em serviço (limite de 3,40 V do manual). DEDUÇÃO.
- **Enable**: EN/UVLO acionado pelo PG_3V3 (com pull-up de 10 kΩ para 3V3_MAIN). A saída da interface só parte depois que o trilho principal está na janela de PG, e então sobe pelo seu próprio dVdt. DEDUÇÃO.
- **Partida**: CdVdt = 1,8 nF. Com 3,3 V na entrada, a taxa de subida fica entre os 0,87 V/ms (2,7 V) e os 1,09 V/ms (12 V) do S8, cerca de 0,9 V/ms → 3,3 V em cerca de **3,7 ms**. Para 100 µF supostos na placa de interface: 100 µF × 0,9 V/ms = 0,09 A de inrush. DEDUÇÃO.
- **ITIMER**: 4,7 nF → tempo de mascaramento ≈ C × ΔV/I = 4,7 nF × 1,51 V / 1,8 µA = **3,9 ms** (faixa de 2,4 a 6,8 ms com os limites do S8). Deixa os capacitores da própria placa de interface carregarem sem disparar. A fórmula é minha leitura dos parâmetros do S8, DEDUÇÃO.
- **FLT**: dreno aberto para o barramento FAULT do supervisor (pull-up lá).
- **Queda**: a 1 A, 28 a 45 mV (fusível eletrônico) + 38 mΩ × 1 A = 38 mV (DCR da ferrite, listagem) = 66 a 83 mV. Com 3,30 V no 3V3_MAIN, a placa de interface vê cerca de 3,22 a 3,23 V antes da queda no chicote. Isso só fica dentro de 3,3 V ±0,1 V se o cabo for curto e a corrente bem abaixo de 1 A. Se o OD-1 mostrar mais corrente, trocar a ferrite por uma peça de DCR menor ou subir o ponto de ajuste principal para 3,34 V. DEDUÇÃO.

### 6.3 Pós-filtro para o PHY

Depois do fusível eletrônico: ferrite Murata BLM31KN601SN1L (600 Ω a 100 MHz, 2,9 A, DCR de 38 mΩ, 1206; listagem, VERIFICADO na listagem) e depois 22 µF 10 V X7R 1206 (GRM31CR71A226KE15L) + 100 nF no J_IF. Uma ferrite mais um cerâmico podem formar um LC subamortecido em algumas dezenas de kHz: medir a resposta ao degrau; se oscilar, acrescentar na saída um eletrolítico ou polímero com pequena resistência série. Impedância da ferrite com polarização DC não lida (NÃO VERIFICADO). DEDUÇÃO.

## 7. Lista de materiais (trilho de 3,3 V + saída da interface)

Preços: preço de compra LCSC/JLCPCB para 1 peça em 5 dez. 2026 (listagem). URL da "listagem" = onde o MPN foi visto. Resistores comuns: só o 0603WAF1003T5E (100 kΩ, 1 %) foi aberto; os outros valores são da mesma série Uni-Royal 0603WAF, com códigos exatos NÃO VERIFICADOS.

| Ref. | Qtd. | Função | MPN (fabricante) | LCSC | Preço / estoque | Listagem / datasheet | Alternativa |
|---|---|---|---|---|---|---|---|
| U1 | 1 | Buck, 15 A | **LT8648SEV#PBF** (ADI) | C2840907 | US$ 59,60 / 13 (lista ADI US$ 8,19 a 1k, S2) | https://jlcpcb.com/partdetail/AnalogDevices-LT8648SEVPBF/C2840907 ; S1 | LT8648SJV#PBF (C7458523, US$ 14,40, estoque 0), LT8648SHV#PBF (C5370224); plano B LM61495RPHR (seção 9) |
| L1 | 1 | 2,2 µH, 37 A de saturação, 4,2 mΩ | **SRP1265A-2R2M** (Bourns) | C2831487 | US$ 1,24 / 247 | https://jlcpcb.com/partdetail/BOURNS-SRP1265A2R2M/C2831487 ; https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2110190930_BOURNS-SRP1265A-2R2M_C2831487.pdf | XAL7070-222MEC (Coilcraft, C3911470, US$ 8,19 / 271) |
| C1-C4 | 4 | Cin 10 µF 50 V X7R 1210 | GRM32ER71H106KA12L (Murata) | C77102 | US$ 0,29 / 108 218 | https://jlcpcb.com/partdetail/MurataElectronics-GRM32ER71H106KA12L/C77102 | qualquer 10 µF 50 V X7R 1210 |
| C5, C6 | 2 | COPT1/2 100 nF 50 V 0603 | CL10B104KB8NNNC (Samsung) | C1591 | US$ 0,006 / 2,5 M | https://jlcpcb.com/partdetail/1943-CL10B104KB8NNNC/C1591 | |
| C7-C10 | 4 | Cout 47 µF 10 V X7R 1210 | GRM32ER71A476KE15L (Murata) | C84494 | US$ 0,83 / 656 | https://jlcpcb.com/partdetail/MurataElectronics-GRM32ER71A476KE15L/C84494 | |
| C11, C12 | 2 | Cout 100 µF 6,3 V X7S 1210 | GRM32EC70J107ME15L (Murata) | C393041 | US$ 0,48 / 12 513 | https://jlcpcb.com/partdetail/370488-GRM32EC70J107ME15L/C393041 | |
| C13 | 1 | Volume 330 µF 6,3 V polímero, 18 mΩ | 6TPE330MIL (Panasonic) | C134173 | US$ 1,46 / 1531 | https://jlcpcb.com/partdetail/PANASONIC-6TPE330MIL/C134173 | |
| C14, C15 | 2 | 100 nF nos pinos do CN3; desacoplamento do BIAS | CL10B104KB8NNNC | C1591 | como acima | como acima | |
| C16 | 1 | INTVCC 1 µF 50 V 0805 | FCC0805B105K500FT (FOJAN) | C5137478 | US$ 0,016 / 820 109 | https://jlcpcb.com/partdetail/FOJAN-FCC0805B105K500FT/C5137478 | |
| C17 | 1 | CSS 33 nF | CL10B333KB8NNNC (Samsung) | C21117 | US$ 0,013 / 608 110 (básica) | https://jlcpcb.com/partdetail/21829-CL10B333KB8NNNC/C21117 | 22 nF ou 47 nF (5.6) |
| C18 | 1 | CC 3,9 nF | CL10B392KB8NNNC (Samsung) | C170145 | US$ 0,011 / **8** | https://jlcpcb.com/partdetail/181530-CL10B392KB8NNNC/C170145 | qualquer 3,9 nF X7R/C0G 0603 |
| C19 | 1 | CPL 33 pF C0G | FCC0603N330J500CT (FOJAN) | C5137624 | US$ 0,004 / 627 117 | https://jlcpcb.com/partdetail/FOJAN-FCC0603N330J500CT/C5137624 | |
| C20 | 1 | CF 47 pF C0G | FCC0603N470J500CT (FOJAN) | C5137501 | US$ 0,005 / 276 135 | https://jlcpcb.com/partdetail/FOJAN-FCC0603N470J500CT/C5137501 | |
| R1 | 1 | RTOP 100 kΩ 0,1 % | filme fino 0,1 %, 25 ppm (MPN não verificado) | | | | 0603WAF1003T5E (1 %, C25803) só se houver ajuste |
| R2 | 1 | RBOT fixo 21,5 kΩ 0,1 % | filme fino 0,1 % (MPN não verificado) | | | | |
| RV1 | 1 | Trimpot 2 kΩ, 5 voltas | 3214W-1-202E (Bourns) | C780199 | US$ 1,88 / 254 | https://jlcpcb.com/partdetail/BOURNS-3214W_1202E/C780199 | 3214W-1-502E (5 kΩ, C780196) com um resistor de 2,2 kΩ em paralelo |
| R3 | 1 | RT 105 kΩ 1 % | série 0603WAF (código NÃO VERIFICADO) | | | | |
| R4 | 1 | RC 13,7 kΩ 1 % | série 0603WAF | | | | 6,65 kΩ se o polímero for omitido |
| R5, R6 | 2 | Divisor do EN 182 kΩ (24 V) ou 86,6 kΩ (12 V) / 10,0 kΩ | série 0603WAF | | | | |
| R7 | 1 | Pull-up do PG 10 kΩ | série 0603WAF | | | | |
| R8 | 1 | Injeção na malha 0 Ω (20 Ω para Bode) | 0603 | | | | |
| JP1/JP2/R9 | 3 | Jumpers de sensoriamento (0 Ω / não montado / 100 Ω) | 0603 | | | | |
| F1 | 1 | Fusível de entrada 7 A, 125 V DC | 0451007.MRL (Littelfuse) | C99548 | US$ 0,25 / 5308 | https://jlcpcb.com/partdetail/Littelfuse-0451007MRL/C99548 | 0451015.MRL (15 A, C44480) não recomendado (alto demais) |
| U2 | 1 | Supervisor de OV lento | TPS3702CX33DDCR (TI) | C2068031 | US$ 1,39 / 2885 | https://jlcpcb.com/partdetail/TexasInstruments-TPS3702CX33DDCR/C2068031 ; S9 | TPS3702CX33DDCT (C2650205, bobina pequena) |
| R10, R11 | 2 | Divisor do SENSE do U2 3,32 kΩ / 100 kΩ 1 % | série 0603WAF | | | | |
| U3 | 1 | Comparador rápido 40 ns | TLV3201AIDBVR (TI) | C105188 | US$ 0,83 / 20 874 | https://jlcpcb.com/partdetail/TexasInstruments-TLV3201AIDBVR/C105188 ; S10 | TLV3201AIDCKR (SC-70, C130037) |
| U4 | 1 | Referência de 2,5 V ±0,1 % | LM4040A25IDBZR (TI) | C9421 | US$ 2,07 / 3823 | https://jlcpcb.com/partdetail/TexasInstruments-LM4040A25IDBZR/C9421 | LM4040C25IDBZR (±0,5 %, C44215) alarga a faixa de disparo para cerca de ±0,6 % |
| R12, R13 | 2 | Divisor do crowbar 4,42 kΩ / 10,0 kΩ 0,1 % | filme fino (MPN não verificado) | | | | |
| Q1 | 1 | MOSFET do crowbar 30 V 1,9 mΩ | CSD17575Q3 (TI) | C529277 | US$ 1,06 / 6116 | https://jlcpcb.com/partdetail/TexasInstruments-CSD17575Q3/C529277 ; https://www.lcsc.com/datasheet/lcsc_datasheet_2005151136_Texas-Instruments-CSD17575Q3_C529277.pdf | CSD17575Q3T (C2865030, bobina pequena) |
| Q2, Q4 | 2 | NPN da trava, pull-down do EN | MMBT3904 (FOSAN) | C2926158 | US$ 0,008 / 35 935 | https://jlcpcb.com/partdetail/FOSAN-MMBT3904/C2926158 | |
| Q3 | 1 | PNP da trava | MMBT3906LT1G (onsemi) | C53444 | US$ 0,017 / 454 695 | https://jlcpcb.com/partdetail/onsemi-MMBT3906LT1G/C53444 | MMBT3906 (CJ, C2143) |
| U5 | 1 | Fusível eletrônico para o J_IF | **TPS259470ARPWR** (TI) | C3662799 | US$ 1,38 / 7651 | https://jlcpcb.com/partdetail/TexasInstruments-TPS259470ARPWR/C3662799 ; S8 | TPS259474LRPWR (C2864845, disjuntor com trava) |
| R14 | 1 | R_ILM 1,65 kΩ 1 % (2 A) | série 0603WAF | | | | 3,32 kΩ (1 A) |
| R15, R16 | 2 | Divisor do OVLO 19,1 kΩ / 10,0 kΩ 1 % | série 0603WAF | | | | |
| C21 | 1 | dVdt 1,8 nF | CL10B182KB8NNNC (Samsung) | C154498 | **estoque 0, não comprável** | https://jlcpcb.com/partdetail/165840-CL10B182KB8NNNC/C154498 | qualquer 1,8 nF X7R 0603 |
| C22 | 1 | ITIMER 4,7 nF | FCC0603B472K500CT (FOJAN) | C5137561 | US$ 0,005 / 30 258 | https://jlcpcb.com/partdetail/FOJAN-FCC0603B472K500CT/C5137561 | |
| FB1 | 1 | Ferrite 600 Ω a 100 MHz, 2,9 A | BLM31KN601SN1L (Murata) | C668306 | US$ 0,53 / 3848 | https://jlcpcb.com/partdetail/MurataElectronics-BLM31KN601SN1L/C668306 | 0 Ω se a queda for um problema |
| C23 | 1 | J_IF 22 µF 10 V X7R 1206 | GRM31CR71A226KE15L (Murata) | C91604 | US$ 0,13 / 21 320 | https://jlcpcb.com/partdetail/MurataElectronics-GRM31CR71A226KE15L/C91604 | |
| C24 | 1 | J_IF 100 nF | CL10B104KB8NNNC | C1591 | | | |

Custo aproximado dos ativos na LCSC (1 peça): U1 59,60 + U2 1,39 + U3 0,83 + U4 2,07 + Q1 1,06 + U5 1,38 = US$ 66,33, dos quais o U1 é 90 %. Comprar o U1 perto do preço de lista da ADI leva o total dos ativos para perto de US$ 15. DEDUÇÃO.

## 8. Notas de layout

1. Seguir a Figura 1 do S1: Cin, L1 e Cout no mesmo lado do U1, ligados nessa camada; COPT1/COPT2 (0603, < 1 µF) bem junto a cada grupo de pinos VIN/GND, os de 10 µF ao lado deles; um plano de terra contínuo na camada logo abaixo; cobre do SW só do tamanho que o pad do L1 exige; FB, RT, VC e SS pequenos e blindados do SW por terra (VERIFICADO, S1 "Low EMI PCB Layout").
2. Pads expostos (pinos 37 a 42) soldados, com campo de vias para os planos de terra internos e inferior; estender o cobre de terra em volta do U1 (S1). Usar cobre externo de 2 oz (doc 01, R-DER). Pedir à PCBWay raio X ou pelo menos uma inspeção AOI do LQFN; o stencil deles deve seguir o land pattern da ADI (link do desenho do encapsulamento no S2).
3. Divisor do FB, CPL, RC/CC/CF junto ao U1. Levar a trilha de sensoriamento a partir dos capacitores de saída (ou de JP1/JP2) como trilha separada, não ao longo do caminho de potência.
4. O crowbar Q1 e as tomadas de OV lenta/rápida ficam **no banco de capacitores de saída**, com ligação Kelvin, não no fim de uma trilha. A fonte do Q1 vai ao terra de potência perto do Cout.
5. O caminho de 3V3_MAIN até o CN3 leva 10 A: preenchimento de cobre em duas camadas, ou ≥ 6 mm em cobre externo de 2 oz (o R-DER pede elevação ≤ 20 °C; verificação da largura de trilha NÃO VERIFICADA). Manter os três pinos de +3,3 V e os pinos de GND do CN3 num único laço de baixa indutância com o Cout.
6. Manter a malha quente de 400 kHz e o L1 longe do J_IF e do seu cabo. Colocar U5, FB1 e C23 junto ao J_IF.
7. Pontos de teste: TP sobre C7-C10 para a ponta de prova de ripple (R-TP-01), TP em SS, PG, EN e FAULT; o footprint do shunt de 4 terminais do R-TP-03 em série com o 3V3_MAIN.
8. Térmica: manter L1 e U1 afastados o bastante para que seus pontos quentes não se sobreponham; nenhuma peça alta que bloqueie a convecção sobre o U1.
9. Montagem dependente do barramento: só o R5 muda (182 kΩ para 24 V, 86,6 kΩ para 12 V). Serigrafar os dois valores.

## 9. Plano B: TI LM61495 (se o trilho de 5,3 V for para a TI)

O que muda, segundo o S3 (VERIFICADO salvo indicação):

- Entrada de 3 a 36 V (3,7 V para partir), especificação de 10 A, RDS(on) de 21/13 mΩ típ., limite de curto-circuito do lado alto de 14 a 20 A, do lado baixo de 9,8 a 12,9 A.
- Referência do FB de 1,000 V (0,99 a 1,01). RFBB = RFBT/(VOUT − 1): com RFBT = 100 kΩ → 43,5 kΩ → 43,2 kΩ dá 3,315 V. Ajuste: 3,20 V exige RFBB = 100/(3,2 − 1) = 45,5 kΩ e 3,37 V exige 100/2,37 = 42,2 kΩ, então RFBB = 42,2 kΩ + trimpot de 5 kΩ (3214W-1-502E) → 1 + 100/42,2 = 3,370 V até 1 + 100/47,2 = 3,119 V. DEDUÇÃO.
- RT: 40,2 kΩ para 400 kHz (exemplo do S3), ou ligar RT ao VCC.
- **Soft-start fixo em 1,7 a 2,7 ms** (tSS). Inrush em 4,7 mF: 4,7 mF × 3,3 V × 0,9 / 2,2 ms = 6,3 A, mais 10 A de carga = 16,3 A, acima do limite mínimo de 14 A do lado alto. O S3 diz que o hiccup fica desabilitado durante o soft-start, então ele passaria a rampa no limite de corrente. DEDUÇÃO: funciona, mas não é a rampa controlada de 5 a 20 ms que o brief pede.
- Janela de RESET (PG) de 94 % / 112 % (110 a 114 %): sua indicação de OV fica em 3,63 a 3,76 V, acima do alvo de 3,6 V, então o mesmo OVP externo de nível 1/nível 2 é necessário.
- Térmica: θJA de 21,6 °C/W na EVM (S3). A 10 A a partir de 24 V, a perda do CI é estimada por mim em cerca de 2,4 W (condução 100 A² × (0,137 × 28,6 mΩ + 0,863 × 17,8 mΩ) = 1,93 W com RDS(on) a 100 °C da curva do S3, mais cerca de 0,4 W de chaveamento). Isso é uma elevação de 52 °C → TJ de cerca de 102 °C com ambiente de 50 °C. DEDUÇÃO.
- Espalhamento espectral: ligar SPSP ao GND para desabilitar; SYNC/MODE em nível alto para FPWM (S3).
- Custo: US$ 5,40 na LCSC (127 em estoque), US$ 3,685 a 1k na TI (S4, listagem).

Plano C (só barramento de 12 V): TPS56C215 (12 A, 4,5 a 17 V, soft-start ajustável, US$ 1,24 na LCSC; listagem) ou MPS MPM3685 (16 V, 15 A, sensoriamento remoto diferencial; S7). Não projetado aqui.

## 10. Barramento de 12 V vs. 24 V: o que muda neste trilho

| Item | Barramento de 12 V | Barramento de 24 V |
|---|---|---|
| Ciclo de trabalho / tON | 0,275 / 687 ns | 0,137 / 344 ns |
| Ripple do indutor (pior) | 2,81 A | 3,28 A |
| Ripple de saída (capacitivo) | 4,3 mV | 5,1 mV |
| Corrente RMS em Cin a 10 A | 4,54 A | 3,56 A |
| Ripple de entrada (14 µF efetivos) | 0,37 V | 0,23 V |
| Corrente do barramento com 10 A na saída | 2,90 A | 1,49 A |
| Eficiência a 10 A / 4 A | 94,8 % / 95,5 % | 92,5 % / 90,5 % |
| Perda total a 10 A / 4 A | 1,81 W / 0,62 W | 2,68 W / 1,39 W |
| Mudança de BOM | R5 = 86,6 kΩ | R5 = 182 kΩ |
| Falha com chave superior em curto | 12 V nas cargas de 3,3 V | 24 V nas cargas de 3,3 V |
| Fusível F1 | 7 A serve | 7 A serve; uma especificação menor abriria mais rápido (NÃO VERIFICADO) |

Todas as linhas são DEDUÇÃO a partir das seções 5.1 a 5.10.

## 11. Verificação antes da compra e na bancada

1. Simulação no LTspice (ou modelo do fabricante): partida a 0 A e a 10 A com carga externa de 0,5 mF e de 4,7 mF, degrau de carga de 5 A a 1 A/µs, Bode a 3 A e a 10 A; conferir margem de fase ≥ 45°.
2. Simular o crowbar e a trava: subida do trilho com a chave superior em curto (barramento através do L1), confirmar que o trilho fica abaixo de 4,6 V (máximo absoluto do FPGA segundo o doc 01) e que a trava se mantém com 12 V e com 24 V.
3. Bancada (cargas resistivas primeiro, R-TEST do doc 01): ripple a 0, 4 e 10 A pelo método da Mean Well; forma do SS (monotônica, 5 a 20 ms); disparo de OV dos dois níveis com uma fonte externa na saída (conversor desabilitado); limite de corrente e OVLO do fusível eletrônico; imagem térmica a 10 A por 30 min.
4. Medir a queda no chicote e então decidir entre compensação pelo ajuste e sensoriamento remoto.

## 12. Pendências

- Corrente real no 3,3 V e no cabo da interface (OD-1): define o ILIM do U5, o ponto de ajuste e se o dimensionamento de 10 A pode ser relaxado.
- A escolha de família do agente do 5,3 V (tabela da seção 3).
- Decisões do coordenador sobre os três conflitos da seção 0.
- Estoque e preço do LT8648S na Mouser/DigiKey (não conferidos).
- MPNs para resistores de 0,1 % e um TVS para transitórios de conexão a quente no 3,3 V (R-HP-01); um TVS com tensão de standoff de 3,3 V não foi verificado aqui.
- Se existe um trilho auxiliar de 5 V para U3/U4 (documento do sequenciador).
- Frequências do PLL/cristal do TSB43AA82 em relação aos harmônicos de 400 kHz.
- Sobrecorrente em 12 a 14 A (seção 5.13).
