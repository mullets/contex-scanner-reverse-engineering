# erros.md - tabela de erros do firmware 6G_1094 (HP Designjet 815mfp / Contex)

Convencoes: HEX = endereco do mapa de arquivo (offset = HEX - 0x20000; VA = 0x400000 + HEX). FATO = visto no codigo/dados com endereco. DEDUCAO = inferencia minha.

## 1. Mecanismo (FATOS, salvo marcacao)

- Tabela `errorTable` em VA 0x4C32F4 (HEX 0xC32F4, offset 0xA32F4), 246 entradas de 20 bytes, fim em VA 0x4C462C. Confirmado pelo laco de `show error list` (HEX 0x21428: `add ebx,0x14 ... cmp ebx,0x4c462c`).
- Layout da entrada (5 dwords): +0 ponteiro p/ texto (endereco de RAM, resolvido pelo mapa de registros de carga); +4 codigo "sense" de 3 bytes; +8 flag (1 = erro latcheado/reportavel, 0 = so status SCSI); +0x0C codigo de mensagem a postar; +0x10 sequencial (indice+1; na entrada 245 o campo contem 0x43fc08, dado adjacente - DEDUCAO: sem significado).
- Flags de erros ativos: vetor de 246 dwords em RAM 0x22D28..0x23100 (HEX 0x20F68 testa "algum ativo"; 0x20F88 le um).
- `setError(idx)` = HEX 0x21508: grava o sense (+4) em *[0x23310]; se flag(+8)==1 posta msg 8 na mailbox pss [0x47A88], seta RAM[0x22D28+idx*4]=1 e chama 0x3DCD8/0x3B448; posta o campo +0x0C na mailbox pbl [0x4D50C] e grava idx em [0x23200]; imprime o texto no console (0x20D88), com prefixo "\nERROR %d: " se o texto nao comeca com "ERROR".
- `errorf(idx, fmt, ...)` = HEX 0x215F8: chama setError(idx) e depois vsprintf+puts (buffer 0x22C28). 336 chamadas; `0x214F8(ptr)` define o destino do sense antes (par 214F8+215F8 muito frequente).
- Console: `show errors` -> HEX 0x21388 (so ativos); `show error list` -> HEX 0x21428 (todos os 246 textos); `set err` -> HEX 0x4F5FC (injeta erro numero N digitado; chamada em 0x4F65B). Lista de erros p/ resposta SCSI: HEX 0x20F98 (0x40 bytes por erro ativo: 2 bytes numero + texto).
- ATENCAO (FATO, comparar colunas): o numero impresso no texto ("ERROR 50-17") = indice da tabela ate o indice 204; a partir do 205 o numero do texto adianta (+1 em 205..237, +2 em 239..245). O prefixo "NN-" (08,10,30,32,40,50,60,70) parece codigo de unidade: 50=SUx (scan unit/FPGA/flash/firmware), 60=IMx (placa de interface), 40=CBx (placa de cameras/calibracao), 70=MDAx/LMx/ventilador, 30/32=correcao/stitch, 08=chave/cartao/teclado/lampada, 10=papel (DEDUCAO sobre o significado; nao vi tabela do prefixo no codigo).
- Campo +0x0C (msg): valores 3 (geral/fatal), 0xA (SUx), 0xB (CBx), 0xD (IMx), 0xE (MDA/LM), 0xF, 0xC, 4..7 (correcao camera A..D), 0/1/2. DEDUCAO: codigo de mensagem para a tarefa pbl; nao verifiquei o consumidor.

## 2. Tabela completa (indice = argumento de setError/errorf)

"Levantado por" = `funcao@chamada` (HEX; funcao = inicio estimado por heuristica de padding, pode errar por algumas instrucoes) e modulo por faixa de endereco (DEDUCAO).

| idx | texto | sense(+4) | flag | msg | Levantado por (HEX) |
|---|---|---|---|---|---|
| 0 | Invalid entry in errorTable | 0x4A012 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 1 | Missing code | 0x00000 | 0 | 0x0 | 0x3BC98@3BDDC (mml) |
| 2 | PROCESSOR EXCEPTION 0, divide by zero | 0x4A012 | 1 | 0x3 | 0x457BC@457D3 (pbl) |
| 3 | PROCESSOR EXCEPTION 1, debug | 0x4A012 | 1 | 0x3 | 0x459FC@45A13 (pbl) |
| 4 | PROCESSOR EXCEPTION 2, non-maskable interrupt | 0x4A012 | 1 | 0x3 | 0x45A2C@45A43 (pbl) |
| 5 | PROCESSOR EXCEPTION 3, break point | 0x4A012 | 1 | 0x3 | 0x45A5C@45A73 (pbl) |
| 6 | PROCESSOR EXCEPTION 4, overflow | 0x4A012 | 1 | 0x3 | 0x45A8C@45AA3 (pbl) |
| 7 | PROCESSOR EXCEPTION 5, bound | 0x4A012 | 1 | 0x3 | 0x45ABC@45AD3 (pbl) |
| 8 | PROCESSOR EXCEPTION 6, invalid opcode | 0x4A012 | 1 | 0x3 | 0x45AEC@45B03 (pbl) |
| 9 | PROCESSOR EXCEPTION 7, device not available | 0x4A012 | 1 | 0x3 | 0x45B1C@45B33 (pbl) |
| 10 | PROCESSOR EXCEPTION 8, double fault | 0x4A012 | 1 | 0x3 | 0x45B4C@45B63 (pbl) |
| 11 | PROCESSOR EXCEPTION 9, coprocessor segment overrun | 0x4A012 | 1 | 0x3 | 0x45BBC@45BD3 (pbl) |
| 12 | PROCESSOR EXCEPTION 10, invalid TSS | 0x4A012 | 1 | 0x3 | 0x45BEC@45C03 (pbl) |
| 13 | PROCESSOR EXCEPTION 11, segment not present | 0x4A012 | 1 | 0x3 | 0x45C1C@45C33 (pbl) |
| 14 | PROCESSOR EXCEPTION 12, stack fault | 0x4A012 | 1 | 0x3 | 0x45C4C@45C63 (pbl) |
| 15 | PROCESSOR EXCEPTION 13, protection fault | 0x4A012 | 1 | 0x3 | 0x45C7C@45C93 (pbl) |
| 16 | PROCESSOR EXCEPTION 14, page fault | 0x4A012 | 1 | 0x3 | 0x45CAC@45CC3 (pbl) |
| 17 | ERROR 50-17: SUx, Register 1 error | 0x4B007 | 1 | 0xA | 0x5DD8C@5DDC9 (flash id/leitura) |
| 18 | ERROR 50-18: SUx, Register 2 error | 0x4B007 | 1 | 0xA | 0x5DEAC@5DEE6 (flash id/leitura); 0x5EA9C@5EB86/5EC08 (hts) |
| 19 | ERROR 50-19: SUx, Register 3 error | 0x4B007 | 1 | 0xA | 0x5DF0C@5DF46 (flash id/leitura) |
| 20 | ERROR 50-20: SUx, Register 6 error | 0x4B007 | 1 | 0xA | 0x5DF6C@5DFA6 (flash id/leitura) |
| 21 | ERROR 50-21: SUx, Register 8 error | 0x4B007 | 1 | 0xA | 0x5DFCC@5E006 (flash id/leitura) |
| 22 | ERROR 50-22: SUx, FPGA01 register error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 23 | ERROR 50-23: SUx, FPGA03 register error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 24 | ERROR 50-24: SUx, FPGA04 register error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 25 | ERROR 50-25: SUx, FPGA05 register error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 26 | ERROR 50-26: SUx, FPGA06 register error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 27 | ERROR 50-27: SUx, FPGA07 register error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 28 | ERROR 50-28: SUx, FPGA08 register error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 29 | ERROR 60-29: IMx, SCSI 0 reset error | 0x4B007 | 1 | 0xD | sem chamada com imediato (nao achei) |
| 30 | ERROR 60-30: IMx, SCSI 0 register error | 0x4B007 | 1 | 0xD | sem chamada com imediato (nao achei) |
| 31 | ERROR 60-31: IMx, SCSI 0 FIFO error | 0x4B007 | 1 | 0xD | sem chamada com imediato (nao achei) |
| 32 | ERROR 60-32: IMx, SCSI 1 reset error | 0x4B007 | 1 | 0xD | sem chamada com imediato (nao achei) |
| 33 | ERROR 60-33: IMx, SCSI 1 register error | 0x4B007 | 1 | 0xD | sem chamada com imediato (nao achei) |
| 34 | ERROR 60-34: IMx, SCSI 1 FIFO error | 0x4B007 | 1 | 0xD | sem chamada com imediato (nao achei) |
| 35 | ERROR 40-35: CBx, Camera A not found | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 36 | ERROR 40-36: CBx, Camera B not found | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 37 | ERROR 40-37: CBx, Camera C not found | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 38 | ERROR 40-38: CBx, Camera D not found | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 39 | ERROR 40-39: CBx, Camera A AMP RAM error | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 40 | ERROR 40-40: CBx, Camera B AMP RAM error | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 41 | ERROR 40-41: CBx, Camera C AMP RAM error | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 42 | ERROR 40-42: CBx, Camera D AMP RAM error | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 43 | ERROR 40-43: CBx, Camera A EVEN LINE RAM error | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 44 | ERROR 40-44: CBx, Camera B EVEN LINE RAM error | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 45 | ERROR 40-45: CBx, Camera C EVEN LINE RAM error | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 46 | ERROR 40-46: CBx, Camera D EVEN LINE RAM error | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 47 | ERROR 40-47: CBx, Camera A ODD LINE RAM error | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 48 | ERROR 40-48: CBx, Camera B ODD LINE RAM error | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 49 | ERROR 40-49: CBx, Camera C ODD LINE RAM error | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 50 | ERROR 40-50: CBx, Camera D ODD LINE RAM error | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 51 | ERROR 50-51: SUx, DB 0 reset error | 0x4B007 | 1 | 0xA | 0x66374@66392 (hts); 0x66470@6648F (hts) |
| 52 | ERROR 50-52: SUx, DB 0 count error | 0x4B007 | 1 | 0xA | 0x66374@66411 (hts); 0x66748@6677E (hts) |
| 53 | ERROR 50-53: SUx, DB 0 data error | 0x4B007 | 1 | 0xA | 0x66470@664D4 (hts); 0x668D4@66954/6699C (hts) |
| 54 | ERROR 50-54: SUx, DB 1 reset error | 0x4B007 | 1 | 0xA | 0x66470@66549 (hts); 0x66570@66666 (hts) |
| 55 | ERROR 50-55: SUx, DB 1 count error | 0x4B007 | 1 | 0xA | 0x66570@665E2 (hts); 0x667D8@66874 (hts) |
| 56 | ERROR 50-56: SUx, DB 1 data error | 0x4B007 | 1 | 0xA | 0x66570@666AB (hts); 0x66A04@66A75/66AC7 (hts) |
| 57 | ERROR 50-57: SUx, CNTL RAM error | 0x4B007 | 1 | 0xA | 0x66AFC@66BE3/66CC8 (hts) |
| 58 | ERROR 50-58: SUx, LIN RAM error | 0x4B007 | 1 | 0xA | 0x66D2C@66EFC/6717E (hts) |
| 59 | ERROR 50-59: SUx, GAMMA RAM error | 0x4B007 | 1 | 0xA | 0x6723C@67487 (hts); 0x67510@67696 (hts) |
| 60 | ERROR 50-60: SUx, INDEX RAM error | 0x4B007 | 1 | 0xA | 0x5F80C@5F8CA/5FA36 (hts) |
| 61 | ERROR 50-61: SUx, LUT ATBS error | 0x4B007 | 1 | 0xA | 0x677DC@6789C (hts) |
| 62 | ERROR 50-62: SUx, LUT A error | 0x4B007 | 1 | 0xA | 0x677DC@6799A (hts) |
| 63 | ERROR 50-63: SUx, LUT B error | 0x4B007 | 1 | 0xA | 0x679FC@67AAA (hts) |
| 64 | ERROR 50-64: SUx, LUT C error | 0x4B007 | 1 | 0xA | 0x67B0C@67BBA (hts) |
| 65 | ERROR 50-65: SUx, Color space converter data error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 66 | ERROR 50-66: SUx, Color space converter coefficient error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 67 | ERROR 50-67: SUx, Position counter reset error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 68 | ERROR 50-68: SUx, Position counter count error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 69 | ERROR 50-69: SUx, Data path error | 0x4B007 | 1 | 0xA | 0x7079C@7080B (hpc) |
| 70 | ERROR 50-70: SUx, Data path length error | 0x4B007 | 1 | 0xA | 0x708AC@70908 (hpc) |
| 71 | ERROR 50-71: SUx, FPGA 8k status error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 72 | ERROR 50-72: SUx, FPGA 8k done error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 73 | ERROR 50-73: SUx, FPGA 10k status error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 74 | ERROR 50-74: SUx, FPGA 10k done error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 75 | ERROR 40-75: CBx, FPGA CB status error | 0x4B008 | 1 | 0xB | sem chamada com imediato (nao achei) |
| 76 | ERROR 40-76: CBx, FPGA CB done error | 0x4B008 | 1 | 0xB | 0x44DE8@44F3C (hsu) |
| 77 | ERROR 50-77: SUx, FPGA 6k status error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 78 | ERROR 50-78: SUx, FPGA 6k done error | 0x4B007 | 1 | 0xA | 0x44B74@44BAA (hsu) |
| 79 | ERROR 50-79: SUx, FPGA 20k status error | 0x4B007 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 80 | ERROR 50-80: SUx, FPGA 20k done error | 0x4B007 | 1 | 0xA | 0x44D44@44D78 (hsu) |
| 81 | ERROR 50-81: SUx, FPGA03 function error | 0x4B007 | 1 | 0xA | 0x5ED3C@5EF13/5EF8D (hts); 0x5F474@5F503/5F52C (hts) |
| 82 | ERROR 60-82: IMx, USB chip error | 0x4B00B | 1 | 0xD | 0xB5B0C@B5BC4/B5C24 (IM: sci/isi/ifi/prg/hsp); 0xB5E0C@B5F8C/B5FE0 (IM: sci/isi/ifi/prg/hsp) |
| 83 | ERROR 60-83: IMx, wrong board version installed | 0x4B00B | 1 | 0xD | sem chamada com imediato (nao achei) |
| 84 | ERROR 40-84: CBx, Camera cables misplaced | 0x4B008 | 1 | 0xA | sem chamada com imediato (nao achei) |
| 85 | ERROR 60-85: IMx, 1394 chip error | 0x4B00B | 1 | 0xD | 0xB73EC@B7432 (IM: sci/isi/ifi/prg/hsp); 0xB7450@B7488/B74B6 (IM: sci/isi/ifi/prg/hsp) |
| 86 | ERROR 70-86: MDAx, Unable to communicate with board | 0x4B00F | 1 | 0xE | 0x716AC@717C9/718B8 (hpc) |
| 87 | ERROR 70-87: MDAx, Failure on ATAC movement | 0x4B00F | 1 | 0xE | sem chamada com imediato (nao achei) |
| 88 | ERROR 50-88: SUx, HW identification error | 0x4B007 | 1 | 0xA | 0x37818@37A7A (mml) |
| 89 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 90 | ERROR 50-90: SUx, Sector in writeable area of FLASH locked | 0x4B003 | 1 | 0xA | 0x5DCCC@5DD2E (flash id/leitura) |
| 91 | ERROR 50-91: SUx, Parameter block erasure failed | 0x4B003 | 1 | 0xA | 0x40B78@40C9C (dfs); 0x42078@420E7 (dfs) |
| 92 | ERROR 50-92: SUx, Parameter block write failed | 0x4B003 | 1 | 0xA | 0x40B78@40DF1/40DD5 (dfs); 0x41068@41492 (dfs); 0x41508@41676 (dfs) |
| 93 | ERROR 50-93: SUx, Profile block erasure failed | 0x4B003 | 1 | 0xA | 0x41068@41100 (dfs) |
| 94 | ERROR 50-94: SUx, Profile block write failed | 0x4B003 | 1 | 0xA | 0x41508@416AD (dfs); 0x41068@412B8/413A8 (dfs) |
| 95 | ERROR 50-95: SUx, Flash block erasure failed | 0x4B003 | 1 | 0xA | 0x42078@4215C/421AC (dfs); 0x41068@41183 (dfs) |
| 96 | ERROR 50-96: SUx, Flash block write failed | 0x4B003 | 1 | 0xA | 0x421C8@422B6 (dfs) |
| 97 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 98 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 99 | ERROR 50-99: SUx, Unknown flash device type | 0x4B007 | 1 | 0xA | 0x4029C@404A8/40537 (dfs); 0x416D8@41752 (dfs); 0x419E8@41A62 (dfs); 0x41CF8@41D72 (dfs) |
| 100 | ERROR 50-100: pad task creation failed | 0x4A010 | 1 | 0x3 | 0x5A80C@5A86B (pto/pad) |
| 101 | ERROR 50-101: pcd task creation failed | 0x4A010 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 102 | ERROR 50-102: pbl task creation failed | 0x4A010 | 1 | 0x3 | 0x45D3C@45DA7 (pbl) |
| 103 | ERROR 50-103: err task creation failed | 0x4A010 | 1 | 0x3 | 0x209F8@20B0D (err); 0x20BA8@20C5E/20CC1 (err) |
| 104 | ERROR 50-104: pio task creation failed | 0x4A010 | 1 | 0x3 | 0x34BC8@34C5B (pio) |
| 105 | ERROR 50-105: pop task creation failed | 0x4A010 | 1 | 0x3 | 0x57AFC@57D61 (pop) |
| 106 | ERROR 50-106: psn task creation failed | 0x4A010 | 1 | 0x3 | 0x52CEC@52D79 (psn) |
| 107 | ERROR 50-107: psc task creation failed | 0x4A010 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 108 | ERROR 50-108: psi task creation failed | 0x4A010 | 1 | 0x3 | 0xAED3C@AEEB2 (IM: pus/psi/pfi/dus/dfi) |
| 109 | ERROR 50-109: psp task creation failed | 0x4A010 | 1 | 0x3 | 0x2AE68@2AFE1 (psp) |
| 110 | ERROR 50-110: pts task creation failed | 0x4A010 | 1 | 0x3 | 0x5564C@556D4 (pts) |
| 111 | ERROR 50-111: pto task creation failed | 0x4A010 | 1 | 0x3 | 0x5A51C@5A56F (pto/pad) |
| 112 | ERROR 50-112: mbPad creation failed | 0x4A010 | 1 | 0x3 | 0x5A94C@5A98E (pto/pad) |
| 113 | ERROR 50-113: mbPbl creation failed | 0x4A010 | 1 | 0x3 | 0x45D3C@45D5D (pbl) |
| 114 | ERROR 50-114: mbPcd creation failed | 0x4A010 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 115 | ERROR 50-115: mbPio creation failed | 0x4A010 | 1 | 0x3 | 0x34BC8@34C08 (pio) |
| 116 | ERROR 50-116: mbPsi creation failed | 0x4A010 | 1 | 0x3 | 0xAB12C@AB1B0 (IM: pus/psi/pfi/dus/dfi); 0xAD3AC@AD4B0 (IM: pus/psi/pfi/dus/dfi); 0xAED3C@AEE64 (IM: pus/psi/pfi/dus/dfi); 0xB1A7C@B1BF9 (IM: pus/psi/pfi/dus/dfi) |
| 117 | ERROR 50-117: mbPsp creation failed | 0x4A010 | 1 | 0x3 | 0x2AC68@2ACC5 (psp) |
| 118 | ERROR 50-118: mbPts creation failed | 0x4A010 | 1 | 0x3 | 0x555BC@55613 (pts) |
| 119 | ERROR 50-119: mbPio pending | 0x4A010 | 1 | 0x3 | 0x35FC8@3615C (pio) |
| 120 | ERROR 50-120: hmm out of memory | 0x4A012 | 1 | 0x3 | 0x20BA8@20BEE (err) |
| 121 | ERROR 50-121: hmm un-allocated memory block | 0x4A012 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 122 | ERROR 50-122: pop request failed, position unknown | 0x4A012 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 123 | ERROR 50-123: pop request failed, invalid command | 0x4A012 | 1 | 0x3 | 0x58690@58DA3 (pop) |
| 124 | ERROR 50-124: pio event | 0x4A012 | 1 | 0x3 | 0x35FC8@36132 (pio) |
| 125 | ERROR 50-125: psi event | 0x4A012 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 126 | ERROR 50-126: pcd event | 0x4A012 | 1 | 0x3 | 0x755F0@756E8 (pcd) |
| 127 | ERROR 50-127: psc event | 0x4A012 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 128 | ERROR 50-128: psi message event | 0x4A012 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 129 | SCSI bus error | 0x00000 | 0 | 0x0 | 0xB157C@B15D2 (IM: pus/psi/pfi/dus/dfi) |
| 130 | ERROR 50-130: semPsp posted more than once | 0x4A012 | 1 | 0x3 | 0x2AE68@2AEE0 (psp) |
| 131 | ERROR 50-131: psp received unknown mail | 0x4A012 | 1 | 0x3 | 0x2BBB8@2BCAE (psp); 0x2C7E8@2C882 (psp); 0x2C898@2CBCB (psp) |
| 132 | ERROR 50-132: mrsErrorTbl missing entry | 0x4A012 | 1 | 0x3 | 0x5474C@54787 (sns/pos/mrs) |
| 133 | ERROR 50-133: unknown reboot command | 0x4A012 | 1 | 0x3 | 0x42478@4259E (ini) |
| 134 | ERROR 40-134: Unable to basic calibrate | 0x49130 | 1 | 0x3 | 0x2F9D8@30952/30905 (psp); 0x5ACFC@5B52A/5B5AE (pto/pad) |
| 135 | ERROR 40-135: Unable to calibrate analog offset | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 136 | ERROR 40-136: Unable to calibrate analog gain | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 137 | ERROR 40-137: Unable to calibrate pixel offset | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 138 | ERROR 40-138: Timed-out on calibrating analog part | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 139 | ERROR 40-139: An IT8 white patch was 0 | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 140 | ERROR 30-140: Correction of Camera A failed | 0x00000 | 1 | 0x4 | sem chamada com imediato (nao achei) |
| 141 | ERROR 30-141: Correction of Camera B failed | 0x00000 | 1 | 0x5 | sem chamada com imediato (nao achei) |
| 142 | ERROR 30-142: Correction of Camera C failed | 0x00000 | 1 | 0x6 | sem chamada com imediato (nao achei) |
| 143 | ERROR 30-143: Correction of Camera D failed | 0x00000 | 1 | 0x7 | sem chamada com imediato (nao achei) |
| 144 | ERROR 32-144: Stitching of Camera A/B failed | 0x00000 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 145 | ERROR 32-145: Stitching of Camera B/C failed | 0x00000 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 146 | ERROR 32-146: Stitching of Camera C/D failed | 0x00000 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 147 | ERROR 08-147: Invalid Scanner ID Switch setting | 0x4B000 | 1 | 0xC | 0x377CC@377E2 (mml); 0x60A6C@60D4C (hts) |
| 148 | Invalid or no smart card detected | 0x00000 | 1 | 0x0 | 0x37818@378A8 (mml) |
| 149 | ERROR 08-149: Invalid Smart Card for this scanner type | 0x4A014 | 1 | 0xF | 0x37818@37A95 (mml) |
| 150 | Invalid SCSI command | 0x52000 | 0 | 0x0 | 0x2B568@2B753 (psp); 0x2BF98@2BFDD (psp) |
| 151 | Invalid value in SCSI CDB | 0x52400 | 0 | 0x0 | 0x32688@32C73/32F14 (psp); 0x2B568@2B82C/2B8BB (psp); 0x2C408@2C504 (psp); 0x2C518@2C7AC (psp); +4 func |
| 152 | Invalid SCSI parameter list length | 0x51A00 | 0 | 0x0 | 0x2F608@2F6E7 (psp); 0x30C88@30FB3 (psp); 0x30FC8@31CEB (psp) |
| 153 | Invalid SCSI parameter field | 0x52600 | 0 | 0x0 | sem chamada com imediato (nao achei) |
| 154 | Unsupported SCSI parameter | 0x52601 | 0 | 0x0 | 0x30FC8@314CD (psp) |
| 155 | Invalid SCSI parameter value | 0x52602 | 0 | 0x0 | 0x2F9D8@2FC30/2FEBD (psp); 0x30C88@30DD0/30F59 (psp); 0x331AC@3326A (psp); 0x2DF28@2E834 (psp); +3 func |
| 156 | SCSI command sequence error | 0x22C00 | 0 | 0x0 | 0x2C898@2CABA/2C934 (psp); 0x2F608@2F984/2F73D (psp); 0x3D4D8@3D54D (mml); 0x2C138@2C1EC (psp); +3 func |
| 157 | SCSI time-out | 0x2A003 | 0 | 0x0 | 0x2F608@2F8D4 (psp); 0x2F9D8@2FE2B (psp); 0xB045C@B048F (IM: pus/psi/pfi/dus/dfi) |
| 158 | SCSI command failed; user keyboard action | 0x03A81 | 0 | 0x0 | 0x2C898@2CADC (psp) |
| 159 | ERROR 10-159: Paper jammed | 0x03A84 | 0 | 0x0 | 0x35608@35632 (pio) |
| 160 | SCSI command failed; not in test mode | 0x2A000 | 0 | 0x0 | 0x30C88@30E9B (psp); 0x32688@32760/32800 (psp) |
| 161 | SCSI command failed; in test mode | 0x2A001 | 0 | 0x0 | sem chamada com imediato (nao achei) |
| 162 | SCSI command failed; initializing | 0x22900 | 0 | 0x0 | 0x2BF98@2C07C (psp); 0x2C518@2C5D1 (psp); 0x2C898@2C8CC (psp); 0x2F9D8@2FAA1 (psp); +1 func |
| 163 | SCSI command failed; warming up | 0x22900 | 0 | 0x0 | 0x2F608@2F70F (psp) |
| 164 | Cannot move backward due to extended thickness | 0x03A85 | 0 | 0x0 | 0x57AFC@57CE6 (pop); 0x5917C@591CF (pop) |
| 165 | SCSI command failed; basic calibration in progress | 0x03A86 | 0 | 0x0 | sem chamada com imediato (nao achei) |
| 166 | Invalid firmware CRC | 0x40C00 | 0 | 0x2 | sem chamada com imediato (nao achei) |
| 167 | SCSI command failed; in power down mode | 0x4A015 | 0 | 0x0 | 0x2F608@2F769 (psp) |
| 168 | Invalid identify message | 0x53D00 | 0 | 0x0 | 0x2B568@2B5EF (psp) |
| 169 | Logical unit not supported | 0x52500 | 0 | 0x0 | 0x2B568@2B681 (psp) |
| 170 | ERROR 40-170: Camera A, Unable to calibrate analog offset | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 171 | ERROR 40-171: Camera B, Unable to calibrate analog offset | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 172 | ERROR 40-172: Camera C, Unable to calibrate analog offset | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 173 | ERROR 40-173: Camera D, Unable to calibrate analog offset | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 174 | ERROR 40-174: Camera A, Unable to calibrate analog gain | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 175 | ERROR 40-175: Camera B, Unable to calibrate analog gain | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 176 | ERROR 40-176: Camera C, Unable to calibrate analog gain | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 177 | ERROR 40-177: Camera D, Unable to calibrate analog gain | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 178 | ERROR 40-178: Camera A, Unable to calibrate pixel offset | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 179 | ERROR 40-179: Camera B, Unable to calibrate pixel offset | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 180 | ERROR 40-180: Camera C, Unable to calibrate pixel offset | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 181 | ERROR 40-181: Camera D, Unable to calibrate pixel offset | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 182 | ERROR 40-182: Camera A, Timed-out, calibrating analog part | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 183 | ERROR 40-183: Camera B, Timed-out, calibrating analog part | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 184 | ERROR 40-184: Camera C, Timed-out, calibrating analog part | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 185 | ERROR 40-185: Camera D, Timed-out, calibrating analog part | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 186 | ERROR 40-186: Camera A, Unable to calibrate ext. DAC | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 187 | ERROR 40-187: Camera B, Unable to calibrate ext. DAC | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 188 | ERROR 40-188: Camera C, Unable to calibrate ext. DAC | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 189 | ERROR 40-189: Camera D, Unable to calibrate ext. DAC | 0x49130 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 190 | ERROR 50-190: pbl received invalid mail | 0x4A012 | 1 | 0x3 | 0x45DCC@45E2C (pbl) |
| 191 | ERROR 50-191: mbPss creation failed | 0x4A010 | 1 | 0x3 | 0x33518@3356A (pss) |
| 192 | ERROR 50-192: pss task creation failed | 0x4A010 | 1 | 0x3 | 0x33518@335D9 (pss) |
| 193 | ERROR 50-193: mbPss pending | 0x4A010 | 1 | 0x3 | 0x34588@346FA (pss) |
| 194 | ERROR 50-194: pss event | 0x4A012 | 1 | 0x3 | 0x34588@346CD (pss) |
| 195 | ERROR 50-195: stitch write failed | 0x4A012 | 1 | 0x3 | 0xA17CC@A1915 (ccd/dcd) |
| 196 | ERROR 50-196: pmb validation failed | 0x4A012 | 1 | 0x3 | 0x40A48@40AC3 (dfs) |
| 197 | ERROR 50-197: pointer out of range | 0x4A012 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 198 | ERROR 50-198: unknown camera board | 0x4A012 | 1 | 0x3 | 0xA801C@A841C (camera board); 0x7B6FC@7B8E1 (ccd/dcd); 0x7B9AC@7BA16 (ccd/dcd); 0x80199@80199 (ccd/dcd); +8 func |
| 199 | ERROR 50-199: unknown SUx/CCD combination | 0x4A012 | 1 | 0x3 | 0x9EFBC@9F1DB (ccd/dcd) |
| 200 | ERROR 50-200: invalid timeout task | 0x4A012 | 1 | 0x3 | 0x5A48C@5A4D5 (pto/pad) |
| 201 | ERROR 50-201: invalid data length | 0x4A012 | 1 | 0x3 | 0x2B568@2BA01 (psp) |
| 202 | ERROR 50-202: semPsp already owned by this SCSI unit | 0x4A012 | 1 | 0x3 | 0x2AE68@2AE9C (psp) |
| 203 | ERROR 50-203: semPsp not released | 0x4A012 | 1 | 0x3 | 0x2AE68@2AF12 (psp) |
| 204 | ERROR 50-204: new failed, out of memory | 0x4A012 | 1 | 0x3 | 0x444A4@444A7 (hsu); 0x4D9DC@4DA98 (console); 0x540DC@54196 (sns/pos/mrs); 0x54E80@54EF1 (sci); +20 func |
| 205 | ERROR 50-206: Light profile flash space overrun | 0x4A012 | 1 | 0x3 | 0x3BF28@3C128/3C219 (mml) |
| 206 | ERROR 50-207: pkb task creation failed | 0x4A010 | 1 | 0x3 | 0x29A98@29B1C (pkb) |
| 207 | ERROR 08-208: Keyboard check failed | 0x4A010 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 208 | ERROR 50-209: ppw task creation failed | 0x4A010 | 1 | 0x3 | 0x5065C@507A9 (ppw) |
| 209 | ERROR 50-210: mbPpw creation failed | 0x4A010 | 1 | 0x3 | 0x5065C@50756 (ppw) |
| 210 | ERROR 50-211: pus task creation failed | 0x4A010 | 1 | 0x3 | 0xAB12C@AB201 (IM: pus/psi/pfi/dus/dfi); 0xAD3AC@AD4FF (IM: pus/psi/pfi/dus/dfi) |
| 211 | ERROR 50-212: mbPus creation failed | 0x4A010 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 212 | ERROR 50-213: pus event | 0x4A012 | 1 | 0x3 | 0xACF0C@AD222 (IM: pus/psi/pfi/dus/dfi) |
| 213 | ERROR 50-214: psp task delete failed | 0x4A010 | 1 | 0x3 | 0x2AC68@2AD19 (psp); 0x2AE68@2AF8D (psp); 0x2B128@2B179 (psp); 0x2B188@2B209 (psp); +15 func |
| 214 | ERROR 50-215: pfi task creation failed | 0x4A010 | 1 | 0x3 | 0xB1A7C@B1C5E (IM: pus/psi/pfi/dus/dfi) |
| 215 | ERROR 50-216: mbPfi creation failed | 0x4A010 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 216 | ERROR 50-217: pfi event | 0x4A012 | 0 | 0x0 | sem chamada com imediato (nao achei) |
| 217 | Reject bin full or not open | 0x03A87 | 0 | 0x0 | sem chamada com imediato (nao achei) |
| 218 | ERROR 70-219: Fan error | 0x4B00C | 1 | 0x3 | 0x5D6CC@5D736/5D7F3 (smart card / scanner type); 0x5D95C@5D9C6/5DA83 (smart card / scanner type) |
| 219 | ERROR 08-220: Lamp cartridge detached | 0x4B00D | 1 | 0x3 | 0x5D6CC@5D897 (smart card / scanner type); 0x5D95C@5DB27 (smart card / scanner type) |
| 220 | ERROR 70-221: LMx, board error | 0x4B00E | 1 | 0x3 | 0x42E60@43033 (ini) |
| 221 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 222 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 223 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 224 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 225 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 226 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 227 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 228 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 229 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 230 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 231 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 232 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 233 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 234 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 235 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 236 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 237 | TBD | 0x00000 | 0 | 0x0 | (reservado/TBD) |
| 238 | Smart card has been changed/removed | 0x00000 | 1 | 0x0 | 0x386D8@3871E (mml) |
| 239 | ERROR 30-240: Correction of Camera A failed | 0x00000 | 1 | 0x4 | sem chamada com imediato (nao achei) |
| 240 | ERROR 30-241: Correction of Camera B failed | 0x00000 | 1 | 0x5 | sem chamada com imediato (nao achei) |
| 241 | ERROR 30-242: Correction of Camera C failed | 0x00000 | 1 | 0x6 | sem chamada com imediato (nao achei) |
| 242 | ERROR 30-243: Correction of Camera D failed | 0x00000 | 1 | 0x7 | sem chamada com imediato (nao achei) |
| 243 | ERROR 32-244: Stitching of Camera A/B failed | 0x00000 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 244 | ERROR 32-245: Stitching of Camera B/C failed | 0x00000 | 1 | 0x3 | sem chamada com imediato (nao achei) |
| 245 | ERROR 32-246: Stitching of Camera C/D failed | 0x00000 | 1 | 0x3 | sem chamada com imediato (nao achei) |

## 3. Chamadores com indice variavel (nao resolvidos)

| funcao (HEX) | modulo (faixa) | n | provavel faixa (DEDUCAO) |
|---|---|---|---|
| 0x209F8 | err (console/printf/erro/SIO) | 1 |  |
| 0x215F8 | err (console/printf/erro/SIO) | 1 |  |
| 0x34588 | pss (supervisor de estado) | 1 |  |
| 0x35FC8 | pio (E/S de original) | 1 |  |
| 0x3812C | mml (parametros/perfis/calibracao) | 1 | mml |
| 0x4F5FC | console (handlers de comando) | 1 | set err (N digitado) |
| 0x5E02C | hts (testes de SU/FPGA) | 4 | SUx/FPGA registradores (17..28) |
| 0x5E56C | hts (testes de SU/FPGA) | 4 | SUx registradores |
| 0x60A6C | hts (testes de SU/FPGA) | 1 | FPGA CB 75/76 |
| 0x6120C | hts (testes de RAM: AMP/LINE/CNTL/LIN/GAMMA/INDEX) | 8 | AMP RAM 39..42 (por camera; visto push [ebp+ecx*4-0x30] em 0x61533) |
| 0x62B34 | hts (testes de RAM: AMP/LINE/CNTL/LIN/GAMMA/INDEX) | 2 | LINE RAM 43..50 |
| 0x631BC | hts (testes de RAM: AMP/LINE/CNTL/LIN/GAMMA/INDEX) | 1 | LINE RAM |
| 0x6363C | hts (testes de RAM: AMP/LINE/CNTL/LIN/GAMMA/INDEX) | 1 | LINE RAM |
| 0x6391C | hts (testes de RAM: AMP/LINE/CNTL/LIN/GAMMA/INDEX) | 3 | LINE RAM |
| 0x6400C | hts (testes de RAM: AMP/LINE/CNTL/LIN/GAMMA/INDEX) | 3 | LINE RAM 43..50 |
| 0x649E0 | hts (testes de RAM: AMP/LINE/CNTL/LIN/GAMMA/INDEX) | 2 | LINE RAM |
| 0x64F80 | hts (testes de RAM: AMP/LINE/CNTL/LIN/GAMMA/INDEX) | 8 | LINE RAM / dados |
| 0x753C4 | pcd (captura/double buffer) | 1 | pcd (buffers) |
| 0x755F0 | pcd (captura/double buffer) | 1 | pcd |
| 0x78094 | (osc/hq/SD RAM) | 1 | camera |
| 0x97298 | ccd/dcd (correcao de camera, AMP, light profile) | 5 |  |
| 0x9891C | ccd/dcd (correcao de camera, AMP, light profile) | 1 |  |
| 0x98A88 | ccd/dcd (correcao de camera, AMP, light profile) | 1 |  |
| 0x995C0 | ccd/dcd (correcao de camera, AMP, light profile) | 2 |  |
| 0x9B718 | ccd/dcd (correcao de camera, AMP, light profile) | 2 |  |
| 0xA2A4C | ccd/dcd (correcao de camera, AMP, light profile) | 4 |  |
| 0xA2C2C | ccd/dcd (correcao de camera, AMP, light profile) | 5 |  |
| 0xA2DD0 | ccd/dcd (correcao de camera, AMP, light profile) | 3 |  |
| 0xACF0C | IM: pus/psi/pfi/dus/dfi (USB/SCSI/1394) | 1 |  |
| 0xAFCAC | IM: pus/psi/pfi/dus/dfi (USB/SCSI/1394) | 2 |  |
| 0xB1150 | IM: pus/psi/pfi/dus/dfi (USB/SCSI/1394) | 1 |  |
| 0xB151C | IM: pus/psi/pfi/dus/dfi (USB/SCSI/1394) | 1 |  |
| 0xB26EC | IM: pus/psi/pfi/dus/dfi (USB/SCSI/1394) | 1 |  |
| 0xB30F0 | IM: pus/psi/pfi/dus/dfi (USB/SCSI/1394) | 2 |  |
| 0xB649C | IM: sci/isi/ifi/prg/hsp (chips) | 3 | IM (sci) |
| 0xB6AAC | IM: sci/isi/ifi/prg/hsp (chips) | 2 | IM (prg) |

## 4. Observacoes para diagnostico

- Excecoes de CPU: idx 2..16 = "PROCESSOR EXCEPTION 0..14"; stubs em HEX 0x457BC..0x45CC3, um por vetor, cada um chama setError(2+vetor). FATO (chamadas em 0x457D3 e 0x45A13..0x45CC3 com idx 2..16).
- Falha de criacao de tarefa/mailbox: idx 100..119, 191..193, 206..216 (ver modulos.md); cada `createTask` (HEX 0x2AA88) / `createMbox` (HEX 0x2A698) tem seu setError logo apos.
- "SCSI ..." (idx 150..169): sense devolvido ao host, flag=0 (nao entram na lista ativa); levantados nas rotinas psp (HEX 0x2B568, 0x2BBB8, 0x2C898, 0x2F608, 0x2F9D8, 0x30FC8...).
- idx 213 ("pus event") aparece em dezenas de lugares como `errorf(213, fmt, os_err)` apos chamada de OS que retorna erro (ex.: 0x2B624 compara retorno de 0x2A138 com 0x2A). DEDUCAO: texto generico, nao especifico do modulo pus.
- Entradas TBD (idx 89, 97, 98, 221..237): reservadas, sem texto util.
- Pares duplicados "Correction of Camera A..D failed"/"Stitching ... failed": idx 140..146 e 239..245. NAO verifiquei qual par cada rotina usa.
