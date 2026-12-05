# Fonte v2 - 05: os trilhos de 12 V e 24 V (barramento de 24 V vs. barramento de 12 V)

English version: [05-rails-12v-24v.en.md](05-rails-12v-24v.en.md)

Data: 5 dez. 2026. Escopo: só os trilhos de +12 V e +24 V da PCB de baixa tensão sob medida (fabricada e montada pela PCBWay) que substitui a Mean Well PPQ-1003D com defeito. Os trilhos de 3,3 V e 5,3 V, os conectores e a escolha da fonte AC-DC são tratados em outros documentos desta série.

## Resumo (pt-BR)

- **Recomendação: barramento de 24 V (Caso A).** O 24 V do motor sai do barramento por um fusível eletrônico (TPS26600) e o 12 V é gerado na placa por um buck síncrono (LM76003, 60 V/3,5 A) ajustado em ~12,6 V, seguido de um fusível eletrônico de 12 V (TPS259474A) com limite de corrente e corte por sobretensão.
- No Caso A o 12 V das câmeras fica regulado localmente e não "sente" os pulsos do motor nem a queda nos cabos; a corrente do barramento cai pela metade (cerca de 2,1 A de pico contra 4,2 A no Caso B).
- **Caso B (barramento de 12 V)** funciona, mas o 12V_CAM passa a depender do ajuste da fonte AC-DC (a LRS-150-12 ajusta de 10,2 a 13,8 V, então é possível ficar em 12,0 a 13,0 V) e das quedas nos cabos; e a sobretensão da própria fonte (13,8 a 16,2 V) passa do limite das câmeras, por isso o fusível eletrônico com corte de sobretensão vira obrigatório.
- No Caso B o 24 V vem de um boost (LM51571). Um boost comum desligado entrega Vin − Vd (~12 V) na saída e não limita curto-circuito; a solução adotada é o mesmo fusível eletrônico TPS26600 na saída, que desconecta, limita corrente e bloqueia corrente reversa.
- Proteção contra motor travado ou ventilador em curto: disjuntor eletrônico de 1,2 A no 24 V e de 3,3 A no 12 V, com religamento automático; 2 × 470 µF + TVS SMBJ26A seguram a energia devolvida pelo motor.
- Todos os números de peças estão marcados VERIFICADO / NÃO VERIFICADO / DEDUÇÃO; sufixos de encomenda (rolo) e alguns valores (Isat do indutor, limite de corrente do LM76003) ainda precisam ser conferidos antes do pedido à PCBWay.
- Atenção: o manual tem uma discrepância no 12 V (a tabela diz +1/−0 V, a figura 3-1 diz ±0,5 V); o projeto mira ~12,5 V na carga, o que atende às duas leituras no caso típico.

---

## 0. Rótulos, fontes e convenções

- **VERIFICADO**: lido por mim na página citada, nesta sessão.
- **NÃO VERIFICADO**: não lido numa página primária (ou lido só num trecho de resultado de busca); precisa ser conferido antes da compra.
- **DEDUÇÃO**: raciocínio de engenharia ou aritmética minha a partir de números verificados.
- Sufixos de encomenda (códigos de fita e rolo como `...R`, `-13`, `-E3/52`) são **NÃO VERIFICADOS**, salvo indicação: os nomes-base dos dispositivos abaixo foram vistos nas páginas citadas; confirmar o código exato de encomenda no adendo de pedido de cada fabricante e no orçamento de peças da PCBWay.
- Os resistores são dados só por valor (filme espesso 0603 genérico, tolerância indicada); não são MPNs.

Lista de fontes (todas abertas nesta sessão):

| Id | Fonte | URL |
|---|---|---|
| M | Texto do manual de serviço (local) | `/home/claude/agents/placa/man.txt`, seções 3.3, 3.4, 3.7 |
| R8, R9 | Pesquisa anterior neste repositório | `/home/claude/repo/research/psu/08-load-requirements-and-ripple-measurement.md`, `09-replacement-options-brazil.md` |
| D1 | Datasheet do TI TPS2660x | https://www.ti.com/lit/ds/symlink/tps2660.pdf |
| D2 | Datasheet do TI TPS2663x | https://www.ti.com/lit/ds/symlink/tps2663.pdf |
| D3 | Datasheet do TI TPS25947 | https://www.ti.com/lit/ds/symlink/tps25947.pdf |
| D4 | Datasheet do ADI LTC4368 | https://www.analog.com/media/en/technical-documentation/data-sheets/LTC4368.pdf |
| D5 | Datasheet do MPS MP5921 (cópia da Mouser) | https://www.mouser.com/datasheet/2/277/MP5921-1839334.pdf |
| D6 | Datasheet do TI LM76002/LM76003 | https://www.ti.com/lit/ds/symlink/lm76003.pdf |
| D7 | Datasheet do TI LMR33630 | https://www.ti.com/lit/ds/symlink/lmr33630.pdf |
| D8 | Datasheet do ADI MAX17503 | https://www.analog.com/media/en/technical-documentation/data-sheets/MAX17503.pdf |
| D9 | Datasheet do Diodes AP64350 | https://www.diodes.com/assets/Datasheets/AP64350.pdf |
| D10 | Página de produto do MPS MP4572 (datasheet com link lá) | https://www.monolithicpower.com/en/mp4572.html |
| D11 | Datasheet do TI LM5157/LM51571 | https://www.ti.com/lit/ds/symlink/lm5157.pdf |
| D12 | Datasheet do TI TPS55340 | https://www.ti.com/lit/ds/symlink/tps55340.pdf |
| D13 | Datasheet do ADI LT8362 | https://www.analog.com/media/en/technical-documentation/data-sheets/lt8362.pdf |
| D14 | Datasheet do TI TPS61378-Q1 | https://www.ti.com/lit/ds/symlink/tps61378-q1.pdf |
| D15 | Especificação da Mean Well LRS-150 | https://www.meanwell.com/Upload/PDF/LRS-150/LRS-150-SPEC.PDF |
| D16 | Datasheet Vishay SMBJ5.0A-SMBJ188A | https://www.vishay.com/docs/88392/smbj.pdf |
| D17 | Datasheet do Diodes PDS360 | https://www.diodes.com/datasheet/download/PDS360.pdf |
| D18 | Datasheet do Coilcraft XAL7070 (cópia da Mouser) e página de produto do XAL7070-153 | https://www.mouser.com/datasheet/2/597/xal7070-270690.pdf ; https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xal/xal7070/xal7070-153/ |
| D19 | Página da DigiKey do GRM32ER71H106KA12L | https://www.digikey.com/en/products/detail/murata-electronics/GRM32ER71H106KA12L/2548481 |
| D20 | Página da DigiKey do GRM32ER71E226KE15L | https://www.digikey.com/en/products/detail/murata-electronics/GRM32ER71E226KE15L/2039040 |
| D21 | Página da Mouser do EEU-FC1V471 | https://www.mouser.com/en/ProductDetail/Panasonic-Industry/EEU-FC1V471?qs=3olo1ghYtVTOKrCOZHCM7w%3D%3D |

Páginas que tentei e não consegui ler: link de arquivo do SMBJ da Littelfuse (404), links de PDF adivinhados da Coilcraft e da Murata (404), downloads diretos com `curl` (bloqueados pelo proxy). Nenhum MPN de fusível foi verificado (ver 6.4).

---

## 1. O que as cargas precisam

| Item | Valor | Fonte / rótulo |
|---|---|---|
| +12 V no pino 2 do CN2 da fonte chaveada | +12 V +1/−0 V | M, tabela da seção 3.3.2 - VERIFICADO |
| Mesmo trilho, rótulo na Fig. 3-1 (pontos de teste da fonte chaveada) | "+12V±0.5" | M, Fig. 3-1 - VERIFICADO (discrepância com a tabela) |
| 12V_CAM na placa SUC | +12 V +1/−0 V; alimenta a placa da câmera e o motor de elevação ATAC | M, seção 3.7.1 - VERIFICADO |
| +12 V no pino 5 do J10 da LME | +12V+1/-0V | M, Fig. 3-2 - VERIFICADO |
| Usuários do +12 V | Placas LME e CBE/CBF, motor da câmera, ventilador, motor de elevação via MDA | M, seção 3.3.7 - VERIFICADO |
| +24 V no pino 1 do CN2 | +24 V ± 1 V; usado só pelo driver do motor de passo da LME | M, seções 3.3.2, 3.3.7 - VERIFICADO |
| Ventilador | no J7 da LME, velocidade definida pela LME a partir de um NTC | M, seção 3.4.9 - VERIFICADO |
| Fusível da placa LME | F1 T2.0AH/250V (qual trilho ele protege não é informado) | M, seção 3.4.6 - VERIFICADO |
| Especificações da PPQ-1003D | CH3 12 V: 2 A nominal, faixa de 0,2 a 3 A; CH4 24 V: 0,3 A nominal, faixa de 0 a 1 A | R8 (especificação Mean Well) - VERIFICADO lá, com a ressalva daquele relatório sobre o mapeamento dos canais |

Metas de projeto usadas abaixo (DEDUÇÃO):

- **Trilho de 12 V**: 12,0 a 13,0 V na carga, 2 A contínuos, 3 A de pico. Para atender também à leitura mais rígida "±0,5 V" da Fig. 3-1 no caso típico, mirar cerca de 12,4 a 12,5 V na carga. A janela de pior caso é calculada em cada caso abaixo.
- **Trilho de 24 V**: 23,0 a 25,0 V na carga, 0,3 A contínuos, 1 A de pico; corrente pulsada e força contraeletromotriz do motor de passo.
- A corrente real do scanner por trilho ainda não foi medida (o R8 a lista como teste pendente). Todo o dimensionamento abaixo usa as especificações da PPQ-1003D, o que é conservador.

---

## 2. Candidatos para o barramento (a unidade AC-DC certificada)

A Mean Well LRS-150 é usada como unidade de referência porque seu datasheet foi aberto; o mesmo raciocínio vale para outras unidades certificadas com trimpot.

| Item | LRS-150-12 | LRS-150-24 | Rótulo |
|---|---|---|---|
| Faixa de ajuste | 10,2 a 13,8 V | 21,6 a 28,8 V | D15 - VERIFICADO |
| Tolerância (inclui ajuste, linha, carga) | ±1,0 % | ±1,0 % | D15 - VERIFICADO |
| Coeficiente de temperatura | ±0,03 %/°C (0 a 50 °C) | igual | D15 - VERIFICADO |
| Proteção de sobretensão | 13,8 a 16,2 V, desliga, religar para recuperar | 28,8 a 33,6 V | D15 - VERIFICADO |
| Sobrecarga | 110 a 140 % da potência nominal, hiccup | igual | D15 - VERIFICADO |
| Ripple | 150 mVp-p | 200 mVp-p | D15 - VERIFICADO |

**Uma unidade típica de 12 V pode ser ajustada para 12,0 a 13,0 V na carga?** Sim: 12,0 a 13,0 V está dentro da faixa de ajuste de 10,2 a 13,8 V (faixa VERIFICADA; conclusão por DEDUÇÃO). Orçamento para um ajuste de 12,6 V:

- tolerância de ±1 %: 12,6 × 0,01 = ±0,126 V
- temperatura, variação de 25 °C: 12,6 × 0,0003 × 25 = ±0,095 V
- barramento na placa: 12,6 ± 0,22 V = 12,38 a 12,82 V (DEDUÇÃO)

Mas a **janela de OVP da unidade de 12 V (13,8 a 16,2 V) fica acima do teto de 13,0 V do trilho das câmeras**, então uma AC-DC descontrolada pode colocar até cerca de 16 V no 12V_CAM antes de desligar. No Caso B, um corte por sobretensão na placa é obrigatório, não opcional (DEDUÇÃO a partir de D15 e M).

A unidade de 24 V não precisa desse cuidado: 24,0 V fica bem dentro de 21,6 a 28,8 V, e a tolerância de ±1 V do trilho de 24 V é mais larga que o ±1 % da unidade.

---

## 3. Comparação de peças

### 3.1 Estágio de proteção (fusível eletrônico / OV / reverso / limite de corrente)

| Peça | Faixa de Vin / máx. absoluto | Polaridade invertida | Corrente reversa | Limite de corrente | OV | PG | Notas | Rótulo |
|---|---|---|---|---|---|---|---|---|
| **TI TPS26600** (família TPS2660x) | 4,2 a 60 V; máx. absoluto −60 a 62 V (±70 V por 10 ms) | até −60 V, sem peças externas | bloqueia; comparador reverso em cerca de −10 mV | 0,1 a 2,23 A, I = 12 V / R(kΩ), ±5 % a 1 A; disparo rápido em 1,87 × I + 15 mA em cerca de 250 ns | corte ajustável (referência de 1,19 V, ajuste máx. de 55 V) ou 33 V padrão | PGOOD em OU com o FLT | RON 150 mΩ típ. (até 250 mΩ quente); HTSSOP-16 ou VQFN-24; o pino MODE seleciona disjuntor / limite de corrente, religamento automático / trava; saída IMON | D1 - VERIFICADO |
| TI TPS2663x (TPS26630/31, OV ajustável) | 4,5 a 60 V; 67 V absoluto | precisa de N-FET externo no B_GATE | precisa de N-FET externo | 0,6 a 6 A, I = 18 / R(kΩ), ±7 % | corte ajustável, referência de 1,2 V | sim | RON 31 mΩ; limite de potência em algumas variantes; mais do que o trilho de 24 V precisa | D2 - VERIFICADO |
| **TI TPS259474A / L** (família TPS25947) | 2,7 a 23 V; 28 V absoluto | até −15 V (ou VOUT − 21 V) | FETs integrados costas com costas | 0,5 a 6 A, R(Ω) = 3334 / I(A), ±10 % acima de 1 A; disparo rápido em 2 × ILIM | OVLO ajustável, 1,20 V subindo / 1,09 V descendo, 1,2 µs | PG com PGTH ajustável | RON 28,2 mΩ típ., 45 mΩ máx.; QFN-10 de 2 × 2 mm; A = religamento automático em 110 ms, L = trava; 474 = disjuntor | D3 - VERIFICADO |
| ADI LTC4368-1 / -2 | 2,5 a 60 V; protegido de −40 a 100 V | até −40 V | sim (sensoriamento em −50 mV ou −3 mV) | disjuntor em 50 mV / RSENSE, resistor de sensoriamento externo | comparadores OV/UV, 500 mV | só FAULT | controlador: precisa de dois N-FETs externos e um resistor de sensoriamento | D4 - VERIFICADO |
| MPS MP5921 | 4 a 16 V | - | - | até 50 A | - | GOK | estágio de potência hot-swap para data center; classe errada para este trabalho | D5 - VERIFICADO; rejeitado (DEDUÇÃO) |

Recomendação (DEDUÇÃO):

- **Trilho de 24 V (os dois casos): TPS26600.** Cobre 24 V com folga até 60 V, tem bloqueio integrado de polaridade invertida e de corrente reversa (impede que a força contraeletromotriz do motor realimente o barramento), OV e UV ajustáveis, um limite de 0,1 a 2,23 A que serve a um trilho de 0,3 A / 1 A, e um modo disjuntor. Alternativa: LTC4368-2 com FETs externos (mais peças) ou TPS26630 com um FET de bloqueio externo.
- **Trilho de 12 V (os dois casos): TPS259474A.** Classe de tensão correta, limite de 0,5 a 6 A, OVLO, PG, bloqueio reverso integrado, encapsulamento minúsculo. Usar a versão A (religamento automático); a versão L (trava) é a alternativa se for preferível desligar e religar manualmente após uma falha.
- Nenhum fusível eletrônico MPS, onsemi ou Diodes na classe de tensão certa foi aberto nesta sessão, então nenhum é oferecido aqui.

### 3.2 Buck de 24 V para 12,6 V (Caso A)

| Peça | Vin (abs.) | Iout | PG | EN | Outros | Rótulo |
|---|---|---|---|---|---|---|
| **TI LM76003** | 3,5 a 60 V (65 V abs.) | 3,5 A | sim (dreno aberto, 18 V máx. recomendado) | de precisão, 1,204 V típ. subindo, histerese de 150 mV | VFB 1,006 V típ. (0,987 a 1,017); 300 kHz a 2,2 MHz, 500 kHz com RT flutuando; soft-start interno de 6,3 ms; opção FPWM; pino BIAS (ligar em VOUT para 3,3 a 18 V); proteção de curto por hiccup; WQFN-30, 6 × 4 mm, RθJA 29,6 °C/W | D6 - VERIFICADO |
| TI LMR33630 | 3,8 a 36 V | 3 A | sim | de precisão | 400 kHz / 1,4 / 2,1 MHz; saída de até 24 V; HSOIC-8 ou VQFN-12 | D7 - VERIFICADO |
| ADI MAX17503 | 4,5 a 60 V (65 V abs.) | 2,5 A | RESET (power good com atraso) | EN/UVLO | compensação interna; FB ±1,1 %; 100 kHz a 2,2 MHz; hiccup; TQFN-20 4 × 4 mm, θJA 33 °C/W | D8 - VERIFICADO |
| Diodes AP64350 | 3,8 a 40 V | 3,5 A | **sem pino PG** (pinos: BST, VIN, EN, RT/CLK, FB, COMP, GND, SW) | de precisão | referência de 0,8 V ±1 %; espalhamento espectral; SO-8EP | D9 - VERIFICADO |
| MPS MP4572 | 4,5 a 60 V | 2 A | sim | sim | FB de 0,8 V; QFN-12 2,5 × 3 mm; soft-start interno de 0,45 ms | D10 - VERIFICADO |

Recomendação: **LM76003** (DEDUÇÃO). É o único candidato aqui com entrada de 60 V (grande margem sobre o grampo do TVS, ver 4.1) e mais de 3 A, além de PG e EN de precisão. O LMR33630 é uma boa segunda opção só se a entrada do buck estiver sempre atrás de um corte de OV, porque 36 V é próximo demais do grampo de um TVS de barramento de 24 V. O MAX17503 é a alternativa de um segundo fornecedor se 2,5 A bastarem depois de medida a corrente real de 12 V do scanner. O AP64350 não tem PG; o MP4572 é de 2 A.

### 3.3 Boost de 12 V para 24 V (Caso B)

| Peça | Chave | Vin | Vout máx. | Desconexão | PG | Rótulo |
|---|---|---|---|---|---|---|
| **TI LM51571** (família LM5157) | integrada, 50 V; limite de pico de 4,33 a 5,67 A (LM5157: 6,5 a 8,5 A); RDS(on) de 45 a 90 mΩ | 2,9 a 45 V (BIAS) | 48 V | não (não síncrono; suporta SEPIC) | sim, FB < 90 % | D11 - VERIFICADO |
| TI TPS55340 | 5 A, 40 V | 2,9 a 32 V | definido pela chave de 40 V | não (não síncrono) | não listado na página 1 | D12 - VERIFICADO (só a página 1) |
| ADI LT8362 | 2 A, 60 V | 2,8 a 60 V | boost/SEPIC/inversor | não | não listado na página 1 | D13 - VERIFICADO (só a página 1) |
| TI TPS61378-Q1 | síncrono, desconexão verdadeira da carga | 2,3 a 14 V | **18,5 V** | sim | sim | D14 - VERIFICADO; não chega a 24 V, rejeitado |

Recomendação: **LM51571** (DEDUÇÃO): seu limite mínimo de 4,33 A deixa margem para 1 A em 24 V (ver 5.2), mantendo o estresse no indutor e no diodo menor que o do LM5157 de 6,5 A; tem PGOOD, UVLO/EN programável, soft-start, OVP referida ao FB (107 a 113 %) e hiccup selecionável. O TPS55340 é a alternativa (chave de 5 A, entrada de 32 V). A chave de 2 A do LT8362 o limita a cerca de 0,75 A em 24 V a partir de 12 V (DEDUÇÃO: (2 − 0,47) × 0,49 × 0,9). Nenhum boost MPS, onsemi ou Diodes foi aberto nesta sessão.

---

## 4. Caso A - barramento de 24 V (recomendado)

### 4.1 Diagrama de blocos

```
24 V bus (LRS-150-24 set to 24.4 V at the board)
  J_IN --F1--+--D1 SMBJ33CA (bidirectional TVS)--GND
             |
             +--> U1 TPS26600 (ILIM 1.2 A, OV 26.6 V, UV 20.1 V, breaker, auto-retry)
             |        --> C 2 x 470 uF + D3 SMBJ26A --> 24V_OUT (LME stepper)
             |
             +--> D2 PDS360 (reverse block) --> U2 LM76003 buck, 12.58 V, 500 kHz FPWM
                      PGOOD --> EN of U3
                  --> U3 TPS259474A (ILIM 3.33 A, OVLO 14.4 V, PG 11.6 V)
                      --> C 470 uF --> 12V_OUT (12V_CAM, LME, fan)
```

(Legenda: 24 V bus = barramento de 24 V, LRS-150-24 ajustada em 24,4 V na placa; bidirectional TVS = TVS bidirecional; breaker, auto-retry = disjuntor, religamento automático; LME stepper = motor de passo da LME; reverse block = bloqueio reverso; fan = ventilador.)

Por que o TVS é bidirecional (DEDUÇÃO): com um TVS unidirecional, um barramento invertido o polariza diretamente e queima o fusível. Com o SMBJ33CA, o barramento invertido (−24,4 V) fica abaixo da sua tensão de ruptura, o U1 suporta −60 V (D1) e o D2 bloqueia o ramo do buck (PDS360 de 60 V, D17), então nada queima. A Vishay afirma que as peças CA têm as mesmas características nos dois sentidos (D16 - VERIFICADO).

Coordenação do TVS (valores D16 - VERIFICADOS; coordenação por DEDUÇÃO):

- SMBJ33CA: VWM de 33 V (acima de 28,8 V, o máximo a que o barramento pode ser ajustado), VBR mín. de 36,7 V, VC de 53,3 V a 11,3 A.
- O grampo de 53,3 V fica abaixo do máximo absoluto de 62 V do U1 (D1) e do máximo absoluto de 65 V do LM76003 (D6). Fica acima do limite de operação de 36 V do LMR33630 (D7), e é por isso que o LM76003 foi escolhido.

### 4.2 Ramo de 24 V: U1 TPS26600

- **Limite de corrente.** Trilho de 0,3 A nominal, 1 A de pico (R8). Escolher I(OL) = 1,2 A.
  - R(ILIM) = 12 / 1,2 = 10,0 kΩ (dentro da faixa permitida de 5,36 a 120 kΩ; D1 Eq. 3 - fórmula VERIFICADA).
  - Limiar do disjuntor = 12 / 10,0 − 0,03 = 1,17 A (D1 Eq. 4).
  - Disparo rápido = 1,87 × 1,2 + 0,015 = 2,26 A, em cerca de 250 ns (D1).
  - MODE aberto: disjuntor, FLT após cerca de 4 ms, religamento automático em 540 ms (TPS26600; D1 - VERIFICADO).
- **OV / UV** com uma única cadeia R1-R2-R3 (D1 Eqs. 10, 11; referência de 1,19 V):
  - Escolher R3 = 10,0 kΩ, R2 = 3,24 kΩ, R1 = 210 kΩ; total de 223,24 kΩ.
  - V(OV) = 1,19 × 223,24 / 10,0 = 26,57 V (especificação máxima do trilho 25 V, ajuste máximo do barramento 28,8 V).
  - V(UV) = 1,19 × 223,24 / (3,24 + 10,0) = 20,06 V.
  - Corrente da cadeia em 24,4 V: 24,4 / 223,24 k = 109 µA, muito acima de 20 × a fuga do pino (regra de projeto do D1; DEDUÇÃO de que a fuga fica na faixa de nA a µA).
- **Taxa de subida na partida (dVdT).** dV/dt = 24,6 × 4,7 µA / C(dVdT) (D1 Eq. 1). Carga = 2 × 470 µF na placa mais a capacitância de entrada da própria LME (desconhecida; supor cerca de 220 µF, DEDUÇÃO), total de cerca de 1160 µF.
  - C(dVdT) = 220 nF dá 24,6 × 4,7e-6 / 220e-9 = 525 V/s, então 24,4 / 525 = rampa de 46 ms.
  - Inrush = 1160 µF × 525 V/s = 0,61 A, abaixo do disjuntor de 1,17 A.
  - Conferência: o próprio exemplo do D1 (47 nF, cerca de 10 ms até 23,9 V) dá 2460 V/s com a mesma fórmula; consistente.
  - Energia dissipada no U1 na partida = ½ × 1160e-6 × 24,4² = 0,35 J em 46 ms (média de 7,5 W). Conferir com a orientação térmica de partida do D1 antes de liberar - NÃO VERIFICADO que isso esteja dentro da área segura dele; se não estiver, subir C(dVdT) para 470 nF (cerca de 100 ms).
- **Tensão na carga**: barramento 24,4 V ± 1 % ± 0,75 % (temperatura) = 23,97 a 24,83 V; menos a queda no U1, de 0,3 A × 0,21 Ω = 0,06 V a 1 A × 0,25 Ω = 0,25 V; resultado 23,72 a 24,77 V, dentro de 23 a 25 V (DEDUÇÃO).
- **Não ligar RTN ao GND**: isso desabilita a proteção contra polaridade invertida e pode destruir a peça; o PowerPAD vai ao cobre do RTN, não como a única ligação do RTN (D1 - VERIFICADO). Copiar a ligação do RTN exatamente do circuito de aplicação do D1 (detalhe NÃO VERIFICADO aqui).
- O FLT (dreno aberto, pull-up de 10 a 100 kΩ) aciona um LED de status e um pad de teste. O SHDN (citado no D1) pode forçar o trilho a desligar por um jumper; conferir sua polaridade no D1 (NÃO VERIFICADO).

### 4.3 Pulsos do motor e força contraeletromotriz no 24 V

- O U1 bloqueia corrente reversa (D1 - VERIFICADO), e a saída da AC-DC também não consegue absorver corrente (DEDUÇÃO), então qualquer energia que o motor de passo devolva vai para os capacitores locais.
- Pior caso suposto (DEDUÇÃO; dados do enrolamento desconhecidos): 10 mH por fase, 1 A, as duas fases: E = 2 × ½ × 0,010 × 1² = 10 mJ.
  - Com 470 µF a partir de 24,4 V: V = √(24,4² + 2 × 0,010 / 470e-6) = √(595,4 + 42,6) = 25,26 V.
  - Com 2 × 470 µF: V = √(595,4 + 21,3) = 24,83 V. **Usar 2 × 470 µF** (EEU-FC1V471, 35 V; D21 - VERIFICADO 470 µF, 35 V, 10 × 20 mm, 3000 h a 105 °C, AEC-Q200).
- Grampo de reserva: **SMBJ26A** no 24V_OUT: VWM de 26 V (acima do máximo de 25 V do trilho, então a fuga é de no máximo 1 µA), VBR de 28,9 a 31,9 V, VC de 42,1 V a 14,3 A (D16 - VERIFICADO). Com as correntes baixas de um evento de força contraeletromotriz, ele grampeia perto de VBR, abaixo dos 35 V nominais dos capacitores (DEDUÇÃO). Um carro desacelerando com massa significativa poderia devolver mais energia que o calculado; medir o trilho durante uma parada rápida na bancada.
- Os capacitores também fornecem a corrente pulsada do chopper, então o U1 vê uma corrente média e não dispara com os pulsos (DEDUÇÃO). Colocá-los no conector do 24V_OUT.

### 4.4 Ramo de 12 V: D2 + U2 LM76003 + U3 TPS259474A

**D2 PDS360** (60 V, 3 A, VF de 0,57 V típ. a 3 A; POWERDI5; D17 - VERIFICADO). A 1,12 A, VF fica em cerca de 0,5 V (DEDUÇÃO): 0,56 W. Com RθJA de 50 a 95 °C/W (D17, depende do pad), isso é uma elevação de 28 a 53 °C; usar o layout de pad grande (os dois pinos ligados, como o D17 exige).

**U2 LM76003** (números D6 - VERIFICADOS):

- PVIN = 24,4 − 0,5 = 23,9 V nominal; até 28,3 V com o barramento no ajuste máximo de 28,8 V.
- **Tensão de saída**: Vout = VFB × (1 + RFBT / RFBB). RFBB = 10,0 kΩ 0,1 %, RFBT = 115 kΩ 0,1 %:
  - nominal 1,006 × (1 + 11,5) = **12,575 V**
  - pior caso alto: 1,017 × (1 + 115 × 1,001 / 9,99) = 12,74 V
  - pior caso baixo: 0,987 × (1 + 115 × 0,999 / 10,01) = 12,31 V
  - na carga, depois do U3 (2 A × 28 a 45 mΩ = 0,06 a 0,09 V) e do chicote (supor 0,05 V): **12,17 a 12,68 V no pior caso, cerca de 12,47 V típico**, dentro de 12,0 a 13,0 V (DEDUÇÃO). O típico também atende à leitura "±0,5 V".
- **Frequência**: RT flutuando dá 500 kHz (D6). D = 12,575 / 23,9 = 0,526; tempo ligado de 1,05 µs e desligado de 0,95 µs, muito acima dos mínimos de 65 ns / 95 ns (D6).
- **Modo**: SYNC/MODE em nível alto = PWM forçado, frequência constante em carga leve (D6). Recomendado para que o ruído de chaveamento perto do CCD fique fixo em 500 kHz (DEDUÇÃO). Ligar em nível alto por 100 kΩ ao VCC (o D6 recomenda não carregar o VCC; supõe-se que 33 µA seja aceitável - DEDUÇÃO) ou ao 12V_OUT por um divisor que dê 3,3 V (máximo absoluto do SYNC 5,5 V, D6).
- **EN/UVLO** (1,204 V subindo, histerese de 150 mV, D6): 140 kΩ sobre 10,0 kΩ dá partida em 1,204 × 15 = 18,06 V e parada em 1,054 × 15 = 15,8 V.
- **BIAS** ligado em VOUT (12,575 V está dentro da faixa de 3,3 a 18 V que a TI recomenda; D6) com 1 µF.
- **Soft-start**: SS/TRK flutuando, interno de 6,3 ms (D6).
- **PGOOD**: pull-up de 100 kΩ para VOUT (12,6 V, abaixo do máximo recomendado de 18 V; D6). Aciona o nó EN do U3.
- **Indutor** de 15 µH, XAL7070-153MEC (15 µH, DCR de 25,7 mΩ, 60 V; página de produto D18 - VERIFICADO):
  - ΔI = (Vin − Vout) × D / (f × L)
  - em 23,9 V: (23,9 − 12,575) × 0,526 / (500e3 × 15e-6) = 0,79 A
  - em 28,3 V: (28,3 − 12,575) × 0,444 / 7,5 = 0,93 A
  - pico a 2 A: 2 + 0,47 = 2,47 A; a 3 A: 3,47 A.
  - O Isat do valor de 15 µH não estava legível (a tabela da série mostra 12,8 A em 6,8 µH e 5,3 A em 22 µH; D18 - VERIFICADO). Um Isat de cerca de 6 a 7 A é DEDUÇÃO; confirmar que ele supera o limite de corrente do LM76003 (valor do limite NÃO VERIFICADO, não está nas páginas lidas).
  - Perda no cobre 2² × 0,0257 = 0,10 W.
- **Capacitores de saída**: 3 × GRM32ER71E226KE15L (22 µF ±10 %, 25 V, X7R, 1210; D20 - VERIFICADO). Cerca de 30 µF efetivos em 12,6 V após a redução por polarização DC (DEDUÇÃO). Ripple = ΔI / (8 f C) = 0,93 / (8 × 500e3 × 30e-6) = 7,8 mV. Mais 1 × EEU-FC1V471 no 12V_OUT depois do U3 para os surtos do ventilador e do motor. O LM76003 não tem pino COMP (compensação interna; tabela de pinos do D6). Conferir a capacitância de saída com as tabelas de aplicação típica da TI (D6, seção 8.2, não lida - NÃO VERIFICADO).
- **Capacitores de entrada**: 2 × GRM32ER71H106KA12L (10 µF, 50 V, X7R, 1210; D19 - VERIFICADO; a DigiKey o marca como descontinuado na DigiKey e lista o Taiyo Yuden UMK325AB7106KM-T como substituto, D19). Corrente RMS = Iout × √(D(1−D)) = 2 × √(0,526 × 0,474) = 1,0 A, dividida entre duas peças. Acrescentar um eletrolítico de 100 µF / 50 V de baixa ESR no J_IN para amortecer a oscilação do cabo (MPN não verificado).
- **Térmica**: Pout = 12,575 × 2 = 25,2 W. Supor η de cerca de 94 % (DEDUÇÃO; o D6 mostra 93 % a 2 A para 24 V → 5 V, e saída de 12 V costuma ser melhor). Perda = 25,2 × (1/0,94 − 1) = 1,6 W, cerca de 1,5 W no CI: 1,5 × 29,6 °C/W = +44 °C. Tj fica em cerca de 94 °C com 50 °C de ambiente. Aceitável; usar 4 camadas e vias térmicas no pad.
- **Corrente do barramento**: Pin = 25,2 / 0,94 = 26,8 W; 26,8 / 23,9 = 1,12 A. Com 0,3 A (típico) ou 1 A (pico) no 24 V: **1,42 A típico, 2,12 A de pico** da unidade de 24 V.

**U3 TPS259474A** no 12V_OUT (fórmulas D3 - VERIFICADAS):

- ILIM de 3,33 A: R(ILM) = 3334 / 3,3 = 1010 Ω, então usar 1,00 kΩ, que dá 3,33 A; disparo rápido em 2 × 3,33 = 6,7 A. Disjuntor (474), religamento automático em 110 ms (sufixo A).
- **OVLO**: V = 1,20 × (R1 + R2) / R2. R1 = 110 kΩ, R2 = 10,0 kΩ dá 14,4 V subindo; religa abaixo de 1,09 × 12 = 13,08 V.
  - Por que não 13,2 V (DEDUÇÃO): a histerese do comparador é de 1,20 para 1,09 V, cerca de 9 %. Com limiar de subida de 13,2 V, o ponto de liberação seria 11,99 V, abaixo dos 12,6 V normais, então qualquer pico breve desligaria o trilho até a entrada cair, o que na prática significa um desligamento com trava. 14,4 / 13,08 V mantém a operação normal acima do ponto de liberação, ainda pega as falhas grosseiras (curto na chave superior do buck colocando 24 V no trilho, AC-DC descontrolada no Caso B), e o número de 13,0 V "+1 V" é uma tolerância de serviço, não um limite absoluto das peças da câmera (DEDUÇÃO; especificações absolutas da placa da câmera desconhecidas).
  - O máximo absoluto do IN do U3 é 28 V (D3), então um curto no buck com 24,4 V não destrói o U3.
- **EN/UVLO**: 80,6 kΩ sobre 10,0 kΩ dá 1,20 × 9,06 = 10,87 V para ligar e 9,88 V para desligar. O PGOOD do U2 (dreno aberto) é ligado a este nó, então o U3 só liga depois que o buck está regulando.
- **PG / PGTH**: 86,6 kΩ sobre 10,0 kΩ dá 1,20 × 9,66 = 11,59 V. O PG aciona um LED e um pad de teste.
- **dVdt**: carga de cerca de 940 µF (470 µF aqui mais cerca de 470 µF adiante, DEDUÇÃO). Para 0,5 A de inrush: SR = 500 / 940 = 0,53 V/ms; C(dVdt) = 2000 / 0,53 = 3760 pF, então usar 3,9 nF (rampa de cerca de 24 ms). Nenhum resistor série é necessário abaixo de 10 nF (D3).
- Perda: 2² × 0,0282 = 0,11 W típ.

### 4.5 Comportamento em falha no Caso A

| Falha | O que acontece | Rótulo |
|---|---|---|
| Motor de passo travado | Os drivers chopper regulam a corrente de fase, então a corrente de alimentação quase não sobe; nada dispara | DEDUÇÃO (CI driver da LME não identificado) |
| Driver do motor de passo em curto | Disparo rápido do U1 em 2,26 A em cerca de 250 ns; senão, disjuntor em 1,17 A após cerca de 4 ms; tenta de novo a cada 540 ms (ciclo de trabalho abaixo de 1 %) | Números do D1 VERIFICADOS; comportamento por DEDUÇÃO |
| Ventilador ou motor de 12 V em curto / travado | Disjuntor do U3 em 3,33 A, disparo rápido em 6,7 A, religamento em 110 ms; limite ciclo a ciclo e hiccup do U2 como segunda camada | D3, D6 VERIFICADOS; DEDUÇÃO |
| FET superior do buck em curto | 24 V chegam ao IN do U3; o OVLO abre em 14,4 V em cerca de 1,2 µs | D3 VERIFICADO; DEDUÇÃO |
| AC-DC dispara até o seu OVP (até 33,6 V) | O U1 corta o 24V_OUT em 26,6 V; o buck continua regulando (peça de 60 V) | D15, D1, D6; DEDUÇÃO |
| Barramento invertido | O U1 bloqueia (−60 V), o D2 bloqueia o buck, o TVS bidirecional não conduz | D1, D17, D16; DEDUÇÃO |

---

## 5. Caso B - barramento de 12 V

### 5.1 Diagrama de blocos

```
12 V bus (LRS-150-12 trimmed to about 12.6 V at the load)
  J_IN --F1--+--D1 SMBJ15CA--GND
             +--> U1 TPS259474A (ILIM 5.0 A, OVLO 14.4 V, UV 10.9 V, PG 11.6 V) --> 12V_PROT
                    12V_PROT --> C 470 uF --> 12V_OUT (12V_CAM, LME, fan)
                    12V_PROT --> U2 LM51571 boost, 24.2 V, 435 kHz (UVLO node held low by U1 PG)
                                   --> D2 PDS360 --> Cout 4 x 10 uF
                                   --> U3 TPS26600 (ILIM 1.2 A, OV 26.6 V, UV 20.1 V; SHDN from U2 PGOOD)
                                   --> 2 x 470 uF + SMBJ26A --> 24V_OUT
```

(Legenda: 12 V bus = barramento de 12 V, LRS-150-12 ajustada para cerca de 12,6 V na carga; fan = ventilador; UVLO node held low by U1 PG = nó de UVLO mantido baixo pelo PG do U1; SHDN from U2 PGOOD = SHDN vindo do PGOOD do U2.)

TVS: SMBJ15CA, VWM de 15 V (acima de 13,8 V, o ajuste máximo da unidade de 12 V), VBR mín. de 16,7 V, VC de 24,4 V a 24,6 A, abaixo do máximo absoluto de 28 V do U1 (D16, D3 - VERIFICADO; coordenação por DEDUÇÃO). Um barramento invertido (−12,6 V) fica dentro da capacidade de −15 V do U1 (D3) e abaixo da ruptura do TVS bidirecional.

### 5.2 O problema do boost comum e como ele é resolvido

Um boost não síncrono tem um caminho DC permanente: entrada, indutor, diodo, saída. Consequências (DEDUÇÃO, comportamento padrão da topologia):

1. **Desabilitado não é desligado**: com a chave parada, a saída fica em Vin − VF, cerca de 12,6 − 0,4 = 12,2 V. O driver do motor de passo da LME veria 12 V sempre que o boost estivesse "desligado" ou partindo.
2. **Sem limite de curto-circuito**: o limite de corrente da chave só limita a corrente que passa pela chave. Um curto na saída puxa corrente pelo indutor e pelo diodo, limitada só pela proteção a montante.
3. **Inrush descontrolado** nos capacitores de saída na energização, pelo mesmo caminho.

Opções:

| Opção | Como | Veredito |
|---|---|---|
| Boost síncrono com desconexão verdadeira da carga | ex.: o TPS61378-Q1 tem "true load disconnect" | rejeitado: saída máxima de 18,5 V, entrada máxima de 14 V (D14 - VERIFICADO) |
| SEPIC | o capacitor de acoplamento bloqueia o DC; a família LM5157 suporta SEPIC (D11) | funciona, mas precisa de dois indutores ou de um indutor acoplado mais um capacitor de acoplamento com corrente de ripple alta, e custa eficiência (DEDUÇÃO) |
| Chave na entrada | comutar a entrada do boost com um fusível eletrônico | remove o caminho DC quando desligado, mas a saída de 24 V fica sem limite de corrente preciso e sem bloqueio reverso |
| **Chave na saída (escolhida)** | TPS26600 depois do boost; SHDN mantido ativo até o PGOOD do U2, e bloqueio por UV em 20,1 V | desconecta quando desligado (12,2 V está abaixo do seu UV de 20 V, então ele fica desligado mesmo sem o controle pelo PG), limita um curto a 1,2 A / 2,26 A, bloqueia a força contraeletromotriz do motor vinda do boost, e é o **mesmo bloco do Caso A** |

### 5.3 Estágio de entrada U1 TPS259474A (12 V)

- ILIM de 5,0 A: R = 3334 / 5 = 667 Ω, então usar 665 Ω, que dá 5,01 A. Isso cobre a carga de 12 V de 2 A mais a entrada do boost de 2,24 A com 1 A na saída (5.4), total de 4,24 A de pico; 2,67 A típico (2 A + 0,67 A).
- OVLO de 14,4 V / liberação em 13,08 V (110 kΩ / 10,0 kΩ, como em 4.4). A liberação em 13,08 V fica acima do maior barramento normal (12,82 V, seção 2), então não há trava falsa (DEDUÇÃO).
- UVLO de 10,87 V / 9,88 V (80,6 kΩ / 10,0 kΩ). PG em 11,59 V (86,6 kΩ / 10,0 kΩ).
- dVdt de 3,9 nF (carga de cerca de 960 µF, inrush de cerca de 0,5 A; mesma aritmética de 4.4).
- Perda: típica 2,67² × 0,0282 = 0,20 W; pior caso 4,24² × 0,045 = 0,81 W durante os picos (precisa de cobre; o RθJA do encapsulamento não foi lido - NÃO VERIFICADO).
- Tensão na carga: barramento de 12,38 a 12,82 V (seção 2); menos a queda no U1 (0,08 V típ., 0,19 V a 4,24 A no pior caso) e nos chicotes (supor 0,05 V na entrada e 0,05 V na saída); resultado **12,04 a 12,64 V**. Isso está dentro de 12,0 a 13,0 V, mas com apenas 40 mV de margem no extremo inferior, e a queda varia com a corrente do motor porque o boost puxa pelo mesmo caminho (DEDUÇÃO).

### 5.4 U2 boost LM51571 (números D11 - VERIFICADOS)

- **Saída**: VREF de 1,00 V (0,99 a 1,01). RFBT 232 kΩ / RFBB 10,0 kΩ, 0,1 %: 1 × (1 + 23,2) = **24,2 V**; pior caso 23,91 a 24,49 V. Depois do U3 (0,06 a 0,25 V): 23,66 a 24,43 V, dentro de 23 a 25 V.
- **Frequência**: RT de 49,3 kΩ dá 440 kHz típ. (tabela do D11). Usar 49,9 kΩ, cerca de 435 kHz (DEDUÇÃO por interpolação: RT × f fica em cerca de 21,7e9 nos dois pontos mais baixos da tabela).
- **Ciclo de trabalho** com a entrada mínima de 12,0 V (VF de 0,5 V): D = 1 − 12,0 / (24,2 + 0,5) = 0,514; Dmax é de pelo menos 90 % em baixa frequência (D11), então há folga ampla.
- **Corrente de entrada** com 1 A na saída, η de 90 % (DEDUÇÃO): 24,2 / 0,9 / 12,0 = 2,24 A. A 0,3 A: 0,67 A.
- **Indutor** de 15 µH XAL7070-153MEC (mesma peça do Caso A): ΔI = Vin × D / (f L) = 12,0 × 0,514 / (435e3 × 15e-6) = 0,95 A.
  - Pico = 2,24 + 0,47 = 2,71 A, abaixo do limite mínimo de 4,33 A.
  - Saída máxima antes do limite: (4,33 − 0,47) × (1 − 0,514) × 0,9 = 1,69 A.
  - O Isat do indutor deve superar o limite máximo de 5,67 A para sobrecargas severas; deduzido em cerca de 6 a 7 A (NÃO VERIFICADO, ver 4.4).
- **Zero no semiplano direito**: f(RHPZ) = Vout × (1 − D)² / (2π L Iout) = 24,2 × 0,236 / (2π × 15e-6 × 1) = 60,6 kHz. Manter o cruzamento da malha em 12 kHz ou abaixo (f(RHPZ) / 5). Rede de COMP pela calculadora de início rápido do LM5157 da TI (citada no D11; não aberta).
- **Diodo** D2 PDS360: 60 V e 3 A nominais; média de 1 A, pico de 2,71 A; perda de cerca de 1 × 0,5 = 0,5 W a 1 A, 0,15 W a 0,3 A (D17; DEDUÇÃO).
- **Chave**: corrente RMS ≈ Iin × √D = 2,24 × 0,717 = 1,61 A; perda de condução 1,61² × 0,09 = 0,23 W (90 mΩ máx., D11).
- **Capacitores de saída**: ripple = Iout × D / (f C). Para 100 mV (a especificação de ripple do 24 V da PPQ é 150 mVp-p, R8): C = 1 × 0,514 / (435e3 × 0,1) = 11,8 µF efetivos. Usar 4 × GRM32ER71H106KA12L (cerca de 16 µF efetivos em 24 V, DEDUÇÃO), o que dá cerca de 74 mV, mais os 2 × 470 µF depois do U3.
- **Soft-start**: ISS de 10 µA (D11). t ≈ CSS × VREF / ISS (forma por DEDUÇÃO). 100 nF dá 10 ms.
- **UVLO/EN**: 1,5 V subindo, corrente de histerese de 5 µA (D11). 60,4 kΩ sobre 10,0 kΩ a partir do 12V_PROT dá partida em 1,5 × 70,4 / 10 = 10,56 V; histerese de cerca de 5 µA × 60,4 kΩ = 0,30 V (DEDUÇÃO). O PG do U1 (dreno aberto) neste nó mantém o boost desligado até o estágio de entrada de 12 V estar bom.
- **MODE**: 62,0 kΩ para AGND: hiccup ligado, espalhamento espectral desligado (D11).
- **OVP**: FB em 107 a 113 % para o chaveamento: 25,9 a 27,3 V (D11), então o boost para se o U3 abrir com carga.
- **PGOOD** (FB abaixo de 90 %, 21,8 V): máximo absoluto de 18 V e absorção limitada a 1 mA acima de VBIAS (D11). Pull-up para 12V_PROT por 100 kΩ, e daí para o SHDN do U3 (conferir a polaridade no D1 - NÃO VERIFICADO).
- **BIAS** a partir do 12V_PROT.

### 5.5 U3 TPS26600 na saída do boost

Idêntico ao 4.2: ILIM de 10,0 kΩ (1,2 A), cadeia OV-UV de 210 kΩ / 3,24 kΩ / 10,0 kΩ (26,6 V / 20,1 V), dVdT de 220 nF, MODE aberto, 2 × EEU-FC1V471 + SMBJ26A depois dele. Mesma aritmética de força contraeletromotriz (4.3).

### 5.6 Comportamento em falha no Caso B

| Falha | O que acontece | Rótulo |
|---|---|---|
| Driver do motor de passo em curto | O U3 dispara (disjuntor em 1,17 A / rápido em 2,26 A); o boost vai para o seu OVP ou hiccup e se recupera | D1, D11; DEDUÇÃO |
| Ventilador / motor de 12 V em curto | O U1 dispara em 5 A; **a placa inteira, incluindo o 24 V, desliga** e tenta de novo a cada 110 ms | D3; DEDUÇÃO |
| AC-DC dispara (faixa de OVP de 13,8 a 16,2 V) | O OVLO do U1 abre em 14,4 V. Entre 13,0 e 14,4 V as câmeras ficam expostas; a disciplina no ajuste importa | D15, D3; DEDUÇÃO |
| Barramento invertido | O U1 bloqueia até −15 V; o TVS bidirecional fica inativo | D3, D16; DEDUÇÃO |

Para isolar melhor as falhas no Caso B, dividir o U1 em dois TPS259474A (um para o 12V_OUT em 3,3 A, outro para a entrada do boost em 3,5 A). Isso custa uma peça a mais e ainda deixa o 12V_CAM dependente do ajuste do barramento.

---

## 6. BOMs

Todos os valores das seções 4 e 5. "Alt." = alternativa aceitável. Tolerância e tensão dos passivos conforme indicado.

### 6.1 Caso A (barramento de 24 V) - recomendado

| Ref. | Função | MPN (base) | Alt. | Valores principais | Rótulo |
|---|---|---|---|---|---|
| U1 | Fusível eletrônico de 24 V | TI TPS26600 (PWP HTSSOP-16 ou RHF VQFN-24) | ADI LTC4368-2 + 2 N-FETs + RSENSE; TI TPS26630 + FET de bloqueio | RILIM 10,0 kΩ; R1/R2/R3 210 k / 3,24 k / 10,0 k; CdVdT 220 nF; MODE aberto | D1, D4, D2 VERIFICADOS |
| U2 | Buck | TI LM76003 (RNP WQFN-30) | ADI MAX17503 (2,5 A); TI LMR33630 (só atrás de corte de OV) | RFBT 115 kΩ 0,1 %, RFBB 10,0 kΩ 0,1 %; EN 140 k / 10,0 k; RT aberto; SS aberto | D6, D8, D7 VERIFICADOS |
| U3 | Fusível eletrônico de 12 V | TI TPS259474A | TPS259474L (trava) | RILM 1,00 kΩ; OVLO 110 k / 10,0 k; EN 80,6 k / 10,0 k; PGTH 86,6 k / 10,0 k; CdVdt 3,9 nF | D3 VERIFICADO |
| L1 | Indutor do buck | Coilcraft XAL7070-153MEC (15 µH) | - | DCR 25,7 mΩ; Isat a confirmar | D18 VERIFICADO (Isat NÃO VERIFICADO) |
| D1 | TVS do barramento | Vishay SMBJ33CA (ex.: código de rolo -E3/52) | - | VWM 33 V, VBR 36,7 V mín., VC 53,3 V | D16 VERIFICADO (código de rolo pelo padrão de pedido da Vishay) |
| D2 | Bloqueio reverso do buck | Diodes PDS360-13 | - | 60 V, 3 A, POWERDI5 | D17 VERIFICADO |
| D3 | Grampo do 24 V | Vishay SMBJ26A | - | VWM 26 V, VBR 28,9 a 31,9 V | D16 VERIFICADO |
| C 24V | Volume do motor | Panasonic EEU-FC1V471 × 2 | - | 470 µF 35 V | D21 VERIFICADO |
| C 12V | Volume do 12 V | Panasonic EEU-FC1V471 × 1 | - | 470 µF 35 V | D21 VERIFICADO |
| Cin | Entrada do buck | Murata GRM32ER71H106KA12L × 2 | Taiyo Yuden UMK325AB7106KM-T | 10 µF 50 V X7R 1210 | D19 VERIFICADO |
| Cout | Saída do buck | Murata GRM32ER71E226KE15L × 3 | - | 22 µF 25 V X7R 1210 | D20 VERIFICADO |
| C volume entrada | Amortecimento do cabo | Eletrolítico de 100 µF 50 V baixa ESR | - | - | MPN não verificado |
| Diversos | Apoio do LM76003 | 470 nF BOOT, 2,2 µF VCC, 1 µF BIAS (valores da tabela de pinos) | - | - | D6 VERIFICADO |
| F1 | Fusível de reserva | Fusível SMD, cerca de 4 A, 32 V ou mais | - | - | MPN não verificado |

### 6.2 Caso B (barramento de 12 V)

| Ref. | Função | MPN (base) | Alt. | Valores principais | Rótulo |
|---|---|---|---|---|---|
| U1 | Fusível eletrônico de entrada de 12 V | TI TPS259474A | 2 × TPS259474A (dividido) | RILM 665 Ω; OVLO 110 k / 10,0 k; EN 80,6 k / 10,0 k; PGTH 86,6 k / 10,0 k; 3,9 nF | D3 VERIFICADO |
| U2 | Boost | TI LM51571 (RTE WQFN-16) | TI TPS55340; TI LM5157 (limite de 6,5 A); ADI LT8362 se a corrente do 24 V ficar abaixo de cerca de 0,7 A | RFBT 232 kΩ 0,1 %, RFBB 10,0 kΩ 0,1 %; RT 49,9 kΩ; CSS 100 nF; UVLO 60,4 k / 10,0 k; MODE 62,0 kΩ | D11, D12, D13 VERIFICADOS |
| U3 | Fusível eletrônico / desconexão da saída de 24 V | TI TPS26600 | como no Caso A | como no Caso A | D1 VERIFICADO |
| L1 | Indutor do boost | Coilcraft XAL7070-153MEC | - | 15 µH | D18 VERIFICADO (Isat NÃO VERIFICADO) |
| D2 | Retificador do boost | Diodes PDS360-13 | - | 60 V 3 A | D17 VERIFICADO |
| D1 | TVS do barramento | Vishay SMBJ15CA | - | VWM 15 V, VC 24,4 V | D16 VERIFICADO |
| D3 | Grampo do 24 V | Vishay SMBJ26A | - | - | D16 VERIFICADO |
| Cout boost | | Murata GRM32ER71H106KA12L × 4 | Taiyo Yuden UMK325AB7106KM-T | 10 µF 50 V | D19 VERIFICADO |
| Cin boost | | Murata GRM32ER71E226KE15L × 2 | - | 22 µF 25 V | D20 VERIFICADO |
| C volume | 24 V × 2, 12 V × 1 | Panasonic EEU-FC1V471 | - | 470 µF 35 V | D21 VERIFICADO |
| Diversos | Apoio do LM51571 | VCC: 5 Ω em série com 1 µF (tabela de pinos) | - | - | D11 VERIFICADO |
| F1 | Fusível de reserva | Fusível SMD, cerca de 7 A, 32 V ou mais | - | - | MPN não verificado |

### 6.3 Peças comuns aos dois casos

O bloco TPS26600, o TPS259474A, o XAL7070-153MEC, o PDS360, o SMBJ26A, o EEU-FC1V471 e os dois MLCCs são comuns aos dois projetos. Só mudam o CI conversor, o TVS de entrada e os valores dos resistores (DEDUÇÃO). Isso permite adiar a decisão: um layout com os dois footprints é possível, mas não recomendado (acrescenta caminhos não testados).

### 6.4 Pendências antes da compra

- Sufixos de encomenda do TPS26600, TPS259474A, LM76003, LM51571 (NÃO VERIFICADO).
- Isat do XAL7070-153; limite de corrente do lado alto do LM76003 (NÃO VERIFICADO).
- MPN do fusível (nenhum verificado); MPN do eletrolítico de entrada de 100 µF / 50 V.
- Polaridade do SHDN do TPS2660, ligação do RTN e limite térmico de partida, pela seção de aplicação do D1.
- Ciclo de vida do GRM32ER71H106KA12L: a DigiKey o mostra como descontinuado lá (D19, VERIFICADO); um trecho de resultado de busca dizia que a Mouser o lista com fim de vida programado (NÃO VERIFICADO). Preferir o substituto Taiyo Yuden ou o que a PCBWay tiver em estoque com a mesma especificação.
- O CI driver do motor de passo da LME e a capacitância de entrada da LME (não estão nas páginas do manual lidas).

---

## 7. Notas de layout (os dois casos)

1. **Entrada**: conector, fusível e TVS juntos na borda da placa; TVS para o terra pelo caminho mais curto e largo. Eletrolítico do barramento ao lado do TVS.
2. **TPS26600**: o cobre do RTN/PowerPAD é uma ilha local separada, ligada ao terra do sistema só como mostra o circuito de aplicação do D1, não por ligação direta ao plano (aviso do D1). Várias vias do PowerPAD para essa ilha. RILIM e RIMON curtos e longe dos nós de chaveamento (D1).
3. **TPS259474A**: QFN de 2 × 2 mm; cobre largo de IN/OUT em duas camadas, com matrizes de vias para o calor; RILM junto ao pino.
4. **Malha quente do buck** (Caso A): Cin de PVIN para PGND o mais perto possível (a tabela de pinos do D6 insiste nisso); cobre do SW só do tamanho que o pad do indutor exige; divisor do FB junto ao pino FB, longe do SW e do L1; EP soldado com vias térmicas para um plano de terra interno.
5. **Malha quente do boost** (Caso B): os pinos SW da chave, o D2 e o Cout formam a malha de di/dt alto; mantê-la mínima. O lado de entrada do indutor tem di/dt baixo. Peças de COMP e FB perto do AGND, que se liga ao PGND num único ponto.
6. **Terra**: 4 camadas, cobre externo de 2 oz; um plano de terra contínuo. Rotear o retorno do motor de 24 V e o retorno do 12V_CAM de forma que a corrente do motor não passe sob o caminho de saída do 12V_CAM: pinos separados no conector de saída e um ponto estrela no conector de entrada (DEDUÇÃO).
7. **Capacitores de volume** nos conectores de saída (atendem ao cabo e aos pulsos da carga); MLCCs no conversor.
8. **Pads de teste** em todo trilho, todo PG/FLT e IMON; LEDs de status nos FLT/PG de U1/U3.
9. **Montagem na PCBWay**: pads expostos de QFN precisam de via-in-pad tampada/coberta ou vias logo fora do pad, com abertura de stencil em janelas para evitar vazios e flutuação; pedir raio X ou AOI em U1 a U3. Marcas de polaridade no PDS360, no SMBJ26A (unidirecional) e nos eletrolíticos; os TVS CA não têm polaridade (D16).

---

## 8. Qual barramento deixa os dois trilhos mais simples e robustos

| Critério | Caso A, barramento de 24 V | Caso B, barramento de 12 V |
|---|---|---|
| Precisão do 12V_CAM | regulado na placa: 12,17 a 12,68 V no pior caso na carga, independente do ajuste da AC-DC e do cabo | definido pelo trimpot da AC-DC, ±1 % mais temperatura mais queda no cabo e no fusível eletrônico: 12,04 a 12,64 V, e varia com a corrente do motor |
| Acoplamento do motor na alimentação das câmeras | os pulsos do motor ficam no 24 V; o buck os rejeita | a corrente de entrada do boost divide o caminho de 12 V com as câmeras |
| Comportamento natural do conversor | buck: 0 V quando desligado, limite ciclo a ciclo e hiccup em curtos | boost: Vin − VF quando desligado, sem limite de curto-circuito; precisa de uma desconexão extra |
| Exposição a falha da AC-DC | disparo até 33,6 V é barrado em 26,6 V no 24 V; o 12 V não é afetado | a faixa de OVP da unidade de 12 V (13,8 a 16,2 V) fica acima da tolerância das câmeras; depende do OVLO de 14,4 V |
| Corrente do barramento | 1,42 A típico, 2,12 A de pico | 2,67 A típico, 4,24 A de pico |
| Peças extras | Schottky D2 (0,56 W) | nada extra, mas o fusível eletrônico de entrada carrega tudo |
| Isolamento de falhas | 12 V e 24 V protegidos separadamente | uma falha no 12 V derruba também o 24 V, a menos que o U1 seja dividido |
| Dissipação do conversor | cerca de 1,6 W a 2 A no 12 V | cerca de 0,8 W a 0,3 A no 24 V (pico de cerca de 2,7 W a 1 A) |

**Recomendação: barramento de 24 V (Caso A)** (DEDUÇÃO). O trilho das câmeras, que tem a janela mais apertada (+1/−0 V, possivelmente ±0,5 V), é regulado localmente e fica isolado do motor e do cabeamento. O único trilho tirado direto do barramento é o de tolerância mais folgada (24 V ± 1 V). O buck tolera curto-circuito por natureza, a corrente do barramento cai pela metade e cada trilho mantém a própria proteção. O Caso B é viável com o projeto da seção 5, mas entrega a precisão do trilho das câmeras a um trimpot na unidade AC-DC e precisa de mais lógica de proteção para que o boost se comporte como um trilho chaveado.

Não decidido aqui: os trilhos de 5,3 V e 3,3 V (classe de 10 A) também virão deste barramento; um buck de 24 V para 5,3 V a 10 A opera com D de cerca de 0,22, o que é rotineiro, então esse lado não pesa contra o 24 V (DEDUÇÃO). Conferir no documento correspondente.

---

## 9. Verificações de bancada antes de a placa entrar no scanner

1. Carga eletrônica: 12V_OUT a 0,2 / 2 / 3 A, registrar a tensão no conector de saída; deve ficar entre 12,2 e 12,8 V.
2. 24V_OUT a 0,3 A e a 1 A pulsado (1 kHz, 50 %); ripple abaixo de 150 mVp-p com banda de 20 MHz (método da Mean Well, R8).
3. Curto no 24V_OUT e no 12V_OUT (um de cada vez): confirmar o disparo, o período de religamento e as temperaturas dos encapsulamentos.
4. Conexão a quente do barramento com 1 m de cabo: sobressinal na entrada abaixo de 40 V (Caso A) ou 20 V (Caso B).
5. Inverter o barramento brevemente com uma fonte com limite de corrente: sem danos, fusível intacto.
6. Força contraeletromotriz: no scanner, capturar o 24V_OUT durante a parada mais rápida do carro; ele deve ficar abaixo de 26 V.
