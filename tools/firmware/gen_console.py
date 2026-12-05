import sys
sys.path.insert(0,'/home/claude/agents/mapa/work')
from hdl import cmds
# nome -> (resumo, conf, diag)   conf: A=string/codigo visto; B=deduzido de callee/nome
S={
'hej':('handler vazio (so o prologo de eco); easter egg',"A",0),
'who is odin':('easter egg: animacao com delays e banner "|    MR  PLH  AC  STJ  THW    |"',"A",0),
'hello':('easter egg: loop de eco/delay imprimindo "\\n%d"',"B",0),
'who are you':('modelo/geracao/SU, numero de serie (%.12s) e firmware (data/hora de programacao, 0x374A8)',"A",1),
'show stacks':('uso de pilha de TODAS as tarefas: mml, err, ini, pbl, pio, pop, psn, pto, pts, ppw, pkb',"A",1),
'show status':('status geral: Scanner mode, Original status (pio/sense), posicao, Adjust status/errors, Stitch errors, tempos desde adjust/boot, warm-up, teclado, Sensor status, perfis validos, carimbo de calibracao',"A",1),
'show pmb':('dump do Parameter Memory Block (arg 0/1/.. escolhe bloco; 0x38758)',"A",1),
'show errors':('lista erros ATIVOS (flags 0x22D28..0x23100) via 0x21388',"A",1),
'show error list':('lista os 246 textos da errorTable via 0x21428',"A",1),
'show trace levels':('mostra nivel de trace por modulo ("Trace level %s: %d")',"A",0),
'show trace':('despeja buffer circular de trace (0x21488)',"B",0),
'set autoload timeout':('define timeout de autoload (mml, 0x3B128)',"A",0),
'set autoload':('liga/desliga autoload (mml "setting autoload: %s")',"A",0),
'set trace level':('ajusta nivel de trace de um modulo (0x3B3E8)',"B",0),
'show scsi ids':('mostra IDs SCSI configurados (sem chamada a funcao externa)',"B",0),
'set scsi id':('define ID SCSI (0x54F4C: percorre objetos IM 0/1)',"B",0),
'read scanner type':('le repetidamente o smart card (0x5D32C/0x5D01C) e imprime "OK/No card/Error" ate tecla; mostra "Smart card scanner type"',"A",1),
'reload cam':('recarrega parametros de camera (0x7A0FC/0x824EC)',"B",0),
'reload':('posta msg 0xB na mailbox pio [0x47A98] (recarregar/alimentar original)',"A",0),
'eject':('posta msg 0xE na mailbox pio com destino -1 (0xFFFFFF)',"A",0),
'to end':('posta msg 0xE na mailbox pio com destino 0',"A",0),
'unload':('posta msg 0xE na mailbox pio com destino 0xFFFFFE',"A",0),
'abs pos':('move original para posicao absoluta N (parse decimal, msg 0xE em pio)',"A",0),
'show dist':('mede distancia entre sensores in/out do papel ("INPUT OFF at / OUTPUT OFF at / dist= mm/10"); usa motor (pop 0x57AFC, das 0x59A7C)',"A",1),
'motor start stop':('liga/desliga motor do papel (pop/das) com velocidade dada; teste de motor',"B",1),
'fr test':('teste forward/reverse do motor (mesma maquinaria de motor start stop)',"B",1),
'reboot':('reboot WARM: chama 0x42478(2)',"A",1),
'reconnect':('reconecta barramento SCSI/IM A/B ("Reconnecting %c... Reconnect OK/Failed")',"A",1),
'test im':('arg 0/1: chama metodo [vtable+8] do objeto IM (SCSI unit) via 0x54F7C',"A",1),
'cold boot':('reboot COLD: chama 0x42478(1)',"A",1),
'boot mode':('reboot em modo DOWNLOAD/bootloader: chama 0x42478(3) ("REQUESTING DOWNLOAD")',"A",1),
'erase parameter blocks':('apaga blocos de parametros na flash (0x42078, dfs)',"A",0),
'erase profiles':('apaga perfis (light profiles) na flash (0x41068)',"A",0),
'test pat':('gera test pattern no caminho de dados ("hts scanning test pattern: %d", 0x6E12C)',"A",1),
'test pattern':('alias de test pat (mesmo handler 0x4862C)',"A",1),
'cam out':('escreve em portas de camera 0x8002/0x8004 (saida de camera/registro)',"B",0),
'show adjust':('mostra flags "suspend adjust" (pss 0x33758)',"A",1),
'adjust once on':('"adjust once only" ON (mml 0x3C9C8)',"A",0),
'adjust once off':('"adjust once only" OFF + limpa flag suspend adjust',"A",0),
'halt adjust on':('"halt adjust on error" ON (mml 0x3CA28)',"A",0),
'halt adjust off':('"halt adjust on error" OFF + limpa flag',"A",0),
'adjust':('executa ajuste/calibracao de camera(s) (ccd 0x9EFBC init; pad 0x5A80C); args escolhem tipo',"B",1),
'unadjust':('invalida ajuste atual ("pad calibration aborted", seta suspend adjust)',"A",0),
'calibrate':('dispara calibracao basica (0x5B65C/0xA15BC)',"B",1),
'load offset':('carrega pixel offsets ("ccd Loading pixel offset values")',"A",0),
'store calibration':('grava calibracao na FLASH (mml 0x3C348)',"A",0),
'stitch':('executa stitch (ignorado se espessura estendida)',"A",0),
'avg lp norm':('calcula light profile medio (normal) (ccd 0xA344C)',"A",0),
'avg lp ref':('calcula light profile medio (referencia)',"A",0),
'ampdelay':('ajusta atraso de amplificador (0xA3F0C)',"B",0),
'skipbasic':('pula calibracao basica (flag; handler curto)',"B",0),
'setfixedampgain':('fixa ganho do AMP analogico por camera (ccd 0x9697C)',"B",0),
'setfixedampoffset':('fixa offset analogico do AMP (ccd 0x9610C)',"B",0),
'setwolf':('define valores "wolf" (chip analogico de camera; "%d, %d, %d")',"B",0),
'div0':('teste de excecao: carrega registradores com padrao (0x01020304...) e provoca divisao por zero (visto ate mov es,ax; div nao lido)',"B",0),
'blink light':('pisca a lampada com delay (0x44858 liga/desliga; "blink light")',"B",1),
'oddeven start':('seta flag [0x59598]=1 e faz reboot WARM (0x42478(2)) - odd/even ativo no proximo boot (DEDUCAO sobre o efeito)',"A",1),
'oddeven stop':('provavelmente limpa o flag odd/even (handler curto sem reboot)',"B",0),
'fail':('seta flag [0x595D0]=1 (forca falha em teste)',"A",0),
'abort':('aborta operacao (0x5501C, pts)',"B",0),
'set freq':('define frequencia do motor (das 0x59E2C; protegido por LM comunicando)',"B",0),
'set data rate':('define data rate bytes/s (mml 0x3B278, valida)',"A",0),
'set num':('define numerador de controle de velocidade',"B",0),
'set denom':('define denominador de controle de velocidade',"B",0),
'set kbd sw':('define chave/dip do teclado (mml 0x3CDA8)',"A",0),
'show db':('dump hex dos double buffers ("Buffer %d: %02X"), portas 0x250/0x600',"A",1),
'cbw':('calibracao basica white? (0x5B65C/0xA15BC; igual a calibrate)',"B",0),
'get dummy line':('le N linhas dummy e faz media (0x85DDC)',"A",0),
'get bgr line':('le linha de fundo (ccd dcdGetBackgroundLine)',"A",0),
'show dummy':('mostra valores dummy (0xA9B1C)',"B",0),
'poff':('seta [0x574A0]=1 (desliga alimentacao de algo - pto/pts)',"B",0),
'pon':('seta [0x574A0]=N (liga)',"B",0),
'gain':('define ganho global [0x59828]',"B",0),
'show scsi status':('estado das tarefas/objetos SCSI (0x54FEC)',"B",1),
'delete task':('deleta tarefa por id ("OSTaskDel returned: %d", 0x2A138)',"A",0),
'fan':('controla ventilador; testa sufixo "off"; usa porta 0x250 (leitura/escrita)',"A",1),
'warm':('posta msg 6 na mailbox pss [0x47A88] (inicia warm-up?)',"A",0),
'default csc':('restaura matriz de conversao de cor padrao (mml 0x3BA88)',"A",0),
'set csc':('define coeficiente CSC (mml 0x3C708)',"B",0),
'show csc':('mostra coeficientes CSC',"A",0),
'show saferam':('imprime estatisticas SafeRam/dst: SoftPower, week timer, scans, polegadas, tempos motor/lampada/warm, erros, calibracoes, flash PMB writes, boots (cold/warm), tempo motor por camera A..D, ATAC, lifetest, Selftest status, BornOnDate (0x43E98)',"A",1),
'delete saferam now':('APAGA SafeRam (0x43488) e reimprime; destrutivo',"A",1),
'set readjust':('configura readjust (0x79E9C)',"B",0),
'show readjust':('mostra readjust (0x79EBC / 0xA699C)',"B",0),
'set max move speed':('define vel. max de movimento (0x3B328)',"B",0),
'store max move speed':('grava vel. max na flash',"B",0),
'show max move speed':('mostra "Max. move speed (flash)=%d (%d) inch/1200/sec"',"A",0),
'show paper jam timeout':('mostra timeout de atolamento ("Paper jam timeout = %d msec"; porta 0x250)',"A",1),
'set setresolution':('define resolucao (0x79E6C)',"B",0),
'show setresolution':('mostra resolucao (0x79E8C)',"B",0),
'set emc test':('liga modo teste EMC (mml 0x3B208)',"A",0),
'out reg':('OUT byte em porta de E/S (arg porta, valor) via parser 0x4627C',"B",1),
'outw reg':('OUT word em porta',"B",1),
'outb cam':('OUT byte em registrador de camera (portas 0x8002/0x8004 = indice/dado)',"B",1),
'in reg':('IN byte de porta; imprime " %02Xh"',"A",1),
'inw reg':('IN word de porta; imprime " %04Xh"',"A",1),
'in cam':('IN byte de registrador de camera (0x8002/0x8004)',"A",1),
'bank':('seleciona/mostra banco de camera ("Bank %d active"; 0x8002/0x8004)',"A",1),
'wp':('write pointer? (usa parser; handler 0x4C0CC) escreve memoria/porta',"B",0),
'mr':('memory read (0xA70AC)',"B",1),
'setextdac':('define DAC externo da camera ("%d, %d, %d"; 0x9692C)',"B",0),
'ignore paper':('ignora sensor de papel (0x52C6C)',"B",0),
'start pop':('inicia tarefa pop (movimento)',"B",0),
'stop pop':('para pop (0x57D7C)',"B",0),
'show lostpixels':('mostra lostpixels por modo ("Number of modes = %d")',"A",0),
'adjmethod':('mostra metodo de ajuste (FLASH_REF / Med / Avg)',"A",0),
'set sn':('define numero de serie (12 chars; mml 0x3D4D8; recusa se ja definido)',"A",0),
'show sn':('mostra numero de serie',"A",1),
'speed control':('liga/desliga e mostra controle de velocidade (numerador/denominador)',"A",0),
'speed parms':('define NumOfRampLevels/InitScanSpeedPerCent/RampAcc/RampLines',"A",0),
'tr':('atalho de trace (show/set trace level)',"A",0),
'fs':('FullStopBufCnt',"A",0),
'bta':('BacktrackAdjust',"A",0),
'show lpdisp':('mostra deslocamento de light profile por camera',"A",0),
'show stitchwires':('mostra valores mmlStitchwire (RGB/BW/SoftStitch por camera)',"A",0),
'skipline':('liga/desliga skipline support',"A",0),
'hwservo':('controle de servo por hardware (sem strings; usa SIO1)',"B",0),
'born on':('seta BornOnDate na SafeRam (dst 0x434C8)',"A",0),
'show hol':('mostra "HOLLERITH" do scanner (0x5004C)',"A",0),
'set sol feed':('solenoide de alimentacao (porta 0x250)',"B",0),
'set sol gear':('solenoide de engrenagem (porta 0x250)',"B",0),
'cam param':('mostra AnalogOffset/AnalogGain/ExtDac por camera',"A",1),
'paperhandling':('define modo de paper handling (mml 0x3B958)',"A",0),
'set reduced norm':('configura velocidade normal',"A",0),
'set reduced':('configura velocidade reduzida',"A",0),
'set hw test':('habilita HW test no cold boot (mml 0x3DA78)',"A",0),
'keys':('"Ghost keyboard use" on/off (pkb 0x29DA8)',"A",0),
'show keys':('mostra teclas reais ("Real keys = %Xh")',"A",1),
'show gm':('mostra pontos de gray match por cor/camera (Left/Right)',"A",0),
'set gm values':('define valores gray match (buffer 0/1)',"A",0),
'set gm mode':('define modo graytone match',"A",0),
'reset stat':('zera uma estatistica SafeRam (dst 0x432C8)',"A",0),
'reset all stat':('zera TODAS as estatisticas (dst 0x432A8); destrutivo',"A",0),
'set dw':('Dummy view addon (0x79E3C)',"A",0),
'guide':('Automatic Original Guide: le EEPROM do PIC (hpc), I2C do guia (di2c): corrente de pico, nivel, posicao, motivo de saida, estado',"A",1),
'test mode':('entra em Test Mode: posta msg 7 na mailbox pss e imprime "Now in Test Mode"',"A",1),
'default cam':('restaura parametros default da camera (0x98E8C/0x98BDC)',"B",0),
'lines':('mostra "Lines in scan %d"',"A",1),
'req adj':('posta msg 0 em pss: pede ajuste (adjust request)',"A",0),
'pcd status':('mostra ocupacao dos buffers ("Buffer0=%d / Buffer1=%d"; portas 0x220/0x230/0x2F0)',"A",1),
'osc view':('liga/desliga vista de osciloscopio (0x76BAC)',"A",0),
'fantest':('teste de ventilador: le Reg5 (bit12, bit13) na porta 0x280; usa delays e espera tecla',"A",1),
'read lin ram':('le LIN RAM (portas 0x2E0, 0x8016..0x8018) imprime "Addr Pg"',"A",1),
'read gamma ram':('le GAMMA RAM (0x2E0, 0x8001, 0x8019/0x801A)',"A",1),
'set hq exp':('define numero de exposicoes HQ (0x3DB38)',"A",0),
'set hq':('liga/desliga quality mode (0x3DBE8)',"A",0),
'ramp':('imprime "No support" (rampa nao suportada neste modelo)',"A",0),
'set jam':('seta/limpa detecao de atolamento por encoder (porta 0x8080)',"A",0),
'show jam':('mostra Jam=TRUE/FALSE (0x8080)',"A",1),
'multi exp':('define multi-exposicao 0..3',"A",0),
'show lm':('mostra placa LM: Present/NOT present, Type/Var/Rev/Status (0x44588)',"A",1),
'lm com':('liga/desliga comunicacao serie com LM (0x444E8)',"A",1),
'lifetest':('teste de vida: [horas] [dpi] [largura] [modo 0=RLC 1=GRAY 2=RGB]; "end|reset"',"A",0),
'lifetest2':('lifetest alternativo [end]',"A",0),
'marvin':('liga/desliga "Marvin ramp control"',"A",0),
'lpdisp':('define deslocamento de light profile (0xA4B7C)',"B",0),
'powerdown':('posta msg 0xB em pss: desliga (power down)',"A",1),
'selftest':('sintaxe "selftest [off]|[on]|[noerr]|[life]": grava testmode em [0x4BAAC] (0/1/2/...) e chama 0x42478(1) (COLD reboot)',"A",1),
'poweroff timer':('timer de poweroff (0x3B9F8)',"B",0),
'kbd power':('"KBD power down/up" (0x29898/0x298F8)',"A",0),
'pwr timer':('timer semanal ppw: [dia 0-6] [Up h m] [Down h m]',"A",0),
'cam reset':('reseta placa de camera/SD RAM, mostra "Cam board = %d" (0x77F6C,0x44238,0xA851C)',"A",1),
'set err':('injeta erro numero N (setError via 0x4F65B)',"A",1),
'stop limit':('define iUserRampCntLimit',"A",0),
}
rows=[]
miss=[]
for i,nm,p in cmds:
    if nm not in S: miss.append(nm); continue
    r,c,d=S[nm]
    rows.append((i,nm,p,r,c,d))
print('missing',miss)
out=[]
A=out.append
A('# console.md - comandos do console (SIO1 0xF8F8, 115200 8N1) do firmware 6G_1094\n')
A('FATOS: ')
A('- Tabela principal: VA 0x4CC8E4 (HEX 0xCC8E4, offset 0xAC8E4), 164 entradas x 36 bytes {nome[0x20], ponteiro VA do handler}; fim em VA 0x4CDFF4 (entrada 164 = terminador vazio). Handler HEX = ponteiro - 0x400000.')
A('- Despachante HEX 0x4F7AC..0x4F80C: escolhe a TABELA conforme [0x4882C] (valor lido do smart card em 0x3774C: `cmp ecx,0xC5CB0000; mov [0x4882C],ecx`): se != 0xC5CB0000 usa a tabela principal (push 0x4cc8e4 em 0x4F7FB); se == 0xC5CB0000 e [0x5316C]!=0 usa a tabela "Smart Card Writer" (VA 0x4CE01C, push em 0x4F7CB); se == magic e [0x5316C]==0 usa a tabela minima (VA 0x4CE2CC, so `reboot`, push em 0x4F7E3). Casamento: 0x4F80C compara o prefixo do texto digitado com cada nome (passo 0x24) exigindo fim de string ou espaco apos o nome; argumentos vao ao handler como (ptr, len).')
A('- Prologo comum: quase todo handler comeca com um laco que envia ao SIO1 (0xF8F8, esperando LSR 0xF8FD bit5) o buffer ASCII de resposta/eco preparado antes (RAM 0x13248, 0x12D08, 0x12F00 etc.; 200 bytes max). Parser de argumentos numericos = HEX 0x4627C. Impressao = HEX 0x20F38 (printf), 0x20D88 (puts).')
A('- Reboot central HEX 0x42478(modo): tabela de saltos VA 0x44262C: 0=sem mensagem, 1="REBOOTING - COLD", 2="REBOOTING - WARM", 3="REQUESTING DOWNLOAD"; outro valor -> setError(133 "unknown reboot command"). Grava codigo de 3 bits em P2LTC (0xF86A: bits[2:0] = 3 cold, 5 warm, 6 download), pulsa 0x8015 bit0 e 0x2C0 bits 4/11, copia a rotina de VA 0x442408 (0x100 bytes) para RAM 0x1000 e chama: ela reprograma CS4/UCS e escreve 3 na porta 0x92 (reset rapido da CPU). Os codigos em P2LTC como "modo de boot" lido pelo boot code = DEDUCAO (nao vejo o boot code).')
A('- Mailboxes alvo dos comandos de movimento/estado: pio [0x47A98] (reload=0xB, eject/to end/unload/abs pos=0xE com destino em [0x35964]); pss [0x47A88] (req adj=0, warm=6, test mode=7, powerdown=0xB, erro=8). Significado das mensagens = DEDUCAO pelo nome do comando.')
A('- Confianca: A = string/codigo do handler lido; B = deduzido do nome + chamadas internas (nao li o corpo completo). Coluna Dg marca utilidade p/ diagnostico (1).\n')
A('## Tabela principal (164 comandos)\n')
A('| # | comando | handler HEX | VA | Dg | conf | resumo |')
A('|---|---|---|---|---|---|---|')
for i,nm,p,r,c,d in rows:
    A('| %d | `%s` | 0x%X | 0x%X | %s | %s | %s |'%(i,nm,p,p+0x400000,'*' if d else '',c,r.replace('|','/')))
A('')
A('## Tabela "Smart Card Writer" (VA 0x4CE01C, 18 comandos; ativa se smart card = 0xC5CB0000)\n')
A('| nome | handler HEX |')
A('|---|---|')
for nm,h in [('cscw.wkc',0x5c2bc),('cscw.ckc',0x5c47c),('cscw.rscd',0x5c4dc),('cscw.wscd',0x5c5fc),('cscw.readfuses',0x5cb9c),('cscw.test',0x5cc0c),('b',0x5c70c),('p',0x5c76c),('s',0x5c8dc),('w',0x5c83c),('t',0x5c7ac),('d',0x5c92c),('c',0x5c94c),('h / help',0x5cb8c),('k',0x5c9bc),('reboot',0x4998c),('firmware',0x49cfc)]:
    A('| `%s` | 0x%X |'%(nm,h))
A('')
A('Strings do menu (FATO, RAM 0x165FC..0x16910): "Welcome to the Contex Smart Card Writer": C=limpar cartao, D=exibir dados, T x<hex>=gravar tipo de scanner, W <indice>=gravar por indice, S=lista de tipos, P=versao PLUS, B=versao BASIC. `firmware` usa o mesmo handler de `boot mode` (0x49CFC = reboot modo DOWNLOAD).\n')
A('## Tabela minima (VA 0x4CE2CC): somente `reboot` (0x4998C)\n')
A('## Comandos mais uteis para diagnostico (sugestao)\n')
A('1. Identificacao/estado: `who are you`, `show status`, `show sn`, `show stacks`, `show lm`, `show db`, `pcd status`, `show scsi status`, `lines`.')
A('2. Erros: `show errors` (ativos), `show error list` (catalogo), `show saferam` (contadores de vida, erros, boots), `set err N` (injeta erro para testar).')
A('3. Sensores/hardware: `show dist` (sensores de papel, usa motor), `show jam`, `show keys`, `fantest`, `fan`, `read lin ram`, `read gamma ram`, `cam param`, `bank`, `in reg`/`inw reg`/`in cam` (leitura de portas), `guide`, `test pat`, `test im 0|1`, `reconnect`, `read scanner type` (smart card).')
A('4. Ciclo de vida: `reboot` (warm), `cold boot`, `boot mode` (DOWNLOAD - cuidado), `selftest on|off|noerr|life` (reinicia COLD com testmode), `powerdown`, `test mode`, `warm`.')
A('5. Destrutivos (evitar sem necessidade): `delete saferam now`, `reset all stat`, `erase parameter blocks`, `erase profiles`, `store calibration`, `set sn`, `born on`, `out reg`/`outw reg`/`outb cam`, `boot mode`.')
A('')
open('/home/claude/agents/mapa/console.md','w').write('\n'.join(out)+'\n')
print(len(rows))
