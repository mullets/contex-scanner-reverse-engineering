o=[];A=o.append
A('# modulos.md - mapa de modulos/tarefas do firmware 6G_1094 (HP Designjet 815mfp / Contex, 386EX)\n')
A('Convencoes: HEX = endereco do mapa (offset = HEX-0x20000; VA = 0x400000+HEX). FATO = visto no codigo; DEDUCAO = inferencia (inclui TODA expansao de sigla de 3 letras: o codigo so contem as siglas, nunca o nome por extenso).\n')
A('## 1. Kernel / API de sistema (FATOS pelo padrao de uso)\n')
A('| HEX | funcao | evidencia |')
A('|---|---|---|')
for r in [
('0x2AB98','init do OS (chamada de main HEX 0x423B0; imprime depois "OS started" em 0x4296C)','main 0x42338'),
('0x2AA88','createTask(entry VA, arg, &handle, prio, ...) retorna al!=0 em erro','30 chamadas; cada uma seguida de setError (ex.: 0x34C41 -> idx 104)'),
('0x2A698','createMbox(buffer, nslots=8 ou 0x10) retorna handle (grava em var global)','17 chamadas (ex.: 0x33548 -> [0x47A88])'),
('0x2A8B8','mboxPost(mbox, msg): retorna 0x1E se cheia','usado por setError, `reload`, `warm` etc.'),
('0x2A358','delay(ticks)','usado em loops/animacoes dos comandos'),
('0x2A418','le contador de ticks','show status (tempos)'),
('0x2A138','OSTaskDel(prio)','comando `delete task` imprime "OSTaskDel returned: %d"'),
('0x20F38 / 0x20D88','printf / puts para o console SIO1','todos os handlers'),
('0x20988 / 0x20998','getchar nao-bloqueante / bloqueante do ring SIO1 (0x22BF4, 0x23100)','HEX 0x20988..0x209FF'),
('0x21508 / 0x215F8 / 0x214F8','setError / errorf / define sense ptr','ver erros.md'),
]: A('| %s | %s | %s |'%r)
A('\nNucleo: o binario e uma aplicacao Phar Lap ETS (kernel citado pelo usuario; strings "F146500 ... KERNEL.") com uma camada propria tipo uC/OS (mailboxes, "OSTaskDel"). Prioridades das tarefas vem de uma tabela de bytes em VA 0x4CC558..0x4CC572 (HEX 0xCC558; indices por tarefa, FATO) - numero menor = prioridade maior (DEDUCAO, convencao uC/OS).\n')
A('## 2. Tarefas criadas (createTask) - FATO nos enderecos; nomes = DEDUCAO por trace/erros\n')
A('| modulo | entrada HEX | criada em (HEX) | prio | mailbox (var RAM) | funcao de init | evidencia do nome |')
A('|---|---|---|---|---|---|---|')
T=[
('ini (boot)','0x42958','0x423D2 (main)','55 (imediato 0x37)','-','main 0x42338','erro "ini task creation failed"; imprime "OS started"; roda toda a sequencia de init (sec. 3)'),
('err (console/SIO0/erros)','0x21638','0x20ADD','56 (0x4CC571)','[0x22BFC]','0x20A48 / 0x20BA8','idx 103 "err task creation failed" em 0x20B0D/0x20C5E/0x20CC1'),
('err (SIO0 perfil 38400)','0x21C08','0x20C31','15 (0x4CC561)','[0x22BFC]','0x20BA8 (caso 1)','SIO0 0x9600; err initializing'),
('err (SIO0 perfil 19200)','0x21DF8','0x20C94','15 (0x4CC561)','[0x22BFC]','0x20BA8 (caso 0)','SIO0 0x4B00'),
('pkb (teclado)','0x29B48','0x29AE9','11 (0x4CC55F)','(var 0x3596C?)','0x29A98','idx 206/207 "pkb task creation failed"; strings "pkb Keys mailed"'),
('pkb aux','0x29EC8','0x29EBC','0x3F=63 (imediato)','-','-','criada em funcao 0x29E?? (nome nao confirmado; prefixo pkb proximo) - DEDUCAO fraca'),
('psp (SCSI cmds, 1 por unidade A/B)','0x2B568','0x2AFB3','40 (0x4CC56C)','[0x35968]','0x2AE68','idx 109 "psp task creation failed" em 0x2AFE1; strings "psp%c READ image", INQUIRY, GET WINDOW'),
('pss (supervisor de estado/power)','0x34588','0x335BC','20 (0x4CC563)','[0x47A88]','0x33518','idx 191/192; strings "pss setting suspend power down flag", suspend adjust'),
('pio (E/S de original/posicao)','0x35FC8','0x34C41','22 (0x4CC565)','[0x47A98]','0x34BC8','idx 115/104; "Original status (pio state=...)", comandos reload/eject'),
('mml (parametros/perfis)','0x386D8','0x3842A','47 (0x4CC56E)','-','0x37528','"mml task creation failed (error: %02Xh)"; idx 238'),
('pbl (mailbox central/excecoes)','0x45DCC','0x45D7A','12 (0x4CC560)','[0x4D50C]','0x45D1C','idx 102/113/190; recebe "pbl received mail %s"; stubs de excecao 0x457BC..'),
('ppw (power timer semanal)','0x507CC','0x50779','49 (0x4CC56F)','[0x4DDA8]','0x5065C','idx 208/209; "ppw TimeTable", Today Power Up/Down'),
('psn (sensores de papel)','0x52D9C','0x52D49','10 (0x4CC55E)','-','0x52CEC','idx 106 "psn task creation failed"; "sns PSN_REJECT_BIN ON"'),
('pts (motor/lampada/ACS)','0x5776C','0x556A7','45 (0x4CC56D)','[0x4E784]','0x555BC','idx 110/118; "pts setting lamp %s", "Motor Gymnastics for ACS"'),
('pop (movimento do papel)','0x57F2C','0x57D28','35 (0x4CC56B)','-','0x57A8C','idx 105; "pop Motor ramp", "pop request failed"'),
('pto','0x5A58C','0x5A553','-','-','-','idx 111 "pto task creation failed" em 0x5A56F; so 1 string ("pto starting %d, %d")'),
('pad (ajuste/calibracao)','0x5ACFC','0x5A83E','60 (0x4CC572)','[0x52134]','0x5A94C','idx 100/112; "pad Adjustment process terminated"'),
('pcd (captura/double buffer)','0x7504C e 0x7556C','0xAA5D5,0xAAB3D,0xAAD53 / 0xAA520,0xAA656','6 (0x4CC55A)','-','(criadas por ccd)','idx 101/114; "pcd Setting new DB limits", Buffer0/1; ver `pcd status`'),
('hpc? (PIC/guia)','0x71EEC','0xAA490','5 (0x4CC559)','-','-','entrada adjacente aos strings hpc (0x70961..0x71A29) - DEDUCAO'),
('IM pus','0xAD23C','0xAB1CD','-','(mbox criada em 0xAB17B)','-','idx 211/212 "pus task creation failed"; strings "pus%c ..." (0xAB269..0xAE898)'),
('IM dus (USB)','0xAE7BC','0xAD4CD','-','(mbox 0xAD47B)','-','"dus EP%c: STAT0/STAT1" (USB device); erro 82 "IMx USB chip error"'),
('IM psi','0xB157C','0xAEE80','-','(mbox 0xAEE2F)','-','idx 108/116; "psi%c psp aborted from connected state"'),
('IM pfi (1394)','0xB318C','0xB1C29','-','(mbox 0xB1B9C)','-','idx 215/216 "pfi task creation failed"; "pfi%c bus reset timeout"'),
('IM sci/isi/ifi','0xB4C3C / 0xB4EEC / 0xB54BC','0xB4DE5 / 0xB53B5 / 0xB58D5','8 / 9 / 7 (0x4CC55C/D/B)','[0x60874] / [0x608BC] / [0x61104]','-','strings "sci DMA count", "isi%c BUS RESET", "ifi CTERR1/2"'),
]
for r in T: A('| %s | %s | %s | %s | %s | %s | %s |'%r)
A('')
A('## 3. Sequencia da tarefa ini (HEX 0x42958..0x4314C) - FATO (flow.py)\n')
A('| ordem | chamada (HEX) | funcao/mensagem |')
A('|---|---|---|')
for r in [
('1','0x42958 (ini): 0x2ABF8, 0x2A358','"OS started" (0x42970)'),
('2','0x33478','pss "setting suspend power down flag"'),
('3','0x20A48','err initializing'),
('4','0x45D1C','pbl initializing (cria mbPbl + tarefa pbl)'),
('5','0x42993..0x42D33','leitura da SafeRam (superior/inferior), CRC32 via 0x40108 (dfs), escolhe a mais recente; leitura 0x5DC3C'),
('6','0x37528','mml initializing'),
('7','0x43BC8, 0x43BF8, 0x43B98','dst: contadores cold/warm boots; "Number of reboots during self test"'),
('8','0x33518 / 0x555BC / 0x5DCCC / 0x5994C','pss, pts initializing; FLASH manufacturer/device; das initializing'),
('9','"Testing hardware..." (0x42EB4)','0x5EA9C SU registers; 0x296D8 pkb teclado; 0x44FA8 hsu FPGAs; 0x662EC double buffer; 0x66AFC CNTL RAM; 0x5F80C INDEX RAM; 0x6723C GAMMA RAM; 0x66D2C LIN RAM; 0x77F6C SD RAM; 0x6120C AMP RAM; 0x6400C LINE RAM; 0x5FAAC color space converter; 0x5FAEC position counter (obsoleto); 0x700DC data path; 0x450E8; 0x5EC6C FPGA1; 0x5ED3C FPGA3; 0x60A6C FPGA CB'),
('10','0x44348 / 0x44588','LMG board init; leitura serial da LM ("LM%C board: Variant=%c, Revision=%d, Status=%04Xh"); falhas -> setError via 0x214F8/0x215F8 (idx 220 em 0x43033)'),
('11','0x20BA8, 0x716AC, 0x54BBC, 0x52CEC, 0x29A98, 0x5065C, 0x5000C, 0x57A8C, 0x5A94C, 0x34BC8, 0xA9DEC','err SIO0 init, hpc, sci, psn, pkb, ppw, pop, pad, pio initializing (cada uma cria sua mailbox/tarefa)'),
('12','0x5527C, 0x334C8, 0x2A8B8','pts "Motor Gymnastics for ACS"; pss "clearing suspend power down flag"; posta msg'),
('13','0x43128 / 0x21388','se algum erro ativo (0x20F68): "ini system failed to initialize", lista erros (show errors) e "dst SoftPower system"'),
]: A('| %s | %s | %s |'%r)
A('')
A('## 4. Modulos por prefixo de trace (faixa de codigo = HEX min..max das referencias a strings; DEDUCAO nas siglas)\n')
A('| prefixo | faixa HEX | o que parece fazer (evidencia) |')
A('|---|---|---|')
for r in [
('err','0x20A4C..0x3FBE5 (nucleo 0x20000..0x22200)','console SIO1/SIO0, printf, errorTable, tarefas err. "err initializing", "err SIO0 initializing", "err clearing RGB adjust errors"'),
('pkb','0x29618..0x29D7D','teclado do painel: "pkb Keyboard revision and dip setting", ghost keys, key mails enabled/disabled'),
('psp','0x2ADD0..0x32C2F','processamento de comandos SCSI do scanner (por unidade A/B): INQUIRY, GET WINDOW, READ image com kb/s, OBJECT POSITION, RESERVE conflito'),
('pss','0x33490..0x34613','supervisor: flags suspend adjust/power down, warm/test mode, recebe erros (msg 8)'),
('pio','0x34BA8..0x36052','maquina de estados do original (carregar/ejetar/posicao); "pio state"; mailboxes e eventos "pio event"'),
('mml','0x37531..0x97B25 (nucleo 0x37300..0x3DD00)','parametros/perfis: lostpixel, stitchwires, serial number, autoload, trace, perfis de cor, blocos de parametros na flash, smart card type'),
('drf','0x20DDD..0x61978 (nucleo 0x3DD18..0x3F500)','driver do enlace serie LM/SIO0: "drf SendBuffer size and pointer error", frame iniciado por 0x55'),
('dfs','0x4011E..0x415A5','sistema de arquivos/flash: PMB A/B (validacao, erase, write), CRC32, perfis'),
('ini','0x423EA..0x430F1','boot/reboot (0x42478), SafeRam, mensagens REBOOTING'),
('dst','0x432E4..0x441E4','estatisticas/SoftPower/SafeRam, BornOnDate, timers semanais'),
('hsu','0x449B8..0x452D4','hardware support unit: portas, FPGAs ("hsu initializing FPGAs"), LM init, clock/timers'),
('pbl','0x45D0C..0x45E55','mailbox central, tratamento de mail e stubs das excecoes de CPU'),
('ppw','0x500EC..0x50CF7','power timer semanal (up/down por dia, "TimeTable")'),
('psn / sns','0x535BF..0x537E6 (sns); psn 0x52C..','sensores de papel e bin de rejeicao ("PSN_REJECT_BIN")'),
('mrs','0x543EC..0x5472E','mapeamento de erros -> sense SCSI ("mrs CHK_CONDITION", "mrsErrorTbl missing entry" idx 132)'),
('pos','0x53958..0x5402E','posicao do papel por EOP/limite ("pos motor dir reversed", "ML_PCD_EOP send to mbPcd")'),
('sci','0x54BBC / 0xB4F71..0xBA55E','init da placa IM ("IMAB board with SCSI FAST-20 present"; "IMAA ... SCSI ULTRA LVD") lida em 0x17FE; DMA count do chip SCSI'),
('pts','0x5524C..0x5782F','motor/lampada/ACS ("pts setting lamp %s", "Motor Gymnastics for ACS")'),
('pop','0x578EC..0x590AA','movimento do papel: rampas de motor, comandos de posicao, "pop request failed"'),
('das','0x59953..0x5A0F2','driver de motor de passo ("das %d micro steps, %d Hz, current %d"); aviso "MOTOR STARTED WHILE LM IS COMMUNICATING"'),
('pad','0x5A8C1..0x9F3CF','ajuste/calibracao de camera (adjust status, calibracao abortada)'),
('hts','0x5FC2A..0x6FF2A','testes de hardware (RAM, FPGA, test pattern, "hts NO LMx comunication")'),
('hpc','0x70961..0x71A29','PIC do guia/EEPROM ("hpc ReadEEPROM", "hpc PICReset")'),
('pcd','0x72F76..0x755FD','captura/double buffer ("pcd Setting new DB limits", pixels, buffers)'),
('ccd / dcd / dcm','ccd 0x3D66F..0xAAE31; dcd 0x7A4E1..0xA6BEF','correcao de camera, AMP bank, light profile, wolf (chip analogico) - 102+25 strings'),
('pus / psi / pfi / dus / dfi','pus 0xAB269..0xAE898; psi 0xAEEFD..0xB14AC; pfi 0xB1C9F..0xB32EF; dus 0xAEAD4..0xB916E; dfi 0xBA9B1..0xBD905','tarefas e drivers da placa IM: USB (dus/pus), SCSI (psi) e IEEE 1394 (pfi/dfi); erros 60-82 "USB chip", 60-85 "1394 chip"'),
('prg / hsp / isi / ifi','0xB4000..0xB6FA8','chip SCSI FAS466 (micro program), handshake, bus reset/type change, erros CTERR/MTERR/ATERR'),
]: A('| %s | %s | %s |'%r)
A('')
A('## 5. Comunicacao entre modulos (FATOS)\n')
A('- Mailboxes (createMbox 0x2A698; post 0x2A8B8): err [0x22BFC], pss [0x47A88], pio [0x47A98], pbl [0x4D50C], pts [0x4E784], psp [0x35968], ppw [0x4DDA8], pad [0x52134], outras em 0x60874/0x608BC/0x61104 (IM). Mensagens vistas: pss: 0 (req adj), 6 (warm), 7 (test mode), 8 (erro), 0xB (powerdown); pio: 0xB (reload), 0xE (eject/to end/unload/abs pos com destino em [0x35964]); pbl: codigo do campo +0x0C da errorTable. Significado exato = DEDUCAO pelo nome dos comandos.')
A('- Erros: qualquer modulo -> setError(0x21508) -> flags 0x22D28.. + msg para pss e pbl + console.')
A('- Objetos IM (SCSI0/SCSI1): array de ponteiros em RAM 0x4E75C/0x4E760; metodos por vtable ([obj]+4 = stop/limpa, +8 = teste/comando, +0xC = reset) chamados por 0x54F4C (todos), 0x54F7C (um) e 0x54F9C (um, tail jump +0xC); usados por `test im`, `set scsi id`, reboot (0x42478 chama 0x54F9C(0/1)).')
A('- Semaforos citados nos erros: semPsp (posse por unidade SCSI), semReposition ("Unable to create semReposition"); idx 130/202/203. Nao tracei suas funcoes.')
A('- LM: SIO0 (0xF4F8) com quadro iniciado por 0x55; mml/hts/das consultam estado "LM is communicating"; comandos `lm com`, `show lm`.')
A('- Console: tarefa err le SIO1 e chama o despachante 0x4F7AC -> handlers; os handlers usam mailboxes pss/pio ou chamam diretamente funcoes de modulo.')
A('')
A('## 6. Lacunas\n')
A('- Nao desmontei o corpo de cada tarefa (loop de mensagens) nem a tabela de mensagens por modulo.')
A('- Nome por extenso das siglas e o papel exato de pto, hpc, pkb aux, pus/dus/dfi/isi/ifi/sci: DEDUCAO ou nao confirmado.')
A('- A tarefa "pcd" tem 2 entradas (0x7504C, 0x7556C) e varios pontos de criacao (6 chamadas de createTask em 0xAA520..0xAAD53); nao entendi a logica de escolha.')
A('- Nao ha, neste binario, o boot code (reset vector 16 bit); a configuracao inicial de CS4/UCS/UCSADL e do modo protegido nao foi vista.')
open('/home/claude/agents/mapa/modulos.md','w').write('\n'.join(o)+'\n')
print(len(o))
