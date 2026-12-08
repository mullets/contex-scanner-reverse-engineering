# 06 — Malha de realimentação da PPQ-1003D: optos U1/U2, SHR1, LM358 (U5), envelhecimento, testes, compras e reajuste

Data: 2026-12-08 (escrito na noite de 07/12). Escopo: fonte Mean Well PPQ-1003D (placa PPQ-1003-R4) do HP Designjet 815mfp / Contex GB67M do Rafael, já recapeada.
Base: relatórios `research/psu/01`, `04`, `06`, `11`, `12`, `14`, `15`; registro de testes de 07/12 (`docs/pt-BR/hp815mfp-registro-de-testes.md`); fotos `hardware/photos/psu-crops/feedback-area_U1-U2-optos_U5_SHR1_isolation-slot.jpg` e `U5_LM358P_marking.jpg` (abertas e ampliadas com PIL); buscas novas na web (lista no fim).

Rótulos: **[fato, foto]** visto nas nossas fotos · **[fato, medido]** medido pelo Rafael · **[fato, fonte]** lido em datasheet/manual (link) · **[relato]** fórum, placa irmã, não a nossa · **[dedução]** raciocínio meu · **[não verificado]**.

> **ALTA TENSÃO.** Na metade de cima da foto (lado do R19, do FAN4803, do SCR1 e do capacitor grande) tudo está ligado à rede e o capacitor principal chega perto de 400 V CC. Ele pode ficar carregado por minutos depois de desligar. Os pinos dos optos do lado do primário também estão nesse potencial. Regras deste arquivo: (1) medição com a fonte ligada **só no secundário**, garra de terra no COM das saídas; (2) para soldar, dessoldar ou medir resistência: tomada desligada, esperar, **medir o capacitor principal com o multímetro (abaixo de 5 V) antes de encostar**; (3) nunca prender a garra do osciloscópio no primário; o DSO152 e o ESP32 **não** são isolados para isso; (4) não ligar os dois dissipadores entre si.

---

## Resumo (10 linhas)

1. **Quem é regulado:** a malha principal (FAN4803 pelo opto) regula o **5 V** (trimpot SVR1, alvo do manual 5,3 V na fonte). O **3,3 V** é um pós-regulador mag-amp (L4) com controle próprio (SVR2). 12 V e 24 V só seguem o transformador. [fato, fonte + dedução]
2. **U5 (LM358P) quase certamente é amplificador de erro, não OVP nem "power good".** Os dois amp-ops têm cada um um capacitor de filme de compensação ao lado (C33 e C57) [fato, foto], o que é típico de amplificador linear. Na placa irmã, um 358 aciona o LED do opto de realimentação [relato]. A fonte não tem saída de "power good" (o CN2/CN3 só tem trilhos e COM) [fato, fonte]. A OVP na irmã é feita por zeners direto no segundo opto + BT169D [relato].
3. **SHR1 não parece resistor shunt.** Na foto, o rótulo SHR1 fica colado a um corpo **TO-92 de três terminais** dentro do grupo de controle [fato, foto]. Um shunt de corrente para 10–15 A seria um fio grosso ou uma peça de potência no caminho da corrente, não um TO-92 entre o amp-op e os optos [dedução]. Leitura mais provável: **SHunt Regulator = referência tipo TL431** [dedução]. Isso se confirma em 1 minuto com o multímetro (seção 4).
4. **Opto envelhecido quase não muda a tensão de saída.** Com amp-op (ganho CC enorme) na frente, a tensão fica presa à referência e ao divisor. Uma queda de CTR só aparece como (a) LED pedindo mais corrente, (b) malha mais lenta e mais sobressinal na partida, e (c) perda total da regulação quando o amp-op satura. [dedução, base nos relatórios 06/14]
5. **Por que o 5 V está "alto":** as leituras na IMDB (5,17–5,32 V; R34 5,35 V) cabem num **SVR1 no topo da janela** (R34 deveria ser ≤ 5,3 V) somado à tolerância do multímetro e à pouca queda num cartão pouco carregado. Os dois trilhos oscilavam **juntos** e pararam ao aterrar a IMDB: isso é terra, não malha. Não é assinatura de opto ou TL431 ruim. [fato, medido + dedução]
6. **A malha é suspeita fraca para o sintoma "replugar o J18 faz partir".** Uma trava de OVP só solta tirando a rede; replugar o lado CC não solta. O sintoma aponta mais para carga mínima / reset da placa (relatório 14). [dedução]
7. **Testes baratos e seguros:** opto fora da placa (5 V USB + 680 Ω no LED, 100 Ω no coletor, CTR = IC/IF); TL431 com bateria de 9 V e 1 kΩ (2,47–2,52 V no grau A); LM358 como seguidor de tensão numa protoboard; **na placa, só no secundário**: entradas do amp-op iguais e saída no meio = malha fechada.
8. **Compras (Mouser Brasil, 07/12):** se o original for **PC123** (irmã): mesmo rank (PC123X**2**YSZ1B = rank M) está sem estoque até 2027; alternativa direta **Sharp PC817X2NSZ9F** (rank B, 130–260 %, 19.508 un., US$ 0,33) ou **PC817X3NSZ9F** (rank C). TL431: **TI TL431ACLP** (1 %, TO-92, 2.710 un., US$ 1,16) ou **TL431ACLPR** em fita (US$ 0,21). LM358: **TI LM358P** só se uma medição mostrar defeito.
9. **Antes de comprar, ler a marcação** de U1, U2 e SHR1 (luz rasante). Se o opto for "M" de PC123, o equivalente é o "B" do PC817; letras de famílias diferentes não significam a mesma faixa.
10. **Reajuste depois:** com carga mínima (2,5 Ω no 5 V), SVR1 para **≈5,22–5,25 V no CN2**, conferir na IMDB (+5,0V_D1 ≤ 5,2 V, R34 ≤ 5,3 V) e na câmera (C46 ≥ 5,1 V); depois SVR2 para 3,30 V; capturar 10 partidas no DSO152 e conferir que nada passa de 5,75 V / 3,6 V.

---

## 1. O que as fotos mostram da área de realimentação

Foto: `feedback-area_U1-U2-optos_U5_SHR1_isolation-slot.jpg` (girada para a posição normal; ampliações em /tmp na sessão).

| Item | O que se vê | Rótulo |
|---|---|---|
| U1, U2 | Dois optos DIP-4 lado a lado. Uma faixa marrom (o rasgo fresado de isolação) passa **sob** os corpos. A fileira de cima de terminais vai para o lado do R19 (primário); a de baixo para R86/R57/U5 (secundário). A impressão no topo **não é legível** nem com contraste forçado. | [fato, foto] |
| Lado do LED | A fileira de baixo (secundário) deve ser a do LED, pinos 1 (anodo) e 2 (catodo), porque o LED sempre fica no lado que mede a saída. Confirmar com teste de diodo. | [dedução] |
| U5 | DIP-8, logotipo TI, "LM358P", linha de lote termina em "…A0BRG"; marca do pino 1 no canto de cima à esquerda na foto girada. | [fato, foto] |
| Capacitores de filme | **C33** (verde, ao lado esquerdo do U5, perto de R64/R63) e **C57** (verde, ao lado direito, perto de R65). Há um terceiro filme verde abaixo do C57. | [fato, foto] |
| Resistores do grupo | R86, R57 (logo abaixo dos LEDs de U1), R64, R63, R69 (posição vazia ou componente claro), R68, R66, R67 (acima do U5), R65, R60, R61, R58. Valores (cores) não legíveis com segurança. | [fato, foto] |
| SHR1 | Rótulo "SHR1" à esquerda de um corpo **TO-92 preto** com a face arredondada para a câmera; C41 ao lado; dois eletrolíticos pequenos acima; um resistor de corpo marrom abaixo. | [fato, foto] |
| Zeners / diodos | Diodos de vidro com faixa vermelha à direita do R65 (canto superior direito do recorte). | [fato, foto] |

Leitura do grupo [dedução]: um TO-92 de referência + um amp-op duplo com dois capacitores de compensação + dois optos + zeners é o conjunto que uma fonte precisa para: malha principal de 5 V, controle do mag-amp de 3,3 V e OVP por zener. Um comparador de OVP ou de "power good" normalmente não leva capacitor de compensação de dezenas a centenas de nF; um amplificador de erro leva.

## 2. Mapa da malha (o que regula o quê)

### 2.1 Fatos que sustentam o mapa

| Fato | Rótulo / fonte |
|---|---|
| Diagrama de blocos: "+5V ADJ" e "+3.3V ADJ"; bloco "MA & CONTROL" antes do retificador do 3,3 V; um circuito de detecção no 3,3 V/5 V aciona um opto; um bloco "O.V.P." aciona um segundo opto. | [fato, fonte] relatórios 01 e 14, spec Mean Well https://media.onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf |
| Manual Contex 3.3: SVR1 = 5,3 V, SVR2 = 3,3 V; 5 V no máximo 5,3 V na fonte e no mínimo 5,1 V na câmera. | [fato, fonte] relatório 04 |
| FAN4803, pino 5 (VDC): entrada de realimentação do PWM, normalmente no coletor do opto; internamente 26 kΩ para 5 V e 40 kΩ para o terra; PWM em modo corrente de pico. | [fato, fonte] datasheet Fairchild https://www.mouser.co.uk/ds/2/308/FAN4803-1122286.pdf (relatório 06) |
| Placa irmã PPQ-1003-R4: 3,3 V tirado do enrolamento do 5 V, controlado por TL431 + PNP 2SA1020; amp-op duplo "6358" aciona o LED de um PC123S; segundo opto alimentado pelos trilhos de 3,3 V e 5 V por zeners de 3,6 V e 5,4 V, dispara um BT169D no primário; resistores de carga de 27/51/270 Ω. | [relato] elforum.info, relatório 11 seção D1 |
| Conectores: CN2 = +5 V (1–3), +12 V (4), +24 V (5); CN3 = +3,3 V (1–3), COM (4–8). **Não há pino de "power good" nem de sinal.** | [fato, fonte] relatório 01 |

### 2.2 Mapa provável

```
 SECUNDÁRIO (medir à vontade, terra no COM)            | rasgo |  PRIMÁRIO (ALTA TENSÃO)
                                                       |       |
 +5 V ──[divisor + SVR1]──> U5 metade A (erro 5 V) ──> LED U1 ═╪══> transistor U1 ──> FAN4803 pino 5 (VDC)
            ^ referência 2,5 V (SHR1?)   C33/C57 = compensação |       |
 +3,3 V ─[divisor + SVR2]─> controle do mag-amp (TL431/PNP ou   |       |
                            U5 metade B) ──> reset de L4        |       |
 +3,3 V ─ZD 3,6 V─┐                                            |       |
 +5 V ───ZD 5,4 V─┴──────────────────────────────────> LED U2 ═╪══> transistor U2 ──> gate do SCR1 (BT169D)
                                                                       → trava o FAN4803 até tirar a rede
```

[dedução] O desenho combina o diagrama de blocos, a placa irmã e a nossa foto. Pontos em aberto:

- **Quem é U1 e quem é U2** (realimentação ou OVP) não dá para saber pela foto. Pista fraca: R86/R57 ficam logo abaixo do U1 e do lado esquerdo do U5 (metade A, pinos 1–3). [dedução]
- **Papel exato do SHR1**, três hipóteses:
  - **H1 (mais provável):** referência fixa de 2,5 V (catodo ligado ao REF) para as duas metades do LM358. Isso explica um TO-92 colado ao amp-op, longe do L4.
  - **H2:** TL431 do controle do mag-amp de 3,3 V, como na irmã. Contra: na nossa foto o controle do mag-amp parece estar junto ao L4 (TO-92 perto de D21/D22/R77, relatório 15), não aqui.
  - **H3:** TL431 da malha de 5 V acionando o LED direto, e o LM358 fazendo outra coisa (limite de corrente). Contra: a irmã descreve o amp-op acionando o LED.
- **Teste que decide (fonte desligada e descarregada, só continuidade no secundário):** seguir o catodo do SHR1. Se vai a um pino de entrada não inversora do U5 (3 ou 5) → H1. Se vai à base do PNP perto do L4 → H2. Se vai ao catodo do LED de um opto → H3.
- **Limite de corrente:** a ficha diz "corrente constante" nas revisões novas e "hiccup" na antiga [fato, fonte, relatório 01]. O FAN4803 já limita a corrente pico a pico no primário (ILIMIT), o que basta para isso [fato, fonte; dedução]. Não há evidência de shunt no secundário. Se existir, deve estar no retorno de COM, com trilha larga, e não no grupo de controle.
- **Ponderação 3,3 V + 5 V:** o diagrama desenha a detecção nos dois trilhos. Se a malha principal medir uma soma ponderada, um 3,3 V baixo empurra o 5 V para cima. As leituras de 07/12 subiam e desciam **juntas** (mesma amplitude, ~130 mV) [fato, medido], o que não combina com ponderação (os trilhos andariam em sentidos opostos) e combina com variação de terra. [dedução]

## 3. Envelhecimento do opto (CTR caindo): o que muda na regulação e na partida

### 3.1 Quanto o CTR cai

- Fabricantes projetam **5 a 20 % de perda em 10–25 anos** com poucos mA e temperatura moderada; a Toshiba usa 50 % como margem conservadora. A perda vem do LED. [fato, fonte] relatório 06 (Broadcom AV02-3401EN, Würth ANO006, Vishay AN45, Toshiba).
- Não achei caso documentado em que trocar um opto com CTR baixo medido tenha curado partida intermitente. O caso mais parecido foi **solda ruim no opto**. [relato] relatório 06, seção 10.

### 3.2 Efeito na regulação estática (DC)

- Com um amplificador de erro de ganho alto (LM358 ou TL431), a tensão de saída é fixada pela referência e pelo divisor. Se o CTR cai pela metade, o amp-op simplesmente põe o dobro de corrente no LED. **A tensão de saída não muda** enquanto o amp-op tiver folga. [dedução, base: TND381 e Brian King/TI no relatório 06]
- Conta grosseira de folga [dedução, com os números internos do FAN4803 do relatório 06]: o pino VDC visto de fora é ~3,0 V atrás de ~15,8 kΩ (26 kΩ ∥ 40 kΩ). Para levar o pino perto de 1,2 V (ciclo mínimo) o transistor do opto precisa drenar ~0,12 mA, mais o que puxarem resistores externos que não vemos. Mesmo com CTR de 30 % isso pede ~0,4 mA no LED. Ou seja: só uma peça muito degradada, ou um pull-up externo forte, faria a regulação estática falhar.
- Quando falha, a assinatura é clara: o amp-op vai para o trilho (saída no máximo), a saída sobe até haver LED suficiente ou até a OVP travar. Isso é **descontrole**, não 0,1 V a mais. [dedução]

### 3.3 Efeito dinâmico e na partida

- O CTR multiplica o ganho da malha: menos CTR = malha mais lenta e, em geral, mais amortecida; mais CTR (troca por rank mais alto) = malha mais rápida e menos margem de fase. Uma queda de 120 % para 30 % divide a frequência de cruzamento por quatro no exemplo de Basso. [fato, fonte] relatório 06 (Basso 2009, Falco/Würth, TND381).
- **Partida:** antes do secundário existir, o LM358 está sem alimentação e o LED apagado. O FAN4803 vê VDC alto e dá ciclo máximo. As saídas sobem até o amp-op acordar e excursionar até o nível que acende o LED. Com CTR menor, esse nível é mais alto e demora mais → **mais sobressinal**. Na partida, as entradas do LM358 podem ficar fora da faixa de modo comum enquanto o V+ sobe, e a fase da saída fica indefinida por um instante. [fato, fonte: datasheet TI LM358 no relatório 14] [dedução para o efeito]
- Margens até a OVP: 5 V em 5,3 V → 0,45 V até 5,75 V; em 5,5 V → só 0,25 V; 3,3 V → 0,3 V até 3,6 V. [fato, fonte + conta, relatório 14]
- **Porém** a OVP desta fonte trava no primário e só solta tirando a rede [fato, fonte]. O sintoma do Rafael ("replugar o J18 faz partir") não solta essa trava. Então sobressinal → OVP não explica as falhas em que a fonte segue com tensão; explicaria só falhas com **tudo em zero até tirar a tomada**. [dedução, mesma conclusão dos relatórios 07 e 14]

### 3.4 O que pode piorar a partida sem ser o opto

- Eletrolítico pequeno ligado à referência/amp-op (os dois perto do SHR1/C48): se ele faz soft-start da referência e secou, o sobressinal cresce. [fato, fonte: AN-14 Power Integrations e repairfaq no relatório 06] Eles entram no recap? **Conferir se foram trocados.**
- Solda fria no opto, no SHR1, no divisor ou no cursor dos trimpots. [relato] relatório 06.

## 4. SHR1: resistor shunt ou referência?

| Evidência | Aponta para | Rótulo |
|---|---|---|
| Corpo TO-92 preto ao lado do rótulo, face arredondada para a câmera | Semicondutor de 3 terminais (TL431/transistor) | [fato, foto] |
| Fica no grupo de controle entre os dissipadores, com amp-op, optos, zener e capacitores pequenos | Referência | [fato, foto; dedução] |
| A fonte entrega 10 A por trilho (15 A de pico na faixa de corrente) | Um shunt de corrente seria fio/fita grossa ou resistor de potência no caminho da saída | [fato, fonte; dedução] |
| Placa irmã cita um TL431 e nenhum shunt no secundário | Referência | [relato] |
| "SHR" não é designador padrão; não achei esquema Mean Well com "SHR1" na web | Nada decidido | [não verificado] |

**Teste de 1 minuto** (tomada fora, capacitor principal < 5 V, mas o SHR1 está no secundário):
1. Contar os terminais e ler a face plana com lanterna rasante pelo lado do transformador: "TL431", "431", "KA431", "AZ431", "TL431A", "V431"/"TV431" (TLV431) etc.
2. Multímetro em ohms entre os terminais: um shunt de corrente dá **menos de 0,1 Ω** e estaria ligado a trilhas largas de COM/saída. Um TL431 dá valores altos e assimétricos.
3. Fonte funcionando, com carga, **só no secundário**: tensão do pino central/REF contra o anodo. ~2,5 V = TL431; ~1,24 V = TLV431.

Se o SHR1 for mesmo um shunt (pouco provável), o LM358 provavelmente faz limite de corrente com ele, e tudo que está na seção 2 sobre a metade B muda. Por isso: confirmar antes de comprar.

## 5. Por que o 5 V estaria alto

Dados de 07/12 [fato, medido, registro de testes]: IMDB sem parafusos: +5,0V_D1 5,17–5,30 V, R34 5,20–5,32 V; aterrada: +5,0V_D1 = 5,32 V, R34 = 5,35 V, "bem mais estável". Manual [fato, fonte]: +5,0V_D1 = 5,2 V +0/−0,2; R34 (em cima) = 5,3 V +0/−0,2; SUC +5 V = 5,1 V +0,1/−0,2; câmera ≥ 5,1 V; fonte ≤ 5,3 V.

Causas, em ordem de probabilidade [dedução]:

1. **SVR1 no topo.** R34 a 5,35 V já passa os 5,3 V. Do conector da fonte até a IMDB a tensão só cai; então a fonte deve estar entre ~5,35 e 5,4 V. Lembrar que um post de 2024 registrou 5,5 V antes do ajuste [relato, relatório 11].
2. **Queda pequena entre R34 e +5,0V_D1.** O manual prevê ~0,1 V entre os dois pontos; medimos ~0,03 V. Se o elemento entre eles é resistivo, a queda depende da corrente da IMDB, que está baixa (sem login FireWire, IC3/J5 vazios).
3. **Tolerância do multímetro.** Um multímetro comum tem algo como ±(0,5 % + 2 dígitos), ou ±0,03–0,05 V a 5,3 V [não verificado para o modelo do Rafael]. Teste: medir um **TL431A novo** montado como na seção 6.2 (2,47–2,52 V garantidos); se o multímetro ler 2,55 V, ele lê ~1–2 % alto.
4. **Média de ripple no multímetro.** O multímetro mostra a média; ripple nunca foi medido. Não deixa a média alta por si só, mas esconde oscilação (precedente de 2,7 V "no multímetro" que era 1,8–4 V, relatório 14).
5. **Defeito na malha (opto, TL431, LM358).** Improvável para esse padrão: defeito de malha dá desvio grande ou descontrole, não +0,1 V estável. Uma referência que derivou 1–2 % daria uns 0,05–0,1 V, mas o SVR1 compensaria isso no ajuste.

A oscilação de ~130 mV que **sumiu ao aterrar a IMDB**, nos dois trilhos ao mesmo tempo, aponta para o terra da placa, não para a malha. [fato, medido; dedução]

## 6. Como testar cada peça

### 6.1 Optoacoplador (U1, U2)

**A. Na placa, fonte desligada e descarregada**
- Teste de diodo nos pinos do LED (fileira do secundário): ~1,0–1,2 V num sentido, aberto no outro. Prova só que a junção existe.
- Lado do transistor (fileira do primário; **só com a placa descarregada**): aberto nos dois sentidos com o LED apagado.

**B. Teste com dois multímetros (qualitativo, peça fora ou na placa descarregada)**
- Multímetro 1 em teste de diodo no LED (ponta vermelha no anodo, pino 1). A maioria dos multímetros injeta perto de 1 mA nesse modo [não verificado para o modelo do Rafael]; isso acende o LED.
- Multímetro 2 em ohms no transistor (vermelha no coletor, pino 4; preta no emissor, pino 3; conferir a polaridade do multímetro). Com o LED apagado: OL. Com o LED aceso: cai para kΩ. Não cai → transistor ou LED mortos.

**C. Medida de CTR (peça fora da placa)** [dedução, condições de teste da Sharp: IF = 5 mA, VCE = 5 V]
1. Fonte de 5 V (carregador USB ou o 5 V do ESP32 DevKit pelo USB).
2. LED: 5 V → **680 Ω** → pino 1; pino 2 → GND. IF ≈ (5 − 1,2)/680 ≈ 5,6 mA. Medir a tensão no 680 Ω e calcular o IF real.
3. Transistor: 5 V → **100 Ω** → pino 4; pino 3 → GND. IC = tensão no 100 Ω ÷ 100.
4. **CTR = IC/IF.** Faixas na condição da ficha: PC817 A 80–160 %, B 130–260 %, C 200–400 %, D 300–600 %; PC123 L 50–150 %, M 100–250 %, N 200–400 %, E 100–200 % [fato, fonte, relatórios 06/15 e datasheet PC123 Mouser]. Com o 100 Ω o VCE fica um pouco abaixo de 5 V; serve para comparar.
5. Repetir com **3,3 kΩ** no LED (~1 mA), que é perto de onde a malha trabalha. O CTR ali é menor; o que importa é comparar a peça velha com a nova nas mesmas condições.
6. Aquecer com secador e repetir: o CTR cai com a temperatura (fator ~0,75 a 70 °C, Toshiba) [fato, fonte, relatório 06].
7. Interpretação [dedução]: até 20–30 % abaixo de uma peça nova do mesmo rank = envelhecimento normal. Abaixo do mínimo do rank marcado = degradado. Variação "aos pulos" ao bater de leve = defeito.

Variante com ESP32 [dedução]: GPIO em 3,3 V → 330 Ω → LED (≈6,5 mA; dentro do que um GPIO aguenta). Coletor por 1 kΩ ao 3,3 V; ler o coletor com o multímetro (o ADC do ESP32 não é linear o bastante para medir CTR). O ESP32 serve para acender e apagar o LED em ciclos e ver se a peça falha de forma intermitente.

**D. Medida indireta do CTR na placa, com a fonte funcionando (só secundário)** [dedução]
- Medir a tensão no resistor em série com o LED do opto de realimentação (provável R86 ou R57) e calcular o IF com o valor do resistor (medido com a placa desligada).
- Fazer isso com a mesma carga antes e depois da troca. Como o primário pede a mesma corrente de coletor, **IF_novo/IF_velho ≈ CTR_velho/CTR_novo**. É a medida mais honesta do envelhecimento real, sem tocar no primário.

### 6.2 Referência (SHR1, se for TL431)

**Fora do circuito** [dedução, com a condição de teste do datasheet VKA = Vref]:
- Bateria de 9 V (ou 12 V) → **1 kΩ** → catodo; REF ligado ao catodo; anodo ao negativo. Corrente ≈ 6,5 mA (dentro de 1–100 mA).
- Esperado: TL431 sem letra 2,44–2,55 V; **A** 2,47–2,52 V; **B** 2,483–2,507 V [fato, fonte: datasheet TI https://www.ti.com/lit/gpn/tl431 e onsemi]. TLV431: usar 5 V e esperar ~1,24 V.
- Repetir com 10 kΩ (~0,6 mA): um TL431 bom ainda regula perto de 1 mA ou menos; se a tensão despencar, a peça está fraca.

**Pinagem (cuidado)** [fato, fonte]: no TO-92 da onsemi, pino 1 = REF, 2 = anodo, 3 = catodo (https://embedded.fel.cvut.cz/sites/default/files/procesory/Analogove_obvody/TL431_ser___ON_Semi.pdf). A TI avisa que a **numeração** do TO-92 dela difere do padrão da indústria e põe REF no pino 3 (https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/947638/tl431-pin-config-confirmation-for-to-92). [dedução] Fisicamente as peças são intercambiáveis, mas **não confie no número do pino**: antes de soldar, teste de diodo anodo→catodo (conduz ~0,6–0,7 V num sentido) e monte na mesma orientação da peça velha (face plana para o mesmo lado).

**Na placa, funcionando, só secundário:** REF em ~2,5 V e catodo entre ~2,5 V e o trilho = regulando. REF em 2,5 V com o catodo preso no trilho ou no fundo = referência ou o que ela aciona com problema. [fato, fonte: relatório 06]

### 6.3 LM358 (U5)

**Na placa, funcionando, com carga mínima, só secundário (é o teste mais útil)** [fato, fonte para a pinagem: 1 OUT1, 2 IN1−, 3 IN1+, 4 V−, 5 IN2+, 6 IN2−, 7 OUT2, 8 V+; https://www.ti.com/lit/gpn/lm358b]
1. Pino 8 contra o pino 4: a alimentação do amp-op (provavelmente do 12 V; anotar).
2. Pinos 2 e 3: devem estar **iguais (diferença de poucos mV)**. Idem pinos 5 e 6. Isso significa que aquela metade está regulando.
3. Pinos 1 e 7: devem estar no meio, longe dos trilhos (nem ~0 V, nem ~V+ − 1,5 V).
4. Leitura [dedução]: entradas diferentes + saída presa num trilho = malha perdida. Se a saída está no máximo (pedindo LED máximo) e a tensão de saída da fonte continua alta → opto, conexão do opto ou primário. Se a saída está no mínimo e a tensão continua baixa → falta de potência (carga mínima, primário), não a malha.
5. Anotar essas tensões numa partida boa; se um dia pegar uma partida ruim com a fonte ligada, comparar.

**Fora do circuito** [dedução]: protoboard, 9 V entre pinos 8 e 4. Cada metade como seguidor (saída ligada à entrada inversora; não inversora num potenciômetro de 10 kΩ entre 9 V e 0). A saída deve acompanhar de ~0 V até ~7,5 V. Com a entrada num TL431 (2,5 V), a saída deve ficar a poucos mV dele. Amp-op bipolar não "envelhece"; trocar só com medida ruim (relatório 15). Se for trocar, um soquete DIP-8 ajuda nos próximos testes.

### 6.4 Peças em volta (onde costuma estar o defeito de verdade)
- Os dois eletrolíticos pequenos perto do SHR1/C48: capacitância e ESR (foram trocados no recap?).
- Ressoldar opto, SHR1, divisor, trimpots e U5. Medir cada trimpot fora do circuito (um terminal levantado) girando devagar: a resistência deve variar sem saltos para "aberto".

## 7. O que comprar (códigos exatos, Brasil)

Regras: (1) **ler a marcação** de U1/U2/SHR1 antes; (2) mesma família e **mesma faixa de CTR**; (3) distribuidor autorizado (Mouser Brasil / DigiKey Brasil), num pedido só, junto com o resto; (4) trocar os dois optos pelo mesmo código (o de OVP é menos crítico, mas assim sobra igual de reserva).

Estoques e preços abaixo: **Mouser Brasil em 07/12/2026**, preço unitário em US$, impostos e frete na entrega (relatório 05).

### 7.1 Optoacopladores

Correspondência de ranks [fato, fonte: datasheet PC123 https://www.mouser.com/datasheet/2/365/PC123XxYSZ1B_e-1360258.pdf e PC817 https://static6.arrow.com/aropdfconversion/e1e3e3c308227505e5491e92cd8ba9ac78fd0e7c/sharp_pc817xxnsz2b_e.pdf]:
- PC123: dígito após "PC123X": **1 = L** (50–150 %), **2 = M** (100–250 %), **5 = N** (200–400 %), **8 = E** (100–200 %), **N = sem rank** (50–400 %). Sufixo **SZ** = furo passante normal; **FZ** = terminais largos (10,16 mm, só para placa com furos largos); **IP/UP** = SMD (não servem).
- PC817: dígito após "PC817X": **1 = A** (80–160 %), **2 = B** (130–260 %), **3 = C** (200–400 %), **4 = D** (300–600 %), **N** = sem rank.

| Se o original for… | Primeira escolha | Situação no Mouser BR (07/12) | Alternativa |
|---|---|---|---|
| PC123 rank **M** ("2") — o mais comum em realimentação | Sharp **PC123X2YSZ1B** | Sem estoque, 4.990 previstos para 03/06/2027 | Sharp **PC817X2NSZ9F** (rank B, 130–260 %): 19.508 un., US$ 0,33 |
| PC123 rank **N** ("5") | PC123X5Y**SZ**1B (não listado com estoque) | — | Sharp **PC817X3NSZ9F** (rank C, 200–400 %): 8.465 un., US$ 0,43 |
| PC123 rank **L** ("1") | PC123X1YSZ1B (não listado com estoque) | — | Sharp **PC817X1NSZ1B** (rank A): 3.569 un., US$ 0,83 |
| PC123 sem rank | **PC123XNYSZ1B** | 8.307 previstos para 11/03/2027 | Medir o CTR da peça velha (6.1-C) e escolher o rank do PC817 cuja faixa contém o valor de uma peça sã |
| PC817 / EL817 / LTV-817 com letra | Sharp PC817X**(mesmo dígito)**NSZ9F | ver acima | Lite-On **LTV-817B** / Everlight **EL817(B)**: VCEO de 35 V (Sharp é 80 V) [fato, fonte, relatório 15] |

Notas [dedução, salvo indicação]:
- PC123 e PC817 têm o mesmo DIP-4, pinagem (1 anodo, 2 catodo, 3 emissor, 4 coletor) e 5 kV de isolação [fato, fonte]. O PC123 é declarado de "isolação reforçada" com 0,4 mm de distância interna mínima [fato, fonte]; o datasheet do PC817 lido não traz esse número. Se a marcação for PC123 e der para esperar, o PC123 é a troca "igual". Se não, o PC817 Sharp do rank correspondente é a troca usual em reparo.
- **Não usar a versão FZ** (terminais largos) a menos que os furos da placa sejam largos; medir a distância entre fileiras (7,62 mm normal).
- Kits de "PC817/EL817" de marketplace (Shopee/Mercado Livre) vêm sem rank conhecido e com risco de falsificação. Para a realimentação, não. Para o teste de bancada, servem.
- Rank mais alto não é "melhor": sobe o ganho e come margem de fase (relatório 06).

### 7.2 Referência TL431 (se o SHR1 confirmar)

| Código | Descrição | Mouser BR 07/12 |
|---|---|---|
| **TI TL431ACLP** | 1 %, TO-92, embalagem avulsa (bulk), 0–70 °C | 2.710 un., US$ 1,16 |
| **TI TL431ACLPR** | Mesmo chip, em fita | 32.432 un., US$ 0,21 |
| TI TL431ACLPM | Mesmo chip, ammo | 7.146 un., US$ 0,31 |
| onsemi TL431ACLPRAG | 1 %, TO-92 | 5.354 un., US$ 0,34 |

- Grau igual ou melhor que o original (A = 1 %, B = 0,5 %). **Não** trocar TL431 por TLV431 nem por "432" (pinagem diferente). [fato, fonte, relatórios 06/15]
- Peças em fita podem vir com terminais dobrados; endireitar com cuidado ou preferir a avulsa (LP). [dedução]
- Comprar 3–5: uma para trocar, uma para o teste do multímetro (5.3), uma de reserva.

### 7.3 LM358
- **TI LM358P** (o mesmo da placa) ou LM2904P; qualquer LM358/LM258 DIP-8 genuíno serve (a irmã tinha HA17358A) [dedução, relatório 15]. Disponibilidade não conferida nesta sessão [não verificado]. Só trocar com medida ruim.

## 8. Troca segura (resumo)

1. Tomada fora; esperar; **capacitor principal < 5 V no multímetro**.
2. Fotografar a área; anotar marcação, orientação (pino 1) e posição dos trimpots (foto de cima com marca de caneta).
3. Dessoldar com malha/sugador sem forçar as ilhas; **não** deixar fluxo nem estanho atravessando o rasgo de isolação. Limpar com álcool isopropílico e conferir à luz que o rasgo está limpo.
4. Opto novo: LED (pinos 1–2) do lado do secundário, mesma orientação da peça velha. TL431: conferir anodo/catodo no teste de diodo antes.
5. **Não** mexer em resistores e capacitores da compensação (C33, C57, resistores do LED). Trocar só por valor idêntico. [fato, fonte, relatório 06]
6. Medir as peças velhas fora (seção 6) e guardar os números: eles dizem se a troca atacou um defeito real.

## 9. Reajuste das saídas depois da troca

Janela do 5 V que satisfaz o manual [fato, fonte: relatório 04 e registro de testes]: fonte ≤ 5,3 V; R34 da IMDB 5,1–5,3 V; +5,0V_D1 da IMDB 5,0–5,2 V; SUC 4,9–5,2 V; câmera ≥ 5,1 V. [dedução] Com a queda medida de ~0,03 V entre R34 e +5,0V_D1, o 5 V na fonte precisa ficar por volta de **5,20–5,25 V** para a IMDB ficar dentro e a câmera continuar ≥ 5,1 V. O "5,3 V" do manual é teto, não alvo.

Procedimento [dedução, sobre os relatórios 06 e 14]:

1. **Primeira energização sem o scanner.** Cargas no conector da fonte: 5 V → **2,5 Ω** (4 × 10 Ω 5 W em paralelo, ~11 W, sobre chapa metálica); 3,3 V → **3,3 Ω 10 W** (1 A); 12 V → **56 Ω 5 W**. Trimpots onde estavam.
2. Medir no conector (ponta preta no COM do CN3): 5 V, 3,3 V, 12 V, 24 V. Se algo passar de 5,6 V ou 3,5 V: desligar e investigar antes de girar trimpot.
3. **DSO152** no 5 V e no 3,3 V (terra no COM): procurar oscilação lenta ou 120 Hz; contar as oscilações num degrau de carga (tirar/pôr uma das quatro resistências de 10 Ω): nenhuma ou uma = bom; três ou mais = rank do opto errado ou capacitor de saída ruim (relatório 06, TI SLVA381). A banda do DSO152 é baixa para ver o ripple de 134 kHz com fidelidade [não verificado]; serve para 120 Hz, oscilações e partida.
4. **SVR1** em passos de 1/16 de volta até **5,22–5,25 V** no CN2. Olhar o 3,3 V ao mesmo tempo: se ele se mexe junto, a medição é ponderada; ajustar alternando.
5. **SVR2** até **3,30 V** no CN3. Se o SVR2 precisar ir perto do fim de curso: parar; é defeito no mag-amp (relatório 14, seção 2.7).
6. Tirar a carga de 2,5 Ω e ver quanto o 3,3 V e o 12 V se movem (teste de carga mínima, relatório 14, passo 2). Anotar.
7. **Com o scanner ligado**, medir na IMDB (+5,0V_D1 e R34, terra no GND_T1 **e** no chassi), na câmera (C46 da CBE) e +3,3V_A1. Corrigir o SVR1 dentro da janela acima.
8. 10 partidas a frio com o DSO152 em disparo único no 5 V e no 3,3 V: pico abaixo de 5,75 V e 3,6 V com folga; sem degrau na rampa.
9. Foto dos trimpots e uma gota de esmalte para travar.
10. Nunca testar a OVP girando trimpot para cima com o scanner ligado (o 3,3 V pode ir a 4,3 V antes de travar; máximo das FPGAs 4,6 V, relatório 14).

## 10. O que isso muda para a CAMP

1. **Não priorizar a troca dos optos/TL431 como cura** do "replugar o J18". Fazer primeiro o teste A-B-A da carga mínima (relatório 14) e medir corrente/ripple.
2. **Abaixar o SVR1** para ~5,22–5,25 V na fonte, com carga mínima, e conferir na IMDB e na câmera. Resolve o "5 V alto" sem trocar peça.
3. Na próxima abertura: foto com **luz rasante** de U1, U2 e SHR1; teste de 1 minuto do SHR1; seguir o catodo do SHR1 até U5/PNP/LED (decide H1/H2/H3); anotar as tensões dos pinos do U5 funcionando.
4. Se os optos forem trocados, medir os velhos (CTR) e usar a medida indireta 6.1-D antes/depois.
5. Pedido consolidado no Mouser Brasil: 2 optos no rank certo (PC817X2NSZ9F se o original for PC123 "M") + 3–5 TL431ACLP + capacitores pendentes.

## Lacunas

- Marcação de U1, U2 e SHR1 continua ilegível; nenhum código acima deve ser comprado antes de ler as peças.
- Nenhum esquema da PPQ-1003D. O mapa da seção 2 é dedução sobre foto + diagrama de blocos + uma placa irmã.
- Valores dos resistores do grupo (R57, R86, R60–R69) não lidos; sem eles não dá para calcular a corrente do LED nem o divisor.
- Disponibilidade de LM358P no Mouser BR e de PC817 com rank em lojas físicas brasileiras não conferida.
- A banda do DSO152 e a corrente do modo diodo do multímetro do Rafael não foram conferidas.

## Fontes desta rodada (novas)

- Datasheet Sharp PC123 (ranks, sufixos SZ/FZ/IP/UP, isolação): https://www.mouser.com/datasheet/2/365/PC123XxYSZ1B_e-1360258.pdf
- Datasheet Sharp PC817XxNSZ2B (dígito = rank A/B/C/D, VCEO 80 V): https://static6.arrow.com/aropdfconversion/e1e3e3c308227505e5491e92cd8ba9ac78fd0e7c/sharp_pc817xxnsz2b_e.pdf
- Mouser Brasil, busca PC123X (estoques e prazos 07/12): https://br.mouser.com/c/?q=PC123X
- Mouser Brasil, busca PC817X NSZ9F: https://br.mouser.com/c/?q=PC817X%20NSZ9F
- Mouser Brasil, busca TL431ACLPR: https://br.mouser.com/c/?q=TL431ACLPR
- DigiKey Brasil, PC817X2NSZ9F (ativo, DIP-4 7,62 mm, 80 V): https://www.digikey.com.br/en/products/detail/sharp-socle-technology/PC817X2NSZ9F/7942022
- onsemi TL431, pinagem TO-92 e Vref do grau A: https://embedded.fel.cvut.cz/sites/default/files/procesory/Analogove_obvody/TL431_ser___ON_Semi.pdf
- TI E2E, numeração do TO-92 do TL431 da TI fora do padrão: https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/947638/tl431-pin-config-confirmation-for-to-92
- Datasheet TI LM358B (pinagem): https://www.ti.com/lit/gpn/lm358b
- Busca por esquema Mean Well com designador "SHR1": nada encontrado (resultado negativo).
- Demais fatos: relatórios `research/psu/01, 04, 05, 06, 11, 12, 14, 15` e `docs/pt-BR/hp815mfp-registro-de-testes.md` (medições de 07/12).
