# 08 - O que a carga precisa da fonte, e como medir ripple corretamente

English version: [08-load-requirements-and-ripple-measurement.en.md](08-load-requirements-and-ripple-measurement.en.md)

## Resumo (pt-BR)

- Os dois FPGAs Altera têm a mesma exigência de partida nos datasheets: VCC deve subir de forma **monotônica** e em **no máximo 100 ms**; a ordem entre VCCINT e VCCIO é livre. A PPQ-1003 declara 50 ms de subida (dentro do limite), mas a monotonicidade só o osciloscópio confirma.
- Se o VCC "começa a falhar", o FPGA para, segura nSTATUS em nível baixo e **precisa ser reconfigurado**; em esquema passivo quem reinicia a configuração é o host. Sem watchdog, isso explica um travamento permanente — é hipótese a testar, não conclusão.
- O 386EX (EXTC) exige 4,5–5,5 V e RESET alto por pelo menos 16 ciclos de CLK2; o datasheet **não diz** o que acontece com VCC abaixo de 4,5 V sem reset.
- Supervisores de 5 V classe "L" disparam entre 4,50 e 4,75 V (em temperatura); um trilho de 4,65 V cai **dentro** dessa faixa, 4,95 V não. Transientes curtos (cerca de 20 µs, 100 mV abaixo do limiar) não geram reset.
- A flash Am29LV bloqueia escrita abaixo de VLKO (2,3–2,5 V no datasheet lido) e ignora pulsos menores que 5 ns (típico).
- O MIC29302 precisa de enable ≥ 2,4 V, carga mínima de 7 mA e tem queda de centenas de mV; alimentado por 3,3 V ou 5 V há folga para 1,8 V.
- Método da própria Mean Well: 20 MHz de banda, par trançado de 12" terminado com 0,1 µF + 47 µF em paralelo. Limites: PPQ-1003D 100 mVp-p (3,3 V e 5 V) e 150 mVp-p (12 V e 24 V); ATX 50/50/120 mVp-p.
- Atenção: a faixa de corrente do canal de 5 V da PPQ-1003D começa em 2 A (carga mínima) — conferir o consumo real da placa.
- No fim há uma tabela de critérios passa/falha para a bancada.

## Como ler este arquivo

- **VERIFICADO** = a afirmação foi lida na página/PDF baixado indicado ao lado. A leitura foi feita por uma ferramenta de download com extração de texto, então os números de página são os que a extração informou (podem estar errados por um) e algumas colunas de tabela ficaram ambíguas; esses casos estão sinalizados.
- **NÃO VERIFICADO** = não lido numa fonte baixada (conhecimento geral de engenharia ou dedução). Trate como hipótese.
- **DERIVADO** = conta minha sobre números VERIFICADOS.
- Nada aqui afirma que o ripple é a causa do defeito. A seção 8 dá critérios de teste.
- Não pesquisado (lacuna): partida do CPLD Altera MAX, limites de retenção de dados da SRAM, a peça Am29LV exata da placa, os part numbers exatos dos supervisores.

## 1. FPGAs Altera: requisitos de partida

### 1.1 APEX 20KE (EP20K200E)

Fonte A1: *APEX 20K Programmable Logic Device Family Data Sheet*, ver. 4.0, agosto de 2001 (A-DS-APEX20K-04.0) - https://edg.uchicago.edu/~tang/capmap/apex.pdf

| Item | Achado | Onde | Status |
|---|---|---|---|
| VCCINT (núcleo de 1,8 V) | 1,71 V a 1,89 V recomendado | Tabela 32, pp. 66-67 | VERIFICADO |
| VCCIO | 3,00-3,60 V (operação em 3,3 V), 2,375-2,625 V (2,5 V), 1,71-1,89 V (1,8 V) | Tabela 32 | VERIFICADO |
| Máximo absoluto | VCCINT -0,5 a 2,5 V; VCCIO -0,5 a 4,6 V | Tabela 31, p. 66 | VERIFICADO |
| Rampa | Tempo de subida limitado a no máximo 100 ms, e a subida tem de ser monotônica | Nota (4), p. 68 (mesma nota na p. 62 para o APEX 20K de 2,5 V) | VERIFICADO |
| Sequenciamento | Qualquer sequência de energização é tolerada por projeto | "Power Sequencing & Hot Socketing", p. 45 | VERIFICADO |
| Pinos acionados antes da alimentação | Todos os pinos (entradas dedicadas, clock, E/S, JTAG) podem ser acionados antes de VCCINT e VCCIO subirem | Nota (5), p. 68 | VERIFICADO |
| Inserção a quente | O APEX 20KE não é danificado, mas seus pinos de E/S vão acionar a saída | p. 45 | VERIFICADO |
| E/S durante a energização | Os pinos de E/S ficam em alta impedância durante a energização e antes/durante a configuração; puxados para VCCIO antes e durante a configuração | pp. 113-114 | VERIFICADO |
| Tolerância a 5 V | O 20KE precisa de um resistor externo para tolerar 5,0 V; as entradas toleram 1,8/2,5/3,3 V | p. 47 | VERIFICADO |
| Consequência de uma rampa não monotônica ou lenta demais | O datasheet dá apenas o requisito; não descreve o modo de falha | - | NÃO VERIFICADO (esperado: POR não confiável / configuração com falha) |

Não foi encontrada neste datasheet uma seção dedicada a POR com tensões de disparo (ausência VERIFICADA no texto lido).

### 1.2 FLEX 6000 (EPF6016A)

Fonte A2: *FLEX 6000 Programmable Logic Device Family Data Sheet*, ver. 4.02, novembro de 1999 (A-DS-F6000-04.02) - https://flex.phys.tohoku.ac.jp/riron/vhdl/up1/altera/ds/dsf6k.pdf

| Item | Achado | Onde | Status |
|---|---|---|---|
| VCCINT, dispositivos de 3,3 V | 3,00 V a 3,60 V | Tabela 16, p. 35 | VERIFICADO |
| VCCIO | 3,00-3,60 V (operação em 3,3 V) ou 2,30-2,70 V (2,5 V) | Tabela 16 | VERIFICADO |
| VCC máximo absoluto | -0,5 a 4,6 V | Tabela 15, p. 35 | VERIFICADO |
| Rampa | Teto de 100 ms no tempo de subida, subida monotônica obrigatória | nota de rodapé, p. 36 | VERIFICADO |
| Sequenciamento | Os planos de VCCIO e VCCINT podem subir em qualquer ordem | p. 29 | VERIFICADO |
| Sinais antes da alimentação | As peças FLEX 6000 de 3,3 V aceitam sinais acionados antes e durante a energização sem dano, e não acionam a saída durante a energização | p. 29 | VERIFICADO |
| Interface com 5 V | O FLEX 6000A de 3,3 V pode fazer interface com sistemas de 2,5/3,3/5,0 V (MultiVolt; não no TQFP de 100 pinos nem no FineLine BGA) | pp. 28-29 | VERIFICADO |
| Tempo de reconfiguração | A reconfiguração completa leva menos de 100 ms | p. 53 | VERIFICADO |

Citação (A2, p. 36): "Maximum VCC rise time is 100 ms. VCC must rise monotonically."

### 1.3 Início da configuração, erros e subtensão (as duas famílias)

Fonte A3: Altera *AN 116: Configuring APEX 20K, FLEX 10K & FLEX 6000 Devices*, ver. 1.02, dezembro de 1999 - https://edg.uchicago.edu/cdf/svt/hf/ds/an116.pdf

| Item | Achado | Onde | Status |
|---|---|---|---|
| nSTATUS na energização | O FPGA puxa nSTATUS para baixo logo após a energização e o solta em até 5 µs (quando VCC chega ao seu mínimo) | p. 59; nota da Fig. 13, p. 26 | VERIFICADO |
| POR do dispositivo de configuração | Um dispositivo de configuração Altera acrescenta até 200 ms de atraso de POR, segurando seu OE (ligado a nSTATUS) em nível baixo para a alimentação se estabilizar | p. 8 | VERIFICADO |
| nCONFIG | Nível baixo reseta o FPGA; a borda de subida inicia a configuração | p. 59 | VERIFICADO |
| Pulso baixo de nCONFIG (tCFG) | 8 µs (APEX 20K), 2 µs (FLEX 6000) | Tabelas 10, 11, 14, pp. 27, 38 | VERIFICADO |
| Pulso baixo de nSTATUS (tSTATUS) | 10-40 µs (APEX 20K); 1 µs (FLEX 6000 PS), 2,5 µs (PSA) | mesmas | VERIFICADO |
| CONF_DONE alto até modo de usuário (tCD2UM) | 2-8 µs (APEX 20K); 0,6-2 µs (FLEX 6000 PS) | mesmas | VERIFICADO |
| Pull-ups | nSTATUS e CONF_DONE precisam cada um de 1 kΩ para VCC | p. 59 | VERIFICADO |
| Erro durante a configuração | O CRC é verificado por quadro; se não bater, a configuração para e nSTATUS é puxado e mantido em nível baixo | p. 68; p. 59 | VERIFICADO |
| Recuperação de erro | Com o reinício automático desligado, o sistema externo precisa observar nSTATUS e dar um pulso baixo em nCONFIG; um host microprocessado pode fazer o mesmo | pp. 8, 23 | VERIFICADO |
| Subtensão em modo de usuário | Quando VCC começa a falhar, o FPGA para de operar e sinaliza isso mantendo nSTATUS em nível baixo; ele precisa ser reconfigurado antes de voltar a funcionar | p. 69 | VERIFICADO |
| Quem reinicia após a subtensão | Esquemas ativos com nCONFIG ligado a VCC reiniciam sozinhos quando VCC se recupera; em esquemas passivos, o host precisa iniciar a reconfiguração | p. 69 | VERIFICADO |
| Limites de rampa de VCC | A própria AN 116 não dá limite de tempo de rampa (isso está nos datasheets) | - | ausência VERIFICADA |

Relacionado: Intel *Enhanced Configuration (EPC) Devices Datasheet*, seção Power-On Reset - https://www.intel.com/content/www/us/en/docs/programmable/683253/current/power-on-reset.html - o tempo de POR é igual ao tempo de rampa de VCC mais um contador programável (100 ms padrão, 2 ms opcional via PORSEL); o dispositivo volta ao reset se VCC cair abaixo da condição mínima de operação ou se o FPGA puxar nSTATUS para baixo (VERIFICADO; só é relevante se a placa usar um dispositivo EPC, o que é desconhecido).

**Implicação para a bancada (dedução):** se o próprio 386EX carrega os FPGAs (esquema passivo) e a CPU está travada, ninguém dá o pulso em nCONFIG, então uma única energização ruim continua ruim. nSTATUS e CONF_DONE são, portanto, os pontos lógicos mais informativos para medir no estado "morto". NÃO VERIFICADO para esta placa: o esquema de configuração não é conhecido.

## 2. Intel386 EX: reset e VCC

Fonte I1: datasheet *Intel386 EX Embedded Microprocessor*, número de pedido 272420-007, outubro de 1998 - https://people.ece.ubc.ca/~edc/379.fall98/pdf/27242007.pdf
Fonte I2: *Intel386 EX Embedded Microprocessor User's Manual*, seção 8.4 - https://www.manualsdir.com/manuals/127325/intel-386.html?page=192 e ...?page=193 (espelho de terceiros)

| Item | Achado | Onde | Status |
|---|---|---|---|
| VCC, peça de 5 V (EXTC, 25/33 MHz) | 4,5 V a 5,5 V | I1 p. 1; Tabela 7 p. 27 | VERIFICADO |
| Máximo absoluto | Alimentação -0,5 a 6,5 V; outros pinos -0,5 V a VCC + 0,5 V | I1 p. 27 | VERIFICADO |
| Tipo da entrada RESET | Schmitt-trigger (tipo ST) | I1 Tabelas 3-4, pp. 12, 16 | VERIFICADO |
| Setup / hold de RESET em relação a CLK2 (5 V, 25 MHz) | t25 = 5 ns de setup, t26 = 3 ns de hold | I1 Tabela 11, p. 33 | VERIFICADO |
| CLK2 a 25 MHz | Período de 20 ns; tempo alto/baixo de 7 ns; subida/descida de 7 ns máx. | I1 Tabela 11, p. 32 | VERIFICADO |
| Duração mínima de RESET | Alto por 16 ciclos de CLK2 ou mais | I2 seção 8.4.1, p. 8-11 | VERIFICADO |
| O mesmo, em tempo | 16 x 20 ns = 320 ns | - | DERIVADO |
| Reset síncrono | Não é necessário para a própria CPU; um sincronizador de dois flip-flops (Fig. 8-8) é sugerido para a outra lógica | I2 pp. 8-11, 8-12 | VERIFICADO |
| Armadilha do autoteste | BUSY# amostrado em nível baixo na borda de descida de RESET inicia o autoteste interno (RESET alto por 80 ciclos de CLK2; cerca de 2^20 ciclos de clock de duração) | I1 p. 13; I2 seção 8.4.2.1 | VERIFICADO |
| JTAG | A unidade JTAG precisa ser resetada antes da operação normal; a Intel sugere RESET invertido em TRST# | I2 seção 8.4.2.2 | VERIFICADO |
| RESET em relação a VCC/CLK2 estáveis na energização | Nenhuma das páginas lidas declara um tempo | - | ausência VERIFICADA nas páginas lidas; NÃO VERIFICADO no restante do manual |
| Comportamento com VCC abaixo de 4,5 V e sem reset | Não tratado pelo datasheet | - | ausência VERIFICADA (a operação simplesmente não é garantida) |

Citação (I2, 8.4.1): "The RESET input must remain high for at least 16 CLK2 cycles"

Pontos que vale verificar na placa (dedução): um BUSY# flutuante ou ruidoso na liberação do reset manda a CPU para um autoteste longo; um TRST# que não é acionado na energização deixa a unidade JTAG indefinida.

## 3. Flash AMD Am29LV: bloqueio por VCC

Fonte F1: datasheet AMD *Am29LV400B*, publicação 21523 Rev. C, janeiro de 1999 - https://docs.rs-online.com/c124/0900766b8002c34d.pdf (mesma família Am29LVxxxB; a peça exata da placa é desconhecida)
Fonte F2 (só para contraste com 5 V): datasheet AMD/Spansion *Am29F160D*, Rev. D Amendment 5, maio de 2006 - https://docs.rs-online.com/f0d4/0900766b808c64fd.pdf

| Item | Am29LV400B (3 V) | Am29F160D (5 V) | Status |
|---|---|---|---|
| Faixa de VCC | 2,7-3,6 V completa, 3,0-3,6 V regulada (p. 22) | 4,5-5,5 V ou 4,75-5,25 V (p. 27) | VERIFICADO |
| Bloqueio VLKO | A linha mostra 2,3 e 2,5 V (p. 24); a atribuição às colunas mín./máx. não ficou clara na extração | 3,2 V mín., 4,2 V máx. (pp. 28-29) | VERIFICADO (ressalva de coluna no LV) |
| Inibição de escrita com VCC baixo | Abaixo de VLKO nenhum ciclo de escrita é aceito (p. 13) | igual (p. 18) | VERIFICADO |
| Proteção contra pulsos espúrios | Pulsos menores que 5 ns (típico) em OE#, CE# ou WE# não iniciam escrita | igual | VERIFICADO |
| Inibição lógica | Qualquer um entre OE# baixo, CE# alto ou WE# alto bloqueia escritas | igual | VERIFICADO |
| Inibição de escrita na energização | Com WE# = CE# = baixo e OE# = alto durante a energização, nenhum comando é aceito na borda de subida de WE# | igual | VERIFICADO |
| tVCS (setup de VCC) | 50 µs mín. (p. 30) | 50 µs mín. (p. 34) | VERIFICADO |
| RESET# | tRP 500 ns mín.; tRH 50 ns mín.; tREADY 20 µs máx. durante algoritmos internos (p. 28) | mesmos valores (p. 32) | VERIFICADO |

Leitura: entre VLKO e o VCC mínimo de operação o dispositivo ainda aceita comandos, e uma escrita precisa da sequência de desbloqueio de vários bytes, então uma programação espúria durante uma subtensão exige uma CPU descontrolada com ciclos de barramento válidos, e não mero ruído. Esta última frase é DEDUÇÃO NÃO VERIFICADA; uma flash corrompida daria um defeito permanente, não intermitente.

## 4. Supervisores de reset de 5 V (peças SOT-23 desconhecidas)

| Família (fonte) | Limiares de 5 V | Tempo de reset | Outros | Status |
|---|---|---|---|---|
| MAX803/809/810, Maxim 19-0344 Rev. 11 - https://cdn.sparkfun.com/assets/e/e/e/f/e/MAX809_Datasheet.pdf | L: 4,56/4,63/4,70 V; M: 4,31/4,38/4,45 V; J: 3,93/4,00/4,06 V (25 °C) | 140/240/560 ms (SOT23, -40 a 85 °C) | Atraso de VCC até o reset 20 µs típ.; saída válida até VCC = 1 V | VERIFICADO |
| LM809/810, TI SNVS052E - https://www.ti.com/document-viewer/LM809/datasheet/specifications | Mesmos valores a 25 °C; de -40 a 85 °C: L 4,50-4,75 V, M 4,25-4,50 V, J 3,89-4,10 V | 140/240/560 ms | Atraso típ. de 20 µs; válida a partir de 1,0 V (0-70 °C) | VERIFICADO |
| ADM803/809/810, ADI Rev. C - https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20(converters)/ADM809%20IC%20(AD).pdf | Mesmos valores L/M/J e limites de temperatura | 140/240/460 ms | Códigos de marcação SOT-23: ADM809 "9LXX/9MXX/9JXX...", ADM810 "ALXX/AMXX/AJXX..." | VERIFICADO |
| TPS3809I50, TI SLVS228D - https://ti.com/lit/gpn/TPS3809 | 4,45/4,55/4,65 V, histerese de 60 mV | 120/200/280 ms | Reset definido a partir de 1,1 V; pulso de VDD de 10 µs é o requisito de temporização declarado | VERIFICADO |
| MIC811/812, Micrel fev. 2005 (SOT-143, com reset manual) - https://www.mouser.com/datasheet/2/268/mic811-812-1180968.pdf | L 4,50/4,63/4,75 V; M 4,25/4,38/4,50 V; J 3,89/4,00/4,10 V | 140/240/560 ms | Válida até 1,4 V (0-70 °C) | VERIFICADO |

Imunidade a transientes: a Maxim afirma que uma queda que chega a 100 mV abaixo do limiar por 20 µs ou menos não produz pulso de reset (p. 5, VERIFICADO). A Micrel dá cerca de 125 mV por 50 µs ou menos nas peças de 5 V (VERIFICADO).

O que isso significa para 4,95 V contra 4,65 V (DERIVADO das tabelas):

- 4,95 V fica pelo menos 200 mV acima do limiar L de pior caso (4,75 V) e 300 mV acima do máximo do TPS3809I50 (4,65 V): o reset é liberado de forma limpa.
- 4,65 V fica dentro da janela da classe L (4,50-4,75 V) e no limite superior da janela do TPS3809I50: dependendo da peça individual, o reset pode nunca ser liberado, ser liberado tarde ou oscilar com o ripple. Com uma peça classe M (máx. 4,50 V), 4,65 V deixa só 150 mV de margem, menos que uma reserva de 100 mVp-p de ripple mais as quedas de carga.
- Os supervisores ignoram de propósito quedas na faixa de dezenas de microssegundos, então um trilho pode cair momentaneamente abaixo de 4,5 V (o limite da CPU) sem que nenhum reset seja gerado. Se isso perturba a CPU não está documentado (seção 2).
- O tempo de reset do supervisor (mínimo de 120-140 ms) começa quando o próprio trilho dele cruza o limiar. Se o supervisor observa o 5 V enquanto o 3,3 V ou o núcleo de 1,8 V chegam depois, o reset pode terminar antes de os FPGAs estarem alimentados. NÃO VERIFICADO para esta placa; mensurável (seção 8).

## 5. MIC29302 (regulador do núcleo de 1,8 V)

Fonte M1: Micrel *MIC29150/29300/29500/29750 High-Current Low-Dropout Regulators*, M9999-110205 (nov. 2005) - https://www.farnell.com/datasheets/94451.pdf

| Item | Achado | Onde | Status |
|---|---|---|---|
| Peça | MIC29302 = 3 A ajustável, 5 pinos (Enable, In, Gnd, Out, Adjust) | pp. 1-2 | VERIFICADO |
| Referência | 1,240 V típ. (1,228-1,252 V; 1,215-1,265 V na faixa de temperatura); VOUT = 1,240 V x (1 + R1/R2) | pp. 4-5 | VERIFICADO |
| Queda (classe MIC29300) | 80 / 250 / 370 mV a 100 mA / 1,5 A / 3 A; a extração não separou típico de máximo | p. 3 | VERIFICADO (ressalva típ./máx.) |
| Definição de queda | Diferença entre entrada e saída na qual VOUT caiu a 99 % do nominal | Nota 3, p. 4 | VERIFICADO |
| Carga mínima | 7 mA | p. 15 | VERIFICADO |
| Capacitor de saída mínimo | 10 µF a plena carga | p. 14 | VERIFICADO |
| Enable | Desligado com 0,8 V ou menos, ligado com 2,4 V ou mais (compatível com TTL/CMOS); cerca de 20 µA necessários para habilitar | pp. 4, 15 | VERIFICADO (ordem das colunas ambígua, leitura padrão) |
| Entrada | Até 26 V em operação | p. 3 | VERIFICADO |
| Limite de corrente | 4,5 A / 5,0 A com VOUT = 0 V; limitação linear (corrente constante) | pp. 3, 14 | VERIFICADO |
| Tempo de partida / soft-start | Nenhum valor dado neste datasheet | - | ausência VERIFICADA |

Leitura (DERIVADO): para 1,8 V na saída, uma entrada de cerca de 2,2-2,4 V já vence a queda, então, alimentado por 3,3 V ou 5 V, o regulador acompanha a entrada logo no começo da rampa. A monotonicidade do trilho de 1,8 V é então herdada do trilho de entrada e do pino de enable: se o enable for acionado por um nó lento ou ruidoso que cruza 0,8-2,4 V, o trilho do núcleo pode dar degraus ou reiniciar. Verifique para onde vai o pino de enable.

## 6. O que a fonte promete, e a referência ATX

### 6.1 Mean Well PPQ-1003D

Fonte P1: especificação Mean Well *PPQ-1003 series*, arquivo PPQ-1003-SPEC 2017-07-14 - https://www.meanwell.com/Upload/PDF/PPQ-1003/PPQ-1003-SPEC.PDF (também https://media.onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf)
Fonte P2: mesma série, arquivo PPQ-1003-SPEC 2012-02-21 (notas legíveis) - https://dtsheet.com/model/3045834

| Canal | Nominal | Faixa de corrente | Ripple e ruído (máx.) | Tolerância |
|---|---|---|---|---|
| CH1 3,3 V | 10 A | 0-15 A | 100 mVp-p | ±3,0 % |
| CH2 5 V | 10 A | 2-15 A | 100 mVp-p | ±3,0 % |
| CH3 12 V | 2 A | 0,2-3 A | 150 mVp-p | +7,0 %, -2,0 % |
| CH4 24 V | 0,3 A | 0-1 A | 150 mVp-p | ±6,0 % |

Status: VERIFICADO em P1, com a ressalva de que as faixas de corrente foram atribuídas aos canais pela posição na linha extraída. As linhas de regulação de linha/carga não puderam ser atribuídas com confiança (NÃO VERIFICADO).

- Tempo de estabelecimento 800 ms, tempo de subida 50 ms, tempo de sustentação 18 ms típ. a plena carga (P1, VERIFICADO). 50 ms está dentro do limite de 100 ms da Altera; a folha não diz nada sobre monotonicidade nem sobre a ordem em que as quatro saídas sobem (ausência VERIFICADA).
- A tolerância inclui tolerância de ajuste, regulação de linha e regulação de carga (P2 nota 3, VERIFICADO). DERIVADO: 5 V ±3 % = 4,85-5,15 V; 3,3 V ±3 % = 3,20-3,40 V. Um trilho de 5 V em 4,65 V está fora da especificação da própria fonte, embora esteja acima do mínimo do 386EX.
- Carga mínima: a faixa do 5 V começa em 2 A e a do 12 V em 0,2 A (P1, VERIFICADO com a ressalva de atribuição). Abaixo dessas correntes, a regulação e o ripple declarados não são prometidos. Uma fonte ATX tem comportamento de regulação cruzada diferente, então esta é uma diferença concreta, que não é de ripple, entre as duas fontes, a ser verificada.
- Sobrecarga: 105-135 % da potência nominal, limitação por corrente constante com recuperação automática; sobretensão: desliga, religar a alimentação para recuperar (P1, VERIFICADO).

### 6.2 Método de teste de ripple declarado pela Mean Well

Citação (P2, nota 2): "measured at 20MHz of bandwidth by using a 12\" twisted pair-wire"

A nota continua dizendo que o par é terminado com capacitores de 0,1 µF e 47 µF em paralelo (P2, VERIFICADO). A mesma redação aparece na folha mais antiga da PPQ-100, de 2003-03-21 (https://www.dessy.ru/include/images/ware/pdf/p/ppq100.pdf, VERIFICADO) e numa folha Mean Well de 2024 de outra série (https://docs.rs-online.com/8f01/A700000014454262.pdf, VERIFICADO), então é o método permanente da Mean Well. Uma página de FAQ da Mean Well descrevendo a montagem da ponta foi procurada e não encontrada (NÃO VERIFICADO se existe).

### 6.3 Valores de referência ATX

Fonte X1: Intel *ATX12V Power Supply Design Guide*, versão 2.0 (espelho) - https://www.manualsdir.com/manuals/128310/intel-atx12v.html?page=19 , ?page=20 , ?page=22 , ?page=25

| Item | Valor | Onde | Status |
|---|---|---|---|
| Limites de ripple e ruído | +12V1 120 mVp-p; +12V2 200; +5 V 50; +3,3 V 50; -12 V 120; +5 VSB 50 | Tabela 10 | VERIFICADO |
| Banda | Sinais periódicos ou aleatórios de 10 Hz a 20 MHz; osciloscópio de 20 MHz | seção 3.2.6 | VERIFICADO |
| Capacitores de teste | 0,1 µF cerâmico de disco mais 10 µF eletrolítico no conector, para imitar a carga do sistema | seção 3.2.6 | VERIFICADO |
| Ponta | Montagem diferencial (Tektronix P6046 ou equivalente); carga isolada do terra da fonte | Fig. 5 | VERIFICADO |
| Tempo de subida | 0,1 ms a 20 ms de 10 % ou menos até a regulação | seção 3.3.5 | VERIFICADO |
| Forma da rampa | Inclinação suave, contínua e positiva entre 10 % e 90 % | seção 3.3.5 | VERIFICADO |
| Sequenciamento | +12 V e +5 V nunca abaixo de +3,3 V; +3,3 V em regulação até 20 ms depois deles | seção 3.2.10 | VERIFICADO |
| Sobressinal ao ligar | Menos de 10 % acima do nominal; sem polaridade oposta | seção 3.3.6 | VERIFICADO |
| Regulação DC (±5 %) | A seção 3.2.1 não estava nas páginas lidas | - | NÃO VERIFICADO |

Comparação (DERIVADO): uma fonte ATX é obrigada a subir em 20 ms ou menos com inclinação positiva e com ordem definida entre 5 V / 3,3 V, e a ficar dentro de 50 mVp-p nos trilhos lógicos. A PPQ-1003 promete subida de 50 ms, 100 mVp-p, nenhuma garantia de forma de rampa ou de ordem, e tem carga mínima no 5 V. A amplitude do ripple é, portanto, só uma de pelo menos quatro diferenças entre as duas fontes: tempo de rampa, forma da rampa, ordem dos trilhos, carga mínima / nível DC.

## 7. Medindo ripple e ruído corretamente

Fontes:
- R1: Analog Devices AN-1144, *Measuring Output Ripple and Switching Transients in Switching Regulators* (A. Limjoco) - https://www.analog.com/en/resources/app-notes/an-1144.html
- R2: A. Limjoco, *Understanding Switching Regulator Output Artifacts...*, Analog Dialogue 48-03, ago. 2014 - https://www.analog.com/en/resources/analog-dialogue/articles/understanding-switching-reg-output-artifacts.html
- R3: SL Power / Advanced Energy, *Output Noise Measurement for Switch Mode Power Supplies* (2014) - https://www.advancedenergy.com/getmedia/defb27fb-b0ac-41a5-8895-eb8642ec9ef6/output_noise_measurement.pdf
- R4: TDK-Lambda Americas, *Ripple & Noise Specs and Measurements*, 21 nov. 2008 - https://www.us.lambda.tdk.com/resources/blogs/20081121.html
- R5: FAQ da TDK, *How do I measure the output ripple and noise?* - https://product.tdk.com/en/contact/faq/power-supplies-0045.html
- R6: Teledyne LeCroy, *How to Test Noisy Power Supply Outputs*, 19 jul. 2021 - https://blog.teledynelecroy.com/2021/07/how-to-test-noisy-power-supply-outputs.html
- R7: Tektronix, *Probing Techniques for Accurate Voltage Measurements on Power Supplies with Oscilloscopes* - https://www.tek.com.cn/document/application-note/probing-techniques-accurate-voltage-measurements-power-supplies-oscillosco
- R8: Bel (R. Stull), *How to Measure Ripple and Transient in Power Supplies*, 23 abr. 2019 - https://www.belfuse.com/resource-library/blog/how-to-measure-ripple-and-transient-in-power-supplies
- R9: TI SSZTB25 (G. Lakkas), *How to Measure Ripple for Better Design Outcomes*, jul. 2016 - https://ti.com/lit/pdf/ssztb25

### 7.1 Definições

- Ripple: o resíduo AC na frequência de chaveamento do conversor e seus harmônicos (R1, R2, R3, R4 - VERIFICADO).
- Ruído / transientes de chaveamento / picos: rajadas curtas na faixa de MHz nas bordas de chaveamento, com menos energia mas conteúdo de frequência mais alto; a amplitude medida depende muito da montagem da ponta (R1, R2, R3 - VERIFICADO).
- Um datasheet dá um único número pico a pico que cobre os dois, válido só nas suas próprias condições de teste (R4, R8 - VERIFICADO).

### 7.2 Regras de montagem

| Regra | Detalhe | Fonte | Status |
|---|---|---|---|
| Limite de banda de 20 MHz | Bate com as condições da Mean Well e da ATX; remove o conteúdo de alta frequência para que sobre o ripple | P2, X1, R1, R3, R8 | VERIFICADO |
| Capacitores no ponto de medição | 0,1 µF cerâmico + 47 µF (Mean Well; também R3 para fontes com cabo de saída longo) ou + 10 µF (ATX; R3 para fontes internas, R8); tensão nominal acima do trilho | P2, X1, R3, R8 | VERIFICADO |
| Sem o fio com garra de terra | O laço grande da ponta é apontado como o maior erro; ele age como antena e infla os picos | R3, R1, R8, R9, R7 | VERIFICADO |
| Ponta e corpo / mola de terra | Retire o gancho e a garra, encoste o corpo (ou uma bobininha curta de fio nu no anel de terra) logo ao lado da ponta, diretamente sobre o capacitor de saída | R1, R3, R4, R8 | VERIFICADO |
| Método do coaxial de 50 Ω | Coaxial de 50 Ω terminado na ponta, soldado sobre o capacitor de saída com terminais muito curtos e um capacitor de bloqueio DC; chamado de melhor método pela ADI | R1, R2 | VERIFICADO |
| Variante JEITA RC-9131 | Coaxial de 50 Ω de até 1,5 m, terminado no osciloscópio por 50 Ω em série com 4700 pF; eletrolítico de 22 µF + filme de 0,47 µF no ponto (a TDK-Lambda usa banda de 100 MHz nas suas próprias especificações) | R4, R5 | VERIFICADO |
| Entrada direta de 50 Ω do osciloscópio | Limitada a 5 V e carrega muito o trilho (cerca de 66 mA em 3,3 V); use o bloqueio DC em vez disso | R6 | VERIFICADO |
| 1x contra 10x | Uma ponta 10x atenua o sinal em 20 dB, mas não o ruído do osciloscópio; 1x (banda em torno de 15 MHz) ou coaxial é preferível para ripple de milivolts | R1, R6, R7 | VERIFICADO |
| Acoplamento AC | Mantém o traço na tela com sensibilidade alta, mas esconde o nível DC e a deriva lenta; faça uma segunda aquisição em acoplamento DC, ou use offset | R3, R6, R7 | VERIFICADO |
| Carga de teste | Use a carga e a entrada especificadas; uma carga de sistema ruidosa devolve seu próprio ruído | R4, R8 | VERIFICADO |
| Laços de terra | Se necessário, isole o caminho do osciloscópio/CA; a ATX usa uma ponta diferencial com a carga isolada do terra da fonte | R4, X1 | VERIFICADO |
| Medir o nível DC no ponto de regulação | A queda no cabo acrescenta um deslocamento entre estados de carga | R8 | VERIFICADO |

Duas medições respondem a duas perguntas diferentes (dedução): o método da Mean Well no conector da fonte diz se a **fonte cumpre sua própria especificação**; uma medição ponta-e-corpo sobre um capacitor de desacoplamento ao lado da CPU/FPGA diz o que a **carga realmente vê**. Faça as duas, e não acrescente os 0,1 µF + 47 µF na segunda.

### 7.3 Separando os três componentes

| Componente | Como isolá-lo | Para o que aponta | Status |
|---|---|---|---|
| Ripple na frequência de chaveamento (dezenas a centenas de kHz) | Limite de 20 MHz, base de tempo de alguns µs/div, disparo no ripple; forma triangular ou dente de serra | Filtro de saída: o ripple cresce com a ESR do capacitor e com a perda de capacitância | Causa VERIFICADA (R1: ESR e capacitância entram na equação do ripple); "eletrolítico envelhecido = ESR mais alta" é conhecimento geral NÃO VERIFICADO |
| Picos de alta frequência nas bordas de chaveamento | Comparar banda completa com limite de 20 MHz (exemplo da LeCroy: 31 mVp-p a 200 MHz, 13 mVp-p a 20 MHz) | Indutância parasita de laços e trilhas, oscilação nas bordas de chaveamento; em grande parte um artefato da medição, a menos que persista com uma montagem ponta-e-corpo ou coaxial correta | VERIFICADO (R1, R2, R3, R6) |
| Ripple de baixa frequência no dobro da rede (120 Hz num país de 60 Hz) | Base de tempo de 2-5 ms/div, fonte de disparo "Line", limite de 20 MHz; a média remove o ripple de chaveamento não sincronizado | Capacitor de filtro do primário / estágio PFC ou ganho da malha, mais visível a plena carga e com rede baixa | NÃO VERIFICADO (nenhuma fonte baixada cobriu isso; a ATX só confirma que a banda começa em 10 Hz) |
| Captação de modo comum | Encoste a ponta no ponto de terra com o corpo no mesmo ponto: o que aparecer é captação da montagem, não ruído do trilho | Laço da ponta / aterramento | Método NÃO VERIFICADO (prática padrão); mecanismo de captação VERIFICADO (R5, R3) |

### 7.4 Capturas da energização (mais relevantes para este sintoma do que o ripple em regime)

Dedução a partir das seções 1-6; nenhuma fonte prescreve este procedimento exato.

- Acoplamento DC, pontas 10x, banda completa ou 20 MHz, disparo único, 10-20 ms/div para ver a rampa de 50 ms, depois zoom.
- Canais: 5 V, 3,3 V, núcleo de 1,8 V (saída do MIC29302) e o pino RESET da CPU; repetir com nSTATUS / CONF_DONE de cada FPGA.
- Disparo no 5 V subindo por cerca de 1 V. Capture uma partida boa e uma ruim com as mesmas configurações, e a fonte ATX como referência.
- Capture também a reconexão do conector DC que reanima a placa: é uma borda muito mais rápida do que o próprio soft-start da fonte, o que por si só é uma pista sobre sensibilidade à forma da rampa (hipótese, NÃO VERIFICADO).

## 8. Critérios de bancada passa/falha

"Falha" significa fora de um limite lido num documento do fabricante; isso sinaliza uma causa candidata, não uma causa provada. O teste decisivo para qualquer candidata é a correlação: a anomalia está presente nas partidas ruins e ausente nas partidas boas e com a fonte ATX.

| # | Medição | Passa | Falha / suspeito | Base |
|---|---|---|---|---|
| 1 | Nível DC do 5 V na placa, em regime | 4,85-5,15 V (especificação da fonte); pelo menos acima do limiar de pior caso do supervisor mais o ripple (acima de cerca de 4,85 V para uma peça classe L) | Abaixo de 4,75 V com um supervisor classe L ou classe TPS3809I50; abaixo de 4,5 V em qualquer momento (limite da CPU) | 6.1, 4, 2 |
| 2 | Nível DC do 3,3 V na placa | 3,20-3,40 V (especificação da fonte); 3,00-3,60 V (limite de VCCIO do FLEX 6000A e do 20KE) | Abaixo de 3,00 V ou acima de 3,60 V | 6.1, 1.1, 1.2 |
| 3 | Núcleo de 1,8 V no EP20K200E | 1,71-1,89 V incluindo o ripple | Fora dessa janela; qualquer excursão acima de 2,5 V (máximo absoluto) | 1.1 |
| 4 | Tempo de rampa do 3,3 V e do 1,8 V | Cada um chega ao seu nível mínimo de operação em 100 ms ou menos (a fonte declara 50 ms; ATX 20 ms ou menos) | Mais de 100 ms | 1.1, 1.2, 6 |
| 5 | Forma da rampa do 3,3 V e do 1,8 V | Monotônica: sem queda, patamar com reversão ou reinício entre 10 % e 90 % | Qualquer inclinação negativa ou degrau para trás durante a rampa; comparar partida ruim com partida boa | 1.1, 1.2 |
| 6 | RESET da CPU contra os trilhos | RESET continua acionado até 5 V, 3,3 V e 1,8 V estarem todos dentro das suas janelas, e então por 120-560 ms limpos, com uma única borda | RESET liberado antes de um trilho estar na janela; várias bordas (oscilação); nenhum pulso de reset | 4, 2 |
| 7 | Duração do RESET | Muito acima de 320 ns (16 ciclos de CLK2) com CLK2 já funcionando | CLK2 sem oscilar quando o RESET é liberado | 2 |
| 8 | BUSY# na borda de descida do RESET | Alto | Baixo ou flutuante (inicia o autoteste) | 2 |
| 9 | nSTATUS / CONF_DONE no estado morto | Os dois altos (FPGAs configurados) | nSTATUS mantido baixo, ou CONF_DONE baixo: FPGA não configurado ou parado após uma falha de VCC | 1.3 |
| 10 | Ripple e ruído no conector da fonte, método Mean Well, carga parecida com a nominal | 100 mVp-p ou menos em 3,3 V e 5 V; 150 mVp-p ou menos em 12 V e 24 V | Acima desses valores (fonte fora da própria especificação) | 6.1, 6.2 |
| 11 | Mesmos trilhos contra os valores de referência ATX | 50 mVp-p ou menos em 3,3 V e 5 V, 120 mVp-p em 12 V (o nível em que a placa sabidamente funciona) | Entre 50 e 100 mVp-p: dentro da especificação da fonte, mas pior que a referência que funciona; só tem significado se houver correlação com as falhas | 6.3 |
| 12 | Ripple na carga (ponta-e-corpo num capacitor de desacoplamento perto da CPU/FPGA) | O mínimo do trilho (DC menos metade do p-p) fica acima de 4,5 V / 3,00 V / 1,71 V | O mínimo cruza um limite; note que quedas de cerca de 20 µs ou mais curtas não disparam o supervisor | 2, 1, 4 |
| 13 | Banda completa contra 20 MHz | Os picos diminuem bastante com o limite e com um terra mais curto: artefato da medição / ruído de borda | Amplitude grande permanece com 20 MHz e ponta-e-corpo: ripple real (filtro de saída) | 7.3 |
| 14 | Componente sincronizado com a rede (disparo "Line") | Nenhum componente visível no dobro da rede | Ripple claro no dobro da rede crescendo com a carga (hipótese: lado primário) | 7.3 (causa NÃO VERIFICADA) |
| 15 | Corrente de carga em 5 V e 12 V puxada pelo scanner | 5 V com 2 A ou mais; 12 V com 0,2 A ou mais | Abaixo da carga mínima da PPQ-1003D: regulação dos outros trilhos não garantida | 6.1 |
| 16 | Pino de enable e entrada do MIC29302 durante a rampa | O enable cruza 0,8-2,4 V uma vez; entrada acima de cerca de 2,4 V antes de o núcleo ser necessário | Enable parado entre os limiares ou cruzando de novo; trilho do núcleo dando degraus | 5 |
| 17 | Teste A/B | O defeito some com a ATX e volta com a PPQ em capturas idênticas; uma das linhas 1-16 difere entre elas | Nenhuma diferença mensurável nas linhas 1-16: procure além da fonte (contato do conector, circuito de reset, CLK2) | todas |

## 9. Registro de buscas

Foram feitas 24 buscas distintas na web (datasheets Altera APEX 20K / FLEX 6000, AN 116, POR da Altera; datasheet do Intel386 EX e seções de reset do manual; proteção de dados por hardware Am29LV/Am29F; supervisores MAX809, ADM809, LM809, TPS3809, MIC809/811; MIC29302; Mean Well PPQ-1003 e método de ripple; ripple e tempo de subida ATX12V; medição de ripple TI, ADI, Tektronix, TDK-Lambda, LeCroy; diagnóstico de ripple de baixa frequência). Páginas que não puderam ser lidas: espelho do APEX em iastate.edu (pedido rejeitado), PDF de ripple e ruído da tracopower.com (erro de download).
