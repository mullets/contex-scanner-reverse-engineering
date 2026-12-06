# 14 — Firmware: o que faz a inicialização falhar, quando o FireWire fica pronto e o que o console mostra

Análise estática do firmware 6G_1094 (5→6/dez/2026). Nada foi gravado nem executado no scanner.
Endereços "HEX" = mapa de arquivo (offset no arquivo = HEX − 0x20000), como nos relatórios `analysis/links/`.
Base: `analysis/links/06-falha-de-inicializacao.md`, `03-firewire-imdb-sbp2.md`, `04-cameras-image-path.md`, `02-fpga-registers-peripherals.md`, `05-boot-flash-reset-serial.md`, `analysis/pt-BR-raw/erros.md` e `modulos.md`, mais desmontagem nova feita nesta noite.

## Resumo

- O laço "ini system failed to initialize" dispara com **qualquer erro "travado"** (flag 1 na tabela de erros) levantado entre o início da tarefa `err` e o teste em HEX 0x430BF. Câmera (placa CB não responde), placa LM, FPGAs, smart card, chave de ID e chip 1394 entram nessa lista. Sensores de papel e da guia **não** entram. Calibração **não** roda antes do teste.
- O FireWire fica pronto **antes** do teste: a Config ROM é gravada logo depois de `sci initializing` (HEX 0x43045). O laço não para o FireWire nem o console: só a tarefa `ini` fica presa, dormindo 250 ms por volta.
- Resultado: com erro no boot, o scanner aparece no barramento, aceita LOGIN e responde INQUIRY, TEST UNIT READY e REQUEST SENSE. Os outros comandos voltam com CHECK CONDITION (erro de hardware). Se isso vira Código 10 no Windows **não está verificado**.
- O console imprime marcadores claros para cada caso (tabela na seção 3). Correção ao relatório 06: `selftest` **grava a EEPROM** (FATO), e `selftest noerr` **não apaga** o erro.

---

## Achados

### 1. Quando a inicialização entra no laço de falha

**1.1 A regra**

- **FATO** (HEX 0x430BF–0x430D3): a tarefa `ini` chama 0x20F68. Essa rotina varre o vetor de erros ativos (RAM 0x22D28–0x23100, 246 posições) e devolve 1 se alguma posição vale 1. Se valer 1 e o modo de teste `[0x4BAAC]` for menor que 2, o código vai para o laço.
- **FATO** (setError HEX 0x21508, `erros.md` seção 1): só marca o vetor quem tem flag = 1 na tabela de erros (HEX 0xC32F4). Erros com flag 0 (ex.: "ERROR 10-159: Paper jammed", "Reject bin full or not open", erros de comando SCSI) **não** disparam o laço.
- **FATO** (HEX 0x20A6E–0x20A76, dentro de `err initializing`, chamada em 0x4297D): o vetor é zerado a cada boot. Erros de boots anteriores não contam.
- **FATO** (setError posta a mensagem 8 ao supervisor `pss`; tabela de estados em HEX 0xC4E68, decodificada nesta noite): o primeiro erro travado leva o `pss` de INITIALIZING para NOT_READY. O console imprime "pss FATAL_ERROR: INITIALIZING->NOT_READY" (string em RAM 0xCD34, impressa em HEX 0x34613).

**1.2 Ordem do boot e erros possíveis em cada etapa** (endereços da tarefa `ini`)

| Etapa (HEX) | O que roda | Erros travados possíveis (índice: texto) | Rótulo |
|---|---|---|---|
| 0x37528 (`mml initializing`) | chave de ID, smart card, casamento com a tabela de modelos | 147 "Invalid Scanner ID Switch setting" (0x377E2, 0x37A4B); 148 "Invalid or no smart card detected" se a leitura do cartão der −1 (0x378A8); 149 cartão errado (0x379FE); 83 "IMx, wrong board version installed" (0x37A3B); 88 "SU board type is wrong" (0x37A7A) | FATO |
| 0x384C8 | um tipo de divergência de modelo imprime "HARDWARE NOT SUPPORTED BY THIS FIRMWARE" e reinicia em **modo download** (0x42478 com 3) | não é laço: o scanner vai para Boot Mode | FATO |
| 0x42EAF (opcional) | "Testing hardware...": testes de RAM de SU e das câmeras (AMP RAM, LINE RAM) | 17–21, 51–70, 39–50 | FATO |
| 0x42F26 / 0x44FA8 | status dos FPGAs, registradores FPGA1/FPGA3, eco das placas de câmera; se falhar, recarrega os FPGAs e repete **com erros ligados** (0x60A5C → 0x60A6C(1)) | 35–38 "CBx, Camera A..D not found" (0x60D58–0x60DB7); 84 "Camera cables misplaced" (0x60D10); 147 (0x60D47); 76/78/80 "FPGA ... done error" | FATO |
| 0x42F74–0x43033 | placa LM | 220 "LMx, board error" ("LM board communication failed" ou "LM board type or revision not valid"); 204 "(initLmBoard)" se o objeto não for criado (0x444A7) | FATO |
| 0x43040 | `hpc initializing PIC..` (placa MDA/ATAC) | 86 "MDAx, Unable to communicate with board" (0x717C9, 0x718B8) | FATO; DEDUÇÃO: só em modelos com essa placa ("No Support!" nos outros) |
| 0x43045 (`sci initializing`) | placa de interface IMDB e chip 1394 | 85 "IMx, 1394 chip error" (autoteste, 0xB7432–0xB74D7); 204 " (IM%c)" (0x54EF1) | FATO |
| 0x4304A–0x4308E | criação das tarefas psn, pkb, ppw, pop, pad, pio e buffers | erros de "task creation failed" / "out of memory" | FATO |
| 0x430B7 | posta CYCLIC_UPD ao `pss` | o `pss` (prioridade 20, mais alta que a `ini`, 55) pode ler o status da LM nessa hora (0x344DB → 0x42918 → 0x44648 → método +4 do objeto LM = 0x5D6CC / 0x5D95C): 218 "Fan error", 219 "Lamp cartridge detached" | FATO a cadeia de chamadas; DEDUÇÃO que isso acontece antes do teste (depende de a leitura serial não bloquear) |

**1.3 Quando roda o teste completo "Testing hardware..."**

- **FATO** (HEX 0x42E84–0x42EAD e 0x3DCD8): roda se o bit 7 do byte da chave SCSI `[0x49394]` for 0, ou se o modo de teste for > 0, ou se o modo do scanner for 5 (CONTINUOS_SELF_TEST). Num boot a frio também roda se o parâmetro "HW test enable" (`set hw test`, 0x3DAB8) estiver ligado.
- **DEDUÇÃO** (manual de serviço 3.11.4, `agents/placa/man.txt` linhas 2935–2955; padrão 0xD2 em 0x377AF): o bit 7 é a chave SW8 da placa leitora de smart card ("Factory testing / Self-test"). Com SW8 em OFF, o boot normal pula o teste completo.
- **FATO**: mesmo sem o teste completo, o eco das placas de câmera roda em todo boot. Se uma placa de câmera não responder, os FPGAs são recarregados e o teste repete com erros ligados (0x42F5E–0x42F6C; confirma `04-cameras-image-path.md` 1.2).

**1.4 Resposta direta à pergunta (1)**

| Componente | Pode disparar o laço? | Base |
|---|---|---|
| Câmera (placas CBE/CBF) | **Sim.** Placa que não responde ao eco = erro 35–38; cabos trocados = 84. Erros de RAM da câmera só com o teste completo. | FATO (0x60A6C, 0x44FA8) |
| Sensor da guia / sensores de papel | **Não.** Nenhuma chamada a setError nas faixas da guia automática (`di2c`, HEX 0x52000–0x52CF0) nem dos sensores (`sns`, 0x53000–0x54000). Papel preso e cesto de rejeição têm flag 0. "pio paper not detected" só roda depois do teste (0x43193). | FATO (varredura das faixas) |
| Calibração | **Não no boot.** O ajuste inicial (`pad init adjust`, 0x5AA2C) roda só depois do teste. Os erros de calibração (134–139, 170–189) vêm da tarefa `pad` e do comando SCSI SEND. | FATO a ordem; DEDUÇÃO que nenhum erro de calibração aparece antes do teste |
| Placa de interface IMDB / chip 1394 | **Sim, em dois casos:** autoteste do chip falha (erro 85) ou o objeto não é criado (204). Se o ID da placa não for lido, ela vira "IM board NOT present" e **nenhum** FireWire é criado. | FATO (0x54BBC, 0xB729C, 0x550A5) |
| Smart card / chave de ID | **Sim** (147, 148, 149). | FATO |
| Placa LM, ventilador, lâmpada | **Sim** (220; 218/219 provável). | FATO / DEDUÇÃO |

### 2. Quando o FireWire fica pronto, e o estado "visível mas sem responder"

**2.1 Linha do tempo**

1. **FATO** (0x43045 → 0x54BBC): `sci initializing` testa o CPLD da IMDB, lê o ID 0x402 ("IMDB board with IEEE1394 present"), cria o objeto `pfi`, instala a interrupção (IRQ8, vetor 0x70), roda o autoteste do chip e cria a tarefa `pfi` (0xB1C24). Detalhes em `03-firewire-imdb-sbp2.md` 2.1–2.3.
2. **FATO** (tabela de prioridades HEX 0xCC558; `modulos.md` seção 1): a tarefa `pfi` recebe prioridade 30 ou 31 (bytes 0xCC567/0xCC568); a `ini` tem 55. **DEDUÇÃO** (kernel tipo uC/OS, número menor = mais prioritário): a `pfi` roda logo ao ser criada, antes de a `ini` seguir.
3. **FATO** (0xB3199 → 0xBACDC → 0xBA98C → 0xB75CC): na primeira execução a `pfi` grava a Config ROM, liga ROMValid e MAgtVld e desmascara a interrupção. A partir daí o chip responde sozinho às leituras da Config ROM.
4. **FATO**: o teste de erro (0x430BF) vem **depois** disso. Os testes de câmera, LM e FPGA vêm **antes** do FireWire (0x42F26–0x4303B), mas não impedem que ele suba: a `ini` segue em frente com erro ativo.

**2.2 O que o laço de falha desliga e o que não desliga**

- **FATO** (0x43103–0x4317D): o laço mascara só o IR0 do PIC mestre (Timer 0), zera o bit 9 e liga o bit 8 da porta 0x260 e depois troca o bit 10 a cada `(1000000/5000)/4` = 50 ticks, chamando a espera do sistema (0x2A358).
- **FATO** (`01-cpu-pins-chip-selects.md`, tabela de timers): o tick do kernel é o Timer 2 (vetor 0x73, PIC escravo). A IMDB usa IRQ8 (IR0 do escravo). Nenhum dos dois é mascarado.
- **DEDUÇÃO** (pela conta de ticks do relatório 03, 4.2: 200 ticks = 1 s): o bit 10 alterna a cada 250 ms. O que esse bit liga **não está verificado** (os bits 8–10 também são usados na sequência de desligamento do `pss`, 0x33F03–0x33F4D).
- **DEDUÇÃO forte**: o laço **não é um travamento da CPU**. A `ini` dorme entre as trocas, então o FireWire (`pfi`, `ServiceIsr`), o console (`err`, prioridade 56) e os LEDs do painel (`pbl`) continuam funcionando. Dá para digitar comandos de leitura no console nesse estado.

**2.3 Como o scanner responde nesse estado**

- **FATO** (`03-firewire-imdb-sbp2.md` 4.3 item 10 e 4.5–4.6): o LOGIN não olha o estado de erro. INQUIRY e REQUEST SENSE nunca viram CHECK CONDITION por erro de hardware. TEST UNIT READY sai sempre GOOD ("mrs forced GOOD"). Os outros comandos (RESERVE, SET WINDOW, READ, SEND DIAGNOSTIC, READ/WRITE BUFFER etc.) voltam CHECK CONDITION com chave 4 enquanto houver erro de hardware ativo.
- **FATO** (máquina de estados do `pss`): com erro, o modo fica NOT_READY e nunca recebe CONTINUE (mensagem 9, só enviada no fim normal, 0x431A1).
- **DEDUÇÃO**: o scanner fica **visível** (nome lido da Config ROM) e **meio responsivo**. Um driver que só faz LOGIN + INQUIRY passa. Um driver que, ao iniciar, manda RESERVE, SEND DIAGNOSTIC ou leitura de buffer recebe erro. **NÃO VERIFICADO**: o que o driver do Windows manda ao iniciar e se esse erro vira Código 10.
- **FATO** (`03-firewire-imdb-sbp2.md` 4.2): se nenhum ORB de comando chegar em ~20 s após um bus reset, o próprio scanner reinicia o chip e força novo bus reset, em laço ("pfi%c auto bus reset").

**2.4 Outras falhas que também deixam "visível mas sem responder"** (independentes do laço)

- **FATO** (`03` 4.1): se o self-ID termina com código de erro (BRFErr ≠ 0), o firmware descarta os ORBs de gerenciamento: sem resposta de LOGIN. O console mostra isso no campo "error code" da linha "pfi%c bus ID ..., node ID ... of %d nodes, error code %Xh".
- **DEDUÇÃO** (`03` resumo): linha de interrupção da IMDB morta também dá "enumera mas não loga".
- **Falhas que deixam o scanner invisível** (FATO): ID da IMDB não lido ("IM board NOT present", nenhum `pfi`); reinício em modo download (0x384C8); travamento antes da tarefa `err` (console mudo, `05` seção 2). Como o nome aparece no Gerenciador de Dispositivos, nenhuma dessas aconteceu nos boots observados.

### 3. Mensagens do console no J12 em cada caso

Formato: o texto vem das strings do firmware (endereço da string em RAM entre parênteses quando útil). `%c`/`%d` são preenchidos em tempo de execução. Não publicar a linha "Serial number".

**3.1 Linhas comuns a todo boot (em ordem)**

"Starting exe..." → "OS started" → "pss setting suspend power down flag: ..." → "err initializing..." → "pbl initializing..." → "ini Reading SafeRam." e linhas "ini (lower)/(upper) SafeRam ..." → "mml initializing..." → "Firmware ..., programmed ..." → "Hardware: SU..." → "Using stored/default SCSI switch setting (..h)" → "Switches: KBD: ..h, SCSI: ..h, VAR: ..h, REV: ..h" → "Smart card scanner type: X" → linha da placa IM (aparece **duas vezes**: em `mml` e em `sci`) → "pss initializing..." → "FLASH manufacturer ..." → [opcional "Testing hardware..."] → "FPGA1 registers...", "FPGA3 registers...", "FPGA CB registers... CBs found: ..." → "LMG board init.... OK" e "LM board: Variant=..., Revision=..., Status=...h" → "err SIO0 initializing..." → "sci initializing..." → "IMDB board with IEEE1394 present" → "1394 chip TSB43AA82 (xh) found" → "psn/pkb/ppw/pop/pad/pio initializing... done" → "pss clearing suspend power down flag: ...".

**3.2 Tabela por caso**

| Caso | O que procurar no log | Base |
|---|---|---|
| Boot normal | **sem** "ini system failed to initialize"; depois "pad init adjust (current profile)..." (ou "(no profile)..."), "pss CONTINUE: INITIALIZING->WARMING_UP" e o bloco "dst SoftPower system :" + "dst Statistics" | FATO (0x4318E–0x431AF; tabela do `pss`) |
| Qualquer erro travado no boot | no momento do erro: a linha "ERROR NN-MM: ..." e "pss FATAL_ERROR: INITIALIZING->NOT_READY"; no fim: "ini system failed to initialize", a lista de erros ativos (uma linha por erro; texto que não começa por "ERROR" sai como "ERROR <índice>: <texto>"), depois o bloco "dst SoftPower system :". **Atenção:** o bloco "dst" aparece nos dois casos, não serve para distinguir. Não aparecem "pad init adjust" nem "pss CONTINUE". | FATO (0x430F1, 0x21388, 0x43128) |
| Placa de câmera não responde | "FPGA CB registers... CBs found: ..." seguido de "CBs missing: X" (e/ou "CBs unexpected: X"), "failed"; depois "hsu initializing FPGAs...", "Loading FPGA 6k/20k/CB..." e de novo o teste, agora com "ERROR 40-35..38: CBx, Camera X not found" ou "ERROR 40-84: CBx, Camera cables misplaced" | FATO (0x60A6C, 0x44FA8) |
| FPGA não configura | "hsu FPGA 6k / 20k / CB status check failed" e "ERROR 50-78 / 50-80 / 40-76 ... done error" | FATO (0x450E8, 0x44B74, 0x44D44, 0x44DE8) |
| Placa LM | "LMG board init.... FAILED" ou "LM board communication failed" / "LM board type or revision not valid" + "ERROR 70-221: LMx, board error"; ventilador/lâmpada: "LM board:Setting FAN3 error" / "FAN4" / "LAMP DETACHED error" | FATO |
| Smart card / chave | "ERROR 148: Invalid or no smart card detected", "ERROR 08-147: Invalid Scanner ID Switch setting", "ERROR 08-149: Invalid Smart Card for this scanner type"; ou "HARDWARE NOT SUPPORTED BY THIS FIRMWARE" seguido de "REQUESTING DOWNLOAD" | FATO |
| Chip 1394 / IMDB | "IM board NOT present" (sem FireWire); ou "ERROR 60-85: IMx, 1394 chip error" com " (failed to read chip ID: ...)" ou " (chip ID unknown: ...h)" | FATO (0x550A5, 0xB74A5, 0xB74C5) |
| PC ligado pelo FireWire | "pfi1 bus reset", "pfi1 re-initializing", "pfi1 bus ID ...h, node ID ...h of N nodes, error code Xh" (X ≠ 0 = LOGIN será ignorado); "pfi1 SBP LOGIN"; depois "psp? INQUIRY: ..." e "psp? REQUEST SENSE: ... - Key: 04h ASC: ..h ASCQ: ..h" (chave 4 = erro de hardware) | FATO (strings 0x1FB1C, 0x1F838, 0x1FAE0, 0x1FA60, 0xBF48, 0xC314; sem filtro de nível de depuração nos pontos vistos); DEDUÇÃO: "1" = slot da IMDB (`add al,0x30` em 0xB21B8) |
| Host loga mas não manda comando | "pfi1 auto bus reset" a cada ~20 s | FATO (0xB31F9) |

**3.3 Sem console: LEDs do painel**

- **FATO** (`02-fpga-registers-peripherals.md` 3.3): a classe do erro escolhe o padrão de piscadas. Diagnostic aceso com Ready piscando 1x = SUC, 2x = placa de câmera, 3x = chave de ID, 4x = placa IM, 5x = smart card. Diagnostic piscando 500 ms = erro geral (ex.: LM 220, ventilador 218).
- **DEDUÇÃO**: isso continua funcionando dentro do laço (a tarefa `pbl` não é afetada).

### 4. Correções ao relatório 06

- **FATO, novo**: o modo de teste `[0x4BAAC]` fica **dentro** da imagem da SafeRam em RAM (0x4B95C, 0x15C bytes, lida em 0x429C8). Todo caminho de reinício (frio, quente, download) passa por 0x42602 → 0x42688 ("ini SafeRam update running") → escrita na EEPROM (0x5DBEC). Logo `selftest noerr`, `selftest off`, `reboot` e `cold boot` **gravam a EEPROM**. O valor do modo de teste sobrevive a desligar e ligar.
- **FATO, novo**: `selftest noerr` só pula o laço. O erro continua ativo, o `pss` continua NOT_READY (a tabela não tem saída de NOT_READY com CONTINUE) e os comandos SCSI continuam com CHECK CONDITION. Esse teste **não** separa "inicialização incompleta" de "erro ativo".
- **FATO, novo**: o laço não trava a CPU (seção 2.2).

## O que isso muda para a CAMP

1. **Capturar o log do J12 desde o boot**, com uma porta RS-232 de verdade (8N1; taxa real ~111 600 baud, regule 115 200 e, se vier lixo, tente um pouco abaixo; ver `05` seção 3). Nunca ligar adaptador TTL nem ESP32 no J12.
2. **Procurar primeiro três marcadores**: "ini system failed to initialize", "pss FATAL_ERROR: INITIALIZING->NOT_READY" e "CBs missing:". Se nenhum aparecer e surgir "pss CONTINUE: INITIALIZING->WARMING_UP", o boot terminou normal e o Código 10 tem outra causa.
3. **Com o PC ligado pelo FireWire**, anotar: o "error code" da linha "pfi1 bus ID ...", se aparece "pfi1 SBP LOGIN", quais "psp" vêm depois, a chave do "REQUEST SENSE" e se há "pfi1 auto bus reset" a cada ~20 s. Repetir no iMac (TI) e no PC (VIA) e comparar as duas sequências.
4. **No estado de falha, só comandos de leitura**: `show errors`, `show status`, `show saferam`. Não usar `selftest`, `reboot`, `cold boot` nem `boot mode` antes do backup duplo da SafeRam e dos parâmetros: todos gravam a EEPROM.
5. **Sem console**, fotografar ou filmar o padrão de piscadas do painel no boot e anotar quantas vezes o Ready pisca.
6. **Se aparecer "CBs missing"**, a pista passa a ser as placas de câmera e sua alimentação (cabos J13–J16, trilhos da fonte), não o FireWire.

## Fontes

- Firmware: `/home/claude/fw/out/6G_1094.bin` (arquivo do fabricante, não publicar), mapa de strings `/home/claude/fw/out/rammap.pkl`. Desmontagem com `/home/claude/repo/tools/links/fwq.py`, `/home/claude/fw/tools/flow.py` e `l04_ramimg.py`; dois scripts auxiliares desta noite em `/tmp/s14/` (decodificação da tabela de estados do `pss` em HEX 0xC4E68 e de tabelas de nomes).
- Endereços principais: 0x42958–0x431DD (tarefa `ini`), 0x20F68 (teste de erro ativo), 0x20A6E (zera erros), 0x21388 (lista de erros), 0x21508 (setError), 0x3DCD8 (condição do teste completo), 0x37818–0x37AED e 0x384C8 (casamento de modelo), 0x60A6C/0x60A5C (eco das câmeras), 0x44FA8/0x450E8 (FPGAs), 0x44348/0x44648 (LM), 0x54BBC/0x5503C (sci e ID da IM), 0xB1C24, 0xB318C, 0xBACDC (tarefa `pfi`, Config ROM), 0x34588 e 0xC4E68 (`pss`), 0x42478/0x42688 (reinício e gravação da SafeRam).
- Relatórios do repositório: `/home/claude/repo/analysis/links/06-falha-de-inicializacao.md`, `03-firewire-imdb-sbp2.md`, `04-cameras-image-path.md`, `02-fpga-registers-peripherals.md`, `05-boot-flash-reset-serial.md`, `01-cpu-pins-chip-selects.md`; `/home/claude/repo/analysis/pt-BR-raw/erros.md`, `modulos.md`, `console.md`.
- Manual de serviço (texto): `/home/claude/agents/placa/man.txt`, seção 3.11.4 (chaves SW7/SW8 da placa leitora de smart card).
