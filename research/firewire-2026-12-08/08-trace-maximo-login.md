# 08 — Trace máximo para ver o login SBP-2: módulos, níveis, custo e roteiro

Data: 7→8/dez/2026 (noite). Só análise estática do firmware `6G_1094` (o scanner roda o Executable 1335) e dos logs de 7/dez. Nada foi digitado no scanner. Endereços "HEX" = offset no arquivo + 0x20000; strings de RAM resolvidas pela imagem de RAM inicializada (`tools/links/raminit.py`, lista ROMINIT em 0xD5420).

Rótulos: **[fato, endereço]** = lido no código ou no log; **[dedução]** = conclusão minha, ainda não conferida no scanner.

---

## Resumo

1. **Não é preciso gravar mais nada para ver o login.** O código do FireWire (pfi/dfi/hfi/ifi) só testa o nível do `sci` até **2**. O sci já está em **3** desde 7/dez, então todas as mensagens de 1394 já estão liberadas. Os níveis 3 e 4 do sci só acrescentam mensagens de USB e de SCSI paralelo, que a IMDB não tem. Nenhum teste de nível 5 foi achado em nenhum módulo.
2. **As linhas mais importantes do login saem até com sci = 0:** "pfi1 SBP LOGIN" (e QUERY_LOGINS, RECONNECT, LOGOUT…), "pfi1 MAN TX ERROR", "ifi MTERR", "pfi1 transaction error", "pfi1 bus reset" e "bus ID … error code". Logo, no teste das 16h53 (sci = 3, nenhuma linha), **o ORB de login não chegou a ser buscado pelo chip** — ou chegou com o flag de erro de self-ID ligado, hipótese que os logs desmentem (error code 0h).
3. **Não existe comando de trace só em RAM.** `set trace level` e `tr` com número mudam a RAM e gravam o PMB na mesma hora. `wp` e `mr` não escrevem memória. `show trace` só reenvia o que já saiu no console (anel de 64 KiB na RAM), sem detalhe extra.
4. **Achado novo e perigoso:** `tr <n>` (só um número) muda o nível de **todos os 12 módulos** de uma vez, com uma gravação para cada módulo que mudar. E `tr` com 3 ou mais palavras estoura um vetor de 2 posições na pilha.
5. **Custo de cada gravação:** um apagamento de setor da flash AMD AM29LV160DB. O contador está em ~3.143 gravações no total (~1.600 por setor), contra 1.000.000 garantidos por setor. O risco é desprezível. O PMB tem duas cópias (PMB0/PMB1), gravadas em revezamento. Gravar o mesmo valor que já está lá não grava nada.

---

## 1. Como o trace funciona no firmware

### 1.1 Onde ficam os níveis

- [fato, HEX 40896] O ponteiro do PMB em RAM é `[0x102B4]` = 0x49404. A cópia "padrão" (valores de fábrica) é apontada por `[0x4913C]`.
- [fato, tabela VA 0x4C6758, 12 entradas de 8 bytes: nome de 3 letras + índice] O nível do módulo `i` fica no byte `[[0x102B4] + 0x1C + i]`.
- [fato, HEX 4702C `show trace levels`, HEX 3B3E8] Todo teste de nível no código lê esse byte da RAM na hora (`mov reg,[0x102B4]` e depois `cmp byte [reg+0x1C+i], N`). Então **uma mudança na RAM vale na hora, sem reiniciar**.
- [fato, HEX 388C8–388F8, rotina do `show pmb`] O "(0)" em "Trace level sci: 3 (0)" é o **valor padrão de fábrica**, impresso só quando o atual é diferente. Não é "RAM × flash".

### 1.2 Tabela dos módulos

Contagem de testes = varredura linear do código procurando `cmp byte [PMB+off], N` com o ponteiro do PMB carregado de `[0x102B4]` logo antes. É **aproximada**: pega o padrão comum, mas não pega todos os casos ("?" = nível guardado num registrador, não resolvido).

| Módulo | Índice | Offset no PMB | Valor atual [fato, log 16h48 e 17h02] | Testes achados por nível (1/2/3/4/?) | O que imprime (pelas strings guardadas) |
|---|---|---|---|---|---|
| `ccd` | 0 | +0x1C | 0 | 83/105/94/1/12 | Câmeras, ajuste, perfis |
| `err` | 1 | +0x1D | 0 | 38/4/22/3/7 | Teclado/SIO0, SafeRam, estatísticas `dst`, "pbl received mail" |
| `hsu` | 2 | +0x1E | 0 | 17/31/5/0/4 | I²C, portas |
| `hts` | 3 | +0x1F | 0 | 2/4/0/0/0 | Testes de hardware, ID da flash |
| `mml` | 4 | +0x20 | 0 | 41/1/4/0/1 | **Gravações na flash** ("dfs PMB%c: Erasing, programming, verifying", "dfs skipping write (no changes)"), placa LM, smart card |
| `pad` | 5 | +0x21 | 0 | 19/0/0/0/0 | (painel/ajuste; não estudado) |
| `pio` | 6 | +0x22 | 0 | 3/2/0/1/3 | Estado do scanner ("pio %s: %s->%s" no nível 2), flags de suspensão ("pss …" no nível 1) |
| `pop` | 7 | +0x23 | 0 | 2/10/1/0/1 | Motor de papel |
| **`sci`** | 8 | **+0x24** | **3** (padrão 0) | 37/57/43/19/21 | **Interface com o PC: 1394 (pfi, dfi, hfi, ifi), USB (pus, dus, hus), SCSI (psi, prg, sci), comandos (psp, mrs)** |
| `sns` | 9 | +0x25 | 0 | 20/10/0/0/6 | Sensores, posição |
| `ppw` | 10 | +0x26 | 0 | 7/3/9/0/2 | Energia, timer semanal |
| `pcd` | 11 | +0x27 | 0 | 18/5/9/2/6 | Varredura, velocidade, "ML_PCD_SCSI_REQ" (nível 3) |

- [fato] Não há módulo `pfi`, `dfi` ou `1394`. **Tudo do FireWire responde ao `sci`.**
- [fato, varredura] Nenhum teste `>= 5` em nenhum módulo. [dedução] O nível 5 é aceito pelo comando, mas imprime o mesmo que o 4.

---

## 2. Mensagens do caminho 1394 / SBP-2 / SCSI por nível

Todas as strings abaixo existem no firmware (endereço do `push` da string entre parênteses). "%c" é o número da unidade ("1" na IMDB).

### 2.1 Nível 0 — saem sempre (sem teste de nível)

| Mensagem | Onde | Quando |
|---|---|---|
| `pfi1 SBP %s` (LOGIN, QUERY_LOGINS, RECONNECT, LOGOUT, ABORT TASK SET, LOGICAL UNIT RESET, UNDEFINED 0x…) | HEX B21C9 | ORB de gerenciamento aceito e o EUI-64 do PC já lido; antes de executar a função |
| `pfi1 MAN TX ERROR` | HEX B26B0 | Falha ou time-out de transmissão na máquina de gerenciamento; em seguida reinicia o chip |
| `pfi1 SBP TX ERROR` | HEX B2BF0 | Falha de transmissão na máquina de comandos |
| `pfi1 unsupported function %d` | HEX B2530 | Função de ORB de gerenciamento desconhecida |
| `pfi1 SBP status: %s` | HEX B2658 | **Sempre que o status não for zero** (ex.: "ACCESS DENIED", "RESOURCES UNAVAILABLE", "FUNCTION REJECTED"); com sci ≥ 1, também quando o status é "NO ADDITIONAL INFO" |
| `pfi1 bus reset` / `pfi1 bus ID %Xh, node ID %Xh of %d nodes, error code %Xh` | HEX B328C / B32EF | A cada bus reset. **Conferido:** aparecem no log de 16h27, com sci = 0 |
| `pfi1 transaction error: %08Xh` | HEX B3235 | Erro de transação do chip |
| `pfi1 auto bus reset` / `pfi1 unknown time-out issue` | HEX B31F8 / B3210 | Time-out da tarefa pfi |
| Transições com evento TX_ERROR (`pfi1 TX_ERROR: X->Y`) | HEX B2903–B2950 | Impressas mesmo com nível < 2 |
| `ifi DTERR`, `DRERR`, `ATERR`, `MTERR`, `CTERR1`, `CTERR2` | HEX B5649–B5812 | Erros de transação lidos no registrador 60h. **MTERR = o chip falhou ao buscar o ORB de gerenciamento no PC** |
| `dfi1 read empty ARF/MRF/CRF (%08Xh)` | HEX BB291, BB3B1, BB4A1 | Firmware foi ler uma fila vazia |
| `dfi1 ARF not empty`, `ATF not empty`, `timed-out waiting for data…`, `READ DATA LENGTH TRUNCATED`, `dfi AGENT RESET` | HEX BBDE4, BBD39, BBBC7, BBF20, BC35F | Erros/estados da camada do chip |
| `1394 chip TSB43AA82 (%01Xh) found` | HEX B7390 | Boot |

**Caso silencioso** [fato, HEX B571F–B5742]: quando o chip avisa "ORB de gerenciamento buscado" (MOREnd) e o flag `[0x60900]` vale 1, o firmware **descarta o ORB sem imprimir nada**, em qualquer nível. Esse flag vira 1 quando o "error code" do bus reset é diferente de zero (HEX B32FC–B330F). Nos logs de 7/dez ele foi sempre 0h, então esse descarte não aconteceu [dedução].

### 2.2 Nível ≥ 1

| Mensagem | Onde |
|---|---|
| `hfi chip ID: %08X %08X` | HEX B7329 |
| `WRITE CONFIG ROM %02X: %08X` / `READ CONFIG ROM %02X: %08X` | HEX B7681 / B76DF |
| `pfi1 ignoring mail %s: %s` (evento que a máquina de gerenciamento não trata) | HEX B2A6A |
| `pfi1 SBP status: NO ADDITIONAL INFO` (status OK do login) | HEX B2628–B2658 |
| `dfi1 saving id: %.8s %.16s` | HEX BAFDC |
| `dfi1 still %d quads in CRF`, `SendData %d`, `SendImage %d`, `ReadData (dma mode) %d`, `… direction mismatch` | HEX BC723–BD8CF |
| `psp1 READ: %02Xh %04Xh %u`, `psp1 RECEIVE DIAGNOSTIC`, `psp1 waitMailOkFail returning ML_SCI_TIMEOUT`, `psp1 buffer request failed` | HEX 2D081, 2F306, 2C833, 2CC18 |
| `mrs CHK_CONDITION read difference`, `mrs GOOD %08X` | HEX 54709 |

### 2.3 Nível ≥ 2 (o máximo usado pelo FireWire)

| Mensagem | Onde | Para que serve no login |
|---|---|---|
| **`pfi1 %s: %s->%s`** — transições da máquina de **gerenciamento** (eventos MANAGEMENT_REQ, ATX_DONE, CONTINUE, TX_ERROR, TOUT; estados IDLE, REQUEST, GET_EUI64, EXECUTE, STATUS) | HEX B297A–B29B5 | **Mostra cada passo do login** |
| `pfi1 %s: %s->%s` — transições da máquina de **comandos** (estados IDLE, CONNECTED, DATA_IO, STATUS; 13 eventos, entre eles SCSI_REQ, AGENT_WRITTEN, DTTEND, DRFEND) | HEX B307E–B30B5 | Depois do login |
| `pfi1 ML_PFI_AGENT_WRITTEN` | HEX B3266 | O PC escreveu no agente de comando (ORB_POINTER/DOORBELL) |
| `dfi1 set configuration` | HEX BA9B1 | Armação dos agentes |
| `dfi1 CAG0RDY updated` | HEX BB1FD | Agente de comando pronto |
| `dfi1 ReadRequest: %04X, %04X, %08X` + " (quadlet)/(block)" | HEX BBCE0, BBE7D | Leitura que o scanner faz no PC (ex.: buscar o EUI-64 do PC) |
| `dfi1 WriteRequest: %04X, %08X, %08X` + " (quadlet)/(block)" | HEX BC063, BC0B6 | Escrita do scanner no PC (resposta do login, bloco de status) |
| `dfi1 CRF status`, `OrbHigh`, `OrbLow`, `NextOrbHigh/Low`, `DataDescriptorHigh/Low`, `ReturnPacketControlInfo`, `scsi cdb: …` | HEX BB85C–BB9B0 | Cada ORB de comando SCSI |
| `dfi1 SendData/ReadData page mode` | HEX BCA31 etc. | Transferência de dados |
| `psp1 start` / `psp1 end` | HEX 2AF31 / 2B029 | Início/fim de cada comando SCSI |
| `mrs pre-status GOOD`, `forced GOOD`, `CHK_CONDITION err/mrs/pop` | HEX 54538 | Status SCSI devolvido |

### 2.4 Níveis 3 e 4 — nada de 1394

[fato, varredura do sci] Todos os testes de nível 3 e 4 do sci estão em código de **USB** (`pus`, `dus`, `hus`: HEX AB5A0–AE81A, B5F1E, B79AB–B8B5B) e de **SCSI paralelo / chip FAS466** (`psi`, `prg`, `sci sync setup`, `Int Scsi …`: HEX AF562–B06E8, B4F61–B51E5, B6A4B–B6FB5, BA178–BA56B). [dedução] A IMDB não tem esses chips; esse código não roda com ela. **sci = 2 e sci = 3 mostram exatamente o mesmo no FireWire.**

### 2.5 O que cada passo do login imprimiria (com o sci = 3 de hoje)

Tabela de transições montada em HEX B2706–B28F0 (entradas de 12 bytes: ação, próximo estado, código de erro) [fato]. O que cada ação faz por dentro é [dedução] pelo nome e pelas strings.

| Passo | Evento → transição | Linha esperada | Nível |
|---|---|---|---|
| 0. PC escreve no Management Agent (FFFF F001 0000) | — (o chip busca o ORB sozinho) | nenhuma. Se a busca falhar: `ifi MTERR` | 0 |
| 1. Chip termina a busca (MOREnd) | MANAGEMENT_REQ: IDLE→REQUEST (ação HEX B1F8C) | `pfi1 MANAGEMENT_REQ: IDLE->REQUEST` | 2 |
| 2. Scanner lê o EUI-64 do PC | ATX_DONE: REQUEST→GET_EUI64 (HEX B210C) | `dfi1 ReadRequest: …` + `pfi1 ATX_DONE: REQUEST->GET_EUI64` | 2 |
| 3. Resposta do PC chega | ATX_DONE: GET_EUI64→REQUEST (HEX B215C) | `pfi1 ATX_DONE: GET_EUI64->REQUEST` | 2 |
| 4. Executa a função | CONTINUE: REQUEST→EXECUTE (HEX B219C) | **`pfi1 SBP LOGIN`** | **0** |
| 5. Resposta do login e status no PC | ATX_DONE ou CONTINUE: EXECUTE→STATUS (HEX B259C) | `dfi1 WriteRequest: …` + transição; **`pfi1 SBP status: …`** | 2 / 0–1 |
| 6. Fim | ATX_DONE: STATUS→IDLE (HEX B266C) | `pfi1 ATX_DONE: STATUS->IDLE` | 2 |
| Falha em 1–5 | TX_ERROR ou TOUT → IDLE (HEX B269C) | **`pfi1 MAN TX ERROR`** + transição TX_ERROR, depois reinício do chip | **0** |
| 7. Primeiro comando | AGENT_WRITTEN | `pfi1 ML_PFI_AGENT_WRITTEN`, `dfi1 CAG0RDY updated`, `dfi1 OrbHigh…`, `dfi1 scsi cdb: 12 …` (INQUIRY), `psp1 start/end`, `mrs GOOD` | 2 |

[dedução forte] **Qualquer login que chegue ao firmware deixa no console pelo menos uma linha de nível 0**: `SBP LOGIN`, `MAN TX ERROR` ou `ifi MTERR`. Com o sci em 3, a sequência inteira (passos 1–7) já aparece.

---

## 3. Comandos de trace: o que gravam e o que não gravam

| Comando | Handler | Efeito | Grava flash? |
|---|---|---|---|
| `show trace levels` | HEX 4702C | Imprime os 12 níveis lendo a RAM | **Não** |
| `tr` (sozinho) | HEX 472FC → 4702C | Igual ao anterior | **Não** |
| `tr sci` (só nome, sem número) | HEX 47376–47410 | Imprime o nível de um módulo | **Não** |
| `show trace` | HEX 46D7C → 21488 | Manda de novo o anel de saída do console (RAM 0x23318, **64 KiB**; ponteiros 0x33438/3C/40) | **Não** |
| `show pmb` / `show pmb 0` / `show pmb 1` | HEX 46DCC → 38758 | Sem número: cópia da RAM. **0 e 1: os dois blocos na flash** (`[0x4B40C]`, `[0x4B408]`) | **Não** |
| `set trace level <mód> <0-5>` | HEX 470AC → 3B3E8 → 40B98 | Muda o byte na RAM e grava o PMB | **Sim, 1 gravação** (ou nenhuma, se o valor for igual) |
| `tr <mód> <n>` | HEX 47364 → 470AC | Igual ao `set trace level` | **Sim, 1** |
| **`tr <n>`** (só um número 0–5) | HEX 47420–47453 | Chama 3B3E8 para **cada um dos 12 módulos** | **Sim, até 12** (1 por módulo que mudar) |
| `wp …` / `mr …` | HEX 4C0CC / 4C17C | `wp` guarda 2 números em 0x5DCE0/E4 e liga um flag em 0x5DCE8 (`wp …off` desliga); `mr` chama HEX A70AC. **Nenhum dos dois escreve um endereço qualquer da RAM** | — |

Detalhes [fato]:
- **Não há caminho só em RAM.** HEX 3B41A escreve o byte na RAM e chama 40B98 logo em seguida. Nenhum comando de console escreve na RAM livremente (tabela HEX 0xCC908, 164 comandos conferidos).
- `set trace level`: o nome é comparado pelas 3 primeiras letras. O nível tem que ser um dígito de 0 a 5 e **o último caractere da linha**. Com espaço no fim, ou nível 6–9, responde " Ha!" e não grava (HEX 47199–471FC).
- O " OK!" **não prova que gravou**: 3B3E8 devolve 1 mesmo quando a verificação prévia 40A48 falha (RAM ≠ flash). Nesse caso não muda nada e registra o erro 0xC4 com um dump hexadecimal (HEX 40AAB–40B35). Conferir sempre com `show trace levels` e o "Write counter" do `show pmb`.
- O handler **não reinicia o scanner** (não há chamada de reboot em 470AC, 3B3E8 nem 40B98). [dedução] O reinício depois de "Set trace level sci 3 OK!" no log de 7/dez foi o desliga/liga para trocar a IMDB (os caracteres de lixo são típicos de queda de energia na serial). Isso se confirma amanhã olhando o "Time since boot" depois de um `set`.
- O analisador de números do `tr` (HEX 4627C) grava **um inteiro por palavra** num vetor de **2 posições** na pilha (HEX 4730D–47316), sem limite (HEX 463BE–463C9). `tr` com 3 ou mais palavras **escreve além do vetor** [fato pelo código; efeito no aparelho não verificado]. Nunca usar.
- O casamento de comando exige espaço ou fim de linha depois do nome: "show tracelevel" deu " Ha!" [fato, log 16h27]. Já "show trace level" (sem "s") caiu em `show trace` e despejou o anel [fato, log 16h27]. **Digitar exatamente `show trace levels`.**
- `show trace` não tem detalhe a mais: `printf` (HEX 20F38) formata até 256 bytes, e HEX 20D88 copia até 200 caracteres para o anel e manda o mesmo texto para a serial (HEX 20E98). [fato] O anel guarda só o que já foi impresso. Serve para recuperar linhas perdidas na tela (~6 s para 64 KiB a 111607 baud).
- [fato, HEX 20E98–20F28] O envio para a serial espera a UART em laço. [dedução] Com o sci alto durante uma digitalização, as linhas de nível 2 por comando SCSI deixam o scanner mais lento. Depois que o FireWire funcionar, baixar o sci antes de digitalizar de verdade.

---

## 4. Custo de uma gravação do PMB

Rotina HEX 40B98 [fato]:
1. Copia a rotina de comparação para a RAM e compara o PMB da RAM (0x638 bytes) com o bloco atual da flash. **Se for igual: "dfs skipping write (no changes)", não grava** (HEX 40BDE–40C0D).
2. Senão: soma 1 ao "Write counter" (+4 no PMB), recalcula o CRC-32, **apaga o outro bloco**, programa palavra por palavra (com interrupções desligadas, HEX 40E3C), verifica e passa esse bloco a ser o atual (HEX 40E18–40E24). PMB0 e PMB1 se revezam.
3. Durante a gravação liga um flag de suspensão (HEX 33618 com 8, desliga em 336C8).
4. As mensagens "dfs PMB%c: Erasing, programming, verifying" só aparecem com **mml ≥ 1**. Com mml = 0 a gravação é silenciosa.

Desgaste:
- [fato, datasheet AMD Am29LV160D, via [dtsheet.com](https://dtsheet.com/model/785011)] Mínimo garantido de **1.000.000 ciclos de gravação por setor**. Retenção de 20 anos a 125 °C. Na versão "B" (setor de boot embaixo), os primeiros setores são SA0 = 16 KB, SA1 = SA2 = 8 KB e SA3 = 32 KB.
- [fato, logs] "No of writes to Flash PMB: 3142 → 3143"; "Write counter" 1016 → 1017. [dedução, junto com links/05: PMB0 no offset 0x000000 e PMB1 no 0x008000 da flash = setores SA0 e SA3] São ~1.600 apagamentos por setor em 25 anos de uso: **0,16 % da vida garantida**. Algumas gravações a mais não fazem diferença.
- Risco real: faltar energia **durante** os ~1–2 s de apagar/programar. O bloco que estava sendo gravado fica inválido, mas o outro continua bom. O boot escolhe o válido ("Both PMB's valid, using PMB1" / validação HEX 40B47) [fato]. [dedução] Não mexer em cabos nem na fonte logo depois de um `set`, e esperar o " OK!".
- Lembrete [fato, resumo 7/dez]: o PMB já foi reescrito com os padrões no boot 6 ("format 3→2"). Os valores próprios deste scanner já se perderam. O backup de amanhã vale como ponto de partida, não como recuperação.

---

## 5. Configuração recomendada

**Não mudar nada.** O estado atual (sci = 3, o resto em 0, `halt adjust on`) já é o trace máximo útil para o login SBP-2.

- sci = 2 ou 3: idênticos para a IMDB. Baixar de 3 para 2 custaria uma gravação sem ganho.
- sci = 4 ou 5: só USB/SCSI paralelo. Não ajuda.
- Outros módulos: nenhum imprime algo do 1394. Opcionais **depois** que houver login:
  - `pio` = 2: transições de estado do scanner (ver se um comando SCSI é recusado por NOT_READY). Custa 1 gravação.
  - `mml` = 1: ver no console as próprias gravações do PMB. Custa 1 gravação e enche o boot de linhas de lente/perfil.
- O que **não** existe e faria falta: trace de "escrita do PC recebida" (AgntWr) antes do MOREnd. A prova de que a escrita chegou ao chip continua sendo a leitura dos registradores (`inw reg`, guia `docs/pt-BR/firewire-teste-pelo-console.md` §7c).

---

## 6. Ordem exata para amanhã (nenhuma gravação)

Antes: `picocom -b 111607 -g AAAA-MM-DD-HHMM-login.txt /dev/ttyUSB0`. Um comando por linha, em minúsculas. Esperar a resposta antes do próximo. Nunca começar com dígito, `+`, `/`, `*` ou `-`. Nunca Enter em linha vazia.

1. `show trace levels` → esperar `sci: 3`, o resto 0. (Se o sci não estiver em 3, parar e avisar: nada de gravar sem decisão do Rafael.)
2. `show pmb` → backup da cópia da RAM (anotar "Write counter").
3. `show pmb 0` → backup do bloco 0 na flash.
4. `show pmb 1` → backup do bloco 1 na flash.
5. `show saferam` → anotar "No of writes to Flash PMB".
6. `show status` (anotar "Time since boot") e `show errors`.
7. `show scsi status` → "Login node ID: 3Fh" (sem login).
8. Teste de login do guia firewire-teste-pelo-console §7 (a)–(c), sem tocar no cabo depois de (b). Olhar o console durante o "Ativar" do driver (ou o `modprobe firewire_sbp2` no Linux).
9. Logo depois: as leituras `inw reg` de §7(c) (c2–c10). Elas vêm antes do `show trace`, porque um bus reset apaga os bits presos.
10. `show trace` → reenvia os últimos 64 KiB do console, como segunda cópia de tudo.
11. `show scsi status` e `show trace levels` (confirmar que nada mudou).
12. Copiar o arquivo do picocom para `logs/console/`, **apagando o GUID/EUI-64** (aparece em `show scsi status` e na Config ROM).

Leitura do resultado:
- `SBP LOGIN` + `SBP status: NO ADDITIONAL INFO` → login aceito. O problema está nos comandos (ver as linhas `dfi1 scsi cdb` / `mrs`).
- `MAN TX ERROR` ou transição `TX_ERROR`/`TOUT` → o ORB chegou, mas a conversa de volta com o PC falhou (leitura do EUI-64 ou escrita do status).
- `ifi MTERR` → o PC escreveu, mas o chip não conseguiu buscar o ORB na memória do PC.
- Nada (como às 16h53) → a escrita do PC não terminou em MOREnd no chip. Confirmar pelos registradores (MRFThere, MTErr, ARFRxd).

---

## 7. Como voltar aos valores originais (quando acabar o trabalho no FireWire)

Valores antes de 7/dez [fato, logs 16h27/16h40]: os 12 níveis em 0; halt adjust desligado; write counter 1016.

1. Backup de novo (passos 1–5 da seção 6).
2. `set trace level sci 0` → esperar " OK!". **1 gravação.**
3. `show trace levels` → sci 0. `show pmb` → write counter +1.
4. `halt adjust off` (fora do escopo deste estudo; só quando o stitching estiver resolvido) → **1 gravação**.

Total: **2 gravações** para voltar ao original. `tr 0` faria o mesmo que o passo 2 (os outros 11 módulos já estão em 0: "skipping write"), mas **não usar**: um número digitado errado (ex.: `tr 3`) liga todos os módulos e grava até 12 vezes.

---

## 8. Correções a documentos existentes

- `docs/pt-BR/firewire-teste-pelo-console.md` §0 e §6: "o sci=3 é o que faz o firmware imprimir as mensagens do FireWire". **Parcial.** Bus reset, bus ID, SBP LOGIN, MAN TX ERROR e ifi MTERR saem com sci = 0 (log de 16h27 já mostrava "pfi1 bus reset" com sci 0). O sci libera a Config ROM (≥ 1) e as transições/ORBs (≥ 2).
- Mesmo guia, §6 linha 13: "grava o PMB e reinicia". **O handler não reinicia** (seção 3).
- Mesmo guia, §6 linha 110: "`tr` com argumento grava". Completar: `tr <n>` muda os 12 módulos; `tr <nome>` só lê; `tr` com 3 ou mais palavras estoura o vetor da pilha.
- `docs/pt-BR/hp815mfp-registro-de-testes.md` (16h53): a dúvida "ou o nível 3 do sci não imprime o login" está resolvida. O login imprime em qualquer nível.

## 9. Limites

- Análise estática do pacote `6G_1094`. Não está provado que a imagem instalada seja byte a byte igual, embora a versão bata (Executable 1335).
- A varredura de testes de nível é linear. Pode ter perdido testes com o nível guardado em registrador ou em variável. Para as strings de 1394 citadas, a guarda foi conferida uma a uma no disassembly.
- O que cada ação da máquina de gerenciamento (B1F8C, B210C, B215C, B259C) faz por dentro não foi rastreado instrução por instrução: [dedução] pelo nome dos estados e pelas strings.
- Endurance: dado do datasheet AMD Am29LV160D lido numa cópia em agregador ([dtsheet.com](https://dtsheet.com/model/785011)), não no PDF do fabricante.

## Fontes

- Firmware `6G_1094.bin` (local, não publicar): tabela de módulos VA 0x4C6758; `show trace levels` 4702C; `set trace level` 470AC; 3B3E8; 40A48; 40B98; `tr` 472FC; analisador 4627C; `show trace` 46D7C/21488; printf 20F38/20D88/20E98; `show pmb` 46DCC/38758; `wp`/`mr` 4C0CC/4C17C; máquina de gerenciamento pfi B26EC–B2A7B (tabela B2706–B28F0); máquina de comandos B2FF6–B3130; tarefa pfi B318C–B3336; tarefa ifi B54BC–B5843; dfi BA99D–BD912.
- Logs: `logs/console/2026-12-07-1627-console-arquivo-picocom.txt` (sci 0, "pfi1 bus reset"), `…-1636-1718-console-mudar-trace-arquivo-picocom.txt`, `…-1648-boot-IMDB-rafael-sci3.txt`.
- Documentos: `docs/pt-BR/firewire-teste-pelo-console.md`, `docs/pt-BR/hp815mfp-resumo-2026-12-07.md`, `docs/pt-BR/hp815mfp-registro-de-testes.md`, `analysis/links/03-firewire-imdb-sbp2.md`, `analysis/links/05-boot-flash-reset-serial.md`, `analysis/pt-BR-raw/console.md`.
- AMD Am29LV160D, ficha técnica (endurance e mapa de setores), cópia em https://dtsheet.com/model/785011.
