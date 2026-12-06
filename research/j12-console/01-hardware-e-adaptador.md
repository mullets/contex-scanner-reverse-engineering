# 01 - J12: hardware, identificação dos pinos e adaptador RS-232

Escopo: HP Designjet 815mfp (Contex GB67M), placa SUCF01. Objetivo: ligar um terminal ao console do firmware (SIO1 do 386EX, cerca de 111 607 baud, 8N1) pelo J12, sem risco para a placa.

Rótulos: **FATO** (lido em foto, datasheet, código ou página), **DEDUÇÃO**, **NÃO VERIFICADO**, **MEDIDO** (medido pelo dono).

> **Regra de segurança que vale para o documento inteiro.** Nunca ligue ao J12 um pino de nível lógico: adaptador USB-TTL (3,3 V ou 5 V), ESP32 ou Arduino. Um pino do J12 está em −5,6 V e, se for saída RS-232, sobe a cerca de +5,5 V. Só uma porta RS-232 de verdade, ou um módulo conversor MAX3232 no meio, pode ser ligado ali.

> **Nada que grave.** Este documento só trata de escutar. Qualquer comando de console que grave (SafeRam, flash, parâmetros, modo de teste, número de série, calibração, apagar) continua **PROIBIDO** até existir backup duplo.

---

## 1. O que as fotos e os datasheets permitem afirmar

### 1.1 IC48

| Afirmação | Rótulo |
|---|---|
| IC48 tem 20 terminais, 10 de cada lado, passo fino (TSSOP). Há quatro capacitores cerâmicos SMD em volta, dois à esquerda e dois à direita. Foto `z_ic48.jpg`; mapa `05_J12_J5_SW1.png`. | FATO (foto) |
| A marcação não é legível. O realce de contraste (`ic48_clahe.png`) mostra três linhas de texto, mas nenhum caractere é confiável. Não dá para dizer o fabricante. | FATO (foto) |
| O pino 1 não aparece com clareza nas fotos (sem chanfro ou ponto visível). | FATO (foto) |
| A família "3222" (2 drivers, 2 receptores) existe em TSSOP-20 e usa 4 capacitores externos de 0,1 µF. [Datasheet TI MAX3222E](https://www.ti.com/lit/ds/symlink/max3222e.pdf) | FATO |
| O MAX3232 comum tem 16 pinos. Mas o MAX3232E da Maxim/ADI também existe em TSSOP-20 (MAX3232ECUP+/EEUP+). [Datasheet ADI MAX3222E-MAX3246E](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX3222E-MAX3246E.pdf) | FATO |
| Pinagem do lado RS-232 no TSSOP-20, igual nos três candidatos conferidos (MAX3222/MAX3222E, MAX3232E de 20 pinos, SP3222E): **T1OUT = 17, R1IN = 16, T2OUT = 8, R2IN = 9, GND = 18, VCC = 19, V+ = 3, V− = 7**. Capacitores: C1 entre 2 e 4, C2 entre 5 e 6, reservatórios em V+ (3) e V− (7). Fontes: [TI MAX3222E](https://www.ti.com/lit/ds/symlink/max3222e.pdf), [ADI MAX3232E 20 pinos](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX3222E-MAX3246E.pdf), [MaxLinear SP3222EB](https://www.mouser.com/datasheet/2/146/SP3222EB_SP3232EB_106_022316-49678.pdf) | FATO |
| O lado lógico muda entre eles. No 3222: T1IN = 13, T2IN = 12, R1OUT = 15, R2OUT = 10, EN = 1, SHDN = 20. No MAX3232E de 20 pinos, os pinos 1, 10, 11 e 20 são N.C. e os lógicos ficam entre 12 e 15. | FATO (mesmos datasheets) |
| ADM3222 (Analog Devices): pinagem não conferida nesta pesquisa. | NÃO VERIFICADO |
| Saída do driver com carga de 3 kΩ: ±5,0 V mínimo, ±5,4 V típico. Sem carga, a SP3222EB dá cerca de −5,3 V a +5,6 V. | FATO ([TI](https://www.ti.com/lit/ds/symlink/max3222e.pdf); [SP3222EB, Fig. 1](https://www.mouser.com/datasheet/2/146/SP3222EB_SP3232EB_106_022316-49678.pdf)) |
| Entrada do receptor: 3 a 7 kΩ para o terra (5 kΩ típico). Aguenta ±25 V. | FATO ([TI](https://www.ti.com/lit/ds/symlink/max3222e.pdf)) |
| Saída do driver desligada (VCC = V+ = V− = 0): resistência mínima de 300 Ω, típica de 10 MΩ. | FATO ([TI](https://www.ti.com/lit/ds/symlink/max3222e.pdf)) |
| Curto da saída T_OUT para o terra: duração "contínua" permitida. Um curto acidental entre pinos do J12 não deve queimar o transceptor. | FATO ([ADI](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX3222E-MAX3246E.pdf)) |
| Taxa garantida: 250 kbit/s (TI, SP3222EB) ou 120 kbps (MAX3222 antigo). Os 111,6 kbaud do console cabem em qualquer um. | FATO ([TI](https://www.ti.com/lit/ds/symlink/max3222e.pdf); [ADI MAX3222](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX3222-MAX3241.pdf)) |
| IC48 é um transceptor RS-232 da família 3222 (ou um MAX3232E de 20 pinos, que tem o mesmo lado RS-232). | DEDUÇÃO (encapsulamento + 4 capacitores + −5,6 V no J12) |
| Por isso, se a hipótese vale, o J12 liga em: **pino 17 (T1OUT) ou 8 (T2OUT) = TX do scanner; pino 16 (R1IN) ou 9 (R2IN) = RX do scanner; pino 18 = GND**. Driver e receptor do mesmo canal são vizinhos (16/17 de um lado, 8/9 do outro). | DEDUÇÃO |

**Como achar o pino 1 sem marcação.** Desligado, procure o terminal do IC48 com 0 Ω até o GND3. Num 3222 esse é o pino 18. Os vizinhos são 17 (T1OUT) e 19 (VCC). O pino 19 dá continuidade com um capacitor de desacoplamento ligado ao trilho de 3,3 V ou 5 V. Isso orienta o chip. DEDUÇÃO.

### 1.2 J12

| Afirmação | Rótulo |
|---|---|
| J12 é um conector branco de 3 vias, perto da borda da placa, acima do J5 e ao lado do pad GND3 (serigrafia "GND3"). Mapas `05_J12_J5_SW1.png` e `06_J21_SW1_SW2_J12.png`; foto `96eeb895`. | FATO (foto) |
| Fica a cerca de 4 cm do IC48 (o brief diz 3 cm). Medido na foto `05`, usando o passo do J5 como régua. | DEDUÇÃO |
| Mediu 0 V / 0 V / −5,6 V com o scanner ligado. | MEDIDO |
| Corpo plástico branco de cerca de 7,4 × 7,4 mm. Pinos metálicos visíveis saindo do lado da borda da placa (melhor na foto `06`, tirada de lado). Parece um header de ângulo reto (entrada lateral). Família possível: JST EH ou XH (2,5 mm) ou Molex KK (2,54 mm). | DEDUÇÃO (foto, perspectiva) |
| **Passo estimado: 2,5 a 2,54 mm.** Na foto `96eeb895` em resolução cheia, os três pinos do J12 estão a 88-90 px um do outro. O passo do J5 (IDC 2×13, 2,54 mm) mede 88,9 px na mesma foto. Passo de 2,0 mm daria cerca de 70 px; está descartado. A foto não separa 2,50 de 2,54 mm. | DEDUÇÃO |
| Não há marca de pino 1 visível no J12. | FATO (foto) |
| Nenhuma trilha do J12 até o IC48 ou da CPU até o IC48 foi seguida. | NÃO VERIFICADO |

Nomes usados abaixo: **A** = pino do J12 mais perto da serigrafia "J12"/SW1; **C** = pino mais perto do J5; **B** = o do meio. Anote qual dos três mediu −5,6 V. Esse dado não foi registrado no relatório de testes.

Confirmação mecânica (barata): com paquímetro, meça de centro a centro entre os pinos A e C. **5,0 mm = 2,5 mm (JST); 5,08 mm = 2,54 mm (KK ou similar); 4,0 mm = 2,0 mm.** Fotografe também o J12 de frente, pelo lado da borda da placa.

---

## 2. Procedimento seguro para achar GND, TX e RX

Material: multímetro, osciloscópio com ponta 10×, agulha de prova fina (ou ponta de prova afiada), fita para etiquetar. Referência de terra: **pad GND3**, ao lado do J12.

### Passo 0: preparação (desligado)

1. Desligue o scanner e tire o cabo de força. Espere 1 minuto.
2. Confirme que o GND3 é terra. Meça 0 Ω entre GND3 e o anel metálico de um furo de fixação, ou o terra do conector de alimentação.
   - Deu 0 Ω: use o GND3 como referência em tudo.
   - Não deu: procure outro ponto de terra antes de seguir.

### Passo 1: resistência de cada pino até o GND3 (desligado)

Meça A, B e C até o GND3. Repita com as pontas invertidas.

| Leitura | Significado |
|---|---|
| < 1 Ω | **GND** do J12. |
| 3 a 7 kΩ, estável nos dois sentidos | **RX do scanner** (entrada do receptor R_IN, resistor interno de ~5 kΩ). FATO para a faixa ([TI](https://www.ti.com/lit/ds/symlink/max3222e.pdf)). |
| Alto (centenas de kΩ a MΩ) ou valor que "anda" | **TX do scanner** (saída do driver desligada, ≥ 300 Ω, típico 10 MΩ). |
| Dois pinos a 0 Ω | O J12 não é TX/RX/GND. Pare e reavalie (ex.: dois terras e um trilho). |
| Nenhum pino a 0 Ω | O J12 não tem terra próprio. Pare: ele não é um console de 3 fios. |

Resultado esperado pela hipótese: um pino a 0 Ω, um a ~5 kΩ e um alto. O pino alto deve ser o mesmo que mediu −5,6 V. DEDUÇÃO.

### Passo 2: continuidade até o IC48 (desligado)

> **Por que não dá para seguir a trilha pela foto (5/dez).** Nas fotos da face de cima, o trecho entre o J12 e o IC48 fica escondido pelo corpo do J5 e pelas redes de resistores ao lado dele. Nenhuma trilha aparece, então o caminho está nas camadas internas ou no verso. Não existe foto do verso da SUCF01. Por isso a continuidade com o multímetro é o único jeito confiável. Para usar o PCB Retrace no futuro: placa fora do scanner, fotos das duas faces, de cima e retas, com luz do dia, sem flash e com uma régua na borda.

Use a agulha só no "pé" do terminal do IC48 (passo 0,65 mm). Não force: escorregar entre dois terminais sem energia não causa dano, mas dá leitura falsa.

1. Ache o pino 18 do IC48 (0 Ω até o GND3). Isso orienta o chip (seção 1.1).
2. Do pino de J12 que estava "alto", procure continuidade com o pino 17 ou 8 do IC48 (T_OUT).
3. Do pino de J12 com ~5 kΩ, procure continuidade com o pino 16 ou 9 (R_IN).

| Resultado | Significado |
|---|---|
| Alto ↔ 17 e ~5 kΩ ↔ 16 (ou 8 e 9) | J12 = TX/RX do IC48. Hipótese confirmada no hardware. |
| O pino de −5,6 V vai ao pino **7** (V−) | Os −5,6 V são o trilho da bomba de carga, não um TX. O J12 não é console. |
| Nenhuma continuidade com o IC48 | O J12 é servido por outro circuito. Repita a busca a partir do J5. |

Opcional: continuidade do pino lógico do IC48 (13 = T1IN num 3222) até o pino 112 da CPU (TXD1), e do 15 (R1OUT) até o pino 118 (RXD1). Atenção: os terminais da CPU têm passo de 0,635 mm. Prefira uma via ou um resistor da mesma rede.

### Passo 3: tensões com o scanner ligado (multímetro, DC)

Ponta preta no GND3. Meça A, B, C com a placa já em repouso.

| Pino | Esperado | Significado |
|---|---|---|
| GND | 0 V | ok |
| RX do scanner | 0 V (puxado ao terra pelos ~5 kΩ) | ok |
| TX do scanner | −5,0 a −5,9 V | TX em repouso (marca/1 lógico em RS-232) |

Isso já bate com a medição feita (0 / 0 / −5,6 V). Confira também no IC48: pino 3 (V+) perto de +5,5 V e pino 7 (V−) perto de −5,5 V. Se V+ e V− estão certos, a bomba de carga funciona. DEDUÇÃO a partir da pinagem.

### Passo 4: forma de onda no boot (osciloscópio)

Ajustes:
- Ponta 10×, acoplamento DC, garra de terra no GND3. Ligue a garra **antes** de encostar a ponta.
- Vertical: 2 V/div ou 5 V/div, zero no meio da tela.
- Base de tempo: 20 µs/div para ver bits; 1 a 5 ms/div para ver as rajadas.
- Disparo: borda de **subida**, nível em 0 V, modo Single (ou Normal). Arme antes de ligar o scanner.
- Terra do osciloscópio: ele costuma ser aterrado pela tomada. Encoste a garra **só** no GND3, nunca em outro pino.

Ligue o scanner e observe o pino que está em −5,6 V.

O que deve aparecer, se for o console:
- Repouso em cerca de −5,5 V.
- Rajadas indo até cerca de +5,5 V.
- **Start bit positivo** (o primeiro pulso de cada caractere sobe).
- **Pulso mais curto = 1 bit = 8,96 µs** (12,5 MHz / (16 × 7) = 111 607 baud). DEDUÇÃO do relatório 05.
- Caractere completo (start + 8 dados + stop) = cerca de 89,6 µs.
- Dados com o bit menos significativo primeiro. Nível positivo = 0, nível negativo = 1 (lógica invertida do RS-232).
- Exemplo para conferir na tela: "S" (0x53, de "Starting exe...") aparece como: start +, depois −, −, +, +, −, +, −, +, stop −.

Se o osciloscópio decodifica UART: 111 600 baud, 8N1, polaridade invertida ("idle low" / RS-232).

| Resultado | Significado |
|---|---|
| Rajadas com bit de **8,96 µs** | Console confirmado. Taxa real ~111,6 kbaud. |
| Rajadas com bit de **8,68 µs** | Console a 115 200 exatos (a dedução do clock estava errada). Use 115 200. |
| Bit de ~26 µs (38 400) ou ~52 µs (19 200), quadros começando com 0x55 | É o enlace SIO0 (placa de lâmpada/motor), não o console. |
| −5,6 V plano durante todo o boot (espere pelo menos 30 s) | O firmware não chegou a imprimir nada, ou este não é o console, ou é o canal 2 sem uso. Confira o Passo 2. |
| Atividade num pino que media 0 V | Esse pino também é saída. Refaça os passos 1 e 2 antes de ligar qualquer coisa. |

Os dois pinos de 0 V devem ficar planos o tempo todo. O RX do scanner só mexe quando alguém transmite para ele. Não há como provar o RX sem transmitir. A prova passiva é a resistência de 3-7 kΩ e a continuidade até R_IN.

---

## 3. Adaptador

### 3.1 As três opções

| | (a) Cabo USB-RS232 DB9 de nível real | (b) Módulo MAX3232 + adaptador USB-TTL | (c) ESP32/Arduino + módulo MAX3232 |
|---|---|---|---|
| Ligação | Direto: DB9 → J12 | USB-TTL → MAX3232 → J12 | PC ↔ USB da placa ↔ UART do ESP32 ↔ MAX3232 → J12 |
| Nível no J12 | RS-232 real | RS-232 real (do MAX3232) | RS-232 real (do MAX3232) |
| Risco de erro de ligação | Baixo | Médio (4 fios TTL, VCC certo) | Médio a alto (firmware + fios) |
| Taxa exata 111 607 | FTDI sim; PL2303 legítimo provável; CH340 aproximado | Depende do chip USB-TTL | **ESP32: sim, quase exata** (divisor fracionário). Arduino Uno: ruim (a UART de hardware é a do USB) |
| Extra | Funciona em qualquer terminal | Usa peças baratas | Pode gravar o log sozinho, sem PC, ou mandar por Wi-Fi |
| Custo aproximado | R$ 17 a R$ 100 | R$ 10 + o USB-TTL que já tiver | R$ 10 + ESP32 que já tem |

### 3.2 O que comprar

**Recomendação principal: opção (a) com chip FTDI FT232R.** Motivos: nível RS-232 de verdade, driver estável no Windows, macOS e Linux, e aceita taxa personalizada com erro de 0,02 % (seção 3.4). DEDUÇÃO.

Compre também um **módulo MAX3232 com DB9** como reserva (R$ 10). Ele serve para a opção (c), com o ESP32 registrando o boot sem PC.

Opções concretas (preços lidos hoje, 05/12/2026; mudam rápido):

1. **DSD TECH SH-RS232A**, cabo USB → DB9 macho, chip FTDI FT232, 1,8 m. **R$ 98,03**, vendido pela DSD TECH Direct, enviado pela Amazon (estoque no Brasil), 10 unidades em estoque, nota 4,7 (309 avaliações). [Amazon.com.br B07MYYCMJT](https://www.amazon.com.br/dp/B07MYYCMJT) FATO (página).
2. **Cabo USB para Serial HL340 DB9 (CH340)**, DB9 macho, ~80 cm, Eletrogate. **R$ 16,90** (R$ 16,06 no PIX), em estoque segundo a página. [Eletrogate](https://www.eletrogate.com/cabo-conversor-usb-para-rs232) FATO (página). Opção barata. A página não diz qual transceptor o cabo usa: confira o nível ao receber (seção 3.5). NÃO VERIFICADO.
3. **Conversor RS232 para TTL MAX3232 com DB9 macho**, Baú da Eletrônica. **R$ 9,80** (R$ 8,82 no PIX), "Disponível", vem com jumpers fêmea-fêmea. [Baú da Eletrônica](https://www.baudaeletronica.com.br/produto/conversor-rs232-para-ttl-max3232-com-db9.html) FATO (página). (O equivalente da Eletrogate custa R$ 8,90, mas estava sem estoque: [Eletrogate](https://www.eletrogate.com/conversor-serial-rs232-ttl-max3232).)

Acessório para não soldar nada: **adaptador DB9 fêmea para borne** (bornes de parafuso), Eletrogate, **R$ 7,90**. Encaixa no DB9 macho do cabo ou do módulo. [Eletrogate](https://www.eletrogate.com/modulo-adaptador-db9-serial-rs232-femea-para-borne) FATO (preço lido na página relacionada).

Outra opção FTDI, mais cara e importada: DTech FT232RL DB9 macho 1,8 m, R$ 134,72, vendida e enviada pela "Amazon Global" (vem do exterior). [Amazon.com.br B08T92M9KP](https://www.amazon.com.br/dp/B08T92M9KP) FATO (página).

Mercado Livre: a busca automática foi bloqueada por verificação de segurança. Busque por "cabo usb rs232 db9 FT232RL" e aplique os filtros da seção 3.3. Não consegui ler preços lá.

### 3.3 O que evitar

- **Cabo ou módulo "USB-serial" que é TTL.** Sinais: placa pequena com 4 a 6 pinos (GND, RX, TX, VCC, às vezes DTR), sem DB9; títulos com "USB-TTL", "CP2102", "PL2303HX módulo", "FT232RL módulo". Exemplos reais com "RS232" no nome e saída TTL: [Módulo PL2303HX da Eletrogate](https://www.eletrogate.com/modulo-conversor-usb-rs232-ttl-serial-pl2303hx), [Módulo FT232RL do Baú](https://www.baudaeletronica.com.br/produto/modulo-conversor-ftdi-ft232rl-usbserial.html). Esses só servem atrás de um MAX3232 (opção b). FATO (páginas dizem TTL / "conversor USB para serial TTL").
- **PL2303 falsificado ou antigo no Windows 10/11.** O driver atual da Prolific recusa chips HXA/XA e mostra "PL2303HXA PHASED OUT SINCE 2012. PLEASE CONTACT YOUR SUPPLIER" no Gerenciador de Dispositivos. [Carmanah, suporte](https://support.carmanah.com/article/445-serial-to-usb-adapter-issue) FATO. Cabos DB9 genéricos de R$ 20-35 sem chip declarado costumam ter PL2303 de origem duvidosa ou CH340. DEDUÇÃO.
- **Clones de FT232RL.** Existem cabos "FTDI" com chip copiado. Prefira vendedor com avaliações e envio do Brasil. NÃO VERIFICADO para os anúncios citados.
- **Ligar o DB9 do PC direto a qualquer pino de 3,3/5 V.** O TX do cabo vai a −5 V ou menos e pode danificar entradas lógicas.

### 3.4 111,6 kbaud: funciona em 115 200?

Diferença: 115 200 é 3,2 % mais rápido que 111 607. DEDUÇÃO (aritmética).

Uma UART se ressincroniza no start bit de cada caractere. O erro acumula até o meio do stop bit (9,5 bits): 9,5 × 3,2 % ≈ 0,31 bit. Sobra cerca de 0,2 bit de margem, menos a incerteza de amostragem (1/16 de bit) e a borda lenta do RS-232. **Deve funcionar em 115 200, mas no limite.** Caracteres trocados ou erros de enquadramento são possíveis. Melhor usar a taxa exata. DEDUÇÃO.

Por chip:

| Chip | Taxa personalizada | Melhor valor para 111 607 | Rótulo |
|---|---|---|---|
| **FTDI FT232R** | Sim. Clock de 3 MHz dividido por inteiro + fração ([FTDI AN232B-05](https://ftdichip.com/Documents/AppNotes/AN232B-05_BaudRates.pdf)). | 3 000 000 / 26,875 = **111 628 baud (+0,02 %)** | FATO (regra) + DEDUÇÃO (conta) |
| **PL2303 legítimo (HXD, TA, GC)** | Sim no Linux (driver pl2303 calcula divisor). | ≈ 111 628 baud (conta do driver de memória) | NÃO VERIFICADO |
| **CH340** | Aceita valores não padrão no Linux (driver ch341). No Windows, depende do driver WCH. | ~111 100 ou ~112 100 (erro ~0,5 %) | NÃO VERIFICADO |
| **ESP32** (opção c) | Sim, divisor fracionário a partir de 80 MHz. | praticamente exato | DEDUÇÃO |
| **Arduino Uno** (16 MHz) | UBRR com U2X: 111 111 baud (−0,4 %). Mas a única UART de hardware é a do USB. | — | DEDUÇÃO |

Como pedir a taxa exata:
- Python (pyserial), qualquer sistema: `serial.Serial(porta, 111607)`. O pyserial aceita taxas fora da lista no Linux e no macOS. NÃO VERIFICADO com estes cabos.
- PuTTY (Windows): digite 111607 no campo Speed. NÃO VERIFICADO.
- Se o programa só aceita valores da lista, use 115 200 e veja se o texto sai limpo.

### 3.5 Teste do adaptador antes de chegar perto do scanner

1. Ligue o cabo ao PC. Abra um terminal na porta COM.
2. Multímetro entre DB9 pino 3 (TXD) e pino 5 (GND). **Esperado: −5 a −12 V.**
   - 0 V, +3,3 V ou +5 V: é TTL. Não use no J12.
3. Teste de laço: um fio entre os pinos 2 e 3 do DB9. Digite no terminal. O texto deve voltar.
4. Para o módulo MAX3232: alimente com o mesmo VCC do lado lógico (3,3 V para ESP32; 3,3 ou 5 V conforme o USB-TTL). No DB9 dele, o pino que fica em −5 a −6 V (contra o pino 5) é o TX do módulo. O pino em ~0 V com ~5 kΩ ao pino 5 é o RX. Não confie nas etiquetas TXD/RXD do lado TTL: a Eletrogate diz para ligar "TX/TX e RX/RX" com Arduino ([página](https://www.eletrogate.com/conversor-serial-rs232-ttl-max3232)). FATO (página). No lado TTL, o pino que fica em nível alto (≈ VCC) parado é a saída do receptor: vai ao RX do ESP32/USB-TTL.

---

## 4. Ligação física

### 4.1 Pinos do DB9 e cruzamento

Num cabo USB-RS232 (lado PC, DTE, DB9 macho): **pino 2 = RXD (entrada), pino 3 = TXD (saída), pino 5 = GND**. A sequência 1-9 é DCD, RXD, TXD, DTR, GND, DSR, RTS, CTS, RI. FATO ([descrição do cabo DTech](https://www.amazon.com.br/dp/B08T92M9KP)).

Cruze TX e RX:

| J12 (scanner) | DB9 do cabo USB (macho, lado PC) |
|---|---|
| GND | pino 5 |
| TX do scanner (o de −5,6 V) | pino 2 (RXD do PC) |
| RX do scanner (o de ~5 kΩ) | pino 3 (TXD do PC) |

Os outros pinos do DB9 ficam soltos. O console não usa controle de fluxo (RTS/CTS). No terminal, desligue o controle de fluxo. DEDUÇÃO (o firmware só usa TX/RX do SIO1, relatório 05).

**Primeira ligação: só escuta.** Ligue apenas GND e TX do scanner → pino 2. Deixe o fio do pino 3 desligado. Assim nada chega ao scanner por engano. Só depois, para comandos somente-leitura, ligue o pino 3 ao RX do scanner.

Ordem: scanner desligado → ligar GND → ligar o fio de escuta → ligar o USB no PC → abrir o terminal → ligar o scanner. Um notebook na bateria evita laço de terra com o osciloscópio. DEDUÇÃO.

### 4.2 Conector para os 3 pinos do J12, sem solda na placa

Passo provável: 2,5 a 2,54 mm (seção 1.2). Escolha conforme o que o paquímetro e a foto de frente mostrarem:

1. **Pinos expostos (acessíveis pela borda):** use três jumpers Dupont fêmea (2,54 mm), um em cada pino. Com 3 pinos, a diferença entre 2,50 e 2,54 mm soma 0,08 mm: o encaixe funciona. DEDUÇÃO. Prenda os três com fita para não soltar.
2. **Pinos dentro de um corpo com trava:** compre o plugue fêmea da família certa, com fios já crimpados. Busque "cabo JST XH 3 vias" (2,5 mm) ou "conector KK 2,54 3 vias com fio". Leve uma foto ao vendedor. NÃO VERIFICADO qual família é.
3. **Só para o osciloscópio:** garra tipo gancho (mini-grabber) ou a ponta do próprio osciloscópio encostada no pino. Não use jacaré grande: ele encosta em dois pinos.

Do outro lado, os três fios vão ao **adaptador DB9 fêmea para borne** (R$ 7,90): GND no borne 5, TX do scanner no borne 2, RX do scanner no borne 3. Encaixe no DB9 macho do cabo. Nada soldado. Se preferir solda, solde só no DB9 fêmea avulso (Baú, R$ 2,00), nunca na placa do scanner.

Etiquete os fios com as letras A/B/C do J12 e a função medida.

---

## 5. Resumo do que fazer, em ordem

1. Paquímetro + foto de frente do J12 (passo e família).
2. Passos 0 a 2 desligado: GND (0 Ω), RX (3-7 kΩ), TX (alto); continuidade até IC48 pinos 18/16/17 (ou 8/9).
3. Passo 4: osciloscópio no pino de −5,6 V durante o boot. Procure bit de 8,96 µs.
4. Comprar: cabo FTDI (R$ 98) + DB9 fêmea para borne (R$ 7,90); opcional módulo MAX3232 (R$ 9,80) para o ESP32.
5. Testar o cabo (−5 a −12 V no pino 3; laço 2-3).
6. Ligar só escuta (GND + TX do scanner → pino 2), 111 607 baud (ou 115 200), 8N1, sem controle de fluxo.

---

## English summary

IC48 is most likely a 3222-family RS-232 transceiver (or a 20-pin MAX3232E); all checked candidates share the RS-232 side pinout: T1OUT 17, R1IN 16, T2OUT 8, R2IN 9, GND 18, V− 7. J12 is a white 3-way, probably right-angle header with an estimated 2.5–2.54 mm pitch (2.0 mm ruled out by photo scale against J5). Identify pins powered off (GND ≈0 Ω, RX 3–7 kΩ, TX high), confirm continuity to IC48 pins 18/16/17, then scope the −5.6 V pin at boot for 8.96 µs bits with a positive start bit. Buy a true-level FTDI FT232R USB-RS232 DB9 cable (DSD TECH SH-RS232A, R$ 98 on Amazon.com.br), set 111 607 baud (FTDI gives 111 628, +0.02 %); 115 200 is a marginal 3.2 % off. Connect listen-only first (J12 GND → DB9 pin 5, scanner TX → DB9 pin 2) through a DB9-to-screw-terminal adapter, with no soldering on the board.
