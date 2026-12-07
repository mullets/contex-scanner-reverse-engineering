# 03 - Interface FireWire (IMDB01 / TSB43AA82) e o caminho SBP-2 no firmware 6G_1094

> **Revisão 7/dez:** análise estática histórica do pacote `6G_1094`, não um dump demonstrado da imagem instalada (Executable 1335). Ver [revisão TI e bancada](../../docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md). Snapshot de interrupção zerado não prova ausência de escrita anterior; a CPU limpa flags. O campo de endereço em 48h e a entrada da ROM são em quadlets. O CRC completo exige os quadlets GUID omitidos dos logs públicos. Atribuição do defeito ao firmware instalado e efeito nos hosts continuam por demonstrar.

English version: [03-firewire-imdb-sbp2.en.md](03-firewire-imdb-sbp2.en.md)

## Resumo (pt-BR)

- O firmware acessa o TSB43AA82 em E/S 0x1000-0x11FF (registrador `A` do chip = porta `0x1000 + 2*A`, palavra baixa; `+4` = palavra alta) e o CPLD da IMDB em 0x17FC (ID da placa, 0x402) e 0x17FE (registrador de controle; bit 5 = pulso de reset do chip).
- O erro 60-85 só é gerado no boot ("sci initializing"): teste de ID/endianness no registrador 00h e "walking 1" nos registradores C4h/BCh. Se o console mostra "1394 chip TSB43AA82 (x) found" sem 60-85, o barramento de dados/endereço via J21 está funcionando.
- A enumeração (Config ROM) é respondida sozinha pelo chip depois da inicialização; o LOGIN depende de interrupção (IRQ8, vetor 0x70) chegar à CPU e do firmware responder. Enumerar sem conseguir logar é compatível com linha de interrupção morta, mas isso é hipótese.
- No código do LOGIN não existe nenhuma consulta ao estado de erro do scanner. INQUIRY e REQUEST SENSE nunca viram CHECK CONDITION por erro de hardware; TEST UNIT READY força status GOOD. Os outros comandos (READ/WRITE BUFFER, SEND DIAGNOSTIC, SET WINDOW, SCAN...) retornam CHECK CONDITION chave 4 enquanto houver erro de hardware ativo.
- Após cada bus reset, se passarem ~20 s sem nenhum ORB de comando, o próprio scanner reinicializa o chip e força novo bus reset, em laço. A janela de reconexão é de 1 s.
- O CRC do cabeçalho da Config ROM é calculado sobre 0x420 quadlets em vez de 0x20 (erro de firmware); consequência nos hosts não verificada.
- Nada aqui prova a causa do Code 10. As hipóteses e os testes de bancada (console serial, Linux dmesg, macOS ioreg) estão na seção 6.
- Não foi possível ligar sinais a pinos de J21: as fotos abertas mostram a SUCF01 e a fonte, não a IMDB.

---

## 0. Convenções e fontes

- HEX = endereço no mapa de arquivo de `6G_1094.bin` (offset no arquivo = HEX - 0x20000, VA = 0x400000 + HEX). Endereços de RAM são escritos `[0x...]`.
- Rótulos: **FATO** (endereço no firmware, página do datasheet ou arquivo citado), **DEDUÇÃO** (base indicada), **NÃO VERIFICADO**.
- Datasheet: Texas Instruments, *TSB43AA82A-EP 1394 Integrated PHY and Link-Layer Controller, Data Manual*, SGLS221, dezembro de 2003 (141 páginas), baixado de `https://datasheet.octopart.com/V62/04650-01XE-Texas-Instruments-datasheet-11551861.pdf`. Citado abaixo como "DS p. x-y" (página impressa). É a variante "A-EP"; o manual do TSB43AA82 simples (SLLS461) não estava acessível. **DEDUÇÃO**: o mapa de registradores é o mesmo, porque todo padrão de acesso abaixo bate com ele.
- Numeração de bits da TI: bit 0 = MSB (DS p. 3-1). Uma máscara de firmware `0x08000000` é, portanto, o "bit TI 4".
- Texto do manual de serviço: `agents/placa/man.txt`. Notas anteriores: `analysis/pt-BR-raw/{portas,modulos,erros,console}.md`.
- Ferramentas escritas para esta nota (todas recebem caminhos como argumentos): `tools/links/fwq.py` (desmontagem, chamadores, imediatos, strings), `tools/links/regscan.py` (acessos a portas relativos à porta base), `tools/links/regconst.py` (resolve a tabela de offsets de registradores e máscaras do driver), `tools/links/summ.py` (listagem condensada), `tools/links/vt.py` (despejo de vtable).
- Objetos de software (nomes tirados das próprias strings de depuração do firmware): `sci` = inicialização da placa de interface; `pfi` = objeto e tarefa da unidade 1394 (vtable HEX D42D4); `dfi` = driver do TSB43AA82 (vtable HEX D432C); `hfi` = auxiliar de baixo nível do chip; `ifi` = tarefa de serviço de interrupção; `psp` = processador de comandos SCSI; `mrs` = árbitro de status/sense SCSI.

---

## 1. Mapa de portas 0x1000-0x17FF

### 1.1 Regra de endereçamento

- **FATO** (HEX B1ABB): o construtor do pfi ajusta a porta base do driver para 0x1000.
- **FATO** (auxiliar de escrita HEX B775C, auxiliar de leitura B778C): um registrador de 32 bits do chip é acessado como dois ciclos de E/S de 16 bits, palavra baixa em `base+off`, palavra alta em `base+off+4`.
- **FATO** (HEX B7381): o valor lido no offset 0 é comparado com 0x4300820x; DS p. 3-6 dá 4300 820h como campo fixo Version do registrador 00h. Com essa âncora, endereço do chip `A` = `off / 2`.
- **DEDUÇÃO** (pela regra acima): o bit 1 de endereço da CPU seleciona o bit 0 de endereço do chip, o A2 da CPU seleciona a metade de 16 bits; o chip é usado como dispositivo de 16 bits dentro do chip-select CS0 (E/S 0x1000-0x17FF, 16 bits, segundo `portas.md` linha 27).
- **FATO** (HEX D4DE0-D4FB0): o driver guarda os offsets de porta e as máscaras de bits numa tabela constante; `regconst.py` resolve todos eles. Todo offset da tabela é múltiplo de 8 e corresponde a um registrador que existe na Tabela 3-1 do DS (p. 3-2 a 3-6).

### 1.2 Registradores do TSB43AA82 usados pelo firmware

Todas as linhas são **FATO** para "porta / onde é usado" (endereços indicados) e **FATO** para o nome do registrador (DS seção 3.4.x). A coluna "finalidade" é **DEDUÇÃO** a partir das descrições de bits do DS, salvo quando uma string de depuração a declara.

| Porta (lo/hi) | Reg. do chip | Nome no DS (página) | Uso no firmware (HEX) | Finalidade |
|---|---|---|---|---|
| 0x1000/0x1004 | 00h | Version/Revision (3-6) | B729C | autoteste de ID do chip e de endianness |
| 0x1010/0x1014 | 08h | Control (3-7) | B6FFC, BAD1E, BAEAC, B335C, B33DC, BC5D6 | bit TI 4 Bsy0 ligado durante a inicialização / suspensão, zerado no fim; bit TI 7 ACArbOn ligado; bit TI 10 RstTr |
| 0x1018/0x101C | 0Ch | Interrupt (3-9) | B705E (escreve FFFFFFFF), B553D | limpa tudo; lê e reconhece na tarefa de serviço |
| 0x1020/0x1024 | 10h | Interrupt mask (3-9) | BAE24, BC4A6, BC510 | habilita os bits TI 0,2,4,24,26,27,28,29,31 (Int, Breset, Endslf, ATFEnd, MOREnd, COREnd, DTFEnd, DRFEnd, AgntWr) |
| 0x1040/0x1044 | 20h | PHY access (3-11) | BABDC | lê um registrador do PHY e o reescreve com 0x40 em OR: pedido de bus reset |
| 0x1048/0x104C | 24h | Bus reset (3-11) | BAB6C | número do barramento, número do nó, BRFErr_Code, contagem de nós |
| 0x1050/0x1054 | 28h | Time limit (3-12) | B7077 | escrito 0x3E8008E0: SplitTimeOut 0x3E80 (2 s), RetryInterval 8, RtryLmt 0xE |
| 0x1058/0x105C | 2Ch | ATF status (3-12) | B70C6, B7185, BB30C | campo de tamanho 0x80, ATFClr (TI 19) |
| 0x1060/0x1064 | 30h | ARF status (3-13) | B70DE, BB21C | campo de tamanho 0x8E, ARFClr, ARFThere |
| 0x1068/0x106C | 34h | MTQ status (3-13) | B710A, BBA40 | MTQClr |
| 0x1070/0x1074 | 38h | MRF status (3-14) | B7134, BB33C, B55AA | MRFClr, teste de MRFEmp |
| 0x1078/0x107C | 3Ch | CTQ status (3-14) | B7090, BB9E4 | campo de tamanho 0x10, CTQClr |
| 0x1080/0x1084 | 40h | CRF status (3-15) | B70A8, BB42C, BB56B | campo de tamanho 0x40, CRFClr, CRFThere |
| 0x1088/0x108C | 44h | ORB fetch control (3-16) | BAE4A, BB0DC, BC445, BC617, B5782 | MAgtVld (TI 0), MAgtBsy (TI 1), CAg0Vld (TI 16), DrBSnp (TI 20), CAg0Rdy (TI 24) |
| 0x1090/0x1094 | 48h | Management agent (3-17) | BA9BE | escrito 0x00004000 |
| 0x1098/0x109C | 4Ch | Command agent (3-17) | BA9E2, BC3AF | 0x00010040 no set-configuration, 0x00004010 no login |
| 0x10A0/0x10A4 | 50h | Agent control (3-17) | BC3D3-BC421, BC56F | node ID do iniciador, WrNdID (TI 14), AgntVld (TI 12) |
| 0x10B8/0x10BC | 5Ch | Agent status (3-19) | BB13B, BC381, BC5AC, B57E4 | DrBll0, Rst0 (TI 5), Dead0 (TI 4), DrBClr0 (TI 6) |
| 0x10C0/0x10C4 | 60h | Transaction timer control (3-20) | B557B, BBE44 | testes de DTErr/DRErr/ATErr/MTErr/CTErr |
| 0x10E0, 0x10E8, 0x10F0 | 70h, 74h, 78h | Write-First / -Continue / -Update (3-22) | BBE90-BBEE7 | monta pacotes de pedido de leitura/escrita ("dfi ReadRequest", "dfi WriteRequest") |
| 0x1100, 0x1108, 0x1110 | 80h, 84h, 88h | ARF / MRF / CRF read (3-22, 3-23) | BB29E, BB3BE, BB5CB | resposta, ORB de gerenciamento, ORB de comando |
| 0x1118/0x111C | 8Ch | Config ROM control (3-23) | B75E5 | escrito 0x00840084 (tamanho da ROM 0x84 bytes) |
| 0x1120/0x1124 | 90h | DMA control (3-23) | BC7FD, BCBDD, BCD73 | habilitação da FIFO de dados, direção, empacotadores |
| 0x1128/0x112C | 94h | Bulky interface control (3-25) | BC8A2, BCC76 | modo da interface de dados volumosos (bulky) (0x1680 / 0x0370 em SendImage) |
| 0x1130, 0x1138 | 98h, 9Ch | DTF/DRF size, available (3-26) | BC92B, BD2F1 | |
| 0x1148, 0x1150 | A4h, A8h | DTF first/continue, update (3-27) | BD5F8, BD64E | entrada de dados por PIO |
| 0x1160-0x117C | B0h-BCh | DTF control (3-27) | BCAEC, BCE3E-BCE8B, B73C5 | tamanho/contagem de blocos, ID e offset de destino; BCh também usado pelo autoteste |
| 0x1180-0x119C | C0h-CCh | DRF control (3-28 e seg.) | BD29E, B73A2 | C4h também usado pelo autoteste |
| 0x11C8/0x11CC | E4h | DTF/DRF page count (3-32) | BCE02 | modo de tabela de páginas |
| 0x11F0/0x11F4 | F8h | Log/ROM control (3-38) | B7604-B772C | 0x8000, 0x8400, depois 0x4000 |
| 0x11F8/0x11FC | FCh | Log/ROM data (3-39) | B765C, B76E5 | escrita e releitura da Config ROM |

- **FATO** (HEX BAFEC-BB0C4, string "dfi%c saving id: %.8s %.16s"): antes de um bus reset deliberado, o driver escreve os 8+16 caracteres de identidade nos registradores E4h, B8h, BCh, C4h, C8h, CCh. **DEDUÇÃO**: o chip é usado como memória de rascunho para a identidade através de um reinício. **NÃO VERIFICADO**: quem a relê (não está nesta imagem).

### 1.3 Registradores do CPLD / da placa (IC1 "IMD.002-1" por dedução)

| Porta | Acesso | Uso no firmware (HEX) | Rótulo |
|---|---|---|---|
| 0x17FE/0x17FF | R/W de 16 bits, chamado "REG00" nas strings de depuração | 54A1C: walking-1 e depois walking-0 sobre 16 bits, releitura e comparação | FATO |
| 0x17FC | leitura de 16 bits | 54B90: ID da placa, guardado em `[0x4E764]`; 0x402 imprime "IMDB board with IEEE1394 present" (HEX 55126) | FATO |
| 0x17FE bit 5 | liga, laço de atraso, zera | B6FCE, B701C, BACF3, BAF33, sempre seguido de ligar Bsy0 no reg. 08h | FATO; o significado "strobe de reset para o chip 1394" é DEDUÇÃO |
| 0x17FE bit 6 | zerado na inicialização do pfi (B1B18); ligado por B5A1A, zerado por B5A08; ligado em SendImage (BCED0) | FATO; o significado "habilita o handshake de dados volumosos" é DEDUÇÃO |
| 0x17FE bit 7 | zerado na inicialização do pfi (B1B08) e em SendImage (BCD22) | FATO; significado NÃO VERIFICADO |
| 0x17FA | usado só pelos drivers USB/SCSI (`portas.md` linha 114) | FATO (nota anterior) |

- **DEDUÇÃO**: esses registradores ficam no CPLD da IMDB porque respondem dentro de CS0 num endereço que o TSB43AA82 (8 bits de endereço, DS p. 3-1) não consegue decodificar, e porque 0x17FC devolve um ID específico da placa.
- **NÃO VERIFICADO**: se o bit 5 aciona o pino de reset físico do chip. Se acionar, as escritas de Time-limit e de tamanho de FIFO feitas uma vez no construtor (seção 2.2 passo 6) se perdem com o segundo pulso em BACDC, e valem os padrões do datasheet.

---

## 2. Inicialização e o autoteste 60-85

### 2.1 "sci initializing" (HEX 54BBC)

1. **FATO** (54BBC): imprime "sci initializing... ".
2. **FATO** (54A1C): teste de REG00 em 0x17FE; se passar, lê 0x17FC. Se falhar, o ID é forçado a 0 ("IM board NOT present", HEX 550A5).
3. **FATO** (54CD6-54CE3): para o ID 0x402, o código chama `0x44748(0, 2)` e depois `0x54D9C(slot=1, type=3)`. Tabela de saltos HEX 54F30: o tipo 3 aloca 0x9F8 bytes e roda o construtor do pfi B1A5C.
4. **FATO** (54ED8): se o objeto for NULL, gera-se o erro 0xCC com " (IM%c)".
5. **FATO** (B1A7C): a inicialização do pfi aloca o driver dfi (0x68 bytes), base 0x1000, guarda o número do slot (dfi+0x58 = 1), zera os bits 7 e 6 de 0x17FE e cria sua mailbox.
6. **FATO** (B1BA4-B1BCE): lê a porta 0xF86A e, se algum dos bits 0-2 for 0, imprime "REBOOTED" e faz `[pfi+0x86C]=1`. **DEDUÇÃO**: detecção de reinício a quente.
7. **FATO** (B586C): cria a tarefa "ServiceIsr" (HEX B54BC) e instala o tratador de interrupção: o slot 0 usa o vetor 0x0D (tratador B595C), o slot 1 usa o vetor 0x70 (tratador B59AC).
8. **FATO** (BA92C, B6FBC): liga o bit 2 da porta 0x2C0, chama `0x446A8(3)`, zera o bit 4 de 0x2C0 e depois roda o construtor do chip (2.2).

### 2.2 Construtor do chip (HEX B6FBC) e autoteste (HEX B729C)

1. **FATO** (B6FCE-B6FF9): pulso em 0x17FE bit 5.
2. **FATO** (B6FFC-B700D): reg. 08h |= 0x08000000 (Bsy0: DS p. 3-7, "ack_busy_X is sent to all incoming packets").
3. **FATO** (B729C-B731B): lê o reg. 00h (valor V1); escreve FFFFFFFF; lê (V2); escreve 0.
4. **FATO** (B7336-B7386): lê de novo (V3). Condições para passar: V3 == V1; low16(V1) == high16(V2); high16(V1) == low16(V2); (V1 & 0xFFFFFFF0) == 0x43008200. DS p. 3-6: escrever FFFFFFFF inverte o endianness da interface com o host, escrever 0 o restaura.
5. **FATO** (B74C5): se uma comparação falhar, gera-se o erro 0x55 com " (failed to read chip ID: %08X %08X)" e as portas 0x1000/0x1004 são despejadas. (B74A5): se só o ID for diferente, erro 0x55 com "(chip ID unknown: %08Xh)". O índice de erro 0x55 é "ERROR 60-85: IMx, 1394 chip error" (`erros.md` linha 107).
6. **FATO** (B739D-B7498): para v = 1, 2, 4 ... 0x40000000: escreve v no reg. C4h e ~v no reg. BCh, relê os dois; uma divergência gera o erro 0x55 com " (%04Xh: %08Xh<>%08Xh)" (offset de porta 0x188 ou 0x178, valor lido, valor esperado).
7. **FATO** (B701A-B71D0): segundo pulso de reset e Bsy0; reg. 0Ch = FFFFFFFF; reg. 28h = 0x3E8008E0; regs. 3Ch = 0x10, 40h = 0x40, 2Ch = 0x80, 30h = 0x8E; depois o bit TI 19 (xxxClr) é ligado em 34h, 38h, 3Ch, 40h, 2Ch, 30h.
8. **FATO** (chamadores: B729C só a partir de B7015; B6FBC só a partir de BA981): o autoteste roda uma vez por boot. Não há novo teste depois.

O que o 60-85 diz e o que não diz:

- **DEDUÇÃO** (pelos passos 3-6): passar no teste prova chip select, strobes de leitura/escrita, D0-D15 nas duas metades e pelo menos as linhas de endereço que distinguem 00h, BCh, C4h. Ele não exercita nenhuma interrupção, nenhum PHY, nenhuma função do lado do cabo.
- **DEDUÇÃO**: "enumera no PC" mais "sem 60-85" deixa como áreas em aberto a linha de interrupção, o comportamento do PHY/link depois do login e o estado do firmware.

### 2.3 Início da tarefa pfi (HEX B318C) e primeira energização do chip (HEX BACDC)

1. **FATO** (B3199): a tarefa primeiro chama o método +0x0C do dfi = BACDC.
2. **FATO** (BACEC): mascara a interrupção da placa (HEX B71DC escreve a máscara do 8259 em 0xF021/0xF0A1 usando o número de IRQ da tabela HEX CEF58: slot 0 = 5, slot 1 = 8).
3. **FATO** (BACF3-BAD79): pulso de reset; reg. 08h |= Bsy0; reg. 08h |= bit TI 7 (ACArbOn).
4. **FATO** (BADE1): "set configuration" (BA98C, seção 3).
5. **FATO** (BADE4-BAE47): registrador de máscara de interrupção escrito (ver tabela).
6. **FATO** (BAE4A-BAEA1): reg. 44h |= bit TI 0 (MAgtVld). DS p. 3-16: daqui em diante o chip busca sozinho um ORB de gerenciamento quando o iniciador escreve o registrador do management agent.
7. **FATO** (BAEA7-BAF04): desmascara a interrupção, zera Bsy0.

---

## 3. Configuration ROM montada pelo firmware (HEX BA98C)

**FATO** para todo valor (imediatos em BAA04-BAADD); nomes do leiaute segundo IEEE 1394 / SBP-2 e a Figura 5-1 do DS (p. 5-1), que mostra as mesmas chaves.

| Offset na ROM | Valor | Significado | Fonte |
|---|---|---|---|
| 0x00 | 0x0420xxxx | cabeçalho do bus info: info_length 4, crc_length 0x20, CRC preenchido | imediato 0x04200000 em BAA17 |
| 0x04 | 0x31333934 | "1394" | BAA32 |
| 0x08 | 0x00FF2000 | opções do nó | BAA3E |
| 0x0C | 0x0008C3nn | vendor 0x0008C3 + chip_ID_hi | `0x8C300 | ([0x486D8] & 0xFF)` em BAA2D-BAA45 |
| 0x10 | `[0x486DC]` | chip_ID_lo | BAA09 |
| 0x14 | 0x0004xxxx | diretório raiz, 4 entradas | BAA04 |
| 0x18 | 0x030008C3 | Module_Vendor_ID 0x0008C3 | BAA4A |
| 0x1C | 0x8100000E | folha de texto do fabricante, offset 0x0E quadlets | BAA51 |
| 0x20 | 0x0C0083C0 | Node_Capabilities | BAA58 |
| 0x24 | 0xD1000001 | diretório de unidade, offset 1 | BAA5F |
| 0x28 | 0x000Axxxx | diretório de unidade, 10 entradas | BAA66 |
| 0x2C | 0x1200609E | Unit_Spec_ID 0x00609E | BAA6D |
| 0x30 | 0x13010483 | Unit_SW_Version 0x010483 | BAA74 |
| 0x34 | 0x3800609E | Command_Set_Spec_ID 0x00609E | BAA7B |
| 0x38 | 0x390104D8 | Command_Set 0x0104D8 | BAA82 |
| 0x3C | 0x54004000 | Management_Agent offset 0x4000 quadlets = FFFF F001 0000 | BAA89 |
| 0x40 | 0x3A000A08 | Unit_Characteristics | BAA90 |
| 0x44 | 0x3D000004 | chave 0x3D, valor 4 (timeout de reconexão, na nomenclatura SBP-2) | BAA97 |
| 0x48 | 0x14060000 | Logical_Unit_Number: tipo de dispositivo 6 (scanner), LUN 0 | BAA9E |
| 0x4C | 0x1700nnnn | Model_ID = `[0x4865C]` de 16 bits | BAAA5, BAAEA-BAAFF |
| 0x50 | 0x81000006 | folha de texto do modelo, offset 6 | BAAAC |
| 0x54-0x64 | folha, 4 quadlets | texto do fabricante; padrão "Contex  ", sobrescrito com 9 bytes de `[0x4865E]` | BAAB3-BAABA, BAAFD-BAB02 (HEX 3AEA8 modo 1) |
| 0x68-0x80 | folha, 6 quadlets | texto do modelo; padrão "Scanner 00      ", sobrescrito com 17 bytes de `[0x48667]` | BAAC8-BAADD, BAB0B-BAB0D (HEX 3AEA8 modo 2) |

- **FATO** (HEX 3A025-3A058): as mesmas strings de RAM `[0x4865E]` (8 caracteres) e `[0x48667]` (16 caracteres) são os campos vendor e product do INQUIRY SCSI.
- **DEDUÇÃO** (string "\n%.8s%.16s (%s - %s)" impressa em HEX 37D56 a partir dos mesmos endereços; registros de modelo como "hp 815mfp" perto do offset de arquivo 0xAB553 em `fir_strings.txt`): as strings vêm da tabela de modelos escolhida pelo tipo de scanner, então uma unidade com marca HP não se anuncia como "Contex". **NÃO VERIFICADO**: o texto exato nesta unidade.
- **FATO** (B75CC): a ROM é carregada assim: reg. 8Ch = 0x00840084; reg. F8h = 0x8000 e depois 0x8400; 33 quadlets no reg. FCh; F8h = 0x8400; impressão opcional de releitura "READ CONFIG ROM" só com nível de depuração >= 1; F8h = 0x4000 (bit TI 17 ROMValid, DS p. 3-38). Depois disso, o chip responde sozinho às leituras da Config ROM (DS p. 3-38, descrição de ROMValid).
- **DEDUÇÃO**: a enumeração da Config ROM no PC não precisa de atividade da CPU depois que BACDC rodou uma vez.

### 3.1 Rotina de CRC e um defeito no CRC do cabeçalho

- **FATO** (HEX B753C): o auxiliar de CRC recebe um ponteiro para um quadlet de cabeçalho, usa os 16 bits altos do cabeçalho como número de quadlets seguintes, roda o algoritmo CRC-16 por nibble e guarda o resultado nos 16 bits baixos. Ele é chamado para o diretório raiz, o diretório de unidade, as duas folhas e depois o cabeçalho do bus info (BAB1B-BAB4A).
- **FATO**: para os cabeçalhos de diretório e de folha, os 16 bits altos são o comprimento (4, 0xA, 4, 6), o que está correto. Para o cabeçalho do bus info 0x04200000, os 16 bits altos são 0x0420, então o laço percorre 1056 quadlets, embora a ROM tenha 33 quadlets e o crc_length diga 0x20.
- **DEDUÇÃO**: o campo rom_crc é calculado sobre a ROM mais cerca de 4 KB do que vier depois na pilha da tarefa e no objeto, então normalmente não vai bater com um CRC tomado sobre crc_length quadlets, e pode variar de um boot para outro.
- **NÃO VERIFICADO**: efeito nos hosts. Os três PCs mostraram um nome de dispositivo, então a ROM foi lida; se algum componente do Windows rejeita depois um CRC de bus info errado não se sabe.
- **FATO** (HEX 3AEA8): a cópia de texto escreve 9 e 17 bytes. O 9º byte do fabricante cai no byte mais alto do cabeçalho da folha do modelo; o 17º byte do modelo cai um byte depois do fim do buffer local. **DEDUÇÃO**: inofensivo quando esses bytes são NUL (são os terminadores das strings), que é o caso esperado.

---

## 4. Caminho SBP-2

### 4.1 Tarefa de serviço de interrupção (HEX B54BC)

**FATO** para cada linha (endereços indicados); nomes dos bits de interrupção segundo DS p. 3-9, 3-10.

| Bit de interrupção (reg. 0Ch) | Condição | Mensagem enviada ao pfi | HEX |
|---|---|---|---|
| Breset (TI 2) | - | 0x40000000 ("bus reset") | B55FA |
| Endslf (TI 4) | - | 0x20000000 (self-ID concluído) | B561C |
| ATFEnd (TI 24) | ATErr zerado / ligado no reg. 60h | 1 / "ifi ATERR" | B56BB |
| MOREnd (TI 26) | MTErr ligado | 3, "ifi MTERR" | B5706 |
| MOREnd (TI 26) | MRF não vazia **e** `[0x60900] != 1` | 0 (pedido de gerenciamento) | B571F-B573D |
| COREnd (TI 27) | CTErr zerado | 5 (ORB de comando) | B5782-B5838 |
| DTFEnd / DRFEnd (TI 28 / 29) | bit de erro zerado / ligado | 1 / 3 | B5635, B5678 |
| AgntWr (TI 31) | - | 0x0C ("ML_PFI_AGENT_WRITTEN") | B5843 |

- **FATO** (B32FC-B330F): `[0x60900]` vai a 1 quando o campo BRFErr_Code do reg. 24h é diferente de zero após o self-ID, e é zerado quando é zero. A impressão é "pfi%c bus ID %Xh, node ID %Xh of %d nodes, error code %Xh".
- **DEDUÇÃO**: depois de um bus reset com erro de self-ID (códigos em DS p. 3-11), um ORB de gerenciamento é buscado pelo chip mas descartado pelo firmware: nenhuma resposta de login, nenhum status.

### 4.2 Tratamento do bus reset e os dois temporizadores

- **FATO** (B3280-B329F, B1C7C): ao receber a mensagem de bus reset, a tarefa imprime "pfi%c bus reset", suspende o chip (Bsy0 + máscara de interrupção, HEX B335C), imprime "pfi%c re-initializing", faz `[pfi+0x86C]=1`, registra a contagem de ticks em `[pfi+0x9F0]` com `[pfi+0x9F4]=1` e retoma (HEX B33DC).
- **FATO** (B319C-B31C8): enquanto `[pfi+0x86C]` for diferente de zero, a espera na mailbox usa um timeout de `(1000000/[HEX C4A8C]) * 20` ticks; `[HEX C4A8C]` = 5000. (B202E-B2049): o mesmo divisor converte ticks em segundos, então o timeout é de 20 s.
- **FATO** (B31E6-B320B): no timeout, a tarefa imprime "pfi%c auto bus reset" e chama o método +0x08 do pfi (HEX B1D3C): parada, "saving id", pulso de reset, pedido de bus reset ao PHY (BABDC), 7 atrasos, primeira energização completa do chip (BACDC).
- **FATO** (B2AA0): `[pfi+0x86C]` só é zerado quando um ORB de comando foi buscado com sucesso. (B1CE1): ele volta a 1 em todo bus reset.
- **DEDUÇÃO**: ligado a um host que nunca envia um ORB de comando, o scanner gera um bus reset a cada 20 s, aproximadamente, enquanto essa situação durar.
- **FATO** (B1FDE-B20A3): no primeiro ORB de gerenciamento após um bus reset, o firmware imprime "pfi%c bus reset timeout: %d sec, elapsed: %d sec" com a constante 1 e, se tiver passado mais de 1 s, imprime "pfi%c reconnect time-out" e esquece o login (node ID 0xFFFF, EUI-64 todo em uns).
- **DEDUÇÃO**: a janela de reconexão é de 1 s, coerente com reconnect_hold = 0 na resposta de login (4.3).

### 4.3 ORB de gerenciamento e LOGIN (HEX B1F8C, B210C, B215C, B219C, B259C)

1. **FATO** (B1FC3-B1FDC): 11 quadlets são lidos da MRF para `pfi+0x878...`. Campos usados depois: node ID do iniciador `[+0x87E]`, endereço do ORB `[+0x87C]`/`[+0x880]`, endereço da resposta de login `[+0x88C]`/`[+0x890]`, byte de função `[+0x896]`, endereço da status FIFO `[+0x89C]`/`[+0x8A0]`.
2. **FATO** (B20AD-B2105): para a função 0 (LOGIN), e para RECONNECT quando existe um login, o firmware envia um pedido de leitura de quadlet ao iniciador em FFFF F000 040C, depois (B2134-B2149) em FFFF F000 0410, e guarda as duas respostas como o EUI-64 do iniciador (`[+0x92C]`, `[+0x928]`). Nome do estado "GET_EUI64".
3. **FATO** (B269C-B26E1): um erro de transmissão na máquina de estados de gerenciamento imprime "pfi%c MAN TX ERROR" e chama o método +0x08 do pfi, a mesma reinicialização completa mais bus reset de 4.2.
4. **FATO** (B21DC-B21F0, tabelas HEX B2568 / B2584): despacho por função: 0 LOGIN, 1 QUERY_LOGINS, 3 RECONNECT, 7 LOGOUT, 0xC ABORT TASK SET, 0xE LOGICAL UNIT RESET. Qualquer outro código imprime "pfi%c unsupported function %d" e define status 1.
5. **FATO** (B21F7-B226E): o LOGIN é aceito quando não existe login (`[+0x93A] == 0xFFFF`) ou quando o EUI-64 de quem pede é igual ao guardado. Qualquer outro solicitante recebe status 8 (tabela de strings: "RESOURCES UNAVAILABLE"). O ramo que definiria status 4 em B222E não pode ser alcançado com valores de EUI-64 diferentes.
6. **FATO** (B226E-B22AE): login aceito: uma escrita de bloco de 12 bytes no endereço da resposta de login com os quadlets 0x000C0000, 0x0000FFFF, 0xF0010040. Em termos de SBP-2: comprimento 12, login_ID 0, command_block_agent FFFF F001 0040 e (não enviado, o comprimento é 12) reconnect_hold 0.
7. **FATO** (B22B1-B230B, BC3AC-BC500): o contexto do pedido é copiado como o login ativo; reg. 4Ch = 0x00004010 (0x4010 quadlets = F001 0040, igual ao passo 6 e a DS p. 3-17); o reg. 50h recebe o node ID do iniciador com WrNdID; reg. 44h |= CAg0Vld; a interrupção AgntWr é habilitada.
8. **FATO** (B259C-B2616): bloco de status, 8 bytes, para a status FIFO: primeiro quadlet `((0x4100 | status) << 16) | ORB_offset_hi`, segundo quadlet ORB_offset_lo. O endereço da status FIFO de um login bem-sucedido é guardado em `[0x5F6BC]`/`[0x5F6C0]` e usado para todo status de comando posterior (B2B8C).
9. **FATO** (B231C-B23A9): o RECONNECT só tem sucesso se existe um login e o EUI-64 bate; caso contrário, status 4 ("ACCESS DENIED" na tabela de strings).
10. **FATO** (toda a faixa B1F8C-B2669 inspecionada): nenhuma dessas funções lê as variáveis do módulo de erros (`[0x22C00]`, o vetor de erros ativos 0x22D28...) nem qualquer flag de estado do scanner. O único estado consultado é o registro do login, o carimbo de tempo do bus reset e `[0x60900]`.

O que um login precisa, em ordem (**DEDUÇÃO** a partir de 2.3, 4.1, 4.3):

1. Chip energizado e inicializado, Bsy0 zerado, MAgtVld ligado (o firmware rodou BACDC até o fim).
2. A interrupção do chip chega à CPU no vetor instalado para o slot 1.
3. O último self-ID terminou com BRFErr_Code = 0.
4. O host responde a duas leituras de quadlet da sua própria Config ROM (EUI-64).
5. O host aceita uma escrita de bloco no seu buffer de resposta de login e uma na sua status FIFO.
6. Para reconexões posteriores: o ORB de RECONNECT chega dentro de 1 s após o bus reset.

### 4.4 ORBs de comando (HEX B2A8C, BB55C)

- **FATO** (BB56B-BB5C9): ao receber a mensagem de ORB de comando, o driver espera até o CRF status mostrar pelo menos 11 quadlets (até 11 consultas com um tick de intervalo); caso contrário imprime "dfi%c timed-out waiting for data, CRF status: %08Xh".
- **FATO** (BB5CB-BB7CD): 11 leituras do reg. 88h; as impressões de depuração nomeiam os campos: OrbHigh/OrbLow, NextOrbHigh/Low, DataDescriptorHigh/Low, ReturnPacketControlInfo, "scsi cdb:" (12 bytes).
- **FATO** (B2A9D-B2ACE): em caso de sucesso, `[pfi+0x86C]=0`, um watchdog é armado (HEX 5A48C) e o processador SCSI é iniciado (HEX 2AE68, que cria a tarefa psp em HEX 2B568).
- **FATO** (B2BDC-B2C16): um erro de transmissão aqui imprime "pfi%c SBP TX ERROR" e faz um agent reset ("dfi AGENT RESET", HEX BC35C).
- **FATO** (regscan sobre HEX BA98C-BD905: nenhum acesso a 0xF0xx): o driver 1394 nunca programa o controlador de DMA do 386EX. Os dados de imagem ("dfi%c SendImage", HEX BCB9C) são preparados só pelos regs. 90h/94h/98h/B0h-BCh do chip, pelos bits 6/7 de 0x17FE do CPLD e pelas portas da placa principal 0x240/0x260/0x2C0 (HEX 446A8). **DEDUÇÃO**: os dados volumosos vão do caminho de dados da placa principal direto para a interface de dados volumosos do chip, por handshake de hardware.

### 4.5 Despachante SCSI (HEX 2B568, tabela HEX C4BE8)

**FATO**: tabela de comandos (opcode, tratador HEX): 00 TEST UNIT READY 31D08; 03 REQUEST SENSE 2F468; 12 INQUIRY 2C408; 16 RESERVE 2F558; 17 RELEASE 2F3C8; 1B SCAN 2F608; 1C RECEIVE DIAGNOSTIC 2F2F8; 1D SEND DIAGNOSTIC 30C88; 24 SET WINDOW 30FC8; 25 GET WINDOW 2C138; 28 READ 2C898; 2A SEND 2F9D8; 31 OBJECT POSITION 2C518; 34 GET DATA BUFFER STATUS 2BF98; 3B WRITE BUFFER 31D28; 3C READ BUFFER 2DF28.

- **FATO** (2B725-2B753): um opcode fora da tabela gera o erro 0x96.
- **FATO** (2B5C3-2B5EF): bits 3-5 do byte 1 do CDB diferentes de zero geram o erro 0xA8. (2B63C-2B681): um LUN diferente de zero em qualquer comando, exceto INQUIRY e REQUEST SENSE, gera o erro 0xA9.
- **FATO** (2C408-2C4C3, 39FC8): o INQUIRY devolve tipo de dispositivo 6, versão 2, formato de resposta 2, comprimento adicional 0x1F, vendor e product da RAM (seção 3), e 0x7F no byte 0 para um LUN diferente de zero. O tratador não tem nenhum desvio por estado de erro.
- **FATO** (31D08-31D25): o TEST UNIT READY imprime seu nome, chama HEX 5440C (faz `[0x4E750]=1`, "forced GOOD") e retorna 0.

### 4.6 Como o estado de erro do scanner chega ao status SCSI (HEX 544AC, 5474C)

- **FATO** (2AFF8-2B01C; os chamadores da variante "pre-status" 2AE38 estão só no código USB, em AB541-AD99A): no caminho 1394/SCSI o status é calculado uma vez, no fim de cada comando, por `544AC(opcode, unit, 0)`.
- **FATO** (544AC, em ordem): (1) código da interface a partir da unidade (`[pfi+0x44]`); (2) código do psp `[0x35950]`; (3) se `[0x4E750]` estiver ligado: "mrs forced GOOD", retorna; (4) código do módulo de erros `[0x22C00]` (HEX 20D78); depois os códigos de mrs, pop, pio, psc, pad, pho. Cada código é passado a 5474C; o primeiro que se qualifica dá status 2 (CHECK CONDITION) com sense key/ASC/ASCQ = os três bytes do código.
- **FATO** (5474C, tabelas HEX CE900 e CEB50): um código se qualifica quando `class_mask(code) & opcode_bit(opcode)` é diferente de zero. Bits de opcode: REQUEST SENSE 0x1, INQUIRY 0x2, GET DATA BUFFER STATUS 0x4, OBJECT POSITION 0x8, READ 0x10, READ BUFFER 0x20, RECEIVE DIAGNOSTIC 0x40, RELEASE 0x80, RESERVE 0x100, SCAN 0x200, SEND 0x400, SET WINDOW 0x800, SEND DIAGNOSTIC 0x1000, TEST UNIT READY 0x2000, WRITE BUFFER 0x4000, GET WINDOW 0x8000.
- **FATO** (tabela HEX CE900, 74 entradas): todo código de sense com chave 4 (04/91/xx, 04/A0/1x, 04/B0/xx) tem máscara de classe 0xFFFFFFFC, exceto 04/0C/00 (0x1000). Só 05/24/00 e 0B/4A/00 têm 0xFFFFFFFF. 02/29/00 tem 0xFFFFDFFC.
- **FATO** (`erros.md` seção 1 e tabela): os erros de hardware têm valores de sense 0x4B0xx, 0x4A0xx, 0x491xx; o erro 60-85 tem 0x4B00B.

Comportamento resultante enquanto um erro de hardware está ativo (**DEDUÇÃO** a partir dos fatos acima, válida se o código de sense do erro ativo for um dos códigos de chave 4 com máscara 0xFFFFFFFC):

| Pedido | Resposta | Base |
|---|---|---|
| LOGIN, RECONNECT, QUERY_LOGINS | inalterada | 4.3 item 10 |
| INQUIRY | GOOD, dados normais | o bit de opcode 0x2 não está em 0xFFFFFFFC |
| REQUEST SENSE | GOOD, devolve o sense guardado (chave 4) | o bit de opcode 0x1 não está na máscara; tratador 2F468 |
| TEST UNIT READY | GOOD | "forced GOOD" vem antes da verificação do módulo de erros |
| READ BUFFER, WRITE BUFFER, SEND DIAGNOSTIC, SET/GET WINDOW, SCAN, READ, SEND, RESERVE, RELEASE, OBJECT POSITION, GET DATA BUFFER STATUS | CHECK CONDITION, chave 4 | bits de opcode dentro da máscara |

- **FATO** (entrada de tabela 02/29/00, máscara 0xFFFFDFFC): a condição "power on / reset" também poupa TEST UNIT READY, INQUIRY e REQUEST SENSE.
- **NÃO VERIFICADO**: qual código de sense o erro específico de câmera/calibração desta unidade trava, e se ele fica no slot do módulo de erros ou no slot de outro módulo.

### 4.7 O que isso significa para o "Code 10" (só hipóteses)

Nada do que segue está estabelecido. Cada item é uma hipótese com sua base no firmware.

- **H1 - a interrupção nunca chega à CPU.** Base: a enumeração é autônoma no chip (seção 3); o login não é (4.1, 4.3). Previsão: Config ROM legível, login esgota o tempo em todo host, o console do scanner nunca imprime "pfi1 bus reset". Duas placas de interface falhando da mesma forma apontariam para o lado da placa principal de J21 ou para o pino da CPU. **NÃO VERIFICADO**.
- **H2 - flag de erro de self-ID.** Base: `[0x60900]` descarta ORBs de gerenciamento (4.1). Previsão: o console imprime "error code" diferente de zero; os hosts veem timeouts de login. **NÃO VERIFICADO**.
- **H3 - bus reset próprio a cada 20 s / reconexão em 1 s.** Base: 4.2. Previsão: num host sem driver enviando comandos, um bus reset a cada 20 s, aproximadamente; um driver de Windows que faz login mas demora a enviar o primeiro comando, ou demora a reconectar, perde o login. Se o Windows transforma isso em Code 10 é **NÃO VERIFICADO**.
- **H4 - comando de partida do driver rejeitado por causa do erro de hardware travado.** Base: 4.6: login, INQUIRY e TEST UNIT READY têm sucesso, mas READ BUFFER / WRITE BUFFER / SEND DIAGNOSTIC devolvem CHECK CONDITION chave 4. Se a sequência de partida do driver da Contex usa um desses e trata a falha como fatal, o dispositivo mostraria Code 10 enquanto o scanner estiver em erro. O que o port driver SBP-2 do Windows e o driver da Contex enviam de fato na partida é **NÃO VERIFICADO** (nenhum driver foi analisado aqui).
- **H5 - CRC do bus info errado.** Base: 3.1. Presente em toda unidade que roda este firmware, se a dedução estiver certa; então, sozinho, não explica uma falha específica de uma unidade. **NÃO VERIFICADO**.
- **Não sustentado pelo código:** um estado de erro do scanner fazendo o firmware recusar ou ignorar o LOGIN (4.3 item 10), ou mudando os dados do INQUIRY (4.5).

---

## 5. Linhas de J21 das quais isso depende

- **FATO** (`portas.md` linha 27): E/S 0x1000-0x17FF é o chip-select CS0, 16 bits, 6 wait states. **DEDUÇÃO**: CS0# (pino "P2.0/CS0#" do 386EX, `agents/placa/386ex.md`), RD#/WR#, D0-D15 e as linhas de endereço baixas precisam atravessar J21 até a IMDB; a divisão entre o chip (0x1000-0x11FF) e os registradores do CPLD (0x17FC-0x17FF) é decodificada na IMDB.
- **FATO** (HEX CEF58, B586C, 54CDF): a unidade 1394 da IMDB é o slot 1, número de IRQ 8, vetor 0x70. (`portas.md` linha 41): o vetor base do 8259 escravo é 0x70, INTCFG = 0x0F, P3CFG |= 0x3C.
- **DEDUÇÃO** (estrutura de interrupções do Intel386 EX, lembrada do manual da Intel, não de uma página das notas locais): o vetor 0x70 é o IR0 do escravo, que o bit 0 de INTCFG liga ao pino externo INT4 ("INT4/TMRCLK0" em `386ex.md`). **NÃO VERIFICADO** contra a página do manual e contra a placa.
- **FATO** (HEX B595C, B59AC): os dois tratadores zeram o bit 6 da porta 0xF872 (P3LTC) antes de enviar a mensagem e mandar o EOI. **NÃO VERIFICADO**: o que P3.6 aciona.
- **FATO** (HEX B54E8, 549FC): quando a tarefa de serviço acorda com um valor de mensagem diferente de zero, ela mascara o IR4 do escravo em 0xF0A1, escreve 0xF00D e lê 0xF008 (registradores de DMA do 386EX), depois zera o bit 6 de 0x17FE. Fora isso, o driver 1394 não usa o DMA da CPU (4.4).
- **FATO** (texto da Fig. 3-13 de `man.txt`, linhas 2545-2556): o diagrama de blocos da IMD rotula "DMA1" entre a SUC e o controlador IEEE 1394, com um oscilador de 49,152 MHz. **DEDUÇÃO**: "DMA1" é o par de requisição/reconhecimento de dados volumosos entre o caminho de dados da placa principal e a interface de dados volumosos do chip. **NÃO VERIFICADO**: se ele também está ligado aos pinos DRQ1/DACK1# do 386EX.
- **FATO** (0x17FE bit 5, seção 1.3): o strobe de reset do chip é um bit de registrador do CPLD, então não precisa de uma linha dedicada em J21 além do barramento.
- **Não determinável aqui:** números de pino de J21, as equações do CPLD, o controle de direção de IC7/IC8. As quatro fotos enviadas que foram abertas (02605ca3, 1c0c6a94, 62291901, 2ac6c574) mostram a placa principal SUCF01 (J21 e o dispositivo etiquetado "SUC.006-1" ao lado) e uma fonte, não a IMDB; os demais envios não foram abertos.

---

## 6. Observações de bancada que confirmam ou derrubam cada hipótese

### 6.1 Console de serviço do scanner (SIO1, 115200, segundo `console.md`)

| Procurar | Significado |
|---|---|
| "sci initializing...", "IMDB board with IEEE1394 present", "1394 chip TSB43AA82 (xh) found", sem "ERROR 60-85" | a seção 2 passou: o barramento até o chip está bom |
| "IM board NOT present" ou "IM board NOT known (%04Xh)" | o teste de REG00 ou a leitura do ID falhou: barramento de J21 / CPLD |
| Depois de ligar o cabo: "pfi1 bus reset", "pfi1 re-initializing", "pfi1 bus ID .. node ID .. of N nodes, error code 0h" | o caminho da interrupção funciona; derruba H1. Error code diferente de zero sustenta H2 |
| Nenhum "pfi1 bus reset" enquanto o PC lista o dispositivo | sustenta H1 |
| "pfi1 SBP LOGIN" seguido de " - node ID: .., EUI64: .." | login aceito pelo firmware |
| "pfi1 MAN TX ERROR", "ifi MTERR", "ifi ATERR" | o host não respondeu às leituras do EUI-64 ou às escritas de resposta/status |
| "pfi1 auto bus reset" a cada ~20 s | sustenta H3: nenhum ORB de comando chega |
| "psp1 INQUIRY: n", "psp1 TEST UNIT READY", depois "mrs CHK_CONDITION err: %08X" em outro comando | sustenta H4; o valor hexadecimal é o código de sense |
| "pfi1 reconnect time-out" | reconexão do host depois de 1 s |

Algumas dessas linhas só são impressas com nível de depuração >= 1 ou 2 (`[[0x102B4]+0x24]`); o comando de console que ajusta o nível está em `console.md` (**NÃO VERIFICADO** aqui qual é).

### 6.2 Linux (firewire-core, firewire-sbp2)

- `dmesg` depois de ligar: uma linha "created device fwN: GUID 0008c3..." confirma a ROM e dá o EUI-64 (espere vendor 0008C3). Sem essa linha: problema de PHY/cabo, fora desta análise.
- `xxd /sys/bus/firewire/devices/fwN/config_rom` (ou `hexdump`): comparar com a tabela da seção 3; recalcular o CRC do bus info sobre 32 quadlets. Uma divergência com os CRCs de diretório corretos confirma 3.1.
- "firewire_sbp2: fwN.0: logged in to LUN 0000" derruba H1 e H2 para aquele boot. "failed to login to LUN 0000" ou um timeout de login com a ROM legível sustenta H1/H2.
- Com `firewire-sbp2` descarregado ou na blacklist: linhas periódicas de bus reset / "rediscovered device" a cada 20 s, aproximadamente, confirmam 4.2 (H3). Sem resets periódicos, essa dedução cai.
- Depois do login: `sg_inq`, `sg_turs`, `sg_requests` no nó SCSI genérico. Esperado com o scanner em erro: INQUIRY bom (tipo 6), TEST UNIT READY bom, REQUEST SENSE devolvendo chave 4. Depois, um READ BUFFER via `sg_raw`: CHECK CONDITION com chave 4 sustenta H4; GOOD a derruba para aquele erro.
- Linhas "reconnect failed" / "error status" depois de um bus reset têm relação com a janela de 1 s.

### 6.3 macOS

- `ioreg -p IOFireWire -l -w0`: um IOFireWireDevice com "Vendor_ID" 0x8c3 e um GUID, um IOFireWireUnit com "Unit_Spec_ID" 0x609e e "Unit_SW_Version" 0x10483, e um objeto LUN SBP-2 com "Command_Set" 0x104d8, "Device_Type" 6 e offset do management agent 0x4000 confirmam a seção 3.
- **NÃO VERIFICADO**: se o macOS faz login numa unidade de tipo 6 sem driver do fabricante. Se não fizer, os bus resets de 20 s de 4.2 devem aparecer como o nó do dispositivo sendo reconstruído periodicamente; se o nó ficar estável por minutos sem login, a dedução de 4.2 está errada.

### 6.4 Windows

- Gerenciador de Dispositivos, aba Detalhes: qual nó tem o Code 10 (o filho SBP-2 ou um driver de função acima dele) e seus hardware IDs. Code 10 no próprio filho SBP-2 aponta para o login (H1-H3); Code 10 só no driver acima dele aponta para os comandos (H4). Correspondência **NÃO VERIFICADA**, a ser lida junto com 6.1.
- Repetir com o scanner livre do erro de câmera/calibração, se isso puder ser arranjado: uma mudança no resultado sustenta H4; nenhuma mudança aponta de volta para H1-H3.

---

## 7. Itens em aberto

- O datasheet usado é o SGLS221 (TSB43AA82A-EP), não o manual da peça simples.
- A semântica dos bits 5-7 de 0x17FE, P3.6 e o roteamento de INT4 são deduções sem evidência de esquema ou de continuidade.
- O código de boot não está nesta imagem; se ele também programa o chip (e lê o "saved id") é desconhecido.
- O port driver SBP-2 do Windows e o driver da Contex não foram analisados; toda afirmação sobre o Code 10 é hipótese.
- Os tratadores do psp além de INQUIRY, TEST UNIT READY e REQUEST SENSE não foram lidos em detalhe.
- O watchdog armado em HEX 5A48C quando um comando começa não foi rastreado.
