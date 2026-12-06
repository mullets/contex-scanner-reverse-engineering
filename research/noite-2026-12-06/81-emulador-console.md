# 81 — Emulador: passar do `mml` e testar a chave de ID

Madrugada de 6/dez/2026. Teste prático no emulador. Nada foi feito no scanner. Nenhum byte do firmware nem número de série neste texto (a linha "Serial number" é apagada pelo próprio script antes de gravar o log).

## Resumo

1. **Passou do `mml`.** Com chave 1Bh, cartão 1840, placa SUCF e IMDB imitados, o firmware aceita o modelo: "Contex hp 815mfp (LFS - CBIA)". Segue até "pss initializing" e "pts initializing... done".
2. **Não chegou ao prompt do console.** A inicialização para num laço "pss FATAL_ERROR: CONTINUOS_SELF_TEST" (falta imitar FPGAs, câmeras e placa LM). A rotina que liga a recepção do console (vetor 0Bh) nunca roda. Por isso **os comandos da lista branca não foram testados**: nenhum caractere chegou ao firmware.
3. **Chave de ID confirmada rodando (relatório 79):** chave 1Ah → "keyboard switch has changed (1Bh->1Ah)", apaga e regrava o PMB e a área de calibração da flash. Chave 3Bh → erro 147, mas **nada gravado** (só os 5 bits baixos contam). Chave 1Bh → nada gravado.
4. **Novidade:** chave 00h não apaga a calibração, mas **regrava uma cópia do PMB** (guarda o erro 147 em "Error flags"). Não é "zero escrita", como o 79 dava a entender.
5. Script novo: `/home/claude/fw/tools/emu81.py` (fora do repositório). Roda em 1 a 5 minutos.

## Achados

### 1. O que foi imitado nesta noite (FATO: visto rodando)

| Peça | Como | Grau do valor usado |
|---|---|---|
| Chave de ID (painel SKD) | Troca da rotina 0x50D9C por resposta pronta: revisão 1 + chave (padrão 1Bh) | Valor 1Bh: FATO (log real, relatórios 57/69). Formato da resposta: FATO (0x296D8) |
| Smart card | Troca de 0x5D32C (leitura) e 0x5D01C (conversão) → 1840h | FATO (tabela, relatório 57) |
| Placa IM | Troca de 0x54A1C → 0402h no slot 0 | FATO (tabela) |
| Família e variante da SU | Bloco de informação no topo da flash (estrutura em 0x600000 − 0x70; família em −0x60, variante em −0x6A, revisão em −0x69, bit 2 das flags em −0x6C escolhe "ler da memória" em vez das portas 0x270/0x280/0x2F0) | Endereços: FATO (0x37498, 0x373A0–0x373F9). Conteúdo ("C", "F", revisão 1): **SUPOSIÇÃO**, esse bloco não está no pacote `.fir` |
| Latch P2LTC (0xF86A) | Lido como "partida pela tomada" (bits 0–2 em 1) | DEDUÇÃO (relatório 79) |
| Flash | Modelo simples de AMD: comandos AA/55, gravar = E lógico, apagar setor = FF, modo ID com "setor não protegido". Cada gravação e apagamento fica registrado | Modelo do chip (AM29LV160DT): SUPOSIÇÃO, como no 75 |
| Recepção do console | Fila de caracteres na porta 0xF8F8 e bit 0 do LSR, com injeção da interrupção quando o vetor do tratador 0x204F8 estiver instalado | Preparado, **não usado** (o vetor nunca foi instalado) |

- **FATO**: o log emulado mostra "Hardware: SUCF01", "Switches: KBD: 1Bh, SCSI: 00h, VAR: 46h, REV: 01h", "Smart card scanner type: 1840", "IMDB board with IEEE1394 present", "Changed model due to switch setting." e "Contex  hp 815mfp (LFS - CBIA)".
- **FATO**: a linha "Switches: KBD: 1Bh" aparece, sim, e logo depois do "Hardware:". É a linha para conferir no J12.
- **DEDUÇÃO**: o "Changed model due to switch setting" e a câmera CBIA vêm da chave SCSI = 00h, que eu não imitei (bit 0x20 apagado → usa o registro seguinte, relatório 57). **NÃO VERIFICADO** o valor da chave SCSI num 815mfp real. O log real do J12 resolve.

### 2. Até onde a inicialização chega (FATO)

Ordem vista, com a flash vazia (sem PMB):

1. "mml no valid PMB found, writing default values". O firmware apaga e grava os dois blocos do PMB (deslocamentos 0x000000 e 0x010000) e apaga os setores 0x100000–0x150000 (calibração e perfis). Isso é o esperado para flash vazia.
2. "ERROR 50-206: Light profile flash space overrun (overlaps boot code ...)". Causa: o endereço do bloco de boot sai FFFFFFFFh, porque o bloco de boot não está no pacote. É defeito do emulador, não do scanner.
3. "mml FPGA code has changed", despejo do PMB padrão, "mml Using default lostpixel settings".
4. "pss initializing..." → "pss FATAL_ERROR: CONTINUOS_SELF_TEST->CONTINUOS_SELF_TEST", repetido milhares de vezes. "pts initializing... done".
5. Ao mesmo tempo, uma rotina da flash na RAM (perto de 0x4B43E linear) repete sem parar uma sequência de 6 escritas de comando no setor 0. **NÃO VERIFICADO** o que é. DEDUÇÃO: espera de um estado da flash que meu modelo não devolve.

- **FATO**: a rotina que instala o tratador da recepção (0x20B38 → vetor 0Bh, tratador 0x204F8) não tem chamada direta no código e não rodou. Sem ela, o console não recebe nada. Os 26 comandos de `comandos_seguros.txt` foram enviados e ficaram todos na fila: **saída zero, nenhuma escrita**, mas isso não prova nada sobre eles.
- **DEDUÇÃO**: o próximo passo é imitar o suficiente para o `pss` sair do autoteste (FPGAs 0x8000–0xBFFF, eco das câmeras, enlace da placa LM), ou achar quem chama 0x20B38 e se isso depende do `pss`.

### 3. Chave de ID diferente (confirmação dinâmica do relatório 79)

Teste: uma flash com PMB válido gravado pelo próprio firmware com chave 1Bh. Depois, partida pela tomada com outra chave. Contei cada apagamento e gravação na flash.

| Chave lida | O que o console mostra | Escritas na flash | Grau |
|---|---|---|---|
| 1Bh | "hp 815mfp", PMB lido | **nenhuma** | FATO |
| 1Ah | "ERROR 60-83: IMx, wrong board version installed", modelo "ACS4600", "mml keyboard switch has changed (1Bh->1Ah), writing default PMB values", "stitch wires to default", "storing calibration to FLASH" | apaga e regrava os 2 blocos do PMB e apaga 0x100000–0x150000 (**calibração perdida**) | FATO |
| 3Bh | "ERROR 08-147: Invalid Scanner ID Switch setting" | **nenhuma** (5 bits baixos iguais a 1Bh) | FATO |
| 00h | "ERROR 08-147", "Using stored KBD switch setting (1Bh)", segue como "hp 815mfp" | apaga e regrava **um** bloco do PMB (setor 0x000000). Calibração intacta | FATO |

- **FATO**: confirma o 79: a comparação usa só os 5 bits baixos, e uma chave diferente nesses bits apaga a calibração.
- **FATO, nuance nova**: com chave 00h o PMB é regravado uma vez. O despejo mostra "Error flags: 205" (o erro 147 guardado). DEDUÇÃO: é o registro do erro no PMB, não a troca da calibração. Mas é uma gravação na flash. Desligar no meio dela pode estragar uma das duas cópias do PMB.
- **FATO**: a chave 3Bh mostra que o erro 147 sozinho não grava nada. O 147 travado continua sendo um problema (relatório 14), mas sem perda de calibração.

### 4. Limites deste teste

- O bloco de boot e o bloco de informação da SU são suposições. O modelo real da flash também.
- A leitura do painel, do smart card e do ID da IMDB foi trocada por respostas prontas. As linhas elétricas reais (portas 0x240/0x280, I²C do cartão) não foram imitadas.
- A EEPROM I²C (SafeRam) continua sem imitação ("SafeRam RAM read, failed").

## O que isso muda para a CAMP

1. **Regra do 79 confirmada rodando:** nunca ligar sem o painel SKD deste scanner. Uma chave errada nos 5 bits baixos apaga a calibração já na primeira partida.
2. **Acrescentar à regra:** "Invalid Scanner ID Switch" com "Using stored KBD switch setting (1Bh)" também grava na flash (uma cópia do PMB). Se aparecer, não desligar logo; esperar o console seguir.
3. **No J12, conferir estas linhas** (agora sabemos a ordem): "Hardware: SUCF..", "Switches: KBD: 1Bh, SCSI: ..h, VAR: 46h, REV: ..h", "Smart card scanner type: 1840", "IMDB board with IEEE1394 present", "Contex hp 815mfp (...)". Anotar também o valor SCSI e a câmera (CBEA ou CBIA). O emulador hoje supõe esses dois.
4. **A lista branca ainda não foi testada no emulador.** Até lá, vale o que os relatórios 56 e 80 dizem pela leitura do código.
5. **Próxima noite do emulador:** fazer o `pss` passar do autoteste ou achar o caminho até 0x20B38. Depois disso, o teste da lista branca já está pronto no script (variável `CMDS`), com contagem de escritas na flash e em portas fora do console.

## Fontes

- Execução nesta noite: `/home/claude/fw/tools/emu81.py` (cópia de trabalho do `emu75.py`; o 75 não foi alterado). Rodar com `python3 -P` (a pasta `tools` tem um `dis.py` que atrapalha o `import`). Variáveis: `KEY`, `CARD`, `IMID`, `FAM`, `VAR`, `SUREV`, `FLASHIN` (imagem da flash de entrada), `CMDS` (lista de comandos), `CMDN`, `CONOUT`.
- Logs locais (privados, com a linha do número de série já apagada): `/tmp/s81/console.txt`, `conk1B.txt`, `conk1A.txt`, `conk00.txt`, `conk3B.txt`, `run4.txt`, `run6.txt`. Imagens de flash emulada: `/tmp/s81/flash_pmb1B.bin` (contém o firmware: **não publicar**).
- Endereços citados (HEX do `fwq.py`): 0x296D8 e 0x50D9C (chave), 0x373A0–0x37408 (variante e revisão da SU), 0x37498 (família), 0x37710–0x37762 (smart card), 0x386D8 (nova leitura do cartão), 0x5503C/0x54A1C (placa IM), 0x378BD–0x37934 (casamento), 0x20B38–0x20B6C e 0x204F8 (recepção do console).
- Relatórios desta pasta: 14, 56, 57, 69, 75, 79, 80. Lista: `/home/claude/repo/tools/console/comandos_seguros.txt`. Console: `/home/claude/repo/analysis/links/05-boot-flash-reset-serial.md`.
