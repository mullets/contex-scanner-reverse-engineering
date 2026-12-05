# portas.md - mapa de E/S, memoria e inicializacao do 386EX (firmware 6G_1094)

Convencoes: HEX = endereco do mapa (offset = HEX-0x20000; VA = 0x400000+HEX). FATO = visto no codigo; DEDUCAO = minha inferencia. Decodificacao dos registros CSU baseada no manual Intel386 EX (CSnADL: bits15:11=CA5:1, bit10=SMM, bit9=BS16, bit8=MEM(1=memoria,0=E/S), bit7=RDY, bits4:0=wait states; CSnMSKL bit0=enable; reg. CSnADH/MSKH = 10 bits altos). Polaridade da mascara (1 = bit IGNORADO) NAO esta na pagina do manual que li; eu a INFERI porque so ela produz regioes coerentes com as portas realmente usadas (0x1000-0x17FF, 0x200-0x2FF, 0x8000-0xBFFF).

## 1. Sequencia de inicializacao do hardware (FATO, funcao main HEX 0x42338)

Ordem: `call 0x44898` (GPIO) -> `0x448E8` (chip selects) -> `0x45488(0x1C200, 0xF8F8)` (SIO1 a 115200) -> imprime "Starting exe..." -> `0x449B8` (hsu: registradores 0x240..0x2E0) -> `0x44858` -> `0x45428` (PIC/INTCFG) -> `0x451D8` (CLKPRS) -> `0x45228` (timer 0) -> `0x2AB98` (init OS) -> createTask `ini` (HEX 0x42958).

### 1.1 GPIO (HEX 0x44898..0x448DD) - FATO
| reg | porta | valor |
|---|---|---|
| P1LTC | 0xF862 | 0xD4 |
| P1DIR | 0xF864 | 0xDC |
| P1CFG | 0xF820 | 0x00 |
| P2LTC | 0xF86A | (in & 0x1F) | 0xA0 |
| P2DIR | 0xF86C | 0xA0 |
| P2CFG | 0xF822 | 0x7F |
| P3LTC | 0xF872 | 0x3C |
| P3DIR | 0xF874 | 0xBC |
| P3CFG | 0xF824 | 0x0F |

Intel386 EX: PxCFG bit=1 seleciona funcao periferica, PxDIR bit=1 = entrada? (DEDUCAO: nao confirmei polaridade de PxDIR). Quais pinos cada bit liga a que sinal da placa: NAO VERIFICADO (sem esquematico).

### 1.2 Chip selects (HEX 0x448E8..0x449B7 e rotina de reboot em VA 0x442408 = HEX 0x42408) - FATO nos valores; decodificacao = DEDUCAO
| CS | ADH | ADL | MSKH | MSKL | regiao decodificada | tipo | bus | WS |
|---|---|---|---|---|---|---|---|---|
| CS0 | 0x0040 | 0x0206 | 0x001F | 0xF801 | E/S 0x1000-0x17FF (2 KB) | E/S | 16 bit | 6 |
| CS1 | 0x0008 | 0x0205 | 0x0003 | 0xF801 | E/S 0x0200-0x02FF (256 B) | E/S | 16 bit | 5 |
| CS2 | 0x0018 | 0x0202 | 0x0000 | 0x0001 | E/S 0x0600-0x0601 (1 palavra) | E/S | 16 bit | 2 |
| CS3 | 0x000C | 0x0202 | 0x0000 | 0xF801 | E/S 0x0300-0x033F (64 B) | E/S | 16 bit | 2 |
| CS5 | - | - | - | 0x0000 | DESABILITADO (so MSKL=0 escrito em 0x44986) | - | - | - |
| CS6 | 0x0200 | 0x0206 | 0x00FF | 0xF801 | E/S 0x8000-0xBFFF (16 KB) | E/S | 16 bit | 6 |
| CS4 (so no reboot) | 0x0000 | 0x0302 | 0x0007 | 0xF801 | memoria 0x000000-0x07FFFF (512 KB) | mem | 16 bit | 2 |
| UCS (so no reboot) | 0x0008 | 0x0302 | 0x03F7 | 0xF801 | memoria 0x80000-0xFFFFF (A19=1; demais bits A25:A20 e A18:A16 ignorados -> repete a cada 1 MB) | mem | 16 bit | 2 |

Ordem de escrita: ADH, ADL, MSKH, MSKL (MSKL por ultimo: bit0 = habilita). Registros: CS0 F400/F402/F404/F406 (ADL/ADH/MSKL/MSKH), CS1 F408.., CS2 F410.., CS3 F418.., CS4 F420.., CS5 F428.., CS6 F430.., UCS F438..F43E.
- Observacao: o codigo desta imagem programa CS0,1,2,3,6 (e desliga CS5) na init; CS4 e UCS NAO sao tocados na init (herdados do boot code, que nao esta neste arquivo) e so sao reprogramados pela rotina de reboot (copiada para RAM 0x1000), imediatamente antes de `out 0x92,3`.
- NAO VERIFICADO: o que cada CS aciona fisicamente (FPGAs/CPLD/flash/RAM). Pelo uso: CS6 (0x8000..) concentra camera/FPGA/RAM de linha/gamma (ccd, hts, pcd); CS1 (0x200..0x2FF) concentra registros 16 bit de painel/SU/FPGA de controle; CS0 (0x1000..) e a placa IM (porta 0x17FE); CS4 provavelmente RAM de sistema (a rotina de reboot copia codigo para 0x1000).

### 1.3 Outros perifericos do 386EX (FATO)
- INTCFG (0xF832)=0x0F e P3CFG |= 0x3C (HEX 0x45428). PIC mestre (0xF020/0xF021): ICW1=0x11, ICW2=0x08, ICW3=0x04, ICW4=0x01, mascara 0xFB (so IR2/cascata liberado). PIC escravo (0xF0A0/0xF0A1): ICW1=0x11, ICW2=0x70, ICW3=0x02, ICW4=0x01, depois mascara 0xFF (tudo mascarado; modo OCW 0xC5 se [0x4911C]==2).
- CLKPRS (0xF804): valor = 25.000.000 / f - 2 (HEX 0x451D8..0x4521B; f limitado a 0xBE5C..0xBEBC20) -> clock base de 25 MHz (DEDUCAO: coerente com o 386EX de 25 MHz).
- Timer 0 (0xF040/0xF043): modo 0x34 (contador 0, 16 bit, modo 2), contagem calculada em HEX 0x45228 a partir de [0xF804]; TMRCFG 0xF834 &= 0xFC; P3CFG bit0 setado.
- SIO1 (0xF8F8..0xF8FD) = console 115200 8N1: divisor = ((0xBDD8 / (baud>>5)) + 1) >> 1 em HEX 0x4552B..0x4553D -> 7 para 115200 (clock do baud-generator ~12,9 MHz = DEDUCAO); aceita 300..115200 (0x12C..0x1C200), qualquer outro vira 115200.
- SIO0 (0xF4F8..0xF4FD): iniciada por HEX 0x20128 (err), baud 0x9600 (38400) no caso 1 e 0x4B00 (19200) no caso 0 do seletor em HEX 0x20BA8..0x20C7C (cada caso cria uma tarefa `err` diferente: entradas HEX 0x21C08 e 0x21DF8). O envio por SIO0 comeca com byte 0x55 (HEX 0x3DE60, rotina drf 0x3DD18..). DEDUCAO: SIO0 = enlace serie com a placa LM (lampada); evidencias: comando `lm com`, strings "drf SendBuffer", "hts NO LMx comunication".
- Porta 0x92 (A20/reset rapido): `out 0x92,0` e depois `out 0x92,3` na rotina de reboot (HEX 0x42408/0x42470). FATO do codigo; que bit0 de 0x92 gera reset da CPU no 386EX = conhecimento geral do 386EX/AT, nao verificado aqui.
- Registros 0x240/0x250/0x260/0x2C0/0x2E0 inicializados em HEX 0x449B8: 0x240=0; 0x250=(in&4)|0x7F2; 0x260=(in&0xA)|0x0100; 0x2C0=0x9064; 0x2E0=0x82; depois 0x260 |= 0xC0. Significado de cada bit: NAO VERIFICADO.

## 2. Memoria (FATO/DEDUCAO)

- Codigo/dados constantes: VA = 0x400000 + HEX (HEX = endereco de arquivo + 0x20000). Ex.: console VA 0x4CC8E4, errorTable VA 0x4C32F4. Ponteiro 0x422920 no dword em HEX 0x20020 aponta para codigo em HEX 0x22920 (`jmp` + marca ASCII "INT3" em 0x22922; DEDUCAO: ponto de entrada do exe, stub Phar Lap ETS); ele chama 0x230FC.
- RAM inicializada: 3025 registros de carga (formato 06 <addr:4> <len:2> <dados>) entre RAM 0x400 e 0x219E4 (tools/ramimg.py); strings e tabelas de RAM (ex.: textos de erro 0x8038..0xA440) vem daqui. Variaveis (BSS) vistas ate >= 0x61104 (ex.: mailbox sci [0x61104]).
- Variaveis de sistema chave: flags de erro 0x22D28..0x23100; buffers de console SIO1 0x12F00/0x13248/0x12D08 (resposta/eco); ring SIO0 0x23100..0x23318 (256 bytes + indices 0x23304); mailbox pss [0x47A88], pio [0x47A98], pbl [0x4D50C], pts [0x4E784], psp [0x35968], ppw [0x4DDA8], pad [0x52134], err [0x22BFC]; magic do smart card [0x4882C]; testmode [0x4BAAC]; contagem de boots [0x4BA0C]; ponteiro de contexto/sense [0x23310].

## 3. Portas de E/S usadas abaixo de 0xF000 (varredura de `mov dx,imm16`/`mov edx,imm32`; "ref" = carregada sem IN/OUT imediato seguinte)

Contagens por varredura bruta do binario (pode incluir falsos positivos em constantes). Modulo = faixa de endereco do chamador (DEDUCAO).

| porta | n | acessos | uso por modulo | nota |
|---|---|---|---|---|
| 0x0000 | 2 | ref:2 | console:1, (kernel/OS e utilitarios):1 |  |
| 0x0001 | 89 | ref:89 | hpc:28, (i2c/guia/ppw aux):20, IM: sci/isi/ifi/prg/hsp:18 | provavel falso positivo (BA 01 00 00 00 = mov edx,1) |
| 0x0002 | 7 | ref:7 | ccd/dcd:3, ppw:2, mml:1 | provavel falso positivo (mov edx,2) |
| 0x0003 | 8 | ref:8 | ?:4, psp:1, console:1 |  |
| 0x0004 | 11 | ref:11 | dst:4, IM: pus/psi/pfi/dus/dfi:2, psp:1 |  |
| 0x0005 | 2 | ref:2 | camera board:2 |  |
| 0x0006 | 1 | ref:1 | ccd/dcd:1 |  |
| 0x0007 | 5 | ref:5 | ccd/dcd:5 |  |
| 0x0008 | 1 | ref:1 | (i2c/guia/ppw aux):1 |  |
| 0x0009 | 1 | ref:1 | mml:1 |  |
| 0x000A | 2 | ref:2 | ccd/dcd:2 |  |
| 0x000B | 3 | ref:3 | ccd/dcd:3 |  |
| 0x0011 | 1 | ref:1 | mml:1 |  |
| 0x0020 | 1 | out8:1 | ?:1 | PIC mestre cmd (EOI) HEX 0xC2825 |
| 0x0021 | 1 | ref:1 | ?:1 |  |
| 0x0022 | 3 | ref:3 | ccd/dcd:3 |  |
| 0x003E | 3 | ref:3 | ccd/dcd:3 |  |
| 0x0064 | 1 | ref:1 | ccd/dcd:1 |  |
| 0x00A0 | 1 | out8:1 | ?:1 | PIC escravo cmd |
| 0x00A1 | 1 | ref:1 | ?:1 |  |
| 0x00FF | 2 | ref:2 | ccd/dcd:2 |  |
| 0x0204 | 1 | ref:1 | mml:1 |  |
| 0x0220 | 9 | ref:7, in16:2 | hts:5, (osc/hq/SD RAM):3, console:1 | `pcd status` (Buffer0/Buffer1) e testes de RAM |
| 0x0230 | 8 | ref:8 | hts:4, (osc/hq/SD RAM):3, console:1 | idem |
| 0x0240 | 28 | in16:22, ref:5, out16:1 | hsu:11, (i2c/guia/ppw aux):10, pss:4 | reg. 16 bit; init zera em 0x449CB; pss/hsu |
| 0x0250 | 87 | in16:61, ref:23, in8:1, out16:2 | hts:24, das:14, console:10 | reg. 16 bit muito lido; `fan`, `set sol feed/gear`, `show paper jam timeout`, `show db` |
| 0x0258 | 1 | ref:1 | mml:1 |  |
| 0x0260 | 37 | in16:36, in8:1 | pss:10, hsu:8, hts:8 | reg. 16 bit; init: in, or 0xC0, out (0x44A09..0x44A11) |
| 0x0270 | 7 | ref:1, in16:6 | (i2c/guia/ppw aux):3, mml:2, ppw:1 | byte baixo lido em 0x37768 -> [0x49394] (chave/dip do teclado - DEDUCAO) |
| 0x0280 | 24 | in16:13, ref:11 | (i2c/guia/ppw aux):14, hsu:5, sns/pos/mrs:2 | `fantest` le "Reg5 (bit 12, bit 13)"; init 0x44E9E.. |
| 0x02C0 | 95 | in16:91, ref:4 | ?:52, IM: pus/psi/pfi/dus/dfi:16, IM: sci/isi/ifi/prg/hsp:8 | reg. controle 16 bit: init=0x9064 (0x449F6); reboot limpa bit4 e seta bit11 (0x425DB..0x425F0); 95 refs |
| 0x02E0 | 59 | ref:5, in16:51, out16:3 | ccd/dcd:31, hts:18, hsu:3 | init=0x82 (0x44A00); selecao/pagina em `read lin ram`/`read gamma ram` |
| 0x02F0 | 16 | in16:3, ref:13 | hts:9, (osc/hq/SD RAM):4, console:2 | `pcd status` |
| 0x03E7 | 1 | ref:1 | dfs:1 |  |
| 0x03E8 | 1 | ref:1 | ccd/dcd:1 |  |
| 0x0414 | 1 | ref:1 | mml:1 |  |
| 0x04BA | 1 | ref:1 | mml:1 |  |
| 0x0584 | 1 | ref:1 | mml:1 |  |
| 0x0600 | 38 | ref:31, out16:2, in16:5 | pts:11, hts:11, ccd/dcd:10 | CS2: porta unica 16 bit; `show db`; testes de RAM |
| 0x0800 | 14 | ref:14 | IM: pus/psi/pfi/dus/dfi:4, err:1, pkb:1 | poss. falso positivo (mov edx,0x800) |
| 0x0A00 | 1 | ref:1 | err:1 |  |
| 0x1000 | 3 | ref:3 | ini:2, IM: sci/isi/ifi/prg/hsp:1 | CS0 base (IM) |
| 0x1004 | 1 | in16:1 | IM: sci/isi/ifi/prg/hsp:1 |  |
| 0x1005 | 1 | in8:1 | ?:1 |  |
| 0x100A | 1 | in8:1 | ?:1 |  |
| 0x100B | 3 | in8:1, ref:2 | ?:2, IM: sci/isi/ifi/prg/hsp:1 |  |
| 0x100C | 1 | in8:1 | IM: sci/isi/ifi/prg/hsp:1 |  |
| 0x100D | 1 | ref:1 | IM: sci/isi/ifi/prg/hsp:1 |  |
| 0x100E | 1 | in8:1 | IM: sci/isi/ifi/prg/hsp:1 |  |
| 0x100F | 1 | ref:1 | IM: sci/isi/ifi/prg/hsp:1 |  |
| 0x1012 | 1 | in8:1 | IM: sci/isi/ifi/prg/hsp:1 |  |
| 0x1013 | 1 | ref:1 | IM: sci/isi/ifi/prg/hsp:1 |  |
| 0x1021 | 1 | in8:1 | ?:1 |  |
| 0x17FA | 9 | in16:6, ref:3 | IM: pus/psi/pfi/dus/dfi:9 | CS0: IM (pus/psi) |
| 0x17FC | 1 | ref:1 | sci:1 |  |
| 0x17FE | 33 | ref:6, in16:26, out16:1 | IM: pus/psi/pfi/dus/dfi:12, ?:12, sci:5 | CS0: IM - leitura 16 bit de ID/config (sci 0x54A1F..); 33 refs |
| 0x17FF | 3 | ref:3 | sci:3 | CS0: sci |
| 0x1800 | 1 | ref:1 | psp:1 |  |
| 0x3A80 | 1 | ref:1 | pio:1 |  |
| 0x639C | 2 | ref:2 | ccd/dcd:2 |  |
| 0x8000 | 57 | in8:53, in16:1, ref:3 | hts:19, (osc/hq/SD RAM):16, ccd/dcd:7 |  |
| 0x8001 | 68 | ref:5, in8:61, out8:2 | hts:27, (osc/hq/SD RAM):17, ccd/dcd:11 | CS6: `read gamma ram` |
| 0x8002 | 2752 | in8:2454, ref:263, out8:35 | ccd/dcd:1447, (imagem/pixel path):569, hts:447 | CS6: par 8002/8004 = acesso de camera (`bank`, `outb cam`, `in cam`) |
| 0x8003 | 32 | ref:26, in8:2, out8:4 | ccd/dcd:22, hts:5, (imagem/pixel path):5 |  |
| 0x8004 | 2529 | ref:1996, in8:437, out8:96 | ccd/dcd:1298, (imagem/pixel path):547, hts:445 | CS6: idem |
| 0x8005 | 49 | ref:49 | ccd/dcd:43, hts:5, (imagem/pixel path):1 |  |
| 0x8007 | 6 | in8:6 | hts:5, (imagem/pixel path):1 |  |
| 0x8008 | 3 | ref:1, out8:2 | ccd/dcd:3 |  |
| 0x8009 | 1 | in8:1 | ccd/dcd:1 |  |
| 0x800A | 8 | out8:5, ref:3 | hts:5, ccd/dcd:2, (imagem/pixel path):1 |  |
| 0x800D | 9 | ref:9 | ccd/dcd:4, hts:3, (imagem/pixel path):2 |  |
| 0x800E | 5 | ref:4, in8:1 | hts:2, ccd/dcd:2, (imagem/pixel path):1 |  |
| 0x800F | 11 | ref:11 | ccd/dcd:6, hts:3, (imagem/pixel path):2 |  |
| 0x8010 | 6 | ref:5, in8:1 | ccd/dcd:3, hts:2, (imagem/pixel path):1 |  |
| 0x8011 | 11 | ref:11 | ccd/dcd:6, hts:3, (imagem/pixel path):2 |  |
| 0x8012 | 6 | ref:4, in8:1, out8:1 | ccd/dcd:3, hts:2, (imagem/pixel path):1 |  |
| 0x8013 | 9 | ref:9 | ccd/dcd:4, hts:3, (imagem/pixel path):2 |  |
| 0x8014 | 5 | ref:4, in8:1 | hts:2, ccd/dcd:2, (imagem/pixel path):1 |  |
| 0x8015 | 21 | in8:21 | ccd/dcd:11, hts:6, ini:2 | CS6: bit0 limpo e setado no reboot (0x425C9..0x425D8) - pulso (reset de placa? DEDUCAO) |
| 0x8016 | 58 | in8:41, out8:10, ref:7 | ccd/dcd:41, hts:13, (imagem/pixel path):2 | CS6: LIN RAM (`read lin ram`) |
| 0x8017 | 39 | in8:2, ref:37 | ccd/dcd:30, hts:7, console:1 | CS6: LIN RAM |
| 0x8018 | 41 | ref:40, out8:1 | ccd/dcd:32, hts:7, console:1 | CS6: LIN RAM |
| 0x8019 | 37 | in8:28, ref:6, out8:3 | ccd/dcd:21, hts:10, console:3 | CS6: GAMMA RAM (`read gamma ram`) |
| 0x801A | 15 | in8:3, ref:12 | ccd/dcd:8, hts:5, console:1 | CS6: GAMMA RAM |
| 0x801B | 13 | in8:13 | ccd/dcd:8, hts:4, pcd:1 |  |
| 0x801C | 5 | ref:3, in8:2 | hts:4, pcd:1 |  |
| 0x8026 | 33 | ref:16, in8:8, out8:9 | hts:20, ccd/dcd:8, (imagem/pixel path):5 |  |
| 0x8027 | 8 | in8:8 | hts:5, camera board:2, (imagem/pixel path):1 |  |
| 0x8080 | 40 | in16:38, ref:2 | das:17, hts:8, sns/pos/mrs:4 | CS6: `set jam`/`show jam` (encoder) e das |
| 0x8082 | 17 | ref:17 | hts:15, das:2 |  |
| 0x8084 | 17 | in16:17 | hts:15, das:2 |  |
| 0x8086 | 2 | ref:2 | pop:1, das:1 |  |
| 0x8088 | 2 | ref:2 | pop:1, das:1 |  |
| 0x808A | 1 | ref:1 | pop:1 |  |
| 0x808C | 1 | in16:1 | pop:1 |  |
| 0x808E | 9 | ref:9 | hts:7, das:2 |  |
| 0x8090 | 9 | ref:8, out16:1 | hts:7, das:2 |  |

## 4. Registradores internos do 386EX (>= 0xF000) com mais usos

(Gerado por tools/ports.py; coluna de enderecos = HEX do codigo que carrega o numero da porta.)

```
F000                    n=  1  54935
F001                    n=  1  5495B
F008                    n=  4  548EB 54981 549C7 54A0E
F00B                    n=  2  549B5 549EA
F00C                    n=  1  54919
F00D                    n=  3  548E4 54912 54A07
F00F                    n=  1  54996
F010                    n=  1  5491E
F011                    n=  1  5492D
F018                    n=  1  5499D
F019                    n=  1  549A4
F01A                    n=  1  54988
F01B                    n=  1  5498F
F01C                    n=  2  549A9 549CC
F01D                    n=  1  5497A
F020 PIC master cmd     n= 26  20107 2017A 2096F 20B7B 29639 2AA60 45439 45450 5404D 540B8 548AD 5992C 67C5D 777CD ...
F021 PIC master mask    n= 31  20186 20B87 3431E 347A5 347B6 43105 45440 540C4 6E160 6FEE9 77850 B5A65 B5A76 B5AC5 ...
F040 TMR0               n=  3  452A0 452B4 452EC
F041 TMR1               n=  1  4537A
F042 TMR2               n=  1  45410
F043 TMRCON             n=  5  45299 452AD 452E5 45373 45409
F086                    n=  1  54954
F087                    n=  1  54944
F098                    n=  1  5496B
F0A0 PIC slave cmd      n= 18  29642 298DA 2AA69 44AD9 45455 45472 45480 54056 548B6 549D5 59935 59A49 77886 B4AFF ...
F0A1 PIC slave mask     n= 36  296A4 298E6 298FA 2ABFA 34329 347C5 347D9 44A74 44AE5 4545C 45479 548DB 549E1 549FE ...
F400                    n=  1  448F2
F402                    n=  1  448E8
F404                    n=  1  44906
F406                    n=  1  448FC
F408                    n=  1  4491A
F40A                    n=  1  44910
F40C                    n=  1  4492E
F40E                    n=  1  44924
F410                    n=  1  44942
F412                    n=  1  44938
F414                    n=  1  44955
F416                    n=  1  4494C
F418                    n=  1  44969
F41A                    n=  1  4495F
F41C                    n=  1  4497C
F41E                    n=  1  44973
F420                    n=  1  42417
F422                    n=  1  4240D
F424                    n=  1  4242B
F426                    n=  1  42421
F42C                    n=  1  44986
F430                    n=  1  44999
F432                    n=  1  4498F
F434                    n=  1  449AD
F436                    n=  1  449A3
F438                    n=  1  42450
F43A                    n=  1  42446
F43C                    n=  2  4243C 42464
F43E                    n=  1  4245A
F4F8 SIO0 RBR/TBR/DLL   n= 21  200C9 20170 20444 204E2 3DE5C 3DEAF 3DEE2 3DF27 3DF62 3DFC8 3E003 3E079 3E0B4 3E10D ...
F4F9 SIO0 IER/DLH       n=  1  455FC
F4FB SIO0 LCR           n=  3  455B3 455DB 455F1
F4FD SIO0 LSR           n= 36  20431 2043B 204CE 204D9 3DE4A 3DE53 3DE9D 3DEA6 3DED0 3DED9 3DF15 3DF1E 3DF4A 3DF53 ...
F800 PWRCON             n=  2  33FFC 34288
F804 CLKPRS             n=  5  451F2 45212 4524E 45329 453BF
F820 P1CFG              n=  1  448A8
F822 P2CFG              n=  1  448C0
F824 P3CFG              n= 12  448D5 44A56 44B6C 44BB2 44C66 44D34 44D80 44E18 44EF9 44F44 4522E 4542A
F826 PINCFG             n=  1  4539E
F830 DMACFG             n=  1  54973
F832 INTCFG             n=  1  45432
F834 TMRCFG             n=  3  45239 4530E 453A6
F836 SIOCFG             n=  2  45587 455E6
F860 P1PIN              n=  5  44B0C 44B92 44CD9 44D18 45192
F862 P1LTC              n=  2  42435 4489A
F864 P1DIR              n=  1  448A1
F868 P2PIN              n=  2  44CEF 44D5F
F86A P2LTC              n= 11  377F3 4250B 4257B 425BC 42DC0 42E12 42E2D 42E84 43054 448AF B1BA4
F86C P2DIR              n=  1  448B9
F870 P3PIN              n=  3  44AEE 44B40 45178
F872 P3LTC              n= 12  3417F 34714 34721 44248 448C7 44A3B 44C4B 44DFA B49EE B4BA1 B596A B59BA
F874 P3DIR              n=  4  448CE 44A49 44C59 44E08
F8F8 SIO1 RBR/TBR/DLL   n=292  20512 20550 20599 205D8 20725 20770 20B71 20EED 20F1A 216BC 2171F 2178E 21825 21882 ...
F8F9 SIO1 IER/DLH       n=  1  4559D
F8FB SIO1 LCR           n=  3  45554 4557C 45592
F8FD SIO1 LSR           n=580  2053D 20547 20587 20590 205C6 205CF 20712 2071C 2075E 20767 20EDB 20EE4 20F08 20F11 ...
```
