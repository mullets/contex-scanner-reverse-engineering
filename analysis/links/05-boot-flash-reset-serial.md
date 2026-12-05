# 05 - Cadeia de boot, mapa da flash, reset/watchdog e console serial ligados ao hardware da SUCF01

English version: [05-boot-flash-reset-serial.en.md](05-boot-flash-reset-serial.en.md)

Escopo: HP Designjet 815mfp (família Contex Cougar/Chameleon), placa principal SUCF01, pacote de firmware `6G_1094.fir` (revisão do aplicativo 1094, "Min. boot code revision=0030"). Só análise estática. Nada aqui foi verificado na placa real, a não ser onde diz MEDIDO.

## Resumo (pt-BR)

1. O pacote `.fir` NÃO contém o bloco de boot, mas contém mais do que o aplicativo: em 0xF8000 há um estágio de 16 bits (ETS Monitor 9.1 da Phar Lap) que o bloco de boot chama em modo real; é ele que passa a CPU para modo protegido e entrega o controle ao aplicativo (entrada 0x22920, `main` em 0x42338).
2. A flash IC5 aparece em 0x400000. Blocos de parâmetros em 0x000000 e 0x010000 (flash "top boot"), aplicativo em 0x020000, monitor em 0x0F8000, bloco de boot a partir de 0x1D0000 até o topo (dedução forte). O firmware aceita 20 códigos de flash (AMD, Fujitsu, Atmel, ST), de 2 MB ou 4 MB.
3. A "SafeRam" não está na flash: é uma EEPROM I2C tipo 24C16 (duas cópias, em 0x000 e 0x400). O IC12 (SO-8) é o candidato natural.
4. Nenhum watchdog é habilitado nem atendido pelo aplicativo ou pelo monitor. Se a CPU sair do reset com a alimentação ainda instável, nada a recupera: fica travada e muda até desligar e ligar. Isso combina com o sintoma (hipótese, não prova).
5. O console é a SIO1 do 386EX para TX e RX: TXD1 = pino 112, RXD1 = pino 118, 8N1, divisor 7. Com cristal de 50 MHz a taxa real é cerca de 111 600 baud (bit de 8,96 µs), 3 % abaixo de 115 200.
6. Nada sai pelo console antes de o sistema operacional iniciar a tarefa `err`; um travamento anterior é silencioso.
7. IC48 (TSSOP-20 com quatro capacitores em volta) é compatível com um transceptor RS-232 do tipo 3222. O pino de -5,6 V do J12 é compatível com a saída TX em repouso; J12 é o principal candidato a console RS-232 (dedução; confirmar com osciloscópio).
8. Gerador de reset: não identificado. IC57 (SOT-23-5 ao lado da CPU) é o principal candidato; o RESET do 386EX é ativo em nível ALTO (pino 110).
9. O plano de medição no fim do documento é só de leitura. Nunca ligar RX de adaptador TTL de 3,3 V nem ESP32 ao J12 (nível RS-232 negativo) e lembrar que a CPU provavelmente trabalha em 5 V.

## Convenções

- **HEX** = endereço no mapa de arquivo usado em todas as notas deste repositório. Offset no arquivo da imagem plana = HEX - 0x20000. Endereço linear visto pela CPU = 0x400000 + HEX. Como a flash é decodificada em 0x400000 (seção 1.2), **HEX também é o offset dentro da flash IC5**.
- **FATO** = lido diretamente no código, num datasheet ou numa foto (fonte indicada). **DEDUÇÃO** = inferência, com a base indicada. **NÃO VERIFICADO** = não estabelecido.
- "Manual" = Intel386 EX Embedded Microprocessor User's Manual (fev. 1995). "Datasheet" = datasheet do Intel386 EX 272420, Tabela 1 (PQFP de 132 pinos). Os dois são as cópias em texto já usadas pelas notas anteriores.
- Os números de pino da CPU supõem que IC2 é o PQFP de 132 pinos. O número de pinos de IC2 não foi contado na placa: NÃO VERIFICADO. O OCR anterior da *figura* de pinos está deslocado de um a partir do pino 100; os números abaixo vêm da Tabela 1, que tem as 132 linhas.
- As ferramentas usadas estão em `tools/links/` (seção 7). Nenhum byte do firmware é reproduzido aqui.

---

## 1. A flash IC5 como o firmware a vê

### 1.1 Rotina de identificação e dispositivos aceitos

| Afirmação | Rótulo |
|---|---|
| A rotina em HEX 0x401A8 copia um auxiliar de 0x100 bytes de HEX 0x406E8 para RAM 0x4B410 e o executa lá com interrupções desligadas. O auxiliar escreve AAh, 55h, 90h em dois endereços de desbloqueio, lê a palavra de 16 bits em 0x400000 (fabricante) e em 0x400002 (dispositivo), depois escreve AAh, 55h, F0h para sair do modo de ID. | FATO (0x401A8-0x401DD, 0x406E8-0x4073D) |
| Valor de ID = (fabricante << 16) \| dispositivo, guardado em RAM 0x4B518. | FATO (0x401E3, 0x4072D-0x4073B) |
| A primeira tentativa usa os endereços de desbloqueio 0x40AAAA / 0x405554. Ela só é mantida se a palavra do fabricante for 001Fh (Atmel). Caso contrário, a rotina repete com 0x400AAA / 0x400555 (estilo AMD). | FATO (0x401C9-0x40208) |
| Seleção por fabricante: 01h "AMD", 04h "FUJITSU", 1Fh "Atmel", 20h "ST". Qualquer outro valor gera o erro 99 ("Unknown flash device type") e volta para os padrões de 2 MB. | FATO (0x40225-0x4023A, tabela em 0x40574, 0x4051E) |
| A rotina é chamada pela inicialização do `mml` (0x3753E, dentro de 0x37528, chamada pela tarefa `ini` em 0x42D93) e por 0x40A07. Ela roda depois que o console está ativo, então seu resultado é impresso ("Flash: <maker> <device>"). | FATO |

IDs aceitos, obtidos passando cada ID pelo código de decisão (`tools/links/flash_ids.py`). O tamanho fica em RAM 0x4B930, os endereços dos blocos de parâmetros em RAM 0x4B40C (primeiro) e 0x4B408 (segundo). Tudo FATO.

| ID | Nome impresso | Tamanho da flash | Bloco de parâmetros 1 | Bloco de parâmetros 2 |
|---|---|---|---|---|
| 01 2249 | AMD AM29LV160DB | 2 MB | 0x400000 | 0x408000 |
| 01 22C4 | AMD AM29LV160DT | 2 MB | 0x400000 | 0x410000 |
| 01 22D2 | AMD AM29X160DT | 2 MB | 0x400000 | 0x410000 |
| 01 22D8 | AMD AM29X160DB | 2 MB | 0x400000 | 0x408000 |
| 01 22F6 | AMD AM29LV320DT | 4 MB | 0x400000 | 0x410000 |
| 01 22F9 | AMD AM29LV320DB | 4 MB | 0x400000 | 0x410000 |
| 04 2249 | FUJITSU MBM29LV160BE | 2 MB | 0x400000 | 0x408000 |
| 04 22F6 | FUJITSU MBM29LV320TE | 4 MB | 0x400000 | 0x410000 |
| 04 22F9 | FUJITSU MBM29LV320BE | 4 MB | 0x400000 | 0x410000 |
| 1F 00C0 | Atmel AT49x16x4 | 2 MB | 0x410000 | 0x418000 |
| 1F 00C2 | Atmel AT49x16x4T | 2 MB | 0x400000 | 0x410000 |
| 1F 00C8 | Atmel AT49BV322A | 4 MB | 0x400000 | 0x410000 |
| 1F 00C9 | Atmel AT49BV322AT | 4 MB | 0x400000 | 0x410000 |
| 20 2249 | ST M29W160DB | 2 MB | 0x400000 | 0x408000 |
| 20 224B | ST M29x160BB | 2 MB | 0x400000 | 0x408000 |
| 20 225E | ST M29DW323DT | 4 MB | 0x400000 | 0x410000 |
| 20 225F | ST M29DW323DB | 4 MB | 0x400000 | 0x410000 |
| 20 22CA | ST M29W320DT | 4 MB | 0x400000 | 0x410000 |
| 20 22CB | ST M29W320DB | 4 MB | 0x400000 | 0x410000 |
| 20 22CC | ST M29x160BT | 2 MB | 0x400000 | 0x410000 |

Notas:

- 22D2h / 22D8h são os códigos top/bottom-boot do Am29F160D de 5 V, com fabricante 01h. FATO ([datasheet do Am29F160D](https://docs.rs-online.com/f0d4/0900766b808c64fd.pdf)). Isso explica os nomes "AM29X160": uma entrada cobre a peça de 5 V.
- 22C4h / 2249h como códigos top/bottom-boot do Am29LV160D foram citados de memória do datasheet da AMD e batem com os nomes que o firmware imprime. NÃO VERIFICADO contra o datasheet nesta sessão.
- Qual entrada o IC5 é de fato (a etiqueta `SUC.008-1` cobre a marcação): NÃO VERIFICADO. A linha de console "Flash: ..." ou `FLASH manufacturer: %04Xh, device: %04Xh` (impressa por 0x5DCCC quando o nível de depuração permite) responde sem mexer no chip.

### 1.2 Onde a flash fica no espaço de endereços

| Afirmação | Rótulo |
|---|---|
| O aplicativo é ligado (linkado) para o endereço linear 0x400000 + HEX e lê a flash diretamente em 0x400000 + offset (palavras de ID em 0x400000/0x400002, blocos de parâmetros em 0x400000, dados de FPGA em 0x400000 + início). | FATO (0x4070A, 0x4026E, 0x44AC6) |
| O estágio de 16 bits do pacote programa UCSADH (F43Ah) = 0040h e UCSMSKH (F43Eh) = 003Fh, ou seja, base do UCS em 0x400000 com janela de 4 MB, e CS4MSKH (F426h) = 000Fh, ou seja, chip select da RAM estendido para 0-0xFFFFF. | FATO (HEX 0xF8040-0xF8054); decodificação da janela segundo o Manual cap. 14 |
| Topo da flash T = 0x400000 + tamanho (RAM 0x4B934). | FATO (0x404CA-0x404CF) |
| O 386EX habilita o UCS para todo o espaço de 64 MB no reset e busca em 3FFFFF0h. | FATO (Manual 14.3) |
| Portanto, no reset, uma flash de 2 MB é lida no seu offset 0x1FFFF0: o vetor de reset fica no último setor, que é o fim do setor de boot de um dispositivo top-boot. | DEDUÇÃO (supondo as linhas de endereço da flash ligadas 1:1 a A20-A1 da CPU; coerente com todo endereço do código) |

### 1.3 Leiaute (offsets na flash; some 0x400000 para o endereço da CPU)

| Offset | Conteúdo | Rótulo |
|---|---|---|
| 0x000000 | Bloco de parâmetros 1 ("PMB"). Lido por 0x40748 ("Reading PMB block %Xh"), estrutura de 0x638 bytes, CRC-32 (polinômio EDB88320h, rotina 0x40108) sobre no máximo 0x2000 bytes. | FATO |
| 0x010000 (top-boot de 16 Mbit e todas as entradas de 32 Mbit), 0x008000 (bottom-boot de 16 Mbit), 0x018000 (Atmel 00C0) | Bloco de parâmetros 2 (segunda cópia). Antes de o ID ser conhecido, 0x400000 / 0x402000 são usados como endereços provisórios (0x409E6-0x409F6). | FATO |
| 0x020000 | Cabeçalho do aplicativo (ponteiro de entrada em 0x20020 = linear 0x422920; descritores de segmento em 0x20070-0x2009F: um TSS e um segmento de dados com base em 0x420000, e código e dados planos de 4 GB). | FATO (bytes decodificados como descritores) |
| 0x022920 | Stub de entrada do aplicativo (partida ETS/Phar Lap, tag "INT3"). | FATO |
| 0x0D5420-0x0F6A3E | Lista de registros "ROMINIT": 6071 registros que o código de entrada desempacota para RAM 0x8000-0x6265B. | FATO (carregador 0x230FC; `raminit.py info`) |
| 0x0F8000-0x0FD00F | Estágio de 16 bits: stub de relocação + "ETS Monitor 9.1" (Phar Lap) com sua tabela de configuração. | FATO (strings e código em 0xF8000, 0xF9220) |
| 0x0FD010-0x1CFF27 | Fora do pacote (o hex2bin preenche com FFh). | FATO |
| B - 0xD4 (= 0x1CFF2C) | Início da área de perfis de luz ("mmlGetPfbStartAdr"); o pacote guarda 0x100000 aqui; padrão 0x180000 se apagado. | FATO (0x37543-0x37553; valor no pacote) |
| B - 0x90 | Início do código de FPGA ("mmlGetFpgaStartAdr"); padrão 0xB0000 se apagado. Não é escrito pelo `.fir`. O carregador de FPGA lê a partir de 0x400000 + esse valor. | FATO (0x37563-0x37577, 0x44AB1-0x44AC6) |
| B - 0xD0 / -0xC0 / -0xB0 | Carimbo "Firmware" (hora, data, revisão). Não está no `.fir`. | FATO (0x374A8-0x374C6) |
| B - 0x80 / -0x70 / -0x60 | Carimbo "FPGA code". Não está no `.fir`. | FATO (0x37501-0x37517) |
| B - 0x50 / -0x40 / -0x30 | Carimbo "Executable". No pacote, esses três campos são os últimos bytes da imagem, em 0x1CFFB0 / 0x1CFFC0 / 0x1CFFD0. | FATO (0x374E6-0x374FC) |
| **B = início do boot** | Lido em tempo de execução: se o dword em T - 0x74 não for FFFFFFFFh, B = 0x400000 + esse valor; senão B = 0x400000 + dword em T - 0x70 (RAM 0x4B938). | FATO (0x404D4-0x4051C) |
| **B = 0x1D0000** | Porque o pacote coloca seu carimbo "Executable" exatamente em 0x1D0000 - 0x50/-0x40/-0x30. Então a área de boot é 0x1D0000-0x1FFFFF num dispositivo de 2 MB (192 KB: três setores de 64 KB mais os setores de 32/8/8/16 KB). | DEDUÇÃO (forte; o valor real está no bloco de boot, que não está no pacote) |
| T - 0x74 | "BOOT_FIRM_STAMP_TOP" (impresso em 0x404DC). | FATO |
| T - 0x70 | Offset de início do boot ("mmlGetFlashBootStartAdr"). | FATO (0x37587-0x37591) |
| T - 0x64 | Limite superior usado pela verificação de proteção (0 significa 0x200000). | FATO (0x5DD49-0x5DD50) |
| T - 0x60 | Um byte de configuração copiado para RAM 0x49060. | FATO (0x37498) |
| T - 0x50 / -0x40 / -0x30 | Carimbo "Boot code": hora, data, revisão de 4 caracteres. | FATO (0x374CB-0x374DC) |

Tamanhos de setor para uma peça top-boot de 16 Mbit desta família: SA0-SA30 têm 64 KB, depois 32 KB em 1F0000h, 8 KB em 1F8000h, 8 KB em 1FA000h e 16 KB em 1FC000h; as peças bottom-boot têm 16/8/8/32 KB embaixo. FATO ([datasheet do Am29F160D](https://docs.rs-online.com/f0d4/0900766b808c64fd.pdf); a família de 3 V compatível pino a pino usa o mesmo mapa, ver por exemplo o [datasheet do A29L160](https://www.farnell.com/datasheets/59674.pdf)). A escolha do firmware de 0x000000 + 0x010000 para peças top-boot e 0x000000 + 0x008000 para peças bottom-boot bate com esses mapas (DEDUÇÃO: numa peça bottom-boot, o bloco 1 ocupa os setores de 16+8+8 KB e o bloco 2 o setor de 32 KB).

Verificação de proteção (FATO, 0x5DCCC-0x5DD87): em passos de 0x2000, o código pede à flash o estado de proteção de todo endereço abaixo do início do boot e gera o erro 90 ("Sector in writeable area of FLASH locked") se algum estiver protegido; depois verifica do início do boot até o limite e imprime "WARNING: FLASH boot sector is unprotected" se algum não estiver. Então o projeto espera que os setores de boot estejam protegidos por hardware.

### 1.4 A SafeRam não está na flash

| Afirmação | Rótulo |
|---|---|
| A SafeRam é lida e escrita por um objeto I2C em RAM 0x4B94C. Byte de endereço do dispositivo = A0h \| ((offset >> 7) & 0Eh): os três bits de seleção de bloco de uma EEPROM tipo 24C16. | FATO (0x5DC3C-0x5DCB5 leitura, 0x5DBEC escrita) |
| Duas cópias de 0x15C bytes: "lower" no offset 0x000 da EEPROM, "upper" em 0x400, cada uma com CRC-32 e carimbo de tempo; usa-se a válida mais recente. | FATO (tarefa `ini` 0x429B8-0x42D10; strings "ini (lower)/(upper) SafeRam ...") |
| Ligação do I2C passada ao construtor em 0x422E8: linha de dado lida em P1PIN (F860h) bit 4, acionada por P1LTC (F862h) bit 4; clock = bit 11 do registrador de 16 bits em E/S 0x2E0. | FATO |
| P1.4 é o pino 106 da CPU (P1.4/RI0#). | FATO (Datasheet Tabela 1) |
| Offsets até 0x55B exigem pelo menos um dispositivo de 16 Kbit. IC12 (SO-8, sem marcação, perto de IC5) é o candidato natural para essa EEPROM. | DEDUÇÃO (só tipo de encapsulamento e posição) |

### 1.5 O que o "boot mode" muda

| Afirmação | Rótulo |
|---|---|
| Manual 3.2 / 3.11.4: SW7 = ON na chave de SCSI-ID da placa leitora de smart card força o Boot Mode ao ligar; os três LEDs do painel piscando = Boot Mode. | FATO (manual de serviço, linhas 1477-1481, 5625 de `man.txt`) |
| Os comandos de console `boot mode` e `firmware` chamam a rotina de reboot 0x42478 com modo 3; `cold boot` usa 1, `reboot` usa 2. | FATO (console.md; tabela de saltos em 0x4262C) |
| A rotina escreve um código de 3 bits nos bits baixos de P2LTC (F86Ah): bit 2 zerado = COLD, bit 1 zerado = WARM, bit 0 zerado = DOWNLOAD ("REQUESTING DOWNLOAD"). Depois pulsa E/S 0x8015 bit 0 e 0x2C0 bits 4/11, copia 0x100 bytes de código para RAM 0x1000 e salta para lá. | FATO (0x424F6-0x42626) |
| A cópia em RAM (HEX 0x42408) zera a porta 92h, reprograma CS4 = memória 0-0x7FFFF e UCS = memória com só A19 comparado, faz P1LTC = FFh e escreve 3 na porta 92h. | FATO |
| O bit 0 da porta 92h reseta o núcleo da CPU sem resetar os periféricos; bit 1 = 1 deixa o A20 sem portão. | FATO (Manual 5.x, Figura 5-13) |
| P2CFG = 7Fh, então P2.0-P2.4 são pinos de chip-select e seus bits de latch não acionam nada: os bits 2:0 de P2LTC são um registrador de rascunho que sobrevive ao reset só do núcleo. Um RESET real põe P2LTC em FFh. | FATO (0x448AF-0x448C0; Manual: estado de reset de P2LTC FFh) |
| Depois do reinício, a tarefa `ini` lê o código invertido: 0 = reset de hardware, bit 2 = reboot frio, bits 1:0 = quente ou download (0x42DC0-0x42E36). | FATO |
| O bloco de boot lê o mesmo código e fica em modo download quando o bit 0 está zerado; SW7 é o jeito de hardware de obter o mesmo resultado. | DEDUÇÃO (o bloco de boot não está disponível) |
| No boot mode, o aplicativo, o monitor e tudo das seções 2-3 abaixo não rodam; só o bloco de boot roda. | DEDUÇÃO |

### 1.6 O que o aplicativo espera do bloco de boot e NÃO está no pacote

1. O vetor de reset e todo o código de partida em modo real no topo da flash. FATO que nada disso está no pacote (o byte mais alto do pacote é 0x1CFFD4).
2. As tabelas em T - 0x74 ... T - 0x30 (início do boot, carimbos). FATO que o aplicativo as lê (1.3). Se forem lidas como FFh, o código volta para os padrões ou imprime carimbos vazios.
3. Um chip select de RAM funcionando antes de o código do pacote rodar: as primeiras instruções em 0xF8000 copiam 32 KB para a RAM em 0x38000 sem teste. FATO.
4. Flash visível no endereço linear 0xF8000 em modo real (UCS ainda decodificando a metade de cima do primeiro megabyte): o stub em 0xF8000 é ligado para o segmento F800h e o usa como fonte da cópia. FATO para o código; "o bloco de boot salta para F800:0000" é DEDUÇÃO.
5. Bit 2 de PINCFG (TXD1 no pino do encapsulamento). O aplicativo só faz OR de 20h em PINCFG (0x4539E) e a configuração de portas do próprio monitor é pulada (2.2). Então o TXD1 precisa ter sido habilitado antes. DEDUÇÃO: pelo bloco de boot.
6. Valores baixos de wait states e de largura de barramento do UCS e do CS4 (o stub muda só as palavras altas de endereço e de máscara). FATO.
7. A decisão entre partida normal e download (SW7, código em P2LTC e, provavelmente, um CRC: a string "BOOT_BAD_CRC" existe nas tabelas do aplicativo). DEDUÇÃO.
8. O que quer que seja feito com o timer do watchdog (seção 2.4). NÃO VERIFICADO.

---

## 2. Do reset à primeira impressão no console

### 2.1 Sequência

| # | Etapa | O que acontece | Rótulo |
|---|---|---|---|
| 0 | Pino RESET (ativo em nível alto, pino 110) | Precisa ficar em nível alto por pelo menos 16 ciclos de CLK2; "there is no special noise filter on RESET, so the signal delivered to it must be a clean signal". | FATO (Manual 6.4.1) |
| 1 | Bloco de boot (fora do pacote) | Modo real em 3FFFFF0h, UCS seleciona todo o espaço. Conteúdo desconhecido. | FATO / NÃO VERIFICADO |
| 2 | Stub em HEX 0xF8000 (16 bits) | Interrupções desligadas; copia 0x8000 bytes de F800:0 para 3800:0; continua em 3800:0040; programa o UCS para 0x400000 (4 MB) e o CS4 para 1 MB; copia os 0x8000 bytes de volta para F800:0, que agora é RAM; salta para F901:0210. | FATO (0xF8000-0xF806E, 0xF81F8) |
| 3 | ETS Monitor 9.1 (HEX 0xF9220, roda a partir da RAM) | Segmento de dados 0100h (RAM 0x1000), pilha 0x32F0; limpa sua área de pilha; inicializa os dois controladores de interrupção pelas portas compatíveis com PC 20h/21h/A0h/A1h (0xFB394). | FATO |
| 3a | Configuração genérica de placa 386EX dentro do monitor (0xFB29A-0xFB392) | Escreveria na porta 92h, habilitaria a E/S expandida (portas 22h/23h), **WDTSTATUS = 01h**, unidade de refresh, PWRCON, CLKPRS, todos os registradores de porta, PINCFG = 24h, SIOCFG = 80h, UCS e CS4. Só roda quando a palavra de configuração no offset 0x678 do monitor é 1; nesta imagem a palavra é 2, então o bloco é **pulado**. | FATO (0xFB222-0xFB237; palavra em HEX 0xF9688) |
| 3b | Troca de modo | `lgdt`, `lidt`, liga o bit 0 de CR0, salto far para o seletor 8 (0xFB94D-0xFB967). O caminho inverso para modo real está em 0xFB98E. | FATO |
| 3c | Configuração serial do monitor | A tabela contém a porta F8F8h (SIO1) e 115200 (HEX 0xF96B8, 0xF96F4). Se o monitor imprime um banner por conta própria: NÃO VERIFICADO. | FATO / NÃO VERIFICADO |
| 4 | Entrada do aplicativo HEX 0x22920 | Espera segmentos planos de 32 bits e um FS válido. Chama o desempacotador ROMINIT 0x230FC (copia 0x8000-0x6265B para a RAM, sem releitura). Num registro ruim, imprime pelo kernel e para (4a). | FATO |
| 5 | Inicialização do kernel 0x23C58, partida C 0xBE100, construtores estáticos (por exemplo o objeto I2C em 0x422E8) | | FATO (cadeia de chamadas 0x2298C, 0x22994) |
| 6 | `main` HEX 0x42338 | Configuração de portas 0x44898; chip selects CS0-CS3, CS6, CS5 desligado (0x448E8); configuração da UART 0x45488(115200, F8F8h); enfileira "Starting exe..."; escreve os registradores de lógica 0x240-0x2E0 (0x449B8); controlador de interrupção, CLKPRS, timer 0; interrupções ligadas; inicialização do SO 0x2AB98; cria a tarefa `ini` (0x42958); inicia o escalonador 0x29ED8. | FATO |
| 7 | Tarefa `ini` | Enfileira "OS started"; 0x20A48 instala a interrupção de recepção do SIO1 (vetor 0Bh, tratador 0x204F8) e cria as tarefas `err`; segue-se "ini Reading SafeRam.". | FATO |
| 8 | **Primeiros caracteres no fio** | A rotina de impressão 0x20F38 só formata num anel de 64 KB em RAM 0x23318. Os bytes são enviados pelo laço da tarefa `err` (0x21ADA...) ou pela rotina de esvaziamento 0x20E98. Então "Starting exe..." só sai pelo pino depois da etapa 7. | FATO |

4a. Paradas silenciosas ou quase silenciosas no caminho rastreado (tudo FATO para o código):

- 0x2804C: depois de um erro de ROMINIT ("Can't unpack ROMINIT data ..."), as interrupções são desabilitadas, tenta-se uma impressão pelo kernel e depois `int3` num laço sem fim.
- 0x423F7: se a tarefa `ini` não puder ser criada, uma mensagem é enfileirada e o código fica em laço para sempre. A mensagem nunca é enviada, porque ainda nenhuma tarefa esvazia o anel.
- Todo laço de transmissão por consulta espera o bit 5 do LSR sem timeout (por exemplo 0x20EDB-0x20EEB).
- Nenhuma instrução do pacote relê ou testa a RAM da CPU antes de usá-la. O monitor contém uma rotina de dimensionamento de memória (padrão 55AAA55Ah, 0xFB3D2); se ela é chamada: NÃO VERIFICADO.

### 2.2 Chip selects como programados pelo pacote

| Quem | Canal | Resultado | Rótulo |
|---|---|---|---|
| Stub 0xF8040 | UCS | base 0x400000, janela de 4 MB (só palavras altas) | FATO |
| Stub 0xF8040 | CS4 | máscara estendida para 1 MB (RAM 0-0xFFFFF) | FATO |
| `main` 0x448E8 | CS0, CS1, CS2, CS3, CS6 | faixas de E/S 0x1000-0x17FF, 0x200-0x2FF, 0x600, 0x300-0x33F, 0x8000-0xBFFF; CS5 desabilitado | FATO (valores), DEDUÇÃO (decodificação; ver portas.md) |
| Auxiliar de reboot 0x42408 | CS4, UCS | de volta ao mapa estilo ligação antes do reset do núcleo | FATO |

Todos esses valores têm o bit 7 (RDY) da palavra baixa de endereço zerado. Com RDY zerado, "Bus READY is ignored" e o ciclo termina depois dos wait states programados (FATO, Manual Figura 14-x, CSnADL). Então um dispositivo Altera sem configuração não consegue travar um ciclo de barramento dentro dessas faixas. Um acesso fora de todas as faixas dependeria do READY# externo (pino 32): DEDUÇÃO, não visto no caminho rastreado.

### 2.3 Dispositivos Altera

| Afirmação | Rótulo |
|---|---|
| IC47 (FLEX 6000, a foto `04_TP13-19_D3-5_IC47_J5.png` lê EPF6010ATC100-3) e IC69 (APEX 20K200E) são baseados em RAM e são carregados pelo firmware a cada partida ("Loading FPGA 6k...", "Loading FPGA 20k...", "Loading FPGA CB..."). | FATO (0x44A28, strings em RAM 0x11A24, 0x11A6C, 0x11AB4) |
| Para o dispositivo 6k, o firmware pulsa o bit 15 do registrador 0x2C0 em nível baixo e depois alto, envia os dados da flash e depois verifica P3.5 (pino 85) e P1.2 (pino 104) para "status" e "done". Num nível errado, imprime um aviso e repete, até 3 tentativas; depois, erros 50-77 / 50-78 (6k) ou 50-79 / 50-80 (20k). | FATO (0x44A72-0x44B3A; textos de erro) |
| Então um FLEX/APEX deixado num estado ruim pela rampa de alimentação é reconfigurado pelo firmware e, se isso falhar, informado no console e nos LEDs. Não é uma falha silenciosa. | DEDUÇÃO a partir do acima |
| Os registradores 0x240-0x2E0 (chip select CS1) são escritos pelo `main` antes de qualquer FPGA ser carregado, e um deles (0x2C0 bit 15) é a linha de configuração do dispositivo 6k; 0x2E0 bit 11 é o clock I2C da SafeRam. Portanto, eles precisam ficar num dispositivo que funciona sem ser carregado: um CPLD não volátil. IC4 (`SUC.001-1`) ou IC36 (`SUC.006-1`) são os candidatos. | DEDUÇÃO |
| O firmware nunca testa esse dispositivo antes de usá-lo. Se ele não inicializasse ao ligar, o sintoma esperado seria o erro de "status" do FPGA ou uma falha de leitura da SafeRam no console, não um console apagado. | DEDUÇÃO |
| Família de peça de IC4 / IC36 e seus requisitos ao ligar. | NÃO VERIFICADO (marcações escondidas pelas etiquetas) |

### 2.4 Watchdog

| Afirmação | Rótulo |
|---|---|
| Nenhum código do aplicativo de 32 bits carrega qualquer endereço de registrador do watchdog F4C0h-F4CAh em DX (`io_scan.py IMAGE 20000 F4C0-F4CF` não dá nenhum resultado; as poucas coincidências de bytes brutos estão dentro de outras instruções). | FATO (limite: um endereço calculado em tempo de execução escaparia de uma varredura estática) |
| A única escrita no watchdog em todo o pacote é WDTSTATUS = 01h (CLKDIS, para o clock do WDT) em HEX 0xFB2AD, dentro do bloco do monitor que é pulado nesta imagem (2.1 etapa 3a). | FATO |
| Depois do reset, o WDT é um timer livre de uso geral que estoura depois de 64K ciclos de clock e pulsa WDTOUT; o modo watchdog exige uma sequência de travamento escrita em F4C8h, que o pacote nunca faz. | FATO (Manual 10.2.2) |
| WDTOUT (pino 114) vai a nível alto por dezesseis ciclos de CLK2 a cada estouro. | FATO (Datasheet 3.5) |
| Logo: a não ser que o bloco de boot o faça, o watchdog interno nem é habilitado como watchdog nem é atendido. Nada no pacote reinicia uma CPU que parou. | DEDUÇÃO |
| Se WDTOUT está ligado a alguma coisa, e se existe um supervisor externo com sua própria entrada de watchdog. | NÃO VERIFICADO |

### 2.5 Um brown-out ou uma rampa lenta da fonte poderia deixar a placa num estado do qual o firmware não se recupera?

Tudo DEDUÇÃO, salvo indicação. Entradas: os fatos acima; os trilhos medidos (+5 = 5,0 V, +3 = 3,2 V, APEX_SUP 1,79 V; componentes.md); a dedução anterior de que o 386EX de 25 MHz roda com +5 enquanto flash, RAM e lógica rodam com +3,3 V.

1. **CPU liberada antes de a memória estar válida.** A CPU e as memórias ficam em trilhos diferentes. Um gerador de reset que vigia só um trilho pode liberar o RESET enquanto o outro trilho ainda está subindo. A CPU então busca lixo em 3FFFFF0h, sai do caminho do bloco de boot e para (shutdown ou um laço descontrolado). Sem watchdog (2.4), a única recuperação é um novo pulso de RESET, ou seja, desligar e ligar. O console fica mudo porque nada é enviado antes da etapa 8.
2. **Pulso de reset ausente ou sujo.** O Manual pede um RESET limpo de pelo menos 16 ciclos de CLK2 e diz que o pino não tem filtro de ruído. Uma rampa de +5 lenta ou não monotônica em torno do limiar do supervisor, ou uma fonte que cai quando a carga entra, pode dar um RESET curto ou trepidante. Uma segunda queda depois de o RESET ter descido não é vista de jeito nenhum se o limiar do supervisor for mais baixo que a tensão de que a CPU ou a flash precisam.
3. **Estado de comando da flash.** Peças tipo Am29 precisam de um tempo de preparo depois de o VCC ficar válido (50 µs nos datasheets citados em 1.3) e voltam ao modo de leitura pelo seu pino RESET#. Se o RESET# do IC5 não for acionado pelo mesmo sinal de reset, um glitch poderia deixá-la fora do modo de leitura; então o vetor de reset lê dados de status. Ligação NÃO VERIFICADA.
4. **Clock.** X1 (50 MHz) precisa estar oscilando enquanto o RESET está em nível alto. O tempo de partida do oscilador versus o atraso do reset é NÃO VERIFICADO.
5. **O que o firmware recupera:** configuração do FLEX/APEX (3 tentativas), SafeRam (segunda cópia), blocos de parâmetros (segunda cópia). **O que não recupera:** a própria CPU, o CPLD que contém os registradores 0x240-0x2E0, o conteúdo da RAM.
6. Encaixe com o sintoma: "apagada até o conector ser reencaixado várias vezes, normal com uma fonte ATX" é o que o item 1 ou 2 prevê, já que cada reencaixe é uma nova rampa e uma nova tentativa de reset. A medição anterior de que a placa parte com +5 tão baixo quanto 4,65 V na fonte ATX argumenta contra uma causa simples de "limiar alto demais" e a favor de uma causa de rampa/sequência. Isto é uma hipótese; a captura da seção 5 (RESET, +5, +3 na mesma tela, partida que falha versus partida boa) é o que a confirmaria ou derrubaria.

---

## 3. Console serial

### 3.1 Qual UART

| Afirmação | Rótulo |
|---|---|
| Transmissão do console = SIO1. 277 pontos no código escrevem o registrador de dados F8F8h; todos os caminhos de impressão (esvaziamento do anel 0x20E98, tarefa `err` 0x21ADA, despejos de erro) usam F8F8h / F8FDh. | FATO (varredura de bytes confirmada pela desmontagem dos laços de esvaziamento e da tarefa) |
| Recepção do console = SIO1. A única leitura de F8F8h como dado recebido é o tratador de interrupção 0x204F8, instalado no vetor 0Bh (IR3 do mestre) com o bit 3 da máscara zerado (0x20B51-0x20B8E). | FATO |
| O SIO0 (F4F8h) é outro enlace: o tratador de recepção 0x200B8 no vetor 0Ch (IR4) enche um anel de 256 bytes; os quadros de transmissão começam com 55h; taxas 38400 ou 19200. É o enlace com a placa de lâmpada/motor. | FATO (0x20128, 0x3DE5C...) / DEDUÇÃO quanto ao outro lado (portas.md) |
| A configuração do monitor também cita F8F8h e 115200. | FATO (HEX 0xF96B8, 0xF96F4) |
| A nota antiga de que o SIO0 é a porta mais usada tinha os dois endereços trocados; F8F8h é o SIO1 (endereço de PC 2F8h) e F4F8h é o SIO0 (3F8h). | FATO (Manual, endereços DLL0/DLL1 F4F8h/F8F8h) |

### 3.2 Configuração, multiplexação de pinos, taxa

| Item | Valor | Rótulo |
|---|---|---|
| Rotina | 0x45488(baud, porta); chamada com (115200, F8F8h) pelo `main` 0x42351 e de novo por 0x20B38 | FATO |
| Taxas aceitas | 300, 600, 1200, 2400, 4800, 9600, 14400, 19200, 38400, 57600, 115200; qualquer outra vira 115200 | FATO (0x45497-0x4551F) |
| Divisor | ((48600 / (baud / 32)) + 1) / 2 com divisão inteira: **7** para 115200, 20 para 38400 | FATO (0x45526-0x4553D) |
| Formato da linha | LCR = 03h: 8 bits de dados, sem paridade, 1 stop | FATO (0x45592) |
| Interrupções | IER = 01h (só recepção); a transmissão é por consulta ao bit 5 do LSR | FATO (0x4559D) |
| SIOCFG (F836h) | 07h: clock de taxa do SIO0, SIO1 e SSIO = SERCLK interno; entradas de modem tiradas dos pinos (bits 7, 6 = 0) | FATO (0x45587; Manual Figura 11-11) |
| SERCLK | CLK2 / 4 | FATO (Manual 11.x: "CLK2, divided by four") |
| Taxa real | Com X1 = 50,0000 MHz em CLK2: 12,5 MHz / (16 x 7) = **111 607 baud, tempo de bit 8,96 µs**, 3,1 % abaixo de 115200 (8,68 µs). A constante 48600 corresponde a um clock de 12,4416 MHz; o arredondamento de 6,75 para 7 causa o desvio de qualquer forma. | FATO (aritmética) + DEDUÇÃO (X1 alimenta CLK2; apoiado pela constante 25 000 000 no código do CLKPRS 0x451D8) |
| Pino TXD1 | Pino 112 (DACK1#/TXD1). Exige o bit 2 de PINCFG (F826h) = 1. O aplicativo nunca o liga (só faz OR de 20h em 0x4539E). | FATO (Datasheet Tabela 1; Manual Figura 11-7) |
| Pino RXD1 | Pino 118 (DRQ1/RXD1), uma entrada compartilhada com DRQ1; sem bit de multiplexação. | FATO |
| Pinos do SIO0 | P2CFG = 7Fh coloca TXD0 no pino 131 e RXD0 no pino 129. | FATO (0x448C0; Manual Figura 11-9) |
| Nível de repouso na CPU | Alto (1 lógico) no pino 112, tanto como TXD1 em repouso quanto como DACK1# inativo. Cerca de +5 V se a CPU roda com +5. | DEDUÇÃO |
| Recepção especial | O byte BDh recebido dispara um despejo de registradores que começa com "Current CS:EIP:"; os outros bytes vão para o tratador da linha de comando. | FATO (0x20517-0x20561) |

### 3.3 Candidatos a conversor de nível e conector

| Afirmação | Rótulo |
|---|---|
| IC48 é um encapsulamento de 20 terminais de passo fino com uma marcação fraca e ilegível de três linhas, e tem quatro capacitores cerâmicos SMD em volta, dois de cada lado (fotos `z_ic48.jpg`, `04_TP13-19_D3-5_IC47_J5.png`). | FATO (foto) |
| Um transceptor RS-232 de 3 V do tipo "3222" existe em TSSOP de 20 pinos e precisa de quatro capacitores de bomba de carga de 0,1 µF (pinos C1+, C1-, C2+, C2-, V+, V-). A saída do driver oscila cerca de ±5,4 V em 3 kΩ e a entrada do receptor tem cerca de 5 kΩ para o terra. | FATO ([datasheet do TI MAX3222E](https://www.ti.com/lit/gpn/MAX3222E); a ST vende a mesma função como [ST3222E](https://www.st.com/en/interfaces-and-transceivers/st3222ec.html)) |
| IC48 é, portanto, um transceptor RS-232 plausível, e a footprint idêntica vazia IC72 ao lado, um segundo, não montado. | DEDUÇÃO (encapsulamento + quatro capacitores; marcação não lida) |
| J12 é um conector de 3 pinos a cerca de 3 cm do IC48, ao lado do pad GND3 e acima do J5 (foto `05_J12_J5_SW1.png`). Ele mediu 0 V / 0 V / -5,6 V com a placa ligada. | FATO (foto) / MEDIDO (dono) |
| Uma linha de transmissão RS-232 em repouso é negativa; -5,6 V sem carga é o que um driver com bomba de carga de 3,3 V dá. Os dois pinos em 0 V seriam então o terra e a entrada do receptor (puxada para o terra pelos seus 5 kΩ). | DEDUÇÃO |
| Então J12 = console RS-232 (TX, RX, GND) alimentado pelo IC48 a partir de TXD1/RXD1 é a hipótese principal. Isso revisa a nota anterior de que J12 "provavelmente não é o console". | DEDUÇÃO |
| Alternativas não excluídas: IC48 atende o J5 (26 pinos) ou o enlace SIO0; os -5,6 V são um trilho de polarização para outra coisa; J12 é a porta da leitora de smart card citada em componentes.md. | NÃO VERIFICADO |
| Nenhuma trilha dos pinos 112/118 até IC48 ou J12 foi seguida. | NÃO VERIFICADO |

---

## 4. Candidatos a gerador de reset

Requisito (FATO): a entrada RESET do 386EX é ativa em nível **alto** (pino 110). Um supervisor comum ativo em nível baixo precisaria de um inversor ou passaria por um CPLD.

| Ref. | O que a foto mostra | Papéis candidatos | Como distinguir (desligada, salvo indicação) |
|---|---|---|---|
| IC57 | Encapsulamento pequeno de 5 terminais (três de um lado, dois do outro), sem marcação legível, ao lado da CPU e dos conectores J11/J17, com um capacitor SMD e um resistor ao lado (`z_ic57.jpg`). Uma nota anterior contou 6 terminais; a foto não é nítida o bastante para ter certeza. | (a) Supervisor de reset em SOT-23-5 (tipos com entrada de reset manual e/ou de watchdog, alguns com as duas polaridades). (b) Porta lógica única (por exemplo, o inversor que torna o RESET ativo em nível alto). (c) Regulador pequeno. | 1. Continuidade do pino 110 da CPU até cada terminal do IC57. Uma ligação direta faz dele o acionador do reset. 2. Achar o terminal de terra com o ohmímetro contra GND3: portas únicas têm o terra no pino 3; supervisores e reguladores pequenos, normalmente no pino 2. 3. Ligada, osciloscópio: a saída de um supervisor muda de estado uma vez, 100-600 ms depois de o trilho cruzar o limiar. 4. Foto macro com luz lateral para o código de 3-4 caracteres no topo. |
| IC12 | SO-8, sem marcação, ao lado de um capacitor de 100 µF (`z_ic12.jpg`), perto do IC5. | (a) EEPROM I2C que guarda a SafeRam (seção 1.4): pino 4 terra, pino 8 alimentação, pino 5 dado, pino 6 clock, pinos 1-3 fixados. (b) Supervisor de 8 pinos da classe 705/706/708 (alimentação no pino 2, terra no pino 3; o tipo 708 tem saída ativa em nível alto). (c) Outro. | 1. Quais pinos são terra e alimentação: 4/8 aponta para a EEPROM (ou um supervisor tipo 7705), 3/2 para um supervisor 70x. 2. Continuidade do pino 5 até o pino 106 da CPU (P1.4) prova a EEPROM. 3. Ligada, osciloscópio nos pinos 5/6: rajadas curtas durante "ini Reading SafeRam." = I2C. Uma linha que muda uma vez ao ligar = reset. |
| IC73 | Encapsulamento pequeno de 5 terminais ao lado dos capacitores de 330 µF e 22 µF, entre D3-D5 e TP13-TP19 (`z_ic73.jpg`, `04_...png`). | (a) LDO pequeno, por exemplo a fonte de 1,8 V do APEX_PLL (componentes.md deixa em aberto a origem desse trilho). (b) Supervisor de um trilho. | 1. Tensão DC nos seus terminais com a placa ligada: 1,8 V estável num terminal e 3,3 V em outro = regulador. 2. Continuidade até o laço de teste do APEX_PLL. 3. Continuidade até o pino 110 da CPU (esperado: nenhuma). |
| CPLD (IC4 / IC36) | - | Pode combinar a saída de um supervisor, resets por software tipo porta 92 e resets de placa, e pode acionar o próprio pino 110. | Seguir o pino 110 com o ohmímetro; se terminar num pino Altera, o supervisor está um passo mais atrás. |

Referência para a classe de supervisores de 3/5 terminais: existem versões push-pull ativa em nível baixo (809) e ativa em nível alto (810), com limiares de 2,32 V a 4,63 V, timeout de 140 ms mínimo / 240 ms típico e saída válida até 1 V. FATO ([datasheet MAX803/809/810](https://cdn.sparkfun.com/assets/e/e/e/f/e/MAX809_Datasheet.pdf)). As posições de pinos citadas acima para supervisores de 5 terminais, portas únicas, supervisores 70x e EEPROMs 24Cxx vêm da memória das pinagens usuais: NÃO VERIFICADO, conferir o datasheet de qualquer peça que a marcação revelar.

Evidência de software sobre as fontes de reset (FATO): o firmware distingue um reset de hardware dos seus próprios resets de núcleo só por P2LTC (seção 1.5); ele não tem registrador que informe "reset por watchdog" ou "brown-out".

---

## 5. Plano de medição só de leitura

Regras para todos os passos: só medir. Nenhum comando de console que grave (`boot mode`, `erase ...`, `delete saferam now`, `store ...`, `set sn`, `out reg`, `born on`). Nenhum jumper, nenhum pull-up/pull-down acrescentado, nenhuma ligação que acione um pino. Use ponta de prova x10; terra no pad GND3 ou GND2. Os números de pino da CPU supõem o PQFP de 132 pinos; confirme o pino 1 (ponto) e conte antes de confiar num número.

### 5.1 Avisos

- **Nunca ligue ao J12 a entrada RX de um adaptador USB-TTL de 3,3 V, de um ESP32 ou de qualquer entrada de nível lógico.** Um pino fica em -5,6 V e, se for uma saída RS-232, oscila até cerca de +5,5 V. Só um osciloscópio, ou o pino de recepção de uma porta RS-232 de verdade, pode observá-lo.
- Não ligue o TX de nenhum adaptador à placa nesta fase. Escutar basta.
- Os pinos 112/118/110 da CPU são provavelmente lógica de 5 V. Uma entrada de analisador lógico só de 3,3 V ou de ESP32 também não é segura ali; use o osciloscópio ou um analisador tolerante a 5 V.
- Os terminais da CPU têm passo de 0,635 mm. Uma ponta que escorrega pode curto-circuitar RESET (110) com P1.7 (111) ou TXD1 (112) com EOP# (113). Prefira uma via, um pad de resistor ou um pino de transceptor da mesma rede, uma vez encontrado por continuidade (desligada).
- Flash IC5: só olhar. Nenhuma garra de programador com a placa ligada, nenhuma gravação, nenhum apagamento, nenhuma desproteção.

### 5.2 Passos

| # | Ponto | Instrumento | Esperado numa partida boa | O que uma partida que falha mostraria |
|---|---|---|---|---|
| 1 | J12, o pino em -5,6 V (referência: o pino do J12 que tem 0 Ω para GND3) | Osciloscópio, acoplamento DC, 5 V/div, 20 µs/div, disparo único na borda de subida em 0 V, armado antes de ligar | Se for o TX do console: repouso em cerca de -5,5 V, depois rajadas oscilando até cerca de +5,5 V. Pulso mais curto = um bit = **8,96 µs** (8,68 µs se a dedução do clock estiver errada). O start bit é o nível positivo, dados com LSB primeiro, lógica invertida. Primeiro texto esperado: "Starting exe...", "OS started", "ini Reading SafeRam." | -5,6 V plano durante toda a tentativa = o firmware nunca chegou à tarefa `err` (parou na etapa 7 de 2.1 ou antes), ou J12 não é o console. |
| 2 | J12, desligada | Ohmímetro de cada pino até GND3 | Pino de terra: cerca de 0 Ω. Entrada do receptor: 3-7 kΩ. Saída do driver: alta ou indefinida. | - |
| 3 | IC48, desligada | Ohmímetro | Um par de pinos vizinhos do J12 com continuidade até dois terminais do IC48 do mesmo lado (a saída do driver e a entrada do receptor são vizinhas na pinagem do 3222: 8/9 ou 16/17). Dois terminais do IC48 com continuidade até os pinos 112 e 118 da CPU. | Sem continuidade: IC48 atende outro conector; repetir em direção ao J5. |
| 4 | Pino 112 da CPU (TXD1), ou a entrada lógica do IC48 encontrada no passo 3 | Osciloscópio, 2 V/div, 20 µs/div, disparo na borda de descida | Repouso em nível alto (cerca de 5 V, ou 3,3 V se houver conversão de nível); quadros com start bit baixo, 8 bits de dados, stop bit alto; bit de 8,96 µs; um caractere completo dura cerca de 90 µs. | Fica alto: sem saída. Fica baixo ou em nível intermediário: pino não configurado como TXD1 ou CPU parada. |
| 5 | Pino 110 da CPU (RESET) com +5 (laço vermelho "+5") e +3 (laço "+3") | Osciloscópio, 3 ou 4 canais, 1 V/div, 50 ms/div, disparo único na borda de subida do +5; repetir em 1 ms/div em torno da borda de descida do RESET | O RESET sobe com o trilho, fica alto até os dois trilhos entrarem na tolerância e depois desce uma vez, limpo. Supervisores típicos o seguram por 140-560 ms. Mínimo de que a CPU precisa: 16 ciclos de CLK2 = 0,32 µs. | (a) O RESET desce enquanto +3 ainda está abaixo de cerca de 3,0 V ou +5 abaixo de cerca de 4,5 V. (b) O RESET nunca vai a nível alto. (c) Várias bordas (trepidação). (d) RESET preso em nível alto. Qualquer um desses localiza o defeito na rampa da fonte ou no gerador de reset. Salvar uma captura de falha e uma boa, com a fonte original e com a ATX. |
| 6 | Pino 1 da CPU (UCS#), ou o chip-enable do IC5 (pino 26 do TSOP-48, de memória; confirmar por continuidade com o pino 1 da CPU) | Osciloscópio, 2 V/div, 1 µs/div, disparo na descida do RESET | Pulsos para nível baixo começam poucos microssegundos depois da descida do RESET (primeiras buscas no bloco de boot) e continuam. | Sem pulsos: CPU parada (clock, alimentação ou RESET). Pulsos que param depois de pouco tempo: a CPU partiu e depois parou, que é o quadro de "busca de lixo" de 2.5 item 1. |
| 7 | Pino 115 da CPU (CLK2) ou o pino de saída do X1 | Osciloscópio de 200 MHz ou mais, mola de terra curta | 50 MHz, presente antes da descida do RESET. | Ausente ou atrasado: problema de partida do oscilador. |
| 8 | Pino 114 da CPU (WDTOUT) | Osciloscópio, 2 V/div, 1 ms/div; depois 100 ns/div | Ou baixo constante (clock do watchdog parado pelo bloco de boot) ou pulsos altos de 0,32 µs a cada 2,6 ms (padrão livre: 65536 ciclos de 25 MHz). Os dois são compatíveis com uma unidade funcionando. | Útil junto com o passo 5: se o RESET pulsa no mesmo ritmo do WDTOUT, a saída do watchdog está ligada ao caminho do reset. |
| 9 | Pino 85 da CPU (P3.5) e pino 104 (P1.2) | Osciloscópio, 2 V/div, 100 ms/div | Os dois vão a nível alto depois de cada fase "Loading FPGA 6k...". | Baixo depois de três tentativas = erro 50-77 / 50-78; então olhar o CPLD e o trilho de 3,3 V, não a CPU. |
| 10 | Pinos 5 e 6 do IC12 (se o passo 4.IC12 mostrar a pinagem de EEPROM) | Osciloscópio, 2 V/div, 100 µs/div | Rajadas de atividade I2C logo depois de "OS started" (a leitura da SafeRam: byte de endereço A0h, depois A8h para a cópia de cima). | Nenhuma atividade embora o console tenha impresso "ini Reading SafeRam.": problema no registrador de clock I2C (CPLD) ou na EEPROM. |
| 11 | Entrada de reset do IC5 (pino 12 do TSOP-48, de memória) | Osciloscópio com o RESET (pino 110) | Baixa enquanto o RESET está alto, alta depois, mesmas bordas. | Presa permanentemente em nível alto ou liberada num momento diferente: ver 2.5 item 3. |
| 12 | LEDs do painel e D3-D5 | Olhos | Padrão normal de partida. | Os três LEDs do painel piscando = Boot Mode (o bloco de boot está vivo e escolheu download: SW7 ou CRC). Painel apagado sozinho não diz nada: o painel é acionado tarde. |

Leitura do resultado dos passos 1/4 junto com 5/6:

| Console | RESET (passo 5) | UCS# (passo 6) | Significado |
|---|---|---|---|
| Aparece texto | normal | ativo | CPU e cadeia de boot estão bem; seguir a última linha do console. |
| Mudo | anormal | nenhum ou breve | Rampa da fonte / gerador de reset: a causa de hardware que o sintoma sugere. |
| Mudo | normal | ativo continuamente | Parado dentro do bloco de boot, do monitor ou antes da tarefa `err`; ou em Boot Mode. Verificar os LEDs (passo 12). |
| Mudo | normal | nenhum | CPU parada com um reset bom: clock (passo 7) ou alimentação da CPU. |

Configuração serial para escutar, uma vez confirmada a porta: 115200 8N1 numa porta RS-232 de verdade. Se o texto vier embaralhado, ajuste o adaptador para 111600 baud; a placa é 3,1 % lenta por projeto (seção 3.2).

---

## 6. Pontos em aberto (NÃO VERIFICADOS)

1. Tudo dentro do bloco de boot: vetor de reset, configuração de RAM/chip-select, leitura do SW7, verificação de CRC, tratamento do watchdog, PINCFG. Só uma leitura do IC5 acima de 0x1D0000 mostraria isso; isso está fora deste plano só de leitura.
2. B = 0x1D0000 (deduzido da posição do carimbo) e a ligação das linhas de endereço da flash.
3. Identidade de IC5, IC12, IC48, IC57, IC73 e dos CPLDs IC4 / IC36.
4. Lista de redes: pinos 112/118 até IC48 até J12; pino 110 até o seu acionador; pino 114; entrada de reset do IC5.
5. Encapsulamento de IC2 (132 pinos suposto) e tensão de alimentação (5 V deduzido).
6. Se o monitor ETS imprime alguma coisa por conta própria, e se o seu teste de memória roda.
7. Se X1 alimenta mesmo o CLK2 (define a taxa exata).
8. A hipótese de brown-out de 2.5: plausível, não demonstrada. Uma captura de energização boa e uma que falha (passo 5) decidem.
9. O significado do dword 0x60000 guardado em B - 0xD8 e o endereço real de início do FPGA escrito pelo programa de download.

## 7. Ferramentas (em `tools/links/`, todas só de leitura, caminhos como argumentos)

| Script | Uso | Exemplo |
|---|---|---|
| `dis32.py` | Desmontar uma faixa, 32 ou 16 bits | `dis32.py 6G_1094.bin 20000 F8000 70 16` |
| `dis_annot.py` | O mesmo, com strings da RAM inicializada e nomes de registradores do 386EX como comentários | `dis_annot.py 6G_1094.bin 20000 D5420 42958 6C0` |
| `raminit.py` | Reconstruir a imagem da RAM a partir dos registros ROMINIT; imprimir strings ou bytes em endereços de RAM | `raminit.py 6G_1094.bin 20000 D5420 s 10430` |
| `xref_imm.py` | Referências a uma constante, ou a uma string de RAM encontrada pelo texto | `xref_imm.py 6G_1094.bin 20000 --str D5420 "Reading SafeRam"` |
| `io_scan.py` | Onde um número de porta é carregado em DX, com o tipo de acesso | `io_scan.py 6G_1094.bin 20000 F4C0-F4CF` |
| `flash_ids.py` | Tabela de IDs de flash aceitos e geometria (cerca de 80 s) | `flash_ids.py 6G_1094.bin 20000 D5420` |

`6G_1094.bin` é a imagem plana produzida a partir do `.fir` por `tools/firmware/hex2bin.py`; ela não é guardada no repositório.

## 8. Fontes

- Pacote de firmware `6G_1094.fir` (endereços como HEX acima) e texto do manual de serviço (`man.txt`), ambos fornecidos pelo dono; não redistribuídos.
- Intel386 EX Embedded Microprocessor User's Manual (1995): capítulos 5 (porta 92h), 6 (reset, clocks), 10 (watchdog), 11 (serial, configuração de pinos), 13 (portas), 14 (chip selects). Datasheet do Intel386 EX 272420: Tabela 1, seção 3.5.
- [Datasheet do Am29F160D](https://docs.rs-online.com/f0d4/0900766b808c64fd.pdf): IDs 01h / 22D2h / 22D8h, mapas de setores, tVCS, temporização do RESET#.
- [Datasheet do A29L160](https://www.farnell.com/datasheets/59674.pdf): flash de 3 V, 16 Mbit, com setor de boot, mesmos mapas de setores e conjunto de comandos (usado só como exemplo da família).
- [Datasheet do TI MAX3222E](https://www.ti.com/lit/gpn/MAX3222E): transceptor RS-232 de 20 pinos, pinagem, capacitores, excursão da saída, resistência de entrada do receptor. [Página do produto ST3222E](https://www.st.com/en/interfaces-and-transceivers/st3222ec.html).
- [Datasheet MAX803/MAX809/MAX810](https://cdn.sparkfun.com/assets/e/e/e/f/e/MAX809_Datasheet.pdf): supervisores de reset de 3 terminais, polaridades, limiares, timeout.
- Fotos: `/mnt/user-data/uploads/*`, recortes `z_ic12.jpg`, `z_ic48.jpg`, `z_ic57.jpg`, `z_ic73.jpg`, mapas `hardware/maps/04_TP13-19_D3-5_IC47_J5.png`, `05_J12_J5_SW1.png`.
