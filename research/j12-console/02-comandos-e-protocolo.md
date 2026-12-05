# 02 - Protocolo e comandos do console (J12)

Escopo: como o console do firmware 6G_1094 recebe e responde, quais comandos são seguros, o que pedir na primeira sessão, como ler o log de boot e o que dá (e o que não dá) para salvar pelo console antes do backup duplo.

Base: `analysis/pt-BR-raw/console.md`, `analysis/links/05` e `06`, e leitura nova do firmware (só leitura, com `tools/links/dis32.py`, `dis_annot.py`, `raminit.py`, `xref_imm.py`, `ex_callers.py`). Nada foi executado no scanner. Nenhum byte do firmware é reproduzido aqui.

Convenções: endereço "HEX" = offset no arquivo + 0x20000 (mesmo mapa das outras notas). Rótulos: **FATO** (lido no código), **DEDUÇÃO**, **NÃO VERIFICADO**.

---

## 0. Resumo

1. **Sem senha, sem nível de acesso, sem modo "service".** O despachante só escolhe a tabela de comandos pelo valor lido do smart card. Com o cartão normal vale a tabela principal de 164 comandos. FATO (HEX 0x4F7AC).
2. **Linha termina com CR (0x0D).** LF é ignorado. CRLF funciona. Backspace tem de ser 0x08 (Ctrl-H); DEL (0x7F) é ignorado. Máximo de 64 caracteres. Maiúsculas viram minúsculas. FATO (tarefa `err`, HEX 0x21638).
3. **Há eco.** Não há prompt. Comando aceito responde ` OK!`; desconhecido responde ` Ha!`. FATO.
4. **Pausa de mais de ~10 s no meio da linha apaga a linha.** FATO para o laço; o valor de 10 s é DEDUÇÃO (tick de 5 ms).
5. **Armadilha grave: linha que começa com dígito abre um menu oculto de testes ("Run test:").** Dois dígitos rodam o teste na hora, sem Enter. O teste 23 escreve na EEPROM da SafeRam. **Enter numa linha vazia repete o último teste rodado.** `+` repete em laço. FATO (HEX 0x217D0, tabela VA 0x4CE314).
6. **A saída começa em "Starting exe...", antes do SO.** Corrige o relatório 05: a saída é síncrona até o fim da inicialização (flag RAM 0x8030 = 1). A entrada só é lida depois de "err initializing...". FATO.
7. **No laço "ini system failed to initialize" o console continua aceitando comandos.** O laço dorme com `OSTimeDly`; o tick do kernel é o Timer 2 (vetor 0x73), e o laço mascara só o IR0 mestre (Timer 0). FATO.
8. **Mudar nível de trace grava a flash.** `set trace level` e `tr` regravam o bloco de parâmetros (apaga e programa um setor). PROIBIDO até o backup. FATO (HEX 0x3B3E8 → 0x40B98).
9. **Todo comando de reboot grava a EEPROM** (`reboot`, `cold boot`, `boot mode`, `selftest`, `oddeven start`): a rotina de reboot salva a SafeRam antes do reset. FATO (HEX 0x42602).
10. **Não existe comando de despejo bruto** da SafeRam, dos blocos de parâmetros ou da flash. Só saídas formatadas (`show saferam`, `show pmb`, `who are you` etc.). Backup byte a byte exige ler os chips fora do console. FATO (inventário dos 164 tratadores).
11. Achados úteis novos: `hello` é a ajuda (lista os comandos); `show trace` reenvia até 64 KB da saída desde o boot; `show scsi status` mostra o estado do FireWire (estado do login, Bus ID, node ID, EUI-64 de quem fez login, contadores de erro). FATO.

---

## 1. Como o console se comporta

### 1.1 Camada física (resumo; detalhes em `05`, seção 3)

| Item | Valor | Rótulo |
|---|---|---|
| UART | SIO1 do 386EX (0xF8F8), TXD1 pino 112, RXD1 pino 118 | FATO |
| Formato | 8N1, sem controle de fluxo (nenhum uso de RTS/CTS) | FATO (LCR = 03h; IER = 01h) |
| Taxa | Nominal 115200; real ~111 607 (divisor 7, bit de 8,96 µs) | FATO (aritmética) + DEDUÇÃO (clock) |
| Recepção | Interrupção (vetor 0Bh, tratador HEX 0x204F8). Anel de 256 bytes em RAM 0x23100; contador em 0x22BF4. Se o anel enche, o byte é descartado. | FATO (0x20931-0x20965) |
| Transmissão | Por consulta ao bit 5 do LSR, sem timeout | FATO |

### 1.2 Byte especial 0xBD (despejo de registradores)

- FATO (0x20517-0x2092F): se o byte recebido for 0xBD, o próprio tratador de interrupção imprime "Current CS:EIP: " e o endereço onde a CPU estava, em hexadecimal, seguido de mais valores. Ele não passa pela tarefa `err`.
- Isso funciona mesmo com as tarefas travadas, desde que as interrupções estejam ligadas. É só leitura.
- DEDUÇÃO: útil se o console parar de responder. Enviar 0xBD algumas vezes mostra se a CPU está presa num laço (mesmo EIP) ou parada.
- Cuidado: 0xBD é "½" em Latin-1. Não cole texto com esse caractere.

### 1.3 Montagem da linha (tarefa `err`, HEX 0x21638)

Tudo FATO, salvo indicação.

| Situação | O que o firmware faz | Endereço |
|---|---|---|
| Primeiro caractere é letra (A-Z, a-z) | Envia CR LF, ecoa a letra em **maiúscula** e começa a linha | 0x21674-0x216CD, 0x21741-0x21760 |
| Caracteres seguintes 0x20-0x7E | Converte para minúscula, guarda e ecoa | 0x21732-0x21795 |
| Mais de 64 caracteres | Os excedentes são ignorados em silêncio (sem eco) | 0x2173C |
| 0x08 (Backspace) | Apaga o último caractere e envia BS, espaço, BS | 0x216D8-0x21730 |
| 0x7F (DEL) e outros controles | Ignorados | 0x21732-0x2173A |
| CR (0x0D) | Fecha a linha e chama o despachante (texto, tamanho) | 0x21AB9-0x21ABE |
| LF (0x0A) | Ignorado; se vier no começo de uma linha, zera o "último teste" | 0x21AA9 |
| Pausa entre caracteres | Espera até 1000 x `OSTimeDly(2 ticks)`. Se nada chega, apaga a linha na tela e a descarta | 0x21796-0x219C7, 0x219C7-0x21A13 |

- Tick do kernel: FATO que a constante em VA 0x4C4A8C vale 5000 e é passada à rotina do Timer 2 (HEX 0x45398), que a converte em contagem supondo 25 MHz internos. DEDUÇÃO: tick = 5 ms. Logo a pausa máxima é ~10 s, e a tarefa `err` acorda a cada ~100 ms quando ociosa.

### 1.4 Casamento do comando (HEX 0x4F80C)

- FATO: o nome da tabela tem de ser um prefixo exato do texto digitado, seguido de espaço ou do fim da linha. Vale o **primeiro** que casar, na ordem da tabela.
- FATO: o tratador recebe o resto da linha **começando no espaço**. Os argumentos numéricos são lidos por HEX 0x4627C: separados por espaço ou vírgula; decimal por padrão; hexadecimal com prefixo `0x` (ou `x`); `-` para negativo. Token inválido vira -1.
- FATO: nenhum casamento → imprime ` Ha!` (RAM 0x12F00).
- FATO: quase todo tratador começa enviando ` OK!` (RAM 0x12D08 ou 0x13248), e só depois a resposta.

### 1.5 Formato da saída

- FATO (0x21B13-0x21B30 e 0x20ED6-0x20EF3): cada LF (0x0A) sai como CR LF. As mensagens do firmware começam com LF; então cada linha nova começa com CR LF.
- FATO: não há prompt. Depois da resposta, o console fica em silêncio até o próximo caractere.
- Exemplo de troca (DEDUÇÃO montada a partir do código): você digita `show errors` + Enter. Sai: CR LF, `Show errors` (eco), ` OK!`, e depois as linhas de erro.

### 1.6 Senha, nível de acesso, modo service

- FATO: nenhum teste de senha, de chave ou de modo antes de executar. O despachante (HEX 0x4F7AC) só olha `[0x4882C]`, valor lido do smart card do scanner:
  - diferente de 0xC5CB0000 → tabela principal (VA 0x4CC8E4, 164 comandos);
  - igual a 0xC5CB0000 e `[0x5316C]` ≠ 0 → tabela "Smart Card Writer" (18 comandos);
  - igual a 0xC5CB0000 e `[0x5316C]` = 0 → tabela mínima (só `reboot`).
- DEDUÇÃO: com o cartão do 815mfp, `hello` deve listar os comandos da tabela principal. Se só aparecer `reboot`, o cartão lido é o "writer".

### 1.7 Quando o console funciona

| Fase | Saída | Entrada | Rótulo |
|---|---|---|---|
| Bloco de boot e monitor ETS | Nada conhecido | Não | NÃO VERIFICADO (bloco de boot fora do pacote) |
| `main`, logo depois de configurar a UART | Sim, já sai "Starting exe..." | Não | FATO (0x42351 → 0x42356) |
| Tarefa `ini` até "err initializing..." | Sim | Não (ninguém lê o anel) | FATO |
| Depois de "err initializing..." | Sim | Sim | FATO (0x20A48 instala a interrupção e cria a tarefa `err`) |
| Fim normal da inicialização | Passa a ser pela tarefa `err`, com ritmo | Sim | FATO (0x431A7 zera a flag 0x8030) |
| Laço de falha | Sim (síncrona) | Sim | FATO, ver 1.8 |

Correção ao relatório 05 (FATO): a rotina `puts` (HEX 0x20D88) coloca o texto no anel de 64 KB e, se a flag RAM 0x8030 ≠ 0, já o envia na hora por consulta (HEX 0x20E59 → 0x20E98). A flag vale 1 na RAM inicial (registros ROMINIT) e só é zerada no fim normal da inicialização (0x431A7). Então tudo, desde "Starting exe...", sai na hora. Uma parada antes de "Starting exe..." continua muda.

### 1.8 O console no laço "ini system failed to initialize"

Pergunta: com erro ativo, a tarefa que lê a serial continua rodando? **Sim.** FATO, pelo código:

1. O laço de falha (HEX 0x4312D-0x4317D) liga e desliga o bit 10 da porta 0x260 e chama `OSTimeDly` (HEX 0x2A358) com 50 ticks entre as trocas. DEDUÇÃO: 250 ms ligado, 250 ms desligado.
2. `OSTimeDly` bloqueia a tarefa `ini` e entrega a CPU às outras tarefas. A tarefa `err` (prioridade 56) roda enquanto `ini` (55) dorme.
3. O laço mascara o IR0 do PIC mestre (0x43105). O IR0 é o Timer 0 ("hsu setting TMR0"). O tick do kernel é o **Timer 2, vetor 0x73** (tratador HEX 0x2AA48, instalado em 0x2ABE1; `OSTimeTick` em 0x2A3B8). Então o relógio do SO continua.
4. A interrupção de recepção da SIO1 (IR3 mestre) não é mascarada.
5. A flag 0x8030 continua em 1 nesse caminho; a saída continua síncrona.

DEDUÇÃO: no estado de falha, os comandos de leitura funcionam. Ressalva: as tarefas criadas depois do erro existem (pss, pio, pfi...), mas a inicialização normal (ajuste, papel, mensagem 9 ao pss) não rodou; comandos que dependem disso podem responder estranho.

### 1.9 Armadilhas (resumo para o operador)

| Armadilha | Efeito | Rótulo |
|---|---|---|
| Linha que começa com dígito | Abre "Run test:". Com 2 dígitos válidos, o teste roda **sem Enter**. Com 1 dígito + Enter, roda o teste "0N" | FATO (0x217D0-0x21A74) |
| Enter numa linha vazia | Roda de novo o **último teste** do menu oculto (começa em 0, que não existe) | FATO (0x21A76-0x21A86) |
| `+` no começo da linha | Roda o último teste em laço até uma tecla | FATO (0x21A88, 0x4F8FC) |
| `/`, `*`, `-` no começo | Só lista os testes ("NN: Test ...") | FATO (0x21A9A → 0x4FEAC) |
| Tecla Backspace mandando DEL | Não apaga; o texto fica errado | FATO |
| Pausa > ~10 s no meio da linha | A linha some | FATO / DEDUÇÃO no tempo |
| Byte 0xBD | Despejo de registradores (inofensivo) | FATO |

Menu oculto de testes (VA 0x4CE314, 34 entradas). Todos ficam **fora da primeira sessão**:

| Nº | Nome no firmware | Classe | Por quê |
|---|---|---|---|
| 1, 2, 3, 6, 8, 9 | SU REGISTER 1/2/3/6/8, SU REGISTERs | MEXE | Escreve padrões em registradores da SU |
| 4, 5, 7 | Motor UP / DOWN / STOP | MEXE | Move motor |
| 10 | load FPGAs | MEXE | Recarrega os FPGAs |
| 11, 13, 19, 20 | FPGA1/FPGA3/FPGA/FPGA CB register | MEXE | Escreve e relê registradores |
| 21, 22, 31-37 | AMP RAM, LINE RAM, DOUBLE BUFFER, CNTL RAM, LIN RAM, GAMMA RAM, INDEX RAM, LUTS, COLOR SPACE CONVERTER | MEXE | Testes de RAM sobrescrevem tabelas voláteis |
| **23** | **FRAM** | **GRAVA (PROIBIDO)** | "hts FeroRam test": escreve na EEPROM da SafeRam (HEX 0x5FC9C chama 0x5DBEC três vezes) e apaga uma tarefa |
| 24 | CALIBRATE ATAC GUIDE | NÃO SEI | Calibração do guia; pode gravar |
| 25, 26, 27 | GUIDE MAX CURRENT TEST, PIC Verification, I2C Communication | NÃO SEI | Não lidos a fundo |
| 28, 29, 30 | IMA REGISTERS, CAMERA BOARDs, SCSI CHIP | MEXE | Testes de registradores |
| 38, 39, 40 | POSITION COUNTER, DATA PATH, LMx communication | MEXE | Testes ativos |
| 99 | all | GRAVA (PROIBIDO) | Roda a lista inteira, inclusive o 23 (DEDUÇÃO) |

### 1.10 Configuração recomendada do terminal

- 8N1, sem controle de fluxo. Taxa 111 607 se o adaptador aceitar (FTDI aceita); senão 115200 (3,1 % de erro, pode dar lixo).
- Fim de linha ao enviar: CR, ou CRLF. Prefira CRLF: o LF extra zera o "último teste" e torna inofensivo um Enter vazio seguinte. (DEDUÇÃO a partir de 0x21AA9.)
- Backspace = Ctrl-H (0x08). No PuTTY: "Backspace key: Control-H".
- Registrar tudo em arquivo desde antes de ligar o scanner.
- Digitar sem pausa longa; ou colar a linha inteira de uma vez (o anel tem 256 bytes).
- Nunca começar uma linha com dígito, `+`, `/`, `*` ou `-`. Nunca apertar Enter em linha vazia.
- Segurança elétrica: só porta RS-232 de verdade ou conversor RS-232↔TTL (MAX3232). Nunca ligar USB-TTL, ESP32 ou Arduino direto no J12 (−5,6 V).

---

## 2. Tabela completa dos comandos (tabela principal, 164 entradas)

Como classifiquei (FATO quando o tratador foi lido; DEDUÇÃO quando veio do grafo de chamadas):

- Montei um grafo de chamadas diretas do aplicativo (script próprio fora do repositório, só leitura) e marquei os "sumidouros": gravação de flash (rotinas que copiam para a RAM os auxiliares de apagar setor HEX 0x40EA8 ou programar palavra 0x40E38), gravação do bloco de parâmetros (0x40B98), escrita na EEPROM (0x5DBEC), atualização da SafeRam (0x42688), reboot (0x42478), mensagens a tarefas (0x2A8B8) e escritas em portas de E/S.
- Limite: chamadas indiretas (vtable, mailbox) não entram. Por isso "nenhum sumidouro" não prova "só lê". Os comandos da coluna SEGURO tiveram o tratador lido, ou são exibições curtas sem chamada externa.
- Observação geral (FATO, 0x21550-0x21569 e 0x3B448): `setError` pode registrar o erro no bloco de parâmetros da flash quando 0x3DCD8 retorna 1 (bit 7 de `[0x49394]`, modo selftest > 0 ou `[0x47A60]` = 5). Logo, qualquer comando que **provoque** um erro pode gravar a flash. Mais um motivo para não mexer em nada antes do backup.

Sintaxe: `<n>` = número decimal ou `0x..`. "Sem arg." = não lê argumentos.

### 2.1 SEGURO (só lê)

| # | Comando | Sintaxe | O que faz | Tratador HEX | Por que SEGURO |
|---|---|---|---|---|---|
| 2 | `hello` | sem arg. | **Ajuda**: imprime "Hello! My vocabulary is:" e a lista de comandos (a partir de `who are you`) | 0x4F6DC | FATO: só imprime nomes da tabela. Corrige console.md, que o dava como easter egg |
| 0 | `hej` | sem arg. | Só imprime ` OK!` | 0x4C1EC | FATO: tratador vazio |
| 1 | `who is odin` | sem arg. | Animação de texto com pausas | 0x464AC | FATO: só imprime e espera. Inútil |
| 3 | `who are you` | sem arg. | Modelo, geração, SU, número de série, carimbos de firmware e boot code | 0x463EC | FATO: monta textos em buffer local e imprime |
| 4 | `show stacks` | sem arg. | Uso de pilha de cada tarefa (err, pkb, pio, mml, pbl, ppw, psn, pts, pop, pto, IM...) | 0x4695C | FATO: cada chamada conta bytes 0xFF e imprime |
| 5 | `show status` | sem arg. | Modo, original, posição, estado/erros do ajuste, stitch, tempos, sensores, perfis válidos, carimbo da calibração | 0x469DC | FATO: só getters e printf; nenhuma escrita de porta além do eco |
| 6 | `show pmb` | sem arg. (ver nota) | Decodifica o bloco de parâmetros campo a campo (CRC, contadores, formato, tamanho, autoload, níveis de trace...) | 0x46DCC → 0x38758 | FATO: só leitura de memória. **Nota:** o tratador testa o 1º caractere do argumento contra '0'/'1' (blocos da flash), mas esse caractere é sempre o espaço; na prática sempre mostra a cópia em RAM ("PMB:"). FATO no código; NÃO VERIFICADO no aparelho |
| 7 | `show errors` | sem arg. | Lista os erros **ativos** | 0x46CDC → 0x21388 | FATO |
| 8 | `show error list` | sem arg. | Lista os 246 textos de erro (longo) | 0x46D2C → 0x21428 | FATO |
| 9 | `show trace levels` | sem arg. | "Trace level <mód>: n" para ccd, err, hsu, hts, mml, pad, pio, pop, sci, sns, ppw, pcd | 0x4702C | FATO: lê `[[0x102B4]+0x1C+i]` |
| 10 | `show trace` | sem arg. | **Reenvia o histórico de saída** guardado no anel de 64 KB (até 65 536 bytes desde o boot) | 0x46D7C → 0x21488 | FATO: só copia o contador 0x33440 para 0x3343C. Ver nota em 3.2 |
| 14 | `show scsi ids` | sem arg. | Mostra IDs SCSI configurados | 0x474EC | Tratador sem chamada externa (conf. B) |
| 36 | `show adjust` | sem arg. | "Suspend adjust flags: ..." | 0x48A5C → 0x33758 | FATO: só imprime |
| 73 | `show scsi status` | sem arg. | Para o FireWire: "1394 unit 1 (estado do agente, estado do login)", "Bus ID, node ID of N nodes", EUI-64, "Login node ID, EUI64", quads no CRF, contadores DT/DR/AT/MT/CT1/CT2 | 0x4A48C → 0x54FEC → método +0x10 do pfi (HEX 0xB1E0C) | FATO: só printf de campos do objeto |
| 79 | `show csc` | sem arg. | Coeficientes da matriz de cor | 0x4A7DC | Exibição (conf. B) |
| 80 | `show saferam` | sem arg. | Estatísticas da SafeRam: SoftPower, week timer, scans, tempos, erros, calibrações, gravações da PMB, boots, Selftest status, BornOnDate | 0x4A8AC → 0x43E98 | FATO: 38 printf e nada mais |
| 83 | `show readjust` | sem arg. | Mostra readjust | 0x4B32C | Exibição (conf. B) |
| 86 | `show max move speed` | sem arg. | "Max. move speed (flash)=..." | 0x4AA7C | FATO: sem chamada externa |
| 87 | `show paper jam timeout` | sem arg. | "Paper jam timeout = n msec" | 0x4AADC | FATO: sem chamada externa |
| 89 | `show setresolution` | sem arg. | Mostra resolução configurada | 0x4AF7C | Exibição (conf. B) |
| 94 | `in reg` | `in reg <porta>` (1 arg., 0..0xFFFF) | Lê 1 byte de E/S, imprime " xxh" | 0x4B7AC | FATO: um `in`. **Ressalva:** ler certas portas tem efeito (FIFOs, registradores de dado de UART). Use só portas da seção 3 |
| 95 | `inw reg` | `inw reg <porta>` | Lê 16 bits de E/S, imprime " xxxxh" | 0x4B89C | Igual a `in reg` |
| 104 | `show lostpixels` | sem arg. | "Number of modes = ...", pixels perdidos | 0x4C33C | Exibição (conf. B) |
| 105 | `adjmethod` | sem arg. | FLASH_REF / Med / Avg | 0x4C44C | FATO: sem chamada externa |
| 107 | `show sn` | sem arg. | Número de série | 0x4C57C | FATO: sem chamada externa |
| 113 | `show lpdisp` | sem arg. | Deslocamento de perfil de luz por câmera | 0x4CACC | FATO: sem chamada externa |
| 114 | `show stitchwires` | sem arg. | Valores de stitch por câmera | 0x4CB4C | FATO: sem chamada externa |
| 118 | `show hol` | sem arg. | "HOLLERITH" do scanner | 0x4CCDC | Exibição (conf. B) |
| 127 | `show keys` | sem arg. | "Real keys = xxh" | 0x4D26C | Exibição |
| 128 | `show gm` | sem arg. | Pontos de gray match | 0x4D2CC | FATO: sem chamada externa |
| 137 | `lines` | sem arg. | "Lines in scan n" | 0x4E1FC | FATO |
| 139 | `pcd status` | sem arg. | "Buffer0=n / Buffer1=n" | 0x4E2AC | Lê contadores (portas 0x220/0x230/0x2F0); sem escrita |
| 141 | `fantest` | sem arg. | Lê bits 12/13 da porta 0x280 em laço, até uma tecla | 0x4E3EC | Sem escrita vista. Espera tecla |
| 148 | `show jam` | sem arg. | "Jam=TRUE/FALSE" | 0x4EA9C | FATO |
| 150 | `show lm` | sem arg. | Placa LM: tipo, variante, revisão, status | 0x4EBDC → 0x44588 | Faz uma **consulta** pela serial da LM. DEDUÇÃO: sem efeito colateral |

### 2.2 MEXE NO HARDWARE (sem gravar memória não volátil, até onde se viu)

Nenhum destes entra na primeira sessão. Alguns servem depois do backup.

| # | Comando | Sintaxe | O que faz | Tratador HEX | Por quê |
|---|---|---|---|---|---|
| 17 | `reload cam` | sem arg. | Recarrega parâmetros de câmera | 0x4BEBC | Escreve 0x8002/0x8004 |
| 18 | `reload` | sem arg. | Mensagem 0xB à tarefa pio (alimentar/recarregar original) | 0x479DC | FATO: mailbox pio; move papel |
| 19 | `eject` | sem arg. | Mensagem 0xE à pio, destino −1 | 0x478BC | Move papel |
| 20 | `to end` | sem arg. | Mensagem 0xE, destino 0 | 0x4797C | Move papel |
| 21 | `unload` | sem arg. | Mensagem 0xE, destino 0xFFFFFE | 0x4791C | Move papel |
| 22 | `abs pos` | `abs pos <n>` | Posição absoluta | 0x47A2C | Move papel |
| 23 | `show dist` | sem arg. | Mede distância entre sensores **movendo o motor** | 0x47ACC | Apesar do nome, liga motor |
| 24 | `motor start stop` | `<vel>` | Liga/desliga motor | 0x47C5C | Motor |
| 25 | `fr test` | args | Frente/ré do motor | 0x47FEC | Motor |
| 27 | `reconnect` | sem arg. | "Reconnecting A/B..." no barramento | 0x499DC | Reconexão de barramento |
| 28 | `test im` | `test im 0` ou `1` | Chama método +8 do objeto IM. Para o FireWire (HEX 0xB1D3C): "psp resetting", para o chip, espera 7 s e reinicializa o chip 1394 (0xBACDC, reescreve a Config ROM volátil) | 0x49BEC | FATO: reset do chip; volátil |
| 33/34 | `test pat` / `test pattern` | `<n>` | Padrão de teste no caminho de dados | 0x4862C | Escreve registradores do caminho de imagem |
| 35 | `cam out` | args | Escreve registrador de câmera | 0x488DC | FATO: `out` em 0x8002/0x8004 |
| 53 | `setwolf` | 3 args | Valores do chip analógico | 0x4975C | Escreve câmera |
| 54 | `div0` | sem arg. | Provoca divisão por zero (exceção) | 0x4AC4C | Gera erro de processador; pode registrar erro |
| 55 | `blink light` | sem arg. | Pisca a lâmpada | 0x49D4C | Porta 0x250 |
| 59 | `abort` | sem arg. | Aborta operação (pts) | 0x49DEC | Estado de tarefa |
| 60 | `set freq` | `<n>` | Frequência do motor | 0x49FDC | Motor; mailbox |
| 65 | `show db` | `<n>` (3..1000) | Despeja os double buffers | 0x4A05C | Apesar do nome: troca bits de banco e zera ponteiros na porta 0x250 |
| 67 | `get dummy line` | `<n>` | Captura linhas dummy | 0x4A24C | Captura com a câmera |
| 68 | `get bgr line` | `<n>` | Captura linha de fundo | 0x4A2DC | Captura |
| 69 | `show dummy` | sem arg. | Valores dummy | 0x4927C | Mexe em 0x8002/0x8004 |
| 70/71 | `poff` / `pon` | `<n>` | Liga/desliga alimentação de algo (pto/pts) | 0x4A38C / 0x4A3DC | Altera flag de energia |
| 72 | `gain` | `<n>` | Ganho global | 0x4A42C | Estado volátil |
| 74 | `delete task` | `<prio>` | Apaga uma tarefa do SO | 0x4A4DC | Pode travar o firmware |
| 75 | `fan` | `[off]` | Liga/desliga ventilador | 0x4A59C | Porta 0x250 |
| 91 | `out reg` | `<porta> <byte>` | Escreve byte em E/S | 0x4B4AC | Escrita arbitrária; pode acionar linhas de configuração do FPGA e o clock I2C da SafeRam (porta 0x2E0). **Tratar como PROIBIDO** |
| 92 | `outw reg` | `<porta> <word>` | Escreve word em E/S | 0x4B59C | Idem: **PROIBIDO** |
| 93 | `outb cam` | args | Escreve registrador de câmera | 0x4B68C | Escrita |
| 96 | `in cam` | `in cam <slot 0-3> <índice>` | Lê registrador da placa de câmera | 0x4B98C | FATO: reescreve o latch de slot/índice em 0x8002 antes de ler 0x8004. Só o nibble baixo do índice é usado (0-15). Volátil; usar com scanner parado |
| 97 | `bank` | `[n]` | Seleciona/mostra banco de câmera | 0x4BABC | Escreve 0x8002/0x8004 |
| 99 | `mr` | `<n>` | **Não é "memory read"**: "*** AMP RAM gain test" | 0x4C17C → 0xA70AC | FATO: escreve registradores de câmera e a AMP RAM |
| 100 | `setextdac` | 3 args | DAC externo da câmera | 0x4987C | Escreve câmera |
| 101 | `ignore paper` | args | Ignora sensor de papel | 0x4C22C | Estado volátil |
| 102/103 | `start pop` / `stop pop` | sem arg. | Inicia/para tarefa de movimento | 0x4C28C / 0x4C2EC | Motor |
| 116 | `hwservo` | args | Servo por hardware | 0x4C86C | Não lido; conf. B |
| 119/120 | `set sol feed` / `set sol gear` | args | Solenoides | 0x4CD3C / 0x4CDCC | Porta 0x250 |
| 121 | `cam param` | args | Imprime e **guarda** offset/ganho/DAC em tabelas de RAM | 0x4CE5C → 0x96CAC | Ajuste volátil (relatório 04) |
| 129 | `set gm values` | args | Valores de gray match | 0x4D3AC | Escreve 0x2E0/0x8016-0x8018 |
| 136 | `default cam` | sem arg. | Parâmetros padrão de câmera | 0x4BFBC | Escreve câmera |
| 140 | `osc view` | args | Vista de osciloscópio | 0x4E35C | Estado volátil |
| 142 | `read lin ram` | args | Lê LIN RAM | 0x4E4BC | Escreve 0x2E0 e 0x8016 para paginar (0x2E0 também leva linhas do FPGA e o SCL da SafeRam) |
| 143 | `read gamma ram` | args | Lê GAMMA RAM | 0x4E65C | Escreve 0x2E0, 0x8001, 0x8019 |
| 146 | `ramp` | sem arg. | Imprime "No support" | 0x4E93C | Tem `out` em 0x8002/0x8004 no tratador |
| 147 | `set jam` | args | Liga/desliga detecção de atolamento | 0x4E9DC | Porta 0x8080 |
| 149 | `multi exp` | `<0-3>` | Multi-exposição | 0x4EB0C | Câmera |
| 151 | `lm com` | `on/off` | Liga/desliga comunicação com a LM | 0x4EC9C | Estado |
| 159 | `kbd power` | args | Desliga/liga teclado | 0x4EFEC | Porta 0x240 e PIC |
| 161 | `cam reset` | sem arg. | Reseta placa de câmera / SD RAM | 0x4F58C | Reset de hardware |

### 2.3 GRAVA / APAGA (PROIBIDO até o backup duplo)

| # | Comando | Sintaxe | O que grava | Tratador HEX | Por quê |
|---|---|---|---|---|---|
| 13 | `set trace level` | `set trace level <mód> <0-5>` | Nível no bloco de parâmetros, **na flash** | 0x470AC → 0x3B3E8 → 0x40B98 | FATO: altera `[0x102B4]+0x1C+mód`, compara com a flash e, se mudou, apaga um setor e reprograma |
| 110 | `tr` | atalho | Idem | 0x472FC | Alcança 0x40B98 (DEDUÇÃO) |
| 11 | `set autoload timeout` | `<ms>` | Parâmetro na flash | 0x46F7C | Alcança 0x40B98 |
| 12 | `set autoload` | `on/off` | Parâmetro na flash | 0x46E3C | Alcança 0x40B98 |
| 15 | `set scsi id` | args | ID SCSI | 0x475EC | Existe "Using stored SCSI switch setting" no mml; DEDUÇÃO: guardado |
| 26 | `reboot` | sem arg. | **SafeRam (EEPROM)** e reinicia a quente | 0x4998C → 0x42478 | FATO: 0x42478 chama 0x42688 (atualização da SafeRam) em 0x42602 antes do reset |
| 29 | `cold boot` | sem arg. | Idem, a frio | 0x4993C | Idem |
| 30 | `boot mode` | sem arg. | Idem e pede DOWNLOAD (bloco de boot) | 0x49CFC | Idem; e entra em modo de gravação |
| 31 | `erase parameter blocks` | sem arg. | Apaga os blocos de parâmetros | 0x4848C | FATO: apaga setor |
| 32 | `erase profiles` | sem arg. | Apaga perfis de luz | 0x4855C | FATO |
| 37-40 | `adjust once on/off`, `halt adjust on/off` | sem arg. | Flags no bloco de parâmetros | 0x48AAC, 0x48AFC, 0x48B5C, 0x48BAC | Alcançam 0x40B98 |
| 43 | `calibrate` | args | Calibração básica | 0x4871C | Alcança gravação de flash |
| 45 | `store calibration` | sem arg. | Calibração na flash | 0x487DC | FATO |
| 56 | `oddeven start` | sem arg. | Flag + reboot (SafeRam) | 0x4954C | Chama 0x42478 |
| 61 | `set data rate` | `<n>` | Parâmetro | 0x49E3C | Alcança 0x40B98 |
| 64 | `set kbd sw` | `<n>` | Chave do teclado | 0x49F6C | Alcança 0x40B98 |
| 66 | `cbw` | args | Calibração básica | 0x4A1EC | Alcança gravação de flash |
| 81 | `delete saferam now` | sem arg. | **Apaga a SafeRam** | 0x4A8FC | FATO |
| 84 | `set max move speed` | `<n>` | Parâmetro | 0x4A9BC | Alcança 0x40B98 |
| 85 | `store max move speed` | sem arg. | Grava na flash | 0x4AA1C | Alcança 0x40B98 |
| 90 | `set emc test` | args | Modo de teste EMC (parâmetro) | 0x4AC8C | Alcança 0x40B98 |
| 106 | `set sn` | `<12 car.>` | Número de série | 0x4C4FC | Alcança gravação de flash |
| 117 | `born on` | args | BornOnDate na SafeRam | 0x4A94C | FATO |
| 122 | `paperhandling` | `<n>` | Parâmetro | 0x4D04C | Alcança 0x40B98 |
| 123/124 | `set reduced norm` / `set reduced` | args | Parâmetros | 0x4D0AC / 0x4D10C | Alcançam 0x40B98 |
| 125 | `set hw test` | args | HW test no cold boot | 0x4D16C | Alcança 0x40B98 |
| 130 | `set gm mode` | args | Modo gray match | 0x4D83C | Alcança 0x40B98 |
| 131/132 | `reset stat` / `reset all stat` | args | Zera estatísticas da SafeRam | 0x4D8BC / 0x4D91C | FATO (dst) |
| 135 | `test mode` | sem arg. | Mensagem 7 ao pss: "Now in Test Mode" | 0x4E18C | Modo de teste: proibido pela regra |
| 144 | `set hq exp` | `<n>` | Parâmetro | 0x4E7FC | FATO pelo grafo: 0x3DB38 → 0x40B98 |
| 152/153 | `lifetest` / `lifetest2` | args | Teste de vida | 0x4F19C / 0x4F49C | Alcançam 0x40B98 |
| 155 | `lpdisp` | args | Deslocamento de perfil | 0x4945C | Alcança gravação de flash |
| 157 | `selftest` | `selftest off/on/noerr/life` | Modo de teste e reboot a frio | 0x4EDFC | FATO: `[0x4BAAC]` fica dentro da imagem da SafeRam em RAM (0x4B95C..0x4BAB7), e o reboot salva a SafeRam. Em modo selftest, cada boot também chama 0x3B518, que grava a flash (0x42E00-0x42E0A) |
| 162 | `set err` | `<n>` | Injeta erro | 0x4F5FC | `setError` pode gravar o erro na flash (ver início da seção 2) |

### 2.4 NÃO SEI (não usar)

| # | Comando | Sintaxe | O que parece fazer | Tratador HEX | Dúvida |
|---|---|---|---|---|---|
| 16 | `read scanner type` | sem arg. | Lê o smart card em laço e mostra "OK/No card/Error" até uma tecla | 0x477BC | Provavelmente só lê; o grafo chega a 0x42478 por 0x5D32C/0x5D53C (pode ser artefato). Não é necessário |
| 41 | `adjust` | args | Executa ajuste de câmeras | 0x48C0C | Mensagens à tarefa pad; resultado pode ser salvo por ela |
| 42 | `unadjust` | sem arg. | Invalida ajuste, liga "suspend adjust" | 0x4904C | Estado; mensagens |
| 44 | `load offset` | args | Carrega offsets de pixel | 0x4877C | Origem/destino não lidos |
| 46 | `stitch` | sem arg. | Executa stitch | 0x4888C | Pode gravar resultado |
| 47/48 | `avg lp norm` / `avg lp ref` | sem arg. | Perfil médio | 0x492CC / 0x4931C | Relatório 04: gravação mais funda NÃO VERIFICADA |
| 49 | `ampdelay` | args | Atraso de amplificador | 0x4936C | Calibração |
| 50 | `skipbasic` | args | Pula calibração básica | 0x494AC | Flag |
| 51/52 | `setfixedampgain` / `setfixedampoffset` | args | Ganho/offset fixos | 0x495FC / 0x496AC | Calibração |
| 57 | `oddeven stop` | sem arg. | Limpa flag odd/even | 0x495AC | Curto, não lido |
| 58 | `fail` | sem arg. | Força falha em teste | 0x494FC | Efeito posterior desconhecido |
| 62/63 | `set num` / `set denom` | `<n>` | Controle de velocidade | 0x49EAC / 0x49F0C | Volátil? |
| 76 | `warm` | sem arg. | Mensagem 6 ao pss (aquecimento) | 0x4A66C | Liga lâmpada? |
| 77/78 | `default csc` / `set csc` | args | Matriz de cor | 0x4A6BC / 0x4A70C | Setters do mml; gravação não vista |
| 82 | `set readjust` | args | Readjust | 0x4B09C | Setter |
| 88 | `set setresolution` | args | Resolução | 0x4AD4C | Setter |
| 98 | `wp` | `wp <branco> <preto>` ou `wp off` | **Não é escrita de memória**: força ponto de branco/preto usado no ajuste | 0x4C0CC | FATO o efeito em RAM (0x5DCE0-0x5DCE8, lido em 0xA64E8); afeta calibração |
| 108/109 | `speed control` / `speed parms` | args | Controle de velocidade | 0x4C5FC / 0x4C72C | Setters |
| 111/112 | `fs` / `bta` | args | FullStopBufCnt / BacktrackAdjust | 0x4C99C / 0x4CA3C | Setters |
| 115 | `skipline` | args | Skipline | 0x4C7FC | Setter |
| 126 | `keys` | args | "Ghost keyboard" | 0x4D1EC | Simula teclas |
| 133 | `set dw` | args | Dummy view | 0x4D96C | Setter |
| 134 | `guide` | args | Teste do guia automático ("actTestAutoGuide") | 0x4D9DC | Ativo; pode mover |
| 138 | `req adj` | sem arg. | Mensagem 0 ao pss: pede ajuste | 0x4E25C | Dispara ajuste |
| 145 | `set hq` | args | Modo qualidade | 0x4E89C | Mensagens |
| 154 | `marvin` | args | Controle de rampa | 0x4ED1C | Setter |
| 156 | `powerdown` | sem arg. | Mensagem 0xB ao pss | 0x4EDAC | Desligamento lógico; pode salvar SafeRam |
| 158 | `poweroff timer` | args | Timer de desligamento | 0x4EF3C | Setter do mml |
| 160 | `pwr timer` | args | Timer semanal | 0x4F06C | Pode ir para memória não volátil |
| 163 | `stop limit` | args | iUserRampCntLimit | 0x4F66C | Setter |

### 2.5 Outras tabelas

- "Smart Card Writer" (VA 0x4CE01C) e tabela mínima (VA 0x4CE2CC): só aparecem com o cartão especial (1.6). Gravam o smart card ou reiniciam. Todas PROIBIDAS. `firmware` = mesmo tratador de `boot mode`.

---

## 3. Primeira sessão de diagnóstico (Código 10 e erro de câmera)

Regras da sessão: só os comandos abaixo, um por vez, na ordem. Esperar a resposta terminar. Registrar tudo em arquivo. Nada da seção 2.2-2.5. Nenhum `set ...`. Nunca linha começando com dígito/`+`/`/`/`*`/`-`. Nunca Enter vazio.

### 3.1 Antes de digitar

0. **Escutar o boot inteiro**, sem digitar nada. Compare com a seção 4. Anote a última linha e se apareceu "ini system failed to initialize".

### 3.2 Comandos, em ordem

| Ordem | Comando | Para quê | O que procurar |
|---|---|---|---|
| 1 | `hello` | Prova que o RX funciona; mostra a tabela ativa | "Hello! My vocabulary is:" e a lista. Se só vier `reboot`, o cartão lido é o "writer" (1.6). Se vier ` Ha!`, a linha chegou errada (taxa, fim de linha) |
| 2 | `who are you` | Identidade | "HP ... generation n, SU..", "Serial number: ...", "Firmware 1094, programmed ...", "Boot code ...". Boot code vazio = carimbos do bloco de boot ilegíveis (anotar) |
| 3 | `show trace` | Recupera o log do boot se o terminal entrou atrasado | Repetição do log desde "Starting exe...". DEDUÇÃO: no estado de falha a saída é síncrona e a tarefa `err` não esvazia o anel; o reenvio sai junto com a próxima impressão, ou seja, com a resposta do comando 4. Pode levar ~6 s (64 KB a ~11 kB/s) |
| 4 | `show errors` | Erros ativos | 40-35..38 = câmera A-D não achada. 40-84 = cabos de câmera trocados. 40-75/76 = FPGA da placa de câmera. 30-140..143 = correção da câmera A-D (perfil de luz). 40-134..139 e 40-170..189 = calibração. 50-77..80 = FPGAs da SUC. 60-85 = chip 1394. 60-83 = versão errada da placa IM. Nenhum erro e mesmo assim falha = outra causa |
| 5 | `show status` | Estado geral | "Scanner mode", estado e erros do ajuste, perfis válidos (mono/color/fast), carimbo da última calibração, tempo desde o boot |
| 6 | `show saferam` | Contadores (guardar como texto) | Boots frios/quentes, número de erros, calibrações, gravações da PMB ("flash PMB writes"), "Selftest status" (≠ 0 = scanner em modo selftest), BornOnDate |
| 7 | `show scsi status` | FireWire, **3 vezes**: sem cabo; com cabo no PC; depois que o Windows mostrar Código 10 | "1394 unit 1 (agente, login)": agente IDLE/REQUEST/GET_EUI64/EXECUTE/STATUS, login IDLE/CONNECTED/DATA_IO/STATUS/LOGIN. "Bus ID .., node ID .. of N nodes": N ≥ 2 com cabo = PHY e link vivos. "Login node ID/EUI64": EUI-64 do PC = o PC fez login SBP-2. Contadores DT/DR/AT/MT/CT1/CT2 subindo = transações falhando |
| 8 | `inw reg 0x17fc` | ID da placa de interface | 0402h = IMDB com IEEE 1394 (FATO, relatório 03). Outro valor = barramento J21/CPLD |
| 9 | `inw reg 0x1048` e `inw reg 0x104c` | Registrador "Bus reset" do TSB43AA82 (24h), metades baixa e alta | Número do barramento, número do nó, código BRFErr, contagem de nós (DS seção 3.4). Repetir com e sem cabo. DEDUÇÃO: registrador de status, leitura sem efeito |
| 10 | `show trace levels` | Ver quais mensagens o pfi imprime | As linhas do pfi usam o nível do módulo **sci** (`[[0x102B4]+0x24]`, FATO). "pfi1 bus reset" sai sempre, sem nível (FATO, 0xB3280). Outras linhas exigem sci ≥ 1 ou 2 (relatório 03). **Não mude o nível agora: grava a flash** |
| 11 | `show pmb` | Parâmetros (guardar como texto) | CRC32, "Write counter", "Restore counter", formato, tamanho, níveis de trace. Valores entre parênteses = padrão de fábrica diferente do atual |
| 12 | `show lm` | Placa de lâmpada/motor | "Present", tipo, variante, revisão, status. "NOT present" pesa contra a lâmpada (perfil de luz) |
| 13 | `show stacks` | Todas as tarefas existem? | Uma linha por tarefa. Falta de pfi/psp = inicialização do IM incompleta |

Opcional, só se as anteriores forem normais e o scanner estiver parado: `in cam 0 6`, `in cam 1 6`, `in cam 2 6`, `in cam 3 6`. Compare os slots ocupados (A, B) com os vazios (C, D). Ressalva: o comando reescreve o latch de seleção (volátil). Resultado esperado por slot: NÃO VERIFICADO.

Se o console parar de responder: enviar o byte 0xBD (1.2) e anotar o "Current CS:EIP". Depois, só desligar.

### 3.3 Depois do backup duplo (não fazer agora)

- `set trace level sci 2` para ver mais linhas do pfi. Grava a flash.
- `selftest noerr` para terminar a inicialização apesar do erro (relatório 06). Grava SafeRam e, em modo selftest, a flash a cada boot. Voltar com `selftest off`.
- `test im 1` para forçar a reinicialização do chip 1394 e um bus reset. Volátil, mas mexe no hardware.

---

## 4. Log de boot esperado

Ordem do código (FATO na ordem das chamadas; texto das mensagens = strings do firmware). Linhas marcadas "(nível)" só saem com o nível de trace correspondente ≥ 1. Erros aparecem no meio, como "ERROR nn-nnn: ...". O número de câmeras N e outros detalhes variam.

| # | Linha (aprox.) | Origem HEX | Significado | Indica problema se... |
|---|---|---|---|---|
| 1 | `Starting exe...` | 0x42356 (main) | UART configurada; aplicativo vivo | Nada sai: parada no bloco de boot/monitor, antes do main, ou J12 não é o console |
| 2 | `OS started` | 0x4296B (ini) | Kernel e tarefa `ini` rodando | Para em 1: falha ao criar a tarefa ini ou no kernel |
| 3 | `pss setting suspend power down flag: ...` | 0x33490 | | |
| 4 | `err initializing...` | 0x20A4C | Console passa a aceitar comandos | Mensagem " (error: n)" = falha ao criar a tarefa |
| 5 | `pbl initializing...` | 0x45D1E | Tarefa de mensagens/exceções | |
| 6 | `ini Reading SafeRam.` + linhas "(lower)/(upper) SafeRam ..." | 0x42987.. | Leitura das duas cópias da EEPROM; escolhe a mais recente | "CRC error" nas duas, ou "read, failed" = EEPROM IC12 ou I2C (porta 0x2E0, P1.4) |
| 7 | `mml initializing...` | 0x37531 | Parâmetros | |
| 8 | `mmlGetPfbStartAdr=...`, `mmlGetFpgaStartAdr=...`, `mmlGetFlashBootStartAdr=...` | 0x37559.. | Endereços na flash | Valores padrão (0x180000 / 0xB0000) = áreas apagadas |
| 9 | `Flash: <fabricante> <dispositivo>` (`FLASH manufacturer..` com nível hts) | 0x401A8 / 0x5DCEB | ID da flash IC5 | "Unknown flash device type" (erro 99) |
| 10 | `dfs PMB0 validation succeeded` (nível mml) | 0x40B59 | Bloco de parâmetros válido | Erro 196 "(tried n times)" e despejo hex = PMB corrompido |
| 11 | `Hardware: SU<x><rev>`, `Serial number: ...`, `Using stored/default SCSI switch setting`, `Switches: KBD.., SCSI.., VAR.., REV..`, `Smart card scanner type: X` | 0x375EA.. | Identificação da placa, chaves, cartão | Erro 88 "HW identification error"; tipo de cartão errado |
| 12 | `dst No. of cold-boots updated`, `Number of reboots during self test: n` | 0x43BE2, 0x42DED | Contadores | n > 0 = selftest ligado |
| 13 | `pss initializing...`, `pts initializing...` | 0x33519, 0x555BD | | |
| 14 | `WARNING: FLASH boot sector is unprotected` | 0x5DD79 | Setor de boot sem proteção | Aparecer (risco, não falha) |
| 15 | `das initializing... done` | 0x59953 | Motor | |
| 16 | `Testing hardware...` | 0x42EAF | Só no caminho de teste completo | |
| 17 | `SU registers...` | 0x5EA9C | Registradores da SU | Erros 50-17..21 |
| 18 | `pkb Keyboard revision and dip setting x` | 0x296D8 | Painel | |
| 19 | `hsu initializing FPGAs...`, `Loading FPGA 6k...`, `Loading FPGA 20k...`, `Loading FPGA CB...` | 0x44FA8, 0x44A32.. | Carga dos FPGAs | Avisos e repetição; depois 50-77/78 (6k), 50-79/80 (20k), 40-75/76 (CB) |
| 20 | `Double buffer n kbytes...`, `CNTL RAM n bytes...`, `INDEX RAM not present`, `hts Gamma RAM test...`, `LIN RAM...`, `SD RAM init A ... done`, `AMP RAM...`, `LINE RAM...`, `Color space converter...`, `Position counter... obsolete`, `Data path... not supported` | 0x662EC..0x700DC | Testes de memória | " (xxxxh<>xxxxh)" = divergência; erros 40-39..50 (AMP/LINE RAM das câmeras) |
| 21 | `FPGA1 registers... OK`, `FPGA3 registers... OK` | 0x5EC6C, 0x5ED3C | | 50-81 |
| 22 | `FPGA CB registers... CBs found: AB` | 0x60A6C | Placas de câmera que responderam ao teste de eco | `CBs missing: X` → 40-35..38 (câmera X não achada). `CBs unexpected: X` → erro 147. Número certo em slots errados → 40-84 |
| 23 | `LMG board init.... OK` | 0x44348 | Placa de lâmpada/motor | " FAILED" |
| 24 | `LMx board: Variant=., Revision=., Status=xxxxh` | 0x42FC3 | Resposta da LM | `LM board communication failed` ou `type or revision not valid` → erro 220 |
| 25 | `err SIO0 initializing...` | 0x20BA8 | Enlace serial com a LM | |
| 26 | `hpc initializing PIC..` | 0x716AC | PIC | |
| 27 | `sci initializing...` | 0x54BBC | Interface (FireWire) | |
| 28 | `IMDB board with IEEE1394 present` | 0x55127 | ID 0x402 lido em 0x17FC | `IM board NOT present` ou `NOT known (xxxxh)` = barramento J21/CPLD |
| 29 | `REBOOTED` | 0xB1BB6 | O pfi viu em P2LTC o código de reboot por software (relatório 03, 2.1) | Aparecer depois de ligar da tomada (não deveria) |
| 30 | `1394 chip TSB43AA82 (xh) found` | 0xB7391 | Autoteste do chip passou | `ERROR 60-85: IMx, 1394 chip error` + "(failed to read chip ID..)" ou "(xxxxh: ..<>..)" |
| 31 | ` done` | 0x54BBC | | |
| 32 | `psn initializing...`, `pkb initializing...`, `ppw initializing...` + `PPW Week timer = ...`, `pop initializing... done`, `pad initializing...`, `pio initializing...` | 0x52CEC..0x34BC8 | Demais tarefas | " (error: n)" |
| 33 | `pts Motor Gymnastics for ACS` | 0x5527C | Só em alguns modelos/condições | |
| 34 | `pss clearing suspend power down flag: ...` | 0x334C8 | Fim das criações | |
| 35a | **Com erro ativo:** `ini system failed to initialize` + lista de erros + `dst SoftPower system :` e estatísticas | 0x430F1, 0x21388, 0x43E98 | Laço de falha (1.8); LED pisca pelo bit 10 da porta 0x260 | É o caso da falha. A lista diz o erro |
| 35b | **Sem erro:** `pad init adjust ...`, `pio paper not detected` (sem papel), estatísticas `dst` | 0x5AA2C, 0x34C78, 0x431AF | Fim normal | |
| 36 | (depois, a qualquer momento) `pfi1 bus reset` | 0xB328C | Bus reset visto pelo firmware; interrupção do IM funciona | Ausente com cabo ligado e PC listando o dispositivo = interrupção/IRQ do IM (H1 do relatório 03) |
| 37 | `pfi1 auto bus reset` | 0xB31F8 | Reset automático periódico | A cada ~20 s = nenhum ORB de comando chega (H3) |

---

## 5. Backup só lendo, pelo console

### 5.1 Resposta curta

**Não existe** comando de console que despeje em bruto a SafeRam (EEPROM 24C16), os blocos de parâmetros da flash (0x000000 e 0x010000) ou a flash inteira. FATO: os 164 tratadores foram inventariados; nenhum lê memória arbitrária. `mr` é um teste de AMP RAM e `wp` ajusta ponto de branco/preto (seção 2).

Por que não dá para improvisar:

- `in reg`/`inw reg` leem o **espaço de E/S**. A flash é mapeada em **memória** (0x400000). FATO (instrução `in`).
- A EEPROM é I2C por bit-banging: o clock é o bit 11 da porta 0x2E0 e o dado é P1.4 (relatório 05, 1.4). Ler exigiria escrever nessas portas com `out reg`, que é PROIBIDO e arriscado (0x2E0 também leva linhas do FPGA).

### 5.2 O que dá para salvar pelo console (cópia em texto, não byte a byte)

Útil como registro e para conferir o backup real depois. Não substitui o backup duplo.

| Comando | Conteúdo | Origem dos dados |
|---|---|---|
| `who are you`, `show sn` | Modelo, geração, série, carimbos | RAM e flash |
| `show saferam` | Estatísticas decodificadas | Cópia em RAM da SafeRam selecionada |
| `show pmb` | Bloco de parâmetros decodificado | Cópia em RAM (ver nota de 2.1) |
| `show trace levels` | Níveis de trace | PMB |
| `show csc`, `show gm`, `show stitchwires`, `show lpdisp`, `show lostpixels`, `adjmethod`, `show readjust`, `show setresolution`, `show max move speed`, `show paper jam timeout`, `show hol`, `show status` | Parâmetros e estado de calibração | RAM |
| `show trace` | Log desde o boot | Anel de saída |

### 5.3 Formatos e tamanhos (para o backup por programador)

| Área | Onde | Tamanho | Formato | Rótulo |
|---|---|---|---|---|
| SafeRam, cópia "lower" | EEPROM I2C, offset 0x000 | 0x15C = 348 bytes | Estrutura com CRC-32 e carimbo de tempo | FATO (relatório 05) |
| SafeRam, cópia "upper" | EEPROM, offset 0x400 | 348 bytes | Idem | FATO |
| EEPROM inteira | IC12 provável (24C16) | 2048 bytes | Ler tudo | DEDUÇÃO (tipo e chip) |
| Bloco de parâmetros 1 | Flash offset 0x000000 | Estrutura 0x638 = 1592 bytes; CRC sobre até 0x2000 | Setor de 64 KB | FATO |
| Bloco de parâmetros 2 | 0x010000 (top-boot 16 Mbit), 0x008000 (bottom-boot) | Idem | | FATO |
| Flash inteira | IC5 | 2 MB (ou 4 MB, conforme o ID) | Imagem plana; bloco de boot ~0x1D0000-0x1FFFFF | FATO / DEDUÇÃO (início do boot) |

### 5.4 Cuidados que valem para o backup

- O firmware **escreve a SafeRam sozinho**: a tarefa pss chama a atualização periódica (HEX 0x34494 → 0x428D8 → 0x42688) e todo reboot por comando salva a SafeRam (0x42602). FATO. Então a EEPROM muda com o uso; o backup é uma foto do momento.
- O firmware pode gravar o **bloco de parâmetros** quando há erro (registro de erros, 0x3B448; e 0x3B518 no boot em modo selftest e no laço de falha, 0x430D9-0x430E9, quando 0x3DCD8 retorna 1). FATO o código; a condição real neste aparelho é NÃO VERIFICADA. Consequência: comparar duas leituras pode mostrar diferença legítima no PMB ("Write counter" de `show pmb` ajuda a perceber).
- Outro caminho de leitura fora do console: o firmware aceita READ BUFFER por SCSI/SBP-2 (`hp815mfp-achados.md` seção 7). O que esse comando lê não foi conferido: NÃO VERIFICADO.

---

## 6. Pontos em aberto

1. Duração real do tick (5 ms) e, com isso, o tempo-limite de ~10 s da linha. Confirmar na bancada (deixar uma linha pela metade).
2. Se `show pmb 0/1` realmente cai sempre na cópia em RAM (análise do código diz que sim).
3. Efeito exato de `read scanner type`, `adjust`, `avg lp norm/ref`, `powerdown`, `pwr timer`.
4. Valores esperados de `in cam <slot> 6` para slot vazio e ocupado.
5. Em que condição 0x3DCD8 retorna 1 neste aparelho (registro de erros na flash).

## 7. Endereços citados (resumo)

| HEX | O quê |
|---|---|
| 0x204F8 | Interrupção de recepção SIO1; byte 0xBD = despejo |
| 0x20988 / 0x20998 | getchar não bloqueante / bloqueante |
| 0x20D88, 0x20E59, 0x20E98 | puts; teste da flag 0x8030; esvaziamento síncrono |
| 0x21638 | Tarefa `err`: linha, eco, menu oculto, esvaziamento do anel |
| 0x21488 | `show trace`: reenvio do anel |
| 0x2A358, 0x2A3B8, 0x2AA48 | OSTimeDly, OSTimeTick, interrupção do Timer 2 (vetor 0x73) |
| 0x3B3E8, 0x40A48, 0x40B98 | set trace level; abre e grava o PMB |
| 0x42478, 0x42602, 0x42688 | Reboot; chamada da atualização da SafeRam; atualização |
| 0x4312D-0x4317D | Laço de falha com OSTimeDly |
| 0x4627C | Leitor de argumentos numéricos |
| 0x4F7AC, 0x4F80C | Despachante; casamento por prefixo |
| 0x4FEAC, 0x4FF4C, 0x4FF9C, 0x4F8FC | Menu oculto: lista, validação, execução, laço |
| 0x5FC9C | Teste 23 "FRAM": escreve a EEPROM |
| 0xB1E0C | Status do pfi (`show scsi status`) |

---

## English summary

The console (SIO1, 8N1, ~111.6 kbaud) has no password or service level; the command table is chosen only by the smart-card value. Lines end with CR (LF ignored, BS must be 0x08, 64 chars max, ~10 s inter-character timeout); input is echoed, accepted commands answer " OK!", unknown ones " Ha!". A line starting with a digit opens a hidden test menu (two digits run immediately, an empty Enter repeats the last test; test 23 writes the SafeRam EEPROM). Output starts at "Starting exe..." and the console keeps accepting commands inside the "ini system failed to initialize" loop. `set trace level`/`tr` rewrite the flash parameter block and every reboot command writes the EEPROM, so they are forbidden before the double backup; no console command dumps SafeRam, parameter blocks or flash as raw bytes.
