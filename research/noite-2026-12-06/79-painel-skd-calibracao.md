# 79 — Painel SKD, chave de ID e perda da calibração

Pesquisa de 6/dez/2026. Só análise estática do firmware 6G_1094 (`/home/claude/fw/out/6G_1094.bin`, com `tools/links/fwq.py`). Endereços no formato HEX do `fwq.py` (deslocamento no arquivo = HEX − 0x20000). Aprofunda o item 2 do relatório 69.

## Resumo

1. **Confirmado**: numa partida a frio, se os 5 bits baixos da chave lida diferirem da guardada, o firmware grava valores padrão do PMB, põe os fios de stitching no padrão e grava a calibração na flash (0x37E12–0x37EAE).
2. **Sem o painel, o resultado depende só do nível elétrico de 3 bits da porta 0x280.** Das 4 leituras estáveis possíveis, só uma (0) é segura. As outras três (0x7F, 0x80, 0xFF) apagam a calibração.
3. O erro 147 **não** pula a comparação. Os dois caminhos do 147 seguem até ela. Só a chave 0 fica segura, porque é trocada pela guardada antes.
4. A gravação vem **depois** de o console já ter mostrado texto ("mml initializing", "Switches: KBD..."). Console mudo = nada gravado. Quando a mensagem aparece, já é tarde.
5. Regra: **nunca energizar a SUC sem o painel SKD original, bem encaixado.**

---

## Achados

### 1. De onde vem a chave de ID

- **FATO** (0x377C3 → 0x5434C → 0x296D8): a chave vem de 0x296D8, que chama 0x50D9C. O resultado é guardado em RAM 0x485CC.
- **FATO** (0x50D9C–0x50EDF): leitura serial de 19 bits. O clock sai pela porta 0x240 (bits 15 e 10). O dado entra pela porta 0x280, bit 3. Um bit só vira 1 se a linha estiver em nível alto. Os bits 7–14 formam a chave (8 bits). Os bits 15–18 formam a "revisão do teclado" (4 bits).
- **FATO** (0x296F9–0x29714): se a revisão for 1 ou 2, usa essa chave. Senão, chama a leitura alternativa 0x5122C.
- **FATO** (0x5122C–0x5134C): leitura alternativa por varredura de linhas. Seleciona a linha por 0x240 (rotina 0x5119C) e lê a porta 0x280. O bit 7 da chave = 1 se o bit 0 da porta estiver em **nível baixo**. Os bits 0–6 = 1 se o bit 5 da porta estiver em **nível baixo** (lido 7 vezes, uma por linha).
- **FATO** (0x5434C): só o byte baixo (a chave) é usado.

### 2. O que acontece com cada valor

- **FATO** (0x377CF–0x377E2): chave = 0 → erro 147 "Invalid Scanner ID Switch setting" (setError 0x93) → pula para 0x377FE → se houver PMB válido (0x40888), troca pela chave guardada (byte 0x12 do PMB) e escreve "Using stored KBD switch setting".
- **FATO** (0x377F3–0x377FC): chave ≠ 0 → lê o latch P2LTC (porta 0xF86A). Se os bits 0 e 1 estiverem em 1 (nem reinício quente, nem download), **usa o valor lido** e não olha a guardada. Só usa a guardada se um desses bits estiver em 0.
- **FATO** (0x37E12–0x37E27): compara `(lida XOR guardada) AND 0x1F`. Se der diferente de zero, segue para a gravação. Os bits 5–7 não contam.
- **FATO** (relatórios 57 e 69, log do console): a chave guardada deste scanner é 1Bh (5 bits baixos = 0x1B).
- **DEDUÇÃO** (sem painel, linhas paradas num nível):
  - Bit 3 parado em alto → revisão 0xF. Parado em baixo → revisão 0. Nos dois casos, vai para a leitura alternativa.
  - Na alternativa, os bits 0–6 saem todos iguais (o mesmo bit 5 lido 7 vezes). Então só há 4 resultados estáveis:

| Bit 0 da 0x280 | Bit 5 da 0x280 | Chave | 5 bits baixos | Resultado com guardada 1Bh |
|---|---|---|---|---|
| alto | alto | 0x00 | — | erro 147, usa a guardada. **Seguro** |
| baixo | alto | 0x80 | 0x00 | diferente → **apaga** |
| alto | baixo | 0x7F | 0x1F | diferente → **apaga** |
| baixo | baixo | 0xFF | 0x1F | diferente → **apaga** |

- **DEDUÇÃO**: só é seguro se a SUC tiver resistores de pull-up nessas linhas. Se as entradas ficarem soltas (CMOS sem pull-up), a leitura é ruído. Nesse caso, a leitura serial ainda pode dar revisão 1 ou 2 por acaso (2 em 16) e uma chave qualquer.
- **NÃO VERIFICADO**: se existem pull-ups nos bits 0, 3 e 5 da porta 0x280, e em qual pino do conector do painel eles chegam. Sem esquema, não dá para saber pelo firmware.
- **DEDUÇÃO**: painel de outro scanner (Hawk etc.), cabo com mau contato ou ruído na leitura também podem dar uma chave errada, com o mesmo efeito.

### 3. Quando a chave lida é usada (P2LTC)

- **FATO** (`analysis/links/01-cpu-pins-chip-selects.md`, seção 8): o motivo do reboot fica nos bits 0–2 do P2LTC. Reboot quente zera o bit 1, download zera o bit 0, frio zera o bit 2.
- **DEDUÇÃO**: ao ligar da tomada, o latch volta ao valor de reset, com os bits em 1. Então **toda partida pela energia usa a chave lida do painel**. O mesmo vale para o reboot frio por software. Só o reboot quente e o de download usam a guardada.
- **NÃO VERIFICADO**: o valor de reset do P2LTC no manual do 386EX (não está no repositório) e se o boot block, que não está nesta imagem, mexe nele. Apoio indireto: o relatório `research/j12-console/02` diz que a mensagem `REBOOTED` não deveria aparecer depois de ligar da tomada.

### 4. O erro 147 pula a comparação?

- **FATO**: não. Há dois lugares que geram o 147:
  - Chave lida = 0 (0x377E2): a chave vira a guardada, e a comparação em 0x37E12 dá igual. Nada é gravado.
  - Tabela de modelos, passada 6 (0x37A4B → 0x37A95): depois do erro, o código continua em 0x37A9D e chega à comparação em 0x37E12 sem nenhum desvio no meio (conferi todos os saltos entre 0x37892 e 0x37DAA). Uma chave errada que não acha modelo gera o 147 **e** apaga a calibração.
- **FATO** (0x384C8–0x384D4): o único desvio que sai antes da comparação é a passada 3 ("HARDWARE NOT SUPPORTED"), que reinicia em modo download.
- **FATO** (0x37DAA–0x37E0D): se não houver PMB válido, grava o padrão de qualquer jeito ("mml no valid PMB found"). Nesse caso não há o que perder.

### 5. O que é gravado e quando

- **FATO**, ordem no console:
  1. "mml initializing..." (0x37532).
  2. "Using stored SCSI/KBD switch setting" (0x377BB, 0x37827), quando for o caso.
  3. "Switches: KBD: %02Xh, SCSI..." (0x37885).
  4. "mml keyboard switch has changed (..), writing default PMB values" (0x37E44).
  5. Gravação: copia o padrão no PMB e chama 0x40B98 ("dfs PMB%c: Erasing", grava na flash) em 0x37E99. Depois 0x3BEB8, 0x3BC98 ("mml setting stitch wires to default values") e 0x3C348 ("mml storing calibration to FLASH...").
- **DEDUÇÃO**: a gravação acontece bem depois de o console mostrar texto. Uma partida "ruim" com console mudo (critério do relatório 47) não chega a gravar. Uma partida que mostra "Switches: KBD:" com valor diferente de 1Bh, ou com o erro 147, já está no caminho.
- **FATO** (0x40B98–0x40C81): existem duas cópias do PMB (PMB0 e PMB1). A gravação vai para a cópia que não está em uso.
- **NÃO VERIFICADO**: se a cópia antiga sobrevive. 0x3C348 chama 0x40B98 de novo (0x3C61E) e pode sobrescrever a outra. Também não existe comando de console para despejar a flash (relatório `research/j12-console/02`, item 10). Não contar com recuperação.

## Regra de segurança para a bancada

1. **FATO + DEDUÇÃO**: nunca ligar a SUC (fonte ATX, PPQ ou bancada) sem o painel SKD **deste** scanner conectado e bem encaixado. Isso vale também para ligar e desligar o J18 várias vezes.
2. **DEDUÇÃO**: em toda partida, olhar a linha "Switches: KBD:". Se aparecer valor diferente de 1Bh, ou "Invalid Scanner ID Switch", ou "Using stored KBD switch setting", desligar e conferir o cabo do painel antes de continuar.
3. **FATO**: se aparecer "mml keyboard switch has changed", a calibração já foi trocada pelo padrão. Anotar e não desligar no meio da gravação. Depois é preciso recalibrar (manual 3.10.4).
4. Antes de qualquer sessão: guardar `show pmb` e `show saferam` como texto (relatório `research/j12-console/03`, passo 9). Primeiro testar na SUC reserva.
5. **NÃO VERIFICADO** (opcional, só se alguém quiser ligar sem painel no futuro): medir, com a placa desligada, se os pinos do painel ligados aos bits 0, 3 e 5 da 0x280 têm pull-up para +3,3 V. Como a pinagem não está publicada, não recomendo fazer isso agora.

## O que isso muda para a CAMP

- O risco do relatório 69 está confirmado, e é maior do que parecia: sem painel, 3 de 4 leituras estáveis apagam.
- A regra "painel sempre conectado" vira item fixo do roteiro de bancada e do teste de partidas da seção 6 do relatório 69.
- Um painel com mau contato também é risco. Conferir o cabo do painel antes da série de 10 partidas.

## Fontes

- Firmware 6G_1094 (arquivo do fabricante, não publicar; nada foi copiado para o repositório): 0x296D8, 0x50D9C, 0x5119C, 0x5122C, 0x5434C, 0x377C3–0x37844, 0x37885, 0x378BF–0x37AEC, 0x384C8, 0x37DAA–0x37EAE, 0x40888, 0x40B98, 0x3BC98, 0x3C348.
- `/home/claude/repo/analysis/links/01-cpu-pins-chip-selects.md` (P2LTC); `/home/claude/repo/analysis/links/02-fpga-registers-peripherals.en.md` (portas 0x240/0x280).
- `/home/claude/repo/research/j12-console/02-comandos-e-protocolo.md` e `03-procedimento-de-bancada.md` (`show pmb`, sem despejo da flash).
- Relatórios desta pasta: 47, 57, 69. Manual de serviço FSG/MTM/001, 3.10.4 (via relatório 69).
- Pesquisa na web: não fiz.
