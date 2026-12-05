import sys,json,re,collections
sys.path.insert(0,'/home/claude/agents/mapa/work')
from errtab import rows,s
from modmap import modname
rb={int(k):v for k,v in json.load(open('raise_by.json')).items()}
out=[];A=out.append
A('# erros.md - tabela de erros do firmware 6G_1094 (HP Designjet 815mfp / Contex)\n')
A('Convencoes: HEX = endereco do mapa de arquivo (offset = HEX - 0x20000; VA = 0x400000 + HEX). FATO = visto no codigo/dados com endereco. DEDUCAO = inferencia minha.\n')
A('## 1. Mecanismo (FATOS, salvo marcacao)\n')
A('- Tabela `errorTable` em VA 0x4C32F4 (HEX 0xC32F4, offset 0xA32F4), 246 entradas de 20 bytes, fim em VA 0x4C462C. Confirmado pelo laco de `show error list` (HEX 0x21428: `add ebx,0x14 ... cmp ebx,0x4c462c`).')
A('- Layout da entrada (5 dwords): +0 ponteiro p/ texto (endereco de RAM, resolvido pelo mapa de registros de carga); +4 codigo "sense" de 3 bytes; +8 flag (1 = erro latcheado/reportavel, 0 = so status SCSI); +0x0C codigo de mensagem a postar; +0x10 sequencial (indice+1; na entrada 245 o campo contem 0x43fc08, dado adjacente - DEDUCAO: sem significado).')
A('- Flags de erros ativos: vetor de 246 dwords em RAM 0x22D28..0x23100 (HEX 0x20F68 testa "algum ativo"; 0x20F88 le um).')
A('- `setError(idx)` = HEX 0x21508: grava o sense (+4) em *[0x23310]; se flag(+8)==1 posta msg 8 na mailbox pss [0x47A88], seta RAM[0x22D28+idx*4]=1 e chama 0x3DCD8/0x3B448; posta o campo +0x0C na mailbox pbl [0x4D50C] e grava idx em [0x23200]; imprime o texto no console (0x20D88), com prefixo "\\nERROR %d: " se o texto nao comeca com "ERROR".')
A('- `errorf(idx, fmt, ...)` = HEX 0x215F8: chama setError(idx) e depois vsprintf+puts (buffer 0x22C28). 336 chamadas; `0x214F8(ptr)` define o destino do sense antes (par 214F8+215F8 muito frequente).')
A('- Console: `show errors` -> HEX 0x21388 (so ativos); `show error list` -> HEX 0x21428 (todos os 246 textos); `set err` -> HEX 0x4F5FC (injeta erro numero N digitado; chamada em 0x4F65B). Lista de erros p/ resposta SCSI: HEX 0x20F98 (0x40 bytes por erro ativo: 2 bytes numero + texto).')
A('- ATENCAO (FATO, comparar colunas): o numero impresso no texto ("ERROR 50-17") = indice da tabela ate o indice 204; a partir do 205 o numero do texto adianta (+1 em 205..237, +2 em 239..245). O prefixo "NN-" (08,10,30,32,40,50,60,70) parece codigo de unidade: 50=SUx (scan unit/FPGA/flash/firmware), 60=IMx (placa de interface), 40=CBx (placa de cameras/calibracao), 70=MDAx/LMx/ventilador, 30/32=correcao/stitch, 08=chave/cartao/teclado/lampada, 10=papel (DEDUCAO sobre o significado; nao vi tabela do prefixo no codigo).')
A('- Campo +0x0C (msg): valores 3 (geral/fatal), 0xA (SUx), 0xB (CBx), 0xD (IMx), 0xE (MDA/LM), 0xF, 0xC, 4..7 (correcao camera A..D), 0/1/2. DEDUCAO: codigo de mensagem para a tarefa pbl; nao verifiquei o consumidor.\n')
A('## 2. Tabela completa (indice = argumento de setError/errorf)\n')
A('"Levantado por" = `funcao@chamada` (HEX; funcao = inicio estimado por heuristica de padding, pode errar por algumas instrucoes) e modulo por faixa de endereco (DEDUCAO).\n')
A('| idx | texto | sense(+4) | flag | msg | Levantado por (HEX) |')
A('|---|---|---|---|---|---|')
for r in rows[:246]:
    idx,tp,f1,f2,f3,f4=r
    txt=s(tp) or '?'
    sites=rb.get(idx,[])
    g=collections.OrderedDict()
    for kind,a,f in sites: g.setdefault(f,[]).append(a)
    parts=[]
    for f,al in list(g.items())[:4]:
        parts.append('0x%X@%s (%s)'%(f,'/'.join('%X'%x for x in al[:2]),modname(f).split(' (')[0]))
    if len(g)>4: parts.append('+%d func'%(len(g)-4))
    if txt=='TBD': parts=['(reservado/TBD)']
    if not parts: parts=['sem chamada com imediato (nao achei)']
    A('| %d | %s | 0x%05X | %d | 0x%X | %s |'%(idx,txt.replace('|','/'),f1,f2,f3,'; '.join(parts)))
A('')
A('## 3. Chamadores com indice variavel (nao resolvidos)\n')
unk=collections.defaultdict(list)
for kind,a,f in rb.get(-1,[]): unk[f].append(a)
guess={0x5e02c:'SUx/FPGA registradores (17..28)',0x5e56c:'SUx registradores',0x6120c:'AMP RAM 39..42 (por camera; visto push [ebp+ecx*4-0x30] em 0x61533)',0x62b34:'LINE RAM 43..50',0x631bc:'LINE RAM',0x6363c:'LINE RAM',0x6391c:'LINE RAM',0x6400c:'LINE RAM 43..50',0x649e0:'LINE RAM',0x64f80:'LINE RAM / dados',0x753c4:'pcd (buffers)',0x755f0:'pcd',0x3812c:'mml',0x4f5fc:'set err (N digitado)',0xb649c:'IM (sci)',0xb6aac:'IM (prg)',0x78094:'camera',0x60a6c:'FPGA CB 75/76'}
A('| funcao (HEX) | modulo (faixa) | n | provavel faixa (DEDUCAO) |')
A('|---|---|---|---|')
for f,al in sorted(unk.items()):
    A('| 0x%X | %s | %d | %s |'%(f,modname(f),len(al),guess.get(f,'')))
A('')
A('## 4. Observacoes para diagnostico\n')
A('- Excecoes de CPU: idx 2..16 = "PROCESSOR EXCEPTION 0..14"; stubs em HEX 0x457BC..0x45CC3, um por vetor, cada um chama setError(2+vetor). FATO (chamadas em 0x457D3 e 0x45A13..0x45CC3 com idx 2..16).')
A('- Falha de criacao de tarefa/mailbox: idx 100..119, 191..193, 206..216 (ver modulos.md); cada `createTask` (HEX 0x2AA88) / `createMbox` (HEX 0x2A698) tem seu setError logo apos.')
A('- "SCSI ..." (idx 150..169): sense devolvido ao host, flag=0 (nao entram na lista ativa); levantados nas rotinas psp (HEX 0x2B568, 0x2BBB8, 0x2C898, 0x2F608, 0x2F9D8, 0x30FC8...).')
A('- idx 213 ("pus event") aparece em dezenas de lugares como `errorf(213, fmt, os_err)` apos chamada de OS que retorna erro (ex.: 0x2B624 compara retorno de 0x2A138 com 0x2A). DEDUCAO: texto generico, nao especifico do modulo pus.')
A('- Entradas TBD (idx 89, 97, 98, 221..237): reservadas, sem texto util.')
A('- Pares duplicados "Correction of Camera A..D failed"/"Stitching ... failed": idx 140..146 e 239..245. NAO verifiquei qual par cada rotina usa.')
open('/home/claude/agents/mapa/erros.md','w').write('\n'.join(out)+'\n')
print(len(out))
