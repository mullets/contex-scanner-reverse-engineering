# 10 · Revisão da proteção do esquema psu-v2 (blocos A, E, F, G, H)

Revisão feita em 5/dez/2026 sobre `design/psu-v2/kicad/` (README.md, gen.py, psu-v2.net, psu-v2.pdf). Só leitura. Nada foi alterado no repositório.

## Resumo

- **Dois erros críticos de símbolo × footprint** que o ERC não pega: os 8 BAT54 (D10–D16, D20) e os 3 MOSFETs de potência (Q1, Q2, Q30) vão para a placa com os pinos trocados. Do jeito que está, a trava nunca dispara, o 24 V liga sem esperar o power-good e a entrada fica em curto.
- **Cinco problemas maiores:** o LM2936 com capacitor cerâmico de ESR baixo demais (o AUX5 pode oscilar); o 5,3 V depende de um comparador sobrecarregado pelo gate do SCR para armar a trava; o diodo D20 não garante desligar o LTC4365 no RESTART; o corte pela trava usa o desligamento "suave" e lento do LTC4365; e o TPS3808G50 pode nunca liberar o reset no pior caso de tolerância do AUX5.
- A lógica em si (polaridades, limiares, ordem 3,51 V < 3,62 V, inversor do reset, tabela da 4013) está certa. As contas dos divisores conferem.
- Antes do layout, corrigir os 7 itens críticos e maiores e depois testar na bancada. O teste é injetar sobretensão em cada trilho e conferir se a trava arma.

## Como foi feito

- Liguei cada número de pino do `gen.py` ao nome do pino no símbolo do KiCad, a partir da netlist (`psu-v2.net`). Depois comparei com o footprint (`/usr/share/kicad/footprints`) e com a tabela de pinos do datasheet.
- Datasheets lidos (versão e página na seção Fontes): LTC4365 Rev. B, LM5060 Rev. H, TLV703x Rev. J, TPS3808 Rev. N, LM4040-N Rev. N, CD4013B Rev. E, LM2936 Rev. O, BAT54 (Nexperia, 2022), AO3400A (AOS) e TIC106 (Power Innovations, 1997, cópia hospedada em distribuidor, porque o site da Bourns não abriu).
- Não li os datasheets do BSC014N06NS, do BSZ100N06LS3, do SMBJ33A nem da HRP-150-24. O que depende deles está marcado como NÃO VERIFICADO.
- As ferramentas PartsPlan não estavam disponíveis nesta sessão. Usei os PDFs dos fabricantes pela web.

## Achados, por gravidade

Formato: **[gravidade · confiança]** onde — problema. Depois vem a evidência (FATO), o raciocínio (DEDUÇÃO) e a correção.

### CRÍTICOS

**C1 [crítico · confirmado] D10–D16 e D20 (BAT54): o diodo fica aberto na placa.**
- FATO (arquivos): o símbolo é `Device:D_Schottky`, com pino 1 = K e pino 2 = A. O footprint é `Package_TO_SOT_SMD:SOT-23`, com pads 1, 2 e 3 (netlist e BOM, linha "8, D10…D20").
- FATO (Nexperia BAT54, 1/jul/2022, p. 2, tabela 2): pino 1 = anodo, pino 2 = não conectado, pino 3 = catodo.
- DEDUÇÃO: na placa, a rede do catodo cai no anodo físico, a rede do anodo cai no pino NC e o catodo físico fica solto. Os 8 diodos ficam abertos. Consequências:
  - D12–D16 abertos: o FAULT nunca sobe e **a trava nunca arma por sobretensão**.
  - D10 e D11 abertos: o PG_ALL fica sempre alto e **o LM5060 liga o 24 V sem esperar o 3,3 V e o 5,3 V**.
  - D20 aberto: o RESTART e a partida não desligam o LTC4365, e **o tempo mínimo desligado se perde**.
  - Se um crowbar disparar, o SCR fica em curto no trilho com a entrada ligada. O conversor fica em limite de corrente sobre um SCR de 5 A contínuos (TIC106, p. 1).
- O mesmo padrão aparece nos zeners BZX84C2V4 do bloco I (D40–D43). Está fora do escopo, mas é o mesmo erro.
- **Correção:** usar um símbolo cuja numeração siga o SOT-23 do BAT54 (A = 1, K = 3, pino 2 sem ligação), ou uma versão de BAT54 em SOD-123/SOD-323 cujo pino 1 seja o catodo (conferir no datasheet). Depois disso, rodar uma checagem automática de pino × pad (ver "O que isso muda").

**C2 [crítico · confirmado nos arquivos] Q1, Q2 (BSC014N06NS) e Q30 (BSZ100N06LS3): gate e dreno não chegam ao componente.**
- FATO (arquivos): o símbolo `Device:Q_NMOS_GDS` tem 3 pinos (1 = G, 2 = D, 3 = S). O footprint `TDSON-8-1` tem os pads 1, 2, 3, 4 e 5 (o 5 é a aba). Na netlist, a rede GATE vai para o pad 1, a do dreno para o pad 2 e a da fonte para o pad 3. **Os pads 4 e 5 ficam sem rede.**
- NÃO VERIFICADO no datasheet da Infineon, nesta sessão: no SuperSO8, os pinos 1–3 são fonte, o 4 é gate e o 5–8/aba é dreno. Se for isso, GATE_IN, VIN_F e SRC_IN ficam em curto entre si pelas pernas de fonte, e o mesmo vale para GATE_24, VBUS e V24.
- NÃO VERIFICADO: pelo prefixo da Infineon, o BSZ usa o encapsulamento de 3,3 × 3,3 mm (TSDSON-8), e não o TDSON-8-1 de 5 × 6 mm. Nesse caso o footprint do Q30 também tem o tamanho errado.
- O mesmo problema existe nos PowerPAK SO-8 dos blocos B e C (Q10, Q11, Q20, Q21), fora do escopo.
- **Correção:** usar um símbolo de 8 pinos (S S S G D D D D) casado com o footprint, ou um símbolo da biblioteca que já venha com o footprint certo. Para o Q30, usar o footprint do desenho da Infineon.

### MAIORES

**M1 [maior · confirmado] U2 LM2936 + C5 10 µF cerâmico 0805: o AUX5 pode oscilar.**
- FATO (LM2936 Rev. O, p. 7): o capacitor de saída do 5 V deve ter COUT = 10 µF com **ESR entre 0,3 e 8 Ω**. A p. 1 diz que o ESR é crítico para a estabilidade.
- FATO (arquivos): C5 = "10uF", C0805 (cerâmico). U2 está **sem footprint** (BOM e netlist).
- DEDUÇÃO: um cerâmico de 10 µF tem ESR bem abaixo de 0,3 Ω. O AUX5 alimenta a referência, os 7 comparadores, a 4013 e o TPS3808. Oscilação aí pode criar falso disparo ou apagar a trava (o TPS3808 reage a pulsos de 20 µs, Rev. N p. 7).
- **Correção:** usar tântalo ou eletrolítico de 10 µF com ESR dentro da janela, ou um cerâmico com um resistor em série de cerca de 1 Ω (conferir no gráfico de ESR do datasheet). Atribuir o footprint SOT-223 ao U2.

**M2 [maior · dedução] U15/SCR2: a sobretensão do 5,3 V pode não armar a trava.**
- FATO (TLV703x Rev. J, p. 8): VOH ≥ 4,65 V só é garantido a 3 mA. A corrente de curto é de 29 mA (típico).
- FATO (TIC106, p. 5): a tensão de gate é cerca de 1,6 V a 30 mA (curva típica). Pela p. 2, o disparo pede IGT ≤ 200 µA e VGT ≤ 1 V com RGK = 1 kΩ.
- FATO (CD4013B Rev. E, p. 7): VIH mínimo de 3,5 V com VDD = 5 V.
- FATO (arquivos): CB_5V3 alimenta, ao mesmo tempo, o gate (R72 = 100 Ω, R73 = 1 kΩ) e o diodo D14 para o FAULT. No 5,3 V **não existe estágio lento**: U15 é o único comparador.
- DEDUÇÃO: com 100 Ω, o comparador trabalha perto do curto. Extrapolando a resistência de saída, o VOH cai para cerca de 3,2–3,7 V e o FAULT fica em cerca de 3,0–3,5 V, abaixo ou no limite do VIH. O SCR dispara, o trilho cai em µs e o pulso some antes de a trava armar. No 3,3 V isso não acontece, porque o U13 (3,51 V, sem carga) dispara antes.
- **Correção:** R70 e R72 = 1 kΩ, o que dá cerca de 3,4 mA no gate, folgado contra os 200 µA + 1 mA do RGK. E/ou um comparador lento próprio para o 5,3 V ligado só à trava, como o U13 faz no 3,3 V.

**M3 [maior · condicional] D20 → SHDN do LTC4365: o corte no RESTART e na partida não é garantido.**
- FATO (LTC4365 Rev. B, p. 4): o limiar do SHDN fica entre 0,4 e 1,2 V. Só abaixo de 0,4 V o desligamento é garantido.
- FATO (TPS3808 Rev. N, p. 6): VOL ≤ 0,4 V a 1 mA.
- FATO (BAT54, p. 4): VF ≤ 240 mV a 0,1 mA.
- DEDUÇÃO: o SHDN_N, puxado pelo D20, pode ficar em até cerca de 0,6 V. No pior caso, a entrada não desliga durante o RESTART, e o religamento "com 1,9 s desligado" deixa de existir. No caso típico (cerca de 0,25 V) funciona.
- **Correção:** trocar o D20 por um N-MOSFET com gate = RST_LATCH (que fica alto durante todo o reset) e dreno no SHDN_N. Ou usar a correção do M4.

**M4 [maior · dedução] A trava corta a entrada pelo caminho lento do LTC4365.**
- FATO (LTC4365 Rev. B, p. 3): o SHDN faz um desligamento "suave", com corrente de 50–150 µA e atraso de 150–350 (µs, pela tabela) com só 2,2 nF de gate. O caminho por UV/OV é rápido: 31–72 mA e 2–4 µs.
- DEDUÇÃO: com dois MOSFETs grandes em paralelo (carga de gate do BSC014N06NS NÃO VERIFICADA), o corte pela trava pode levar milissegundos. Nesse tempo, o SCR conduz a corrente do conversor e as descargas competem com os conversores.
- **Correção:** a trava (e o reset) também deve puxar o pino OV acima de 0,5 V, por um diodo e um resistor a partir de 5 V. O máximo absoluto do OV é 6 V (p. 2). Ao soltar, o LTC4365 espera cerca de 36 ms para religar (p. 3).

**M5 [maior · condicional] U21 TPS3808G50 vigiando o próprio AUX5.**
- FATO (TPS3808 Rev. N, p. 3 e p. 6): VIT = 4,65 V ± 2 %, com histerese de 1 a 2,5 %. O limiar de subida chega a cerca de 4,86 V.
- FATO (LM2936 Rev. O, p. 7): a saída fica entre 4,85 e 5,15 V.
- DEDUÇÃO: no canto ruim das duas tolerâncias, o reset nunca é liberado e a fonte nunca liga. Além disso, uma queda de cerca de 0,2 V no AUX5 por 20 µs reseta a trava e "apaga" uma falha sozinha (ligado ao M1).
- **Correção:** usar o TPS3808G01 (limiar ajustável de 0,405 V) com um divisor para cerca de 4,3–4,4 V.

### MODERADOS

**D1 [moderado · confirmado] Q45 AO3400A (30 V) na descarga do 24 V.**
- FATO (AO3400A, p. 1): VDS máximo de 30 V.
- DEDUÇÃO: o LTC4365 só corta a entrada em 27,7–28,5 V (minha conta com p. 4). Transientes rápidos passam disso até ele agir. Sobra pouca margem.
- **Correção:** usar um MOSFET de 60 V (o doc 06 já previa um 2N7002 de 60 V para essa função).

**D2 [moderado · dedução] A trava não desliga os conversores.**
- FATO (gen.py): LATCH_Q só aciona o SHDN e as descargas. EN_A, EN_B, EN_12 e EN do LM5060 não recebem nada da trava.
- DEDUÇÃO: enquanto o VBUS existir (durante o corte lento do M4, ou com Q1/Q2 em curto), os resistores de 1 W dissipam 2,3 W (R84), 5,9 W (R85), 4,7 W (R86) e 5,8 W (R87).
- **Correção:** a trava também deve puxar os EN, por diodos, e os resistores devem ser dimensionados para pulso.

**D3 [moderado · dedução] Sem filtro nos divisores, e o estágio "lento" não é lento.**
- FATO (TLV703x, p. 8): atraso de cerca de 3 µs. Os divisores não têm capacitor. U13 e U14 são iguais em velocidade.
- Folga para o nominal no pior caso de tolerância: OV 3,3 V em 3,47 V contra 3,317 V nominal (cerca de 150 mV).
- DEDUÇÃO: picos de chaveamento ou de degrau de carga podem disparar a trava ou o crowbar sem haver defeito.
- **Correção:** capacitor no nó de cada divisor, com constante maior no estágio lento (dezenas de µs) e menor no crowbar (poucos µs). Valores a validar no osciloscópio.
- Correção no README: o TLV7031 **tem** histerese interna de 2 a 17 mV (p. 8; cerca de 0,3 % do limiar). O item 3 do README ("falta histerese") só vale para histerese externa maior.

**D4 [moderado · confirmado] Dados do LM5060 (bloco E), para conferência.**
- Limiar de VDS = RS × ISENSE − VOFFSET (Rev. H, p. 19). Com ISENSE de 13,6–18 µA (p. 5) e offset de ±7 mV, o limiar fica entre **35 e 63 mV**, e não em 49 mV fixos. Com 10 mΩ, dá cerca de 3,5–6,3 A, menos ainda com o MOSFET quente (RDS(on) do BSZ NÃO VERIFICADO).
- TIMER de 100 nF (fórmulas na p. 20): o tempo de partida é de 33 ms (faixa de 28,6 a 50 ms) e o de sobrecorrente é de 18 ms (15,4 a 23,5 ms).
- DEDUÇÃO: o gate leva cerca de 12–17 ms para chegar a VBUS + 5 V (24/17 µA em 10 nF, p. 6, sem contar o Ciss), então a partida passa. Um pico de motor acima de cerca de 3,5 A por mais de cerca de 15 ms trava o 24 V.
- UVLO com R44/R45, incluindo a corrente interna de 5,5 µA (p. 6 e fórmula da p. 23): liga em 20,6 V (faixa de 18,6 a 22,7 V) e desliga em cerca de 18,4 V.
- OVP: 28,0 V (faixa de 26,3 a 29,7 V). Não trava e volta sozinho (p. 3).
- EN a partir do PG_ALL: está ok. O nível baixo é ≤ 0,67 V contra o limite de 0,8 V (p. 3), e o alto fica perto de 4,9 V.
- Falta um sinal da trava do LM5060: ela é silenciosa (o nPGD não vai a lugar nenhum) e é limpa toda vez que o PG_ALL oscila (p. 3, "toggle" do EN).
- **Correção:** medir o pico dos motores (OD-1). Ligar o nPGD a um LED ou ao FAULT. Ajustar R40 e C41.

**D5 [moderado · condicional] A regeneração dos motores no 24 V pode disparar a trava.**
- DEDUÇÃO: na frenagem, o motor devolve energia para o V24 e para o VBUS. Uma fonte de bancada como a HRP normalmente não absorve corrente (NÃO VERIFICADO no datasheet dela), e o VBUS só tem cerca de 110 µF a granel.
- O OV_24 (25,7–26,4 V) trava tudo.
- **Ação:** medir no osciloscópio, com o scanner movendo e parando o carro.

### MENORES

- **TLV7031, máximo absoluto das entradas: 7 V** (p. 6). As entradas só têm grampo para V−. Se o FET de cima do 3,3 V ou do 5,3 V entrar em curto (24 V no trilho) e o crowbar falhar, os nós chegam a 8,7–15,9 V. É falha dupla, mas um grampo resolve.
- **LM4040, pino 3:** o símbolo do KiCad não tem esse pino, então ele fica solto. A TI recomenda ligá-lo ao anodo quando há ruído de chaveamento (Rev. N, p. 4).
- **LM4040AIM3-2.0:** a tolerância de 0,1 % só vale a 25 °C. De −40 a 85 °C é de ±15 mV, ou 0,73 % (p. 7). Somando o offset do comparador (±8 mV) e os resistores, cada limiar varia cerca de ±1,3 %. Exemplo: crowbar do 5,3 V entre 5,58 e 5,73 V, contra a decisão 4 do `12-decisoes.md` (5,60–5,70 V). A ordem 3,51 < 3,62 V se mantém, porque a referência é a mesma para os dois.
- **CD4013, LATCH_Q sobrecarregado:** R83 = 1 kΩ + LED. A 4013 só garante 0,51 mA a 4,6 V e 1,6 mA a 2,5 V (p. 6). A saída cai para cerca de 3 V (DEDUÇÃO). Os AO3400A ainda ligam (VGS(th) ≤ 1,45 V, p. 2), mas fora de especificação. Correção: R83 de 10 kΩ ou LED acionado por um transistor.
- **TPS3808, atraso:** 330 nF dá 1,89 s típicos (fórmula da p. 11). Pela linha de 180 nF (0,62–1,44 s, p. 7), a faixa proporcional é de cerca de 1,1 a 2,6 s. O README diz "mínimo ~1,9 s". O correto é "típico 1,9 s, mínimo cerca de 1,1 s", ainda acima do 1,03 s do doc 06.
- **No desligamento total**, o AUX5 cai depois dos trilhos. Abaixo de cerca de 2 V, o VREF acompanha o AUX5, e um trilho ainda carregado (na bancada, sem carga) pode virar um comparador. Com S = R = 1, a 4013 dá Q = 1 (tabela da p. 10) e o LED vermelho pisca. É inofensivo, mas convém saber no teste.
- **TLV7031 na compra:** existe a variante "S", com outra pinagem (p. 3). Comprar TLV7031DBV, nunca TLV7031SDBV.
- **D1 SMBJ33A:** está desenhado com o símbolo bidirecional (`D_TVS`), mas a peça "A" é unidirecional. O pad 1 (catodo no D_SMB) recebeu o VIN_F, o que está certo. Conferir a serigrafia.
- **Decisão 11 do `12-decisoes.md`** (trava na primeira sobrecorrente e descarga em todo desligamento): não está implementada. O README admite a parte da sobrecorrente.

### O que foi conferido e está certo (FATO)

- **Pinagem dos símbolos contra o datasheet:**
  - LTC4365DDB (Rev. B, p. 2)
  - LM5060MM (Rev. H, p. 3)
  - TLV7031DBV (Rev. J, p. 3)
  - TPS3808DBV (Rev. N, p. 4)
  - CD4013B (Rev. E, p. 3)
  - LM4040 pinos 1 e 2 (Rev. N, p. 4)
  - TIC106 K-A-G (p. 1)
  - LM2936 SOT-223 (Rev. O, p. 3)
  - AO3400A (G-S-D pelo símbolo; a figura do datasheet não saiu legível no texto, NÃO VERIFICADO)
- **Divisores do LTC4365** (p. 4, 500 mV ± 7,5 mV e histerese de 25 mV):
  - UV: desliga em 20,06 V (19,8–20,4 V) e religa em 21,1 V.
  - OV: desliga em 28,1 V (27,7–28,5 V) e religa em 26,7 V.
  - Os números do README estão certos.
- **Limiares dos comparadores** (conta do README conferida): PG 3,095 / 4,915 V; OV 3,512 V; CB 3,621 / 5,652 V; OV 13,29 / 26,01 V. A polaridade está certa (saída alta quando o divisor passa do VREF).
- **Corrente da referência:** cerca de 0,6 mA, acima do mínimo de 60–65 µA (p. 7).
- **Partida:** o TLV7031 segura a saída em baixo enquanto a alimentação está abaixo de 1,6 V (p. 17), e a 4013 fica em reset durante o POR. Não há falso disparo na partida.
- **Q40 (inversor do reset):** a polaridade está certa.
- **Prioridade S sobre R na 4013:** uma falha durante o reset continua cortando a entrada (p. 10).
- **Unidade B da 4013:** as entradas não usadas estão aterradas.
- **Brown-out da HRP acima de cerca de 5,4 V:** o AUX5 se mantém e a trava não se apaga.

## O que isso muda para a CAMP (ações)

1. **Não fazer layout antes de corrigir o C1 e o C2.** Depois da correção, rodar uma checagem automática de pino × pad: para cada peça, comparar o nome do pino do símbolo com o pad do footprint e com a tabela do datasheet. O ERC do KiCad não pega esse tipo de erro. Aplicar também aos blocos B, C e I (PowerPAK e BZX84).
2. **Bloco A:**
   - C5 com ESR na janela, ou cerâmico + resistor série; footprint SOT-223 no U2.
   - A trava e o reset também puxam o pino OV do LTC4365 (corte rápido).
   - D20 trocado por um MOSFET com gate = RST_LATCH.
3. **Bloco H:**
   - TPS3808G01 com divisor (no lugar do G50).
   - Q45 de 60 V.
   - R83 de 10 kΩ ou LED com transistor.
   - Trava ligada também aos EN dos conversores e do LM5060.
4. **Blocos F e G:**
   - R70 e R72 de 1 kΩ.
   - Comparador lento para o 5,3 V.
   - Capacitores de filtro nos divisores.
   - Pino 3 do LM4040 no GND.
5. **Bloco E:** ligar o nPGD a um LED ou ao FAULT; recalcular R40 e C41 depois de medir o pico e a regeneração dos motores.
6. **Testes de bancada antes de ligar no scanner:**
   - Com uma fonte de bancada em cada trilho, subir a tensão até cada limiar e conferir LED vermelho, SHDN baixo, VBUS caindo e descargas ligadas.
   - Testar o RESTART com o osciloscópio no GATE_IN (o tempo desligado deve ficar acima de cerca de 1 s).
   - Medir o AUX5 no osciloscópio para ver se oscila.
7. Atualizar o README nos pontos: histerese interna existe; limiar do LM5060 de 35–63 mV; atraso "típico" de 1,9 s; tolerância da referência sobre a temperatura.

## Fontes

- **Arquivos do projeto:** `design/psu-v2/kicad/README.md`, `gen.py`, `psu-v2.net`, `psu-v2-bom.csv`, `psu-v2.pdf` (páginas 2 e 6 a 9); `design/psu-v2/12-decisoes.md` e `06-sequencing-reset-protection.md` (requisitos).
- **Bibliotecas KiCad:** `/usr/share/kicad/symbols` e `/usr/share/kicad/footprints` (TDSON-8-1, SOT-23).
- **LTC4365 Rev. B (Analog Devices):** pinagem e máximos na p. 2; faixa de operação, gate e tempos de desligamento na p. 3; UV/OV e SHDN na p. 4. https://www.analog.com/media/en/technical-documentation/data-sheets/LTC4365.pdf
- **LM5060 Rev. H (TI):** funções dos pinos na p. 3; máximos na p. 4; SENSE e offset na p. 5; OVP, UVLO, EN e gate na p. 6; TIMER na p. 7; comportamento na partida na p. 14; limiar de VDS na p. 19; fórmulas do timer na p. 20; fórmula do UVLO com corrente interna na p. 23. https://www.ti.com/lit/ds/symlink/lm5060.pdf
- **TLV703x/704x Rev. J (TI):** pinos na p. 3; máximos na p. 6; histerese, offset, VOH, curto, atraso e tON na p. 8; POR na p. 17; entradas na p. 18. https://www.ti.com/lit/ds/symlink/tlv7031.pdf
- **TPS3808 Rev. N (TI):** limiar do G50 na p. 3; pinos na p. 4; VOL, VIT, histerese e VPOR na p. 6; atrasos na p. 7; fórmula do CT na p. 11. https://www.ti.com/lit/ds/symlink/tps3808.pdf
- **LM4040-N Rev. N (TI):** pinos na p. 4; versão de 2,048 V (A/B) na p. 7. https://www.ti.com/lit/ds/symlink/lm4040-n.pdf
- **CD4013B Rev. E (TI):** pinos na p. 3; largura de set/reset na p. 4; IOH na p. 6; VIH/VIL na p. 7; tabela de funções na p. 10. https://www.ti.com/lit/ds/symlink/cd4013b.pdf
- **LM2936 Rev. O (TI):** faixa de entrada na p. 1; máximos na p. 4; saída de 5 V e ESR na p. 7. https://www.ti.com/lit/ds/symlink/lm2936.pdf
- **BAT54 (Nexperia, 1/jul/2022):** pinagem na p. 2; VF na p. 4. https://assets.nexperia.com/documents/data-sheet/BAT54.pdf
- **AO3400A (AOS):** máximos na p. 1; características na p. 2. https://www.aosmd.com/res/datasheets/AO3400A.pdf
- **TIC106 (Power Innovations, rev. mar/1997; cópia em distribuidor, não é o PDF atual da Bourns):** pinagem e máximos na p. 1; IGT, VGT, IH e VTM na p. 2; curvas de gate na p. 5. https://www.dena-de.com/uploads/shop/recursos/TIC106.pdf
- **Não lidos (os pontos que dependem deles estão marcados NÃO VERIFICADO):** BSC014N06NS, BSZ100N06LS3, SMBJ33A, HRP-150-24.
