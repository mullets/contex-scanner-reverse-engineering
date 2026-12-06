# 59 — Lista de erros pelo console J12 e significado dos códigos do firmware 6G

Data: 06/dez/2026. Só leitura (firmware em /home/claude/fw e manual local). Nada foi gravado no repositório.
Rótulos: **FATO** = visto no código ou no manual, com endereço/página. **DEDUÇÃO** = conclusão minha. **NÃO VERIFICADO**.
Endereços "HEX" seguem a convenção de `analysis/pt-BR-raw/erros.md` (offset no arquivo = HEX − 0x20000).

## Resumo

1. A tabela completa dos 246 erros já está em `analysis/pt-BR-raw/erros.md`. Este relatório não a repete. Ele acrescenta o **formato exato** da saída, as **armadilhas de número** e um resumo por família, já com a ação que o manual manda fazer.
2. Comando para ver os erros ativos: `show errors`. Ele só lê. Se não houver erro ativo, a resposta é "No errors detected".
3. Cada erro também é **impresso sozinho no console na hora em que acontece**. Então a fase "só escutar" do boot já captura os erros, sem digitar nada.
4. Armadilha: o número do texto ("50-206") **não é** o índice interno a partir do erro 205. E o `set err N` usa o índice. Não usar `set err`.
5. Novo: no boot, em certas condições, o firmware **recarrega até 16 erros antigos** guardados na flash ("Setting old errors:"). Um erro na lista pode ser antigo.

## Achados

### A. Como obter a lista pelo console

| Comando | O que faz | Risco | Base |
|---|---|---|---|
| (só escutar o boot) | Cada `setError` imprime o texto do erro no console na hora | nenhum | FATO: HEX 0x21508 chama a impressão 0x20D88 (`erros.md` §1) |
| `show errors` | Lista só os erros **ativos** | só leitura | FATO: 0x46CDC → 0x21388 |
| `show status` | Inclui "Adjust errors: %02Xh" e "Stitch errors: %02Xh" | só leitura | FATO: strings em RAM 0x12E6C e 0x12E54 |
| `show saferam` | Contadores de vida, inclusive de erros e de boots | só leitura | FATO (`console.md`, cmd 80) |
| `show error list` | Imprime o catálogo dos 246 textos (não diz o que está ativo) | só leitura, saída longa | FATO: 0x46D2C → 0x21428 |
| `set err N` | **Injeta** o erro N | **NÃO USAR**: pode gravar na flash | FATO: 0x4F5FC; `j12-console/02` §2 |
| `selftest`, `erase parameter blocks` | Gravam SafeRam/flash | **NÃO USAR** | `j12-console/02` (lista proibida) |

**Formato de `show errors`** (FATO, desmontagem de HEX 0x21388–0x21418; strings conferidas no arquivo):
- Nenhum erro ativo: imprime `\nNo errors detected` (RAM 0xA678).
- Para cada erro ativo, em ordem de índice:
  - se o texto começa com "ERROR" (compara 5 letras com a string em RAM 0xA69C = "ERROR"), imprime uma quebra de linha e o texto. Exemplo: `ERROR 60-85: IMx, 1394 chip error`.
  - se não começa, imprime `\nERROR %d: ` com o **índice** da tabela, e depois o texto. Exemplo: `ERROR 148: Invalid or no smart card detected`.
- Antes disso o console ecoa o comando e manda " OK!" (`j12-console/02`, linha 74, DEDUÇÃO montada do código).

**Lista para o PC (SCANtest/WIDEsystem)** (FATO, HEX 0x20F98): para cada erro ativo, o firmware monta um bloco de 0x40 bytes: 2 bytes com o **índice** e até 62 bytes de texto. Sem erros, devolve zeros. DEDUÇÃO: é daí que o SCANtest 6 tira o "Error Code Number e a descrição" citados no manual (FSG 7.3.2).

### B. Armadilhas de número

- **FATO** (`erros.md` §1, conferido pela tabela): até o índice 204, o número do texto é igual ao índice. De 205 a 237 o texto está **1 à frente** (índice 205 = "50-206"). De 239 a 245, **2 à frente** (índice 239 = "30-240").
- **DEDUÇÃO**: ao anotar, copie sempre o **texto inteiro** ("ERROR 08-220 ..."), não só o número. Se aparecer "ERROR 148:" sem hífen, é índice (texto sem prefixo).
- **FATO**: há dois conjuntos para câmera: 30-140..143 / 32-144..146 (canais de cor) e 30-240..243 / 32-244..246 (canal P&B). O manual diz isso (FSG 7.4, p. impressa 152-153).

### C. Erros antigos recarregados no boot (novo)

- **FATO** (HEX 0x38276–0x382F0): se a função 0x3DCD8 devolve 1, o boot compara uma lista de 16 posições guardada no bloco de parâmetros (deslocamento +0x3C a +0x78 da estrutura em `[0x102B4]`) com a cópia em `[0x4913C]`. Se forem diferentes, imprime "Setting old errors:" e chama `setError` para cada posição até achar uma igual.
- **FATO** (relatório 14 e `j12-console/02` §2): 0x3DCD8 devolve 1 quando o bit 7 da chave SCSI `[0x49394]` é 0, ou em modo de teste, ou em modo 5 (CONTINUOS_SELF_TEST).
- **DEDUÇÃO**: nesse modo, um erro de semanas atrás pode voltar a aparecer como "ativo" sem que o defeito exista hoje. Se o log do boot mostrar "Setting old errors:", os erros logo abaixo são **históricos**, não prova do defeito atual.
- NÃO VERIFICADO: se essa condição vale neste aparelho, e o significado exato das duas cópias.

### D. Significado por família (firmware + manual)

Ação = o que o manual Contex FSG/MTM/001 manda fazer (seção 7.4, páginas impressas 152-154; no ManualsLib, cerca de p.156-158: https://www.manualslib.com/manual/1216078/Contex-Cougar-36.html?page=156).
LED = combinação do painel (FSG 7.3.1). Ela bate com o campo "msg" da tabela (`analysis/links/04` §5: 4..7 = câmera A-D, 0xA = SUx, 0xB = CB, 0xD = IM).

| Família | Índices / códigos | O que é | LED no painel | Ação do manual |
|---|---|---|---|---|
| 08 | 08-147 | Chave de ID inválida | Ready 3x | Conferir a chave de ID |
| 08 | 08-149, "148" (sem prefixo), "238" | Smart card inválido, ausente ou trocado | Ready 5x | Conferir o cartão |
| 08 | 08-208 | Falha no teclado do painel | — | — |
| 08 | **08-220** | **Cartucho da lâmpada solto** | — | Reencaixar o cartucho (no Hawk, relatório 15) |
| 10 | 10-159 | Papel enroscado (status, não fica latcheado) | — | — |
| 30 | 30-140..143, 30-240..243 | Correção do perfil de luz da câmera A-D falhou (mais de 200 pixels seguidos ou 1500 no total sem atingir o branco) | Wait 1x..4x | Limpar vidro e fundo branco; SCANtest 6 teste 9; lâmpada acesa?; apagar blocos de parâmetros; placa CBE/CBF |
| 32 | 32-144..146, 32-244..246 | Costura (stitching) entre câmeras falhou | — | Limpar; teste 9; ajuste de câmera; trocar SUC |
| 40 | 40-35..38 | Câmera A-D não encontrada | Ready 2x | Lâmpada acesa?; teste 7; cabos encaixados e não trocados; tensões; trocar CBE/CBF |
| 40 | 40-39..50 | RAM da câmera (AMP, linha par/ímpar) | Ready 2x | idem |
| 40 | 40-75/76, 40-84 | FPGA da placa de câmera; cabos de câmera trocados | Ready 2x | idem |
| 40 | 40-134..139, 40-170..189 | Calibração analógica (offset, ganho, DAC, tempo esgotado, patch IT8 = 0) | — | Teste 7; teste 9; apagar blocos; Scanner Maintenance; lâmpada; CBE/CBF |
| 50 | 50-17..28, 50-51..81, 50-88, 50-90..99 | Placa SUC: registradores, FPGAs, RAMs, LUTs, flash, ID de hardware | Ready 1x | Teste 7; conectores; tensões; trocar SUC |
| 50 | 50-100..217 | Erros de software (criação de tarefa, falta de memória, mensagem inválida) | Ready 1x (DEDUÇÃO: msg 3, não verificado) | Atualizar firmware; apagar blocos; Scanner Maintenance |
| 50 | **50-204** | **"new failed, out of memory"**: faltou memória numa alocação. Levantado em mais de 20 funções | — | idem (família firmware) |
| 60 | 60-29..34 | Chips SCSI 0/1 da placa de interface | Ready 4x | Teste 7; tensões da IMB/IMD; trocar placa |
| 60 | 60-82 / 60-83 / **60-85** | Chip USB / versão errada da placa IM / **chip 1394** | Ready 4x | idem |
| 70 | 70-86, 70-87 | Placa MDA (alimentador automático) | — | Teste 7; tensões; sensores ATAC |
| 70 | 70-219 / 70-221 | Ventilador / placa LM | — | — |
| CPU | "2".."16" (sem prefixo) | Exceção do processador 0..14 (divisão por zero, page fault etc.) | — | DEDUÇÃO: falha de software ou de RAM/alimentação |
| SCSI | "150".."169" (sem prefixo) | Respostas de protocolo ao PC; não entram na lista ativa (flag 0) | — | Não indicam defeito de placa |

Fonte da tabela: textos e índices de `analysis/pt-BR-raw/erros.md` §2 (FATO); ações do manual local `/home/claude/agents/placa/man.txt`, seções 7.3–7.4 (FATO, arquivo do fabricante, não publicar).

### E. Ligação com os defeitos da CAMP

- **DEDUÇÃO (Código 10)**: se o chip 1394 falhar no autoteste, aparece **60-85** e Ready 4x. Se o boot não mostrar 60-85, o chip TSB43AA82 passou no teste interno, e o Código 10 fica do lado do cabo, do PC ou da pilha do Windows (bate com o iMac TI reconhecendo).
- **DEDUÇÃO (partida)**: quando a partida falha, pode não haver erro nenhum (a CPU nem chega ao console). Se houver texto, os mais reveladores seriam exceções de CPU ("ERROR 10: PROCESSOR EXCEPTION 8...") ou 50-1xx/50-204, que apontariam RAM ou alimentação instável, e não uma placa específica.
- **FATO** (relatório 15): o 30-141 do scan-dump é artefato. Só um `show errors` no console, com o scanner ligado, vale como prova.

## O que isso muda para a CAMP

1. Na bancada, **gravar o boot inteiro** (fase "só escutar") antes de digitar qualquer coisa. Os erros aparecem sozinhos. Procurar linhas "ERROR" e "Setting old errors:".
2. Depois, digitar só `show errors` e `show status`. Copiar o texto completo de cada linha.
3. Conferir **60-85** (chip 1394) e **40-35..38** (câmeras). Ausência de 60-85 tira a placa de interface da lista de suspeitos do Código 10, pelo menos no teste interno.
4. Se vier "Setting old errors:", tratar os erros seguintes como histórico. Repetir o boot e ver se eles se repetem **sem** essa linha.
5. **Não usar** `set err`, `selftest` nem `erase parameter blocks` antes do backup duplo da flash.
6. Sugestão para o `j12_console.py`: destacar linhas que começam com "ERROR" ou "Setting old errors" e, quando vier "ERROR NNN:" sem hífen, avisar que o número é índice.

## Fontes

- Firmware 6G_1094 (arquivo do fabricante, **não publicar**): `/home/claude/fw/out/6G_1094.bin`. Rotinas: 0x21388 (`show errors`), 0x20F98 (lista para o PC), 0x21508 (setError), 0x38276–0x382F0 ("Setting old errors"). Strings: RAM 0xA678, 0xA690, 0xA69C, 0xDB18.
- `/home/claude/repo/analysis/pt-BR-raw/erros.md` (tabela completa) e `analysis/pt-BR-raw/console.md` (comandos).
- `/home/claude/repo/research/j12-console/02-comandos-e-protocolo.md` e `03-procedimento-de-bancada.md`.
- `/home/claude/repo/analysis/links/04-cameras-image-path.md` §5 (campo msg → LED).
- Manual Contex FSG/MTM/001, seções 7.3–7.4: local `/home/claude/agents/placa/man.txt` (não publicar); público no ManualsLib: https://www.manualslib.com/manual/1216078/Contex-Cougar-36.html?page=156
- Relatórios desta pasta: 13 (manuais), 14 (inicialização), 15 (erro de câmera), 19 (nenhuma fonte externa descreve o console).
