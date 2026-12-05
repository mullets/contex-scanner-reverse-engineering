# 03 - Trilho de 5,3 V / 10 A: escolha do conversor e projeto completo

English version: [03-rail-5v3.en.md](03-rail-5v3.en.md)

## Resumo (pt-BR)

- Recomendação: controlador síncrono **ADI LTC3833** (TSSOP-20 com pad exposto, `LTC3833EFE#PBF`) com MOSFETs externos Infineon de 40 V, indutor Coilcraft XAL1010 de 3,3 µH e resistor shunt de 4 mΩ. O mesmo BOM serve para barramento de 24 V e de 12 V; só muda o divisor de UVLO no pino RUN.
- Por que ele: tem sensoriamento diferencial remoto de verdade (corrige até ±500 mV de queda no positivo e no terra), referência de ±0,67 % em temperatura (necessária para a janela de 5,2 a 5,3 V), soft-start por capacitor, RUN/PGOOD, OV interna em +7,5 % (≈5,64 V típico) e status PRODUCTION na ADI.
- Limitação importante: o LTC3833 só vai até **5,5 V** na saída e nos pinos SENSE. Por isso o ajuste fino fica assimétrico (≈5,00 a 5,44 V, nominal 5,25 V) e a queda até o conector precisa ficar abaixo de ~150 mV.
- Projeto: 354 kHz, ondulação de corrente de 3,5 A (24 V) e 2,5 A (12 V), limite de corrente mínimo ≈10,9 A, soft-start de 13 ms (22 nF), ripple calculado de 7 a 17 mVpp (meta 50 mVpp), eficiência estimada de 93 a 95 % a 10 A (≈3 W de perdas espalhadas por 4 peças) e ≈96 % a 5 A.
- Alternativas descartadas: LM61495 (soft-start fixo de 2,2 ms, OV de 110 a 114 %), TPSM63610 (só 8 A), LTM4641 (ótimo em proteção, mas BGA, ≈US$ 112 na LCSC e 88 % de eficiência), ISL8215M (obsoleto), SiC437 (28 V máx., pouca margem em 24 V), MPS MPM3519 (pré-lançamento).
- Pendências: confirmar no osciloscópio a compensação (valores calculados com ganho de corrente lido de gráfico), validar a margem de OV e decidir se o OVP independente (TLV6700, opcional) desliga o conversor ou só sinaliza.

## Como ler este arquivo

- **VERIFICADO**: lido na página ou no datasheet indicado ao lado (os datasheets foram lidos por extração de PDF para texto; são dados nomes de seção em vez de números de página, porque a extração perdeu os números de página).
- **NÃO VERIFICADO**: não lido numa fonte aberta (memória, só trecho de busca, ou prática geral). Tratar como hipótese.
- **DEDUÇÃO**: minha aritmética ou meu julgamento de engenharia, construídos sobre entradas VERIFICADAS. Todos os cálculos são mostrados.
- Preços e estoque de distribuidores são os observados em 5 dez. 2026 (catálogo JLCPCB/LCSC pela busca de componentes deles). Mudam todo dia.
- O contexto interno vem de `research/psu/README.md` e `research/psu/08-load-requirements-and-ripple-measurement.md` neste repositório.

## 1. Requisitos e metas derivadas

| Requisito | Valor usado neste projeto | Situação / origem |
|---|---|---|
| Saída | 5,3 V, tolerância +0/-0,1 V na placa | Valor do manual de serviço, registrado em `research/psu/README.md` (VERIFICADO no repositório) |
| Ponto de ajuste escolhido | **5,25 V** (centro da janela de 5,2-5,3 V) | DEDUÇÃO |
| Ajuste fino | cerca de ±5 % desejado; alcançável 5,00-5,44 V (ver 4.8) | DEDUÇÃO (limitado pelo máximo de 5,5 V do LTC3833) |
| Carga | teto de 10 A, 3-6 A esperados | Brief da tarefa |
| Entrada | barramento de 24 V ou 12 V vindo de AC-DC certificada; faixa de projeto de 21,6-26,4 V e 10,8-13,2 V (±10 %) | DEDUÇÃO (os ±10 % são margem minha) |
| Partida | monotônica, 5-20 ms; as FPGAs precisam de subida monotônica em até 100 ms | `research/psu/08-...md` (VERIFICADO no repositório) |
| OVP | abaixo de cerca de 5,75 V. A OVP da fonte original era de 5,75-6,75 V, com travamento | `research/psu/README.md` (VERIFICADO no repositório) |
| Ripple | ≤ 50 mVpp, largura de banda de 20 MHz | Brief da tarefa; método de medição no relatório 08 |
| Faixa de alimentação do 386EX | 4,5-5,5 V | `research/psu/08-...md` (VERIFICADO no repositório) |

## 2. Comparação de candidatos

### 2.1 Tabela

| Componente | Tipo | Faixa de VIN | IOUT | Encapsulamento / montagem | Componentes externos (aprox.) | EN / PG / SS / OVP | Sensoriamento remoto | Nota térmica | Preço e estoque (LCSC/JLCPCB, qtd. 1) | Ciclo de vida | Veredito |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **ADI LTC3833** [S1, S2] | Controlador, N-FETs externos | 4,5-38 V (VERIFICADO S1) | definida pelos FETs | TSSOP-20 com pad exposto (FE) ou QFN-20 de 3x4 mm (VERIFICADO S1). Terminais do FE visíveis; o EP exige refusão | ~30 | Limiar do RUN 1,2 V; PGOOD ±7,5 %; capacitor de SS com 1 µA; OV em +7,5 % liga o BG (VERIFICADO S1) | **Diferencial, correção de ±500 mV** (VERIFICADO S1) | Perdas divididas entre 2 FETs, indutor, shunt | `LTC3833EFE#PBF` US$ 5,14, estoque próprio da LCSC 0, 2.145 de outros fornecedores com 51-53 dias úteis; `LTC3833IFE#PBF` US$ 13,18, 10 em estoque [D1] (VERIFICADO) | PRODUCTION, todos os 8 códigos de pedido; PCN de revisão de die em jan. 2026 [S2] (VERIFICADO) | **Recomendado** |
| TI LM61495 [S5] | Monolítico de 10 A | 3-36 V, 42 V transiente (VERIFICADO S5) | 10 A | VQFN-HR de 4,5x3,5 mm (RPH), refusão, passo fino; raio X recomendável (DEDUÇÃO) | ~8 | EN; RESET (PG) 92-96,5 %; **soft-start fixo, tSS 1,7-2,7 ms**; OV via RESET em 110-114 % do FB interrompe o chaveamento (VERIFICADO S5) | Não | RθJA da EVM 21,6 °C/W (VERIFICADO S5); toda a perda num encapsulamento de 16 mm² | `LM61495RPHR` US$ 5,40, 127 em estoque [D2] (VERIFICADO) | ACTIVE [S5] (VERIFICADO) | Rejeitado: SS abaixo de 5 ms, OV até 5,99 V com 5,25 V, sem sensoriamento |
| TI LM25145 [S6] | Controlador, FETs externos, modo tensão | 6-42 V (VERIFICADO S6) | definida pelos FETs | VQFN-20 de 3,5x4,5 mm, flancos molháveis (VERIFICADO S6) | ~32 | EN; PGOOD 92 % / 108 %; SS de 10 µA ajustável; referência de 0,8 V ±1 %; nenhum desligamento por OV de saída encontrado no texto lido (VERIFICADO S6) | Não (só simples, pelo divisor) | Igual ao LTC3833 | `LM25145RGYR` US$ 4,68, 100 em estoque [D3] (VERIFICADO) | ACTIVE [S6] (VERIFICADO) | Segundo lugar: exige compensação Tipo III, referência de ±1 % |
| ADI LTM4641 [S3, S4] | µModule de 10 A, com drivers de crowbar/OV | 4-38 V (partida em 4,5 V) (VERIFICADO S3/S4) | 10 A CC, 12 A de pico | BGA-144 de 15x15x5 mm, **exige raio X** (DEDUÇÃO) | ~15 | RUN, PGOOD, SS/track, OV programável com travamento (padrão 11 % acima do nominal), driver de MOSFET de crowbar (VERIFICADO S3) | **Diferencial** (VERIFICADO S4) | 88 % em 5 V/10 A a partir de 24 V, ou seja, ~6,8 W no módulo; redução de potência em ar parado com 24 V→6 V começa perto de 50-60 °C (VERIFICADO S3 tabela de eficiência; redução DEDUÇÃO a partir da curva extraída) | `LTM4641IY#PBF` US$ 112,50, 10 em estoque; `LTM4641EY#PBF` US$ 47,89, 0 em estoque [D4]; tabela da ADI para 1k a partir de US$ 38,65 [S4] (VERIFICADO) | Não informado na página lida; a placa de demonstração original está marcada como obsoleta [S4] (NÃO VERIFICADO para o componente) | Rejeitado: custo, BGA, calor |
| Vishay SiC437 [S9] | Monolítico de 12 A | 3-28 V (VERIFICADO S9) | 12 A | PowerPAK MLP44-24L de 4x4 mm, refusão (VERIFICADO S9 / D5) | ~12 | Indicação de estado (PG), SS ajustável, tracking conforme os atributos do anúncio D5 (VERIFICADO conforme anunciado); EN não conferido, datasheet não aberto | Não | 12 A em 16 mm² | `SIC437AED-T1-GE3` US$ 1,87, 4.739 em estoque [D5] (VERIFICADO) | Listado no site da Vishay [S9]; campo de situação não mostrado (NÃO VERIFICADO) | Rejeitado para 24 V (só 4 V de margem até 28 V); aceitável numa montagem só com 12 V |
| TI TPSM63610 [S7] | Módulo | 3-36 V (VERIFICADO S7) | **8 A** (10 A de pico) | B3QFN de 7,5x6,5 mm | ~6 | EN de precisão, PGOOD (VERIFICADO S7) | Não | θJA da EVM 18,2 °C/W (VERIFICADO S7) | não conferido | ACTIVE (VERIFICADO S7) | Rejeitado: 8 A < teto de 10 A (cobriria a carga real de 3-6 A) |
| Renesas ISL8215M [S8] | Módulo de 15 A | 7-42 V (VERIFICADO S8) | 15 A | HDA de 19x13x5,3 mm | poucos | EN, PG, SS programável, OV (VERIFICADO S8) | Não | n/d | não conferido | **Obsoleto, não recomendado para novos projetos** (VERIFICADO S8) | Rejeitado |
| MPS MPM3519 [S10] | Módulo de 10 A | 3,3-36 V (VERIFICADO S10) | 10 A (12 A de pico) | ECLGA-29 de 7x7 mm, raio X (DEDUÇÃO) | poucos | não lido | não lido | n/d | não conferido | **PRE-RELEASE** (VERIFICADO S10) | Rejeitado: não lançado |
| TI LM25148 [S11] | Controlador | 3,5-42 V (VERIFICADO S11) | definida pelos FETs | VQFN-24 | ~28 | Rampa interna de soft-start de 3 ms (VERIFICADO S11) | Não | - | não conferido | ACTIVE (VERIFICADO S11) | Rejeitado: soft-start abaixo de 5 ms |

Mouser/Digi-Key: uma busca na web mostrou a Digi-Key anunciando o `LTC3833EFE#PBF` com 643 em estoque a cerca de US$ 9 (qtd. 1) e a Mouser com 72 em estoque (NÃO VERIFICADO: só trechos de busca, páginas não abertas). A PCBWay pode comprar desses distribuidores, segundo o brief da tarefa; o preço da biblioteca de componentes da PCBWay não foi conferido (NÃO VERIFICADO).

### 2.2 Barramento de 24 V contra 12 V, para os candidatos

- Todos os candidatos, exceto o SiC437, aceitam os dois barramentos com margem (DEDUÇÃO a partir das faixas de VIN acima).
- Em 24 V, a chave de cima tem perdas de transição maiores; o datasheet do LTC3833 observa que, acima de 20 V, um FET de cima com RDS(on) maior e capacitância Miller menor pode ser mais eficiente (VERIFICADO S1, "Power MOSFET Selection"). É por isso que o projeto usa um FET de cima pequeno e um FET de baixo grande.
- Em 12 V, a corrente de entrada dobra (cerca de 4,7 A CC em plena carga contra 2,35 A em 24 V, DEDUÇÃO a partir de 53 W / 0,94 / VIN), e a corrente RMS no capacitor de entrada fica perto do máximo (VIN próximo de 2 x VOUT, ver 4.7).

## 3. Recomendação

**Controlador ADI LTC3833, encapsulamento TSSOP-20 FE, com N-MOSFETs externos de 40 V.**

Motivos (todos em relação aos requisitos da seção 1):
1. **Precisão para uma janela de 100 mV.** A realimentação diferencial regulada é de 0,5985-0,6015 V a 25 °C e de 0,594-0,606 V considerando linha, carga, modo comum e 0-85 °C (VERIFICADO S1, Electrical Characteristics). Depois de um ajuste a 25 °C, a pior deriva é de cerca de ±1 % (ver 4.8). As referências de ±1 % da TI precisariam do mesmo ajuste, mas partem de uma faixa mais larga.
2. **Sensoriamento remoto de verdade** da saída e do retorno (VERIFICADO S1, "Output Voltage Programming and Differential Output Sensing"). Com 10 A no caminho de retorno, a queda no terra importa tanto quanto a queda no positivo.
3. **Pinos de controle exigidos**: RUN com limiar de precisão de 1,2 V, PGOOD (baixo durante o soft-start, o UVLO e com RUN baixo), soft-start por capacitor (VERIFICADO S1).
4. **OV embutida em +7,5 %** do ponto de ajuste: FET de cima desligado, FET de baixo ligado até a OV acabar (VERIFICADO S1, "Fault Conditions"). Com 5,25 V, isso dá 5,64 V típico.
5. **Funcionamento frio**: as perdas se dividem entre quatro componentes; o EXTVCC pode ser alimentado pela saída de 5,25 V, que o datasheet lista como a ligação de maior eficiência (VERIFICADO S1, "INTVCC Regulator and EXTVCC Power").
6. **Montagem**: os terminais do TSSOP podem ser inspecionados sem raio X; só o pad exposto (SGND) fica escondido (DEDUÇÃO). Situação PRODUCTION (VERIFICADO S2).

**Limitações conhecidas (devem ser respeitadas):**
- Faixa de saída de 0,6-5,5 V; o datasheet afirma que "the maximum differential output voltage is 5.5V" (VERIFICADO S1). A faixa de modo comum do SENSE+/SENSE- é de -0,5 a 5,5 V (VERIFICADO S1). Como o shunt fica na saída, a saída **local** (ponto de ajuste + correção da queda até o conector) deve ficar ≤ 5,5 V. Com 5,25 V ajustados, a folga para a correção do sensoriamento remoto é ≈ 0,2 V; manter a queda na placa ≤ 150 mV (DEDUÇÃO).
- A tolerância do limiar de OV é de 5-10 % (VERIFICADO S1, tabela do limiar superior do PGOOD), então a OV pode ficar em qualquer ponto de 5,51 a 5,78 V com ponto de ajuste de 5,25 V (DEDUÇÃO). Os 5,64 V típicos atendem a "abaixo de cerca de 5,75 V"; o pior caso fica 30 mV acima.
- O comparador de OV usa o mesmo divisor de realimentação. Se a linha de sensoriamento remoto abrir, perdem-se a regulação e a OV, a menos que resistores de reserva sejam montados (seção 4.11).
- Máximo absoluto nos pinos VOUT/SENSE de 6 V, EXTVCC 6 V, VIN 40 V (VERIFICADO S1).

Segundo lugar: TI LM25145 (sem o teto de 5,5 V, soft-start de 10 µA, mas compensação Tipo III em modo tensão, referência de ±1 %, sem sensoriamento remoto do terra).

## 4. Cálculos de projeto (LTC3833)

As equações são do Applications Information do datasheet do LTC3833 [S1], salvo indicação. A aritmética é minha (DEDUÇÃO).

### 4.1 Pontos de operação

| Barramento | VIN mín. / nom. / máx. | Ciclo de trabalho D = VOUT/VIN (5,3 V usados para o pior caso) |
|---|---|---|
| 24 V | 21,6 / 24 / 26,4 V | 0,245 / 0,221 / 0,201 |
| 12 V | 10,8 / 12 / 13,2 V | 0,491 / 0,442 / 0,402 |

### 4.2 Frequência de chaveamento

RT [kΩ] = 41550 / f [kHz] - 2,2 (VERIFICADO S1). Meta de 350 kHz para manter baixa a perda de transição em 24 V:
41550 / 350 - 2,2 = 116,5 kΩ → **RT = 115 kΩ** (o mesmo valor que o exemplo de projeto do datasheet escolhe).
Real: f = 41550 / (115 + 2,2) = **354,5 kHz** (±10 % sem ajuste, VERIFICADO S1).

Verificação do tempo ligado mínimo (pior caso 26,4 V): tON = D/f = 0,201 / 354,5 kHz = **566 ns** ≫ mínimo de 20 ns (limite VERIFICADO S1). Tempo desligado mínimo em 10,8 V: (1 - 0,491)/354,5 kHz = 1,44 µs ≫ 90 ns (limite VERIFICADO S1). Dropout ideal: VIN(min) ≈ 5,3 / (1 - 90 ns x 354,5 kHz) = 5,3 / 0,968 = 5,47 V (DEDUÇÃO, ignora quedas IR).

### 4.3 Indutor

L = VOUT / (f · ΔIL(max)) · (1 - VOUT/VIN(max)), com ΔIL = 0,4 · IOUT(max) como ponto de partida (VERIFICADO S1).
Para 24 V: L = 5,3 / (354,5k x 4 A) x (1 - 5,3/26,4) = 3,738 µH x 0,799 = 2,99 µH → **L = 3,3 µH**.

Ondulação resultante ΔIL = VOUT/(f·L) · (1 - D), com VOUT/(f·L) = 5,3/(354,5k x 3,3 µ) = 4,531 A:

| VIN | 10,8 | 12 | 13,2 | 21,6 | 24 | 26,4 V |
|---|---|---|---|---|---|---|
| ΔIL (A p-p) | 2,31 | 2,53 | 2,71 | 3,42 | 3,53 | 3,62 |

Um indutor serve para os dois barramentos (35 % de 10 A em 24 V, 25 % em 12 V).

Corrente de pico no limite de corrente mais alto (seção 4.4): vale de 15,25 A + 3,62 A = **18,9 A**. Exigido: Isat > 19 A, Irms > 10 A, DCR baixa.

Escolhido: **Coilcraft XAL1010-332MED**: 3,3 µH ±20 %, Isat 27,4 A, Irated 18,2 A, DCR 4,1 mΩ (VERIFICADO D6, anúncio na LCSC). O XAL1010-332MEB/MEC mostra DCR de 3,7 mΩ com as mesmas especificações, mas estoque zero na LCSC (VERIFICADO D6). Alternativa: Vishay **IHLP5050FDER3R3M01**, 3,3 µH, Isat 35 A, 18 A, DCR 6,8 mΩ (VERIFICADO D7), cerca de 0,3 W a mais de perda no cobre a 10 A (DEDUÇÃO).

### 4.4 Medição de corrente e limite de corrente

Medição por shunt no lado de saída do indutor (limite mais preciso que pela DCR, VERIFICADO S1). O VRNG ligado ao INTVCC dá VSENSE(MAX) = 50 mV típico (VERIFICADO S1, descrição do pino VRNG). A linha da tabela elétrica ao lado das linhas VRNG = 2 V e 0 V dá 39 / 50 / 61 mV mín./típ./máx.; o rótulo de condição dela se perdeu na extração, e considero que seja a linha VRNG = INTVCC (DEDUÇÃO).

RSENSE = VSENSE(MAX) / (IOUT(MAX) - ΔIL/2) (VERIFICADO S1). Usando o **mínimo** de 39 mV e o pior caso em 12 V: 39 mV / (10 A - 1,15 A) = 4,4 mΩ → **RSENSE = 4 mΩ, 1 %, 2512**.

Limite de saída em modo vale = VSENSE/RSENSE + ΔIL/2 (DEDUÇÃO a partir da descrição da corrente de vale no datasheet):

| Caso | Limite de vale | + ΔIL/2 | Limite de corrente de saída |
|---|---|---|---|
| Mín., 10,8 V | 39/4 = 9,75 A | 1,15 A | **10,9 A** (> 10 A, margem de ≈9 %) |
| Mín., 24 V | 9,75 A | 1,77 A | 11,5 A |
| Típ., 24 V | 12,5 A | 1,77 A | 14,3 A |
| Máx., 26,4 V | 61/4 = 15,25 A | 1,81 A | 17,1 A (pico 18,9 A) |

Ondulação na medição ΔVSENSE = ΔIL x 4 mΩ = 14,1 mV (24 V), 10,1 mV (12 V), 9,2 mV (10,8 V). O datasheet recomenda ≥ 10 mV (VERIFICADO S1); 10,8 V fica levemente abaixo, aceitável (DEDUÇÃO).
Dissipação no shunt: (10² + 3,62²/12) x 4 mΩ = **0,40 W** → componente de 2 W.
Filtro de medição: 2 x 10 Ω + 1000 pF perto dos pinos, os valores típicos do datasheet (VERIFICADO S1).
O foldback reduz o limite para cerca de um quarto quando a saída colapsa; ele fica desabilitado durante o soft-start (VERIFICADO S1).

### 4.5 MOSFETs e orçamento de perdas

O acionamento de portão é o INTVCC ≈ 5,3 V, então FETs de nível lógico; a maioria dos FETs de nível lógico para em 30 V de BVDSS (VERIFICADO S1). Para barramento de 24 V uso componentes de 40 V (DEDUÇÃO: 26,4 V mais oscilação deixam pouca margem num componente de 30 V).

| Posição | Componente | Dados (anúncio na LCSC, VERIFICADO D8/D9) | Por quê |
|---|---|---|---|
| Cima (MT) | **Infineon BSC093N04LSG** | 40 V, 9,3 mΩ @10 V, Qg 24 nC @10 V, Crss 16 pF, TDSON-8 5x6 | Qg/Crss baixos para chavear em 24 V; o exemplo de 5,5 V/2 MHz do datasheet usa o BSC093N04LS (VERIFICADO S1) |
| Baixo (MB) | **Infineon BSC027N04LSG** | 40 V, 2,7 mΩ @10 V, Qg 85 nC @10 V, TDSON-8 5x6 | Conduz 78 % do tempo em 24 V |

O RDS(on) com portão em 4,5 V e quente não foi tirado dos datasheets dos FETs (não abertos); suponho 15 mΩ (cima) e 4,5 mΩ (baixo) com TJ ≈ 100 °C (NÃO VERIFICADO, conferir os datasheets da Infineon com link a partir de D8/D9).

Estimativa de perdas a 10 A, 5,3 V (DEDUÇÃO; tempo de transição total de 15 ns suposto, NÃO VERIFICADO):

| Perda | Barramento de 24 V | Barramento de 12 V |
|---|---|---|
| Condução do de cima D·I²·R | 0,221 x 100 x 0,015 = 0,33 W | 0,442 x 100 x 0,015 = 0,66 W |
| Transição do de cima ½·VIN·I·t·f | 0,5 x 24 x 10 x 15 n x 354,5 k = 0,64 W | 0,32 W |
| Condução do de baixo (1-D)·I²·R | 0,779 x 100 x 0,0045 = 0,35 W | 0,25 W |
| Diodo de corpo do de baixo (2 x 20 ns de tempo morto, 0,8 V) | 0,11 W | 0,11 W |
| DCR do indutor (4,1 mΩ x 1,3 quente) + núcleo (0,2 W suposto) | 0,54 + 0,2 = 0,74 W | 0,74 W |
| Shunt | 0,40 W | 0,40 W |
| Acionamento de portão a partir do EXTVCC: (≈12 + 42 nC) x 354,5 k x 5,3 V | 0,10 W | 0,10 W |
| Cobre, conectores (≈3 mΩ) | 0,30 W | 0,30 W |
| **Total** | **≈3,0 W → η ≈ 94,6 %** | **≈2,9 W → η ≈ 94,7 %** |

A 5 A (24 V), o mesmo método dá ≈1,1 W, η ≈ 96 %. A maior dissipação individual é a do FET de cima, ≈1 W; com θJA ≈ 40 °C/W (o valor que o exemplo do datasheet supõe para FETs 5x6, VERIFICADO S1), isso dá ≈40 °C de elevação. Funciona sem ar forçado nos 3-6 A esperados (DEDUÇÃO). A carga de portão em 5 V é tomada como metade do valor em 10 V (DEDUÇÃO).

Numa montagem **só com 12 V**, o FET de cima pode ser um segundo BSC027N04LSG: a condução passa a dominar e cai para ≈0,15 W (DEDUÇÃO).

### 4.6 Capacitores de saída e ripple

ΔVOUT ≤ ΔIL · (ESR + 1/(8·f·COUT)) (VERIFICADO S1).

Banco: **4 x Murata GRM32ER71A476KE15L** (47 µF, 10 V, X7R, 1210, VERIFICADO D10) + **1 x polímero de alumínio de 330 µF / 10 V, ESR 16 mΩ, 3,1 A** (VERIFICADO D11) + footprint para um segundo polímero (DNP). Capacitância cerâmica efetiva em 5,25 V suposta como 50 % do nominal = 94 µF (NÃO VERIFICADO: nenhuma curva de polarização CC foi aberta).

Pior caso 26,4 V, ΔIL = 3,62 A:
- Só cerâmicos: 3,62 x (0,001 + 1/(8 x 354,5k x 94 µ)) = 3,62 x (0,001 + 0,00375) = **17,2 mV p-p**.
- Com o polímero (424 µF no total): 3,62 x (0,001 + 0,00083) = **6,6 mV p-p**.
Os dois ficam bem abaixo de 50 mVpp; a folga restante cobre picos de chaveamento e captação pela ponta de prova (DEDUÇÃO). Medir como no relatório 08 (20 MHz, terra curto, 0,1 µF + 47 µF no ponto de medição).

Degrau de carga (5 A, cruzamento em 25 kHz, de 4.13): ΔV ≈ ΔI / (2π·fc·COUT) = 5 / (2π x 25k x 424 µ) = **75 mV** (DEDUÇÃO). Isso é 1,4 %, dentro da janela de ±7,5 % do PGOOD. As placas a jusante acrescentam seu próprio desacoplamento, o que reduz ainda mais.

### 4.7 Capacitores de entrada

IRMS ≈ IOUT · (VOUT/VIN) · √(VIN/VOUT - 1), máximo de IOUT/2 em VIN = 2·VOUT (VERIFICADO S1).
- 24 V: 10 x 0,221 x √(3,528) = **4,15 A**; 12 V: **4,97 A**; 10,8 V: 5,0 A.

Banco: **4 x Murata GRM32ER71H106KA12L** (10 µF, 50 V, X7R, 1210, VERIFICADO D12) colocados na malha dreno do FET de cima / fonte do FET de baixo, mais **1 x Panasonic EEHZA1H101P** (100 µF, polímero híbrido de 50 V, 28 mΩ, VERIFICADO D13) para amortecer o barramento. O anúncio da LCSC dá a especificação de ripple dele como 300 mA em 100 Hz, o que parece um valor de baixa frequência; conferir no datasheet da Panasonic a especificação em 100 kHz (NÃO VERIFICADO). Os cerâmicos levam a maior parte da corrente RMS (DEDUÇÃO: cerca de 1,0-1,3 A cada).

Ripple de entrada com capacitância cerâmica efetiva de ≈16 µF em 24 V (40 % suposto, NÃO VERIFICADO): ΔVIN ≈ I·D·(1-D)/(f·C) = 10 x 0,221 x 0,779 / (354,5k x 16 µ) = **0,30 V p-p** (DEDUÇÃO). Em 12 V (≈28 µF efetivos): 0,25 V p-p.

### 4.8 Divisor de realimentação, ajuste fino e orçamento de precisão

VOUT = 0,6 V · (1 + RFB2/RFB1), divisor colocado perto do VOSNS+/VOSNS- (VERIFICADO S1).
- RFB2 (cima) = **80,6 kΩ 0,1 %** (Yageo RT0603BRD0780K6L, VERIFICADO D14).
- RFB1 (baixo) = **10,0 kΩ 0,1 %** (Yageo RT0603BRD0710KL, VERIFICADO D15) **em série com um trimpot de 1 kΩ** ligado como reostato (Bourns 3314J-1-102E, cermet SMD de 1 kΩ, VERIFICADO como trecho de anúncio da Digi-Key/Mouser [D16]; página não aberta).

| Trimpot | RFB1 total | VOUT |
|---|---|---|
| 0 Ω | 10,0 k | 0,6 x (1 + 8,06) = **5,436 V** |
| 400 Ω (nominal) | 10,4 k | 0,6 x (1 + 7,75) = **5,250 V** |
| 1,0 kΩ | 11,0 k | 0,6 x (1 + 7,327) = **4,996 V** |
| 1,2 kΩ (potenciômetro +20 %) | 11,2 k | 4,918 V |

Faixa de ajuste ≈ **-4,8 % / +3,5 %** em torno de 5,25 V. A ponta de cima é limitada de propósito pelos 10,0 kΩ fixos, para que o ajuste não alcance o teto de 5,5 V nem o limiar de OV. O trimpot fica no ramo **de baixo**, para que um cursor aberto falhe para baixo (DEDUÇÃO: cursor ligado a uma das pontas; se ele se soltar, o 1 kΩ inteiro fica no circuito e VOUT vai para 5,0 V).

Corrente no divisor 5,25 / 91 kΩ = 58 µA ≫ polarização do VOSNS+ (±25 nA máx., VERIFICADO S1): erro de 25 nA x 9,2 kΩ = 0,2 mV (0,04 %, DEDUÇÃO). O VOSNS- fornece 35 µA (VERIFICADO S1); essa corrente passa pelo retorno do sensoriamento, não pelo divisor.

Precisão depois do ajuste a 25 °C (DEDUÇÃO):
- Deriva da referência em 0-85 °C: de 0,6 para 0,594-0,606 → ±1 % no pior caso (o destaque de ±0,67 % é só para temperatura, VERIFICADO S2). A linha de 0-85 °C inclui linha, carga e ±500 mV de modo comum, então esse é um limite pessimista.
- Resistores de 0,1 %/25 ppm: < 0,1 %. Coeficiente de temperatura do trimpot (100 ppm/°C conforme o trecho D16) sobre 400 Ω de 10,4 kΩ: < 0,02 %.
- Resultado: 5,25 V ±53 mV no pior caso = 5,197-5,303 V. Na prática a janela é mantida (a deriva típica é bem menor), mas não há margem para um gabinete quente. **Ajustar para 5,26-5,27 V no conector depois do aquecimento.**

Capacitor de feed-forward opcional CFF sobre o RFB2 (DNP): o exemplo de 5,5 V do datasheet usa 22 pF com 165 kΩ (zero ≈ 44 kHz); o equivalente para 80,6 kΩ é ≈47 pF (DEDUÇÃO). Montar só se o teste de degrau de carga pedir mais fase.

### 4.9 Soft-start, enable/UVLO, PGOOD e sequenciamento

- **Soft-start**: tSS = 0,6 V · CSS / 1 µA (VERIFICADO S1). CSS = **22 nF** → 0,6 x 22 n / 1 µ = **13,2 ms** (janela de 5-20 ms). O 1 µA não tem mín./máx. na tabela lida; com ±20 %, a rampa fica em 11-16,5 ms (DEDUÇÃO). A rampa controla a tensão de saída, não o limite de corrente, e o foldback fica desligado durante a rampa (VERIFICADO S1), então a subida segue o capacitor; a monotonicidade ainda precisa ser confirmada no osciloscópio com a carga real.
- **MODE/PLLIN**: ligar ao SGND (pulse-skipping em carga leve); opção de 0 Ω para o INTVCC para modo contínuo forçado (VERIFICADO S1 para os dois comportamentos). O pulse-skipping evita absorver corrente de uma saída pré-polarizada na partida (DEDUÇÃO; não dito no texto lido).
- **RUN / UVLO**: limiar de ligação do RUN de 1,1-1,3 V na subida, histerese de 70 mV; abaixo de 0,75 V, desligamento total (≈15 µA); pull-up interno de 1,3 µA; máximo absoluto do RUN 6 V (VERIFICADO S1). Divisor a partir do VIN:
  - Barramento de 24 V: 140 kΩ / 10 kΩ → 1,2 x (1 + 14) = **18,0 V** para ligar; RUN em 26,4 V = 1,76 V (seguro).
  - Barramento de 12 V: 64,9 kΩ / 10 kΩ → 1,2 x (1 + 6,49) = **8,99 V** para ligar; RUN em 13,2 V = 1,76 V.
  - 1,3 µA x 9,3 kΩ ≈ 12 mV de deslocamento: desprezível (DEDUÇÃO).
- **Enable externo**: um dreno aberto vindo do sequenciador (ou um 2N7002 na placa, com o portão vindo de um pino `EN` do conector) puxa o RUN para o terra = DESLIGADO. Solto ou não acionado = LIGADO, assim que o barramento passa do ponto de UVLO. Uma posição de pull-down DNP no portão do 2N7002 permite padrão LIGADO; montar um pull-up no lugar dá padrão DESLIGADO (DEDUÇÃO).
- **PGOOD**: dreno aberto, pull-up de até 6 V; baixo fora de ±7,5 % do ponto de ajuste, durante o soft-start, o UVLO e com RUN baixo; atraso de 10 µs para subir, 20 µs para descer (VERIFICADO S1). Pull-up de **100 kΩ para a saída local de 5,25 V**. Janela em 5,25 V: 4,86-5,64 V típico (DEDUÇÃO). Se a placa do 386EX precisar de um atraso de reset maior, o supervisor dela ou um RC do lado do sequenciador tem de fornecê-lo (DEDUÇÃO).

### 4.10 Proteção de sobretensão

1. **Primária (embutida)**: OV em +7,5 % (5-10 %) do ponto regulado; TG desligado, BG ligado até a OV acabar; limite de corrente inativo durante a OV (VERIFICADO S1). Em 5,25 V: 5,64 V típico, 5,51-5,78 V no pior caso (DEDUÇÃO). Com o FET de cima em curto, o BG ligando faz crowbar no barramento de entrada, então a placa precisa de um fusível de entrada dimensionado para essa falha (DEDUÇÃO; componente do fusível não escolhido aqui, NÃO VERIFICADO).
2. **Monitor independente opcional (bloco DNP)**: comparador de janela TI **TLV6700DDCR**, referência interna de 400 mV, alimentação de 1,8-18 V, saídas em dreno aberto, ACTIVE (VERIFICADO S12 / D17). Alimentação a partir dos 5,25 V locais; divisor no VOUT local (não pelas linhas de sensoriamento): Rtop **131 kΩ**, Rbot **10 kΩ** → 0,4 x (1 + 13,1) = **5,64 V** (DEDUÇÃO; precisão do limiar e pinagem não lidas, confirmar no datasheet do TLV6700). A saída vai para um pino `OV_FLAG` do conector. Um 0 Ω DNP também pode ligá-la ao RUN. Compromisso: puxar o RUN para baixo desliga o BG, o que anula o crowbar do próprio controlador se o FET de cima estiver em curto. Puxar o RUN para baixo protege, sim, contra a perda do caminho de realimentação. Padrão recomendado: só sinalizar.

### 4.11 Sensoriamento remoto (Kelvin)

- O divisor fica no CI; a ponta de cima dele se liga a uma trilha +SENSE e o VOSNS- a uma trilha -SENSE, roteadas como par e ligadas em Kelvin nos pinos do conector de saída (VERIFICADO S1, lista de verificação de layout). Faixa de correção de ±500 mV (VERIFICADO S1), mas limitada aqui a ≈0,2 V pelo teto de modo comum de 5,5 V do SENSE (seção 3).
- Se o chicote tiver fios sobrando, o par de sensoriamento pode sair da placa até a placa da CPU; então montar **resistores de reserva** de 10 Ω do +SENSE para o VOUT local e de 10 Ω do -SENSE para o terra local, para que um fio de sensoriamento aberto volte à regulação local em vez de disparar a tensão (DEDUÇÃO; prática comum, não está no texto do datasheet lido). Os 35 µA do VOSNS- em 10 Ω acrescentam 0,35 mV de erro (DEDUÇÃO).
- O pino VOUT (cálculo do tempo ligado) vai para a saída **local** (VERIFICADO S1).

### 4.12 INTVCC, EXTVCC, bootstrap, filtro do VIN

- LDO do INTVCC de 5,3 V, 50 mA RMS máx., cerâmico ≥ 4,7 µF (VERIFICADO S1) → **4,7 µF 10 V X7R 0805** em INTVCC/PGND.
- EXTVCC ligado ao **VOUT local** (opção 2 do datasheet: maior eficiência quando VOUT > 4,6 V). Comutação em 4,6 V na subida / 4,4 V na descida; EXTVCC ≤ 6 V e < VIN (VERIFICADO S1). Corrente de acionamento de portão ≈ 54 nC x 354,5 kHz = 19 mA < 50 mA (DEDUÇÃO). Sem o EXTVCC, o LDO dissiparia ≈ 19 mA x 24 V = 0,46 W no CI (DEDUÇÃO).
- Bootstrap: CB **0,1 µF** X7R (0,1-0,47 µF, ≤ 10 % do CVCC), DB Schottky a partir do INTVCC, 5-10 Ω em série com o pino BOOST contra oscilação no SW (VERIFICADO S1). Escolhidos: **SDM10K45-7-F** (45 V, 100 mA; o exemplo de 5,5 V usa o SDM10K45, VERIFICADO S1/D18) e **5,1 Ω**.
- Pino VIN: filtro RC referenciado ao SGND (VERIFICADO S1): **2,2 Ω + 1 µF 50 V** (o exemplo de 5,5 V usa 2,2 Ω; 1 µF em vez de 0,1 µF é escolha minha, DEDUÇÃO).
- Dissipação do CI com EXTVCC: ≈ 19 mA x 5,3 V + 2 mA x 24 V ≈ 0,15 W → +6 °C com θJA de 38 °C/W (encapsulamento FE, VERIFICADO S1) (DEDUÇÃO).

### 4.13 Compensação da malha (rede do ITH)

O datasheet dá um procedimento de sintonia (OPTI-LOOP: RITH-CITH1 define o par polo-zero dominante, CITH2 filtra ruído; sintonizar com um degrau de carga de 20-100 % observando o ITH), não equações fechadas (VERIFICADO S1). O LTpowerCAD da ADI é a ferramenta do fabricante para a verificação final (ele é citado numa nota de aplicação da ADI listada na página do produto, VERIFICADO S2 listagem; a ferramenta não foi executada). Valores de partida a partir da relação padrão de cruzamento em modo corrente (DEDUÇÃO):

RITH = 2π · fc · COUT · (VOUT/VFB) · RSENSE / (gm · Gcs)

- gm(EA) = 1,7 mS (VERIFICADO S1).
- Gcs = ganho do comparador de corrente, ΔVSENSE/ΔVITH ≈ 0,031 V/V perto de VRNG ≈ 1 V, lido da curva extraída "Current Sense Voltage vs ITH Voltage" (VRNG 0,9 V: 6→34 mV para ITH 1→2 V) (DEDUÇÃO a partir de dados de gráfico).
- fc = 25 kHz (≈ f/14); COUT = 424 µF efetivos; VOUT/VFB = 5,25/0,6 = 8,75; RSENSE = 4 mΩ.

RITH = 2π x 25k x 424 µ x 8,75 x 0,004 / (1,7 m x 0,031) = 2,331 / 5,27e-5 = **44,2 kΩ**.
CITH1: zero em fc/5 = 5 kHz → 1/(2π x 44,2k x 5k) = 720 pF → **680 pF** (fz = 5,3 kHz).
CITH2: polo perto de f/2 → 1/(2π x 44,2k x 177k) = 20 pF → **22 pF** (fp = 164 kHz).
Zero da ESR do polímero: 1/(2π x 16 mΩ x 330 µF) = 30 kHz, perto de fc; acrescenta avanço de fase. Se um segundo polímero ou uma capacitância de volume grande a jusante for acrescentada, fc cai na proporção de COUT e a margem de fase continua positiva; ressintonizar o RITH (manter RITH·CITH1 constante para manter o zero, regra VERIFICADA S1).
Como o Gcs vem de um gráfico, tratar esses valores como **valores de partida** e confirmar com um degrau de carga (o sobressinal no ITH indica a margem de fase, VERIFICADO S1).

### 4.14 O que muda entre barramento de 24 V e de 12 V

| Item | Barramento de 24 V | Barramento de 12 V |
|---|---|---|
| Resistor de cima do divisor do RUN | 140 kΩ (UVLO 18,0 V) | 64,9 kΩ (UVLO 8,99 V) |
| Ciclo de trabalho | 0,22 | 0,44 |
| ΔIL | 3,53 A | 2,53 A |
| Ripple de saída (só cerâmicos, pior caso) | 17 mV | 13 mV (DEDUÇÃO, mesma fórmula) |
| Corrente CC de entrada a 10 A | ≈2,35 A | ≈4,7 A: dimensionar conector, fusível e trilhas |
| RMS de entrada (capacitores) | 4,15 A | 4,97 A |
| Perda dominante no FET de cima | transição | condução; BSC027N04LSG opcional como FET de cima |
| Tensão dos capacitores de entrada | componentes de 50 V necessários | 50 V mantidos para um BOM comum (25 V bastaria) |
| Eficiência estimada a 10 A | ≈94,6 % | ≈94,7 % |
| Todo o resto | BOM idêntico | BOM idêntico |

## 5. Lista de ligações (esquema em texto)

Pinos do LTC3833EFE (VERIFICADO S1, descrições dos pinos; número do FE primeiro):

| Pino | Nome | Liga-se a |
|---|---|---|
| 1 | PGOOD | R 100 k para o VOUT local; para o pino `PG` do conector |
| 2 | SENSE+ | 10 Ω para o pad do RSENSE do lado do indutor (Kelvin); 1 nF entre SENSE+/SENSE- no CI |
| 3 | SENSE- | 10 Ω para o pad do RSENSE do lado da saída (Kelvin) |
| 4 | VOUT | VOUT local |
| 5 | VOSNS- | trilha -SENSE (Kelvin no pino GND do conector); ponta de baixo do RFB1 |
| 6 | VOSNS+ | junção RFB2/RFB1 (ponta de cima do RFB2 para a trilha +SENSE) |
| 7 | TRACK/SS | CSS 22 nF para o SGND |
| 8 | ITH | RITH 44,2 k + CITH1 680 pF para o SGND; CITH2 22 pF para o SGND |
| 9 | VRNG | INTVCC |
| 10 | RT | 115 k para o SGND |
| 11 | RUN | divisor a partir do VIN (140 k ou 64,9 k / 10 k); dreno do Q3 (2N7002) para o EN |
| 12 | EXTVCC | VOUT local |
| 13 | MODE/PLLIN | SGND por 0 Ω (alt. INTVCC) |
| 14 | VIN | 2,2 Ω a partir do VIN, 1 µF para o SGND |
| 15 | INTVCC | 4,7 µF para o PGND; anodo do DB |
| 16 | PGND | terra de potência na fonte do FET de baixo |
| 17 | BG | portão do MB (BSC027N04LSG) |
| 18 | SW | nó de chaveamento; terminal negativo do CB |
| 19 | TG | portão do MT (BSC093N04LSG) |
| 20 | BOOST | 5,1 Ω para o nó CB/catodo do DB |
| 21 (EP) | SGND | ilha de terra de sinal; ligação ao PGND em ponto único |

Caminho de potência: VIN → CIN (4 x 10 µF + 100 µF) → dreno do MT; fonte do MT = SW = dreno do MB → L1 3,3 µH → RSENSE 4 mΩ → VOUT local → COUT (4 x 47 µF + 330 µF) → conector.

## 6. Lista de materiais

Preços: catálogo JLCPCB/LCSC, preço de compra para qtd. 1, 5 dez. 2026 (VERIFICADO na URL da coluna Fonte). "Estoque 0" significa que o componente tem de vir do fornecimento próprio da PCBWay ou da Digi-Key/Mouser.

| Ref. | Qtd. | Valor / função | MPN (fabricante) | Fonte (C# LCSC/JLC) | Preço, estoque | Alternativa (também VERIFICADO que existe, salvo marcação) |
|---|---|---|---|---|---|---|
| U1 | 1 | Controlador buck | LTC3833EFE#PBF (ADI) | C686231 [D1] | US$ 5,14, 0 próprio / 2.145 de outros fornecedores (51-53 dias úteis) | LTC3833IFE#PBF C686235, US$ 13,18, 10 em estoque; LTC3833EUDC#PBF (QFN, C117385, raio X recomendável) |
| Q1 (MT) | 1 | FET de cima de 40 V | BSC093N04LSG (Infineon) | C148252 [D8] | US$ 0,55, 743 | BSC093N04LSG-MS (MSKSEMI, C17702956, 14 mΩ: perda maior) |
| Q2 (MB) | 1 | FET de baixo de 40 V | BSC027N04LSG (Infineon) | C534313 [D9] | US$ 0,64, 2.305 | BSC027N04LSGATMA1-JSM (JSMSEMI, C55106956) |
| L1 | 1 | 3,3 µH, Isat 27,4 A | XAL1010-332MED (Coilcraft) | C3911672 [D6] | US$ 12,63, 426 | XAL1010-332MEB (C43239891, US$ 3,27, estoque 0); IHLP5050FDER3R3M01 (Vishay, C845099, 6,8 mΩ, estoque 0) [D7] |
| RS1 | 1 | Shunt de 4 mΩ 1 % 2 W 2512 | FMF25FPJR004-LH (PSA) | C105388 [D19] | US$ 0,07, 3.034 | LR2512-23R004F4 (RALEC, 3 W, 25 ppm, C154687, 4.053 em estoque) |
| CIN1-4 | 4 | 10 µF 50 V X7R 1210 | GRM32ER71H106KA12L (Murata) | C77102 [D12] | US$ 0,29, 108.218 | - |
| CIN5 | 1 | 100 µF 50 V polímero híbrido | EEHZA1H101P (Panasonic) | C109086 [D13] | US$ 0,79, 1.472 | - |
| COUT1-4 | 4 | 47 µF 10 V X7R 1210 | GRM32ER71A476KE15L (Murata) | C84494 [D10] | US$ 0,83, 656 | - |
| COUT5 (+COUT6 DNP) | 1 (+1) | 330 µF 10 V polímero, 16 mΩ, 3,1 A, PTH 6,3x8 | JBLE2331M010C080RLM (DMBJ) | C19270633 [D11] | US$ 0,14, 617 | RYHS10V330UF8*8 (Honor Elec, 14 mΩ, 3,5 A, C48970302). Preferir um polímero SMD de marca japonesa se for encontrado um MPN verificado (nenhum foi conferido) |
| CVCC | 1 | 4,7 µF 10 V X7R 0805 | GRM21BR71A475KA73L (Murata) | C86039 [D20] | US$ 0,06, estoque 0 | - |
| CB | 1 | 0,1 µF 50 V X7R 0603 | GRM188R71H104KA93D (Murata) | C77055 [D21] | US$ 0,01, 1,3 M | - |
| CVIN | 1 | 1 µF 50 V X7R 0805 | GRM21BR71H105KA12L (Murata) | C77083 [D22] | US$ 0,04, 116.507 | - |
| CSS | 1 | 22 nF 50 V X7R 0603 | GRM188R71H223KA01D (Murata) | C77056 [D23] | US$ 0,03, 28.071 | 15 nF → 9 ms, 33 nF → 19,8 ms |
| CITH1 | 1 | 680 pF 50 V X7R 0603 | GRM188R71H681KA01D (Murata) | C97895 [D24] | US$ 0,04, estoque 0 | - |
| CITH2 | 1 | 22 pF 50 V C0G 0603 | GRM1885C1H220JA01D (Murata) | C77031 [D25] | US$ 0,007, estoque 0 | - |
| CF | 1 | 1 nF 50 V X7R 0603 (filtro de medição) | GRM188R71H102KA01D (Murata) | C71653 [D26] | US$ 0,02, 73.254 | - |
| CFF | 0 | ≈47 pF C0G, DNP | - | - | - | sintonizar na bancada |
| DB | 1 | Schottky de bootstrap 45 V | SDM10K45-7-F (Diodes) | C139436 [D18] | US$ 0,13, 8.909 | - |
| RFB2 | 1 | 80,6 kΩ 0,1 % 25 ppm 0603 | RT0603BRD0780K6L (Yageo) | C861568 [D14] | US$ 0,04, 31 | - |
| RFB1 | 1 | 10,0 kΩ 0,1 % 25 ppm 0603 | RT0603BRD0710KL (Yageo) | C95204 [D15] | US$ 0,02, 1,98 M | - |
| VR1 | 1 | Trimpot de 1 kΩ, reostato | 3314J-1-102E (Bourns) | Digi-Key/Mouser [D16] (busca na JLC falhou) | não lido | - |
| RT | 1 | 115 kΩ 1 % 0603 | RC0603FR-07115KL (Yageo) | C137806 [D27] | US$ 0,001, 72.505 | - |
| RITH | 1 | 44,2 kΩ 1 % 0603 | RC0603FR-0744K2L (Yageo) | C95684 [D28] | US$ 0,002, 718 | - |
| RUV1 | 1 | 140 kΩ (24 V) **ou** 64,9 kΩ (12 V) | RC0603FR-07140KL / RC0603FR-0764K9L (Yageo) | C185372 / C137692 [D29, D30] | US$ 0,004 / US$ 0,002 | - |
| RUV2, RF-pd | 2 | 10 kΩ 1 % 0603 | RC0603FR-0710KL (Yageo) | C98220 [D31] | US$ 0,002 | - |
| RPG | 1 | 100 kΩ 1 % 0603 | RC0603FR-07100KL (Yageo) | C14675 [D32] | US$ 0,002 | - |
| RF1, RF2, RS+ , RS- | 4 | 10 Ω 1 % 0603 (filtro de medição, reserva do sensoriamento) | RC0603FR-0710RL (Yageo) | C109318 [D33] | US$ 0,006 | - |
| RVIN | 1 | 2,2 Ω 1 % 0603 | RC0603FR-072R2L (Yageo) | C112307 [D34] | US$ 0,007 | - |
| RBOOST | 1 | 5,1 Ω 1 % 0603 | RC0603FR-075R1L (Yageo) | C114626 [D35] | US$ 0,006 | - |
| Q3 | 1 | Pull-down do EN | 2N7002 (CJ) | C8545 [D36] | US$ 0,015 | L2N7002WT1G (LRC, SOT-323, C12778) |
| U2 (DNP) | 0/1 | Monitor de OV independente | TLV6700DDCR (TI) | C2868382 [D17] | US$ 1,86, 1.008 | TLV6700DSER (WSON, C2876178) |
| ROV1/ROV2 (DNP) | 0/2 | 131 k / 10 k | 10 k: RC0603FR-0710KL; 131 k: MPN não verificado | - | - | - |
| F1 | 1 | Fusível de entrada | não escolhido (NÃO VERIFICADO) | - | - | ≈5 A lento (24 V) / ≈8 A lento (12 V), DEDUÇÃO |

Custo aproximado do BOM do estágio de 5,3 V: ≈ US$ 30 com o indutor Coilcraft MED em estoque, ≈ US$ 20 com a variante MEB, se a PCBWay conseguir comprá-la (DEDUÇÃO a partir dos preços acima).

## 7. Notas de layout (da lista de verificação de layout de PCB do LTC3833 [S1], VERIFICADO salvo marcação)

1. Placa de 4 camadas com plano de terra sólido logo abaixo da camada do estágio de potência; planos largos para VIN, VOUT e PGND; preencher o cobre não usado. Cobre externo de 2 oz para 10 A (DEDUÇÃO).
2. Manter o terra de sinal (SGND = pad exposto) separado do PGND; uni-los num ponto só, com uma trilha estreita ou uma única via. Referenciar CSS, RT, CITH, divisor e VRNG ao SGND.
3. Colocar os cerâmicos de CIN, MT, MB, L1, RS1 e os cerâmicos principais de COUT numa área compacta. Dreno do FET de cima direto no CIN(+); fonte do FET de baixo direto no CIN(-). Manter a malha CIN-MT-MB a menor possível; COUT(-) perto do CIN(-).
4. Manter o nó SW compacto, mas largo o suficiente para 10 A.
5. Virar BOOST, TG, SW, BG, PGND para o lado do estágio de potência; manter essas trilhas de alto dV/dt longe de VOSNS, SENSE, ITH, RT, VRNG.
6. Shunt perto do indutor, do lado da saída, ligação Kelvin a 4 fios, trilhas de SENSE como par diferencial, filtro RC (10 Ω, 10 Ω, 1 nF) nos pinos do CI.
7. Divisor RFB1/RFB2 e o trimpot ao lado do VOSNS+/VOSNS-; rotear o par +SENSE/-SENSE junto e terminá-lo nos pinos do conector de saída (Kelvin sobre a saída ali).
8. CVCC em INTVCC-PGND; CB em BOOST-SW, os dois o mais perto possível.
9. Filtro RC no pino VIN, referenciado ao SGND.
10. Térmica: embaixo de cada FET TDSON-8 e do indutor, ≥ 6 cm² de cobre em cima e embaixo, costurados com vias térmicas; sem ar forçado suposto (DEDUÇÃO).
11. Colocar o trimpot onde possa ser alcançado com a placa instalada, e acrescentar pontos de teste: VOUT local, VOUT no conector, PGOOD, ITH, TRACK/SS, SW (DEDUÇÃO).
12. O pad exposto do FE precisa ser soldado (é o SGND) (VERIFICADO S1); usar um padrão com pasta, sem via-in-pad, conforme as regras de estêncil da PCBWay (DEDUÇÃO).

## 8. Lista de verificação da primeira energização (DEDUÇÃO)

1. Fonte de bancada com limite de corrente em 12 V (ou 24 V), sem carga: conferir INTVCC 5,3 V, limiar do RUN, rampa de soft-start no TRACK/SS e no VOUT (13 ms, monotônica), PGOOD subindo depois da rampa.
2. Ajustar para 5,26-5,27 V no conector de saída com 3 A de carga; conferir a correção do sensoriamento remoto medindo a tensão local contra a do conector a 10 A (a local deve ficar ≤ 5,45 V).
3. Degraus de carga de 2→8 A com bordas de 1-10 µs; observar ITH e VOUT; sintonizar RITH/CITH1 (manter o produto constante para manter o zero).
4. Ripple pelo método do relatório 08 a 3, 6, 10 A e nos dois extremos do barramento; meta ≤ 50 mVpp.
5. Teste de OV: injetar uma pequena corrente no VOSNS+ por um resistor até o PGOOD cair e o BG travar ligado; registrar a tensão de OV (esperado 5,5-5,8 V).
6. Térmica: 10 A por 30 min dentro do gabinete do scanner; temperaturas de superfície dos FETs e do indutor.
7. Curto-circuito: confirmar o foldback e a recuperação.

## 9. Pontos em aberto e riscos

- Teto de 5,5 V do LTC3833 (saída, pinos SENSE): pouca folga acima de 5,25 V. Qualquer decisão de subir o ponto de ajuste para 5,3 V ou mais consome a folga do sensoriamento remoto.
- OV no pior caso de 5,78 V, um pouco acima de "cerca de 5,75 V". Se isso importar, montar o bloco do TLV6700 e decidir entre só sinalizar e puxar o RUN para baixo, com o compromisso descrito em 4.10.
- Gcs (ganho do comparador), RDS(on) dos MOSFETs em 4,5 V, redução por polarização CC dos MLCCs e a tolerância do 1 µA do soft-start não foram lidos de um datasheet. Os números de compensação e de perdas são estimativas.
- O LTC3833EFE#PBF não tem estoque próprio na LCSC; pedir da Digi-Key/Mouser ou aceitar a versão de grau I por US$ 13,18.
- A corrente real de carga das placas da CPU/câmera/lógica da lâmpada ainda é desconhecida. Medir antes de congelar o RSENSE (um máximo real de 6 A permitiria 6 mΩ e um indutor menor).

## Fontes

Datasheets e páginas de fabricantes:
- [S1] ADI, *LTC3833 Fast Accurate Step-Down DC/DC Controller with Differential Output Sensing*, datasheet Rev F - https://www.analog.com/media/en/technical-documentation/data-sheets/3833f.pdf (seções usadas: Features, Absolute Maximum Ratings, Order Information, Electrical Characteristics, Typical Performance Characteristics, Pin Functions, Operation, Applications Information incl. Design Example e PC Board Layout Checklist, Typical Application "5.5V, 4A, 2MHz"). Uma única citação literal tirada desta fonte.
- [S2] ADI, página do produto LTC3833 (características, ciclo de vida PRODUCTION por código de pedido, PCN 25_0270, preço para 1k a partir de US$ 3,82) - https://www.analog.com/en/products/ltc3833.html
- [S3] ADI, datasheet do *LTM4641* Rev E - https://www.analog.com/media/en/technical-documentation/data-sheets/4641fe.pdf
- [S4] ADI, página do produto LTM4641 - https://www.analog.com/en/products/ltm4641.html
- [S5] TI, datasheet *LM62460, LM61480, LM61495* Rev A - https://www.ti.com/lit/ds/symlink/lm61495.pdf ; página do produto https://www.ti.com/product/LM61495
- [S6] TI, datasheet do *LM25145* - https://www.ti.com/lit/ds/symlink/lm25145.pdf ; página do produto https://www.ti.com/product/LM25145
- [S7] TI, página do produto TPSM63610 - https://www.ti.com/product/TPSM63610
- [S8] Renesas, página do produto ISL8215M - https://www.renesas.com/en/products/isl8215m
- [S9] Vishay, página do produto SiC437/SiC438 - https://www.vishay.com/en/product/75921/ (datasheet https://www.vishay.com/docs/75921/sic437.pdf não aberto)
- [S10] MPS, lista de módulos de potência step-down (MPM3519 PRE-RELEASE) - https://www.monolithicpower.com/en/products/power-modules/step-down.html
- [S11] TI, página do produto LM25148 - https://www.ti.com/product/LM25148
- [S12] TI, página do produto TLV6700 - https://www.ti.com/product/TLV6700

Anúncios de distribuidores (catálogo JLCPCB/LCSC, salvo indicação, observados em 5 dez. 2026):
- [D1] Busca na LCSC por LTC3833 - https://www.lcsc.com/search?q=LTC3833
- [D2] https://jlcpcb.com/partdetail/TexasInstruments-LM61495RPHR/C2943584
- [D3] https://jlcpcb.com/partdetail/TexasInstruments-LM25145RGYR/C2876740
- [D4] https://jlcpcb.com/partdetail/AnalogDevices-LTM4641IYPBF/C690552 ; https://jlcpcb.com/partdetail/AnalogDevices-LTM4641EYPBF/C690550
- [D5] https://jlcpcb.com/partdetail/VishayIntertech-SIC437AED_T1GE3/C2071432
- [D6] Busca na LCSC por XAL1010-332 - https://www.lcsc.com/search?q=XAL1010-332
- [D7] https://jlcpcb.com/partdetail/VishayIntertech-IHLP5050FDER3R3M01/C845099
- [D8] Busca na LCSC por BSC093N04LS - https://www.lcsc.com/search?q=BSC093N04LS
- [D9] Busca na LCSC por BSC027N04LS - https://www.lcsc.com/search?q=BSC027N04LS
- [D10] https://jlcpcb.com/partdetail/MurataElectronics-GRM32ER71A476KE15L/C84494
- [D11] https://jlcpcb.com/partdetail/DMBJ-JBLE2331M010C080RLM_330UF10V/C19270633 ; https://jlcpcb.com/partdetail/HonorElec-RYHS10V330UF88/C48970302
- [D12] https://jlcpcb.com/partdetail/MurataElectronics-GRM32ER71H106KA12L/C77102
- [D13] https://jlcpcb.com/partdetail/PANASONIC-EEHZA1H101P/C109086
- [D14] https://jlcpcb.com/partdetail/YAGEO-RT0603BRD0780K6L/C861568
- [D15] https://jlcpcb.com/partdetail/YAGEO-RT0603BRD0710KL/C95204
- [D16] Anúncios da Digi-Key https://www.digikey.com/en/products/detail/bourns-inc/3314J-1-102E/86519 , da Mouser e da Newark (https://www.newark.com/bourns/3314j-1-102e/trimmer-smd-1k/dp/40Y9174, ±100 ppm/°C) (só trechos de busca)
- [D17] https://jlcpcb.com/partdetail/TexasInstruments-TLV6700DDCR/C2868382
- [D18] https://jlcpcb.com/partdetail/DiodesIncorporated-SDM10K45_7F/C139436
- [D19] https://jlcpcb.com/partdetail/106603-FMF25FPJR004LH/C105388 ; https://jlcpcb.com/partdetail/RALEC-LR251223R004F4/C154687
- [D20] https://jlcpcb.com/partdetail/MurataElectronics-GRM21BR71A475KA73L/C86039
- [D21] https://jlcpcb.com/partdetail/MurataElectronics-GRM188R71H104KA93D/C77055
- [D22] https://jlcpcb.com/partdetail/MurataElectronics-GRM21BR71H105KA12L/C77083
- [D23] https://jlcpcb.com/partdetail/MurataElectronics-GRM188R71H223KA01D/C77056
- [D24] https://jlcpcb.com/partdetail/MurataElectronics-GRM188R71H681KA01D/C97895
- [D25] https://jlcpcb.com/partdetail/MurataElectronics-GRM1885C1H220JA01D/C77031
- [D26] https://jlcpcb.com/partdetail/MurataElectronics-GRM188R71H102KA01D/C71653
- [D27] https://jlcpcb.com/partdetail/YAGEO-RC0603FR07115KL/C137806
- [D28] https://jlcpcb.com/partdetail/YAGEO-RC0603FR0744K2L/C95684
- [D29] https://jlcpcb.com/partdetail/YAGEO-RC0603FR07140KL/C185372
- [D30] https://jlcpcb.com/partdetail/YAGEO-RC0603FR0764K9L/C137692
- [D31] https://jlcpcb.com/partdetail/YAGEO-RC0603FR0710KL/C98220
- [D32] https://jlcpcb.com/partdetail/YAGEO-RC0603FR07100KL/C14675
- [D33] https://jlcpcb.com/partdetail/YAGEO-RC0603FR0710RL/C109318
- [D34] https://jlcpcb.com/partdetail/YAGEO-RC0603FR072R2L/C112307
- [D35] https://jlcpcb.com/partdetail/YAGEO-RC0603FR075R1L/C114626
- [D36] https://jlcpcb.com/partdetail/9040-2N7002/C8545

Contexto do repositório: `research/psu/README.md`, `research/psu/08-load-requirements-and-ripple-measurement.md`.
