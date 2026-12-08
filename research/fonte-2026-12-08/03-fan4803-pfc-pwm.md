# 03 - FAN4803 na PPQ-1003D: pino a pino, partida, proteções, MOSFETs e como separar os quatro estados de falha

Data: 08/12/2026 (pesquisa feita em 07/12). Escopo: só o controlador FAN4803CP-2 e o que está pendurado nele (partida, VCC, PFC, PWM, MOSFETs, diodo do PFC, trava de OVP). Nada foi medido na nossa unidade. Este arquivo **complementa** `research/psu/02-fan4803-controller.md` e `research/psu/13-controller-startup-deep-dive.md`; não repete o que já está lá, a não ser quando é preciso para a tabela pino a pino.

Rótulos:
- **[fato]** = lido por mim no documento indicado (datasheet, nota de aplicação, guia de placa de avaliação) ou em arquivo do repositório que cita a fonte.
- **[relato]** = postagem de fórum; não confirmada.
- **[dedução]** = meu raciocínio ou minha conta a partir dos números lidos. Pode estar errado.

---

## 0. ALTA TENSÃO - ler antes de qualquer medição

- O lado do FAN4803 é o **primário**. O "terra" do CI (pino 2) é o negativo do capacitor principal, que fica **ligado à rede elétrica**. Não existe ponto seguro para encostar a mão nesse lado com a fonte ligada. [fato: datasheet e guia FEB107 mandam usar transformador isolador para ver formas de onda no circuito]
- O capacitor principal (Rubycon 100 µF, foto em `hardware/photos/psu-crops/`) chega a **~380-400 V** com o PFC funcionando e **continua carregado depois de tirar da tomada**. Antes de medir resistência ou soldar: tirar da tomada, esperar alguns minutos, medir a tensão no capacitor com o multímetro e descarregar com um resistor de 2 a 10 kΩ / 5 W segurado por alicate isolado (nunca curto direto com chave de fenda). Conferir de novo que está em 0 V. [fato: prática citada em `research/psu/13` §6; o valor do resistor é dedução]
- **Nunca** ligar a garra de terra de um osciloscópio alimentado pela rede ou pelo USB do PC num nó do primário: isso põe o primário em curto pelo terra e pode destruir a fonte, o osciloscópio e o PC. [fato: `research/psu/13` §6, artigo Digi-Key e EEVblog citados lá]
- **DSO152**: é a bateria (1000 mAh), 200 kHz, 2,5 MS/s; o fabricante anuncia medir até ±400 V. [fato: página do produto FNIRSI] Mesmo a bateria e com o cabo USB **desligado**, se a garra estiver no primário a carcaça e os botões ficam no potencial da rede. Só usar no primário com a fonte desligada (teste de injeção, §9.2) ou atrás de um transformador isolador, sem tocar no aparelho enquanto a fonte estiver ligada. [dedução]
- **ESP32**: nunca no primário. Só no secundário (saídas), com terra comum ao secundário.
- **Multímetro**: o caminho menos arriscado para olhar o VCC com a rede ligada é o multímetro a pilha, com pontas de garra presas **antes** de ligar a fonte, mãos fora da placa, leitura de longe, e só depois desligar e esperar a descarga para soltar as garras. Ainda assim é trabalho em alta tensão. [dedução]
- Ordem de preferência neste arquivo: (1) medições sem rede (resistência, diodo, injeção de 15 V); (2) medições no **secundário** com a rede ligada; (3) multímetro no primário com garras; (4) osciloscópio no primário só com transformador isolador.

---

## 1. Resumo (pt-BR)

- O FAN4803-2 liga PFC (67 kHz) e PWM (134 kHz) **juntos** quando o VCC passa de 12 V, e desliga tudo abaixo de 9,1 V. Não tem soft-start do PWM nem "PFC OK". [fato]
- Na PPQ-1003D o VCC vem de um **regulador de partida ativo** (15 kΩ + 2SC4242 + zener 13,6 V, ~13 V) e depois de um **enrolamento no indutor do PFC**. [relato do fórum romeno; confere com o datasheet]
- Conta importante: com rede de **127 V** o regulador de partida entrega só ~6-7 mA em média; o CI rodando com os dois MOSFETs pede ~10-15 mA. Então, em 127 V, **o CI só se sustenta se o enrolamento do PFC assumir**. Em 220 V a folga é maior. [dedução]
- O valor do VCC no pino 7 diz quem está alimentando o CI: ~13 V = só o regulador (PFC parado); ~14,5-15,5 V = enrolamento do PFC (PFC funcionando); ≥16 V = OVP do VCC (só o PFC para); dente de serra 12↔9 V = soluço de UVLO; preso abaixo de 11,5 V = nunca parte; ~1 V fixo = curto ou **trava do SCR**. [dedução a partir dos limiares do datasheet]
- O pino 5 (VDC) diz o que a malha pede: ~3 V = optoacoplador apagado (pede o máximo, PWM no limite de corrente); 1,3-2,5 V = regulando; abaixo de 1,2 V = PWM parado (saída alta demais ou alguém puxando o opto). A conta: pico no pino 6 ≈ VDC - 1,2 V. [fato: offset interno de 1,2 V; resto é dedução]
- A trava de OVP (BT169D) quase certamente **curto-circuita o VCC** (ou o nó do regulador), porque só assim ela se mantém com a rede ligada: o 15 kΩ fornece mais que os 5 mA de manutenção do SCR. [dedução; datasheet do BT169D: IH ≤ 5 mA]
- MOSFETs relatados: PFC **2SK1940** (600 V, 12 A), PWM **2SK2850** (900 V, 6 A, chave única). Limiar de portão até 3,5 V: o teste de "carregar o portão" com o multímetro pode falhar; usar uma bateria de 9 V. [fato: datasheets; relato para a identificação]
- Modos de falha relatados para o FAN4803: VCC em curto (CI morto), CI derrubando o VCC, falsificações chinesas que não funcionam, zener do VCC queimando, soquete com mau contato. Nenhum relato liga o FAN4803 a "parte, mas a carga não inicializa". [relato]
- **Ponto honesto:** na partida ruim do nosso scanner a fonte **está entregando 4,95 V** (`research/noite-2026-12-06/07`). Isso quer dizer que o FAN4803 **está rodando** nessa hora. As medições deste arquivo servem principalmente para **descartar** o controlador com poucas leituras, não para culpá-lo.

---

## 2. Fontes lidas nesta rodada

| ID | Documento | URL |
|---|---|---|
| D1 | Datasheet Fairchild/ON FAN4803 REV. 1.2.3 (lido inteiro, texto) | https://www.mouser.co.uk/ds/2/308/FAN4803-1122286.pdf |
| D2 | Guia da placa de avaliação Fairchild **FEB107-001** (240 W, FAN4803), lista de peças completa | https://news.eda365.com/device/download/2035158 |
| D3 | Nota de aplicação **AN-42043 / AN-75** "ML4803 240W Off-Line Power Supply with PFC" (Micro Linear, mar/1999; rev. 10/2000), texto extraído | https://manuals.plus/m/a0e886c29a929666c29fbe5ce57ad92b6a616d8a50fa52b96a08f24ef4d77d58 |
| D4 | Datasheet Fuji 2SK2850-01 | https://datasheet.octopart.com/2SK2850-01-Fuji-Electric-datasheet-182327836.pdf |
| D5 | Datasheet isc 2SK1940 (cópia de 2ª fonte; o original Fuji só foi visto como resumo: 600 V, 12 A, 125 W) | https://nalber.com/index.php?controller=attachment&id_attachment=669 ; https://www.alldatasheet.com/datasheet-pdf/pdf/60838/FUJI/2SK1940.html |
| D6 | Datasheet WeEn BT169D (só o trecho do resultado de busca: IH máx. 5 mA a VD = 12 V) | https://www.ween-semi.com/datasheet/BT169D.pdf |
| D7 | EEVblog, "Zodiac Tri Pool Chlorinator Repeated Zener Diode Failure" (2018-2022), página 1 lida | https://www.eevblog.com/forum/repair/zodiac-tri-pool-chlorinator-repeated-zener-diode-failure/ |
| D8 | Página do produto FNIRSI DSO-152 (trecho de busca) | https://www.fnirsi.com/products/dso-152 |
| R1 | Repositório: `research/psu/02`, `13`, `14`, `15`; `research/equivalentes-erros/07-europa-leste-turco.md`; `research/noite-2026-12-06/07-ppq-conserto.md` | local |

Sobre a "AN-42030" pedida: ela existe, mas é **"Theory and Application of the ML4821 Average Current Mode PFC Controller"** (outro CI); a nota de aplicação certa para o FAN4803/ML4803 é a **AN-42043** (D3). [fato: lista de referências da AN-8027 no resultado de busca; título da AN-42043 no guia D2]

---

## 3. O que se sabe da placa em volta do FAN4803

| Item | Na PPQ-1003D (nossa ou irmã) | Rótulo |
|---|---|---|
| CI | FAN4803 CP2, Fairchild, lote B26AD; soldas dos 8 pinos refeitas à mão com fluxo queimado | [fato: fotos, `research/psu/15`] |
| Partida | 15 kΩ da tensão retificada (antes do CR1) → 2SC4242 com zener 13,6 V na base → C11 (VCC) | [relato: elforum, placa PPQ-1003-R4] |
| Alimentação em funcionamento | enrolamento secundário do indutor do PFC (L2) | [relato] |
| Capacitores perto do VCC | 2 × 1 µF/50 V, 1 × 4,7 µF/50 V, 1 × 470 µF/25 V (no desenho da irmã); na nossa foto há um "47 µF -40+105 °C" ao lado de ZD1 (pode ser 4,7 µF) | [relato] / [fato parcial: foto] |
| MOSFET do PFC | Q5 = 2SK1940 | [relato] |
| MOSFET do PWM | Q3 = 2SK2850, **chave única** (forward de uma chave, dedução minha pelo "um MOSFET aciona o transformador") | [relato] |
| Trava de OVP | 2º optoacoplador (PC123) acionado por zeners de 3,6 V e 5,4 V dos trilhos de 3,3 V e 5 V; no primário dispara o tiristor BT169D (SCR1, colado ao FAN4803) | [relato] + [fato parcial: foto lê "?T169D"] |
| Realimentação | PC123 + TL431 + LM358 (U5) no secundário | [fato: foto do LM358P] / [relato] |
| Diodo do PFC | não identificado (há um TO-220 isolado ilegível perto do capacitor principal) | [fato: foto, ilegível] |
| Sensor de corrente do PWM e do PFC | não identificado; valores desconhecidos | - |

Conclusão prática [dedução]: os componentes externos "prováveis" na tabela da seção 4 vêm do **circuito de referência do fabricante** (D1 Fig. 12, D2, D3) e do relato da irmã. Os valores da Mean Well serão outros; usar como ordem de grandeza.

---

## 4. Pino a pino

Convenções: tensões em relação ao **pino 2 (GND do primário)**. "Partida" = do momento de ligar a rede até o VCC chegar a 12 V. "Funcionando" = depois da partida, com carga. Tensões médias lidas com multímetro DC em sinais chaveados são só indicativas.

### Pino 1 - PFC OUT (driver do MOSFET do PFC)

| Item | Conteúdo |
|---|---|
| Função | Saída totem-pole ±1 A de pico para o portão do MOSFET do boost. Mantida em nível baixo ativo abaixo do UVLO. [fato D1] PFC de **borda de ataque** (leading edge): o pulso desliga no relógio e liga quando a rampa cruza o sinal. [fato D1] |
| Externo provável | Resistor de portão (~10 a 36 Ω; D3 usa 36 Ω, recomendando **composição de carbono** porque o pico de potência no resistor passa de 6 W) e resistor de descarga portão-fonte (~10 kΩ); MOSFET 2SK1940. [fato D3 para valores do exemplo; relato para o MOSFET] |
| Níveis | Alto 13,5 V mín. / 14,2 V típ. com VCC = 15 V e 100 mA; baixo 0,8 V típ. com 100 mA; impedância 8 Ω típ. / 15 Ω máx.; subida/descida 50 ns em 1 nF. Tempo morto só no PFC: 0,3-0,65 µs. Ciclo máximo 90 % mín. / 95 % típ. [fato D1] |
| Frequência | 67 kHz (60-74,5 kHz) também na versão -2. [fato D1] |
| Antes do UVLO | 0 V (ativo baixo). [fato D1] |
| Logo após o UVLO | **Continua sem pulsos** por alguns ms: o VEAO começa alto e força ciclo zero (soft-start do PFC). Depois os pulsos crescem. [fato D1] |
| Funcionando | Pulsos de 67 kHz. Média DC no multímetro: depende do ciclo; em carga média/alta na rede de 127 V a ordem é alguns volts até ~10 V; com carga leve, perto de 0 V (pula pulsos). [dedução: ciclo do boost ≈ 1 - Vin/Vbus, valores não medidos] |
| DSO152 | 67 kHz é visível (≈37 amostras por período). Só com isolação ou no teste de injeção. [dedução] |
| Falha típica | Se o MOSFET do PFC entrar em curto, o dreno (400 V) pode chegar ao portão pela capacitância/rompimento e matar o pino 1 e o resistor de portão. Depois de qualquer MOSFET do PFC estourado: medir pino 1 → pino 2 com a fonte desligada e trocar o resistor de portão. [dedução, padrão comum em fontes] |

### Pino 2 - GND

| Item | Conteúdo |
|---|---|
| Função | Retorno de tudo. O datasheet chama um terra de baixa impedância de "crítico". [fato D1] |
| Externo provável | Ligação em estrela ao negativo do capacitor principal; os resistores-sensores do PFC e do PWM voltam por aí. D2: "estrelar" todos os retornos de 400 V no capacitor de saída do boost; o sensor de corrente **não é diferencial**, então di/dt na trilha entre o capacitor e o resistor-sensor bagunça a medição. [fato D2] |
| Tensão | 0 V por definição; é a referência das outras leituras. |
| Falha típica | Solda trincada / ilha levantada no pino 2 ou na trilha de retorno → ruído no ISENSE/ILIMIT, disparos falsos do limite de corrente, partida errática. A nossa placa tem soldas refeitas nesse CI. [dedução + fato: fotos] |

### Pino 3 - ISENSE (corrente do PFC, entrada negativa)

| Item | Conteúdo |
|---|---|
| Função | Lê a corrente do indutor do PFC por um resistor-sensor no retorno; sinal **negativo** em relação ao GND. Alimenta o limite pulso a pulso (dispara em **-1 V**: -0,9/-1/-1,15 V, atraso 150-300 ns) e a malha de corrente (ganho interno × 4, comparado com a rampa programada). Máx. absoluto -5 V a +1 V. [fato D1] |
| Externo provável | Resistor-sensor de baixo valor e alta potência (D2/D3: **0,15 Ω 3 W** de fio); filtro RC (D3: 1 kΩ + 8,2 nF); **rede de offset para carga leve** (D3 Fig. 7: C23 10 nF + diodo 1N4148 que deslocam o pulso de portão do PFC em 15 V, depois 20 k + 20 k + 1 µF que tiram a média; resultado: um offset que cresce quando o pulso do PFC encurta e força ciclo zero em carga leve). [fato D1/D3] |
| Limite de corrente | Pico ≈ 1 V / Rsense. Com 0,15 Ω, ~6,7 A. D3 escolhe Rsense para 120 % do pico calculado. [fato D3] |
| Antes do UVLO | ~0 V (sem corrente no indutor, só a corrente de carga do capacitor pela ponte, que não passa pelo MOSFET). [dedução] |
| Funcionando | Média negativa de dezenas a centenas de mV conforme a carga; picos até -1 V no limite. Em carga muito leve a média pode ficar perto de zero ou até um pouco positiva por causa do offset. [dedução] |
| Falha típica | Resistor-sensor aberto → o pino é puxado para fora da faixa e o PFC para ou se comporta mal; resistor-sensor que **subiu de valor** → o PFC limita cedo, o barramento cai sob carga (pior em 127 V). Capacitor do filtro com fuga → limite de corrente errado. [dedução] |

### Pino 4 - VEAO (amplificador de erro do PFC de um pino)

| Item | Conteúdo |
|---|---|
| Função | Um **dreno de corrente de 35 µA** (34-39 µA) que puxa corrente pelos resistores de programação vindos do barramento de ~400 V. Em regime fica em ~5 V (faixa 4-6 V). Acima de ~6,5 V a rampa interna é anulada e o PFC para (ciclo zero com VEAO > 7 V). [fato D1] |
| Externo provável | Resistores de programação: Rp = (Vbus - 5 V) / 35 µA ≈ **11,3 MΩ** para 400 V, sempre em vários resistores em série (D2: 2 × 5,62 MΩ 1 %). Compensação: ~330-390 kΩ em série com ~0,15 µF, mais ~15 nF em paralelo. Zener de grampo opcional de **7,0 a 7,4 V** para recuperar mais rápido. [fato D1/D2/D3] |
| Barramento | Vbus = 5 V + 35 µA × Rp. A tolerância do dreno (4 %) mais a dos resistores dá **377 a 426 V** no exemplo; por isso o capacitor é de 450 V. [fato D3] |
| Antes do UVLO | O dreno está **desligado**. O pino sobe pelos resistores vindos do barramento (que já está no pico da rede: ~180 V em 127 V, ~310 V em 220 V) até o grampo (zener de 7 V se existir, ou diodo interno para o VCC). Regra do fabricante: o VEAO **tem de chegar a 6 V antes do VCC chegar a 12 V**, senão o soft-start do PFC não é garantido. [fato D1; valores do pico da rede são dedução] |
| Logo após o UVLO | O dreno de 35 µA liga e descarrega a compensação. Com ~0,165 µF a descida é ~0,2 V/ms menos a corrente que entra pelos resistores (16 µA com barramento a 180 V) → de 7 V a 6 V em ~5-10 ms; o PFC começa a chavear e o barramento sobe em dezenas a centenas de ms. [dedução, conta minha] |
| Funcionando | **4 a 6 V**, típico 5 V. [fato D1] |
| Durante OVP do VCC | O dreno é desligado de novo; o pino sobe acima de 6,5 V; o PFC para; volta quando o VCC cai abaixo de 16,2 V. [fato D1] |
| Falha típica | Resistor de programação com cola condutiva ou envelhecido (lê **menos** no circuito) → barramento baixo (caso Corsair CX600 em `research/psu/13` C1); resistor aberto → VEAO sem caminho → fica alto → **PFC nunca liga** e o VCC fica só no regulador; capacitor de compensação com fuga → VEAO não sobe a 6 V antes da partida → PFC parte sem soft-start com sobrepico; zener do VEAO com fuga → mesmo efeito. [fato D1 para a regra; o resto dedução] |

### Pino 5 - VDC (realimentação do PWM)

| Item | Conteúdo |
|---|---|
| Função | Entrada da malha do PWM, ligada ao **coletor do optoacoplador**. Internamente: 26 kΩ para a referência de 5 V e 40 kΩ para o GND. O PWM desliga o pulso quando (rampa de corrente do pino 6 + **1,2 V**) passa do VDC. [fato D1] |
| Externo provável | Coletor do PC123 (realimentação), resistor série ~100 Ω, capacitor de filtro pequeno. [fato D1 Fig. 12 para 100 Ω; relato para PC123] |
| Opto apagado | 5 V × 40/66 ≈ **3,0 V**. Como 3,0 V > 1,2 V + 1,5 V = 2,7 V, o PWM fica no **limite pulso a pulso** (pino 6) e no ciclo máximo (47 % típ.). [dedução com os resistores do D1] |
| Antes do UVLO | Desconhecido se a referência de 5 V existe abaixo do UVLO; provavelmente ~0 V. [dedução, não documentado] |
| Logo após o UVLO | ~3 V (saídas ainda em zero, opto apagado) → PWM parte **no limite de corrente**, sem soft-start interno; quem suaviza é o lado secundário (rede RC em volta do TL431, se existir). [dedução + fato: ausência de soft-start do PWM, D1 e lista da Champion em `research/psu/02`] |
| Funcionando | Entre ~1,3 V (carga leve) e ~2,5 V (carga alta). Regra: **pico no pino 6 ≈ VDC - 1,2 V**. [dedução a partir do offset de 1,2 V] |
| Leituras de diagnóstico | VDC ≈ 3 V com saída baixa = malha pedindo tudo (opto apagado: falta de saída, TL431/opto aberto, ou PWM no limite). VDC < 1,2 V = **PWM parado de propósito** (opto saturado: saída acima do alvo, ou o LM358/proteção do secundário acendendo o LED do opto). [dedução] |
| Falha típica | Opto com CTR baixo → o VDC não desce o suficiente → saída sobe (pode disparar a OVP); opto em curto C-E → VDC ≈ 0 → nenhum pulso; capacitor do pino com fuga → VDC baixo → potência limitada. [dedução] |

### Pino 6 - ILIMIT (corrente do PWM)

| Item | Conteúdo |
|---|---|
| Função | Lê a corrente do primário do PWM (resistor ou transformador de corrente). Limite pulso a pulso em **1,5 V** (1,4-1,6 V; atraso 150-300 ns) e entrada do modo corrente de pico (com offset interno de 1,2 V). [fato D1] A AN-42043 usa 1,65 V nas contas. [fato D3] |
| Externo provável | Resistor-sensor no source do 2SK2850 (D1/D2: **0,75 Ω 3 W**), filtro RC (150 Ω + 2,2 nF ou 10 nF) até o pino. [fato D1/D2] |
| Limite | Ipico ≈ 1,5 V / Rsense; D3 dimensiona para 110 % da carga total incluindo corrente de magnetização. [fato D3] |
| Antes do UVLO | 0 V. |
| Logo após o UVLO | Rampas chegando a **1,5 V** em cada pulso (partida no limite, porque VDC ≈ 3 V). [dedução] |
| Funcionando | Rampas com pico de algumas centenas de mV (carga leve) a ~1,3 V (carga alta). Média no multímetro: poucas dezenas a centenas de mV, pouco útil. [dedução] |
| Falha típica | Resistor-sensor **subiu de valor** (comum em resistores de potência velhos) → limite cedo → a fonte não aguenta o surto de partida da carga, trilhos sobem devagar ou travam num degrau; resistor aberto → pino flutua alto → nenhum pulso útil; capacitor do filtro grande/com fuga → leitura atrasada, risco para o MOSFET. [dedução] |

### Pino 7 - VCC

| Item | Conteúdo |
|---|---|
| Função | Alimentação; liga em **12 V** (11,5-12,5), desliga em **9,1 V** (histerese 2,4-3,4 V); corrente de partida 0,2 mA típ. / 0,4 mA máx. (texto: 150 µA); em funcionamento 2,5 mA típ. / 4 mA máx. sem carga nas saídas (texto: 2 mA) **mais Qg × f de cada MOSFET**. OVP do VCC em **16,3 V** (15,5-16,8; texto: 16,2 V). Grampo interno 17,5 V (16,7-18,3) a no máximo **10 mA**. Máx. absoluto 18,3 V, 40 mA médio. Precisa de cerâmico de boa qualidade junto ao pino. [fato D1] |
| Externo provável (PPQ) | Regulador de partida 15 kΩ + 2SC4242 + zener 13,6 V; enrolamento auxiliar no indutor do PFC com retificação (D1 Fig. 12 usa bomba de carga: 2 × 1 µF + 2 × 1N4148); resistor série (~10 Ω no D1/D2); reservatório (470 µF/25 V na irmã; 1000 µF no D2); cerâmicos 1 µF + 10 nF no pino. [relato + fato D1/D2] |
| Antes do UVLO | Sobe em rampa pelo regulador de partida. Tempo até 12 V ≈ C × 12 V / I. Com 470 µF: **~0,9 s em 127 V** (I ≈ 6-7 mA) e **~0,45 s em 220 V** (I ≈ 12 mA). O datasheet da PPQ dá 800 ms de "setup". [dedução; 800 ms é fato de `research/psu/02` §10] |
| Logo após o UVLO | O consumo salta para ~10-15 mA (ver §7.3). Se o regulador não dá conta (127 V), o VCC **cai** até o enrolamento do PFC assumir. Com 470 µF e déficit de ~8 mA, a janela de 2,9 V dura ~170 ms; com o capacitor seco (47 µF efetivos), ~17 ms. [dedução] |
| Funcionando | Duas faixas possíveis: **~13 V** se só o regulador alimenta (PFC parado/pulando pulsos em carga leve) ou **~14,5-15,5 V** se o enrolamento do PFC alimenta (o exemplo do fabricante: 15 V ↔ 400 V no barramento). A irmã romena mediu **14,6 V estável**. [fato D1 para 15 V↔400 V; relato para 14,6 V; resto dedução] |
| Falha típica | Ver §8 e §9. Curto no CI (168 Ω pino 7-GND num CI morto contra 23 kΩ numa placa boa, relato FSP); capacitor reservatório seco; zener/transistor de partida fraco; caminho do enrolamento aberto. [relato + dedução] |

### Pino 8 - PWM OUT (driver do MOSFET principal)

| Item | Conteúdo |
|---|---|
| Função | Saída ±1 A para o portão do MOSFET do conversor; PWM de **borda de descida** em modo corrente de pico. Ativo baixo abaixo do UVLO. Ciclo máximo da versão -2: **0-41 % mín., 0-47 % típ., 0-50 % máx.** [fato D1] |
| Externo provável | Resistor de portão + resistor de descarga; MOSFET 2SK2850 em forward de uma chave (a placa de avaliação usa transformador de portão e duas chaves, a PPQ parece não usar). [fato D2; relato para a PPQ] |
| Frequência | **134 kHz** na versão -2 (2 × 67). Um CI -1 trocado por engano daria 67 kHz aqui. [fato D1] |
| Antes do UVLO | 0 V. |
| Logo após o UVLO | Pulsos imediatos, largos, cortados pelo limite de 1,5 V no pino 6 (VDC ≈ 3 V). [dedução] |
| Funcionando | Pulsos de 134 kHz; média DC ≈ ciclo × 14 V, no máximo ~6,6 V (47 %); em carga leve tipicamente 1-3 V. [dedução] |
| DSO152 | 134 kHz dá ~18 amostras por período: frequência e largura grosseira dão para ver; bordas não. [dedução com a especificação D8] |
| Falha típica | Igual ao pino 1 quando o 2SK2850 entra em curto. [dedução] |

---

## 5. Sequência de partida na PPQ-1003D (reconstruída)

Tudo [dedução] sobre os números [fato] do D1, salvo indicação. Valores para 127 V (São Paulo, rede usual) e 220 V.

| Fase | O que acontece | Pino 7 | Pinos 1 / 8 | Pino 4 | Barramento |
|---|---|---|---|---|---|
| 0. Liga a rede | Termistor (RTH1) limita o surto; o capacitor principal carrega pelo retificador até o pico da rede | 0 → sobe | 0 / 0 | sobe pelos resistores de programação | 0 → ~180 V (127) / ~310 V (220) |
| 1. Carga do VCC | 15 kΩ + 2SC4242 carregam o reservatório; o CI consome só 0,2 mA | rampa até 12 V em ~0,5-1 s | 0 / 0 | ~7 V (grampo) | pico da rede |
| 2. UVLO libera (12 V) | PFC e PWM habilitados juntos. PWM parte já, no limite de corrente, sobre o barramento **não elevado**. PFC fica parado enquanto o VEAO desce de ~7 V para 6 V | começa a cair (consumo 10-15 mA) | 0 / pulsos 134 kHz no limite | desce ~0,1-0,2 V/ms | pico da rede, cai um pouco com a carga do PWM |
| 3. PFC entra | VEAO < 6 V, PFC chaveia, o enrolamento do indutor começa a entregar energia ao VCC | para de cair e sobe para ~14,5-15 V | 67 kHz / 134 kHz | → 5 V | sobe para ~380-400 V em dezenas a centenas de ms |
| 4. Saídas sobem | Capacitores de saída carregam com corrente limitada; quando o 5 V chega ao alvo o opto acende e o VDC desce de 3 V para ~1,5-2,5 V | estável | regulando | 5 V | estável |
| Falha A | Se na fase 2-3 o VCC chega a 9,1 V antes do enrolamento assumir: tudo desliga, o regulador recarrega, nova tentativa (soluço). O tópico sueco da PPQ-1003D viu ~70 tentativas/min (período ~0,9 s, coerente com o tempo de recarga do reservatório) e **o ritmo ficou mais lento depois de trocar os eletrolíticos**, como esperado se o reservatório ficou maior/sadio. | dente de serra 12↔9,1 V | rajadas | | |
| Falha B | Se a saída passa do limiar de OVP no sobrepico da fase 4 (mag-amp do 3,3 V é sensível a isso, `research/psu/14`): o opto de OVP dispara o SCR, o VCC é derrubado e fica derrubado até tirar a rede | ~1 V fixo | 0 / 0 | | volta ao pico da rede |

Pontos que saem disso [dedução]:
1. Em **127 V** a fase 2→3 é o momento crítico: o regulador não sustenta sozinho o CI chaveando os dois MOSFETs; a janela é a energia do reservatório. Em 220 V há mais folga. Se o scanner fica numa tomada de 127 V, vale testar uma vez em 220 V (a fonte é universal 100-240 V) para ver se a taxa de falhas muda.
2. Não há "PFC OK" para segurar o PWM: as primeiras dezenas de ms o PWM trabalha sobre ~180 V (127 V) em vez de ~390 V, com o ciclo limitado a 47 %. Com transformador dimensionado para ~390 V, a 180 V e 47 % de ciclo a tensão refletida pode **não alcançar** o alvo das saídas até o barramento subir: as saídas sobem em degrau (primeiro patamar, depois o resto quando o PFC entra). Isso é uma forma de subida não monotônica que uma CPU/CPLD pode estranhar. Medível no secundário (§9.4).
3. Corrente de partida: do CI, 0,2-0,4 mA (irrelevante com o regulador ativo); da rede, o surto de carga do capacitor limitado pelo termistor; das saídas, limitada pelo limite pulso a pulso do pino 6, não por soft-start.

---

## 6. Carga leve, "PFC cut-off" e proteções internas

O FAN4803 **não tem** um pino ou comparador de "PFC cut-off" por carga leve (como têm controladores mais novos). O PFC "desliga" em carga leve por três mecanismos documentados. [fato D1/D3 para os mecanismos]

| Mecanismo / proteção | Limiar | O que corta | Rearme | Assinatura nos pinos | Rótulo |
|---|---|---|---|---|---|
| Offset no ISENSE (carga leve) | depende da rede de offset; cresce quando o pulso do PFC encurta | Força ciclo zero no PFC: passa de modo contínuo direto para "pulando pulsos", evitando o modo descontínuo, em que a técnica do FAN4803 "dispara" | automático | pino 1 com rajadas/pausas; pino 7 cai para o nível do regulador (~13 V) se o enrolamento do PFC deixa de entregar | [fato D1/D3; assinatura dedução] |
| OVP do VCC ("OVP redundante do PFC") | 16,2-16,3 V (15,5-16,8) no pino 7 ≈ 426 V no barramento no exemplo | **Só o PFC**: o dreno do VEAO desliga, VEAO sobe, PFC a ciclo zero. O PWM continua | automático, quando o VCC cai abaixo de 16,2 V | pino 7 encostando em ~16 V repetidamente; pino 4 > 6,5 V; pino 1 parando e voltando; saídas normais | [fato D1] |
| Modo descontínuo sem offset | carga leve | O PFC "dispara" até a OVP do VCC parar | via OVP | tique-taque do barramento com carga leve | [fato D1/D3] |
| Limite de corrente do PFC | ISENSE = -1 V | Pulso a pulso do PFC | a cada ciclo | pino 3 com picos de -1 V; barramento cai sob carga na rede baixa | [fato D1] |
| Limite de corrente do PWM | ILIMIT = 1,5 V | Pulso a pulso do PWM (não desliga) | a cada ciclo | pino 6 com picos achatados em 1,5 V; VDC ≈ 3 V; saídas abaixo do nominal | [fato D1; assinatura dedução] |
| Limite de ciclo do PWM | 47 % típ. (41 % mín.) | Largura máxima do pulso | a cada ciclo | com barramento baixo, saídas não chegam ao alvo | [fato D1] |
| UVLO | liga 12 V / desliga 9,1 V | **Tudo** (PFC e PWM) | quando o VCC volta a 12 V | dente de serra no pino 7 | [fato D1] |
| "Brown-out" | **sem limiar publicado** | - | - | Mecanismo provável: rede baixa → barramento cai → tensão do enrolamento (proporcional ao barramento) cai → VCC chega a 9,1 V → desliga e tenta de novo pelo regulador | [fato: só aparece na lista de características; mecanismo dedução] |
| Grampo interno do VCC | 16,7-18,3 V a ≤10 mA | Protege o CI; não é proteção de fonte | - | com o regulador de 13 V ele nunca atua na partida; pode atuar se o resistor série do enrolamento estiver em curto | [fato D1; resto dedução] |

Detalhe da AN-42043 que importa para entender o desenho [fato D3]: o fabricante tira o VCC do **indutor do PFC** (e não do transformador do PWM) justamente para que a OVP do VCC funcione num degrau de carga para zero: com o VCC no transformador do PWM, o ciclo cai a zero e o VCC não sobe o suficiente para disparar a OVP. Consequência [dedução]: na PPQ, com carga leve e PFC pulando pulsos, o enrolamento entrega pouco; o VCC fica sustentado pelo regulador de partida. Em 127 V esse regulador mal sustenta o consumo do CI com pulsos curtos. Isso cria um caso de **soluço só com carga muito leve** (scanner parado/em reset), se o reservatório ou o regulador estiverem fracos. Não foi observado na nossa unidade (a fonte entrega 4,95 V parada).

Lembrete [fato: `research/psu/01`/`07`]: a carga mínima da PPQ-1003D é 2 A no 5 V e 0,2 A no 12 V; as pré-cargas internas da irmã (51 Ω no 5 V ≈ 0,1 A) não cobrem isso.

---

## 7. MOSFETs, diodo do PFC e o consumo de portão

### 7.1 Peças relatadas e números de datasheet

| Peça | Função | Dados principais | Rótulo |
|---|---|---|---|
| **2SK1940** (Fuji; cópia isc lida) | MOSFET do PFC | 600 V, 12 A, 125 W, TO-3PN; VGS(th) 2,5-3,5 V; RDS(on) ≤ 1,2 Ω (isc; o resumo Fuji diz 0,75 Ω); IGSS ±100 nA a ±30 V; IDSS ≤ 500 µA a 600 V; Ciss 2500 pF típ. / 3800 máx. Pinos: 1 G, 2 D, 3 S | [fato D5]; identificação [relato] |
| **2SK2850-01** (Fuji) | MOSFET do PWM | 900 V, 6 A, 125 W, TO-3P; VGS(th) 2,5/3,0/3,5 V; RDS(on) 1,87 típ. / 2,50 Ω máx. a 10 V; IGSS ≤ 100 nA a ±30 V; IDSS ≤ 500 µA a 900 V; Ciss 950 / 1450 pF; diodo interno VSD 1,0-1,5 V, trr ~900 ns. Marcado "Not recommend for new design" | [fato D4]; identificação [relato] |
| Diodo do PFC | Boost | Não identificado. No circuito de referência: hiperrápido 600 V 4 A 20 ns (ISL9R460P2). Na PPQ há um TO-220 isolado ilegível perto do capacitor principal | [fato D2 para a referência; foto ilegível] |
| 2SC4242 | Transistor do regulador de partida | Transistor NPN de alta tensão (dados não conferidos nesta rodada) | [relato] |
| BT169D | SCR da trava de OVP | Gate sensível; **IH máx. 5 mA** a VD = 12 V | [fato D6, só trecho]; identificação [fato parcial: foto] |

### 7.2 Testes fora do circuito (rede desligada, capacitor descarregado, peça removida)

MOSFET (2SK1940 ou 2SK2850) [dedução: procedimento padrão, adaptado aos limiares do datasheet]:
1. Curto o G-D-S com os dedos ou um fio para descarregar o portão.
2. Multímetro em diodo, **ponta vermelha no S, preta no D**: diodo interno, ~0,4-0,7 V no multímetro. Invertendo (vermelha no D): OL.
3. G-S e G-D nas duas polaridades: OL (megaohms). Qualquer leitura em kΩ ou menos = portão danificado (o portão com fuga **carrega o driver** e puxa o VCC para baixo: uma causa real de VCC que cai depois de partir).
4. Ligar o canal: o VGS(th) chega a **3,5 V**; muitos multímetros têm só ~2,5-3 V em aberto no modo diodo, então o truque "encosta vermelha no G e preta no S" pode **não** ligar estes MOSFETs. Melhor: bateria de 9 V com resistor de 10 kΩ, positivo no G, negativo no S, por 1 segundo; tirar. Agora D-S (vermelha no D) deve ler baixo (dezenas a centenas de mV no modo diodo, ou poucos ohms). Curto G-S de novo: D-S volta a OL.
5. Limite do teste: o multímetro não verifica a fuga a 600-900 V nem a avalanche. Um MOSFET pode passar no teste e falhar em alta tensão. Se houver dúvida e a peça for barata, trocar por um equivalente de mesma tensão e Qg parecida (ver 7.3).

Diodo do PFC (removido) [dedução]:
- Modo diodo: direto ~0,35-0,6 V; reverso OL. Leitura baixa nas duas direções = curto (normalmente leva o fusível junto).
- Não dá para testar fuga a 400 V nem tempo de recuperação com o multímetro. Um diodo do boost "lento" (trocado por um comum 1N540x em reparo anterior) esquenta e mata o MOSFET; conferir a marcação.
- Opcional barato: testador de componentes do tipo "LCR-T4/GM328" (vendido no Brasil em marketplaces; preço não conferido) mede VGS(th), capacitância de portão e Vf; também não testa alta tensão.

Danos colaterais quando um MOSFET estoura [dedução, padrão comum]: fusível (F 4 A), resistor-sensor do mesmo estágio (aberto ou alterado), resistor de portão, pino 1 ou 8 do FAN4803, às vezes o próprio VCC (curto no CI). Antes de religar com peça nova: medir pino 1→2, pino 8→2 e pino 7→2 com a fonte desligada e comparar com uma placa boa (relato FSP: 23 kΩ bom contra 168 Ω ruim no pino 7).

### 7.3 Orçamento de corrente do VCC (por que o enrolamento do PFC é essencial em 127 V)

| Parcela | Conta | Valor | Rótulo |
|---|---|---|---|
| CI sem carga | datasheet | 2,5 mA típ. / 4 mA máx. | [fato D1] |
| Portão do PWM | Qg × f; Qg do 2SK2850 não lido com clareza (eixo do gráfico vai a ~40 nC; Ciss 950 pF) → ~30-40 nC × 134 kHz | ~4-5 mA | [dedução] |
| Portão do PFC | Qg do 2SK1940 não publicado na cópia lida; Ciss 2500 pF sugere ~60-90 nC × 67 kHz | ~4-6 mA | [dedução] |
| Referência do fabricante | IRF840 60 nC × 70 kHz = 4,2 mA por estágio | 4,2 mA | [fato D3] |
| **Total rodando** | | **~10-15 mA** | [dedução] |
| Regulador de partida em 127 V | (≈114 V médio retificado - 13 V) / 15 kΩ | ~6-7 mA | [dedução] |
| Regulador de partida em 220 V | (≈198 V - 13 V) / 15 kΩ | ~12 mA | [dedução] |

Observações:
- O datasheet limita a energia por ciclo de cada saída a **1,5 µJ** (máx. absoluto). Com 15 V de portão isso dá ~100 nC. Se alguém trocou um MOSFET por um maior (Qg alto), aumenta o consumo do VCC e o estresse no CI. [fato D1 para 1,5 µJ; conta minha]
- Se o 15 kΩ subiu de valor (resistores de alto valor e alta tensão costumam subir/abrir), o tempo até a primeira partida cresce e a folga cai mais ainda. [dedução + `research/psu/13` §3.2]

---

## 8. Modos de falha conhecidos (FAN4803 e vizinhança)

| # | Unidade | O que aconteceu | Desfecho | Rótulo / fonte |
|---|---|---|---|---|
| 1 | FSP300-601U (FAN4803) | VCC ~1,5 V; 168 Ω pino 7-GND contra 23 kΩ numa placa boa; CI morto | CI encomendado | [relato] `research/psu/02` S8 |
| 2 | Mean Well SP-100-24 | Pino 7 em curto | sem desfecho | [relato] Badcaps |
| 3 | Mean Well PSP-500 (13,8 V), cinco unidades | CI controlador morto em todas; técnico passou a usar soquete torneado | consertadas | [relato] cqham.ru |
| 4 | Mean Well PSP-500-48 | Com 15 V externos os pinos 1 e 8 chaveiam; na rede, pulsos curtos espaçados, relé estala no ritmo: "parte mas não passa para a autoalimentação" | sem desfecho | [relato] cqham.ru |
| 5 | Fonte com FAN4803 (Rússia) | O próprio CI derrubava o VCC; trocar o CI resolveu | resolvido | [relato] `research/noite-2026-12-06/07` |
| 6 | Polônia, 2026 | Técnico procura FAN4803 DIP-8 original porque "as falsificações da China não funcionam" mesmo com aparência idêntica | - | [relato] elektroda.pl topic4171884 |
| 7 | Clorador Zodiac (FAN4803 no VCC por enrolamento do indutor do PFC, relação 102:4 como no datasheet) | Zener de 24 V no ramo do VCC queimando em curto repetidamente; sem resistência série entre a bomba de carga do enrolamento e o zener | sem desfecho claro na página 1 | [relato] D7 |
| 8 | PPQ-1003-R4 (irmã, Romênia) | Saídas baixas e ruidosas, conversor medido a 33 kHz, pino 7 estável em 14,6 V, pino 6 "sem tensão", CI trocado sem efeito | sem solução | [relato] elforum |
| 9 | PPQ-1003D (Suécia) | Todas as saídas a ~2/3 e caindo, ~70×/min, com ou sem carga; ritmo mais lento depois de trocar eletrolíticos | sem solução | [relato] `research/psu/13` |
| 10 | Mean Well SP-100-24 / várias | Aviso: soquete em fonte pode dar mau contato | - | [relato] Badcaps |

Leitura [dedução]:
- O CI morre principalmente **em curto no VCC** (ou carregando o VCC). Isso dá VCC baixo fixo, nunca "funciona às vezes".
- O caso 8 é curioso para nós: 33 kHz é 1/4 de 134 kHz. Uma hipótese é o PWM pulando pulsos (carga quase nula ou malha saturada); outra é a medição ter sido feita no ripple, não no chaveamento. Não dá para concluir.
- O caso 9 (soluço com ritmo dependente dos eletrolíticos) é a assinatura de **UVLO por VCC que não se sustenta** (estado B da seção 9).
- Nada disso explica "a fonte entrega 4,95 V e o scanner não inicializa", que é o nosso sintoma.

---

## 9. Medições que separam os quatro estados

### 9.1 Os quatro estados e as assinaturas

Notação: P7 = pino 7, P4 = pino 4, P5 = pino 5, P1/P8 = saídas de portão, Vbus = capacitor principal (+ do capacitor em relação ao pino 2). Leituras "MM" com multímetro a pilha com garras; "OSC" só com isolação.

| Medição | A. VCC não chega ao UVLO | B. VCC cai depois de partir (soluço de UVLO) | C. PWM parte mas uma proteção corta | D. Secundário em OVP (trava) |
|---|---|---|---|---|
| **P7 (MM)** | parado **abaixo de 11,5 V** (ex.: 8-11 V), ou ~0-2 V se há curto | oscila lentamente entre ~12 e ~9 V (o multímetro "passeia" em ~10-11 V); OSC: **dente de serra** 12→9,1 V com recarga lenta | estável **≥ 12 V**: ~13 V (só regulador) ou 14,5-15,5 V (enrolamento) ou ~16 V (OVP do VCC) | **~1 V fixo** depois de uma tentativa (queda **vertical**, não dente de serra) |
| **P1 / P8 (MM média, OSC)** | 0 / 0, nunca há pulsos | rajadas durante cada subida, nada nas pausas | P8 com pulsos (limite de corrente: largos e achatados; proteção do secundário: estreitos ou ausentes); P1 pode parar (OVP do VCC) | 0 / 0 |
| **P4 VEAO (MM)** | ~7 V ou ~VCC (dreno desligado) | alterna entre alto e ~5 V | ~5 V se o PFC roda; **> 6,5 V** se é a OVP do VCC | alto (dreno desligado) |
| **P5 VDC (MM)** | ~0 V (provável) | pulsa | **~3 V** se é limite de corrente do PWM (saída baixa, opto apagado); **< 1,2 V** se o secundário está acendendo o LED do opto (LM358/limite de corrente do secundário) | ~0 V (CI desligado) |
| **Vbus (MM, 600 V CAT)** | pico da rede (~180 V em 127 V; ~310 V em 220 V) | pico da rede, com saltos curtos para cima | ~380-400 V se o PFC roda; pico da rede se o PFC está parado | pico da rede |
| **Saídas (secundário, MM/OSC, seguro)** | 0 V sempre; nenhum tique | sobem a uma fração e caem, repetindo num ritmo constante (~1 s); tique audível | presentes mas baixas/ruidosas (limite) ou subindo e caindo com recuperação automática (proteção do secundário com "constant current, auto-recovery") | um pulso curto, às vezes com sobrepico, depois **0 V até tirar a rede**; desconectar a carga não rearma |
| **SCR A-K (MM)** | alto (= P7) | acompanha P7 | = P7 | **~0,7-1,2 V** (conduzindo) |
| **LED do opto de OVP (secundário)** | 0 V | 0 V | 0 V | conduziu no pulso; depois sem tensão (saídas em zero) |
| **Rearme** | - | sozinho, a cada ~1 s | sozinho | só tirando a rede |
| **Peças a olhar primeiro** | 15 kΩ, zener 13,6 V, 2SC4242, fuga no VCC (CI, cerâmicos, zener), solda do pino 7 | reservatório do VCC (ESR/capacitância), diodos e capacitores da bomba de carga do enrolamento, resistor série, PFC que não chaveia (rede do VEAO, MOSFET do PFC, ISENSE), portão de MOSFET com fuga | P6 em 1,5 V: resistor-sensor do PWM, carga pesada demais na partida, barramento baixo; P5 < 1,2 V: LM358/TL431/opto de realimentação | o que fez a saída passar do limiar: sobrepico do mag-amp do 3,3 V em carga leve (`research/psu/14`), TL431/trimpot, opto de realimentação; e as peças da própria OVP (zeners, PC123, SCR com gate sensível disparando por ruído) |

Tudo nesta tabela é [dedução] construída sobre os limiares [fato] do D1, a descrição [relato] da placa irmã e o datasheet da PPQ ([fato] em `research/psu/01`: OVP desliga e só volta religando a rede).

Diferença entre "VCC ~1 V por curto no CI" e "VCC ~1 V pela trava do SCR" [dedução]:
- Desligar, esperar a descarga, medir P7→P2 em ohms: CI em curto = dezenas/centenas de ohms; SCR desligado sem energia = alto (dezenas de kΩ, como a placa boa do relato FSP).
- Ao religar: com curto, o P7 nunca sobe; com trava, o P7 **sobe até 12 V, há uma tentativa, e só então despenca**.

Por que a trava do SCR provavelmente está no VCC [dedução]: o SCR precisa de ≥ IH (até 5 mA, D6) para ficar travado. No pino 5 a única fonte é o resistor interno de 26 kΩ da referência de 5 V (~0,2 mA): não segura o SCR. No VCC, o regulador de partida entrega ~6-12 mA: segura, e solta só quando a rede é retirada, exatamente como diz o datasheet da PPQ. Conferir seguindo a trilha do anodo do SCR1 na placa (foto do lado da solda).

### 9.2 Teste sem rede: injeção de VCC (o mais seguro)

Objetivo: provar que o FAN4803 e os drivers funcionam, e medir os limiares do UVLO do CI instalado. Já foi feito em PSP-500 e proposto para HRP-600 ([relato] `research/psu/13` §6).

1. Fonte fora da tomada, capacitor principal descarregado e conferido em 0 V.
2. Fonte de 15-18 V limitada: duas baterias de 9 V em série (18 V) **com 1 kΩ em série**, ou um módulo elevador (ex.: XL6009/MT3608) a partir do 5 V da ATX ajustado para 15 V, com 470 Ω-1 kΩ em série. O resistor protege o grampo interno (máx. 10 mA). [fato D1 para 10 mA; resto dedução]
3. Positivo no P7 (ou no + do reservatório), negativo no P2.
4. Esperado: abaixo de ~12 V o CI consome ~0,2 mA (queda de ~0,2 V no 1 kΩ); ao passar de ~12 V liga: o consumo sobe (2,5 mA + portões) e a tensão no P7 cai visivelmente por causa do resistor; P1 com **~67 kHz**, P8 com **~134 kHz** (DSO152 serve aqui, com segurança, porque não há rede). P8 largo (VDC ≈ 3 V, opto apagado). P1 provavelmente parado ou curto, porque o VEAO fica alto sem barramento. [dedução]
5. Baixar a tensão devagar e anotar onde para (~9,1 V). Fora de 11,5-12,5 V para ligar ou com histerese fora de 2,4-3,4 V = CI fora da especificação (ou falsificado, se trocado recentemente). [fato D1 para as faixas]
6. Cuidado [dedução]: com a rede ausente, a tensão injetada fica reversa sobre a junção base-emissor do 2SC4242 (base sem alimentação). Com 1 kΩ em série a corrente é pequena, mas o mais limpo é levantar o terminal do emissor do 2SC4242 (ou o resistor entre ele e o C11) durante o teste, como o técnico da PSP-500 levantou os resistores do barramento.
7. Limite: este teste não testa o regulador de partida, o enrolamento do PFC nem a carga real.

### 9.3 Com rede: o mínimo de leituras no primário

Só depois de 9.2 e de 9.4 (secundário). Multímetro a pilha, garras presas antes de ligar, mãos fora.

| Ordem | Garras | Ligar a rede e olhar | Interpretação rápida |
|---|---|---|---|
| 1 | P7 (+) / P2 (-) | valor e se oscila; usar MIN/MAX se o multímetro tiver | <11,5 fixo → A; passeando 9-12 → B; ~13 → só regulador (PFC parado); 14,5-15,5 → normal; ~16 → OVP do VCC; ~1 V depois de um instante → D (ou curto) |
| 2 | + do capacitor principal / P2 (escala 600-1000 V CC) | ~380-400 V ou pico da rede | PFC funcionando ou não |
| 3 | P4 / P2 | ~5 V ou > 6,5 V | PFC regulando ou mantido desligado |
| 4 | P5 / P2 | ~3 V, 1,3-2,5 V, < 1,2 V | malha pedindo tudo / regulando / PWM parado de propósito |
| 5 | Anodo do SCR1 / P2 | ~1 V ou = P7 | trava disparada ou não |

Fazer as leituras 1-5 **em uma partida boa e em uma partida ruim** (com o scanner ligado, como no uso real). Se forem iguais nas duas, o FAN4803 e o primário estão fora da história, e o foco volta para a forma da subida, carga mínima e reset da placa (`research/noite-2026-12-06/20`, `24`).

### 9.4 No secundário (seguro) - o que já separa quase tudo

DSO152 e ESP32 com terra no GND das saídas. [dedução, coerente com `research/psu/13` §4 e `research/noite-2026-12-06/20`]

| O que capturar | A | B | C | D |
|---|---|---|---|---|
| +5 V na energização (disparo único, 100-200 ms/div) | nada | subidas parciais repetidas, período constante | sobe e fica baixo, ou sobe e desce com recuperação | um pulso e zero até tirar a rede |
| Tempo entre ligar a rede e a primeira subida | infinito | ~0,5-1 s, depois repete | ~0,5-1 s | ~0,5-1 s |
| Degrau na rampa do 5 V a ~20-60 ms | - | - | pode indicar PWM sobre barramento não elevado | - |
| Tensão sobre o LED do opto de realimentação | 0 | pulsa | alta = secundário pedindo para cortar (VDC < 1,2 V); zero = pedindo tudo | 0 |
| Pico do 3,3 V e do 5 V na subida | - | - | - | perto/acima de 3,6 V ou 5,75 V = OVP |

**Para o nosso sintoma** (partida ruim com 4,95 V presentes): não é A, nem B, nem D, por definição. É no máximo uma variante de C (fonte presente, mas com forma de subida ou nível diferente) ou não tem nada a ver com o FAN4803. A primeira medição útil continua sendo a do secundário: comparar a subida do 5 V e do 3,3 V em partidas boas e ruins.

---

## 10. O que isso muda para a CAMP (ações)

1. **Não trocar o FAN4803 por suspeita.** Ele está funcionando nas partidas ruins (4,95 V presentes). Se um dia precisar trocar: só versão **-2**, de distribuidor confiável ou de sucata conhecida (há relato de falsificação que não funciona); testar antes com a injeção da §9.2.
2. Fazer o teste de **injeção de 15 V** (§9.2) se a fonte for aberta de novo: custa duas baterias de 9 V e um resistor, e fecha a questão "CI e drivers bons?".
3. Numa sessão com o scanner, se houver coragem e cuidado para o primário: **uma leitura do P7 em partida boa e em partida ruim** (§9.3, linha 1). ~13 V em vez de ~15 V diria que o PFC está parado (carga leve) e o CI vive só do regulador; isso seria uma pista nova, mas não explicaria por si a falha.
4. Testar a fonte uma vez em **220 V** (se houver tomada) para ver se a taxa de falhas muda; em 127 V a folga do regulador de partida é a metade. É um teste barato que não exige abrir nada.
5. Se a fonte for reparada de novo, incluir nas peças "da vizinhança do CI": reservatório do VCC, os 1 µF/4,7 µF da bomba de carga, o 15 kΩ (medir fora do circuito), o zener de 13,6 V, os resistores de programação do VEAO (cola condutiva) e os resistores-sensores do PFC e do PWM (medir com 4 fios ou comparar com peça nova). Isso é manutenção preventiva, não a causa provável do defeito atual.

---

## 11. Não encontrado / lacunas

- Nenhum esquema da PPQ-1003D; os valores reais de Rp (VEAO), resistores-sensores, reservatório do VCC e a ligação exata do SCR continuam desconhecidos.
- Carga de portão (Qg) do 2SK1940 e do 2SK2850 não lida com clareza (gráficos mal extraídos); os mA de portão na §7.3 são estimativa.
- Não foi possível confirmar se a referência de 5 V (e portanto o VDC) existe abaixo do UVLO.
- O datasheet do 2SC4242 não foi aberto nesta rodada.
- Nenhum relato de FAN4803 ligado a "fonte entrega tensão, mas a carga não inicializa".
- O "brown-out" do FAN4803 segue sem limiar publicado.

## 12. Buscas feitas nesta rodada

"Fairchild application note AN-42030 ML4803 OR FAN4803"; "AN-42043 ML4803 240W off-line power supply with PFC"; "2SK1940 datasheet 2SK2850 datasheet gate charge"; "\"FAN4803\" power supply repair pin 7 VCC replaced"; "BT169D datasheet holding current"; "DSO152 specifications". Páginas lidas: D1-D5, D7 (página 1 de 2), trechos de D6 e D8.
