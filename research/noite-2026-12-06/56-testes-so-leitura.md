# 56 - Mapa dos testes e comandos só de leitura (console J12, firmware 6G_1094)

Trabalho de 6/dez/2026. Só leitura do firmware local (`/home/claude/fw/out/6G_1094.bin`, não publicar). Nada foi escrito no repositório.
Endereços "HEX" = offset no arquivo + 0x20000 (mesma convenção de `research/j12-console/`). Textos de RAM tirados dos registros de dados inicializados do próprio arquivo (formato `04 end. tam. 00 06 end. tam. dados`).

## Resumo

1. **Nenhum dos 35 testes do menu oculto ("Run test:") é só de leitura.** Todos escrevem em hardware, mexem em motor, reiniciam chips ou gravam. O bloqueio total de linhas que começam com dígito, `+`, `/`, `*`, `-` no `j12_console.py` deve continuar.
2. Três testes que pareciam "só consulta" foram lidos agora e **não são**: 26 (PIC) reseta e reprograma o PIC; 27 (I2C) pode rodar "para sempre" e manda desligar o scanner; 30 (SCSI CHIP) derruba e reinicia o chip FireWire. O 24 grava o comprimento ATAC na imagem da SafeRam.
3. A lista branca atual (`tools/console/comandos_seguros.txt`, 25 comandos) **confere** com a releitura. Uma ressalva pequena: `show keys` zera o registro de teclas apertadas.
4. Candidatos novos: `show readjust` (só lê e imprime, bom para câmeras) e `pcd status` (lê contadores). `show lm` fica para uma segunda rodada (faz consulta pela serial da placa LM).
5. As quatro linhas de identificação pedidas pelo tema 57 ("Hardware: SU..", "Switches: KBD..", "Smart card scanner type:", linha da placa IM) **só saem na partida**. Não há comando que as reimprima. Para lê-las: escutar a partida (fase A) ou usar `show trace`.

---

## Achados

### A. Menu oculto de testes (tabela HEX 0xCE314, 35 entradas de 40 bytes)

Todos rodam pelo laço HEX 0x4F8FC ("\n%d" a cada volta; `+` repete; tecla para). FATO: tabela lida, nomes e endereços abaixo.

| Nº | Nome | Tratador HEX | O que imprime (início) | Classe | Base |
|---|---|---|---|---|---|
| 1-3, 6, 8, 9 | SU REGISTER(s) | 0x4F8DC-0x4FA0C | (padrões em registradores) | MEXE | relatório j12 02, seção 1.9 |
| 4, 5, 7 | Motor UP/DOWN/STOP | 0x4FC3C/5C/7C | "(htsMotorUpTest)" | MEXE (motor) | idem |
| 10, 11, 13, 19, 20 | load FPGAs, FPGA registers | 0x4FAEC-0x4FB7C | | MEXE | idem |
| 21, 22, 31-37 | testes de RAM | 0x4FB9C.., 0x4FD1C-0x4FDDC | | MEXE (sobrescreve tabelas) | idem |
| 23 | FRAM | 0x4FBDC | "hts FeroRam test" | **GRAVA** EEPROM | idem |
| 24 | CALIBRATE ATAC GUIDE | 0x4FCBC → 0x607EC | "\nhts Calibrate ATAC... ", "dst ATAC length updated (%d uInch)", "Current UpArray:" | **GRAVA**: escreve 0x4BAA4/0x4BAA8, dentro da imagem da SafeRam em RAM (salva no próximo reboot); também chama "hpc PICReset" | **FATO novo** (0x43D78) |
| 25 | GUIDE MAX CURRENT TEST | 0x4FC9C → 0x6033C | "hts Motor max current test...", "Peak Current level Up/Down", "HW safety circuit activated YOU NEED TO COLD BOOT TO PROCEED" | MEXE (motor do guia, reset do PIC, pode disparar a proteção) | **FATO novo** |
| 26 | PIC Verification | 0x4FBFC → 0x5FE8C → 0x71B5C | "hts PIC Verification test...", "Verify PIC Code : ", "hpc Wrong Device ID" | MEXE: põe o PIC em modo de programação (`out` em portas de E/S) | **FATO novo** |
| 27 | I2C Communication | 0x4FC1C → 0x5FF7C → 0x523AC | "Test I2C communication %d times", "di2c Guide Data = 0x%02X", "TO TERMINATE THIS TEST POWER OFF SCANNER" | MEXE: manda comandos ao guia; um ramo só sai desligando | **FATO novo** |
| 28 | IMA REGISTERS | 0x4FE3C → 0x5503C(1) | "Write to REG00 (1): %x", depois "IMDB board with IEEE1394 present" | MEXE: escreve padrões no REG00 da placa IM (portas 0x17FE/0x17FF) | **FATO novo** |
| 29 | CAMERA BOARDs | 0x4FCDC → lista em RAM 0x12BAC | | MEXE | relatório j12 02 |
| 30 | SCSI CHIP | 0x4FCFC → 0x54F4C → método +4 do objeto IM (HEX 0xB1C7C) | "pfi%c re-initializing", " psp%c killed", "psp%c re-initializing" | MEXE: mata a tarefa psp e reinicia o chip FireWire (como `test im`) | **FATO novo** (vtable HEX 0xD42D4) |
| 38, 39 | POSITION COUNTER, DATA PATH | 0x4FDFC, 0x4FE1C | | MEXE | relatório j12 02 |
| 40 | LMx communication | 0x4FE5C → 0x5FB0C | "hts NO LMx comunication", " OK (status=%04Xh / ...)" | MEXE: além da consulta, mexe nos bits da porta 0x250 (`and ~0x10`, `or 8`) | **FATO novo** |
| 99 | all | 0x4FE7C | roda tudo, inclusive o 23 | **GRAVA** | DEDUÇÃO (j12 02) |

**DEDUÇÃO:** o que os testes 28, 30 e 40 mostrariam já sai por caminho sem escrita: a linha da placa IM aparece na partida (0x5503C com argumento 0 só usa o valor guardado em `[0x4E764]`, sem escrever na placa); o estado do FireWire sai em `show scsi status`; a placa LM em `show lm` (ver C).

### B. Lista branca atual: o que cada comando imprime (conferido agora)

| Comando | Primeira(s) linha(s) impressa(s) | Observação |
|---|---|---|
| `hello` | "Hello! My vocabulary is:" + nomes dos comandos | já conferido no j12 02 |
| `who are you` | "- %s, generation %d, SU%c%s-%Xh", "Serial number: %.12s", "Firmware %.4s, programmed ...", "Boot code ...", "Executable ...", "FPGA code ..." | **apagar o número de série antes de publicar** |
| `show sn` | "%.12s" (só o número de série) | idem |
| `show errors` | "ERROR %d: <texto>" para cada erro ativo, ou "No errors detected" | |
| `show error list` | "ERROR %d: <texto>" × 246 | longo |
| `show status` | "Scanner mode: %02Xh (%s)", "Original status: ...", "Original position: %d inch/1200", "Adjust status/errors", "Stitch errors" ... | usa semáforo do SO (normal) |
| `show stacks` | "mml stack: size=%d, used=%d", idem ini, pbl, pio, pop, psp... | |
| `show saferam` | "dst SoftPower system :", "Week timer current value ...", "Global PowerUp enabled/disabled" ... | |
| `show adjust` | "Suspend adjust flags:" + " none" ou nomes | |
| `show trace levels` | "Trace level %s:  %d" | |
| `show trace` | reenvia o anel de saída desde a partida | é o jeito de reler as linhas da partida |
| `show pmb` | "Parameter block values (default):", "CRC32: ...", "Write counter: ...", "Restore counter: ...", "Format", "Size [bytes]" | o contador de gravações ajuda a ver desgaste da flash |
| `show csc` | lista de " %d" | |
| `show lpdisp` | "LP displacement values:", "Camera %c (%s): %d" | |
| `show stitchwires` | "mmlStitchwire values:", "wStartPos (RGB) - Camera %c : %d" ... | |
| `show gm` | "GrayPoint %d:", "Color %d:", "Camera %d: Left= %d, Right= %d" | |
| `show lostpixels` | "Number of modes = %d", "mml Lostpixels in scanmode %d : ..." | |
| `show max move speed` | "Max. move speed (flash) = %d (%d) inch/1200/sec" | |
| `show setresolution`, `show scsi ids` | valores curtos | sem texto fixo próprio achado |
| `show scsi status` | "Scanner not reserved" / "Scanner reserved: %03Xh", "psp idle" / "psp owned by SCSI%c", "1394 unit %c (%s,%s)", "Bus ID %Xh, node ID %Xh of %d nodes", ", EUI64: 0008C3...", "Login node ID: %02Xh, EUI64: ...", "%d quads in CRF", "%d CRF wait loops" | o mais útil para o Código 10 |
| `show keys` | "Real keys = %Xh" | **ressalva nova:** 0x29D98 lê e **zera** `[0x3476C]` (consome um toque de tecla pendente). FATO. DEDUÇÃO: inofensivo, mas não rodar enquanto alguém aperta o painel |
| `lines` | "Lines in scan %d" | |

### C. Comandos `show` fora da lista, relidos agora

| Comando | O que faz | Veredito |
|---|---|---|
| `show readjust` (0x4B32C) | Só lê `[0x5DCCC]` e chama 0xA699C, que imprime "dcd Readjust values for Wolfson gains/offsets/External DACs (cam %c)". 0xA699C não tem escrita em memória global nem E/S (183 instruções). | **Candidato à lista branca.** FATO (sem escrita vista); NÃO VERIFICADO no aparelho. Útil para o erro de câmera |
| `pcd status` (0x4E2AC) | Lê as portas 0x2F0, 0x230, 0x220 (contadores de buffer) e imprime ~40 campos do motor de varredura ("Scan process mode", "dwLinesInBuffer0" ...), depois "Buffer0=%d / Buffer1=%d". 0x7570C não escreve nada. | Candidato de segunda fila. DEDUÇÃO: ler contador não muda estado, mas leitura de porta pode ter efeito em alguns chips |
| `show lm` (0x4EBDC) | Faz a mesma consulta pela serial da placa LM que a partida faz (0x44588, chamada também em 0x42F8E) e imprime "LM board (%s): Type=%C Var=%C , Rev=%d , Status=%04Xh" | Segunda rodada. A consulta passa por chamada indireta não rastreada. NÃO VERIFICADO |
| `show hol` (0x4CCDC) | Neste firmware só imprime "NO HOLLERITH from this scanner" | Inofensivo e inútil. Não precisa entrar |
| `show paper jam timeout` / `show jam` | Leem as portas 0x250 / 0x8080 | Pouco valor; continuam fora |
| `show dist`, `show db`, `show dummy` | Movem motor ou escrevem portas | Proibidos (já estavam) |

### D. Linhas de identificação (pedido do tema 57)

| Linha | Onde é impressa | Esperado no 815mfp (tema 57) |
|---|---|---|
| "Hardware: SU%c%.4s" | só na partida (HEX 0x375EA, código de inicialização) | SUCF |
| "Switches: KBD: %02Xh, SCSI: %02Xh, VAR: %02Xh, REV: %02Xh" | só na partida (HEX 0x37880) | KBD 1Bh |
| "Smart card scanner type: %X" | só na partida (HEX 0x378B0) | 1840 |
| "IMDB board with IEEE1394 present" | na partida (HEX 0x378BF → 0x5503C com argumento 0) | IMDB |

- **FATO:** os textos estão no firmware e os empurrões (`push`) estão nesses endereços do código de inicialização. Nenhum comando do console chama esse trecho.
- **FATO:** `who are you` imprime "SU%c%s" na linha do modelo. Dá a letra da placa SU sem precisar da partida.
- **DEDUÇÃO:** para ver as quatro linhas basta a fase A (escutar a partida) ou `show trace` logo depois (o anel guarda até 64 KB desde o boot). Se a partida falhar e o laço de erro encher o anel, essas linhas podem ter saído do anel: por isso o log da fase A vale mais.

---

## O que isso muda para a CAMP

1. **Manter o bloqueio total do menu oculto** no `j12_console.py`. Nenhum teste numerado entra na lista branca. Isso agora tem base lida, não só cautela.
2. **Lista branca:** pode ficar como está. Quando o Rafael quiser mexer no repositório: (a) acrescentar `show readjust` com a nota "FATO: sem escrita (0xA699C)"; (b) anotar em `show keys` que ele zera o registro de teclas; (c) deixar `pcd status` e `show lm` comentados como "segunda rodada".
3. **Roteiro de bancada, fase B (ordem sugerida):** `who are you` → `show errors` → `show scsi status` (sem cabo, com cabo, depois do Código 10) → `show status` → `show saferam` → `show pmb` → `show trace` → `show readjust` (se aprovado).
4. **Em toda partida gravada, procurar as quatro linhas do item D.** Valor diferente de SUCF / 1Bh / 1840 / IMDB explica erro 83/88/147/149 (tema 57).
5. Antes de publicar qualquer log: apagar o número de série (`who are you`, `show sn`).

---

## Fontes

- Firmware local `/home/claude/fw/out/6G_1094.bin` (arquivo do fabricante, não publicar): tabela do menu oculto HEX 0xCE314; laço 0x4F8FC; tratadores citados nas tabelas; vtable do objeto IM HEX 0xD42D4; textos de RAM decodificados dos registros de dados.
- `/home/claude/repo/research/j12-console/02-comandos-e-protocolo.md` (seções 1.9 e 2): classificação anterior, que este mapa confirma e completa.
- `/home/claude/repo/tools/console/comandos_seguros.txt`: lista branca atual.
- `/home/claude/agents/noite/57-tabela-modelos.md`: valores esperados das linhas de identificação.
- `/home/claude/agents/noite/19-console-serial.md`: nenhuma fonte externa documenta o console.
