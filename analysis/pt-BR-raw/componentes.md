# Placa-mãe SUCF01 (HP Designjet 815mfp / Contex Cougar-Chameleon) - levantamento por fotos

Legenda: **FATO** = marcação lida na foto (arquivo citado). **DED** = dedução (explico a base). **?** = não verificado.
Abreviações de arquivos (prefixo de 8 caracteres em /mnt/user-data/uploads): fd5bb7dd = vista geral; 16a938d3 = CPU/FPGAs; 98adf11a = lado J21/IC5; e29088db = idem, mais perto; 4927f9db = J13-J16/J18/IC76; 96eeb895, bb06deb4, c7c55faf = recortes (J12/J5/SW/IC36); 23c25509 = tabela de tensões; 7b8ee6e0 = etiqueta da fonte.

**Orientação:** as fotos da placa estão giradas 180° em relação à Fig. 3-8 do manual (J13-J16 ficam embaixo à direita, J21 à esquerda, CPU embaixo ao centro).
**Placa:** adesivo "SUCF01" sobre o APEX (16a938d3) = variante F, revisão 01 (segundo a codificação do manual, seção 3.1). O manual não lista a variante F entre os modelos (3.7.4); o `sixth.tbl` do firmware lista linhas F00.

## 1. Componentes (CIs)

| Ref | Marcação visível (foto) | Função provável | Certeza |
|---|---|---|---|
| IC2 | Intel `QU80386EX25`, "i386 EX", "TB" (fd5bb7dd, 16a938d3) | **CPU** (a IC2 não é FPGA). Encapsulamento QFP (132 pinos? contagem de pinos não feita) | marcação: alta; pinos: baixa |
| IC5 | Adesivo `SUC.008-1` cobre o corpo. Sob o adesivo aparece o canto de um logotipo triangular e um TSOP largo (98adf11a, e29088db). Contorno de moldura no silkscreen | **Flash do firmware** (bloco FLASH/PAR.BLOCK/BOOT da Fig. 3-9). Modelo e tamanho **ilegíveis**. O CtxPrgm.exe aceita só flash de 2 MB ou 4 MB (strings do executável); o firmware 6G_1094.fir ocupa 0x20000-0x1CFFD4 | adesivo: fato. Modelo: não sei. 2 ou 4 MB: fato do CtxPrgm. Qual dos dois: não sei |
| IC6, IC7 | ST `M68AW511 AM70NC6` (98adf11a, e29088db) | RAM do 386EX: duas SRAM x16 de 70 ns, formando barramento de 32 bits. A família M68AW51x é SRAM 3 V; o datasheet que li é do M68AW512M (8 Mbit, 512K x16), não do 511 | marcação: alta. 8 Mbit: média |
| IC4 | Adesivo `SUC.001-1` (16a938d3, fd5bb7dd); sob o adesivo há logotipo Altera e "EP.." | CPLD/FPGA programado. Fica ao lado de X1/X2 e do TP3, perto das etiquetas ENSHFT/SCANVAL1. DED: temporização/varredura do CCD | marcação: alta. Função: baixa |
| IC36 | Adesivo `SUC.006-1` (lido girando o recorte de e29088db); sob o adesivo "EP.." e logotipo Altera | CPLD/FPGA programado, ao lado de J21 e J1. DED: módulo de interface/DMA com a placa IM | marcação: alta. Função: média-baixa |
| IC47 | Altera FLEX `EPF6016ATC100-3` (16a938d3, 98adf11a) | FPGA FLEX 6000 de 100 pinos TQFP, entre IC3 e IC8 e junto dos LEDs D3-D5, de TP1-TP9 e do SHFTCLR1. DED: lógica de periféricos (teclado/stepper/contador de posição) | marcação: alta. Função: baixa |
| IC69 | Altera APEX `..K200EFC484-?` (grau de velocidade ilegível), adesivos "SUCF01" e "605218B070" (16a938d3) | FPGA principal (pipeline de aquisição: reamostragem, gama, índice, interpolação). Núcleo 1,8 V (APEX_SUP) | alta |
| IC76 | Micrel `MIC 29302WU 0540` (4927f9db) | Regulador LDO ajustável de 3 A, TO-263-5. DED: gera **APEX_SUP 1,8 V** (ver seção 2) | modelo: alta. Rail que ele gera: média |
| IC48 | TSSOP-20 **sem marcação legível** (z_ic48, 96eeb895) | Desconhecido. Ao lado do IC72 (pegada vazia) e dos TP13-TP19. DED fraca: transceptor/driver de linha para o conector J5 | baixa |
| IC72 | **Pegada vazia** (bb06deb4, 98adf11a), mesmo desenho que o IC48 (fileira de pads de 10 pinos) | Não montado | fato |
| IC12 | SO-8 sem marcação legível (z_ic12), ao lado de um capacitor de 100 µF | Desconhecido | baixa |
| IC57 | SOT-23 de 6 pinos, ao lado da CPU (z_ic57), sem marcação | Desconhecido. Candidato a supervisor de reset (ver seção 4) | baixa |
| IC73 | SOT-23 pequeno junto aos LEDs D3-D5 (z_ic73), sem marcação | Desconhecido | baixa |
| IC10, IC11, IC15, IC16, IC40, IC44, IC45, IC49, IC3, IC8 | Fairchild `LCX16245` (74LCX16245) | Buffers/transceptores de 16 bits, 3,3 V. IC3 e IC8 são os dois que ladeiam o IC47 (adjacência de rótulos em 98adf11a) | marcação: alta. Atribuição por rótulo: média |
| IC1, IC9 | Dois SSOP-20 pequenos com `LCX245` (16a938d3) | 74LCX245 octais. O mapeamento IC1/IC9 pelos rótulos é ambíguo | média-baixa |
| IC24, IC37, IC38, IC79 (e outros) | `LCX16374` | Registradores D de 16 bits | marcação: alta. Lista de refs: média |
| IC39, IC41?, IC42, IC43, IC46 | TI `LVT16952` (marca "63JX27K") | Transceptor/registrador de 16 bits | marcação: alta. Lista: média |
| IC23, IC32, IC78 | Fairchild `FST16232` ("FE89AB") | Chave de barramento FST (multiplexador/demultiplexador). Função exata não verificada | média |
| IC50-IC53 | Fairchild `LCX16646` (4927f9db) | Transceptor/registrador de 16 bits | alta |
| IC55, IC56 | Fairchild `74ACTQ16245` ("PF3AB") | Buffer de 16 bits com níveis TTL 5 V. Indica fronteira com lógica de 5 V (câmeras J13-J16) | marcação: alta. Função: média |
| IC25, IC26, IC34, IC35 | ISSI `IS61LV5128AL-10TLI` (98adf11a) | SRAM 512K x8, 3,3 V, 10 ns. Quatro chips = 2 MB. DED: "double buffer" da Fig. 3-9 | marcação: alta. Função: média |
| IC54, IC63, IC65 | ISSI `IS63LV1024L-10TL` (fd5bb7dd, 4927f9db) | SRAM 128K x8, 3,3 V | marcação: alta. Refs: média |
| IC58, IC59, IC60, IC61, IC64, IC66, IC67, IC68, IC70, IC71 | OKI `M54V12222B-25` (16a938d3, 4927f9db) | Field memory (FIFO de linha) OKI MSM54V12222B-25: 3 Mbit, 256K x12, serial. É **memória de imagem do pipeline**, não RAM da CPU | marcação: alta. Lista de refs: média |
| IC62 | Alliance `AS7C4098A-12TC` (4927f9db) | SRAM 256K x16, 12 ns, TSOP-II 44. Pelo código "7C4098A" seria a versão 5 V (?) | marcação: alta |
| IC18-IC22, IC27-IC31, IC33 | TSSOP-16 `LVC161` ("AZ32302") (98adf11a) | DED: 74LVC161 contador binário de 4 bits (contadores de endereço do buffer duplo). Contagem exata não feita | média-baixa |
| IC77 | TSSOP-48 com marcação ilegível (4927f9db) | Buffer de 16 bits (família não identificada) | baixa |
| X1 | Oscilador EPSON `50.0000 B 2PC F154G` (16a938d3, fd5bb7dd) | 50 MHz. DED: entra no CLK2 (pino 115) do 386EX, que gera 25 MHz. O 25 MHz está de acordo com o `EX25` | marcação: alta. Destino: média |
| X2 | Oscilador EPSON `40.0000 ...` (marcação parcialmente legível, 16a938d3) | 40 MHz? Destino desconhecido | baixa |
| D3, D4, D5 | LEDs SMD vermelhos (16a938d3), junto ao IC47 | LEDs de sinal/depuração (manual 3.7.7) | fato |
| Q1-Q8 | SOT-23 e arrays `1001`/`4701` junto a SW1/SW2 (bb06deb4) | Função desconhecida | - |

Marcas vermelhas em laço (ENSHFT, SCANVAL1, SHFTCLR1, +3, +5, APEX_SUP, APEX_PLL) são pontos de teste de fio (fd5bb7dd, 4927f9db).

## 2. Árvore de alimentação

Fonte (7b8ee6e0): Impact **PPQ-1003D**: V1 +3,3 V 10 A, V2 +5 V 10 A, V3 +12 V 2 A, V4 +24 V (corrente parcialmente legível). Entra na SUC por **J18** (Molex 2x4, 8 vias). A pinagem do J18 não está no manual: **não sei**.

Medidas do usuário (23c25509, painel apagado / aceso): 12V_CAM 12,19/12,16 V; 5V_CAM 5,27/5,26 V; +3 3,23/3,21 V; +5 5,03/5,01 V; APEX_SUP 1,79/1,79 V. O APEX_PLL **não foi medido**. Tolerâncias do manual (3.7.1): 12 V +1/-0; 5,3 V +0/-0,2; +3 3,3 V ±0,1; +5 5,1 V +0,1/-0,2; APEX_SUP 1,8 V ±0,1; APEX_PLL 1,8 V ±0,05. Pontos de teste (Fig. 3-8): fila de laços vermelhos ao lado do IC76 (rótulos 12V_CAM, 5V_CAM, +3, +5, APEX_SUP); APEX_PLL perto do TP10 e do cap de 100 µF no meio da placa; GND2 junto ao IC54 / IC64.

- 12V_CAM e 5V_CAM vêm direto da fonte, via J18, para as câmeras (fato: manual 3.7.1).
- **+5 = 5V_CAM menos cerca de 0,24 V** (5,27 para 5,03 V): DED forte de queda em diodo Schottky em série, ou equivalente. O manual diz "derivado de 5,3 V na SUC".
- **CPU:** o datasheet da Intel (27242004) especifica 25 MHz somente com Vcc de 4,5 a 5,5 V (3,0-3,6 V só chega a 20 MHz). Como o chip é um `EX25`, **DED: o 386EX é alimentado pelo +5, não pelos 3,3 V** (contradiz a hipótese anterior; sem medir o pino Vcc da CPU não é fato). Os 74ACTQ16245 (IC55/56) e os `LCX` ("5 V tolerante") sustentam a coexistência 5 V / 3,3 V.
- **+3 (3,3 V):** lógica LCX/LVT/LVC, SRAM ISSI, field memories OKI, FLEX IC47 e VCCIO do APEX.
- **APEX_SUP 1,8 V:** DED média de que sai do **IC76** (LDO ajustável de 3 A, único regulador de potência grande, ao lado do ponto de teste APEX_SUP). Entrada provável: 3,3 V (**?** não rastreado). Se ele fosse a fonte do +5, a queda de 0,24 V não seria de diodo.
- **APEX_PLL 1,8 V:** origem desconhecida. Pode ser filtro LC/RC de APEX_SUP ou um regulador pequeno (IC73?). **Não sei.**

## 3. Conectores (o manual **não descreve os conectores da SUC**; abaixo, tipo físico = fato, função = DED pelo diagrama de blocos Fig. 3-9 e pela Fig. 2-5)

| Ref | Tipo físico (foto) | Função |
|---|---|---|
| J13-J16 | 4 IDC longos empilhados, aprox. 2x20 (estimado pelo comprimento, contagem não confirmada) (4927f9db) | Cabos das 3-4 placas de câmera (CBE/CBF). Diagrama: "camera connectors". Alta |
| J18 | Molex Mini-Fit 2x4, branco (4927f9db) | Entrada de força da SMPS (3,3 / 5,3 / 12 V, GND; 24 V ?). Alta no tipo, pinagem desconhecida |
| J19 | Conector branco de 2-3 vias, junto ao J18 (4927f9db) | Desconhecido. Perto dos pontos de 12V_CAM/5V_CAM: talvez saída de força. Baixa |
| J21 | Conector longo de borda, 2 fileiras (e29088db) | Interface com a placa IMB/IMD (barramento de endereço/dados e DMA0/DMA1). Alta |
| J4, J8 | Dois IDC 2x(8 a 10) pretos, no canto oposto ao J13 (e29088db, fd5bb7dd) | Os conectores "SKC" (teclado/SKD) e "LME" (motor de passo/lâmpada) do diagrama. Qual é qual: **não sei** |
| J5 | IDC 2x13 (26 vias), borda inferior no layout (c_top, 98adf11a) | Desconhecido; perto de TP13-TP19, IC48 e IC72 (vazio). Candidatos: LME, serial/depuração |
| J6, J7, J9, J10 | 4 conectores brancos de 3 pinos em fila (c_conn) | DED: sensores (espessura, guia do original, NTC), uma linha cada. Atribuição desconhecida |
| J11, J17 | 2 conectores brancos de 3 pinos junto à CPU (c_conn) | Idem. Na Fig. 3-8 aparecem dentro do balão "SUCH Layout" (locais comuns às variantes) |
| J12 | 3 pinos, junto de SW2 e do GND3 (96eeb895) | Sem cabo no seu equipamento. Pode ser SCR (leitor de smart card; manual 3.11.5 indica LED de cartão). Baixa |
| J1 | Cabeçalho 2x5, 10 pinos, junto ao IC36 (c7c55faf) | DED: JTAG/ByteBlaster do IC36. Média-baixa |
| J24 | **Matriz de furos vazia** (4927f9db, canto), sem conector soldado | Footprint não montado. A Fig. 3-8 o desenha montado. Função: **não sei** |
| J20, J22 | Não existem nas fotos desta placa | Aparecem só no balão SUCH da Fig. 3-8 |

## 4. Reset / boot / depuração

- **Manual (3.2, 3.11.4):** SW1 e SW2 da SUC são "Download Control Switches": o CtxPrgm.exe os lê só para checar compatibilidade firmware x hardware; vêm ajustados de fábrica. **Não selecionam boot.** Para forçar o modo boot: **SW7 = ON** na chave de ID SCSI da placa do leitor de smart card (SCR), religar. SW8 = reservado, ambos lidos só na energização.
- **FATO (bb06deb4, 96eeb895):** os footprints de **SW1 e SW2 estão sem chave** (só pads brancos, 2x8 cada). Há arrays de 4,7 kΩ ("4701") e 1 kΩ ("1001") por perto.
- **Dica do firmware (`sixth.tbl`, no zip enviado):** linhas `F00-0x1B` e `F00-0x25` (e `A00-0x10...` etc.): DED forte de que o byte depois da variante é o código lido de SW1/SW2 e que o CtxPrgm.exe (strings: "Hardware variant/revision SU%c%.4s (%dth, %02Xh, %02Xh)") usa esse código para escolher o firmware. Com SW1/SW2 sem chave o código lido pode não coincidir com nenhuma linha (?) e o download pode recusar ("not supported by this scanner hardware").
- **Reset:** **não sei quem gera o RESET.** Nenhum supervisor com marcação legível. Candidatos sem marcação: IC57 (SOT-23-6 junto à CPU), IC12 (SO-8), IC73 (SOT-23). No 386EX PQFP-132 (datasheet 27242004, Tabela 1): **pino 110 = RESET**, 114 = WDTOUT, 115 = CLK2.
- **Serial do 386EX (PQFP-132, Tabela 1):** TXD1 = pino 112 (DACK1#/TXD1), RXD1 = pino 118 (DRQ1/RXD1), TXD0 = pino 131 (P2.6), RXD0 = pino 129 (P2.5). A numeração vale se IC2 for PQFP-132 (**?** pinos não contados).
- **Firmware 6G_1094.fir** (Intel HEX, 0x20000 a 0x1CFFD4): conta `mov dx,imm16` com F8F8h/F8FDh 292/580 vezes e F4F8h/F4FDh 21/36 vezes. Se esses endereços forem de SIO0 e SIO1 (de memória, **?** não conferi no manual do 386EX), o firmware usa muito mais a **SIO0 (pinos 129/131)** que a SIO1. Há mensagens do kernel ETS ("Swapping to host console"). Vale sondar os dois pares.
- **Pistas/componentes entre pinos 112/118 (ou 129/131) e um conector:** **não rastreado nas fotos.** Hipótese de trabalho (fraca): driver de linha IC48/IC72 e conector J5, porque IC72 é um footprint vazio ao lado do IC48 e do J5.

## 5. O que ainda não sei, e a foto que resolveria

1. **Modelo/tamanho do flash IC5:** foto macro (zoom 3x, luz rasante) da lateral do IC5 e o canto sob o adesivo; ou levantar o adesivo com cuidado. Também fotografar a pegada para contar pinos (TSOP-48/56).
2. **Marcas do IC4, IC36, IC47 (sob o adesivo / desbotadas):** macro perpendicular ao chip, luz de lado. Idem IC12, IC57, IC73 e IC48 (marcações sem relevo).
3. **Quem gera o reset:** foto de cima da CPU com os 4 lados nítidos e o verso da placa sob o pino 110; seguir a pista do pino 110 até um CI/botão. Medir o pino 110 em ligação/desligamento.
4. **Contagem de pinos de IC2 (132 ou 144):** foto reta de um dos lados com os pinos legíveis; ou ler o código do encapsulamento ("QU").
5. **TXD1/RXD1 (e TXD0/RXD0) até conector:** fotos do **verso** da placa na região da CPU e no J5/IC48/IC72, luz rasante; ou continuidade dos pinos 112/118/129/131 com o multímetro até J5/J12/J19.
6. **Pinagem do J18 e funções de J4/J5/J6-J11/J12/J19:** fotos do verso de cada conector (cobre) e dos rótulos de pino (pino 1) no silkscreen; continuidade de J18 com os laços 12V_CAM/5V_CAM/+3.
7. **IC76 (entrada/saída) e origem do APEX_PLL:** foto do verso na região do IC76 e do APEX_PLL (TP10, componentes SMD vizinhos), ou medir a tensão nos pinos do IC76 e no laço APEX_PLL.
8. **X2 (frequência) e destino de X1/X2:** foto macro de X2 e das pistas de saída.
9. **SW1/SW2 sem chave:** foto do verso e dos pads com um multímetro (continuidade para os arrays 4701), para saber o nível lógico lido com a chave ausente.
10. **J24 (vazio):** confirmar visualmente (foto reta do footprint) e dizer se há componentes ao redor (diodos, resistores) montados para ele.
