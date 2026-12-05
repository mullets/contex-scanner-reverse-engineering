# console.md - comandos do console (SIO1 0xF8F8, 115200 8N1) do firmware 6G_1094

FATOS: 
- Tabela principal: VA 0x4CC8E4 (HEX 0xCC8E4, offset 0xAC8E4), 164 entradas x 36 bytes {nome[0x20], ponteiro VA do handler}; fim em VA 0x4CDFF4 (entrada 164 = terminador vazio). Handler HEX = ponteiro - 0x400000.
- Despachante HEX 0x4F7AC..0x4F80C: escolhe a TABELA conforme [0x4882C] (valor lido do smart card em 0x3774C: `cmp ecx,0xC5CB0000; mov [0x4882C],ecx`): se != 0xC5CB0000 usa a tabela principal (push 0x4cc8e4 em 0x4F7FB); se == 0xC5CB0000 e [0x5316C]!=0 usa a tabela "Smart Card Writer" (VA 0x4CE01C, push em 0x4F7CB); se == magic e [0x5316C]==0 usa a tabela minima (VA 0x4CE2CC, so `reboot`, push em 0x4F7E3). Casamento: 0x4F80C compara o prefixo do texto digitado com cada nome (passo 0x24) exigindo fim de string ou espaco apos o nome; argumentos vao ao handler como (ptr, len).
- Prologo comum: quase todo handler comeca com um laco que envia ao SIO1 (0xF8F8, esperando LSR 0xF8FD bit5) o buffer ASCII de resposta/eco preparado antes (RAM 0x13248, 0x12D08, 0x12F00 etc.; 200 bytes max). Parser de argumentos numericos = HEX 0x4627C. Impressao = HEX 0x20F38 (printf), 0x20D88 (puts).
- Reboot central HEX 0x42478(modo): tabela de saltos VA 0x44262C: 0=sem mensagem, 1="REBOOTING - COLD", 2="REBOOTING - WARM", 3="REQUESTING DOWNLOAD"; outro valor -> setError(133 "unknown reboot command"). Grava codigo de 3 bits em P2LTC (0xF86A: bits[2:0] = 3 cold, 5 warm, 6 download), pulsa 0x8015 bit0 e 0x2C0 bits 4/11, copia a rotina de VA 0x442408 (0x100 bytes) para RAM 0x1000 e chama: ela reprograma CS4/UCS e escreve 3 na porta 0x92 (reset rapido da CPU). Os codigos em P2LTC como "modo de boot" lido pelo boot code = DEDUCAO (nao vejo o boot code).
- Mailboxes alvo dos comandos de movimento/estado: pio [0x47A98] (reload=0xB, eject/to end/unload/abs pos=0xE com destino em [0x35964]); pss [0x47A88] (req adj=0, warm=6, test mode=7, powerdown=0xB, erro=8). Significado das mensagens = DEDUCAO pelo nome do comando.
- Confianca: A = string/codigo do handler lido; B = deduzido do nome + chamadas internas (nao li o corpo completo). Coluna Dg marca utilidade p/ diagnostico (1).

## Tabela principal (164 comandos)

| # | comando | handler HEX | VA | Dg | conf | resumo |
|---|---|---|---|---|---|---|
| 0 | `hej` | 0x4C1EC | 0x44C1EC |  | A | handler vazio (so o prologo de eco); easter egg |
| 1 | `who is odin` | 0x464AC | 0x4464AC |  | A | easter egg: animacao com delays e banner "/    MR  PLH  AC  STJ  THW    /" |
| 2 | `hello` | 0x4F6DC | 0x44F6DC |  | A | AJUDA: imprime "Hello! My vocabulary is:" e a lista de comandos (corrigido em 5/dez, relatório j12-console/02) |
| 3 | `who are you` | 0x463EC | 0x4463EC | * | A | modelo/geracao/SU, numero de serie (%.12s) e firmware (data/hora de programacao, 0x374A8) |
| 4 | `show stacks` | 0x4695C | 0x44695C | * | A | uso de pilha de TODAS as tarefas: mml, err, ini, pbl, pio, pop, psn, pto, pts, ppw, pkb |
| 5 | `show status` | 0x469DC | 0x4469DC | * | A | status geral: Scanner mode, Original status (pio/sense), posicao, Adjust status/errors, Stitch errors, tempos desde adjust/boot, warm-up, teclado, Sensor status, perfis validos, carimbo de calibracao |
| 6 | `show pmb` | 0x46DCC | 0x446DCC | * | A | dump do Parameter Memory Block (arg 0/1/.. escolhe bloco; 0x38758) |
| 7 | `show errors` | 0x46CDC | 0x446CDC | * | A | lista erros ATIVOS (flags 0x22D28..0x23100) via 0x21388 |
| 8 | `show error list` | 0x46D2C | 0x446D2C | * | A | lista os 246 textos da errorTable via 0x21428 |
| 9 | `show trace levels` | 0x4702C | 0x44702C |  | A | mostra nivel de trace por modulo ("Trace level %s: %d") |
| 10 | `show trace` | 0x46D7C | 0x446D7C |  | B | despeja buffer circular de trace (0x21488) |
| 11 | `set autoload timeout` | 0x46F7C | 0x446F7C |  | A | define timeout de autoload (mml, 0x3B128) |
| 12 | `set autoload` | 0x46E3C | 0x446E3C |  | A | liga/desliga autoload (mml "setting autoload: %s") |
| 13 | `set trace level` | 0x470AC | 0x4470AC |  | B | ajusta nivel de trace de um modulo (0x3B3E8) |
| 14 | `show scsi ids` | 0x474EC | 0x4474EC |  | B | mostra IDs SCSI configurados (sem chamada a funcao externa) |
| 15 | `set scsi id` | 0x475EC | 0x4475EC |  | B | define ID SCSI (0x54F4C: percorre objetos IM 0/1) |
| 16 | `read scanner type` | 0x477BC | 0x4477BC | * | A | le repetidamente o smart card (0x5D32C/0x5D01C) e imprime "OK/No card/Error" ate tecla; mostra "Smart card scanner type" |
| 17 | `reload cam` | 0x4BEBC | 0x44BEBC |  | B | recarrega parametros de camera (0x7A0FC/0x824EC) |
| 18 | `reload` | 0x479DC | 0x4479DC |  | A | posta msg 0xB na mailbox pio [0x47A98] (recarregar/alimentar original) |
| 19 | `eject` | 0x478BC | 0x4478BC |  | A | posta msg 0xE na mailbox pio com destino -1 (0xFFFFFF) |
| 20 | `to end` | 0x4797C | 0x44797C |  | A | posta msg 0xE na mailbox pio com destino 0 |
| 21 | `unload` | 0x4791C | 0x44791C |  | A | posta msg 0xE na mailbox pio com destino 0xFFFFFE |
| 22 | `abs pos` | 0x47A2C | 0x447A2C |  | A | move original para posicao absoluta N (parse decimal, msg 0xE em pio) |
| 23 | `show dist` | 0x47ACC | 0x447ACC | * | A | mede distancia entre sensores in/out do papel ("INPUT OFF at / OUTPUT OFF at / dist= mm/10"); usa motor (pop 0x57AFC, das 0x59A7C) |
| 24 | `motor start stop` | 0x47C5C | 0x447C5C | * | B | liga/desliga motor do papel (pop/das) com velocidade dada; teste de motor |
| 25 | `fr test` | 0x47FEC | 0x447FEC | * | B | teste forward/reverse do motor (mesma maquinaria de motor start stop) |
| 26 | `reboot` | 0x4998C | 0x44998C | * | A | reboot WARM: chama 0x42478(2) |
| 27 | `reconnect` | 0x499DC | 0x4499DC | * | A | reconecta barramento SCSI/IM A/B ("Reconnecting %c... Reconnect OK/Failed") |
| 28 | `test im` | 0x49BEC | 0x449BEC | * | A | arg 0/1: chama metodo [vtable+8] do objeto IM (SCSI unit) via 0x54F7C |
| 29 | `cold boot` | 0x4993C | 0x44993C | * | A | reboot COLD: chama 0x42478(1) |
| 30 | `boot mode` | 0x49CFC | 0x449CFC | * | A | reboot em modo DOWNLOAD/bootloader: chama 0x42478(3) ("REQUESTING DOWNLOAD") |
| 31 | `erase parameter blocks` | 0x4848C | 0x44848C |  | A | apaga blocos de parametros na flash (0x42078, dfs) |
| 32 | `erase profiles` | 0x4855C | 0x44855C |  | A | apaga perfis (light profiles) na flash (0x41068) |
| 33 | `test pat` | 0x4862C | 0x44862C | * | A | gera test pattern no caminho de dados ("hts scanning test pattern: %d", 0x6E12C) |
| 34 | `test pattern` | 0x4862C | 0x44862C | * | A | alias de test pat (mesmo handler 0x4862C) |
| 35 | `cam out` | 0x488DC | 0x4488DC |  | B | escreve em portas de camera 0x8002/0x8004 (saida de camera/registro) |
| 36 | `show adjust` | 0x48A5C | 0x448A5C | * | A | mostra flags "suspend adjust" (pss 0x33758) |
| 37 | `adjust once on` | 0x48AAC | 0x448AAC |  | A | "adjust once only" ON (mml 0x3C9C8) |
| 38 | `adjust once off` | 0x48AFC | 0x448AFC |  | A | "adjust once only" OFF + limpa flag suspend adjust |
| 39 | `halt adjust on` | 0x48B5C | 0x448B5C |  | A | "halt adjust on error" ON (mml 0x3CA28) |
| 40 | `halt adjust off` | 0x48BAC | 0x448BAC |  | A | "halt adjust on error" OFF + limpa flag |
| 41 | `adjust` | 0x48C0C | 0x448C0C | * | B | executa ajuste/calibracao de camera(s) (ccd 0x9EFBC init; pad 0x5A80C); args escolhem tipo |
| 42 | `unadjust` | 0x4904C | 0x44904C |  | A | invalida ajuste atual ("pad calibration aborted", seta suspend adjust) |
| 43 | `calibrate` | 0x4871C | 0x44871C | * | B | dispara calibracao basica (0x5B65C/0xA15BC) |
| 44 | `load offset` | 0x4877C | 0x44877C |  | A | carrega pixel offsets ("ccd Loading pixel offset values") |
| 45 | `store calibration` | 0x487DC | 0x4487DC |  | A | grava calibracao na FLASH (mml 0x3C348) |
| 46 | `stitch` | 0x4888C | 0x44888C |  | A | executa stitch (ignorado se espessura estendida) |
| 47 | `avg lp norm` | 0x492CC | 0x4492CC |  | A | calcula light profile medio (normal) (ccd 0xA344C) |
| 48 | `avg lp ref` | 0x4931C | 0x44931C |  | A | calcula light profile medio (referencia) |
| 49 | `ampdelay` | 0x4936C | 0x44936C |  | B | ajusta atraso de amplificador (0xA3F0C) |
| 50 | `skipbasic` | 0x494AC | 0x4494AC |  | B | pula calibracao basica (flag; handler curto) |
| 51 | `setfixedampgain` | 0x495FC | 0x4495FC |  | B | fixa ganho do AMP analogico por camera (ccd 0x9697C) |
| 52 | `setfixedampoffset` | 0x496AC | 0x4496AC |  | B | fixa offset analogico do AMP (ccd 0x9610C) |
| 53 | `setwolf` | 0x4975C | 0x44975C |  | B | define valores "wolf" (chip analogico de camera; "%d, %d, %d") |
| 54 | `div0` | 0x4AC4C | 0x44AC4C |  | B | teste de excecao: carrega registradores com padrao (0x01020304...) e provoca divisao por zero (visto ate mov es,ax; div nao lido) |
| 55 | `blink light` | 0x49D4C | 0x449D4C | * | B | pisca a lampada com delay (0x44858 liga/desliga; "blink light") |
| 56 | `oddeven start` | 0x4954C | 0x44954C | * | A | seta flag [0x59598]=1 e faz reboot WARM (0x42478(2)) - odd/even ativo no proximo boot (DEDUCAO sobre o efeito) |
| 57 | `oddeven stop` | 0x495AC | 0x4495AC |  | B | provavelmente limpa o flag odd/even (handler curto sem reboot) |
| 58 | `fail` | 0x494FC | 0x4494FC |  | A | seta flag [0x595D0]=1 (forca falha em teste) |
| 59 | `abort` | 0x49DEC | 0x449DEC |  | B | aborta operacao (0x5501C, pts) |
| 60 | `set freq` | 0x49FDC | 0x449FDC |  | B | define frequencia do motor (das 0x59E2C; protegido por LM comunicando) |
| 61 | `set data rate` | 0x49E3C | 0x449E3C |  | A | define data rate bytes/s (mml 0x3B278, valida) |
| 62 | `set num` | 0x49EAC | 0x449EAC |  | B | define numerador de controle de velocidade |
| 63 | `set denom` | 0x49F0C | 0x449F0C |  | B | define denominador de controle de velocidade |
| 64 | `set kbd sw` | 0x49F6C | 0x449F6C |  | A | define chave/dip do teclado (mml 0x3CDA8) |
| 65 | `show db` | 0x4A05C | 0x44A05C | * | A | dump hex dos double buffers ("Buffer %d: %02X"), portas 0x250/0x600 |
| 66 | `cbw` | 0x4A1EC | 0x44A1EC |  | B | calibracao basica white? (0x5B65C/0xA15BC; igual a calibrate) |
| 67 | `get dummy line` | 0x4A24C | 0x44A24C |  | A | le N linhas dummy e faz media (0x85DDC) |
| 68 | `get bgr line` | 0x4A2DC | 0x44A2DC |  | A | le linha de fundo (ccd dcdGetBackgroundLine) |
| 69 | `show dummy` | 0x4927C | 0x44927C |  | B | mostra valores dummy (0xA9B1C) |
| 70 | `poff` | 0x4A38C | 0x44A38C |  | B | seta [0x574A0]=1 (desliga alimentacao de algo - pto/pts) |
| 71 | `pon` | 0x4A3DC | 0x44A3DC |  | B | seta [0x574A0]=N (liga) |
| 72 | `gain` | 0x4A42C | 0x44A42C |  | B | define ganho global [0x59828] |
| 73 | `show scsi status` | 0x4A48C | 0x44A48C | * | B | estado das tarefas/objetos SCSI (0x54FEC) |
| 74 | `delete task` | 0x4A4DC | 0x44A4DC |  | A | deleta tarefa por id ("OSTaskDel returned: %d", 0x2A138) |
| 75 | `fan` | 0x4A59C | 0x44A59C | * | A | controla ventilador; testa sufixo "off"; usa porta 0x250 (leitura/escrita) |
| 76 | `warm` | 0x4A66C | 0x44A66C |  | A | posta msg 6 na mailbox pss [0x47A88] (inicia warm-up?) |
| 77 | `default csc` | 0x4A6BC | 0x44A6BC |  | A | restaura matriz de conversao de cor padrao (mml 0x3BA88) |
| 78 | `set csc` | 0x4A70C | 0x44A70C |  | B | define coeficiente CSC (mml 0x3C708) |
| 79 | `show csc` | 0x4A7DC | 0x44A7DC |  | A | mostra coeficientes CSC |
| 80 | `show saferam` | 0x4A8AC | 0x44A8AC | * | A | imprime estatisticas SafeRam/dst: SoftPower, week timer, scans, polegadas, tempos motor/lampada/warm, erros, calibracoes, flash PMB writes, boots (cold/warm), tempo motor por camera A..D, ATAC, lifetest, Selftest status, BornOnDate (0x43E98) |
| 81 | `delete saferam now` | 0x4A8FC | 0x44A8FC | * | A | APAGA SafeRam (0x43488) e reimprime; destrutivo |
| 82 | `set readjust` | 0x4B09C | 0x44B09C |  | B | configura readjust (0x79E9C) |
| 83 | `show readjust` | 0x4B32C | 0x44B32C |  | B | mostra readjust (0x79EBC / 0xA699C) |
| 84 | `set max move speed` | 0x4A9BC | 0x44A9BC |  | B | define vel. max de movimento (0x3B328) |
| 85 | `store max move speed` | 0x4AA1C | 0x44AA1C |  | B | grava vel. max na flash |
| 86 | `show max move speed` | 0x4AA7C | 0x44AA7C |  | A | mostra "Max. move speed (flash)=%d (%d) inch/1200/sec" |
| 87 | `show paper jam timeout` | 0x4AADC | 0x44AADC | * | A | mostra timeout de atolamento ("Paper jam timeout = %d msec"; porta 0x250) |
| 88 | `set setresolution` | 0x4AD4C | 0x44AD4C |  | B | define resolucao (0x79E6C) |
| 89 | `show setresolution` | 0x4AF7C | 0x44AF7C |  | B | mostra resolucao (0x79E8C) |
| 90 | `set emc test` | 0x4AC8C | 0x44AC8C |  | A | liga modo teste EMC (mml 0x3B208) |
| 91 | `out reg` | 0x4B4AC | 0x44B4AC | * | B | OUT byte em porta de E/S (arg porta, valor) via parser 0x4627C |
| 92 | `outw reg` | 0x4B59C | 0x44B59C | * | B | OUT word em porta |
| 93 | `outb cam` | 0x4B68C | 0x44B68C | * | B | OUT byte em registrador de camera (portas 0x8002/0x8004 = indice/dado) |
| 94 | `in reg` | 0x4B7AC | 0x44B7AC | * | A | IN byte de porta; imprime " %02Xh" |
| 95 | `inw reg` | 0x4B89C | 0x44B89C | * | A | IN word de porta; imprime " %04Xh" |
| 96 | `in cam` | 0x4B98C | 0x44B98C | * | A | IN byte de registrador de camera (0x8002/0x8004) |
| 97 | `bank` | 0x4BABC | 0x44BABC | * | A | seleciona/mostra banco de camera ("Bank %d active"; 0x8002/0x8004) |
| 98 | `wp` | 0x4C0CC | 0x44C0CC |  | B | write pointer? (usa parser; handler 0x4C0CC) escreve memoria/porta |
| 99 | `mr` | 0x4C17C | 0x44C17C | * | B | memory read (0xA70AC) |
| 100 | `setextdac` | 0x4987C | 0x44987C |  | B | define DAC externo da camera ("%d, %d, %d"; 0x9692C) |
| 101 | `ignore paper` | 0x4C22C | 0x44C22C |  | B | ignora sensor de papel (0x52C6C) |
| 102 | `start pop` | 0x4C28C | 0x44C28C |  | B | inicia tarefa pop (movimento) |
| 103 | `stop pop` | 0x4C2EC | 0x44C2EC |  | B | para pop (0x57D7C) |
| 104 | `show lostpixels` | 0x4C33C | 0x44C33C |  | A | mostra lostpixels por modo ("Number of modes = %d") |
| 105 | `adjmethod` | 0x4C44C | 0x44C44C |  | A | mostra metodo de ajuste (FLASH_REF / Med / Avg) |
| 106 | `set sn` | 0x4C4FC | 0x44C4FC |  | A | define numero de serie (12 chars; mml 0x3D4D8; recusa se ja definido) |
| 107 | `show sn` | 0x4C57C | 0x44C57C | * | A | mostra numero de serie |
| 108 | `speed control` | 0x4C5FC | 0x44C5FC |  | A | liga/desliga e mostra controle de velocidade (numerador/denominador) |
| 109 | `speed parms` | 0x4C72C | 0x44C72C |  | A | define NumOfRampLevels/InitScanSpeedPerCent/RampAcc/RampLines |
| 110 | `tr` | 0x472FC | 0x4472FC |  | A | atalho de trace (show/set trace level) |
| 111 | `fs` | 0x4C99C | 0x44C99C |  | A | FullStopBufCnt |
| 112 | `bta` | 0x4CA3C | 0x44CA3C |  | A | BacktrackAdjust |
| 113 | `show lpdisp` | 0x4CACC | 0x44CACC |  | A | mostra deslocamento de light profile por camera |
| 114 | `show stitchwires` | 0x4CB4C | 0x44CB4C |  | A | mostra valores mmlStitchwire (RGB/BW/SoftStitch por camera) |
| 115 | `skipline` | 0x4C7FC | 0x44C7FC |  | A | liga/desliga skipline support |
| 116 | `hwservo` | 0x4C86C | 0x44C86C |  | B | controle de servo por hardware (sem strings; usa SIO1) |
| 117 | `born on` | 0x4A94C | 0x44A94C |  | A | seta BornOnDate na SafeRam (dst 0x434C8) |
| 118 | `show hol` | 0x4CCDC | 0x44CCDC |  | A | mostra "HOLLERITH" do scanner (0x5004C) |
| 119 | `set sol feed` | 0x4CD3C | 0x44CD3C |  | B | solenoide de alimentacao (porta 0x250) |
| 120 | `set sol gear` | 0x4CDCC | 0x44CDCC |  | B | solenoide de engrenagem (porta 0x250) |
| 121 | `cam param` | 0x4CE5C | 0x44CE5C | * | A | mostra AnalogOffset/AnalogGain/ExtDac por camera |
| 122 | `paperhandling` | 0x4D04C | 0x44D04C |  | A | define modo de paper handling (mml 0x3B958) |
| 123 | `set reduced norm` | 0x4D0AC | 0x44D0AC |  | A | configura velocidade normal |
| 124 | `set reduced` | 0x4D10C | 0x44D10C |  | A | configura velocidade reduzida |
| 125 | `set hw test` | 0x4D16C | 0x44D16C |  | A | habilita HW test no cold boot (mml 0x3DA78) |
| 126 | `keys` | 0x4D1EC | 0x44D1EC |  | A | "Ghost keyboard use" on/off (pkb 0x29DA8) |
| 127 | `show keys` | 0x4D26C | 0x44D26C | * | A | mostra teclas reais ("Real keys = %Xh") |
| 128 | `show gm` | 0x4D2CC | 0x44D2CC |  | A | mostra pontos de gray match por cor/camera (Left/Right) |
| 129 | `set gm values` | 0x4D3AC | 0x44D3AC |  | A | define valores gray match (buffer 0/1) |
| 130 | `set gm mode` | 0x4D83C | 0x44D83C |  | A | define modo graytone match |
| 131 | `reset stat` | 0x4D8BC | 0x44D8BC |  | A | zera uma estatistica SafeRam (dst 0x432C8) |
| 132 | `reset all stat` | 0x4D91C | 0x44D91C |  | A | zera TODAS as estatisticas (dst 0x432A8); destrutivo |
| 133 | `set dw` | 0x4D96C | 0x44D96C |  | A | Dummy view addon (0x79E3C) |
| 134 | `guide` | 0x4D9DC | 0x44D9DC | * | A | Automatic Original Guide: le EEPROM do PIC (hpc), I2C do guia (di2c): corrente de pico, nivel, posicao, motivo de saida, estado |
| 135 | `test mode` | 0x4E18C | 0x44E18C | * | A | entra em Test Mode: posta msg 7 na mailbox pss e imprime "Now in Test Mode" |
| 136 | `default cam` | 0x4BFBC | 0x44BFBC |  | B | restaura parametros default da camera (0x98E8C/0x98BDC) |
| 137 | `lines` | 0x4E1FC | 0x44E1FC | * | A | mostra "Lines in scan %d" |
| 138 | `req adj` | 0x4E25C | 0x44E25C |  | A | posta msg 0 em pss: pede ajuste (adjust request) |
| 139 | `pcd status` | 0x4E2AC | 0x44E2AC | * | A | mostra ocupacao dos buffers ("Buffer0=%d / Buffer1=%d"; portas 0x220/0x230/0x2F0) |
| 140 | `osc view` | 0x4E35C | 0x44E35C |  | A | liga/desliga vista de osciloscopio (0x76BAC) |
| 141 | `fantest` | 0x4E3EC | 0x44E3EC | * | A | teste de ventilador: le Reg5 (bit12, bit13) na porta 0x280; usa delays e espera tecla |
| 142 | `read lin ram` | 0x4E4BC | 0x44E4BC | * | A | le LIN RAM (portas 0x2E0, 0x8016..0x8018) imprime "Addr Pg" |
| 143 | `read gamma ram` | 0x4E65C | 0x44E65C | * | A | le GAMMA RAM (0x2E0, 0x8001, 0x8019/0x801A) |
| 144 | `set hq exp` | 0x4E7FC | 0x44E7FC |  | A | define numero de exposicoes HQ (0x3DB38) |
| 145 | `set hq` | 0x4E89C | 0x44E89C |  | A | liga/desliga quality mode (0x3DBE8) |
| 146 | `ramp` | 0x4E93C | 0x44E93C |  | A | imprime "No support" (rampa nao suportada neste modelo) |
| 147 | `set jam` | 0x4E9DC | 0x44E9DC |  | A | seta/limpa detecao de atolamento por encoder (porta 0x8080) |
| 148 | `show jam` | 0x4EA9C | 0x44EA9C | * | A | mostra Jam=TRUE/FALSE (0x8080) |
| 149 | `multi exp` | 0x4EB0C | 0x44EB0C |  | A | define multi-exposicao 0..3 |
| 150 | `show lm` | 0x4EBDC | 0x44EBDC | * | A | mostra placa LM: Present/NOT present, Type/Var/Rev/Status (0x44588) |
| 151 | `lm com` | 0x4EC9C | 0x44EC9C | * | A | liga/desliga comunicacao serie com LM (0x444E8) |
| 152 | `lifetest` | 0x4F19C | 0x44F19C |  | A | teste de vida: [horas] [dpi] [largura] [modo 0=RLC 1=GRAY 2=RGB]; "end/reset" |
| 153 | `lifetest2` | 0x4F49C | 0x44F49C |  | A | lifetest alternativo [end] |
| 154 | `marvin` | 0x4ED1C | 0x44ED1C |  | A | liga/desliga "Marvin ramp control" |
| 155 | `lpdisp` | 0x4945C | 0x44945C |  | B | define deslocamento de light profile (0xA4B7C) |
| 156 | `powerdown` | 0x4EDAC | 0x44EDAC | * | A | posta msg 0xB em pss: desliga (power down) |
| 157 | `selftest` | 0x4EDFC | 0x44EDFC | * | A | sintaxe "selftest [off]/[on]/[noerr]/[life]": grava testmode em [0x4BAAC] (0/1/2/...) e chama 0x42478(1) (COLD reboot) |
| 158 | `poweroff timer` | 0x4EF3C | 0x44EF3C |  | B | timer de poweroff (0x3B9F8) |
| 159 | `kbd power` | 0x4EFEC | 0x44EFEC |  | A | "KBD power down/up" (0x29898/0x298F8) |
| 160 | `pwr timer` | 0x4F06C | 0x44F06C |  | A | timer semanal ppw: [dia 0-6] [Up h m] [Down h m] |
| 161 | `cam reset` | 0x4F58C | 0x44F58C | * | A | reseta placa de camera/SD RAM, mostra "Cam board = %d" (0x77F6C,0x44238,0xA851C) |
| 162 | `set err` | 0x4F5FC | 0x44F5FC | * | A | injeta erro numero N (setError via 0x4F65B) |
| 163 | `stop limit` | 0x4F66C | 0x44F66C |  | A | define iUserRampCntLimit |

## Tabela "Smart Card Writer" (VA 0x4CE01C, 18 comandos; ativa se smart card = 0xC5CB0000)

| nome | handler HEX |
|---|---|
| `cscw.wkc` | 0x5C2BC |
| `cscw.ckc` | 0x5C47C |
| `cscw.rscd` | 0x5C4DC |
| `cscw.wscd` | 0x5C5FC |
| `cscw.readfuses` | 0x5CB9C |
| `cscw.test` | 0x5CC0C |
| `b` | 0x5C70C |
| `p` | 0x5C76C |
| `s` | 0x5C8DC |
| `w` | 0x5C83C |
| `t` | 0x5C7AC |
| `d` | 0x5C92C |
| `c` | 0x5C94C |
| `h / help` | 0x5CB8C |
| `k` | 0x5C9BC |
| `reboot` | 0x4998C |
| `firmware` | 0x49CFC |

Strings do menu (FATO, RAM 0x165FC..0x16910): "Welcome to the Contex Smart Card Writer": C=limpar cartao, D=exibir dados, T x<hex>=gravar tipo de scanner, W <indice>=gravar por indice, S=lista de tipos, P=versao PLUS, B=versao BASIC. `firmware` usa o mesmo handler de `boot mode` (0x49CFC = reboot modo DOWNLOAD).

## Tabela minima (VA 0x4CE2CC): somente `reboot` (0x4998C)

## Comandos mais uteis para diagnostico (sugestao)

1. Identificacao/estado: `who are you`, `show status`, `show sn`, `show stacks`, `show lm`, `show db`, `pcd status`, `show scsi status`, `lines`.
2. Erros: `show errors` (ativos), `show error list` (catalogo), `show saferam` (contadores de vida, erros, boots), `set err N` (injeta erro para testar).
3. Sensores/hardware: `show dist` (sensores de papel, usa motor), `show jam`, `show keys`, `fantest`, `fan`, `read lin ram`, `read gamma ram`, `cam param`, `bank`, `in reg`/`inw reg`/`in cam` (leitura de portas), `guide`, `test pat`, `test im 0|1`, `reconnect`, `read scanner type` (smart card).
4. Ciclo de vida: `reboot` (warm), `cold boot`, `boot mode` (DOWNLOAD - cuidado), `selftest on|off|noerr|life` (reinicia COLD com testmode), `powerdown`, `test mode`, `warm`.
5. Destrutivos (evitar sem necessidade): `delete saferam now`, `reset all stat`, `erase parameter blocks`, `erase profiles`, `store calibration`, `set sn`, `born on`, `out reg`/`outw reg`/`outb cam`, `boot mode`.

