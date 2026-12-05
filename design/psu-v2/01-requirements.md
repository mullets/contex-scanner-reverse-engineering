# Fonte v2 para o scanner HP Designjet 815mfp (Contex GB67M, SUCF01): especificação de requisitos

English version: [01-requirements.en.md](01-requirements.en.md)

Versão 0.1, 5 dez. 2026. Situação: rascunho, escrito antes de qualquer medição de corrente, de pinagem ou de espaço físico. Nada aqui foi construído ou testado.

## Resumo (pt-BR)

- Arquitetura já escolhida: uma fonte AC-DC comercial certificada (comprada no Brasil) entrega um barramento único de 12 V ou 24 V; uma placa de baixa tensão (PCBWay) gera 3,3 V, 5,3 V, 12 V e 24 V com conversores modernos, partida controlada, sinal de "power-good"/retenção de reset, proteção de sobretensão e **sem carga mínima**.
- Tensões e tolerâncias vêm do manual Contex (seção 3.3): 3,3 V ±0,1; 5,3 V +0/-0,1 na fonte; 12 V +1/-0; 24 V ±1. Teto de corrente provisório: 10 / 10 / 2 / 0,3 A (valores da PPQ-1003D), até medirmos o consumo real.
- Requisitos de partida: rampa monotônica, no máximo 100 ms (FPGAs Altera) e, como alvo, 2 a 20 ms, como numa fonte ATX, com a qual o scanner liga; o 386EX precisa de 4,5-5,5 V e o firmware não tem watchdog, então a placa nunca pode entregar uma tensão "meio caída".
- A placa deve aceitar o chicote original (JST VH, CN2 de 5 vias e CN3 de 8 vias), mas **toda pinagem está marcada como NÃO VERIFICADA** até a medição com multímetro; o manual e o datasheet numeram os pinos em sentidos opostos.
- O lado da rede fica numa fonte certificada, porque só ela garante isolação reforçada, distâncias de escoamento e ensaios de segurança; a placa própria fica 100 % em extrabaixa tensão (SELV).
- Antes do layout, medir: corrente por trilho e por destino (J18, placa da lâmpada/motor, cabo de 4 fios da interface), pinagens, espaço físico do compartimento, tipo da placa de lâmpada (LME ou LMF) e tensão da rede no local.
- Inclui pontos de teste, conector opcional para o monitor ESP32 (sem pino de alimentação) e uma decisão provisória: barramento de 24 V (dedução, a confirmar no documento de arquitetura).

## 0. Como ler este documento

Rótulos usados em cada requisito e fato:

- **FATO**: dito no manual de serviço, num datasheet lido pelos relatórios de pesquisa, no firmware, numa foto, ou medido na nossa unidade (então marcado "medido"). Relatos de fórum nunca são FATO.
- **DEDUÇÃO**: raciocínio de engenharia a partir de fatos; pode estar errado; a base é indicada.
- **DESCONHECIDO**: não se sabe; precisa ser medido ou decidido. Os itens da seção 15 (DADOS EM ABERTO) bloqueiam o layout.

Palavras-chave: DEVE = obrigatório; DEVERIA = recomendação forte, um desvio exige justificativa escrita; PODE = opcional.

Abreviações de fontes (todos os caminhos relativos a `/home/claude/repo/`, salvo quando absolutos):

| Sigla | Arquivo |
|---|---|
| MAN | `/home/claude/agents/placa/man.txt` (Contex FSG/MTM/001 060511 + adendo FSG/MTM/002 + lista de peças SOG/PLS/013); números de linha dados como `MAN L1519` |
| COMP | `/home/claude/agents/placa/componentes.md` (notas sobre componentes da placa e árvore de alimentação) |
| FIND | `docs/en/hp815mfp-findings.md` |
| LOG | `docs/en/hp815mfp-test-log.md` |
| UPD | `docs/en/hp815mfp-updates-2026-12-05.md` |
| CHK | `docs/en/hp815mfp-bench-checklist.md` |
| P-README, P01, P04, P07, P08, P09, P10, P14 | `research/psu/README.md`, `research/psu/01-...md`, `04-...`, `07-...`, `08-...`, `09-...`, `10-...`, `14-...` |
| L01, L05 | `analysis/links/01-cpu-pins-chip-selects.md`, `analysis/links/05-boot-flash-reset-serial.md` |
| ESP | `tools/esp32-monitor/scanner_monitor.ino` |

## 1. Contexto e objetivo

**C-1** O scanner é um HP Designjet 815mfp, plaqueta Contex GB67M, UL Listed I.T.E. E125496; etiqueta da placa principal SUCF01. FATO (UPD §1; FIND §1).

**C-2** A fonte original é uma Mean Well PPQ-1003D (+3,3 V 10 A, +5 V 10 A, +12 V 2 A, +24 V 0,3 A, 114,2 W, controlador FAN4803CP-2), PCB PPQ-1003-R4, carimbo 0309. Está fora de linha, sem substituto direto. FATO (FIND §1; P01 §2, §6; P-README rodada 2). A peça de reposição Contex "Switch Mode Power Supply, Adjusted" 0080A058R01 aparece para os modelos com PPQ. FATO (MAN L9481, L9581-9582).

**C-3** Defeito que o projeto deve eliminar: o scanner muitas vezes não parte com a PPQ-1003D e parte depois de reconectar o J18 várias vezes; parte na primeira tentativa com uma fonte ATX de PC (n=1). O mecanismo não está provado; os candidatos são 5 V abaixo da carga mínima de 2 A enquanto a placa está em reset, rampa lenta ou não monotônica, comportamento de partida do 3,3 V com mag-amp, travamento da OVP, resistência de contato e sensibilidade do reset do lado da placa. FATO para os sintomas (LOG sessão 1; FIND §2); mecanismos DEDUÇÃO (síntese do P-README; P07 §7; P14 §7).

**C-4** Arquitetura definida pelo dono (entrada deste documento, não reaberta aqui): unidade AC-DC de prateleira certificada, comprada no Brasil, um barramento intermediário (12 V ou 24 V), PCB própria de baixa tensão fabricada e montada pela PCBWay gerando os trilhos do scanner, com sequenciamento controlado, sinal de power-good / retenção de reset, OVP e sem exigência de carga mínima.

## 2. Mapa de cargas: trilhos e para onde cada um vai

| Trilho | Cargas (manual) | Caminho físico na nossa unidade | Rótulo / fonte |
|---|---|---|---|
| +3,3 V | SUC ("+3" da placa principal: lógica LCX/LVT, SRAM, FLEX EPF6016A VCCINT/VCCIO, APEX VCCIO; provavelmente a entrada do LDO de 1,8 V do núcleo do APEX), placas de câmera CBE/CBF, placa de interface IMB/IMD (FireWire TSB43AA82, alimentação única de 3,3 V), painel SKD | J18 para a SUC; cabo separado para a placa de interface; câmeras pela SUC | Cargas FATO (MAN L1558; MAN L2209; COMP §2; P10 §1.1). Placa de interface alimentada direto pela fonte: FATO (FIND §1, "3.3 V from the PSU via J2"; P10 L84). Entrada do LDO do núcleo do APEX a partir do 3,3 V: DEDUÇÃO (COMP §2) |
| +5,3 V ("5V") | LME/LMx, CBE/CBF, SUC, IMB/IMD, MDA | J18 para a SUC, onde vira 5V_CAM (para as câmeras/MDA) e "+5" (CPU, cerca de 0,24 V mais baixo, através de um elemento não identificado); LMx J10 pino 4; placa de interface (R34 lado de cima +5,3 V) | Cargas FATO (MAN L1560; MAN L2205-2210; MAN L1644; MAN L2468). +5 = 5V_CAM menos 0,24 V (PPQ) / 0,33 V (ATX): FATO medido, elemento DESCONHECIDO (FIND §2; COMP §2). 386EX alimentado pelo +5: DEDUÇÃO (COMP §2) |
| +12 V | LMx, CBE/CBF (CCD e motor da câmera), ventilador, MDA (motor de elevação ATAC) | J18 para a SUC, onde vira 12V_CAM; LMx J10 pino 5; ventilador pela LMx (J7 na LME, J13/J14 na LMF) com controle de velocidade por NTC | Cargas FATO (MAN L1563-1565; MAN L2205; MAN L1645; MAN L1773-1775; MAN L8067-8069). Ventilador alimentado pela LMx, não direto: DEDUÇÃO. Se a nossa unidade tem ATAC/MDA: DESCONHECIDO |
| +24 V | Só o driver do motor de passo na LMx | LMx J10 pino 6 | FATO (MAN L1567; MAN L1646) |
| Local na SUC | APEX_SUP 1,8 V ±0,1, APEX_PLL 1,8 V ±0,05 (de reguladores da própria placa, não da fonte) | Não é saída nossa | FATO (MAN L2211; COMP §2) |
| Local na LMx | -5 V (a partir do 12 V), acionamento de lâmpada de ±200 V gerado a partir da rede | Não é saída nossa; a lâmpada fluorescente é acionada pelo lado de rede da LMx | FATO para a LME (MAN L1647-1649, Fig. 3-3 MAN L1800-1850); potência da lâmpada não tirada dos nossos trilhos: DEDUÇÃO |

**C-5** Tipo da placa de lâmpada/motor na nossa unidade: DESCONHECIDO. O manual tem LMEA (famílias Cougar/Chroma Tx) e LMFA (família XL 42, que tem outro conjunto de conectores e "+3.3 V supplied from the LMF board"). O nosso scanner tem régua de 42" (UPD §1). Antes do layout, o dono DEVE ler a marcação da placa, porque com uma placa LMF o caminho do 3,3 V até a SUC pode passar pela placa da lâmpada. FATO para as duas afirmações do manual (MAN L1631-1650; MAN L8001-8020, L8239, L8324-8325); relevância para a nossa unidade DESCONHECIDA.

**C-6** Referência medida na nossa placa com a PPQ, partida boa (4 dez. 2026): 12V_CAM 12,19 V, 5V_CAM 5,27 V, +3 3,23 V, +5 5,03 V, APEX_SUP 1,79 V. Partida com falha: +5 = 4,95 V. Com uma fonte ATX (parte na primeira tentativa): 5V_CAM 4,98 V, +5 4,65 V, +3 3,16 V. FATO, medido, n=1 (LOG sessão 1; FIND §2).

## 3. Barramento intermediário (critérios de decisão)

**R-BUS-01** (DEVE) A tensão do barramento SERÁ escolhida em `02-architecture` entre 12 V e 24 V com estes critérios: (a) a saída de 12 V precisa de +1/-0 V (12,0-13,0 V) e a saída de 24 V de ±1 V; (b) corrente no barramento no teto provisório; (c) topologia de conversor para cada trilho (só buck, ou buck mais boost); (d) consequência de uma chave do lado alto em curto no trilho de 3,3 V. DEDUÇÃO.

**R-BUS-02** (info) Potência de saída no teto provisório = 3,3 x 10 + 5,3 x 10 + 12 x 2 + 24 x 0,3 = 117,2 W (a própria PPQ é especificada em 114,2 W no total). Supondo 88 % de eficiência na PCB, o barramento entrega cerca de 133 W: cerca de 5,6 A em 24 V ou 11 A em 12 V. DEDUÇÃO (aritmética sobre P01 §2).

**R-BUS-03** (info) Preferência provisória: **barramento de 24 V**. Motivos: metade da corrente no barramento; todos os trilhos baixos viram conversões buck; o trilho de 24 V (±1 V) pode ser uma passagem direta protegida a partir de uma AC-DC de 24 V ajustada em cerca de 24,0-24,5 V; uma passagem direta de 12 V herdaria a tolerância da AC-DC e a queda no cabo diante de um limite inferior rígido de 12,0 V, então o 12 V precisaria de regulador próprio de qualquer jeito. Contra-argumento: uma chave de buck em curto expõe as cargas de 3,3 V a 24 V em vez de 12 V; os dois passam do máximo absoluto de 4,6 V das FPGAs, então o crowbar do R-PROT-03 é necessário nos dois casos. DEDUÇÃO.

## 4. Tensão de saída e tolerância por trilho

As tolerâncias são as do manual; os pontos de ajuste são escolhidos dentro delas. "No conector de saída" significa nos pinos do conector da PCB, que substituem o CN2/CN3 da PPQ.

| ID | Trilho | Tolerância do manual (ponto de medição) | Ponto de ajuste exigido e janela estática no conector de saída (linha, carga de 0 ao teto, temperatura, envelhecimento) | Rótulo / fonte |
|---|---|---|---|---|
| R-V-01 | 3,3 V | +3,3 V ±0,1 V no CN3 da fonte (MAN L1520); "+3" ±0,1 na SUC (MAN L2209); +3.3V_D1 ±0,1 na IMD (MAN L2469); VCCIO de FLEX/APEX 3,00-3,60 V (P08 §1) | 3,30 V, janela 3,26-3,34 V | Tolerância FATO; ponto de ajuste DEDUÇÃO (deixa cerca de 60 mV para queda no chicote e transientes dentro de ±0,1 V) |
| R-V-02 | 5,3 V | +5,3 V +0/-0,1 V no CN2 da fonte (MAN L1522); no máximo 5,3 V na SMPS e no mínimo 5,1 V na placa de câmera (MAN L1532-1534); 5V_CAM +5,3 +0/-0,2 e +5 = 5,1 +0,1/-0,2 na SUC (MAN L2207-2210); 386EX 4,5-5,5 V (P08 §2) | 5,27 V, janela 5,22-5,30 V | Tolerância FATO; ponto de ajuste DEDUÇÃO: o +5 fica 0,24-0,33 V abaixo do 5V_CAM (C-6), e um supervisor de 5 V classe L pode disparar em qualquer ponto de 4,50 a 4,75 V (P08 §4), então o 5V_CAM deve ficar sempre em cerca de 5,1 V ou acima |
| R-V-03 | 12 V | +12 V +1/-0 V (MAN L1523, L2205, L1645); a Fig. 3-1 imprime ±0,5 V (MAN L1608) | 12,40 V, janela 12,20-12,60 V | Tolerância FATO (dois valores conflitantes no manual); ponto de ajuste DEDUÇÃO: atende às duas leituras (sobreposição de 12,0-12,5 V) |
| R-V-04 | 24 V | +24 V ±1 V (MAN L1524, L1646) | 24,0 V, janela 23,5-24,5 V | Tolerância FATO; ponto de ajuste DEDUÇÃO |

**R-V-05** (DEVE) Janela dinâmica (degraus de carga de 50 % do máximo real medido, 1 A/µs no 3,3 V e no 5,3 V): o 3,3 V fica dentro de 3,20-3,40 V; o 5,3 V dentro de 5,10-5,40 V; o 12 V dentro de 12,0-13,0 V; o 24 V dentro de 23-25 V. DEDUÇÃO (limites do manual usados como envelope de transiente; piso de 5,10 V vindo do R-V-02).

**R-V-06** (DEVERIA) O 3,3 V e o 5,3 V DEVERIAM ter pinos opcionais de sensoriamento remoto (Kelvin), com sensoriamento local como padrão, escolhido por jumpers de 0 Ω, para que o ponto de ajuste possa ser mantido no J18 depois que a pinagem dele for conhecida. DEDUÇÃO (P09 §6 mostra cerca de 0,3 V perdidos entre a fonte e a placa na montagem com ATX).

**R-V-07** (DEVE) Se houver ajuste (trimpot ou opção de resistor) no 3,3 V ou no 5,3 V, toda a faixa dele DEVE ficar pelo menos 5 % abaixo do disparo mínimo da OVP do mesmo trilho. A faixa de ajuste do 3,3 V da PPQ (3,14-3,63 V) se sobrepunha à janela da OVP dela (a partir de 3,6 V); isso não pode se repetir. FATO para a sobreposição na PPQ (P14 §4.3); requisito DEDUÇÃO. A faixa de ajuste NÃO DEVERIA ser mais larga que ±5 %.

## 5. Corrente por trilho

As correntes reais **não foram medidas** (FIND questão aberta 8; `docs/en/open-questions.md` item 8). Até que sejam, as especificações originais são o teto.

| ID | Trilho | Teto contínuo | Pico de curta duração a entregar sem desarmar | Base |
|---|---|---|---|---|
| R-I-01 | 3,3 V | 10 A | 13 A por 100 ms (carga da capacitância da placa na partida) | Nominal 10 A, faixa 0-15 A: FATO (P01 §2). Valor de pico DEDUÇÃO |
| R-I-02 | 5,3 V | 10 A | 13 A por 100 ms | Nominal 10 A, faixa 2-15 A: FATO (P01 §2). Pico DEDUÇÃO |
| R-I-03 | 12 V | 2 A | 3 A por 500 ms (partida do motorredutor DC da câmera, do ventilador, do motor ATAC) | Nominal 2 A, faixa 0,2-3 A: FATO (P01 §2). Cargas de motor FATO (MAN L1563-1565; MAN L9496 "DC Gear Motor, 12V (Camera)"). Pico DEDUÇÃO |
| R-I-04 | 24 V | 0,3 A | 1 A por 500 ms (motor de passo) | Nominal 0,3 A, faixa 0-1 A: FATO (P01 §2). Pico DEDUÇÃO |

**R-I-05** (DEVE) Nenhuma carga mínima em nenhum trilho: todos os trilhos regulam dentro da seção 4 de 0 A até o teto, sem precisar de resistor de pré-carga e sem mudança de comportamento em carga leve. FATO para a exigência do dono (C-4); motivação: mínimos da PPQ de 2 A no 5 V e 0,2 A no 12 V, e o 3,3 V com mag-amp perdendo margem quando o 5 V está abaixo do mínimo (FATO P01 §2; DEDUÇÃO P14 §2.3, §7).

**R-I-06** (DEVERIA) Os conversores de 3,3 V, 5,3 V e 12 V DEVERIAM funcionar em PWM forçado de frequência fixa (sem pulse skipping nem modo burst), para que a carga leve não crie ripple de baixa frequência nas alimentações do CCD e do FireWire. DEDUÇÃO (P10 §1; R-RIP abaixo).

**R-I-07** (DEVE) A soma dos tetos contínuos PODE passar da especificação da AC-DC só se o R-AC-02 for atendido com correntes medidas; até a medição, a unidade AC-DC DEVE ser dimensionada para o teto completo de 117,2 W mais as perdas da PCB. DEDUÇÃO.

## 6. Requisitos das cargas para a rampa de partida

Fatos das cargas:

- Altera APEX 20KE e FLEX 6000: subida do VCC em no máximo 100 ms e **monotônica**; qualquer ordem de VCCINT/VCCIO é tolerada; se o VCC "começa a falhar" no modo usuário, a FPGA para e precisa ser reconfigurada (FATO, P08 §1.1-1.3).
- Intel386 EX (25 MHz, versão de 5 V): VCC 4,5-5,5 V, máximo absoluto 6,5 V; RESET (pino 110, ativo em alto, Schmitt) alto por pelo menos 16 ciclos de CLK2 (320 ns); comportamento abaixo de 4,5 V sem reset indefinido; o pino de RESET não tem filtro de ruído e precisa de um sinal limpo (FATO, P08 §2; L05 §2 passo 0; L01 §8).
- Nenhum watchdog é habilitado ou atendido pelo firmware; uma CPU que sai mal do reset fica travada até a alimentação ser desligada e religada (FATO para o código, L01 §8, L05 §2.4; consequência DEDUÇÃO, L05 §2.5).
- Gerador de reset não identificado (IC57 é o principal candidato) (DESCONHECIDO, L05 §4; FIND §1).
- A placa aceita a fonte ATX: o ATX exige subida em 0,1-20 ms, inclinação positiva suave de 10-90 %, sobressinal abaixo de 10 %, +12 V e +5 V nunca abaixo de +3,3 V, 3,3 V em regulação até 20 ms depois deles (FATO para o guia ATX, P08 §6.3, P07 §4; aceitação pela placa FATO medido n=1, LOG teste 3).
- A PPQ promete 800 ms de estabelecimento, 50 ms de subida, nenhuma garantia de monotonicidade ou de ordem, nenhum power-good (FATO, P01 §2; P08 §6.1).
- PHYs da classe do TSB43AA82: reset pelo menos 2 ms depois que a alimentação está estável (valor de um componente irmão, NÃO VERIFICADO para o chip exato; resumo do P10 e §1).

Requisitos:

**R-RAMP-01** (DEVE) Cada saída sobe de forma monotônica (sem inclinação negativa, sem patamar seguido de reversão, sem reinício) de 0 V até sua janela, com tempo de 10-90 % entre 2 ms e 20 ms. DEDUÇÃO: dentro do limite de 100 ms das FPGAs (FATO) e dentro da faixa ATX que se sabe que a placa aceita.

**R-RAMP-02** (DEVE) Sobressinal na partida de no máximo 3 % no 3,3 V e no 5,3 V, 5 % no 12 V e no 24 V, com qualquer carga de 0 A até o teto e com a capacitância de saída do R-RAMP-05. DEDUÇÃO (o 5,3 V tem limite +0; margem da OVP do 3,3 V; o ATX permite 10 %).

**R-RAMP-03** (DEVE) Partida segura com pré-polarização: se uma saída já estiver parcialmente carregada (carga residual ou realimentação de outro trilho pela placa), o conversor dela NÃO DEVE absorver corrente nem puxá-la para baixo durante a partida. DEDUÇÃO (alimentação reversa por estruturas de proteção, P07 §6; carga residual impede um reset adequado, P07 §4).

**R-RAMP-04** (DEVE) Todos os trilhos chegam às suas janelas até 1,0 s depois que o barramento fica válido, e até 2 s depois de ligar a CA, incluindo o tempo de estabelecimento da AC-DC. DEDUÇÃO (a PPQ levava 800 ms; P09 §5 registra atraso de partida de 1-2 s em 127 V em algumas unidades isoladas).

**R-RAMP-05** (DEVE) A partida DEVE atender ao R-RAMP-01/02 com uma carga capacitiva externa por trilho de pelo menos 4,7 mF no 3,3 V e no 5,3 V, 1 mF no 12 V e 470 µF no 24 V (desacoplamento da placa mais chicote). DEDUÇÃO; valores a revisar quando a capacitância de entrada da placa for estimada (DADOS EM ABERTO).

**R-RAMP-06** (DEVE) Um reinício só é permitido depois que todas as saídas forem descarregadas ativamente abaixo de 10 % do nominal e ficarem desligadas por pelo menos 1 s. DEDUÇÃO (carga residual acima do limiar inferior do POR impede um reset adequado, P07 §4; sem watchdog, L05 §2.4).

## 7. Sequenciamento

**R-SEQ-01** (DEVE) Sequência padrão ("estilo ATX"): 3,3 V, 5,3 V e 12 V partem juntos a partir de um enable comum; durante a rampa, o 5,3 V e o 12 V NÃO DEVEM ficar abaixo do 3,3 V menos 0,2 V; os três chegam às suas janelas com no máximo 20 ms de diferença entre eles; o 24 V (motor) só parte depois que o 3,3 V e o 5,3 V estiverem na janela. DEDUÇÃO: copia a ordem ATX que a placa aceita (FATO P08 §6.3; LOG teste 3); as FPGAs toleram qualquer ordem (FATO P08 §1); a PPQ derivava todos os trilhos de um conversor só, então eles subiam juntos (DEDUÇÃO P09 §5).

**R-SEQ-02** (DEVE) A ordem e os atrasos (0-50 ms por trilho) DEVEM poder ser mudados por opções de BOM (resistores, capacitores, jumpers de 0 Ω) sem mudar o layout, para que outra sequência possa ser testada se as capturas de bancada pedirem. DEDUÇÃO (a necessidade real de sequenciamento da placa é DESCONHECIDA, P09 §8).

**R-SEQ-03** (DEVE) Desligamento: todos os trilhos são desligados juntos e descarregados ativamente; durante o decaimento, o 3,3 V NÃO DEVE passar do 5,3 V por mais de 0,3 V. DEDUÇÃO (risco de alimentação reversa, P07 §6; 386EX no +5 com lógica de 3,3 V, COMP §2).

**R-SEQ-04** (DEVE) Sequenciamento, supervisão e proteção DEVEM funcionar sem firmware (hardware de supervisor/sequenciador). Se houver um microcontrolador para indicação ou registro, ele NÃO DEVE estar no caminho que habilita, sequencia ou protege os trilhos. DEDUÇÃO (o scanner não tem watchdog; a fonte não pode acrescentar um segundo ponto de falha de software).

## 8. Power-good e retenção de reset

**R-PG-01** (DEVE) PG interno: ativado só quando os quatro trilhos estão dentro das janelas estáticas (seção 4) e o barramento está acima do limiar de subtensão; ativado depois de um atraso de 200 ms (opção de BOM de 100-500 ms) após o último trilho entrar na janela. DEDUÇÃO (atraso do PWR_OK do ATX de 100-500 ms, P07 §4; timeouts de supervisores de 120-560 ms, P08 §4).

**R-PG-02** (DEVE) O PG desativa em até 50 µs quando qualquer trilho sai de uma janela 5 % mais larga que sua janela estática, ou quando o barramento cai abaixo do limiar de aviso (R-ACL-02). DEDUÇÃO.

**R-PG-03** (DEVE) DEVE haver uma saída RESET_HOLD, derivada do PG, disponível em duas formas escolhidas por BOM: (a) push-pull ativa em alto, lógica de 5 V, bordas monotônicas com subida/descida abaixo de 1 µs, para uso direto numa linha de reset como o RESET do 386EX (ativo em alto, sem filtro de ruído); (b) dreno aberto ativa em baixo, para a entrada de reset manual de um supervisor. Padrão: não ligada ao scanner. FATO para a polaridade do reset do 386EX e a necessidade de sinal limpo (L05 §2, §4; P08 §2); requisito DEDUÇÃO. Onde injetá-la na SUCF01 é DESCONHECIDO até o gerador de reset ser identificado (L05 §4; questão aberta 3).

**R-PG-04** (DEVE) O PG (dreno aberto, só com pull-up externo) também vai para o conector de monitoração (seção 13) e para um LED frontal.

**R-PG-05** (info) Expectativa: com rampas limpas, monotônicas, no estilo ATX, e sem carga mínima, o gerador de reset da própria placa pode bastar e o RESET_HOLD talvez nunca precise ser ligado. DEDUÇÃO (o ATX faz a placa partir, LOG teste 3).

## 9. Ripple e ruído

Fatos: especificação da PPQ de 100 mVp-p no 3,3/5 V, 150 mVp-p no 12/24 V, 20 MHz, par trançado de 12", 0,1 µF + 47 µF (P01 §2; P08 §6.1-6.2). Os limites ATX são 50 mVp-p no 3,3/5 V e 120 mVp-p no 12 V, e a placa funciona com ATX (P08 §6.3, §8 linha 11). O 12 V e o 5,3 V alimentam as placas de câmera CCD (MAN L1891-1893). O TSB43AA82 funciona a partir do 3,3 V com só filtragem local por ferrite/capacitor (P10 §1.1, L84).

**R-RIP-01** (DEVE) Ripple e ruído, medidos pelo método da Mean Well no conector de saída, com qualquer carga de 0 A até o teto: 3,3 V ≤ 30 mVp-p; 5,3 V ≤ 30 mVp-p; 12 V ≤ 50 mVp-p; 24 V ≤ 100 mVp-p. DEDUÇÃO (melhor que a referência ATX, porque o CCD e o PHY FireWire ficam nesses trilhos).

**R-RIP-02** (DEVE) Nenhuma componente no dobro da frequência da rede (100/120 Hz) acima de 10 mVp-p no 3,3 V e no 5,3 V, em plena carga e com entrada de 90 Vca. DEDUÇÃO (ripple de baixa frequência vindo de um primário fraco causou o colapso do 3,3 V num caso documentado, P14 §6 caso 1).

**R-RIP-03** (DEVERIA) Frequências de chaveamento fixas, em 300 kHz ou acima, e não iguais nem múltiplos baixos da taxa de linha do CCD ou do clock FireWire de 24,576 MHz. Taxa de linha do CCD DESCONHECIDA; DEDUÇÃO.

## 10. Proteção

**R-PROT-01** (DEVE) OVP por trilho, independente da malha de regulação (referência e comparador separados), com limiares:

| Trilho | Disparo da OVP (mín.-máx. dentro da tolerância) | Limite de carga que ela protege | PPQ original | Rótulo / fonte |
|---|---|---|---|---|
| 3,3 V | 3,70-3,90 V | Máx. absoluto do VCCIO de FLEX/APEX 4,6 V; máx. recomendado do VCCIO 3,60 V; PHY classe TSB 3,6 V máx. | 3,6-4,3 V, com travamento | Limites de carga FATO (P08 §1.1-1.2; P10 §1.1 PHY irmão); limiar DEDUÇÃO |
| 5,3 V | 5,85-6,10 V | Máx. absoluto do 386EX 6,5 V; limites das placas de câmera e de interface DESCONHECIDOS | 5,75-6,75 V, com travamento | FATO (P08 §2; P01 §2); limiar DEDUÇÃO |
| 12 V | 13,8-14,4 V | Máx. do manual 13,0 V; máx. absoluto do CCD/motor DESCONHECIDO | nenhuma listada | DEDUÇÃO |
| 24 V | 27,0-28,0 V | Máx. do manual 25 V; máx. absoluto do driver do motor de passo DESCONHECIDO | nenhuma listada | DEDUÇÃO |

**R-PROT-02** (DEVE) Resposta da OVP: qualquer trilho acima do limiar por mais de 20 µs desliga **todos** os trilhos (desligamento comum), desativa o PG, trava e acende um LED de falha. O travamento é desfeito retirando o barramento (CA desligada) ou por um botão local. DEDUÇÃO (filtro contra transientes inofensivos, P14 §4.1 Billings; o travamento repete o comportamento original, P01 §2).

**R-PROT-03** (DEVE) Proteção contra chave do lado alto em curto: nos trilhos de 3,3 V e 5,3 V, um crowbar (SCR ou MOSFET) DEVE grampear o trilho abaixo da faixa do R-PROT-01 em até 10 µs após a detecção de OV, e o elemento de entrada do barramento (fusível eletrônico/chave de carga mais fusível) DEVE abrir para interromper a corrente do crowbar. O crowbar DEVE sobreviver até o elemento de entrada abrir. DEDUÇÃO (um barramento de 12 V ou 24 V num trilho de 3,3 V passaria do máximo absoluto de 4,6 V das FPGAs, P08 §1).

**R-PROT-04** (DEVE) Sobrecorrente por trilho: limite em 120-140 % do teto contínuo (depois das folgas de pico do R-I); sobrecorrente sustentada (> 200 ms) ou curto-circuito desliga todos os trilhos; até 3 novas tentativas automáticas em intervalos ≥ 1 s com descarga completa (R-RAMP-06), depois trava. DEDUÇÃO (a PPQ usava limitação por corrente constante de 105-135 % com recuperação automática, P01 §2; motores e cargas capacitivas precisam de comportamento de corrente constante na partida, P07 §3).

**R-PROT-05** (DEVE) Entrada do barramento: fusível dimensionado para o barramento; proteção contra polaridade reversa; grampeamento por TVS; limitação de inrush para que a capacitância de entrada da PCB fique dentro da carga capacitiva especificada para a AC-DC. DEDUÇÃO.

**R-PROT-06** (DEVERIA) Sobretemperatura: a PCB desliga todos os trilhos acima de uma temperatura de ponto quente que mantenha todos os componentes dentro das especificações, e só religa depois de esfriar mais o R-RAMP-06. A PPQ não tinha. FATO para a PPQ (P01 §2); requisito DEDUÇÃO.

## 11. Inrush, conexão a quente e perda de CA

**R-HP-01** (DEVE) Os conectores do lado do scanner **não** admitem conexão a quente; mesmo assim, a PCB DEVE sobreviver sem danos a uma conexão ou desconexão energizada dos seus conectores de saída (TVS em cada trilho, limite de corrente). A prática de reconectar energizado deve acabar no uso. FATO para os riscos (P07 §6: ordem de contato aleatória, contatos estanhados não devem interromper corrente, oscilação RLC); requisito DEDUÇÃO.

**R-HP-02** (DEVE) O conector do barramento entre a AC-DC e a PCB DEVE ter chave mecânica e polarização.

**R-ACL-01** (DEVE) Hold-up: com a CA retirada em plena carga, todos os trilhos ficam dentro das janelas estáticas por pelo menos 16 ms (os 16-18 ms da PPQ). Isso pode vir do hold-up da própria AC-DC mais a capacitância de barramento da PCB. FATO para o valor da PPQ (P01 §2); requisito DEDUÇÃO.

**R-ACL-02** (DEVE) Comportamento em subtensão da rede (brown-out): quando o barramento cai abaixo de um limiar de aviso, o PG desativa primeiro; depois, pelo menos 1 ms mais tarde e antes que qualquer trilho saia da janela estática, todos os trilhos são desligados juntos e descarregados (R-SEQ-03). Os trilhos NUNCA DEVEM ficar mais de 1 ms entre "na janela" e "abaixo de 10 %" (sem brown-out parcial). DEDUÇÃO: uma queda abaixo de 4,5 V no trilho da CPU que não gere reset pode travar uma CPU sem watchdog (P08 §4; L05 §2.4-2.5).

**R-ACL-03** (DEVE) O reinício depois da perda de CA segue o R-RAMP-06 e exige que o barramento fique válido continuamente por ≥ 200 ms (bloqueio por subtensão com histerese), para que uma chave de rede com mau contato ou um variac subindo devagar não produzam partidas parciais repetidas. DEDUÇÃO (oscilação na entrada causa disparos falsos e partidas repetidas, P07 §3).

**R-ACL-04** (DEVE) Inrush visto pela rede: o inrush de partida a frio da AC-DC NÃO DEVERIA passar dos 40-50 A da original. FATO para a original (P01 §2; FIND §2); requisito DEDUÇÃO.

## 12. Conectores e pinagens

Todas as pinagens abaixo são **NÃO VERIFICADAS** até serem medidas com multímetro no nosso chicote e na nossa placa.

**C-7** Conectores da PPQ (numeração do datasheet): CN1 JST B3P-VH: 1 CA/L, 2 sem pino, 3 CA/N. CN2 JST B5P-VH: 1-3 +5 V, 4 +12 V, 5 +24 V. CN3 JST B8P-VH: 1-3 +3,3 V, 4-8 COM. Carcaça de acoplamento JST VHR, terminal SVH-21T-P1.1. FATO (P01 §3).

**C-8** Numeração do manual para os mesmos conectores: CN2 pino 1 = 24 V, pino 2 = 12 V, pinos 3-5 = 5,3 V; CN3 pinos 6-8 = 3,3 V, pinos 1-5 = GND. FATO (MAN L1519-1524). As duas numerações são espelhadas, o que é coerente com os mesmos pinos físicos contados a partir de pontas opostas: DEDUÇÃO. As funções físicas dos pinos DEVEM ser confirmadas com multímetro antes do layout (P01 §3; P14 §8 passo 0).

**C-9** Lado do scanner: o J18 na SUC é um Molex Mini-Fit Jr 2x4, pinagem fora do manual: DESCONHECIDO (FIND §1; COMP §2-3). LME J10: pino 4 +5,3 V, pino 5 +12 V, pino 6 +24 V, pinos 1-3 não informados (FATO para a LME, MAN L1644-1646; DESCONHECIDO para a nossa placa de lâmpada, C-5). Placa de interface: um cabo separado de 4 fios levando 3,3 V e provavelmente 5,3 V: pinagem DESCONHECIDA (P09 §8; FIND §1; o 5,3 V vindo de MAN L2468 é uma DEDUÇÃO para o cabo). Ventilador: no J7 da LMx (LME; a extração de texto sugere 1-2 NTC, 3-4 ventilador) ou J13/J14 (LMF): NÃO VERIFICADO (MAN L1820-1830, L8069). J19 (2-3 vias, ao lado do J18): função DESCONHECIDA (COMP §3).

**C-10** Como os fios do CN2/CN3 da PPQ se dividem entre o J18, o J10 da LMx e o cabo da interface (emendas, terminais com crimpagem dupla, carcaças separadas): DESCONHECIDO.

Requisitos:

**R-CON-01** (DEVE) Saídas principais: um conector JST B5P-VH e um JST B8P-VH com as **mesmas funções físicas de pino da PPQ-1003D**, para que o chicote original encaixe sem alteração. DEDUÇÃO (mantém intacta a fiação do J18, da LMx e da interface; FATO que o chicote termina em carcaças VHR, P01 §3; P07 §1).

**R-CON-02** (DEVE) A PCB NÃO DEVE supor a numeração do datasheet nem a do manual: os footprints dos conectores só são posicionados depois que o C-8 for resolvido por medição, e a serigrafia DEVE imprimir o nome do trilho em cada pino, não só um número.

**R-CON-03** (DEVERIA) Footprints (por padrão não montados) para um segundo conjunto de saídas em Molex Mini-Fit Jr (para um futuro chicote novo direto ao J18), com pelo menos dois contatos por trilho para 3,3 V, 5,3 V e GND. DEDUÇÃO (Mini-Fit Jr 7 A por circuito com 16-18 AWG em carcaças de 7-10 circuitos, durabilidade de 30 ciclos de acoplamento, P07 §5).

**R-CON-04** (DEVE) Corrente por contato: ≤ 5 A por contato JST VH e ≤ 5 A por contato Mini-Fit no teto; com três contatos VH por trilho (como na PPQ), 10 A dá 3,3 A por contato. DEDUÇÃO; especificação do catálogo do JST VH não lida no material local (DESCONHECIDO; conferir antes do layout).

**R-CON-05** (DEVE) Entrada do barramento: borne de parafuso ou conector de potência com chave mecânica, especificado para ≥ 1,5 x a corrente do barramento no teto, com ponto separado de PE/chassi só se o R-SAFE-05 exigir.

**R-CON-06** (DEVE) A entrada CA da AC-DC se liga ao cabo CA existente que alimentava o CN1 da PPQ (JST VH de 3 pinos, L e N com a posição do meio vazia). O caminho da rede a montante (Power Entry Module, filtro RFI e, nos modelos com LME, pelo J1 da LMx "to SMPS") é FATO para os modelos do manual (MAN L9575-9576; MAN L1800-1810) e DESCONHECIDO para a nossa unidade: rastrear.

## 13. Conector de monitoração para o monitor de trilhos ESP32

Fatos da ferramenta: ESP32 clássico, ADC no GPIO34 (trilho de 3,3 V, divisor 10k/10k, fator 2,0) e no GPIO35 (trilho de 5 V, divisor 22k/10k, fator 3,2); a tensão no pino deve ficar abaixo de 2,4 V; ESP32 alimentado só pela USB do PC; terra no GND_T1 ou GND2; **nunca** ligar os pinos 3V3 ou 5V/VIN do ESP32 ao scanner; a ferramenta vê eventos de uma fração de milissegundo, não ruído rápido. FATO (comentário de cabeçalho e constantes do ESP; LOG "Tools built for the tests").

**R-MON-01** (DEVE) Um conector de 2,54 mm com chave mecânica (ex.: 2x5) com: 2 x GND; derivações divididas do 3,3 V, 5,3 V, 12 V, 24 V e do barramento; PG; FAULT. **Nenhum pino de alimentação** de qualquer tipo. DEDUÇÃO a partir do FATO acima.

**R-MON-02** (DEVE) Escala: o máximo de OVP no pior caso de cada trilho corresponde a ≤ 2,0 V no conector. Para ficar compatível com o sketch existente, o 3,3 V usa fator 2,0 (3,90 V → 1,95 V) e o 5,3 V fator 3,2 (6,10 V → 1,91 V); o 12 V fator 8,0 (14,4 V → 1,80 V); o 24 V e o barramento fator 16,0 (28 V → 1,75 V). Tolerância do divisor de 0,1 %, fator impresso na serigrafia. DEDUÇÃO.

**R-MON-03** (DEVE) Cada derivação: impedância de fonte de Thévenin ≤ 10 kΩ, resistor em série ≥ 1 kΩ mais grampeamento para proteger uma entrada do ESP32 com o ESP32 desligado, largura de banda ≥ 10 kHz (RC). DEDUÇÃO.

**R-MON-04** (DEVE) PG e FAULT como saídas de dreno aberto com resistor em série; o pull-up fica do lado do ESP32 (para o 3,3 V dele). DEDUÇÃO.

**R-MON-05** (PODE) Pinos do conector dispostos para que a fiação de dois canais existente (GPIO34 = 3,3 V, GPIO35 = 5 V) caia em pinos vizinhos; canais extras vão para outras entradas do ADC1 numa revisão futura do sketch.

## 14. Mecânica, térmica, rede, segurança, manutenção, pontos de teste

### 14.1 Envelope mecânico

**C-11** PPQ original: 177,8 x 107,95 x 40 mm mais até 3 mm de terminais salientes; 4 furos de 3,96 mm num padrão de 165,1 x 95,25 mm; o furo M1 é o terra de segurança. FATO (P01 §3). Ela fica sobre um "mounting console" fixado por dois parafusos e sobre uma folha isolante (peça 6738A201R01). FATO (MAN L6425-6427; MAN L9573). O volume livre real do compartimento da fonte é DESCONHECIDO (P09 §8).

**R-MECH-01** (DEVERIA) A PCB, ou uma placa de suporte que segure a PCB e a AC-DC, se fixa no padrão original de quatro furos (165,1 x 95,25 mm), para que o console seja reaproveitado sem furar. DEDUÇÃO.

**R-MECH-02** (DEVE) A altura total e a área ocupada cabem no compartimento medido (DADOS EM ABERTO), com ≥ 5 mm de isolação ou folga embaixo da PCB e cerca de 10 mm em volta de partes de rede em quadro aberto. FATO para a orientação de instalação de quadro aberto da Mean Well (P01 §5); requisito DEDUÇÃO.

**R-MECH-03** (DEVE) O conjunto continua removível com as mesmas ferramentas da original (o console é movido para manutenção do motor de passo em alguns modelos). FATO para a etapa de manutenção (MAN L6425-6427); requisito DEDUÇÃO.

### 14.2 Ambiente térmico

**C-12** O scanner tem um ventilador de refrigeração (92 mm em alguns modelos) com controle de velocidade por NTC e filtro de poeira, e uma nota "Airflow into scanner" nos diagramas de fiação; se o compartimento da fonte está no fluxo de ar é DESCONHECIDO. FATO (MAN L1773-1775, L6520-6527, L9558-9560, L7094). A PPQ era especificada para 100 % de carga até 50 °C com 17 CFM, e só 70 % até 40 °C em convecção natural. FATO (P01 §2). Nenhuma especificação de ambiente para o scanner foi encontrada no manual: DESCONHECIDO.

**R-TH-01** (DEVE) Entregar o teto completo continuamente a 50 °C de ambiente em convecção natural, com todos os componentes dentro das especificações e capacitores eletrolíticos num ponto quente que dê ≥ 10 anos nessa temperatura (tipos de longa vida especificados para 105 °C, ou de polímero). DEDUÇÃO (não se pode supor fluxo de ar até medir).

**R-TH-02** (DEVERIA) A AC-DC é escolhida com a redução de potência aplicada para 50 °C de ambiente em convecção. DEDUÇÃO.

### 14.3 Rede

**R-MAINS-01** (DEVE) Entrada universal de 90-264 Vca, 50/60 Hz, sem chave seletora de tensão, PFC ativo. FATO que a original tinha 90-264 Vca e PFC (P04 §4; P01 §2); a rede de São Paulo normalmente é de 127 V (P09 §5); o Brasil também usa 220 V; a tensão no local do dono é DESCONHECIDA. Requisito DEDUÇÃO (uma chave seletora pode ficar na posição errada).

**R-MAINS-02** (DEVE) Desempenho completo (seções 4-11) a partir de 100 Vca, e em 90 Vca com a redução de potência que o fabricante da AC-DC indicar. DEDUÇÃO.

### 14.4 Segurança e certificação

**R-SAFE-01** (DEVE) Tudo o que está ligado à rede fica dentro da AC-DC certificada. A PCB própria leva só o barramento e os trilhos do scanner (SELV / ES1, tudo abaixo de 60 V CC). DEDUÇÃO.

**R-SAFE-02** (DEVE) A AC-DC DEVE ser certificada pela IEC/UL 62368-1 (ou IEC/UL 60950-1) com relatório CB, Classe I (borne de PE), isolação reforçada entre entrada e saída, corrente de fuga ≤ 1 mA em 240 Vca (o valor da PPQ), emissões conduzidas Classe B. FATO para as especificações da PPQ (P01 §2, §7: UL60950-1, TUV EN60950-1, 3 kVca I/P-O/P, fuga < 1 mA, EN55022 Classe B); requisito DEDUÇÃO. Se uma marcação do INMETRO se aplica a essa categoria de produto no Brasil não foi pesquisado: DESCONHECIDO.

Por que o lado da rede precisa ser certificado (DEDUÇÃO): o scanner como um todo é I.T.E. listado na UL com uma fonte de componente reconhecido (UPD §1; P01 §7); a barreira de isolação, o escoamento, a distância de isolação, o hi-pot e os ensaios de falha e de temperatura de um conversor de rede não podem ser feitos nem certificados numa placa única da PCBWay; a fonte original fica ao lado da placa LMx, cuja metade esquerda leva rede e o acionamento de lâmpada de ±200 V (MAN L1637-1638; L1647-1649), então qualquer fiação de rede caseira ali acrescenta risco de choque e de incêndio; e uma unidade certificada mantém a especificação de fusível, o PFC e a EMC sob responsabilidade do fabricante.

**R-SAFE-03** (DEVE) Nenhum ajuste ou teste do novo projeto pode exigir medições na rede ou no lado primário (a PPQ precisava de pontas de prova no primário para alguns diagnósticos, síntese do P-README). DEDUÇÃO.

**R-SAFE-04** (DEVE) A AC-DC é aterrada pelo borne FG/PE ao chassi do scanner, como a PPQ era pelo FG/M1. FATO para a PPQ (P01 §3); requisito DEDUÇÃO.

**R-SAFE-05** (DEVE) A PCB NÃO DEVE ligar por conta própria o GND da saída ao chassi/PE. As saídas da PPQ eram ensaiadas a 0,5 kVca contra o FG, ou seja, não eram ligadas rigidamente dentro da fonte (FATO, P01 §2); o scanner pode ligar o GND ao chassi em outro ponto (DESCONHECIDO). PODE haver um footprint não montado (0 Ω / RC) para uma ligação GND-chassi, se a medição mostrar que é necessária. DEDUÇÃO.

**R-SAFE-06** (DEVE) Fusíveis: fusível interno da AC-DC conforme a certificação dela; fusível de entrada da PCB conforme o R-PROT-05; etiqueta perto da entrada. A original tinha F4A/250 V, IEC 127-2/2 (FATO, MAN L1539-1541).

### 14.5 Manutenção

**R-SERV-01** (DEVE) LEDs de estado: barramento presente; um por trilho "na janela"; PG; FAULT (OVP/OC/OT travadas), com a causa da falha legível por LEDs distintos ou por um código curto de piscadas documentado na serigrafia.

**R-SERV-02** (DEVE) A AC-DC é um componente padrão de catálogo, substituível por uma unidade da mesma classe sem mudar a PCB; a tensão do barramento, a potência mínima e o conector ficam impressos na PCB.

**R-SERV-03** (DEVERIA) Passivos 0805 ou maiores; componentes de potência em encapsulamentos que possam ser retrabalhados com estação de ar quente; nenhum BGA; todos os componentes em produção ativa e em estoque no fornecimento da PCBWay ou na LCSC/Mouser no momento do pedido. DEDUÇÃO.

**R-SERV-04** (DEVE) Serigrafia: nomes dos trilhos em cada pino, pontos de ajuste, limiares de OVP, fatores dos divisores (R-MON-02), "SELV only", nome da placa e revisão.

**R-SERV-05** (DEVE) Uma falha travada é desfeita desligando a CA ou por um botão local; nenhum outro ajuste do usuário é necessário na manutenção normal (o manual diz que as saídas da SMPS vêm ajustadas de fábrica e normalmente não devem ser ajustadas, MAN L1529-1530).

### 14.6 Pontos de teste

**R-TP-01** (DEVE) Para cada trilho e para o barramento: um ponto de teste mais um ponto de GND ao lado, espaçados para medição com ponta e corpo da ponta de prova ou com mola de terra, colocados sobre o capacitor de saída, para o ripple conforme o R-RIP-01. FATO para o método (P08 §7.2); requisito DEDUÇÃO.

**R-TP-02** (DEVE) Pontos de teste para: enable de cada conversor, PG, RESET_HOLD, saídas dos comparadores de OVP, portão do crowbar, UVLO do barramento. DEDUÇÃO.

**R-TP-03** (DEVERIA) Um ponto de medição de corrente a 4 fios (shunt ou resistor de medição com pads Kelvin) em cada trilho, para que a corrente por trilho possa ser medida no scanner com multímetro ou osciloscópio. DEDUÇÃO (a corrente por trilho é o principal DADO EM ABERTO).

**R-TP-04** (DEVERIA) Um conector de teste de carga em cada trilho, para que a PCB possa ser validada com cargas resistivas fora do scanner (valores de resistor como em P14 §3.3 / CHK bloco 3). DEDUÇÃO.

## 15. DADOS EM ABERTO a medir antes do layout

| # | Dado | Como | Bloqueia | Origem da lacuna |
|---|---|---|---|---|
| OD-1 | Corrente por trilho, por destino (J18, LMx J10, cabo da interface): nos primeiros 2 s após ligar (placa em reset), em repouso, digitalizando com lâmpada e motores, e o pico na partida dos motores | Ponta de corrente tipo alicate ou shunt provisório em cada fio; osciloscópio em disparo único ao ligar (P07 §8 linha E) | Seções 3, 5; especificação da AC-DC; dimensionamento dos conversores | Questão aberta 8; P08 §8 linha 15; P09 §8 |
| OD-2 | Funções físicas dos pinos do chicote na ponta da fonte (CN2, CN3), no J18 e no J10 da LMx, e do cabo de 4 fios da interface; como os fios se dividem (C-10) | Continuidade com multímetro, sem energia; fotos dos dois lados | Seção 12 | C-8, C-9; COMP §3 |
| OD-3 | Tipo da placa de lâmpada/motor (LMEA ou LMFA) e se o 3,3 V passa por ela | Ler a marcação da placa; continuidade | Seções 2, 12 | C-5 |
| OD-4 | Envelope do compartimento da fonte: comprimento livre, largura, altura até a tampa, padrão de furos do console, lado de saída do chicote, distância até a área de rede da LMx, espaço para a AC-DC | Régua/paquímetro, fotos com escala | Seção 14.1 | C-11; P09 §8 |
| OD-5 | Fluxo de ar no compartimento da fonte e temperatura interna depois de 1 h digitalizando | Termopar perto da PPQ; teste com fumaça ou lenço de papel para o fluxo de ar | Seção 14.2 | C-12 |
| OD-6 | Tensão da rede na tomada do scanner (127 ou 220 V) e caminho da entrada até o CN1 | Multímetro; rastrear o cabo CA | R-MAINS, R-CON-06 | R-MAINS-01 |
| OD-7 | Se o GND da saída é ligado ao chassi dentro do scanner | Ohmímetro entre GND e chassi, fonte desconectada | R-SAFE-05 | R-SAFE-05 |
| OD-8 | Rampas dos trilhos e RESET na SUCF01 com a fonte ATX (a referência aceita): tempo de subida, ordem, sobressinal | Osciloscópio conforme L05 §5 passo 5 e CHK | R-RAMP, padrão do R-SEQ | P07 §8 linhas A, D, G |
| OD-9 | Identidade do gerador de reset (IC57?) e sua entrada, para saber onde o RESET_HOLD poderia ser injetado | Continuidade a partir do pino 110 da CPU (L05 §4) | Ligação do R-PG-03 (não o layout) | Questão aberta 3 |
| OD-10 | Presença de ATAC/MDA e caminho de alimentação do ventilador na nossa unidade | Visual, rastrear o chicote | Orçamento de pico do 12 V | Seção 2 |

## 16. Margens de projeto até os DADOS EM ABERTO chegarem

| Item | Margem a usar agora | Revisar quando |
|---|---|---|
| Correntes dos trilhos | Especificações originais completas em regime contínuo (10 / 10 / 2 / 0,3 A) mais os picos do R-I-01..04 | OD-1; então dimensionar para 1,5 x o máximo medido, nunca abaixo de 1,25 x o pico medido |
| Unidade AC-DC | ≥ 150 W contínuos depois da redução para 50 °C, saída única, sem carga mínima, hold-up ≥ 16 ms a 117 W | OD-1, OD-5 |
| Indutores | Corrente de saturação ≥ 1,3 x o ajuste do limite de corrente do conversor | OD-1 |
| Capacitores cerâmicos | Tensão nominal ≥ 2 x a tensão de trabalho (perda por polarização CC) | - |
| Eletrolíticos / polímero | Tensão ≥ 1,25 x a de trabalho (polímero) ou 1,5 x (eletrolítico úmido); especificados para 105 °C | - |
| Cobre | Camadas externas de 2 oz no 3,3 V, 5,3 V, GND e barramento; elevação de temperatura ≤ 20 °C no teto | OD-1 |
| Conectores | ≤ 5 A por contato no teto (R-CON-04) | OD-1, OD-2 |
| Capacitância de saída vista na partida | Valores do R-RAMP-05 | OD-8 |
| Térmica | 50 °C de ambiente, convecção natural | OD-5 |
| Pontos de ajuste | Centro das janelas da seção 4 | OD-8 (queda entre a PCB e o J18 medida sob carga) |

## 17. Resumo da verificação (a detalhar num plano de testes)

1. Com cargas resistivas fora do scanner: cada trilho de 0 A ao teto (sem carga mínima), ripple pelo método da Mean Well, rampas a 0 A e no teto, disparo da OVP com fonte externa em cada trilho, curto-circuito por trilho, interrupção da CA de 10 ms e 20 ms, rampa lenta de CA, bloqueio de reinício. DEDUÇÃO.
2. No scanner: pelo menos 30 partidas a frio (unidade desligada ≥ 10 min) com a nova fonte, osciloscópio no 5V_CAM, +3, +5 e RESET, comparando com as capturas da ATX e da PPQ (A-B-A). FATO para a fonte do método (P14 §8; P07 §8); aprovação = 30 de 30 partidas. DEDUÇÃO.
3. Trilhos nos pontos de teste da SUC dentro dos limites de MAN L2205-2211, e na placa de câmera (C46/C918 ≥ 5,1 V, MAN L1532-1534) e na placa de interface (MAN L2468-2470), em repouso e durante a digitalização.
4. Comportamento do FireWire com a nova fonte registrado à parte; não se espera que a fonte resolva sozinha o defeito Code 10 (P-README "FireWire and the PSU": nem provado nem refutado).
