import json,collections,sys,re
sys.path.insert(0,'/home/claude/agents/mapa/work')
from modmap import modname
d=json.load(open('ports3.json'))
def mods(p):
    c=collections.Counter()
    for k,v in d[p].items():
        for a in v: c[modname(a).split(' (')[0]]+=1
    return ', '.join('%s:%d'%(m,n) for m,n in c.most_common(3))
names={
0x0001:'provavel falso positivo (BA 01 00 00 00 = mov edx,1)',0x0002:'provavel falso positivo (mov edx,2)',
0x0020:'PIC mestre cmd (EOI) HEX 0xC2825',0x00A0:'PIC escravo cmd',
0x0220:'`pcd status` (Buffer0/Buffer1) e testes de RAM',0x0230:'idem',
0x0240:'reg. 16 bit; init zera em 0x449CB; pss/hsu',
0x0250:'reg. 16 bit muito lido; `fan`, `set sol feed/gear`, `show paper jam timeout`, `show db`',
0x0260:'reg. 16 bit; init: in, or 0xC0, out (0x44A09..0x44A11)',
0x0270:'byte baixo lido em 0x37768 -> [0x49394] (chave/dip do teclado - DEDUCAO)',
0x0280:'`fantest` le "Reg5 (bit 12, bit 13)"; init 0x44E9E..',
0x02C0:'reg. controle 16 bit: init=0x9064 (0x449F6); reboot limpa bit4 e seta bit11 (0x425DB..0x425F0); 95 refs',
0x02E0:'init=0x82 (0x44A00); selecao/pagina em `read lin ram`/`read gamma ram`',
0x02F0:'`pcd status`',
0x0600:'CS2: porta unica 16 bit; `show db`; testes de RAM',
0x0800:'poss. falso positivo (mov edx,0x800)',
0x1000:'CS0 base (IM)',0x17FA:'CS0: IM (pus/psi)',0x17FE:'CS0: IM - leitura 16 bit de ID/config (sci 0x54A1F..); 33 refs',0x17FF:'CS0: sci',
0x8002:'CS6: par 8002/8004 = acesso de camera (`bank`, `outb cam`, `in cam`)',0x8004:'CS6: idem',
0x8015:'CS6: bit0 limpo e setado no reboot (0x425C9..0x425D8) - pulso (reset de placa? DEDUCAO)',
0x8016:'CS6: LIN RAM (`read lin ram`)',0x8017:'CS6: LIN RAM',0x8018:'CS6: LIN RAM',0x8019:'CS6: GAMMA RAM (`read gamma ram`)',0x801A:'CS6: GAMMA RAM',0x8001:'CS6: `read gamma ram`',
0x8080:'CS6: `set jam`/`show jam` (encoder) e das',
}
o=[];A=o.append
A('# portas.md - mapa de E/S, memoria e inicializacao do 386EX (firmware 6G_1094)\n')
A('Convencoes: HEX = endereco do mapa (offset = HEX-0x20000; VA = 0x400000+HEX). FATO = visto no codigo; DEDUCAO = minha inferencia. Decodificacao dos registros CSU baseada no manual Intel386 EX (CSnADL: bits15:11=CA5:1, bit10=SMM, bit9=BS16, bit8=MEM(1=memoria,0=E/S), bit7=RDY, bits4:0=wait states; CSnMSKL bit0=enable; reg. CSnADH/MSKH = 10 bits altos). Polaridade da mascara (1 = bit IGNORADO) NAO esta na pagina do manual que li; eu a INFERI porque so ela produz regioes coerentes com as portas realmente usadas (0x1000-0x17FF, 0x200-0x2FF, 0x8000-0xBFFF).\n')
A('## 1. Sequencia de inicializacao do hardware (FATO, funcao main HEX 0x42338)\n')
A('Ordem: `call 0x44898` (GPIO) -> `0x448E8` (chip selects) -> `0x45488(0x1C200, 0xF8F8)` (SIO1 a 115200) -> imprime "Starting exe..." -> `0x449B8` (hsu: registradores 0x240..0x2E0) -> `0x44858` -> `0x45428` (PIC/INTCFG) -> `0x451D8` (CLKPRS) -> `0x45228` (timer 0) -> `0x2AB98` (init OS) -> createTask `ini` (HEX 0x42958).\n')
A('### 1.1 GPIO (HEX 0x44898..0x448DD) - FATO')
A('| reg | porta | valor |')
A('|---|---|---|')
for r,p,v in [('P1LTC',0xF862,'0xD4'),('P1DIR',0xF864,'0xDC'),('P1CFG',0xF820,'0x00'),('P2LTC',0xF86A,'(in & 0x1F) | 0xA0'),('P2DIR',0xF86C,'0xA0'),('P2CFG',0xF822,'0x7F'),('P3LTC',0xF872,'0x3C'),('P3DIR',0xF874,'0xBC'),('P3CFG',0xF824,'0x0F')]:
    A('| %s | 0x%04X | %s |'%(r,p,v))
A('\nIntel386 EX: PxCFG bit=1 seleciona funcao periferica, PxDIR bit=1 = entrada? (DEDUCAO: nao confirmei polaridade de PxDIR). Quais pinos cada bit liga a que sinal da placa: NAO VERIFICADO (sem esquematico).\n')
A('### 1.2 Chip selects (HEX 0x448E8..0x449B7 e rotina de reboot em VA 0x442408 = HEX 0x42408) - FATO nos valores; decodificacao = DEDUCAO')
A('| CS | ADH | ADL | MSKH | MSKL | regiao decodificada | tipo | bus | WS |')
A('|---|---|---|---|---|---|---|---|---|')
A('| CS0 | 0x0040 | 0x0206 | 0x001F | 0xF801 | E/S 0x1000-0x17FF (2 KB) | E/S | 16 bit | 6 |')
A('| CS1 | 0x0008 | 0x0205 | 0x0003 | 0xF801 | E/S 0x0200-0x02FF (256 B) | E/S | 16 bit | 5 |')
A('| CS2 | 0x0018 | 0x0202 | 0x0000 | 0x0001 | E/S 0x0600-0x0601 (1 palavra) | E/S | 16 bit | 2 |')
A('| CS3 | 0x000C | 0x0202 | 0x0000 | 0xF801 | E/S 0x0300-0x033F (64 B) | E/S | 16 bit | 2 |')
A('| CS5 | - | - | - | 0x0000 | DESABILITADO (so MSKL=0 escrito em 0x44986) | - | - | - |')
A('| CS6 | 0x0200 | 0x0206 | 0x00FF | 0xF801 | E/S 0x8000-0xBFFF (16 KB) | E/S | 16 bit | 6 |')
A('| CS4 (so no reboot) | 0x0000 | 0x0302 | 0x0007 | 0xF801 | memoria 0x000000-0x07FFFF (512 KB) | mem | 16 bit | 2 |')
A('| UCS (so no reboot) | 0x0008 | 0x0302 | 0x03F7 | 0xF801 | memoria 0x80000-0xFFFFF (A19=1; demais bits A25:A20 e A18:A16 ignorados -> repete a cada 1 MB) | mem | 16 bit | 2 |')
A('\nOrdem de escrita: ADH, ADL, MSKH, MSKL (MSKL por ultimo: bit0 = habilita). Registros: CS0 F400/F402/F404/F406 (ADL/ADH/MSKL/MSKH), CS1 F408.., CS2 F410.., CS3 F418.., CS4 F420.., CS5 F428.., CS6 F430.., UCS F438..F43E.')
A('- Observacao: o codigo desta imagem programa CS0,1,2,3,6 (e desliga CS5) na init; CS4 e UCS NAO sao tocados na init (herdados do boot code, que nao esta neste arquivo) e so sao reprogramados pela rotina de reboot (copiada para RAM 0x1000), imediatamente antes de `out 0x92,3`.')
A('- NAO VERIFICADO: o que cada CS aciona fisicamente (FPGAs/CPLD/flash/RAM). Pelo uso: CS6 (0x8000..) concentra camera/FPGA/RAM de linha/gamma (ccd, hts, pcd); CS1 (0x200..0x2FF) concentra registros 16 bit de painel/SU/FPGA de controle; CS0 (0x1000..) e a placa IM (porta 0x17FE); CS4 provavelmente RAM de sistema (a rotina de reboot copia codigo para 0x1000).\n')
A('### 1.3 Outros perifericos do 386EX (FATO)')
A('- INTCFG (0xF832)=0x0F e P3CFG |= 0x3C (HEX 0x45428). PIC mestre (0xF020/0xF021): ICW1=0x11, ICW2=0x08, ICW3=0x04, ICW4=0x01, mascara 0xFB (so IR2/cascata liberado). PIC escravo (0xF0A0/0xF0A1): ICW1=0x11, ICW2=0x70, ICW3=0x02, ICW4=0x01, depois mascara 0xFF (tudo mascarado; modo OCW 0xC5 se [0x4911C]==2).')
A('- CLKPRS (0xF804): valor = 25.000.000 / f - 2 (HEX 0x451D8..0x4521B; f limitado a 0xBE5C..0xBEBC20) -> clock base de 25 MHz (DEDUCAO: coerente com o 386EX de 25 MHz).')
A('- Timer 0 (0xF040/0xF043): modo 0x34 (contador 0, 16 bit, modo 2), contagem calculada em HEX 0x45228 a partir de [0xF804]; TMRCFG 0xF834 &= 0xFC; P3CFG bit0 setado.')
A('- SIO1 (0xF8F8..0xF8FD) = console 115200 8N1: divisor = ((0xBDD8 / (baud>>5)) + 1) >> 1 em HEX 0x4552B..0x4553D -> 7 para 115200 (clock do baud-generator ~12,9 MHz = DEDUCAO); aceita 300..115200 (0x12C..0x1C200), qualquer outro vira 115200.')
A('- SIO0 (0xF4F8..0xF4FD): iniciada por HEX 0x20128 (err), baud 0x9600 (38400) no caso 1 e 0x4B00 (19200) no caso 0 do seletor em HEX 0x20BA8..0x20C7C (cada caso cria uma tarefa `err` diferente: entradas HEX 0x21C08 e 0x21DF8). O envio por SIO0 comeca com byte 0x55 (HEX 0x3DE60, rotina drf 0x3DD18..). DEDUCAO: SIO0 = enlace serie com a placa LM (lampada); evidencias: comando `lm com`, strings "drf SendBuffer", "hts NO LMx comunication".')
A('- Porta 0x92 (A20/reset rapido): `out 0x92,0` e depois `out 0x92,3` na rotina de reboot (HEX 0x42408/0x42470). FATO do codigo; que bit0 de 0x92 gera reset da CPU no 386EX = conhecimento geral do 386EX/AT, nao verificado aqui.')
A('- Registros 0x240/0x250/0x260/0x2C0/0x2E0 inicializados em HEX 0x449B8: 0x240=0; 0x250=(in&4)|0x7F2; 0x260=(in&0xA)|0x0100; 0x2C0=0x9064; 0x2E0=0x82; depois 0x260 |= 0xC0. Significado de cada bit: NAO VERIFICADO.\n')
A('## 2. Memoria (FATO/DEDUCAO)\n')
A('- Codigo/dados constantes: VA = 0x400000 + HEX (HEX = endereco de arquivo + 0x20000). Ex.: console VA 0x4CC8E4, errorTable VA 0x4C32F4. Ponteiro 0x422920 no dword em HEX 0x20020 aponta para codigo em HEX 0x22920 (`jmp` + marca ASCII "INT3" em 0x22922; DEDUCAO: ponto de entrada do exe, stub Phar Lap ETS); ele chama 0x230FC.')
A('- RAM inicializada: 3025 registros de carga (formato 06 <addr:4> <len:2> <dados>) entre RAM 0x400 e 0x219E4 (tools/ramimg.py); strings e tabelas de RAM (ex.: textos de erro 0x8038..0xA440) vem daqui. Variaveis (BSS) vistas ate >= 0x61104 (ex.: mailbox sci [0x61104]).')
A('- Variaveis de sistema chave: flags de erro 0x22D28..0x23100; buffers de console SIO1 0x12F00/0x13248/0x12D08 (resposta/eco); ring SIO0 0x23100..0x23318 (256 bytes + indices 0x23304); mailbox pss [0x47A88], pio [0x47A98], pbl [0x4D50C], pts [0x4E784], psp [0x35968], ppw [0x4DDA8], pad [0x52134], err [0x22BFC]; magic do smart card [0x4882C]; testmode [0x4BAAC]; contagem de boots [0x4BA0C]; ponteiro de contexto/sense [0x23310].\n')
A('## 3. Portas de E/S usadas abaixo de 0xF000 (varredura de `mov dx,imm16`/`mov edx,imm32`; "ref" = carregada sem IN/OUT imediato seguinte)\n')
A('Contagens por varredura bruta do binario (pode incluir falsos positivos em constantes). Modulo = faixa de endereco do chamador (DEDUCAO).\n')
A('| porta | n | acessos | uso por modulo | nota |')
A('|---|---|---|---|---|')
for k in sorted(d,key=lambda x:int(x)):
    p=int(k)
    if p>=0xF000: continue
    tot=sum(len(v) for v in d[k].values())
    acc=', '.join('%s:%d'%(a,len(v)) for a,v in d[k].items())
    A('| 0x%04X | %d | %s | %s | %s |'%(p,tot,acc,mods(k),names.get(p,'')))
A('')
A('## 4. Registradores internos do 386EX (>= 0xF000) com mais usos\n')
txt=open('/home/claude/fw/out/ports.txt').read().splitlines()
A('(Gerado por tools/ports.py; coluna de enderecos = HEX do codigo que carrega o numero da porta.)\n')
A('```')
for l in txt: A(l[:150])
A('```')
open('/home/claude/agents/mapa/portas.md','w').write('\n'.join(o)+'\n')
print(len(o))
