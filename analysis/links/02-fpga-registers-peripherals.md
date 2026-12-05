# 02 - Registradores de FPGA / CPLD e periféricos (SUCF01, firmware 6G_1094)

English version: [02-fpga-registers-peripherals.en.md](02-fpga-registers-peripherals.en.md)

## Resumo (pt-BR)

- Os registradores 0x240-0x2F0 (CS1) são testados e usados ANTES de carregar os FPGAs, e dois deles (0x2C0 e 0x2E0) são justamente os pinos de configuração dos FPGAs. Logo, não ficam no FLEX nem no APEX: ficam em lógica não volátil (CPLD IC4/IC36 e/ou registradores discretos LCX16374/LCX16245). Qual chip exato: não verificado.
- O firmware chama esses registradores de "SU register 1, 2, 3, 6, 8" (0x240, 0x250, 0x260, 0x2C0, 0x2E0) e "Reg5" (0x280).
- A carga dos FPGAs é serial por bit-bang: 6k por 0x2C0 bits 15/14/13, 20k por 0x2C0 bits 12/10/9, FPGA das câmeras (CB) por 0x2E0 bits 1/5..2/0. Status e done são lidos em pinos do 386EX (P3.5, P1.2, P1.7, P2.7) e em 0x280 bits 10/11.
- Os blocos 0x8000.. ("FPGA1") e 0x8080.. ("FPGA3": motor de passo e contador de posição) só existem depois da carga.
- Painel: a tarefa `pbl` mantém uma palavra de 8 bits de LEDs e a envia em série por 0x240 (bit 15 = dado, bit 10 = clock); as teclas voltam por 0x280 bit 3. A classe do erro escolhe uma linha de uma tabela de piscadas (Ready pisca 1x = SUC, 2x = CB, 3x = ID, 4x = IM, 5x = smart card).
- Sensores de papel: 0x280 bits 6..9, ativos em nível baixo. Bit 8 gera EXT_THICK_ON/OFF (guia do original levantada).
- Placa LM (J4): lâmpada = 0x250 bit 2 (0 = ligada); identificação "Variant/Revision/Status" por um enlace de 3 fios (0x2C0 bit 5, 0x280 bit 12, 0x8080 bit 12), que divide linhas com o motor de passo.
- Não verificado: qual CI implementa cada registrador, quais sinais vão para D3-D5 e a pinagem de J4/J5/J6-J10/J8.

## Convenções

- HEX = endereço no mapa de arquivo de `6G_1094.bin` (offset no arquivo = HEX - 0x20000, VA = 0x400000 + HEX). RAM = endereço na imagem da RAM inicializada.
- **FATO** = lido na desmontagem ou num arquivo (endereço ou arquivo indicado). **DEDUÇÃO** = inferência, com a base indicada. **NÃO VERIFICADO** = não estabelecido.
- Numeração de bits com bit 0 = LSB. "RMW" = leitura-modificação-escrita (`in`, máscara, `out`).
- Ferramentas usadas (todas recebem caminhos como argumentos): `tools/links/l02_adis.py` (desmontagem anotada), `tools/links/l02_regscan.py` (varredura de acessos e máscaras por porta), `tools/links/l02_pbl_table.py` (tabelas da tarefa de LEDs).

## 1. Qual chip implementa qual registrador

### 1.1 Evidências

| # | Afirmação | Rótulo |
|---|---|---|
| 1 | O chip select CS1 decodifica E/S 0x200-0x2FF, 16 bits, 5 wait states; CS6 decodifica 0x8000-0xBFFF, 16 bits, 6 wait states (valores escritos em HEX 0x448E8..0x449B7; decodificação em `portas.md`). | FATO (valores), DEDUÇÃO (polaridade da máscara) |
| 2 | A inicialização de portas do `hsu` (HEX 0x449B8) escreve 0x240, 0x250, 0x260, 0x2C0, 0x2E0 como primeira ação de hardware depois que o console sobe. | FATO |
| 3 | O autoteste "SU registers..." (HEX 0x5EA9C) faz uma escrita/releitura de bit andante em 0x240, 0x250, 0x260, 0x2C0, 0x2E0 e os chama de registrador 1, 2, 3, 6, 8 (HEX 0x5DD8C, 0x5DEAC, 0x5DF0C, 0x5DF6C, 0x5DFCC). Ele roda antes de `hsu initializing FPGAs` (HEX 0x44FA8) na tarefa `ini`. | FATO |
| 4 | Os pinos de configuração dos FPGAs são bits de 0x2C0 e 0x2E0 (seção 5). Um registrador que aciona nCONFIG/DCLK/DATA de um FPGA não pode estar dentro desse FPGA. | FATO + DEDUÇÃO |
| 5 | 0x280 é chamado de "Reg5" pelo firmware (string em RAM 0x13DFC, usada em HEX 0x4E452). Então 0x270 é o registrador 4. | FATO (Reg5), DEDUÇÃO (Reg4) |
| 6 | 0x280, 0x270 e 0x2F0 são lidos na inicialização do `mml` (HEX 0x37398..0x373F5) e no teste do teclado (HEX 0x296D8), ambos antes da carga dos FPGAs. | FATO |
| 7 | Logo depois de o FPGA 6k informar CONF_DONE, o carregador escreve 0 em 0x8001 e 0x8002 (HEX 0x44B5B..0x44B6B), antes de o 20k ser carregado. | FATO |
| 8 | Os autotestes "FPGA1 registers" (0x8000, 0x8001, 0x8002; HEX 0x5EC6C) e "FPGA3 registers" (0x8086, 0x8088, 0x808E, 0x8090; HEX 0x5ED3C) só rodam depois das duas cargas (chamados de HEX 0x450B6..0x450C3). | FATO |
| 9 | A placa tem vários registradores de 16 bits 74LCX16374 e buffers 74LCX16245, além das duas peças Altera etiquetadas IC4 e IC36 (`componentes.md`). | FATO (leitura de foto feita por outra nota) |

### 1.2 Conclusão

- Os registradores 0x220-0x2F0 são implementados em lógica que está ativa ao ligar: os CPLDs IC4 (SUC.001-1) / IC36 (SUC.006-1) e possivelmente peças discretas LCX16374 (escrita) / LCX16245 (releitura), com o CPLD fazendo a decodificação de endereço. **DEDUÇÃO** pelos itens 2, 3, 4, 6, 9.
- Qual de IC4 ou IC36 os contém: **NÃO VERIFICADO**. Indício fraco: os bits 2-4 de 0x2C0 só são usados pelos drivers do módulo de interface (seção 2.6) e IC36 fica ao lado de J21 (conector da IM).
- 0x8000-0x8002 ficam dentro do FLEX 6k (IC47). **DEDUÇÃO** pelo item 7 (escrevê-los entre as duas cargas só faz sentido se o 6k os implementa).
- O resto de 0x8003-0x8027 e 0x8080-0x8090: num FPGA carregado, mas 6k ou 20k é **NÃO VERIFICADO**. O firmware chama os blocos de "FPGA1" (0x8000..) e "FPGA3" (0x8080..), nomes herdados de placas mais antigas com FPGA01..FPGA08 (textos de erro 22-28).
- Nota: a folha de tarefas chama o IC47 de EPF6010A; `componentes.md` lê a marcação do encapsulamento como EPF6016ATC100-3. O firmware só diz "6k". A imagem do 6k tem 32385 bytes nos pacotes legados. **FATO** (tamanhos de arquivo em `agents/fpga/bin/seg`).

## 2. Tabela de registradores

Os nomes de módulos seguem `modulos.md`. Os endereços são exemplos, não listas completas.

### 2.1 0x240 - "SU register 1" (leitura/escrita, 16 bits)

| Bit | Dir | Significado | Onde (HEX) | Rótulo |
|---|---|---|---|---|
| 15 | W | Saída de dado serial do painel | 0x50EEC (troca de LEDs/teclas do pkb), 0x50D9C | FATO (papel deduzido do laço de deslocamento) |
| 10 | W | Clock serial do painel | idem | FATO |
| 14, 12, 9 | W | Zerados junto com 15 e 10 (máscara 0x29FF) em todo acesso ao painel | 0x50D16.. | FATO; finalidade NÃO VERIFICADA |
| 15..9 | W | Linhas de coluna/dado do driver alternativo de painel (matriz) | 0x5119C | FATO |
| 7..5 | W | Seleção de 3 bits do driver alternativo de painel | 0x5119C | FATO |
| 13, 11 | W | Duas linhas do objeto sensor/guia montado em 0x5412F (com P3.7 e P1.3 do 386EX) | 0x540EC | FATO (atribuição), DEDUÇÃO: enlace parecido com I2C com o controlador de guia ATAC |
| 8 | W | Pulso curto (liga, atraso, zera) | 0x44813 (`0x44748(1,..)`) | FATO; destino NÃO VERIFICADO |
| 3 | W | Bit de dado de um código de depuração de 2 fios (com 0x260 bit 15) | 0x446A8, 0x44748 | FATO; ver seção 2.9 |
| 1 | W | Ligado durante o quadro de depuração e na entrada/saída do desligamento | 0x44769, 0x33FF5, 0x34160 | FATO; destino NÃO VERIFICADO |
| todos | W | Valor inicial 0 | 0x449CB | FATO |

O teste de registrador exclui os bits 8 e 1 (máscara 0x102, HEX 0x5DD97). **FATO**.

### 2.2 0x250 - "SU register 2" (leitura/escrita, 16 bits)

| Bit | Dir | Significado | Onde (HEX) | Rótulo |
|---|---|---|---|---|
| 2 | RW | Controle da lâmpada, 0 = lâmpada ligada, 1 = desligada. Chamado de "Lamp bit" pelo autoteste. Preservado na inicialização. | 0x44858 (liga/desliga lâmpada), 0x5EB6D, 0x449D4 | FATO |
| 4..3 | W | Código de 2 bits da velocidade do ventilador; também escrito por `set sol feed` (bit 3) e `set sol gear` (bit 4) | 0x4A609 (`fan`), 0x5D79B (tratador de estado da LM), 0x4CDA0, 0x4CE43 | FATO; os dois usos dependem do modelo (DEDUÇÃO) |
| 7..5 | W | Código de corrente do motor de passo. 0xE0 é escrito na parada do motor e antes da comunicação com a LM | 0x59B71, 0x5998A, 0x59E51, 0x5D621 | FATO (das imprime "current %d") |
| 9, 8 | W | Pulsados em nível baixo e depois alto nos testes de buffer | 0x4A138, 0x4A156, 0x6633F | FATO; DEDUÇÃO: reset do buffer duplo 0/1 |
| 13 | W | Alternado nos mesmos testes | 0x4A0EF | FATO; finalidade NÃO VERIFICADA |
| outros | W | Valor inicial (in AND 4) OR 0x7F2 | 0x449D4 | FATO |

### 2.3 0x260 - "SU register 3" (leitura/escrita, 16 bits)

| Bit | Dir | Significado | Onde (HEX) | Rótulo |
|---|---|---|---|---|
| 15 | W | Clock/segundo bit do código de depuração (com 0x240 bit 3) | 0x446A8, 0x44748 | FATO |
| 14 | W | Ligado por testes de hardware | 0x6DB74 (hts) | FATO; finalidade NÃO VERIFICADA |
| 10, 9, 8 | W | Três saídas comutadas em sequência no desligamento e no religamento | 0x33F03..0x33F4D, 0x34098, 0x340C8, 0x340F8 (pss), 0x43114 (ini) | FATO; DEDUÇÃO: linhas de alimentação/habilitação; destino NÃO VERIFICADO |
| 7, 6 | W | Ligados uma vez na inicialização | 0x44A0D | FATO |
| 3, 1 | RW | Preservados na inicialização; alterados pela tarefa da interface SCSI | 0x449E6, 0xAEF9B..0xAF00B | FATO |

### 2.4 0x270 - registrador 4 (só leitura, 16 bits)

| Bit | Significado | Onde (HEX) | Rótulo |
|---|---|---|---|
| 7..0 | "SCSI switch setting": se 0xFF, usa-se o valor guardado/padrão | 0x37768 (mml) | FATO; DEDUÇÃO: chave DIP da placa leitora de smart card (manual 3.11.4) |
| 10..8, 15 | Parte do código de variante da placa (seção 2.8) | 0x373B8..0x373DD | FATO |
| 13 | Entrada de sensor para o tipo de hardware 2, ativa em nível baixo | 0x541EB | FATO |
| 14 | Entrada extra do painel (sexto bit do vetor de entradas do painel) | 0x50D78 | FATO |

### 2.5 0x280 - "Reg5" (só leitura, 16 bits)

| Bit | Significado | Onde (HEX) | Rótulo |
|---|---|---|---|
| 0, 1, 2, 5 | Entradas do painel (o driver de matriz lê os bits 0 e 5; o caminho da tecla de energia lê os bits 1 e 2) | 0x5123F..0x5130C, 0x51160 | FATO |
| 3 | Entrada de dado serial do painel (teclas, chave de ID, revisão) | 0x50D51, 0x50E2D | FATO |
| 9..6 | Quatro entradas de sensor, ativas em nível baixo (seção 4) | 0x541C4, 0x54212 | FATO |
| 10 | Status do FPGA da CB (placa de câmera) | 0x44EA5, 0x451B1 | FATO |
| 11 | Done do FPGA da CB | 0x44EB9 | FATO |
| 12 | Entrada de dado serial da LM. Também mostrado por `fantest` e usado no código de variante | 0x44348 (tabela de pinos), 0x4E43B, 0x373AB | FATO |
| 15..13 | Parte do código de variante da placa; o bit 13 também é mostrado por `fantest` | 0x373B0, 0x4E444 | FATO |

### 2.6 0x2C0 - "SU register 6" (leitura/escrita, 16 bits)

| Bit | Dir | Significado | Onde (HEX) | Rótulo |
|---|---|---|---|---|
| 15 | W | nCONFIG do FPGA 6k (pulsado em nível baixo) | 0x44A83, 0x44A9C | FATO |
| 14 | W | DATA do FPGA 6k | 0x44BEF | FATO |
| 13 | W | DCLK do FPGA 6k | 0x44BF5 | FATO |
| 12 | W | nCONFIG do FPGA 20k | 0x44C88, 0x44CA1 | FATO |
| 10 | W | DATA do FPGA 20k | 0x44DBF | FATO |
| 9 | W | DCLK do FPGA 20k | 0x44DC5 | FATO |
| 11 | W | Zerado por testes de hardware, ligado no reboot | 0x6DBA2, 0x425EB | FATO; finalidade NÃO VERIFICADA |
| 6..5 | RW | Código de micropasso do motor de passo (das imprime 1 << código "micro steps") | 0x59BA6, 0x59CB4 | FATO |
| 5 | W | Saída de dado serial da LM (mesmo bit) | 0x443AB (tabela de pinos: porta 0x2C0, bit 5) | FATO |
| 4, 3, 2 | W | Linhas de controle do módulo de interface; o bit 4 é zerado no reboot | 0xAB440 (pus), 0xB7F30.. (dfi), 0x425DF | FATO; função exata NÃO VERIFICADA |
| todos | W | Valor inicial 0x9064 | 0x449F6 | FATO |

O teste de registrador exclui os bits 15 e 12 (máscara 0x9000, HEX 0x5EB00). **FATO**.

### 2.7 0x2E0 - "SU register 8" (leitura/escrita, 16 bits)

| Bit | Dir | Significado | Onde (HEX) | Rótulo |
|---|---|---|---|---|
| 0 | W | DCLK do FPGA da CB | 0x44F85 | FATO |
| 1 | W | nCONFIG do FPGA da CB | 0x44E3B, 0x44E54 | FATO |
| 5..2 | W | DATA do FPGA da CB, o mesmo bit em quatro linhas | 0x44F7F | FATO; DEDUÇÃO: uma linha por conector de câmera J13-J16 |
| 6 | W | Linha 4 do smart card | 0xB48AB | FATO |
| 7 | W | Linha 3 do smart card (invertida, atraso de 10 ms na liberação) | 0xB484F | FATO; DEDUÇÃO: reset ou alimentação |
| 8 | W | Clock do smart card (linha 2) | 0xB47FA, 0x5CE12 | FATO |
| 10..9 | RW | Página/seleção de 2 bits usada com o acesso à RAM LIN e de gama | 0x66DAA, 0xA5994, 0x66D75 | FATO |
| 14 | W | Usado nos testes da RAM de gama | 0x67337 | FATO |
| 15 | W | Usado nos testes da RAM de índice | 0x5F857 | FATO |
| todos | W | Valor inicial 0x82 | 0x44A00 | FATO |

O dado do smart card não está neste registrador: ele usa a porta 1 bit 6 do 386EX (escrita em P1LTC 0xF862, leitura em P1PIN 0xF860), com a tabela de pinos empilhada em HEX 0x37710. **FATO**.

### 2.8 0x2F0, 0x220, 0x230 (só leitura) e 0x600

| Porta | Significado | Onde (HEX) | Rótulo |
|---|---|---|---|
| 0x2F0 bits 7..0 | Número de revisão da placa, guardado em RAM 0x48720 | 0x373F5 | FATO |
| 0x2F0 bits altos | Nibbles altos de dois contadores de 20 bits cujas palavras baixas são 0x220 e 0x230 | 0x4E2F6..0x4E327 | FATO; DEDUÇÃO: contadores de preenchimento do buffer duplo (`pcd status`) |
| 0x600 | Porta de dados única de 16 bits em CS2, lida e escrita por pts/hts/psp | 0x56654, 0x2CE3A | FATO; função NÃO VERIFICADA |

Código de variante da placa (HEX 0x37398): `code = (0x280.12 << 7) | (0x280[15:13] << 4) | (0x270.15 << 3) | 0x270[10:8]`, guardado em RAM 0x4925C; a letra da variante é `0x40 + (code AND 0x1F)` (RAM 0x48334). Para uma placa marcada SUCF01, os valores esperados são a letra 'F' (bits baixos do código = 6) e a revisão 1. **FATO** (fórmula), **DEDUÇÃO** (valores esperados, pela etiqueta).

### 2.9 Saídas de depuração e LEDs D3-D5

- `0x446A8(n)` (HEX) escreve um código de 2 bits em 0x260 bit 15 e 0x240 bit 3; é chamada 26 vezes, todas a partir de código do módulo de interface (0xAB453..0xBD349). **FATO**.
- `0x44748(0, code)` envia um código de 4 bits em série (quadro = 0x240 bit 1, dado = 0x240 bit 3, clock = 0x260 bit 15); `0x44748(1, ..)` pulsa 0x240 bit 8. Chamadores: stubs de exceção da CPU (0x45881) e código do módulo de interface. **FATO**.
- O manual (3.7.7) diz que os três LEDs da SUC servem só para depuração. Que esses sinais acionam D3-D5: **NÃO VERIFICADO** (só candidato; D3-D5 ficam ao lado de IC47, o que apontaria, ao contrário, para saídas do FPGA).

### 2.10 Registradores dos FPGAs (só existem depois da carga)

| Porta | Dir | Significado | Onde (HEX) | Rótulo |
|---|---|---|---|---|
| 0x8000 bit 0 | W | Pulso de reset após a carga; também zerado no desligamento | 0x44278, 0x3416D | FATO |
| 0x8000-0x8002 | RW | "FPGA1 registers" (teste em 0x5EC6C, erro 22) | 0x5EC6C | FATO |
| 0x8002 / 0x8004 | RW | Par índice/dado para acesso às placas de câmera (cerca de 3000 pontos no código) | `portas.md` | FATO |
| 0x8015 bit 0, 0x8016 bit 0 | W | Pulsos de reset após a carga e no reboot | 0x45138..0x45158, 0x42E3A | FATO |
| 0x8016-0x8018 | RW | Acesso à RAM LIN | `portas.md` | FATO |
| 0x8019-0x801A | RW | Acesso à RAM de gama | `portas.md` | FATO |
| 0x8080 bit 0 | W | Pulso de reset do "FPGA3" | 0x4507A, 0x59B52 | FATO |
| 0x8080 bit 2 | W | Habilitação da detecção de atolamento (`set jam`) | 0x4EA71 | FATO |
| 0x8080 bit 4 | R | Flag de atolamento (`show jam`) | 0x4EADF | FATO |
| 0x8080 bit 5 | W | Direção do motor de passo | 0x59E91, 0x59EA3 | FATO (teste "Checking direction" 0x5EF21) |
| 0x8080 bit 6 | W | Marcha do motor de passo | 0x59EB5, 0x59E32 | FATO |
| 0x8080 bit 11 | W | Ligado durante a troca serial com a LM | 0x5D62E, 0x5D64E | FATO |
| 0x8080 bit 12 | W | Clock serial da LM | 0x443C5 (tabela de pinos) | FATO |
| 0x8082 / 0x8084 | R | Contador de passos/posição de 32 bits (baixo/alto) | 0x5EE82..0x5EE8E | FATO |
| 0x8086 / 0x8088 | W | Valor de 32 bits escrito por pop/das | 0x59144, 0x59885 | FATO; DEDUÇÃO: comparação de posição |
| 0x808A / 0x808C | R | Valor de 32 bits lido por pop | 0x590BD | FATO; DEDUÇÃO: posição capturada |
| 0x808E / 0x8090 | W | Ajuste da frequência de passo (o teste espera 9950..10050 Hz) | 0x5A144, 0x5EE38..0x5EF03 | FATO |

## 3. Painel do operador (candidato J5)

### 3.1 Palavra de estado dos LEDs

`pbl` (entrada da tarefa em HEX 0x45DCC) mantém uma palavra fixa e uma palavra de piscar e chama a rotina de ajuste HEX 0x29768, que guarda a palavra em RAM 0x34760. Os significados dos bits vêm dos nomes das mensagens (tabela em VA 0x4CC59C) e dos seus tratadores. **FATO**.

| Bit de estado | Mensagens (hex) | Nome no firmware | LED do painel |
|---|---|---|---|
| 0x01 | 1B/1C/1D | ERROR_OFF / TEST / ERROR | Diagnostic (DEDUÇÃO: é o bit "F" de todo padrão de erro) |
| 0x02 | 15/16/17 | WAIT_OFF / WAIT / REQ_ADJ (pisca) | Wait |
| 0x04 | 18/19/1A | READY_OFF / READY / SCANNING (pisca) | Ready |
| 0x08 | 22/23 | DIANOSTICS_OFF / DIANOSTICS | Diagnostic |
| 0x10 | 26/27 | PAPER_GREEN_OFF / PAPER_GREEN | Ready, verde |
| 0x20 | 24/25 | PAPER_RED_OFF / PAPER_RED | Ready, vermelho |
| 0x40 | 20/21, 2A/2B | POWER_GREEN, ATAC_MODE | Power, verde |
| 0x80 | 1E/1F | POWER_RED | Power, vermelho |

As mensagens sem nome 0x2D / 0x2E zeram / ligam os bits 0x30 (Ready vermelho + verde) e bloqueiam as mensagens READY e PAPER (HEX 0x46054, 0x46066). **FATO**. DEDUÇÃO: este é o esquema de cores do LED Ready para "espessura estendida" da seção 7.2 do manual.

### 3.2 Da palavra de estado aos pinos

Driver serial do painel HEX 0x50EEC, seis bits de saída (**FATO**):

| Bit serial | Bits de estado de origem | LED (DEDUÇÃO) |
|---|---|---|
| 0 | 0x02 | Wait |
| 1 | 0x01 OR 0x08 | Diagnostic |
| 2 | 0x04 OR 0x10 | Ready verde |
| 3 | 0x20 | Ready vermelho |
| 4 | 0x40 | Power verde |
| 5 | 0x80 | Power vermelho |

- Dado em 0x240 bit 15, clock em 0x240 bit 10, entrada amostrada em 0x280 bit 3 depois de cada bit. **FATO**.
- A mesma troca devolve as teclas: um bit amostrado antes dos seis clocks (valor 0x40) e seis bits mapeados pela tabela de saltos em HEX 0x5111C para as máscaras de tecla 0x04, 0x02, 0x80, 0x08, 0x10, 0x20. **FATO**. Qual máscara é qual tecla: **NÃO VERIFICADO**.
- HEX 0x50D9C recebe 19 bits: os bits 7-14 dão a "dip setting" de 8 bits (chave de Scanner ID) e os bits 15-18 a revisão do teclado; `pkb` aceita revisão 1 ou 2 (HEX 0x296D8). Caso contrário, usa-se o driver de matriz (HEX 0x5122C, 0x5135C). **FATO**.
- O aperto de uma tecla ativa a entrada 1 do PIC escravo (vetor 0x71, instalado em HEX 0x29678); o tratador envia a mensagem 0x0C a `pss`. **FATO**.
- "Teclas fantasmas" (Stop, Power, Reverse, Forward, App 1-3) são injetadas pela porta serial SIO0 (strings "err Service of SIO0. Key - ..."). **FATO**. Então o SIO0 não é só um enlace com a LM, como `portas.md` supunha.
- Que o cabo do painel é J5 (26 pinos): **NÃO VERIFICADO**. O painel precisa de poucas linhas (dado, clock, entrada de dado, interrupção, alimentação), então o tamanho do conector não decide a questão.

### 3.3 Da classe de erro ao número de piscadas

- `setError` (HEX 0x21508) envia o campo +0x0C da entrada da tabela de erros à mailbox de `pbl` (`erros.md`). Os valores 3..0x11 são "classes". **FATO**.
- Para uma mensagem de classe, `pbl` reinicia uma lista de passos em RAM 0x11C8C: 17 passos de 12 bytes por classe (tempo em microssegundos, flag de ligar/zerar, máscara de LEDs). Depois de cada passo ele espera o tempo do passo (HEX 0x4609A..0x460EB). Um passo com máscara 0 encerra a lista e ela recomeça. **FATO**.
- Os bits de Power são forçados por cima do padrão (HEX 0x46106..0x46130). **FATO**.

Tabela decodificada (saída de `l02_pbl_table.py`; "N x" = número de pulsos acesos de 250 ms por ciclo de cerca de 3,5 s; "aceso" = aceso o ciclo inteiro, exceto um intervalo de 250 ms no começo):

| Mensagem | Nome | Diagnostic (0x01) | Wait (0x02) | Ready (0x04) | Manual 7.3.1 |
|---|---|---|---|---|---|
| 01 | BOOT | 500 ms aceso/apagado, os três juntos | idem | idem | Boot mode |
| 02 | BOOT_BAD_CRC | 100 ms aceso/apagado, os três | idem | idem | não listado |
| 03 | ERR_GENERAL | 500 ms aceso/apagado | apagado | apagado | "refer to section below" |
| 04-07 | ERR_LIN_CAMERA_A..D | aceso | 1x, 2x, 3x, 4x | apagado | Correction of camera A..D |
| 08-09 | ERR_LIN_CAMERA_E, F | aceso | 5x, 6x | apagado | não listado |
| 0A | ERR_SUA | aceso | apagado | 1x | Error on SUC |
| 0B | ERR_CB | aceso | apagado | 2x | Error on CBE/CBF |
| 0C | ERR_KBD_ID | aceso | apagado | 3x | Invalid Scanner ID |
| 0D | ERR_IM | aceso | apagado | 4x | Error on IMB/IMD |
| 0E | PBL_MDA | aceso | apagado | 5x | não listado |
| 0F | ERR_SMC | aceso | apagado | 5x | Invalid Smart Card |
| 10 | PBL_ACS_POWERDWN | - | lampejo de 100 ms a cada 2 s | - | não listado |
| 11 | PBL_SELFTEST | 100 ms | 100 ms | (bits 0x30) 100 ms | não listado |

Os erros de FPGA 77-80 têm classe 0x0A (Ready 1x) e os erros 75-76, classe 0x0B (Ready 2x) (`erros.md`). **FATO**.

Com a classe 0x12 (ERR_STOP, sem erro), a saída é `fixa XOR piscar`, com a palavra de piscar aplicada a cada meio segundo alternado (HEX 0x46164..0x461C8). **FATO**.

## 4. Sensores de papel e de guia

Leitura bruta: HEX 0x540EC. Debounce: HEX 0x5304C (contadores por bit, limiares em VA 0x4CE8C8). Despachante: tarefa `psn` HEX 0x52D9C. **FATO**.

| Bit da palavra de sensores | Origem | Tratador (HEX) | Mensagens enviadas | Significado |
|---|---|---|---|---|
| 0 | NOT 0x280 bit 6 | 0x5325C | pio 5 na ativação, pio 6 na liberação | Sensor de entrada do papel (DEDUÇÃO: mensagem 5 = SNS_PAPER_IN) |
| 1 | NOT 0x280 bit 7 | 0x530DC | pio 4 na ativação, pio 6 na liberação; pss 0x0C se dormindo | Sensor de início de escaneamento / saída (DEDUÇÃO: mensagem 4 = SNS_SCAN_START, 6 = SNS_PAPER_OUT) |
| 2 | NOT 0x280 bit 8 | 0x5317C | pss 5 quando ativo, pss 4 quando liberado | Placa-guia levantada = espessura estendida (DEDUÇÃO: 5 = EXT_THICK_ON, 4 = EXT_THICK_OFF) |
| 3 | NOT 0x280 bit 9 | 0x5317C (quando o flag em RAM 0x486C3 bit 0 está ligado) | pss 4 quando ativo, pss 5 quando liberado | Mesma função com sentido invertido em outros modelos |
| 7, 8, 9 | Bits de estado da guia ATAC 0x10, 0x20, 0x40, lidos pelo enlace da guia | 0x536AC, 0x5372C, 0x537AC | - | PSN_AUTOGUIDELOWER / UPPER / ROLLER (só quando RAM 0x486C2 é diferente de zero) |

- Números de mensagem para nomes: as strings de nome estão guardadas em ordem inversa de índice; as âncoras de `pss` 0 = REQ_ADJ, 7 = SCI_TEST_MODE, 8 = FATAL_ERROR, 0x0B = PPW_POWERDOWN (conhecidas por `modulos.md`) se encaixam nessa ordem, o que dá 4 = EXT_THICK_OFF e 5 = EXT_THICK_ON. **DEDUÇÃO**.
- "Lower Original Guide Plate" é texto do manual (seção 7.2: LED Wait piscando quando a placa está ajustada para espessura estendida). A condição de firmware por trás disso é EXT_THICK_ON, ou seja, bit 2 da palavra de sensores / 0x280 bit 8 em nível baixo numa placa sem ATAC. **DEDUÇÃO**.
- Conectores: quatro entradas ativas em nível baixo (0x280 bits 6-9) e quatro conectores de 3 pinos em fila (J6, J7, J9, J10). Uma entrada por conector é provável. **DEDUÇÃO**. Qual bit está em qual conector: **NÃO VERIFICADO** (precisa de continuidade ou de `inw reg 280` acionando cada sensor).
- Verificação pelo console: `show status` imprime "Sensor status: %04Xh" (a palavra após o debounce); `inw reg` lê a porta bruta.

## 5. Placa de lâmpada e motor, LME (candidato J4)

| Função | Registrador / bit | Onde (HEX) | Rótulo |
|---|---|---|---|
| Lâmpada liga/desliga | 0x250 bit 2, 0 = ligada. `0x44858(1)` = liga, `0x44858(0)` = desliga | 0x44858; chamadores pss 0x33D73, pts 0x557B4, `blink light` 0x49DA0 | FATO |
| Autoteste do bit da lâmpada | Alterna a lâmpada e relê 0x250 bit 2; erro 18 com o texto "(Lamp bit)" | 0x5EB41..0x5EC3B | FATO |
| Velocidade do ventilador | 0x250 bits 4..3 | 0x4A609, 0x5D79B | FATO |
| Estado do ventilador/auxiliar | 0x280 bits 12, 13 ("Reg5") | 0x4E43B | FATO |
| Corrente do motor de passo | 0x250 bits 7..5 | 0x59B71 | FATO |
| Micropasso do motor de passo | 0x2C0 bits 6..5 | 0x59BA6 | FATO |
| Direção e marcha do motor de passo | 0x8080 bits 5, 6 | 0x59E91, 0x59EB5 | FATO |
| Frequência de passo | 0x808E / 0x8090 | 0x5A144 | FATO |
| Contador de posição | 0x8082 / 0x8084 | 0x59F7D | FATO |
| Detecção de atolamento | 0x8080 bit 2 (habilitação), bit 4 (flag) | 0x4EA71, 0x4EADF | FATO |

### 5.1 "LM board: Variant=, Revision=, Status="

- `initLmBoard` (HEX 0x44348) lê uma letra de tipo de placa do bloco de parâmetros (HEX 0x3DD58): 'G' monta um objeto "LMG", 'F' um objeto "LMF". Os dois recebem os mesmos três descritores de pino: (0x2C0, bit 5), (0x280, bit 12), (0x8080, bit 12). **FATO**.
- A classe genérica de 3 fios (HEX 0x5299C) usa o descritor 1 como saída de dado, o descritor 2 como entrada de dado e o descritor 3 como clock, e troca 12 bits com o MSB primeiro. **FATO**.
- A leitura (HEX 0x5D5AC): recusa se o motor estiver em movimento ("LM board communication aborted due to motor movement"), ajusta 0x250 bits 7..5, liga 0x8080 bit 11, troca 12 bits, zera 0x8080 bit 11. **FATO**.
- Decodificação (HEX 0x5D66B..0x5D687): nibble alto do primeiro byte + 0x40 = letra da variante, nibble baixo = revisão; os 4 bits seguintes viram os bits de estado 15..12. **FATO**.
- Bits de estado (HEX 0x5D6CC, tratador LMF): bit 15 = erro de FAN3, bit 14 = erro de FAN4, bit 12 = lâmpada solta (erro 220 "Lamp cartridge detached", lâmpada desligada), bit 13 = "LAMP SATURATION WARNING". **FATO**.
- 0x2C0 bit 5 é ao mesmo tempo a linha de saída de dado da LM e o bit baixo do micropasso. Isso explica o bloqueio mútuo entre a comunicação com a LM e o movimento do motor. **DEDUÇÃO**.
- Que essas linhas saem da placa por J4: **NÃO VERIFICADO** (o diagrama de blocos só diz "stepper motor control - LME").

## 6. Carga dos FPGAs

### 6.1 Escolha do pacote

- `sixth.tbl` associa "<variante da placa><revisão>-<scanner ID em hex>" a um firmware e a um ou dois pacotes de FPGA. Para a variante de placa F ele tem `F00-0x1B` e `F00-0x25`, cada um com `SUCA00_0026.fpg` e `SUCA09_0018.fpg`. **FATO** (arquivo `fw/x_fw/sixth.tbl`).
- A variante A usa `SUCA00_0026` para os IDs 0x10-0x17 e `SUCA09_0018` para 0x90-0x97; B, C, G, H usam `SUCA_05_0014`; L/M/N usam `SUCA0A_0007` ou `SUCA09_0018`; algumas entradas usam `SUEA0C_0003/0005`. **FATO**.
- Qual dos dois arquivos o CtxPrgm escolhe para uma placa F, e o que decide isso: **NÃO VERIFICADO**. Os dois pacotes diferem nas três imagens; a imagem da placa de câmera tem 49739 bytes no SUCA00_0026 e 234456 bytes no SUCA09_0018 (tamanhos em `agents/fpga/bin/seg`), então o tipo de placa de câmera é o critério provável. **DEDUÇÃO**.
- Cada `.fpg` traz um trailer em flash 0x1CFF40..0x1CFFA4: endereço final (+0x18), comprimento (+0x20), endereço inicial (+0x30: 0x160000 para SUCA00_0026, 0x150000 para SUCA09_0018, 0x200000 para SUEA0C) e um texto de hora/data/revisão. **FATO** (interpretado com `agents/fpga/parse.py`).

### 6.2 O que o firmware faz (HEX 0x44FA8)

1. Pega o endereço inicial em `[ [RAM 0x4B938] - 0x90 ]`; se for 0xFFFFFFFF, usa 0xB0000. **FATO**. DEDUÇÃO: este é o campo do trailer em flash 0x1CFF70.
2. Se a imagem começa com o número mágico 0x43545846, ele imprime "hsu FPGA Magic found" e lê uma tabela: contagem, depois (offset, comprimento) para 20k, 6k, CB; os dados começam em 8 x contagem + 8. Só os pacotes SUEA têm esse cabeçalho. **FATO**.
3. Caso contrário, leiaute fixo: 20k no offset 0, comprimento 0x3C0F2; 6k no offset 0x3C0F2, comprimento 0x7E81; CB no offset 0x43F73, comprimento tirado de RAM 0x48810. **FATO**. Isso bate com os pacotes SUCA.
4. Ordem: 6k, 20k, depois CB (a CB é pulada quando o argumento é diferente de zero). **FATO**.

| Etapa | 6k (HEX 0x44A28) | 20k (HEX 0x44C38) | CB (HEX 0x44DE8) |
|---|---|---|---|
| Pulso de nCONFIG | 0x2C0 bit 15 | 0x2C0 bit 12 | 0x2E0 bit 1 |
| Dado, LSB primeiro | 0x2C0 bit 14 | 0x2C0 bit 10 | 0x2E0 bits 5..2 |
| Clock | 0x2C0 bit 13 | 0x2C0 bit 9 | 0x2E0 bit 0 |
| Clocks extras no final | 3 | nenhum | nenhum |
| Entrada de status (precisa ser 1) | 386EX P3 bit 5 (0xF870) | P1 bit 7 (0xF860) | 0x280 bit 10 |
| Entrada de done (precisa ser 1) | P1 bit 2 (0xF860) | P2 bit 7 (0xF868) | 0x280 bit 11 |
| Tentativas | 3 | 3 | 3 |
| Erro se o status ficar em 0 | 77 "FPGA 6k status error" | 79 "FPGA 20k status error" | 75 "FPGA CB status error" |
| Erro se o done ficar em 0 | 78 "FPGA 6k done error" | 80 "FPGA 20k done error" | 76 "FPGA CB done error" |

- Durante a carga do 6k, a entrada 5 do PIC escravo é mascarada e o bit 0 de P3 do 386EX passa para o modo de porta simples. **FATO** (HEX 0x44A3B..0x44A7B).
- Depois das cargas: pulsos de reset em 0x8000 bit 0 e 0x8080 bit 0, os testes de registradores do FPGA1 e do FPGA3, o teste de registradores da CB; depois HEX 0x450E8 relê P3 bit 5, P1 bit 7 e 0x280 bit 10 e imprime "hsu FPGA 6k / 20k / CB status check failed" se algum estiver em nível baixo. **FATO**.
- O teste do "FPGA3" também roda o gerador de passos a 10 kHz e confere o contador (erro 81 "FPGA03 function error"). **FATO** (HEX 0x5EE38..0x5EF13).

### 6.3 Uso na bancada (verificações só de leitura pelo console)

- `inw reg 280`: bit 10 e bit 11 em nível alto = FPGAs das câmeras configurados; bits 6-9 = sensores.
- `inw reg 2c0`: bits 15 e 12 em nível alto na operação normal.
- Os erros 77/79 significam que o FPGA nunca liberou o nSTATUS (alimentação, caminho do nCONFIG, CPLD); 78/80 significam que o bitstream foi enviado com clock mas não foi aceito (pacote errado para o dispositivo, caminho de dado/clock). **DEDUÇÃO** pelo esquema passive-serial da Altera, que os papéis dos pinos seguem.

## 7. Pontos em aberto

| Item | Situação | O que resolveria |
|---|---|---|
| IC4 versus IC36 versus registradores discretos para 0x220-0x2F0 | NÃO VERIFICADO | Marcações legíveis sob as etiquetas; continuidade de uma saída de LCX16374 até um sinal conhecido (por exemplo, a linha da lâmpada em J4) |
| 6k versus 20k para 0x8003-0x8027 e 0x8080-0x8090 | NÃO VERIFICADO | Console: depois de uma falha forçada do 20k, ver se 0x8080 ainda relê |
| Sinais por trás de D3-D5 | NÃO VERIFICADO | Osciloscópio nos LEDs enquanto roda uma tarefa da IM |
| Pinagens dos conectores (J4, J5, J8, J6/J7/J9/J10) | NÃO VERIFICADO | Continuidade; `inw reg 280` acionando os sensores |
| Máscara de tecla para nome da tecla | NÃO VERIFICADO | `show keys` apertando cada tecla |
| 0x250 bits 13, 9, 8; 0x260 bits 14, 10-8, 7-6; 0x2C0 bit 11; 0x600 | Função NÃO VERIFICADA | Mais desmontagem de hts/pcd |
| Qual pacote de FPGA uma placa F recebe | NÃO VERIFICADO | Código de seleção do CtxPrgm.exe |
