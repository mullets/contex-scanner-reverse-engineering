# 01 — Caminho do login SBP-2 no firmware: interrupção, máquina de estados, recusas e o efeito do NOT_READY

Data: 7→8/dez/2026 (noite). Só análise estática. Nada foi digitado no scanner, nenhuma placa foi tocada.

- Imagem estudada: `6G_1094.bin`, extraída do pacote `fw60060-1094`. **[fato, HEX 1CFFC0: string "Sep 23 2005 … 1094"]** É o **Executable 1094**. O scanner roda o **Executable 1335** (05/nov/2007) [fato, log 16h48]. Todo endereço abaixo vale para o 1094. Na seção 6 estão as diferenças de comportamento entre o 1094 e o 1335 que já aparecem nos logs.
- Endereços "HEX" = offset no arquivo + 0x20000 (VA = HEX + 0x400000). Strings de RAM resolvidas pela imagem de RAM inicializada (`tools/links/raminit.py`, lista ROMINIT em 0xD5420) e pelo `tools/links/fwq.py`.
- Datasheet TI citado como "DS §x" (SGLS221, TSB43AA82A-EP, o mesmo de `analysis/links/03`). Manual Contex não foi usado aqui.
- Rótulos: **[fato, endereço]** = lido no código, no DS ou no log. **[dedução]** = conclusão minha, ainda não conferida no scanner.
- Complementa `analysis/links/03-firewire-imdb-sbp2.md` (§4) e o arquivo irmão `08-trace-maximo-login.md` (níveis de trace). Aqui o foco é o **caminho completo**, as **condições de recusa** e o **NOT_READY / halt adjust**.

---

## Resumo

1. **No 1094, o login não depende do estado do scanner.** O código 1394 (pfi/dfi/ifi, HEX B1A5C–BD905) nunca lê o modo do scanner `[0x47A60]`, a mailbox do `pss` `[0x47A88]`, o vetor de erros ativos (0x22D28…), o código do módulo de erros `[0x22C00]`, o flag de halt adjust (PMB+0x2BC) nem nada de papel. Do PMB ele só lê o nível de trace do `sci` (PMB+0x24) [fato, varredura de referências absolutas, seção 5]. ERROR 32-144, NOT_READY e `halt adjust on` **não bloqueiam o login** nesse código.
2. **Só quatro coisas fazem o firmware ignorar ou recusar um ORB de gerenciamento** (seção 3): (a) o bit Int do registrador 0Ch não ligado; (b) MOREnd com a MRF vazia; (c) self-ID com erro (`[0x60900]=1`); (d) a máquina de estados de gerenciamento fora de IDLE. A recusa com status SBP-2 só acontece por EUI-64 diferente (status 8 no LOGIN, status 4 no RECONNECT) ou por função desconhecida (status 1). Os itens (a)–(c) são descartes silenciosos. Os logs de 7/dez excluem (c) ("error code 0h") e (d) (`show scsi status` = "IDLE,IDLE").
3. **Com sci = 3, um login que chegasse ao chip deixaria rastro no console**, mesmo que o firmware o recusasse. A primeira linha seria `pfi1 ML_PFI_AGENT_WRITTEN` (nível ≥ 2, HEX B3266). Ela sai para **qualquer** escrita do PC num registrador de agente, antes de qualquer decisão do firmware. Depois viriam `pfi1 bus reset time: …` e `pfi1 SBP LOGIN`, que saem sem teste de nível (HEX B2011, B21C9). Nenhuma delas apareceu às 16h53 nem depois.
4. **O registrador 44h confirma isso pelo hardware.** O chip liga MAgtBsy ao começar a buscar um ORB de gerenciamento (DS §7.2.1). No 1094 só o firmware o desliga, e só no fim do status (HEX B266C) ou depois de "MAN TX ERROR" (HEX B269C), via HEX BC60C. Às 17h02 o MAgtBsy estava em 0, o contador de MT errors em 0 e não houve "auto bus reset" nem regravação da Config ROM. **[dedução forte]** O chip não começou nenhuma busca de ORB de gerenciamento desde o boot. A escrita de 8 bytes do PC em FFFF F001 0000 não foi aceita pelo agente, ou nunca foi enviada.
5. **Limite:** o 1335 é outro código. Os logs mostram pelo menos duas diferenças de comportamento no tratamento de bus reset (seção 6). Uma trava de NOT_READY no 1335 não pode ser descartada só pela leitura do 1094. Mas ela precisaria agir depois da escrita do PC chegar ao chip. Antes disso, MAgtVld = 1 e Bsy0 = 0 mostram o agente de hardware armado e livre. Uma trava depois da escrita deixaria rastro (MAgtBsy preso, ou as linhas acima).
6. **Teste mais decisivo** (seção 7): uma tentativa de login pelo Linux, com o console J12 gravando (sci = 3 já está) e três leituras logo depois (`inw reg 0x108c`, `inw reg 0x10c4`, `show scsi status`). Isso separa "escrita não chega ao chip" de "chip busca, firmware descarta" e de "firmware responde". Variante mais direta: uma única escrita crua de 8 bytes no agente (`firewire-request`), que mostra o ack/rcode do lado do PC. É uma escrita volátil no chip, então só com aprovação do Rafael.

---

## 1. Visão geral do caminho (1094)

```
PC: escrita de bloco de 8 bytes em FFFF F001 0000 (endereço do ORB de login)
 └─ TSB43AA82: agente de gerenciamento (MAgtVld=1) → AgntWr=1; liga MAgtBsy;
    lê 32 bytes do ORB no PC (Auto Block Read); guarda na MRF → MOREnd=1   [DS §7.2, §3.4.4]
     └─ XINT → IRQ8 → vetor 0x70 → tratador HEX B59AC → mailbox [0x61104]
         └─ tarefa ifi "ServiceIsr" (HEX B54BC): lê/limpa 0Ch, traduz em mensagens
             ├─ AgntWr  → msg 0x0C → pfi: "ML_PFI_AGENT_WRITTEN" (sci≥2)
             └─ MOREnd  → msg 0    → pfi: máquina de gerenciamento (HEX B26EC)
                 IDLE ─MANAGEMENT_REQ→ B1F8C: lê 11 quadlets da MRF; LOGIN → lê EUI-64 hi do PC
                 REQUEST ─ATX_DONE→ B210C: guarda hi; lê EUI-64 lo
                 GET_EUI64 ─ATX_DONE→ B215C: guarda lo; posta CONTINUE
                 REQUEST ─CONTINUE→ B219C: "SBP LOGIN"; aceita/recusa; resposta de login (12 bytes)
                 EXECUTE ─ATX_DONE/CONTINUE→ B259C: bloco de status (8 bytes)
                 STATUS ─ATX_DONE→ B266C: para o watchdog; libera MAgtBsy (BC60C) → IDLE
```

---

## 2. Passo a passo com endereços e mensagens

### 2.1 Interrupção e tarefa `ifi` (HEX B54BC)

- [fato, B54D2] A tarefa espera na mailbox `[0x61104]`, alimentada pelo tratador do slot 1 (HEX B59AC, vetor 0x70, IRQ 8; ver links/03 §2.1).
- [fato, B553D–B5575] Lê o registrador 0Ch (offset 0x18, constante HEX D4DF4). Se o bit **Int** (TI 0, máscara HEX D4DF8 = 80000000h) estiver em 0, volta a esperar sem fazer nada.
- [fato, B557B–B55F9] Lê o 60h (transaction timer, HEX D4EC0) e o 38h (MRF status, HEX D4E58). Depois **escreve de volta o valor inteiro do 0Ch**, o que zera todos os bits de evento (inclusive os fora da máscara). É por isso que uma leitura posterior de 0Ch não prova nada sobre eventos antigos.
- Tradução dos bits (todas [fato]). As linhas "ifi …" saem **sem teste de nível** e cada uma soma 1 num contador que o `show scsi status` mostra:

| Bit do 0Ch (máscara HEX) | Condição extra | Mensagem ao pfi | Console / contador | Endereço |
|---|---|---|---|---|
| Breset TI2 (D4DFC) | — | 0x40000000 | (pfi imprime "bus reset") | B55FA |
| Endslf TI4 (D4E00) | — | 0x20000000 | (pfi imprime "bus ID …") | B561C |
| DTFEnd TI28 (D4E14) | DTErr TI8 do 60h | 3 / sem erro: 1 | "ifi DTERR", DT errors | B5635 |
| DRFEnd TI29 (D4E18) | DRErr TI9 | 3 / 1 | "ifi DRERR", DR errors | B5678 |
| ATFEnd TI24 (D4E04) | ATErr TI10 | **1 nos dois casos** | "ifi ATERR", AT errors | B56BB |
| **MOREnd TI26 (D4E0C)** | MTErr TI11 | 3 | "ifi MTERR", **MT errors** | B5706 |
| **MOREnd** sem MTErr | **MRFEmp (TI3 do 38h, D4E5C) = 1** | **nenhuma (descarte silencioso)** | nada | B571F |
| **MOREnd** sem MTErr | **`[0x60900]` = 1** (self-ID com erro) | **nenhuma (descarte silencioso)** | nada | B5727 |
| **MOREnd** normal | — | **0 = MANAGEMENT_REQ** | nada | B5730–B573D |
| COREnd TI27 (D4E10) | CTErr TI12 | 3 / 5 (ORB de comando) | "ifi CTERR1/2", CT1/CT2 errors | B5745–B5838 |
| **AgntWr TI31 (D4E1C)** | — | **0x0C** | (pfi imprime com sci ≥ 2) | B5843 |

- [fato, DS §3.4.4 bit 31] AgntWr liga quando "os registradores de qualquer agente, de comando **ou de gerenciamento**", são escritos. [fato, BADE4] Ele está na máscara que o firmware habilita (A80000BDh).
- [dedução] Num ATErr a mensagem continua sendo ATX_DONE (1). A máquina de gerenciamento segue em frente com o que estiver na ARF, e o erro só aparece como "ifi ATERR" e no contador.

### 2.2 Tarefa `pfi` (HEX B318C): despacho das mensagens

- [fato, B31C8] Espera na mailbox do pfi. Com `[pfi+0x86C] ≠ 0` (vale 1 depois de todo bus reset, HEX B1CE1) o timeout é de 20 s. No timeout imprime **"pfi%c auto bus reset"** (sem teste de nível, B31F8) e chama o método +8 = HEX B1D3C.
- [fato, B3222–B323F] Resultado com o bit 31 ligado: **"pfi%c transaction error: %08Xh"** (sem teste de nível), tratado como mensagem 3.
- [fato, B3280–B3291] Mensagem 0x40000000: **"pfi%c bus reset"** (sem teste de nível) e método +4 = HEX B1C7C.
- [fato, B32A7–B330F] Mensagem 0x20000000: **"pfi%c bus ID %Xh, node ID %Xh of %d nodes, error code %Xh"** (sem teste de nível). Faz `[0x60900] = 1` se o BRFErr_Code ≠ 0, senão `= 0`.
- [fato, B3247–B327B] Mensagem 0x0C: **"pfi%c ML_PFI_AGENT_WRITTEN"** só se `[[0x102B4]+0x24]` (nível do sci) ≥ 2. Depois chama dfi+0x1C = HEX BB0DC: se MAgtBsy estiver ligado, não faz nada; senão rearma CAg0Rdy e, com sci ≥ 2, imprime "dfi%c CAG0RDY updated" (BB1FD).
- [fato, B331B–B3339] Roteamento das demais mensagens:
  - mensagem **0** → sempre para a máquina de gerenciamento HEX B26EC;
  - mensagens 1–5 com a máquina de gerenciamento em **IDLE** (`[pfi+0x870] = 0`) → máquina de comandos HEX B2C2C;
  - mensagens 1–5 com a máquina de gerenciamento **fora de IDLE** → HEX B26EC.

### 2.3 Máquina de estados de gerenciamento (HEX B26EC, tabela em RAM 0x5F6D0)

[fato] A tabela é montada na primeira chamada (B2706–B28F0). São 5 estados × 5 eventos, 12 bytes por célula: ação, próximo estado e código de erro. Os nomes vêm de RAM 0x1F21C (eventos) e 0x1F250 (estados).

| Estado \ evento | MANAGEMENT_REQ (0) | ATX_DONE (1) | CONTINUE (2) | TX_ERROR (3) | TOUT (4) |
|---|---|---|---|---|---|
| IDLE | B1F8C → REQUEST | — | **erro 0xD8** | B269C → IDLE | B269C → IDLE |
| REQUEST | **erro 0xD8** | B210C → GET_EUI64 | B219C → EXECUTE | B269C → IDLE | B269C → IDLE |
| GET_EUI64 | **erro 0xD8** | B215C → REQUEST | **erro 0xD8** | B269C → IDLE | B269C → IDLE |
| EXECUTE | **erro 0xD8** | B259C → STATUS | B259C → STATUS | B269C → IDLE | B269C → IDLE |
| STATUS | **erro 0xD8** | B266C → IDLE | **erro 0xD8** | B269C → IDLE | B269C → IDLE |

- [fato, B296C–B2A02] Célula com código de erro: `errorf(0xD8, " (%s: %s)", evento, estado)` (HEX 214F8/215F8) e depois o método +4 do pfi (B1C7C, reinicialização sem pulso de reset). O índice 0xD8 = 216 = **"ERROR 50-217: pfi event"**, sense 0x4A012, flag 0: não trava o scanner (`analysis/pt-BR-raw/erros.md`). O texto sai sempre no console, por exemplo "ERROR 50-217: pfi event (MANAGEMENT_REQ: REQUEST)".
- [fato, B2974–B29B5] Toda transição normal imprime **"pfi%c %s: %s->%s"** (evento: estado→próximo) com sci ≥ 2. [fato, B2903–B2950] Transições por **TX_ERROR saem sempre**: com sci < 2 por um ramo próprio, com sci ≥ 2 pelo ramo normal.
- [fato, B2A3A–B2A6F] Evento ≥ 5 (por exemplo um ORB de comando chegando no meio de uma transação de gerenciamento): **"pfi%c ignoring mail %s: %s"** com sci ≥ 1. A mensagem é descartada.
- [fato, B1FB4 → HEX 5A48C] Ao sair de IDLE, a ação B1F8C arma um temporizador do módulo `pto`: 45 × (1.000.000/5000) = 9000 ticks = **45 s** (200 ticks/s, como em links/03 §4.2), mensagem 4 = TOUT na mailbox do pfi. É parado em B266C e B269C (HEX 5A57C). [dedução] Uma transação que trava num estado intermediário termina em TOUT depois de 45 s, com "MAN TX ERROR" e reinicialização completa.

### 2.4 Ações (o que cada uma faz e imprime)

**B1F8C — REQUEST (MANAGEMENT_REQ em IDLE)**
- [fato, B1FBC–B1FDC] Status provisório 0xFF. Lê 11 quadlets da MRF por dfi+0x20 = HEX BB33C. Se a MRF estiver vazia nessa hora: **"dfi%c read empty MRF (%08Xh)"** (sem teste de nível, BB3B1).
- [fato, B1FDE–B20A3] No **primeiro** ORB depois de um bus reset (`[pfi+0x9F4] = 1`): **"pfi%c bus reset time: %d, node ID: %Xh"** (sem teste de nível, B2011). Se já existe login: **"pfi%c bus reset timeout: 1 sec, elapsed: %d sec"** (B2060). Se passou mais de 1 s: **"pfi%c reconnect time-out"** (B2081) e o login é esquecido (node 0xFFFF, EUI-64 todo em uns).
- [fato, B20AD–B210B] Função = byte `[pfi+0x896] & 0xF`.
  - **LOGIN (0)**, ou **RECONNECT (3) com login existente**: pedido de leitura de quadlet ao PC em FFFF F000 040C (EUI-64 hi) por dfi+0x40 = HEX BBC9C. Com sci ≥ 2 imprime **"dfi%c ReadRequest: …"** e " (quadlet)" (BBCB5, BBE7D).
  - Demais funções, e RECONNECT sem login: posta CONTINUE direto.
- [fato, BBD39–BBE30] Se a ATF ou a ARF não estiverem vazias antes do pedido: "dfi%c ATF not empty" / "dfi%c ARF not empty" e " and could not be cleared" (sem teste de nível).

**B210C / B215C — GET_EUI64**
- [fato] Leem 4+1 quadlets da ARF (dfi+0x28 = HEX BB21C; ARF vazia → **"dfi%c read empty ARF (%08Xh)"**, sem teste de nível, BB291). Guardam EUI-64 hi em `[+0x928]` e lo em `[+0x92C]`. B210C pede a leitura de FFFF F000 0410 e B215C posta CONTINUE.

**B219C — EXECUTE (despacho da função)**
- [fato, B21C9] **"pfi%c SBP %s"**, com o nome da tabela RAM 0x1F274 (LOGIN, QUERY_LOGINS, RECONNECT, LOGOUT, ABORT TASK SET, LOGICAL UNIT RESET 0xE, UNDEFINED 0x…). **Sem teste de nível.**
- **LOGIN** (B21F7–B231B):
  - [fato] É aceito se não há login (`[+0x93A] = 0xFFFF`) ou se o EUI-64 lido é igual ao guardado. Senão: status **8 RESOURCES UNAVAILABLE** (B224E). O ramo de status 4 em B222E é inalcançável (repete a mesma comparação).
  - [fato] Não há validação de LUN, senha, exclusive, tamanho da resposta nem do bit notify. O firmware também não testa estado do scanner (seção 5).
  - [fato, B226E–B22AE] Aceito: escrita de bloco de 12 bytes no endereço de resposta (0x000C0000, 0x0000FFFF, 0xF0010040), por dfi+0x44 = HEX BC02C. Com sci ≥ 2 imprime "dfi%c WriteRequest: …" e " (block)".
  - [fato, B22C8–B230B] Copia o contexto para o login ativo, imprime **" - node ID: %Xh, EUI64: %X%08Xh (%d sec)"** (sem teste de nível; contém o EUI-64 **do PC**) e chama dfi+0x48 = HEX BC3AC (agente de comando, links/03 §4.3 item 7).
- **RECONNECT** (B231C–B23A9): sucesso só com login existente e EUI-64 igual (" - node ID: %Xh, EUI64: %X%08Xh", sem teste de nível). Senão status **4 ACCESS DENIED** (B250E).
- **LOGOUT** (B23AE) / **ABORT TASK SET** (B23EA) / **LOGICAL UNIT RESET** (B24B9): exigem o mesmo node ID do login. Senão status 4 (B242B / B250E).
- **QUERY_LOGINS** (B2437): resposta de 16 bytes; sem teste de identidade.
- Função fora da tabela: **"pfi%c unsupported function %d"** (sem teste de nível, B2530), status **1 REQUEST TYPE NOT SUPPORTED**.

**B259C — STATUS**
- [fato] Bloco de 8 bytes para a status FIFO do PC: `((0x41 << 8 | status) << 16) | ORB_hi`, `ORB_lo` (src = 1, resp = 0, len = 1, sbp_status = status). Num login aceito, guarda o endereço da status FIFO em `[0x5F6BC]/[0x5F6C0]` para os comandos seguintes.
- [fato, B2619–B265D] **"pfi%c SBP status: %s"** (tabela RAM 0x1F2B4): com sci ≥ 1 **ou sempre que status ≠ 0**. Uma recusa (8, 4, 1) aparece, portanto, em qualquer nível de trace.

**B266C — fim**: para o watchdog `pto`, chama dfi+0x60 e dfi+0x58 = **HEX BC60C, que zera MAgtBsy (TI1) e DrBSnp (TI20) no 44h** (constantes HEX D4E7C/D4E84).

**B269C — erro de transmissão ou TOUT**
- [fato] **"pfi%c MAN TX ERROR"** (sem teste de nível). Para o watchdog, chama dfi+0x24, libera o agente (BC60C) e chama o método +8 do pfi (HEX B1D3C).
- [fato, B1D3C] B1D3C para a tarefa SCSI, chama dfi+0x10 (para o chip, pulso de reset, pedido de bus reset), espera **7 × 1 s** e roda HEX BACDC de novo: "set configuration" e regravação da Config ROM. Com sci ≥ 1 isso reimprime **"WRITE/READ CONFIG ROM …"** (B767B, B76DA).

---

## 3. Em que condições o firmware recusa ou ignora um login

| # | Condição | Efeito | Rastro no console | Rastro no hardware | Excluída em 7/dez? |
|---|---|---|---|---|---|
| R1 | Bit Int do 0Ch = 0 quando a tarefa acorda (B5575) | Evento ignorado nessa volta | Nenhum | Bits continuam pendentes até a próxima interrupção | [dedução] Improvável: Int é o OU dos bits habilitados (DS §3.4.4) |
| R2 | MOREnd com MRFEmp = 1 (B571F) | ORB descartado em silêncio | Nenhum | **MAgtBsy fica em 1** (ninguém libera) | Sim, pelo MAgtBsy = 0 às 17h02 [dedução forte] |
| R3 | MOREnd com `[0x60900]` = 1, self-ID com erro (B5727) | ORB descartado em silêncio | Antes: "error code ≠ 0h" | **MAgtBsy fica em 1** | Sim: todos os self-ID com "error code 0h" [fato, logs] |
| R4 | Máquina de gerenciamento fora de IDLE quando chega MANAGEMENT_REQ | ERROR 50-217 e reinicialização do pfi | "ERROR 50-217: pfi event (MANAGEMENT_REQ: …)" | — | Sim: "1394 unit 1 (IDLE,IDLE)" e nenhum ERROR 50-217 [fato, log 17h02] |
| R5 | Já existe login de outro EUI-64 | Status 8 RESOURCES UNAVAILABLE | "pfi1 SBP LOGIN" + "pfi1 SBP status: RESOURCES UNAVAILABLE" | MAgtBsy volta a 0 | Sim: login node 3Fh, EUI-64 todo em uns [fato] |
| R6 | RECONNECT sem login, ou fora da janela de 1 s | Status 4 ACCESS DENIED | "SBP RECONNECT", "reconnect time-out", "SBP status: ACCESS DENIED" | idem | Não se aplica (não houve login) |
| R7 | Função desconhecida | Status 1 | "unsupported function N" | idem | — |
| R8 | Erro na busca do ORB (MTErr) | Mensagem 3 → máquina de comandos (a de gerenciamento está em IDLE) | **"ifi MTERR"**, MT errors + 1 | — | Sim: 0 MT errors [fato, 17h02] |
| R9 | Leitura do EUI-64 ou escrita da resposta/status falha | MAN TX ERROR, 7 s fora, Config ROM regravada | "ifi …ERR", "MAN TX ERROR", transição TX_ERROR, "WRITE CONFIG ROM" | Chip reinicializado | Sim: nada disso no log |
| R10 | PC não responde às leituras do EUI-64 em 45 s | TOUT → como R9 | Como R9 | — | Sim |

[fato, varredura da seção 5] Nenhuma condição depende de modo do scanner, erro travado, papel, ajuste ou halt adjust.

---

## 4. Mensagens por nível de trace (só o caminho do login)

| Nível do sci | Mensagens |
|---|---|
| **0 (sempre)** | pfi: "bus reset", "bus ID … error code", "auto bus reset", "transaction error", "bus reset time", "bus reset timeout: 1 sec", "reconnect time-out", **"SBP %s"**, " - node ID … EUI64 …", "unsupported function", "MAN TX ERROR", "SBP status" quando status ≠ 0, transições por TX_ERROR, "ERROR 50-217: pfi event". dfi: "read empty MRF/ARF", "ATF/ARF not empty". ifi: "DTERR", "DRERR", "ATERR", "MTERR", "CTERR1/2" |
| ≥ 1 | "SBP status: NO ADDITIONAL INFO" (sucesso), "ignoring mail", "WRITE/READ CONFIG ROM" |
| ≥ 2 | **"ML_PFI_AGENT_WRITTEN"**, todas as transições "pfi1 EVENTO: A->B", "dfi1 ReadRequest/WriteRequest" (+ "(quadlet)"/"(block)"), "dfi1 CAG0RDY updated", "dfi1 set configuration" |
| 3 | Nada novo no caminho 1394 (ver arquivo 08) |

Sequência esperada no console de um **login bem-sucedido** com sci = 3 (1094; dedução a partir da tabela acima):

```
pfi1 ML_PFI_AGENT_WRITTEN
pfi1 MANAGEMENT_REQ: IDLE->REQUEST
pfi1 bus reset time: <ticks>, node ID: FFFFh
dfi1 ReadRequest: … (quadlet)
pfi1 ATX_DONE: REQUEST->GET_EUI64
dfi1 ReadRequest: … (quadlet)
pfi1 ATX_DONE: GET_EUI64->REQUEST
pfi1 CONTINUE: REQUEST->EXECUTE
pfi1 SBP LOGIN
dfi1 WriteRequest: … (block)
 - node ID: FFC1h, EUI64: <EUI-64 do PC> (<s> sec)
pfi1 ATX_DONE: EXECUTE->STATUS
dfi1 WriteRequest: … (block)
pfi1 SBP status: NO ADDITIONAL INFO
pfi1 ATX_DONE: STATUS->IDLE
```

(A ordem exata entre as linhas dfi e as transições depende de quando cada ação imprime; o conjunto de linhas é o que importa.)

---

## 5. NOT_READY, halt adjust e ERROR 32-144: podem bloquear o login?

### 5.1 O que o código diz (1094)

- [fato, varredura de todas as referências `[0x…]` absolutas no código desmontado com skipdata, faixa B0000–BE000] O código 1394 não referencia `[0x47A60]` (modo do scanner, lido por 76 instruções em outros módulos), `[0x47A88]` (mailbox do pss), `[0x22C00]`, `[0x23310]`, `[0x23200]` nem o vetor 0x22D28–0x23100. As únicas variáveis globais lidas no caminho do login são `[0x60900]` (self-ID), `[0x5F6C8]` (flag de "login novo" para gravar a status FIFO) e `[0x102B4]` (PMB).
- [fato] Do PMB, o pfi/dfi lê só o byte +0x24 (nível do sci; 94 testes). O +0x1E (hsu) aparece uma vez em HEX B40C6, fora do caminho do login.
- [fato] Funções externas chamadas pelo caminho do login: 0x20F38 (trace), 0x2A418 (ticks), 0x2A738/0x2A758/0x2A8B8 (mailbox), 0x5A48C/0x5A57C (temporizador `pto`), 0x334C8/0x33478 (flags de "suspender desligamento", só imprimem com pio ≥ 1 e mexem em `[0x47A8C]`), 0x214F8/0x215F8 (erro). Nenhuma consulta o modo, o papel ou os erros.
- [fato] O flag **halt adjust on error** fica em **PMB+0x2BC** (gravado em HEX 3CA60 pelo comando, impresso em 3959E). O único leitor fora do `show` é a tarefa de ajuste `pad`, em **HEX 5AF7D**: depois de um ajuste que falhou (HEX 5AF73 → 5A64C), se o flag estiver ligado, posta a mensagem 8 (FATAL_ERROR) ao `pss` e chama 0x33618(0xA, 0). Depois dorme 1 s (5AFAF) e volta ao laço (5AFB7 → 5ADC1). [dedução] O halt adjust só decide se o `pad` leva o scanner a NOT_READY. Não para outras tarefas e não deixa a CPU ocupada (o laço dorme 1 s por volta).
- [fato, logs 16h36–17h18] Já em NOT_READY, o pfi continuou atendendo bus resets e imprimindo "bus reset"/"bus ID", e `show scsi status` respondeu. A tarefa pfi está viva nesse estado.
- [fato, erros.md, índice 144] O ERROR 32-144 tem sense 0x00000 e flag 1: trava o erro e leva o `pss` a NOT_READY, mas o sense é nulo. [dedução, fora do login] Depois de um login, INQUIRY e TEST UNIT READY respondem GOOD (links/03 §4.5–4.6). Comandos de varredura podem ser recusados pelos tratadores do `psp` que leem `[0x47A60]` (HEX 2F2F8, 2F74B, 30F7C e outros), mas isso fica **depois** do login e não explica o sbp2port parar no início.

### 5.2 Conclusão para o caso atual

- [dedução forte, para o 1094] O estado atual (ERROR 32-144, NOT_READY, halt adjust on) **não bloqueia** o login. No máximo atrapalharia comandos SCSI depois do login.
- [dedução, para o 1335] Para o NOT_READY bloquear o login no 1335 sem deixar nenhum dos rastros vistos acima, a trava precisaria impedir a **aceitação da escrita pelo chip**. Os únicos jeitos de hardware são MAgtVld = 0 ou Bsy0 = 1 (ack_busy a tudo), e às 17h02 o chip estava com MAgtVld = 1 e Bsy0 = 0 [fato, `0x108c = 9008h`, `0x1014 = C500h`]. Uma trava em software, depois do MOREnd, deixaria o MAgtBsy em 1 ou passaria pelo BC60C, o que no 1094 só acontece com linhas impressas. **A hipótese F6 de `hipoteses.md` ("firmware recusa login em NOT_READY") fica fraca.** Ela só sobrevive se o 1335 desligar o AgntWr e o MOREnd e ainda assim liberar o MAgtBsy em silêncio, o que não tem base.
- Teste que fecha a questão sem depender do firmware: seção 7 (marcador M1). Se for possível tirar o scanner do NOT_READY (stitching resolvido, ou `halt adjust off` com decisão do Rafael), repetir a mesma tentativa e comparar.

---

## 6. Diferenças 1094 × 1335 que já aparecem nos logs

| Comportamento | 1094 (código) | 1335 (logs de 7/dez) | Consequência |
|---|---|---|---|
| Bus reset | B3291 → B1C7C imprime **"pfi%c re-initializing"** (B1C9F, sem teste de nível) depois de **todo** "pfi%c bus reset" | 43 ocorrências de "pfi1 bus reset" nos logs, nenhuma seguida de "re-initializing". Essa linha só aparece no boot | [fato] O tratamento de bus reset do 1335 mudou |
| Laço de 20 s | `[pfi+0x86C] = 1` depois do bus reset → "pfi%c auto bus reset" a cada ~20 s sem ORB de comando (B31F8) | Nenhum "auto bus reset" em todos os logs, com o cabo ligado por minutos | [dedução] O laço foi tirado ou mudado no 1335 (a hipótese H3 de links/03 não vale para esta unidade) |
| `show scsi status` | Termina em "CT2 errors" (B1F2C); as linhas "Scanner not reserved" e "psp idle" vêm do psp (2B0D3, 2B0FA) | Também imprime "saved scsi mail" e "overwritten saved scsi mail" | [fato] Strings ausentes no 1094: o 1335 tem um mecanismo novo de guardar mensagens SCSI |
| Formatos iguais | "bus ID … error code", "1394 unit %c (%s,%s)", "Login node ID…", "WRITE/READ CONFIG ROM" (sci ≥ 1), "dfi1 set configuration" (sci ≥ 2) | Iguais no log | [dedução] O esquema de trace e a máquina de estados são parecidos; os nomes de estado "IDLE,IDLE" batem com as tabelas 0x1F250 |

Por isso as conclusões sobre o 1335 estão marcadas como dedução. Para fechá-las seria preciso a imagem 1335 (por exemplo, do pacote de atualização que a gravou) ou o teste da seção 7.

---

## 7. Teste mais decisivo proposto

**Objetivo:** ver, numa única tentativa de login, onde ela para: PC → cabo/PHY → agente do chip → firmware → resposta. Nada é gravado na flash. O sci = 3 já está gravado.

1. iMac em Linux live, cabo ligado, scanner ligado (pode estar em NOT_READY). Console J12 gravando (`picocom -g`), `dmesg -wT` gravando, `firewire_sbp2` **descarregado**.
2. Antes: `show scsi status` e `inw reg 0x108c` (esperado: login 3Fh, MT errors 0, `9008h`).
3. `sudo modprobe firewire_sbp2`. Esperar 10 s **sem mexer no cabo**.
4. Logo depois: `inw reg 0x108c`, `inw reg 0x10c4`, `inw reg 0x10c0`, `show scsi status`.

Leitura (marcadores do firmware 1094, seções 2–4):

| Console | 44h / 60h / contadores | Linux | Conclusão |
|---|---|---|---|
| **M1:** nenhuma linha nova | MAgtBsy = 0, MT errors 0 | "management write failed"/rcode de erro ou ORB timeout | **A escrita do PC não chega ao agente do chip.** Camada física/link (PHY, 3,3 V, cabo, porta). Firmware e NOT_READY ficam fora |
| M1 | idem | Linux nem tenta (sem linha de login) | Problema na leitura da unidade pelo host (ex.: CRC da Config ROM, F4) |
| **M2:** "ML_PFI_AGENT_WRITTEN" e nada mais | **MAgtBsy = 1** | timeout | Chip aceitou a escrita, mas a busca do ORB não terminou, ou o firmware a descartou (R2/R3, ou trava nova no 1335) |
| M2 + "ifi MTERR" | MT errors + 1, MTErr no 60h | timeout | A leitura de 32 bytes do ORB no PC falhou: transmissão do chip ou resposta do PC |
| **M3:** "SBP LOGIN" + "SBP status: …" ≠ NO ADDITIONAL INFO | — | "login failed"/status SBP-2 | Firmware recusou: o código do status diz por quê (seção 3) |
| M3 + " - node ID…" + "NO ADDITIONAL INFO" | login node ≠ 3Fh | "logged in to LUN 0000" | Login funciona no Linux: o Código 10 é do lado do Windows |

**Variante mais direta (só com aprovação do Rafael; é escrita volátil no chip, sem flash):** com `firewire-request` (linux-firewire-utils), mandar **uma** escrita de bloco de 8 bytes para o endereço do agente de gerenciamento (FFFF F001 0000) e ver o ack/rcode que o próprio PC recebe. Ao mesmo tempo, procurar "ML_PFI_AGENT_WRITTEN" no console. O ORB apontado não existe, então espera-se depois "ifi MTERR" e uma reinicialização do chip (~7 s). Isso testa só o caminho de escrita, sem a lógica do sbp2 do Windows nem do Linux.

---

## 8. Itens em aberto

- A imagem do Executable 1335 não está disponível. As seções 2–5 descrevem o 1094.
- O texto do DS para MAgtBsy (§3.4.17) está truncado na cópia usada. Não está confirmado se um bus reset zera o MAgtBsy. Se zerar, o argumento do item 4 do resumo cobre só o intervalo entre o último bus reset e a leitura das 17h02 (houve bus resets ~17h00).
- O que exatamente o Windows XP sbp2port faz antes da escrita do login (leituras da ROM, timeouts) não foi analisado aqui.
- A máquina de comandos (HEX B2C2C, estados IDLE/CONNECTED/DATA_IO) não foi decodificada célula por célula.
