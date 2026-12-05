# 06 - Sequenciamento, auxílio de power-good / reset e camada de proteção (Fonte v2)

English version: [06-sequencing-reset-protection.en.md](06-sequencing-reset-protection.en.md)

Data: 5 dez. 2026. Status: projeto no papel. Nada aqui foi montado, simulado ou medido.
Escopo: a camada de supervisão da PCB de baixa tensão sob medida que substitui a Mean Well PPQ-1003D no HP Designjet 815mfp (Contex GB67M, placa principal SUCF01). Ela fica entre o barramento de 24 V (doc 02) e os conversores/fusíveis eletrônicos dos trilhos (docs 03 e 05, e o documento do 3,3 V que ainda será escrito). Os IDs de requisito (R-xxx) se referem ao [`01-requirements.md`](01-requirements.md).

## Resumo (pt-BR)

- **Sequenciador recomendado: ADI ADM1186-1** (4 canais, QSOP-20). Ele liga os trilhos em ordem e **confere cada um** (limiar de 0,6 V ±0,8 %) antes de passar ao próximo. Desliga na ordem inversa e corta tudo em microssegundos se algum trilho cair. Não precisa de firmware. O LM3880 foi descartado: se o enable cai no meio da partida, ele termina de ligar e só desliga uns 120 ms depois, o pior caso para uma queda de rede.
- **Ordem padrão, tipo ATX (R-SEQ-01):** 3,3 V, 5,3 V e 12 V saem juntos por fusíveis eletrônicos com rampas de 4,9 / 5,4 / 5,2 ms. O 5,3 V sobe mais rápido que o 3,3 V e um Schottky SS34 garante 5,3 V ≥ 3,3 V − ~0,3 V. Os 24 V (motor) só ligam depois dos três conferidos. Pontes de 0 Ω permitem trocar a ordem sem refazer o layout.
- **Partida limpa:** os trilhos ficam desligados até o barramento passar de 22,3 V e ficar estável por **1,03 s** (TPS3808 com CT = 180 nF). Depois vêm rampas rápidas e monotônicas, parecidas com a reconexão a quente que "conserta" o scanner hoje.
- **Queda de rede:** abaixo de 20,5 a 20,8 V o PWR_OK cai na hora; 1 ms depois desliga o 24 V e 3 ms depois o resto, com descarga ativa. Só religa depois de **no mínimo 1,03 s desligado**, o que garante reset completo da placa (que não tem watchdog).
- **Proteções:** OVP independente por trilho (TPS3700) que corta tudo e trava. Crowbar com SCR no 3,3 V e no 5,3 V. Fusíveis eletrônicos com limite de corrente e corte por sobretensão. Proteção contra inversão de polaridade e TVS na entrada. Sensor de temperatura (100 °C). Três travas de falha com LEDs e um botão REINICIAR, que também serve para fazer um ciclo de energia limpo quando o scanner trava.
- **Saída opcional de reset** num conector reserva: dreno aberto ativo baixo (nPWR_OK) e, por opção na montagem, ativo alto de 5,3 V. **Não ligar no pino 110 da CPU** antes de identificar o gerador de reset da placa: puxar esse pino para baixo *solta* o reset.
- Pontos que contrariam o doc 01 (para decidir): descarga até 10 % em ~11 ms, e não em 1 ms; trava na primeira falha de corrente, e não após 3 tentativas; o limite de subtensão do 24 V tem de ficar abaixo do limite do barramento.

## 0. Como ler este arquivo

- **VERIFICADO**: lido por mim nesta sessão na página ou datasheet do fabricante cuja URL aparece na mesma linha. Os datasheets foram lidos por uma ferramenta de busca com extração de texto, então os números de página não são dados.
- **NÃO VERIFICADO**: não confirmado numa fonte que abri (conhecimento geral de engenharia, ou um valor que não encontrei).
- **DEDUÇÃO**: raciocínio de projeto ou aritmética minha sobre números VERIFICADOS.
- Os fatos do projeto (CPU, FPGAs, comportamento da PPQ) vêm dos relatórios do repositório indicados entre colchetes, por ex. [P08 §1] = `research/psu/08-...md` seção 1, [L05] = `analysis/links/05-boot-flash-reset-serial.md`.
- Não há citações literais; tudo está parafraseado.

**Premissas tiradas dos documentos irmãos (não reverificadas aqui)**: barramento = 24 V da unidade AC-DC Mean Well escolhida no doc 02 (hold-up de 16 ms); trilho de 24 V = barramento passando por um fusível eletrônico TPS26600 (doc 05); trilho de 12 V = buck com PGOOD alimentando um fusível eletrônico TPS259474 cujo nó EN/UVLO é um divisor a partir da saída do buck (doc 05); trilho de 5,3 V = controlador buck síncrono com RUN (limiar de 1,2 V, divisor de UVLO do barramento) e PGOOD em dreno aberto, soft-start de 13 ms (doc 03). Supõe-se que o conversor de 3,3 V tenha o mesmo tipo de interface. Se um documento irmão mudar, reconferir as seções 3 e 6.

---

## 1. O que as cargas precisam e o que o original fazia

| Fato | Consequência para esta camada | Rótulo / fonte |
|---|---|---|
| APEX 20KE e FLEX 6000: subida de VCC ≤ 100 ms e monotônica; qualquer ordem entre VCCINT/VCCIO; os pinos podem ser acionados antes da alimentação | Cada trilho deve subir uma vez, de forma monotônica, bem abaixo de 100 ms; a ordem entre 3,3 V e 5,3 V não é ditada pelos FPGAs | VERIFICADO em [P08 §1.1-1.2] |
| Brown-out do FPGA em modo de usuário: para, mantém nSTATUS baixo, precisa ser reconfigurado; nos esquemas passivos o host o reinicia | Um afundamento parcial é pior que um ciclo de energia limpo | VERIFICADO em [P08 §1.3] |
| 386EX (peça de 5 V): VCC de 4,5 a 5,5 V, máx. absoluto 6,5 V, outros pinos de −0,5 V a VCC + 0,5 V; RESET ativo ALTO no pino 110, entrada Schmitt, sem filtro de ruído, ≥ 16 ciclos de CLK2 | (a) Nenhum sinal de 3,3 V pode acionar um pino da CPU enquanto o 5 V da CPU estiver ausente → **o 5,3 V não pode ficar atrás do 3,3 V**. (b) O auxílio de reset precisa ser uma borda limpa e respeitar a polaridade ativa alta | VERIFICADO em [P08 §2], [L05 §2, §4] |
| Sem watchdog de firmware; uma CPU liberada de forma ruim fica travada até um ciclo de energia | Nunca reaplicar energia a uma placa parcialmente carregada; impor um tempo mínimo desligado com os trilhos descarregados | VERIFICADO em [L05 §2.4] |
| Flash do tipo Am29F (IDs batem com o Am29F160D): bloqueio de escrita abaixo de VLKO, 3,2 a 4,2 V; tVCS de 50 µs | Uma rampa rápida e monotônica do 5,3 V encurta o tempo passado entre VLKO e 4,5 V | VERIFICADO em [P08 §3], [L05 §1.3] |
| O MIC29302 (núcleo de 1,8 V do APEX) é alimentado por um trilho da fonte; enable liga em ≥ 2,4 V e desliga em ≤ 0,8 V; carga mínima de 7 mA | O núcleo de 1,8 V herda a forma da rampa do seu trilho de entrada, então a rampa do trilho de entrada precisa ser monotônica | VERIFICADO em [P08 §5] |
| PPQ-1003D: estabelecimento de 800 ms, subida de 50 ms, sem power-good, sem ordem de trilhos declarada, OVP com trava | O scanner conviveu com trilhos subindo de forma mais ou menos simultânea em cerca de 50 ms. O plano abaixo fica dentro desse envelope (todos os trilhos lógicos em ~6 ms, o 24 V em ~0,2 s) | VERIFICADO em [P07 §1], [P08 §6.1] |
| Na PPQ, o 3,3 V vem de um mag-amp no enrolamento de 5 V, que só consegue subtrair desse enrolamento | O 3,3 V muito provavelmente subia junto com o 5 V ou um pouco depois; o ATX também exige 5 V ≥ 3,3 V durante a rampa | Mag-amp VERIFICADO em [P14 §2.1]; ordem por DEDUÇÃO; regra ATX VERIFICADA em [P08 §6.3] |
| Partida da placa "consertada" pela reconexão a quente (borda rápida, nova tentativa de reset) | Uma rampa rápida, limpa e monotônica depois de um barramento estável é o equivalente controlado mais próximo | DEDUÇÃO a partir de [P07 §3], [L05 §2.5] |
| Mapa de cargas: 3,3 V e 5,3 V alimentam a SUC **e** a placa de interface (IMB/IMD); 12 V alimenta a LME, as placas de câmera, motores e ventilador; 24 V só o driver do motor de passo na LME | A placa de interface e a placa principal precisam ver o *mesmo* nó de trilho, comutado pelo mesmo fusível eletrônico | VERIFICADO em [P04 §1] |

### 1.1 Riscos de latch-up e de alimentação reversa (DEDUÇÃO salvo indicação)

1. **3,3 V antes de 5,3 V**: as saídas de 3,3 V (FPGAs, placa de interface, lógica LVC) acionariam um 386EX sem alimentação, fora do seu limite de VCC + 0,5 V. Caminho clássico de latch-up/alimentação reversa → **proibido**. Proteção: o fusível eletrônico do 5,3 V sobe mais rápido (0,98 V/ms) que o do 3,3 V (0,68 V/ms), mais um Schottky SS34 do 3,3 V (anodo) para o 5,3 V (catodo). Se o 3,3 V algum dia sair na frente, o diodo alimenta o 5,3 V a partir do 3,3 V e mantém V5,3 ≥ V3,3 − VF.
2. **5,3 V antes de 3,3 V**: as saídas da CPU acionam peças de 3,3 V sem alimentação. Os FPGAs toleram isso (VERIFICADO em [P08 §1]). Os chips 1394 da placa de interface: NÃO VERIFICADO. Essa é a ordem ATX que a placa já aceita, então é o risco menor e é mantido curto (defasagem ≤ ~1 ms na configuração padrão).
3. **Trilho de 3,3 V parcialmente alimentado de forma reversa**: enquanto o 3,3 V está desligado e o 5,3 V ligado, os diodos de grampeamento dentro das peças de 3,3 V podem levantar o trilho de 3,3 V a um nível indefinido. O FET de descarga do 3,3 V (ligado sempre que o 3,3 V está desabilitado) o mantém perto de 0 V.
4. **12 V / 24 V antes da lógica**: drivers de motor e de lâmpada com a lógica sem alimentação podem ligar saídas sem controle. Por isso a lógica vem primeiro e o 24 V por último; no desligamento, o 24 V sai primeiro.
5. **Placa de interface vs. placa principal**: se cada placa tivesse o seu próprio fusível eletrônico, um poderia disparar enquanto o outro continua alimentado, e os sinais do J21 alimentariam de forma reversa a placa desligada. **Regra: um fusível eletrônico por trilho, alimentando um nó de trilho, e os fios das duas placas saem desse nó.** O sensoriamento (ADM1186, TPS3700, crowbar) fica nesse nó.
6. **PC host pelo FireWire**: com o scanner desligado e o cabo 1394 ligado a um PC energizado, o PHY pode ser alimentado de forma reversa pelo cabo. NÃO VERIFICADO; medir o trilho de 3,3 V com o scanner desligado e o cabo conectado (teste TP-B5 na seção 8).
7. **Nossas próprias saídas alimentadas de forma reversa pelo scanner**: os fusíveis eletrônicos escolhidos bloqueiam corrente reversa ou estão desligados. Os conversores não veem pré-polarização porque funcionam atrás de fusíveis eletrônicos abertos (seção 3.2).

---

## 2. Diagrama de blocos (texto)

```
 J_BUS 24 V ──F1──┬─ D1 SMBJ33CA (bidir TVS)
                  │
                  └─ Q1 CSD18532Q5B (reverse block, driven by U1 B_GATE; Q2 BSS138 on DRV)
                        │ node VIN_P ──► U2 TPS7A1633 ──► VAUX 3.3 V (housekeeping, always on)
                        │            └─► LED "VIN" (green)
                  U1 TPS26631 eFuse: UVLO 16.8/15.7 V, OVP 27.7 V, ILIM 6 A, dVdT 220 nF, auto-retry,
                        │         SHDN ◄── latched OV (L_OV)
                        ▼
                  VBUS_P ── C_BULK 4 × 1000 µF/35 V
                   │   │
                   │   └─► rail converters (always enabled by their own bus-UVLO; killed only by L_OV)
                   │          3V3_CONV  5V3_CONV  12V_CONV   (24 V = VBUS_P)
                   │             │          │         │           │
                   │        U14 eFuse  U15 eFuse  12 V eFuse  24 V eFuse     ◄── EN nodes = AND of:
                   │        TPS259822  TPS259823  TPS259474   TPS26600            converter PGOOD,
                   │             │          │         │           │               CTRL_x (sequencer),
                   │          3V3_OUT    5V3_OUT   12V_OUT     24V_OUT            input-UVLO divider
                   │             │ SS34 ►───┤         │           │
                   │      crowbar SCR1  crowbar SCR2  │           │
                   │      discharge Q   discharge Q  discharge Q discharge Q
                   │             └────────┴─────────┴───────────┴──► JST VH outputs (doc 07)
                   │
                   └─► U3 TPS3808 "BUS/RUN": SENSE = VBUS_P divider + hysteresis, CT 180 nF (1.03 s),
                          MR# ◄── any latched fault, RESTART button
                          RESET = RUN ──► U4 ADM1186-1 UP and DOWN
                                     └──► U5 TPS3808 "POK" MR#
 U4 ADM1186-1: VIN1..4 = UV dividers on 3V3_OUT, 5V3_OUT, 12V_OUT, 24V_OUT
               OUT1..4 ──0 Ω link matrix──► CTRL_3V3, CTRL_5V3, CTRL_12, CTRL_24
               FAULT ◄─► L_PWR latch;   PWRGD ──► U5 SENSE
 U5 TPS3808 "POK": CT 39 nF (223 ms) ──► nPOK ──► PWR_OK LED, monitor header,
                                                optional nPWR_OK_OD / RESET_HOLD_H (header J_RST, DNP)
 U6..U9 TPS3700 OV comparators (one per rail, converter side) ──► OV_N ──► L_OV
 U13 TMP302C (100 °C) ──► L_OT
 U10..U12 SN74LVC1G74 latches L_OV, L_PWR, L_OT ──► red LEDs; Q# ──► U3 MR# (blocks restart)
 S1 RESTART/CLEAR: clears latches (CLR#) and forces an orderly power cycle (MR#)
```

(Legenda: bidir TVS = TVS bidirecional; reverse block = bloqueio reverso; housekeeping, always on = auxiliar, sempre ligado; latched OV = OV travada; rail converters = conversores dos trilhos, sempre habilitados pelo próprio UVLO do barramento e desligados só pela L_OV; EN nodes = AND of = nós EN = E lógico de PGOOD do conversor, CTRL_x (sequenciador) e divisor de UVLO de entrada; discharge Q = FET de descarga; JST VH outputs = saídas em conectores JST VH; divider + hysteresis = divisor + histerese; any latched fault, RESTART button = qualquer falha travada, botão REINICIAR; UV dividers = divisores de UV; 0 Ω link matrix = matriz de pontes de 0 Ω; latch = trava; monitor header = conector de monitoração; optional ... DNP = opcional, não montado; OV comparators (one per rail, converter side) = comparadores de OV, um por trilho, lado do conversor; red LEDs = LEDs vermelhos; blocks restart = bloqueia o religamento; clears latches and forces an orderly power cycle = limpa as travas e força um ciclo de energia ordenado.)

---

## 3. Sequenciamento da alimentação

### 3.1 Opções de implementação comparadas

| Opção | O que é | Confere o trilho antes do próximo passo | Ordem de desligamento | Comportamento se o enable cair no meio da partida | Esforço de configuração | Veredito |
|---|---|---|---|---|---|---|
| PG→EN em cascata | O PG de cada conversor habilita o seguinte, RC para os atrasos | Sim, implicitamente | Não invertida (derrubar o primeiro EN desmonta a cadeia na ordem direta ou tudo de uma vez) | A cadeia desmonta | Nenhum | Viável, mas sem ordem inversa, sem trava de falha, sem PG central; DEDUÇÃO |
| **TI LM3880** | 3 sinais em dreno aberto, atrasos fixos de 2/10/16/30/60/120 ms (±15 %, ±20 % para 2 ms), desligamento em ordem inversa, SOT-23-6, VCC de 2,7 a 5,5 V | **Não** (temporizador em malha aberta) | Invertida | Se o EN cair depois de td1, ele **termina a energização** e então desliga cerca de 120 ms depois do último sinal | Só o código de pedido | Rejeitado para este uso: o comportamento no meio da partida é exatamente o errado para um brown-out. VERIFICADO https://www.ti.com/lit/gpn/LM3880 |
| **ADI ADM1186-1** | 4 comparadores de UV (0,6 V, 0,8 % no pior caso), 4 enables em dreno aberto, atrasos por capacitor (t = C × 0,1 s/µF, 1 a 220 ms), temporizador de mascaramento, desligamento em ordem inversa, FAULT (bidirecional), PWRGD, SEQ_DONE, QSOP-20, VCC de 2,7 a 5,5 V | **Sim** (cada VIN precisa atingir o limiar dentro do mascaramento) | Invertida, mesmos atrasos | Borda de descida no DOWN durante a energização = falha interna → todas as saídas desligam de uma vez | Só resistores e capacitores | **Recomendado.** VERIFICADO https://www.analog.com/media/en/technical-documentation/data-sheets/adm1186.pdf |
| ADI LTC2937 | Sequenciador/supervisor de 6 canais, 12 comparadores de UV/OV programáveis (±0,75 %), configuração em EEPROM e registro de falhas, I2C/SMBus, 2,9 a 16,5 V, QFN-28 | Sim | Programável | Programável | Precisa ser programado (LTpowerPlay + adaptador I2C) | Capaz, mas exige um fluxo de programação; QFN. VERIFICADO https://www.analog.com/en/products/ltc2937.html |
| TI UCD90120A | Sequenciador/monitor PMBus de 12 trilhos, ADC de 12 bits, 4 limiares de UV/OV por trilho, registro de falhas, watchdog, VQFN de 64 pinos, Iq de cerca de 50 mA | Sim | Programável | Programável | GUI Fusion Digital Power Designer + adaptador PMBus | Exagero, QFN de 9 × 9 mm, risco de configuração parecido com firmware. VERIFICADO https://www.ti.com/product/UCD90120A |
| TI TPS38700 (provavelmente o que "TPS3870x" quer dizer) | Sequenciador multicanal programável por I2C com watchdog de janela, até 12 canais, VQFN-24 | Não conferido | Não conferido | Não conferido | Programação por I2C | Não avaliado a fundo; visto só em trechos de busca de espelhos de datasheet (por ex. https://www.alldatasheet.com/datasheet-pdf/pdf/2122823/TI1/TPS38700801NRGER.html). NÃO VERIFICADO |
| MCU pequeno | Temporizadores em firmware | Conforme o código | Conforme o código | Conforme o código | Firmware | Viola o R-SEQ-04 (sem firmware no caminho de proteção). Rejeitado |

**Recomendação (DEDUÇÃO):** ADM1186-1. É a peça mais simples que trabalha em *malha fechada*: confirma cada trilho antes de seguir, pega um trilho que cai depois, inverte a ordem no desligamento e só precisa de peças passivas para ser configurada. Uma borda inesperada força um desligamento total imediato, então o sistema sempre termina num estado definido.

### 3.2 Escolha de arquitetura: sequenciar os fusíveis eletrônicos, não os conversores

Os conversores (docs 03/05) funcionam sempre que o barramento está acima do UVLO de cada um. Suas saídas ficam atrás de fusíveis eletrônicos abertos até o sequenciador fechá-los. Razões (DEDUÇÃO):

- A carga vê a **rampa de dVdt do fusível eletrônico**, que é definida por um capacitor e é monotônica. Ela não depende do soft-start de cada conversor (o doc 03 usa 13 ms, outros podem ser diferentes), então 3,3/5,3/12 V podem partir do *mesmo instante* (R-SEQ-01).
- O sobressinal de partida do conversor nunca chega ao scanner: o nó EN de cada fusível eletrônico também espera o PGOOD do seu conversor.
- No brown-out, os conversores continuam regulando enquanto os fusíveis eletrônicos abrem em ordem. Um conversor que perdeu a entrada não consegue dar forma ao desligamento.
- Requisito repassado aos docs 03/05 e ao documento do 3,3 V: **limiar descendente do UVLO de barramento do conversor ≤ 16 V** (abaixo do aviso de barramento de 20,5 V), PGOOD em dreno aberto, e RUN/EN do conversor capaz de ser puxado para baixo por um diodo externo (para a trava de OV).

### 3.3 Ordem e tempos (padrão "tipo ATX", R-SEQ-01)

Matriz de pontes: OUT1 → CTRL_3V3 + CTRL_5V3 + CTRL_12; OUT2, OUT3 → nada (seus VIN2/VIN3 continuam monitorando 5,3 V e 12 V); OUT4 → CTRL_24.
VIN1 = 3,3 V, VIN2 = 5,3 V, VIN3 = 12 V, VIN4 = 24 V (divisores de UV, seção 3.5).

| Passo | Evento | Tempo após RUN subir (DEDUÇÃO) |
|---|---|---|
| 0 | RUN sobe: o barramento está acima de 22,3 V há 1,03 s, nenhuma falha travada | 0 |
| 1 | DLY1 (10 nF → 1,0 ms) termina; OUT1 alto; os fusíveis eletrônicos de 3,3, 5,3 e 12 V partem (cada um condicionado ao PGOOD do seu conversor, já alto) | 1 ms |
| 2 | Rampas: 5,3 V a 0,979 V/ms (5,4 ms), 3,3 V a 0,676 V/ms (4,9 ms), 12 V a 2,44 V/ms (5,2 ms até 12,6 V) | na janela em ≈ 7 ms |
| 3 | VIN1 confirmado dentro do mascaramento (470 nF → 47 ms) → DLY2 → OUT2 (sem carga) → VIN2 confirmado → DLY3 → OUT3 → VIN3 confirmado → DLY4 | — |
| 4 | OUT4 alto; o fusível eletrônico do 24 V sobe de 0 a 24 V em ≈ 42 ms (TPS26600, dVdT de 220 nF) | ≈ 10 ms no melhor caso, ≈ 145 ms no pior caso (ver nota) |
| 5 | VIN4 confirmado → PWRGD alto → atraso de 223 ms do U5 → nPOK liberado (PWR_OK) | ≈ 0,28 a 0,41 s |

Nota sobre a referência de atraso do ADM1186: o texto do datasheet que li diz que cada DLY corre do fim do período de mascaramento até o enable seguinte, e também que a máquina de estados avança assim que VIN atinge o limiar. Se os atrasos contarem a partir do fim do mascaramento, cada passo custa 47 + 1 ms (pior caso acima). De qualquer forma, os trilhos lógicos já sobem juntos; só a partida do 24 V muda. Redação VERIFICADA / tempos por DEDUÇÃO; confirmar na bancada.

Conferências (DEDUÇÃO):
- V5,3 ≥ V3,3 durante a rampa comum: 0,979 > 0,676 V/ms. Com uma defasagem de acionamento Δt entre fusíveis eletrônicos, a condição vale se 0,676·Δt < 0,2 V, ou seja, Δt < 0,3 ms. Além disso, o SS34 grampeia em VF (algumas centenas de mV com corrente baixa).
- V12 ≥ V3,3: 2,44 > 0,676 V/ms. ✓
- Os três trilhos lógicos a menos de 20 ms um do outro: ✓ (≤ 6,4 ms).
- 24 V só depois de 3,3, 5,3 e 12 V confirmados: ✓ (R-SEQ-01).
- Tempo total de barramento válido até todos os trilhos na janela: 1,03 s + ≤ 0,15 s. Isso passa um pouco do R-RAMP-04 (1,0 s) por causa da regra de 1 s mínimo desligado (seção 5.4).

**Ordem alternativa (só no BOM, R-SEQ-02):** "estrita" 5,3 → 3,3 → 12 → 24. Mover as pontes para OUT1 → CTRL_5V3, OUT2 → CTRL_3V3, OUT3 → CTRL_12, OUT4 → CTRL_24, e reatribuir VIN1 = 5,3 V e VIN2 = 3,3 V (pontes de 0 Ω nas tomadas dos divisores de VIN). Atrasos: qualquer valor de 1 a 220 ms por passo, pelo capacitor de DLY.

**Desligamento (inverso, mesmos atrasos, sem mascaramento; comportamento do ADM1186 VERIFICADO):** 24 V desliga em 1 ms, depois OUT3/OUT2 (sem carga), depois 3,3/5,3/12 V desligam juntos 4 ms após RUN cair.

### 3.4 Circuito do ADM1186-1 (U4)

| Pino / item | Ligação / valor | Base |
|---|---|---|
| VCC | VAUX 3,3 V, 100 nF + 1 µF | VCC de 2,7 a 5,5 V, UVLO de 2,46 V descendo: VERIFICADO S2 |
| UP, DOWN | Ambos ligados ao RUN (RESET do U3, pull-up de 10 kΩ para VAUX) | UP parte numa borda de subida, DOWN desliga numa borda de descida; limiar de 1,4 V, entradas toleram 5,5 V; UP precisa estar baixo quando o VCC sobe, então nunca ligar UP ao VCC: VERIFICADO S2. O U3 mantém RUN baixo na energização, o que atende a isso (DEDUÇÃO) |
| DLY_EN_OUT1..4 | 10 nF C0G cada → 1,0 ms (t = 0,01 µF × 0,1 s/µF) | Fórmula e faixa de 10 nF a 2,2 µF: VERIFICADO S2 |
| BLANK_DLY | 470 nF X7R → 47 ms | Mesma fórmula: VERIFICADO S2. Precisa superar o tempo do trilho mais lento até o seu limiar de UV: 24 V, 19,56 V / 0,571 V/ms = 34 ms, mais o acionamento do fusível eletrônico (DEDUÇÃO) |
| VIN1..4 | Divisores de UV (seção 3.5) + 1 nF para GND cada | Referência de 0,6 V, sem histerese, filtro digital de pulsos espúrios (positivo ≈ 26,6 µs, negativo ≈ 4,7 µs com sobrecomando de 50 mV); VIN pode passar de VCC; máx. absoluto 6 V: VERIFICADO S2 |
| OUT1..4 | Para a matriz de pontes → redes CTRL_x, cada rede CTRL com pull-up de 100 kΩ para VAUX | Dreno aberto ativo alto, VOL ≤ 0,4 V a 2 mA, máx. absoluto 6 V: VERIFICADO S2 |
| FAULT | Pull-up de 10 kΩ para VAUX; → PRE# da L_PWR; ← BAT54 a partir do Q# da L_OV | Dreno aberto bidirecional; um pull-down externo força uma falha, todas as OUT desligam: VERIFICADO S2 |
| PWRGD | Pull-up de 10 kΩ para VAUX → SENSE do U5 | Dreno aberto, alto quando todos os VIN > 0,6 V: VERIFICADO S2 |
| SEQ_DONE | Só ponto de teste | VERIFICADO S2 (função) |

### 3.5 Limiares de UV (VINx do ADM1186), R_top / R_bottom com R_bottom = 10,0 kΩ, 0,1 %

V_UV = 0,6 V × (1 + R_top / R_bottom). Metas = borda inferior de uma janela 5 % mais larga que a janela estática (R-PG-02), exceto o 24 V (ver nota).

| Trilho | Meta | R_top | Resultado | Dispersão (referência de 0,8 % + resistores de 0,2 %) |
|---|---|---|---|---|
| 3,3 V | 3,04 V (0,95 × 3,20) | 41,2 kΩ | 0,6 × 5,12 = **3,072 V** | 3,04 a 3,10 V |
| 5,3 V | 4,85 V (0,95 × 5,10) | 71,5 kΩ | 0,6 × 8,15 = **4,890 V** | 4,84 a 4,94 V |
| 12 V | 11,4 V (0,95 × 12,0) | 180 kΩ | 0,6 × 19,0 = **11,40 V** | 11,29 a 11,51 V |
| 24 V | ≤ UV do barramento − margem | 316 kΩ | 0,6 × 32,6 = **19,56 V** | 19,36 a 19,76 V |

Nota (DEDUÇÃO): o 24 V é o barramento menos duas quedas de fusível eletrônico. Se o seu limiar de UV ficasse em 22,5 V, o trilho de 24 V o cruzaria **antes** de o monitor do barramento (20,5 a 20,8 V) agir. Isso transformaria todo brown-out numa falha dura do sequenciador, com o LED PWR travado. Daí 19,56 V, abaixo do limiar de UV do barramento. A janela estática do 24 V (23,5 a 24,5 V) é, portanto, garantida pelo monitor do barramento mais a regulação da AC-DC, não pelo PWRGD. Isso é um desvio do R-PG-01, sinalizado na seção 10.

Conferência do máximo absoluto nos divisores: no disparo de OV de cada trilho, VIN = 3,80 × 10/51,2 = 0,74 V; 6,00 × 10/81,5 = 0,74 V; 14,0 × 10/190 = 0,74 V; 27,64 × 10/326 = 0,85 V, todos < 6 V. ✓

### 3.6 Rampas dos fusíveis eletrônicos e nós de enable

| Trilho | Fusível eletrônico (fonte VERIFICADA) | Fórmula do dVdt | Valor | Rampa | Inrush na C_load de referência (R-RAMP-05) |
|---|---|---|---|---|---|
| 3,3 V | TPS259822LNRGER, 2,7 a 24 V, 15 A, 2,7 mΩ típ., OVP fixo de 3,7 V (1,5 µs) — S9 | C(pF) = 4600 / SR(V/ms) | 6,8 nF | SR 0,676 V/ms → 4,88 ms | 4,7 mF × 676 V/s = 3,2 A |
| 5,3 V | TPS259823LNRGER, mesma família, OVP fixo de 7,6 V (5 µs) — S9 | igual | 4,7 nF | SR 0,979 V/ms → 5,42 ms | 4,7 mF × 979 V/s = 4,6 A |
| 12 V | TPS259474 (A ou L), 2,7 a 23 V, 28 V absoluto — S11 | C(pF) = 2000 / SR(V/ms) | 820 pF | SR 2,44 V/ms → 5,2 ms até 12,6 V | 1 mF × 2440 V/s = 2,4 A |
| 24 V | TPS26600PWPR, 4,2 a 60 V, −60 V reverso — S10 | t = 8×10³ × VIN × C | 220 nF | 8000 × 24 × 220 nF = 42 ms; SR 0,571 V/ms | (0,94 mF do doc 05 + 0,47 mF) × 571 V/s = 0,81 A, abaixo do limite de 1,2 A do doc 05 |

Nós EN (cada fusível eletrônico só liga quando todas as suas entradas permitem; projeto por DEDUÇÃO, limiares VERIFICADOS):
- **3,3 V / 5,3 V (TPS25982, EN/UVLO 1,2 V subindo / 1,1 V descendo, S9)**: divisor a partir da entrada do fusível eletrônico (saída do conversor). 3,3 V: 15,0 kΩ / 10,0 kΩ → 1,2 × 2,5 = 3,0 V para ligar, 2,75 V para desligar. 5,3 V: 30,1 kΩ / 10,0 kΩ → 1,2 × 4,01 = 4,81 V para ligar, 4,41 V para desligar. Puxado para baixo por BAT54 (catodo voltado para quem puxa) a partir de: PGOOD do conversor, CTRL_3V3 ou CTRL_5V3. Modo de desligamento com trava: RETRY_DLY para GND (S9). Levar o EN/UVLO a nível baixo desliga o FET (tD,OFF de 151 a 262 µs na configuração de teste do datasheet) e limpa uma falha travada (S9).
- **12 V (TPS259474)**: manter o divisor do doc 05 (80,6 kΩ / 10,0 kΩ a partir do 12V_CONV) e a sua ligação de PGOOD; acrescentar um BAT54 a partir do CTRL_12. Puxar o EN/UVLO abaixo de 0,74 V dá o desligamento completo e limpa a trava da versão L (S11). Corrente do nó ≈ 12,6 V / 80,6 kΩ = 156 µA, então o nó fica em ≈ 0,25 a 0,32 V quando puxado (VF do BAT54 ≤ 320 mV a 1 mA, S23). Isso fica abaixo de 0,74 V ✓. Recomendo a versão **L** (trava), porque é o sequenciador que decide sobre os religamentos. A versão A do doc 05 também funciona, porque o CTRL_12 a mantém desligada.
- **24 V (TPS26600)**: SHDN via BAT54 a partir do CTRL_24. O limiar descendente do SHDN é de 0,55 a 0,94 V; o pull-down precisa absorver 10 µA em 0,4 V; o pino tem cerca de 400 kΩ para um trilho interno de 2 a 3,4 V (S10). Nó quando puxado ≈ 0,2 V ✓. Alternar o SHDN rearma um TPS26600 travado (S10). Manter a escolha de MODE do doc 05; com o CTRL_24 baixo depois de qualquer falha, o religamento automático dele não consegue reenergizar o motor por conta própria.

ITIMER do TPS25982: footprint, aberto por padrão (resposta mais rápida, S9); montar um capacitor só se degraus de carga causarem disparos indevidos.

### 3.7 Limites de corrente (a reajustar quando as correntes reais forem medidas; o R-PROT-04 pede 120 a 140 % do teto)

| Trilho | Fórmula (fonte VERIFICADA) | Valor | Limite | Disparo rápido |
|---|---|---|---|---|
| 3,3 V, 5,3 V | R_ILIM(Ω) = 1460 / (I − 0,11), 82 a 1650 Ω (S9) | 121 Ω | 1460/121 + 0,11 = **12,2 A** (122 % de 10 A) | 2,1 × 12,2 = 25,6 A, < 400 ns (S9) |
| 12 V | R(Ω) = 3334 / I (S11) | 1,37 kΩ (o doc 05 pode usar outro) | 3334/1370 = **2,43 A** (122 % de 2 A); subir até o pico medido de partida do motor | ≈ 2 × ILIM (S11) |
| 24 V | I = 12 / R(kΩ) (S10) | 10,0 kΩ (o doc 05 usa 1,2 A) | **1,2 A** | 1,87 × I + 15 mA, 250 ns (S10) |
| Barramento (U1) | I = 18 / R(kΩ), 3 a 30 kΩ (S8) | 3,0 kΩ | **6,0 A** (o TPS26631 permite 2 × 6 A por ≈ 25,5 ms, depois 6 A, depois a resposta de falha após ≈ 162 ms) | — |

Conferência do barramento (DEDUÇÃO): teto de 117 W / 0,88 / 24 V = 5,5 A, dentro de 6 A, mas apertado. A carga real deve ser bem menor (doc 02). Se não for, usar em vez disso um controlador hot-swap da classe de 48 V (não pesquisado aqui).

---

## 4. Power-good e auxílio de reset

### 4.1 Opções avaliadas

| Opção | Efeito | Prós | Contras | Decisão |
|---|---|---|---|---|
| (a) Manter todos os trilhos desligados até o barramento estabilizar e então subir de forma limpa | O scanner sempre vê uma rampa rápida (≈ 5 ms) e monotônica a partir de 0 V, nunca uma rampa de 50 ms nem um barramento oscilante | Não precisa de ligação com o scanner; trata as causas de forma de rampa e de carga mínima [P07 §7] | Não ajuda se o gerador de reset da própria placa estiver com defeito | **Montado** (U3 + rampas dos fusíveis eletrônicos) |
| (b) Enable global com atraso | Igual a (a), com um atraso fixo após barramento válido; mais um REINICIAR manual que impõe desligado ≥ 1,03 s | Dá à placa um ciclo de energia controlado sob demanda, em vez de reconectar o J18 | Atraso ≥ 1 s conflita um pouco com o R-RAMP-04 | **Montado** (CT do U3, S1) |
| (c) Saída PWR_OK / reset em dreno aberto num conector reserva | Permite ao dono manter a rede de reset da placa até PG + 223 ms | Cobre um gerador de reset fraco na placa | Ponto de injeção desconhecido (candidatos IC57/IC12/IC73/CPLD [L05 §4]); uma ligação errada pode parar uma placa que funciona | **Footprint, não ligado por padrão** (J_RST) |

### 4.2 U3: monitor do barramento e temporizador de religamento (TPS3808G01DBVR, S7)

- Alimentação pelo VAUX. Limiar do SENSE de 0,405 V (faixa de ±2 %), histerese interna listada como 1,5 % / 3 %. RESET em dreno aberto, válido até VDD = 0,8 V. MR# ativo baixo, com pull-up interno de 90 kΩ e atraso de 150 ns de MR para RESET. Atraso t_D = C_T(nF)/175 + 0,5 ms, até 10 s. Máx. absoluto de 7 V em SENSE/RESET/MR. Tudo VERIFICADO, S7.
- Divisor com histerese acrescentada (aritmética por DEDUÇÃO): R1 = 536 kΩ (VBUS_P para SENSE), R2 = 10,0 kΩ (SENSE para GND), R_H = 1,18 MΩ (RUN para SENSE), 10 nF no SENSE (filtro de ≈ 98 µs contra picos do motor).
  - RUN baixo (estado desligado), disparo subindo: V_r = 0,405 + R1 × (0,405/R2 + 0,405/R_H) = 0,405 + 536k × (40,5 µA + 0,343 µA) = **22,30 V**.
  - RUN alto (3,3 V), disparo descendo: V_f = 0,405 + R1 × (0,405/R2 − (3,3 − 0,405)/R_H) = 0,405 + 536k × (40,5 − 2,453) µA = **20,80 V**. Com a histerese interna de 1,5 % em V_IT, cerca de **20,5 V**.
  - SENSE com o barramento no grampo de 53 V do TVS: 53 × 10/546 = 0,97 V < 7 V ✓.
- C_T = 180 nF X7R → t_D = 180/175 + 0,5 ms = **1,029 s** (a tabela do datasheet dá o mesmo par). Com X7R de 10 % e a dispersão da fonte de corrente interna, esperar algo como 0,85 a 1,25 s (dispersão da fonte NÃO VERIFICADA).
- O MR# é puxado para baixo (OU por fio com BAT54) por: Q# da L_OV, L_PWR, L_OT; S1 REINICIAR. Nível baixo ≈ 0,25 V (Q# ≈ 0 V mais o BAT54 a cerca de 37 µA) < 0,3 × 3,3 V = 0,99 V ✓.
- O RUN (RESET, 10 kΩ para VAUX) aciona UP e DOWN do ADM1186, o MR# do U5, o R_H e o portão do FET do LED "RUN".

### 4.3 U5: atraso de power-good (TPS3808G01DBVR, S7)

- SENSE ← PWRGD do ADM1186 (3,3 V quando bom, 0 V quando não; limiar de 0,405 V). MR# ← RUN. C_T = 39 nF → t_D = 39/175 + 0,5 ms = **223 ms** (dentro dos 100 a 500 ms do ATX e do padrão de 200 ms do R-PG-01; no BOM, 22 nF → 126 ms, 82 nF → 469 ms).
- O nPOK (RESET) vai a nível baixo cerca de 150 ns depois da queda do RUN (caminho do MR, S7). No UV do barramento, é a primeira coisa a mudar, 1 ms antes de o fusível eletrônico do 24 V abrir e 4 ms antes de os trilhos lógicos abrirem (R-ACL-02, R-PG-02). DEDUÇÃO.
- Um trilho que cai abaixo do seu limiar de UV chega ao PWRGD pelo filtro de pulsos espúrios do ADM1186 (µs) e depois ao SENSE do U5. Espera-se um total de dezenas de µs, dentro dos 50 µs do R-PG-02. NÃO VERIFICADO: o atraso de SENSE para RESET do TPS3808 não foi extraído.
- Rede nPOK: pull-up de 100 kΩ para VAUX → FET do LED PWR_OK; PG do conector de monitoração por 1 kΩ (R-MON-04); opções do J_RST abaixo.

### 4.4 J_RST: saídas de reset opcionais (padrão **não ligado**: pontes abertas, conector não montado)

| Saída | Circuito | Polaridade | Alvo pretendido |
|---|---|---|---|
| nPWR_OK_OD | RESET do U5 → ponte de 0 Ω → 100 Ω → J_RST-1. Pull-up só do **lado do scanner** (≤ 6,5 V; ≥ 2,2 kΩ para 5 V mantém a corrente ≤ 2,3 mA, abaixo da especificação de ±5 mA do pino, S7) | Baixo = alimentação não OK, alta impedância = OK | Entrada MR# do supervisor da placa, se houver; ou um nó de capacitor de reset ativo baixo de um reset RC/Schmitt |
| RESET_HOLD_H | AO3400A, portão = nPOK, dreno = nó com pull-up de 1 kΩ para **5V3_OUT**, depois 100 Ω → J_RST-3 | Alto (≈ 5,3 V) = manter em reset, baixo = funcionar. Subida ≈ 1 kΩ × 100 pF = 0,1 µs; descida pelo FET | Só para uma rede de reset ativa alta que **não tenha outro driver push-pull** (R-PG-03, forma a) |
| GND | J_RST-2 | — | Curto, trançado com o sinal |

AO3400A: VGS(th) de 0,65 a 1,45 V, RDS(on) ≤ 48 mΩ a 2,5 V (S24), então um acionamento de portão de 3,3 V basta (DEDUÇÃO). O nível alto acompanha o próprio trilho de 5,3 V da CPU, então nunca pode passar de VCC da CPU + 0,5 V (DEDUÇÃO).

**Avisos (devem ser impressos na serigrafia ao lado do J_RST e mantidos no manual; DEDUÇÃO a partir de [L05 §2, §4]):**
1. **Não ligar nada diretamente ao pino 110 (RESET) do 386EX enquanto o driver de reset da placa estiver montado.** O RESET é ativo ALTO. Puxá-lo para BAIXO com o nPWR_OK_OD *solta* o reset, o contrário da intenção. Acioná-lo em nível ALTO com o RESET_HOLD_H briga com o driver push-pull da placa: através de 1 kΩ + 100 Ω nenhum lado vence de forma limpa, e o resultado é um nível indefinido num pino sem filtro de ruído.
2. Identificar primeiro o gerador de reset (continuidade do pino 110 até IC57/IC12/IC73/CPLD, [L05 §4]). Depois ligar o nPWR_OK_OD ao MR# dele (se houver) ou ao seu nó de sensoriamento/temporização ativo baixo.
3. Os pinos da CPU têm passo de 0,635 mm; uma ponta de prova que escorrega pode curto-circuitar o pino 110 com o pino 111 [L05 §4]. Soldar numa via ou num pad de resistor da rede, nunca no pino.
4. Terra comum só pelo J_RST-2 e pelo chicote principal; manter o cabo ≤ 30 cm e trançado.
5. Testar a saída na bancada numa carga de teste de 4,7 kΩ / 100 pF antes que ela toque o scanner (doc 09).
6. Expectativa: com rampas limpas (opção a), o reset da própria placa pode bastar, e o J_RST pode nunca ser usado (R-PG-05).

---

## 5. Brown-out, perda de rede e o temporizador de ciclo de energia

### 5.1 Sequência na queda do barramento (pontes padrão; DEDUÇÃO)

| t | Evento |
|---|---|
| 0 | VBUS_P cai abaixo de 20,5 a 20,8 V → RUN do U3 baixo → nPOK baixo (≤ 150 ns) → borda de descida no DOWN do ADM1186 |
| 1 ms | DLY4 → fusível eletrônico do 24 V desliga (retira a carga do motor); FET de descarga do 24 V liga |
| 2 a 3 ms | OUT3, OUT2 desligam (sem carga na configuração padrão) |
| 4 ms | OUT1 desliga → os fusíveis eletrônicos de 3,3, 5,3 e 12 V abrem juntos; FETs de descarga ligam; o SS34 mantém V5,3 ≥ V3,3 − VF enquanto eles caem |
| ≈ 11 ms | 5,3 V abaixo de 10 % com os 4,7 mF de referência (seção 5.3); 3,3 V abaixo de 10 % em ≈ 8 ms |
| barramento de volta > 22,3 V | O temporizador do U3 começa; o RUN sobe 1,03 s depois, se nada estiver travado |

Se o barramento cair mais rápido que isso, um trilho cai abaixo do UV antes de ser desligado. O ADM1186 entra então em falha e abre todos os fusíveis eletrônicos de uma vez (comportamento VERIFICADO, S2): ainda assim, um desligamento definido e rápido. Se o VAUX sobreviver, o LED PWR fica travado (incômodo). Se o VAUX morrer, o apagamento na energização limpa as travas (seção 6.5).

Opção de BOM "todos juntos" (R-ACL-02 ao pé da letra): montar a ponte JP_DOWNFAULT (RUN baixo → FAULT por um inversor AO3400A). Todo brown-out passa então a ser um desligamento total imediato, mas o LED PWR trava a cada vez, a menos que a ponte do PRE# da L_PWR também seja aberta. Padrão: ordenado (24 V primeiro), como pedido na tarefa.

### 5.2 Aritmética de hold-up (DEDUÇÃO)

Energia necessária para a sequência de 4 ms no teto provisório (117 W na saída, η = 0,88):
- 0 a 1 ms: 117/0,88 = 133 W → 133 mJ
- 1 a 4 ms: (117 − 7,2)/0,88 = 124,8 W × 3 ms = 374 mJ
- Total ≈ 0,507 J.

Janela utilizável no C_BULK de 20,6 V (aviso) até 16,0 V (UVLO do conversor, o requisito do §3.2): ΔE/C = ½ (20,6² − 16,0²) = ½ (424,4 − 256) = 84,2 J/F.
- C necessário no teto: 0,507 / 84,2 = 6,0 mF.
- C_BULK escolhido = 4 × 1000 µF / 35 V baixa ESR, 105 °C (4,0 mF) → 0,337 J → cobre até 0,337 J / 4 ms = 84 W de entrada (≈ 74 W de saída) durante a sequência. A carga realista do scanner deve ficar bem abaixo disso (doc 02). Acima disso, vale o recurso de desligamento total do ADM1186.
- Inrush em 4 mF pelo U1 (ganho do dVdT de 25, 2 µA, S8): SR = 25 × 2 µA / 220 nF = 227 V/s → 24 V em 106 ms, I = 4 mF × 227 V/s = 0,91 A. Conferência: o exemplo do datasheet de 22 nF → 2,3 V/ms (19,2 V em 8,35 ms) bate com a fórmula. A dissipação do FET do U1 durante essa rampa (≈ 11 W de média por 0,1 s) precisa ser conferida com os dados térmicos/SOA do TPS2663 (NÃO VERIFICADO).
- O hold-up do R-ACL-01 (16 ms) vem da própria unidade AC-DC (doc 02). Esta camada só cobre o colapso depois dele.

### 5.3 Descarga ativa (R-RAMP-06) e o desvio em relação ao 1 ms do R-ACL-02

Por trilho: um inversor AO3400A (portão = CTRL_x, dreno com pull-up de 100 kΩ para VAUX) aciona o FET de descarga Q_DIS (AO3400A para 3,3/5,3/12 V; 2N7002 para 24 V) em série com R_DIS, do trilho (lado da carga do fusível eletrônico) para GND. Com o trilho habilitado, o Q_DIS fica desligado. Capacitâncias de carga de referência do R-RAMP-05.

| Trilho | Q_DIS (fonte VERIFICADA) | R_DIS | I de pico | τ = (R + RDS) × C | t até 10 % = τ ln 10 | t até 0,3 V | Energia ½CV² |
|---|---|---|---|---|---|---|---|
| 3,3 V | AO3400A, 30 V, 5,7 A, IDM 30 A (S24) | 0,68 Ω, 2512 | 4,5 A | 0,728 × 4,7 mF = 3,4 ms | 7,9 ms | 8,2 ms | 26 mJ |
| 5,3 V | AO3400A | 1,0 Ω, 2512 | 5,1 A | 1,048 × 4,7 mF = 4,9 ms | 11,3 ms | 14,2 ms | 66 mJ |
| 12 V | AO3400A | 4,7 Ω, 2512 | 2,5 A | 4,75 × 1 mF = 4,75 ms | 10,9 ms | 17,5 ms (até 0,3 V) | 72 mJ |
| 24 V | 2N7002, 60 V, 300 mA, IDM 1,2 A, VGS(th) de 1 a 2,5 V (S25); portão com pull-up para 12V_CONV (≈ 12,6 V) em vez de VAUX, para ficar totalmente ligado | 100 Ω, 2512 | 0,24 A (< 300 mA) | 100 × 1,41 mF = 0,141 s | 0,325 s | — | 0,41 J |

- O AO3400A não é usado no 24 V porque o SMBJ26A do doc 05 nesse trilho grampeia em até 42,1 V (tabela do S21), acima dos seus 30 V nominais. DEDUÇÃO.
- As especificações de pulso dos resistores (filme espesso 2512, pico de 15 W decaindo em poucos ms) são NÃO VERIFICADAS: escolher uma peça especificada para pulsos e conferir a sua curva de pulso único.
- **O R-ACL-02 diz que nenhum trilho pode passar mais de 1 ms entre "na janela" e "abaixo de 10 %".** Com 4,7 mF, isso exige τ ≤ 0,43 ms, ou seja, R ≤ 0,09 Ω e ≈ 57 A de pico, o que é um crowbar e não uma descarga. Proposta (para o dono do doc 01): relaxar para ≤ 15 ms. Base: assim que os fusíveis eletrônicos abrem, o supervisor da própria placa vê o VCC cair abaixo do seu limiar e ativa o reset em dezenas de µs [P08 §4]. Nada consegue reaplicar energia antes de o temporizador de 1,03 s terminar, então um decaimento de 10 ms não pode produzir um religamento parcial. A própria corrente de carga do scanner encurta ainda mais o decaimento. DEDUÇÃO.

### 5.4 Tempo mínimo desligado

- Todo caminho de desligamento termina com o RUN baixo. O RUN só pode subir depois do temporizador de 1,03 s do U3, e o temporizador só começa quando (a) o barramento voltou para acima de 22,3 V, (b) nenhuma trava está ativa e (c) o S1 está solto.
- Tempo desligado ≥ 1,03 s (nominal; ≥ ≈ 0,85 s no pior caso com X7R) **a partir do fim da causa**, e todos os trilhos lógicos ficam abaixo de 0,3 V em ≤ 18 ms. Então o scanner sempre recebe uma descarga completa mais ≈ 1 s em 0 V. Razão entre tempo desligado e pior tempo de descarga = 1030 / 18 ≈ 57. DEDUÇÃO.
- O R-RAMP-04 (≤ 1,0 s a partir do barramento válido) e o R-RAMP-06 (desligado ≥ 1 s) não podem valer juntos se o temporizador começa com o barramento válido. Escolhi a garantia de reset (180 nF). No BOM, 150 nF dá 0,857 s, se o dono preferir o R-RAMP-04.
- Opcional (não montado): um comparador de "trilhos descarregados" que mantém o MR# até todos os trilhos estarem abaixo de 0,3 V. Ele precisa ser condicionado ao RUN e ficou de fora por simplicidade, porque a margem de tempo acima é de 57×.

---

## 6. Proteção

### 6.1 Entrada: fusível, TVS, polaridade invertida, OV/UV, inrush (U1 e companhia)

| Ref. | Peça | Função e valores | Base |
|---|---|---|---|
| F1 | Fusível SMD, 8 A retardado, ≥ 32 V DC (genérico) | Último recurso se o U1 falhar em curto | DEDUÇÃO |
| D1 | SMBJ33CA (Littelfuse), **bidirecional** | VR 33 V, VBR 36,7 a 40,6 V, VC 53,3 V a 11,3 A. Bidirecional, para que um barramento de 24 V ligado ao contrário não o polarize diretamente e queime o F1 | VERIFICADO S21; escolha por DEDUÇÃO |
| Q1 | CSD18532Q5B, 60 V, 3,2 mΩ máx. a 10 V, VGS ±20 V | Bloqueio de polaridade invertida / corrente reversa, fonte para IN_SYS, dreno para IN, portão para B_GATE (grampo de 8,3 a 14 V) | Peça VERIFICADA S26; topologia e tensão de 60 V para proteção de −60 V VERIFICADAS S8 |
| Q2 | BSS138 (o próprio exemplo do datasheet) | Pull-down do DRV no portão do Q1 | VERIFICADO como o exemplo do S8 |
| U1 | TPS26631PWPR | 4,5 a 60 V, 67 V absoluto; OVP ajustável; suporte a pulsos de 2 × I(OL); trava ou religamento automático pelo MODE; FLT, PGOOD; ≈ 31 mΩ | VERIFICADO S8 |
| OVP do U1 | 221 kΩ / 10,0 kΩ a partir de IN | 1,2 × 23,1 = **27,7 V** desliga, 1,122 × 23,1 = 25,9 V religa | Limiares VERIFICADOS S8; aritmética por DEDUÇÃO |
| UVLO do U1 | 130 kΩ / 10,0 kΩ a partir de IN | 1,2 × 14 = **16,8 V** liga, 1,122 × 14 = 15,7 V desliga; abaixo do aviso de 20,5 V, então o desligamento ordenado sempre roda primeiro | idem |
| MODE do U1 | GND = religamento automático | Falhas de entrada se recuperam sozinhas; falhas de saída são travadas pela lógica desta camada | VERIFICADO S8 |
| SHDN do U1 | ← BAT54 a partir do Q# da L_OV | A OV travada também retira o barramento de todos os conversores (R-PROT-03: o elemento de entrada precisa abrir). A trava é rearmada alternando o SHDN (S8). Limiar do SHDN NÃO VERIFICADO | DEDUÇÃO |
| U2 | TPS7A1633DGNR a partir do nó IN (depois do Q1, antes do FET do U1) | Entrada de 3 a 60 V, 62 V absoluto, 100 mA, 3,3 V fixo, PG com capacitor de DELAY. Alimentado antes do U1 para que o VAUX e as travas sobrevivam quando o U1 for desligado pela L_OV | VERIFICADO S15; posicionamento por DEDUÇÃO |

### 6.2 Sobretensão por trilho, independente dos conversores (R-PROT-01/02)

Comparador: **TPS3700DDCR** por trilho, VDD = VAUX. A OUTB (OV) vai a nível baixo quando INB− passa de 400 mV (396 a 404 mV), precisão de 1 % na faixa de temperatura, histerese de 5,5 mV, tPHL de 18 µs típ. com sobrecomando de 10 mV. Saídas em dreno aberto, até 18 V, 40 mA; INB− recomendado de 0 a 6,5 V. VERIFICADO S6. INA+ ligado ao VDD (metade de UV sem uso). Medido no **lado do conversor** de cada fusível eletrônico, para que uma falha do conversor seja identificada mesmo depois de o fusível eletrônico ter cortado pelo seu próprio OVP.

V_OV = 0,400 × (1 + R_top/10,0 kΩ). Metas do R-PROT-01.

| Trilho | Faixa do R-PROT-01 | R_top | Nominal | Dispersão (referência de ±1 % + 0,2 %) | Abaixo do limite da carga? |
|---|---|---|---|---|---|
| 3,3 V | 3,70 a 3,90 V | 84,5 kΩ | 0,4 × 9,45 = **3,78 V** | 3,73 a 3,83 V | Máx. absoluto do VCCIO do FPGA 4,6 V ✓ |
| 5,3 V | 5,85 a 6,10 V | 140 kΩ | 0,4 × 15,0 = **6,00 V** | 5,93 a 6,07 V | Máx. absoluto do 386EX 6,5 V ✓ |
| 12 V | 13,8 a 14,4 V | 340 kΩ | 0,4 × 35,0 = **14,00 V** | 13,83 a 14,17 V | máximo do manual 13,0 V (com trava, então breve) |
| 24 V | 27,0 a 28,0 V | 681 kΩ | 0,4 × 69,1 = **27,64 V** | 27,31 a 27,97 V | — |

- 1 nF em cada INB− (Thévenin ≈ 9 a 10 kΩ → ≈ 9 µs) mais o atraso de 18 µs do comparador dá o filtro de ≥ 20 µs do R-PROT-02. DEDUÇÃO.
- OUTB dos quatro → rede OV_N (10 kΩ para VAUX) → PRE# da L_OV.
- L_OV ativada → Q# baixo → (um BAT54 cada) FAULT do ADM1186 (todos os fusíveis eletrônicos abrem), MR# do U3 (sem religamento), o nó RUN/EN de cada conversor (os conversores param), SHDN do U1 (barramento retirado). Q da L_OV alto → disparo do crowbar comandado pela OV (6.3). Todos os trilhos desligam juntos, como o R-PROT-02 exige.
- Segundo nível, embutido: o TPS259822 corta em 3,7 V em 1,5 µs; o TPS259823 em 7,6 V em 5 µs (S9); o TPS259474 tem OVLO conforme o doc 05 (14,4 V, 1,2 µs, S11); o TPS26600 tem corte de OV ajustável conforme o doc 05 (26,6 V, S10). O nível de 7,6 V do TPS259823 fica acima do máximo absoluto de 6,5 V do 386EX, e é por isso que o TPS3700 e o crowbar são necessários no 5,3 V. DEDUÇÃO.

### 6.3 Crowbar no 3,3 V e no 5,3 V (R-PROT-03), lado da carga

Por trilho: SCR **TS820-600B** (ST, DPAK, 8 A RMS, portão sensível) do trilho para GND. O guia de seleção da ST lista o TS820 com 8 A, ITSM de 70 A, IGT de 0,2 mA, dV/dt de 5 V/µs, Tj de 125 °C; a página de produto confirma o TS820-600B como ativo em DPAK. VERIFICADO S19 (trecho do guia de seleção e página de produto; o datasheet completo não foi aberto, então VTM, IH e a condição de RGK para o dV/dt são NÃO VERIFICADOS).

Dois disparos, em OU por diodo no portão (projeto por DEDUÇÃO):
1. **Disparo analógico independente** (não precisa de lógica nem de VAUX): TL431BIDBZR (Vref de 2,495 V, grau B de 2,483 a 2,507 V, VKA ≤ 36 V, IKA de 1 a 100 mA, Iref ≤ 4 µA; S16). O catodo do TL431 puxa a base de um PNP MMBT3906LT1G (VCEO 40 V, IC 200 mA, hFE de 100 a 300 a 10 mA; S18) através de R_B = 680 Ω; R_BE = 10 kΩ. Coletor → 100 Ω → portão do SCR; R_GK = 1 kΩ do portão ao catodo. 10 nF do pino REF do TL431 para GND (atraso de ≈ 39 a 60 µs contra picos, como a literatura de crowbar recomenda [P14 §4.1]).
   - 3,3 V: R_top 6,49 kΩ, R_bot 10,0 kΩ → 2,495 × 1,649 = **4,11 V** (4,09 a 4,13 V): acima do máximo de OV de 3,83 V, abaixo de 4,6 V ✓. Corrente de base no disparo: (4,11 − 0,75 − 2,5)/680 = 1,26 mA; corrente de portão (4,11 − 0,2 − 0,8)/100 ≈ 31 mA ≫ IGT de 0,2 mA ✓.
   - 5,3 V: R_top 15,4 kΩ → 2,495 × 2,54 = **6,34 V** (6,31 a 6,37 V): acima do máximo de OV de 6,07 V, abaixo de 6,5 V ✓. Corrente de base (6,34 − 0,75 − 2,5)/680 = 4,5 mA ✓.
   - Erro de Iref: 4 µA × 6,49 kΩ = 26 mV no trilho (pior caso), pequeno. VKA do TL431 em operação normal = tensão do trilho ≤ 36 V ✓.
2. **Disparo comandado pela OV** (atende a "grampear em até 10 µs após a detecção de OV"): Q da L_OV (3,3 V) → BAT54 → 1,0 kΩ → portão de cada SCR; (3,3 − 0,3 − 0,8)/1 kΩ = 2,2 mA ≫ 0,2 mA. Montado por padrão; abrir a ponte de 0 Ω se o crowbar disparando a cada OV se mostrar um incômodo.

O que acontece quando ele dispara (DEDUÇÃO): a capacitância do lado da carga do trilho descarrega no SCR (energia ½CV² = ½ × 4,7 mF × 4,11² = 40 mJ no 3,3 V). O fusível eletrônico do trilho faz o disparo rápido (25,6 A, < 400 ns), a corrente cai abaixo de IH e o SCR desliga. Se o próprio fusível eletrônico tiver falhado em curto, o limite de corrente do conversor alimenta o SCR. Se o lado alto do conversor tiver falhado em curto, a corrente do barramento é limitada pelo U1 (6 A, 12 A por 25 ms) e depois retirada pelo SHDN do U1 vindo da L_OV. 6 A RMS fica dentro de 8 A ✓. O ADM1186 também vê o UV e abre tudo. I²t de pulso do TS820 contra a descarga dos capacitores: NÃO VERIFICADO.

SCR alternativo: TN1215-600B (DPAK, 12 A, IGT de 15 mA máx., classe de ITSM de 140 a 160 A), VERIFICADO S20. Precisa de um acionamento de portão mais forte; o estágio PNP dá ≈ 31 a 51 mA, então ele também serve.

### 6.4 Sobrecorrente / curto (R-PROT-04)

- Limites dos fusíveis eletrônicos conforme o §3.7; cada fusível eletrônico desliga com trava (TPS25982 com RETRY_DLY = GND; TPS259474 L; TPS26600 com SHDN mantido pelo CTRL).
- O trilho que colapsa cai abaixo do seu limiar de UV no ADM1186 → falha de SEQ → todos os fusíveis eletrônicos abrem → FAULT baixo → L_PWR ativada → religamento bloqueado.
- **Desvio:** o R-PROT-04 pede até 3 religamentos automáticos com 1 s de intervalo. O padrão aqui **trava na primeira falha**, porque a placa principal é insubstituível e um curto que persiste por três religamentos de 1 s tem um motivo. Opção de BOM JP_RETRY: levar o FAULT ao MR# do U3 em vez do PRE# da L_PWR. Isso dá religamentos ilimitados a intervalos de 1,03 s. Uma contagem limitada a 3 exige mais dois SN74LVC1G74 como contador assíncrono, mais uma porta: não desenhado aqui, para manter o padrão simples. DEDUÇÃO.

### 6.5 Travas de falha, botão de reset, apagamento na energização

- Três **SN74LVC1G74DCUR** (1,65 a 5,5 V; PRE#/CLR# ativos baixos e com prioridade sobre tudo; os dois baixos → Q = Q# = H, não estável; entradas tolerantes a 5,5 V; Ioff; S14). Ligação por trava: D = GND, CLK = GND, PRE# = entrada de falha, CLR# = nCLR, Q → LED vermelho (680 Ω: (3,3 − 2,0)/680 = 1,9 mA), Q# → BAT54 → MR# do U3.
  - L_OV: PRE# ← OV_N.
  - L_PWR: PRE# ← FAULT do ADM1186 (também ativada quando a L_OV força o FAULT, então uma OV acende OV + PWR; PWR sozinho = falha de UV/OC/sequência).
  - L_OT: PRE# ← OUT do TMP302.
- Rede **nCLR**: PG do TPS7A1633 (dreno aberto, 10 kΩ para VAUX, capacitor de DELAY dimensionado para ≥ 10 ms; a fórmula do atraso não foi extraída: valor NÃO VERIFICADO) mais o S1 para GND. A cada energização do VAUX, o nCLR fica baixo durante o atraso do PG. Isso limpa as travas e mascara o pulso de FAULT de partida do próprio ADM1186 (ele energiza em SET FAULT, VERIFICADO S2) e qualquer pulso espúrio na saída do TPS3700 durante a subida do VDD. DEDUÇÃO.
- **S1 REINICIAR/LIMPAR** (chave táctil, genérica): para GND, direto do nCLR e do MR# do U3 através de um BAT54. Enquanto pressionado: RUN baixo → desligamento ordenado. Ao soltar: travas limpas (se a causa tiver sumido), depois um temporizador de 1,03 s desligado, depois uma partida normal. É também o procedimento de campo para um scanner travado, substituindo a reconexão a quente do J18 [P07 §6].
- **Térmica**: TMP302CDRLR (1,4 a 3,6 V; TRIPSET1 = VS, TRIPSET0 = GND → 100 °C; HYSTSET = VS → 10 °C; dreno aberto ativo baixo; ±2 °C máx.; S13). Pull-up de 47 kΩ para VAUX. Colocá-lo no cobre entre os estágios de potência de 5,3 V e 3,3 V. Um segundo footprint perto do U1 é opcional. A L_OT força um desligamento ordenado via MR# (eventos térmicos são lentos). Os desligamentos térmicos internos dos fusíveis eletrônicos (S8, S10, S11) são uma segunda camada: eles derrubam um trilho, e o ADM1186 pega isso.

---

## 7. Tabela de falhas

| # | Falha | Detecção | Ação | Recuperação | Indicação |
|---|---|---|---|---|---|
| 1 | Barramento ligado invertido | Q1 bloqueado pelo U1 (até −60 V); o D1 bidirecional não conduz | Nada é energizado | Corrigir a ligação | LED VIN apagado (ele fica depois do Q1) |
| 2 | Transitório no barramento > 36,7 V | D1 grampeia em ≤ 53,3 V a 11,3 A; OVP do U1 em 27,7 V | U1 desliga durante o evento; VBUS_P afunda; se ficar abaixo de 20,5 V → desligamento ordenado | Automática (religamento automático do U1; 1,03 s do U3) | nada travado |
| 3 | Barramento mantido > 27,7 V | OVP do U1 | U1 desliga → VBUS_P decai → desligamento ordenado | Automática quando < 25,9 V + 1,03 s | VIN aceso, RUN apagado |
| 4 | Brown-out do barramento < 20,5 a 20,8 V | SENSE do U3 | nPOK baixo na hora; 24 V desliga em 1 ms; lógica + 12 V desligam em 4 ms; descarga | Automática: barramento > 22,3 V por 1,03 s | RUN, PWR_OK apagados |
| 5 | Perda de rede | Hold-up de 16 ms da AC-DC (doc 02), depois como no #4 | Como no #4; se o hold-up for curto, recurso de desligamento total do ADM1186 | Automática na próxima energização (travas limpas pelo nCLR) | como no #4 |
| 6 | Sobrecorrente no barramento | U1 6 A (12 A por ≈ 25 ms) | Limite do U1, depois desliga; religamento automático | Automática | VIN aceso, os outros apagados |
| 7 | OV de trilho na saída do conversor | TPS3700 (≈ 20 a 30 µs, incluindo o filtro) | L_OV: todos os fusíveis eletrônicos desligam, conversores desligam, SHDN do U1, crowbar disparado | Achar a causa, depois S1 | OV + PWR vermelhos |
| 8 | OV grosseira na entrada do fusível eletrônico | OVP interna do fusível eletrônico (1,5 µs / 5 µs / 1,2 µs) | Esse fusível eletrônico abre; o trilho cai → falha no ADM1186 (e o TPS3700 já travado) | S1 | OV e/ou PWR |
| 9 | OV do lado da carga (fusível eletrônico em curto, curto entre trilhos no chicote) | Crowbar com TL431 (4,11 V / 6,34 V) | SCR grampeia; fusível eletrônico faz disparo rápido; desligamento total pelo ADM1186 | Inspecionar, depois S1 | PWR (e OV se o lado do conversor também subiu) |
| 10 | Curto / sobrecarga no 3,3 ou no 5,3 V | TPS25982 12,2 A / disparo rápido em 25,6 A | O fusível eletrônico desliga com trava → UV → desligamento total | S1 | PWR |
| 11 | Curto / sobrecarga no 12 ou no 24 V | TPS259474 / TPS26600 | O fusível eletrônico dispara → UV → desligamento total | S1 | PWR |
| 12 | Trilho não sobe em 47 ms | Mascaramento do ADM1186 | Desligamento total | S1 | PWR |
| 13 | 5,3 V perdido com o 3,3 V ligado | VIN2 do ADM1186 (filtro de ≈ 5 µs); enquanto isso o SS34 mantém V5,3 ≥ V3,3 − VF | Desligamento total | S1 | PWR |
| 14 | Afundamento do barramento durante a janela de energização | Borda no DOWN durante a energização = falha interna do ADM1186 | Desligamento total | S1 (caso incômodo) | PWR |
| 15 | PCB > 100 °C | TMP302 | Desligamento ordenado via MR# | Esfriar abaixo de 90 °C, depois S1 | TEMP |
| 16 | VAUX perdido | UVLO do ADM1186; pull-ups de CTRL/EN vão a 0 V | Tudo desliga (os nós EN precisam do VAUX ou dos trilhos dos conversores em nível alto) | Automática com VAUX + nCLR | tudo apagado |
| 17 | Scanner travado (sem watchdog) | não detectável | — | Pressionar S1: desligamento ordenado, ≥ 1,03 s, religamento | — |

---

## 8. LEDs de status e pontos de teste

**LEDs** (verde = status, vermelho = falha travada; 0603, genéricos, ≈ 1 a 2 mA):

| LED | Acionado por | Resistor |
|---|---|---|
| VIN (verde) | nó IN → R → LED → GND | 10 kΩ: (24 − 2)/10k = 2,2 mA, 48 mW |
| RUN (verde) | AO3400A, portão = RUN | 680 Ω a partir do VAUX |
| 3V3 / 5V3 / 12V / 24V (verdes) | cada trilho (lado da carga) → R → LED | 1,3 kΩ / 3,3 kΩ / 10 kΩ / 22 kΩ, ≈ 1 mA cada |
| PWR_OK (verde) | AO3400A, portão = nPOK | 680 Ω a partir do VAUX |
| OV, PWR, TEMP (vermelhos) | Q de cada trava | 680 Ω |

Conector de monitoração (R-MON-01/04): PG = nPOK por 1 kΩ; FAULT_OD = AO3400A cujo portão é o OU por BAT54 das três saídas Q (pull-down de portão de 100 kΩ), dreno por 1 kΩ até o conector; tomadas dos trilhos conforme o doc 01 §13.

**Pontos de teste** (tipo laço, com pads para mola de terra ao lado de cada um; lista por DEDUÇÃO):

| TP | Rede | Finalidade |
|---|---|---|
| TP-B1..B5 | IN, VBUS_P, VAUX, FLT do U1, PGOOD do U1 | estágio de entrada |
| TP-S1..S6 | RUN, CT do U3, SENSE do U3, MR#, nCLR, nó do S1 | conferência do temporizador e da histerese |
| TP-Q1..Q8 | OUT1..OUT4, BLANK_DLY, FAULT, PWRGD, SEQ_DONE | tempos do sequenciador |
| TP-C1..C4 | CTRL_3V3, CTRL_5V3, CTRL_12, CTRL_24 | resultado da matriz de pontes |
| TP-E1..E8 | nó EN e entrada (lado do conversor) de cada fusível eletrônico | condicionamento do enable, OV do lado do conversor |
| TP-R1..R4 | 3V3_OUT, 5V3_OUT, 12V_OUT, 24V_OUT no conector | captura das rampas |
| TP-V1..V4 | INB− de cada TPS3700 | injetar uma tensão por 10 kΩ para testar a OV sem subir um trilho (doc 09) |
| TP-X1..X2 | REF de cada TL431 | injetar para testar o crowbar só com carga resistiva |
| TP-P1..P2 | nPOK, nó RESET_HOLD_H | tempos do auxílio de reset |
| TP-L1..L3 | Q de cada trava | estado das travas |
| TP-B5 (scanner desligado) | 3V3_OUT com o cabo 1394 ligado a um PC energizado | verificação de alimentação reversa (§1.1, item 6) |

---

## 9. Peças desta camada (uma por função, com alternativas)

| Função | Recomendada | Alternativas (abertas) | Fonte |
|---|---|---|---|
| Sequenciador / monitor de UV | ADM1186-1ARQZ | LM3880MF-1AA/NOPB (malha aberta, rejeitado); LTC2937; UCD90120A | S2; S1; S3; S4 |
| Monitor do barramento + temporizador de religamento, atraso de PG | TPS3808G01DBVR ×2 | — | S7 |
| Comparador de OV ×4 | TPS3700DDCR | — | S6 |
| Fusível eletrônico do barramento + bloqueio reverso | TPS26631PWPR + CSD18532Q5B + BSS138 | TPS16630PWPR (fusível eletrônico de 60 V, OVP ajustável, trava/religamento automático, sem driver de FET reverso) | S8, S26; S12 |
| Fusível eletrônico do 3,3 V | TPS259822LNRGER | — | S9 |
| Fusível eletrônico do 5,3 V | TPS259823LNRGER | — | S9 |
| Fusível eletrônico do 12 V (doc 05) | TPS259474LRPW (ou ARPW) | — | S11 |
| Fusível eletrônico do 24 V (doc 05) | TPS26600PWPR | TPS16630PWPR | S10; S12 |
| 3,3 V auxiliar | TPS7A1633DGNR | — | S15 |
| Trava de falha ×3 | SN74LVC1G74DCUR | — | S14 |
| Chave térmica | TMP302CDRLR | TMP302BDRLR (80 °C ajustado com VS/GND) | S13 |
| Referência do crowbar ×2 | TL431BIDBZR | TLV431BIDBZR (1,24 V; VKA ≤ 6 V, baixo demais para o crowbar do 5,3 V) | S16; S17 |
| Driver do crowbar ×2 | MMBT3906LT1G | — | S18 |
| SCR do crowbar ×2 | TS820-600B | TN1215-600B | S19; S20 |
| Proteção 3,3 → 5,3 V | SS34 (40 V, 3 A, IFSM 100 A, VF 0,5 V a 3 A, SMC) | — | S22 |
| OU por diodo (≈ 20 pçs) | BAT54 (30 V, 200 mA, VF ≤ 320 mV a 1 mA) | — | S23 |
| FETs de lógica / descarga | AO3400A | 2N7002 para 24 V | S24; S25 |
| TVS de entrada | SMBJ33CA | — | S21 |

Nota sobre barramento de 48 V (DEDUÇÃO): esta camada foi desenhada para 24 V. Num barramento de 48 V, o D1 SMBJ58CA grampearia em 93,6 V (S21), acima do máximo absoluto de 67 V do U1. Uma versão de 48 V precisa de outro estágio de entrada e de fusíveis eletrônicos de 60 V em todas as peças ligadas ao barramento.

---

## 10. Pontos em aberto e desvios a resolver

1. **Desvios em relação ao `01-requirements.md`** (o dono decide): decaimento de 1 ms do R-ACL-02 → proposto 15 ms (§5.3); 3 religamentos do R-PROT-04 → trava na primeira falha, religamento como opção de BOM (§6.4); janela estática do 24 V do R-PG-01 → fora do PWRGD, porque o UV do 24 V precisa ficar abaixo do UV do barramento (§3.5); R-RAMP-04 de 1,0 s vs. R-RAMP-06 de 1 s desligado → escolhido 1,03 s (§5.4); "todos juntos" do R-ACL-02 → 24 V primeiro com 3 ms de antecedência, ponte de BOM para cumprimento literal (§5.1).
2. Requisitos repassados aos docs 03/05 e ao documento do 3,3 V: UVLO de barramento do conversor descendo ≤ 16 V; PGOOD em dreno aberto; pull-down do RUN/EN por um diodo a partir da L_OV; nós EN dos fusíveis eletrônicos conforme especificado no §3.6 (mantido o divisor de 12 V do doc 05; acrescentado um BAT54 a partir do CTRL_12).
3. Verificações de bancada (acrescentar ao doc 09): referência de atraso do ADM1186 (nota do §3.3); dispersão do C_T do TPS3808; V_SD do TPS25982 com a queda do BAT54; limiar do SHDN do TPS26631; SOA do U1 durante o inrush de 106 ms; especificações de pulso dos resistores R_DIS; I²t do TS820 contra a descarga dos capacitores; alimentação reversa pelo FireWire (TP-B5).
4. As correntes reais e a capacitância de entrada da placa decidem ILIM, os valores de dVdt, o C_BULK e o R_DIS. Todos os valores acima usam os valores de referência do doc 01.
5. O J_RST fica desligado até o gerador de reset da SUCF01 ser identificado [L05 §4].

---

## 11. Fontes abertas nesta sessão (fatos sobre peças)

| Ref. | Documento | URL |
|---|---|---|
| S1 | Datasheet do TI LM3880 | https://www.ti.com/lit/gpn/LM3880 |
| S2 | Datasheet do ADI ADM1186 | https://www.analog.com/media/en/technical-documentation/data-sheets/adm1186.pdf |
| S3 | Página de produto do ADI LTC2937 | https://www.analog.com/en/products/ltc2937.html |
| S4 | Página de produto do TI UCD90120A | https://www.ti.com/product/UCD90120A |
| S5 | TPS38700 (só trechos de busca de espelhos de datasheet) | https://www.alldatasheet.com/datasheet-pdf/pdf/2122823/TI1/TPS38700801NRGER.html |
| S6 | Datasheet do TI TPS3700 | https://www.ti.com/lit/ds/symlink/tps3700.pdf |
| S7 | Datasheet do TI TPS3808 | https://www.ti.com/lit/ds/symlink/tps3808.pdf |
| S8 | Datasheet do TI TPS2663x | https://www.ti.com/lit/ds/symlink/tps2663.pdf |
| S9 | Datasheet do TI TPS25982 | https://www.ti.com/lit/ds/symlink/tps25982.pdf |
| S10 | Datasheet do TI TPS2660x | https://www.ti.com/lit/ds/symlink/tps2660.pdf |
| S11 | Datasheet do TI TPS25947 (TPS259474) | https://www.ti.com/lit/ds/symlink/tps25947.pdf |
| S12 | Datasheet do TI TPS1663x | https://www.ti.com/lit/ds/symlink/tps1663.pdf |
| S13 | Datasheet do TI TMP302 | https://www.ti.com/lit/ds/symlink/tmp302.pdf |
| S14 | Datasheet do TI SN74LVC1G74 | https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf |
| S15 | Datasheet do TI TPS7A16 | https://www.ti.com/lit/ds/symlink/tps7a16.pdf |
| S16 | Datasheet do TI TL431 | https://www.ti.com/lit/ds/symlink/tl431.pdf |
| S17 | Datasheet do TI TLV431 | https://www.ti.com/lit/ds/symlink/tlv431.pdf |
| S18 | Datasheet do onsemi MMBT3906 | https://www.onsemi.com/pdf/datasheet/mmbt3906lt1-d.pdf |
| S19 | Página de produto do ST TS820; guia de seleção de SCR da ST (trecho) | https://www.st.com/en/thyristors-scr-and-ac-switches/ts820.html ; https://www.st.com/resource/en/selection_guide/sgthyracs0920_v5.pdf |
| S20 | Datasheet do ST TN1215 / TYNx12 (trecho) | https://www.st.com/resource/en/datasheet/tyn1012.pdf |
| S21 | Datasheet da série SMBJ da Littelfuse | https://www.littelfuse.com/assetdocs/tvs-diodes-smbj-series-datasheet?assetguid=ba555e99-a12d-4f72-a0b6-86b06c67171e |
| S22 | Datasheet do Vishay SS32-SS36 | https://www.vishay.com/docs/88751/ss32.pdf |
| S23 | Datasheet do Nexperia BAT54 | https://assets.nexperia.com/documents/data-sheet/BAT54.pdf |
| S24 | Datasheet do AOS AO3400A | https://www.aosmd.com/res/datasheets/AO3400A.pdf |
| S25 | Datasheet do Nexperia 2N7002 | https://assets.nexperia.com/documents/data-sheet/2N7002.pdf |
| S26 | Página de produto do TI CSD18532Q5B | https://www.ti.com/product/CSD18532Q5B |

Fontes do projeto: `research/psu/README.md`, `07-startup-minload-protections.md`, `08-load-requirements-and-ripple-measurement.md`, `14-magamp-minload-ovp-deep-dive.md`, `04-contex-scanner-psu-reports.md`; `analysis/links/01-cpu-pins-chip-selects.md`, `05-boot-flash-reset-serial.md`; `design/psu-v2/01`, `02`, `03`, `05`.
