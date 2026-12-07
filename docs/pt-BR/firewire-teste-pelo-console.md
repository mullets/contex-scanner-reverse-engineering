# FireWire do scanner: teste bloco por bloco só pelo console J12

Data: 7/dez/2026, noite. Placa: IMDB com o TI TSB43AA82 ("iSphynx II": PHY de 2 portas, link e agente SBP-2 no mesmo chip). Firmware estudado: pacote `6G_1094` (o scanner roda o Executable 1335). Complementa o [estudo do chip](firewire-ti-estudo-chip.md), a [análise do firmware](../../analysis/links/03-firewire-imdb-sbp2.md) e o [registro de testes](hp815mfp-registro-de-testes.md).

Objetivo: separar o chip em blocos e dizer, para cada um, **o que digitar no console** para ver se ele funciona, sem tocar no hardware e sem gravar nada.

Rótulos: **[fato, fonte]** = lido no firmware (endereço HEX), no datasheet (DS, seção) ou no log; **[dedução]** = conclusão minha a partir dos fatos, ainda não conferida no scanner.

---

## 0. Regras de segurança (ler antes de digitar qualquer coisa)

1. **Nunca começar uma linha com dígito, `+`, `/`, `*` ou `-`.** Isso cai no menu oculto de testes ("Run test:"); o teste 23 grava a EEPROM. Todo comando deste guia começa com letra (`inw`, `show`).
2. **Nunca dar Enter em linha vazia.**
3. **Nunca ligar TTL no J12.** O J12 é RS-232; usar só o adaptador FTDI RS-232 já montado (esquema do J12 no repositório).
4. Digitar **em minúsculas**, um comando por linha, e esperar a resposta (`OK!` e o valor, ou ` Ha!` = comando desconhecido) antes do próximo. Conferir a linha antes do Enter.
5. **Não publicar o GUID/EUI-64** do scanner (aparece em `show scsi status` e na Config ROM). Nos exemplos abaixo ele está como `[GUID omitido]`. Ao copiar logs para o repositório, apagar esse campo.
6. **Proibidos sem backup duplo e aprovação do Rafael:** `outw reg`, `out reg`, `wp`, `set trace level`, `tr` com argumento, `set scsi id`, `set err`, `delete task`, `reconnect … r`, e qualquer comando de apagar/gravar (lista completa na seção 6).
7. Ler **só os endereços da tabela da seção 3.** Há endereços do chip em que a própria leitura consome dados (seção 4).
8. `inw reg` **não está** na lista branca do `tools/console/j12_console.py` (porque o endereço é livre). Por isso ele é digitado direto no picocom, como em 7/dez, sempre com o arquivo de log ligado (`picocom -g arquivo.txt`).

Estado deixado em 7/dez [fato, registro 17h16]: `halt adjust on` e `trace sci=3` gravados no PMB. O sci=3 é o que faz o firmware imprimir as mensagens do FireWire (pfi/dfi). **Não mexer nisso agora**: ele é necessário para os testes abaixo.

---

## 1. Como os registradores aparecem no console

- [fato, FW HEX B1ABB, B775C, B778C] O chip fica nas portas de E/S 0x1000–0x11FF. Cada registrador de 32 bits do chip, no endereço `A`, é lido como duas palavras de 16 bits:
  - **metade baixa** na porta `0x1000 + 2·A`;
  - **metade alta** na porta `0x1000 + 2·A + 4`.
- [fato, DS §3] A TI numera os bits ao contrário: **bit TI 0 = o mais significativo** do registrador.
- Conversão para o que o console mostra (" %04Xh"):
  - **metade alta** (porta+4) = bits TI 0 a 15. O bit TI `n` vale `8000h >> n`. Ex.: TI 4 = `0800h`.
  - **metade baixa** (porta) = bits TI 16 a 31. O bit TI `n` vale `8000h >> (n − 16)`. Ex.: TI 31 = `0001h`.
  - [dedução forte] Confere com as leituras de 7/dez: `inw reg 0x1014` = `C500h` dá exatamente os bits que o firmware liga e os padrões do datasheet (seção 3).
- [fato, FW HEX 4B89C] `inw reg <porta>` faz **uma única** leitura de 16 bits (`in ax,dx`) e imprime o valor. Aceita um argumento só, de 0 a FFFFh; com dois argumentos ou fora da faixa responde com a mensagem de erro e não lê nada. O comando em si não grava nada; o efeito depende do que existe naquela porta.
- [dedução] Usar só portas terminadas em 0, 4, 8 ou C. As terminadas em 2, 6, A, E caem em endereços ímpares do chip (meia palavra desalinhada).

---

## 2. Mapa de blocos e o comando que exercita cada um

| Bloco | O que faz | Como ver pelo console (comando existente) | Estado em 7/dez |
|---|---|---|---|
| **Interface com a CPU** (barramento 386EX ↔ chip, CPLD da IMDB) | Leitura/escrita dos registradores | Boot: "IMDB board with IEEE1394 present", "hfi chip ID", "1394 chip TSB43AA82 (4h) found", sem ERROR 60-85. Agora: `inw reg 0x1004`, `inw reg 0x1000`, `inw reg 0x17fc` | **Provado** [fato, log 16h48]: autoteste de ID e walking-1 passaram (links/03 §2.2) |
| **Interrupção XINT → IRQ8 da CPU** | Avisa o firmware | Mensagem "pfi1 bus reset" a cada troca de cabo; `inw reg 0x1024`/`0x1020` (máscara) | **Provado** [fato, logs 7/dez]: "pfi1 bus reset" aparece |
| **Clock 24,576 MHz e PLL** | Base de tempo do PHY e do link | `inw reg 0x102c` duas vezes, com ~10 s entre elas (relógio de ciclo do chip) | Indireto: sem clock não haveria self-ID. Leitura do relógio: **não feita** |
| **PHY** (2 portas, arbitragem, self-ID) | Liga no cabo, monta a árvore | "pfi1 bus ID 3FFh, node ID 0h of N nodes, error code 0h"; `inw reg 0x104c`, `inw reg 0x1048` (resultado do self-ID verificado pelo link); `inw reg 0x1008` (bit Root) | **Provado** para "vê o outro nó" [fato]: 2 nós, erro 0. Portas, velocidade e Con/Bias: só com escrita (seção 5) |
| **Link: transmissor/receptor** | Pacotes assíncronos, acks | `inw reg 0x1014`/`0x1010` (Control); bits presos do `0x101c`/`0x1018` (erros de cabeçalho, FIFO cheia, pedidos inesperados) | Recepção/transmissão de leituras: **provado** (o PC leu a Config ROM). Escrita do host: **não provada** |
| **FIFOs** (ATF/ARF, MTQ/MRF, CTQ/CRF, DTF/DRF) | Filas de pacotes | Só os registradores de **status**: `0x105c`, `0x1064`, `0x106c`, `0x1074`, `0x107c`, `0x1084`; `show scsi status` ("quads in CRF") | Não lido (só "0 quads in CRF") |
| **Config ROM** | Identidade 1394/SBP-2 lida pelo PC | Boot com sci=3 imprime WRITE/READ CONFIG ROM; `inw reg 0x11f0` (ROMValid); `inw reg 0x111c`/`0x1118` (tamanho) | **Provado**: gravada e relida igual; PC leu. CRC do cabeçalho errado [fato, cálculo 17h10] |
| **Autoresposta** (o chip responde sozinho às leituras da ROM) | Respostas sem a CPU | `inw reg 0x10c4` (bits ARTxEd/ARErr), `inw reg 0x10c0` (ARRtry) | Não lido |
| **Management agent** (recebe o LOGIN) | Escrita do PC em FFFF F001 0000 → busca o ORB | `inw reg 0x108c` (MAgtVld/MAgtBsy), `inw reg 0x1094`/`0x1090` (endereço do agente), `inw reg 0x1074` (MRF), `inw reg 0x10c4` (MTErr); console: "pfi1 SBP LOGIN" | Agente **ligado e livre** [fato, 17h02]: MAgtVld=1, MAgtBsy=0. **Nunca recebeu login** [fato, `show scsi status`] |
| **Fetch agent / ORB de comando** | Depois do login, busca os comandos SCSI | `inw reg 0x109c`/`0x1098`, `0x10a0`, `0x1088` (CAg0Vld), `0x1034` (AgRdy0), `0x10bc` (State0), `0x1084` (CRF); `show scsi status` | Nunca chegou lá (não houve login) |
| **Interrupções do chip** | Bits de evento | `inw reg 0x101c`/`0x1018` (pendentes), `0x1024`/`0x1020` (máscara) | Lido 17h02: nenhum bit da máscara pendente; AgntWr=0, MOREnd=0 |
| **Firmware SBP-2/SCSI** (pfi, dfi, psp) | Login, status, comandos | `show scsi status`; mensagens com sci=3; `show status`; `show errors` | "1394 unit 1 (IDLE,IDLE)", login 3Fh, 0 erros |

---

## 3. Registradores úteis (só leitura)

Coluna "esperado" = **[dedução]** a partir do datasheet (DS = TI SGLS221, TSB43AA82A-EP, §3.4) e do que o firmware grava (links/03 §1.2 e §2.3). O mapa do chip sem "A" foi suposto igual, como em links/03 §0. Onde há leitura real, ela está na última coluna.

### 3.1 Identidade, controle e interrupções

| Digitar | Reg. (metade) | Campo / bit TI → máscara no console | Esperado num link saudável | Lido |
|---|---|---|---|---|
| `inw reg 0x1004` | 00h Version (alta) | Version, parte alta | `4300h` | — |
| `inw reg 0x1000` | 00h Version (baixa) | Version, parte baixa + Revision (últimos 4 bits) | `8204h` na IMDB do Rafael (rev. 4); `8203h` na do Vagner (rev. 3) [dedução do "hfi chip ID: 43008204" do boot] | — |
| `inw reg 0x100c` | 04h Misc (alta) | C (TI3) `1000h` = pode ser bus manager; LKON (TI4) `0800h`; LPS (TI5) `0400h` = link ligado; Ping_Timer `01FFh` | `1400h` (C=1, LPS=1) | — |
| `inw reg 0x1008` | 04h Misc (baixa) | **Root (TI16) `8000h`**; AckErr (TI23) `0100h`; ATAck (TI24–27) `00F0h`; AckVld (TI31) `0001h` | Sozinho no cabo: Root=1. Com o PC: Root=0 se o PC for raiz (o scanner é o nó 0) | — |
| `inw reg 0x1014` | 08h Control (alta) | IDVal (TI0) `8000h` = dados do bus reset válidos; RxSId (TI1) `4000h`; RSIsel (TI2) `2000h`; **Bsy0 (TI4) `0800h`** = responde "ocupado" a tudo; TrEn (TI5) `0400h` = transmissor/receptor ligados; ACArbOn (TI7) `0100h`; RstTr (TI10) `0020h` | `C500h`: IDVal, RxSId, TrEn, ACArbOn; **Bsy0 = 0** | **C500h** (7/dez 17h02) |
| `inw reg 0x1010` | 08h Control (baixa) | SplTrEn (TI16) `8000h`; RetryEn (TI17) `4000h`; Ackpnd (TI18) `2000h`; MAAckConf (TI19) `1000h`; CyMas (TI20) `0800h`; CyTmrEn (TI22) `0200h`; RxUnexp (TI24) `0080h` | `CA00h` (padrão de fábrica; o firmware não mexe nesta metade, pelo que foi lido) | — |
| `inw reg 0x101c` | 0Ch Interrupt (alta) | Int (TI0) `8000h`; PhInt `4000h`; **Breset (TI2) `2000h`**; CmdSlf (TI3) `1000h`; Endslf (TI4) `0800h`; Phypkt (TI5) `0400h`; **SntRj (TI8) `0080h`** = mandou "ocupado" por FIFO cheia; PhRRx (TI9) `0040h`; IFAcc `0020h`; **HdrErr (TI11) `0010h`** = pacote com CRC de cabeçalho errado; TCErr `0008h`; CySec (TI13) `0004h`; Cyst (TI14) `0002h` | Bits da máscara (Int, Breset, Endslf) = 0; HdrErr = 0; SntRj = 0 | **0006h** = CySec + Cyst |
| `inw reg 0x1018` | 0Ch Interrupt (baixa) | DRHUpdate (TI16) `8000h`; FaGap (TI17) `4000h`; TxRdy (TI18) `2000h`; CyDne (TI19) `1000h`; CyPnd `0800h`; CyLst (TI21) `0400h`; CyArbF `0200h`; **ATFEnd (TI24) `0080h`**; **ARFRxd (TI25) `0040h`** = chegou um pedido comum na ARF; **MOREnd (TI26) `0020h`** = ORB de gerenciamento buscado; CORend (TI27) `0010h`; DTFEnd `0008h`; DRFEnd `0004h`; **TxExpr (TI30) `0002h`** = transmissor desistiu; **AgntWr (TI31) `0001h`** = PC escreveu num agente | Bits da máscara = 0; ARFRxd = 0; TxExpr = 0 | **7400h** = FaGap, TxRdy, CyDne, CyLst |
| `inw reg 0x1024` | 10h Mask (alta) | mesmos bits do 0Ch | `A800h` (Int, Breset, Endslf) [fato, FW HEX BADE4: máscara A80000BDh] | — |
| `inw reg 0x1020` | 10h Mask (baixa) | idem | `00BDh` (ATFEnd, MOREnd, CORend, DTFEnd, DRFEnd, AgntWr). `0000h` logo depois de um bus reset = firmware ainda tratando (B335C suspende) | — |
| `inw reg 0x102c` | 14h Cycle Timer (alta) | Seconds_Count (TI0–6) = **valor ÷ 512** (0–127); o resto é parte do Cycle_Count | Muda a cada leitura; duas leituras com ~10 s → segundos sobem ~10 (volta a 0 depois de 127) | — |
| `inw reg 0x1034` | 18h Diagnostics (alta) | AckTardy (TI1) `4000h`; **AgRdy0 (TI7) `0100h`** = agente de comando 0 pronto (só depois do login); MAAckconf `0002h` | `4000h` sem login; `4100h` com login | — |

Leitura de 7/dez, agora decodificada [dedução forte]:
- `0x1014 = C500h`: IDVal=1, RxSId=1, **TrEn=1** (transmissor e receptor ligados), ACArbOn=1, **Bsy0=0**. Resolve o "a conferir" do registro.
- `0x101c/0x1018 = 0006h/7400h`: só eventos de ciclo isócrono e de barramento livre (CySec, Cyst, FaGap, TxRdy, CyDne, CyLst). **HdrErr=0, SntRj=0, ARFRxd=0, TxExpr=0, Phypkt=0.**
- [fato, FW HEX B553D–B55F7] A tarefa de interrupção do firmware lê o 0Ch e escreve de volta **o valor inteiro**, o que zera também os bits fora da máscara. Logo, esses bits "presos" valem **desde a última interrupção atendida** (normalmente o último bus reset), não desde o boot. A leitura das 17h02 veio depois de vários bus resets, então **não cobre** a tentativa de login das 16h53. Daí o roteiro 5(c): ler logo depois da tentativa, sem mexer no cabo.

### 3.2 Barramento, PHY e Config ROM

| Digitar | Reg. (metade) | Campo / máscara | Esperado | Lido |
|---|---|---|---|---|
| `inw reg 0x104c` | 24h Bus Reset (alta) | BusNumber (TI0–9) = valor ÷ 64; **NodeNum (TI10–15) = valor AND 003Fh** (ID físico do scanner) | `FFC0h` = bus 3FFh, nó 0 (bate com "bus ID 3FFh, node ID 0h") | — |
| `inw reg 0x1048` | 24h Bus Reset (baixa) | **BRFErr_Code = valor ÷ 4096** (0 = self-ID sem erro; os códigos 1–8 e F estão no DS §3.4.9); **NodeSum = (valor ÷ 64) AND 3Fh**; CFRContID (gerente isócrono) = valor AND 3Fh | Sem cabo: NodeSum 1 → `0040h` (ou `007Fh` se ninguém for contender). Com o PC: NodeSum 2 → `0081h` (PC = nó 1 como gerente) | — |
| `inw reg 0x1044` | 20h PHY Access (alta) | RdPy `8000h`, WrPy `4000h` (pedidos pendentes), PhyRgAd `0F00h`, PhyRgData `00FFh` | `0000h` ou resto do último pedido do firmware | — |
| `inw reg 0x1040` | 20h PHY Access (baixa) | **PhyRxAd = (valor ÷ 256) AND 0Fh**, **PhyRxData = valor AND FFh**: último registrador do PHY que chegou ao link | Ver seção 5: se PhyRxAd = 1, é o registrador 1 do PHY (lido pelo firmware ao pedir bus reset); se 0, é o registrador 0 (ID, Root, CPS) [não verificado] | — |
| `inw reg 0x1054` | 28h Time Limit (alta) | SplitTimeOut | `3E80h` se o valor do firmware ficou; `0320h` se um reset do chip depois do construtor voltou ao padrão (dúvida aberta em links/03 §1.3) | — |
| `inw reg 0x1050` | 28h Time Limit (baixa) | RetryInterval / RtryLmt / ORBTimer | `08E0h` (igual nos dois casos) | — |
| `inw reg 0x111c` e `inw reg 0x1118` | 8Ch Config ROM Control | AR_CSR_Size | `0084h` / `0084h` [fato, FW HEX B75E5 escreve 00840084h] | — |
| `inw reg 0x11f0` | F8h Log/ROM Control (baixa) | XLOG (TI16) `8000h`; **ROMValid (TI17) `4000h`** = chip responde às leituras da ROM; LogCD `2000h`; LogFull `1000h`; LogThere `0FFFh` | `4000h` [fato, FW HEX B772C deixa F8h = 4000h] | — |
| `inw reg 0x11f4` | F8h Log/ROM Control (alta) | Bits de log (LogATF, LogARF, LogMAgnt…) | `0000h` (log desligado) | — |
| `inw reg 0x17fc` | CPLD da IMDB | ID da placa | `0402h` [fato, FW HEX 54B90/55126: 402h = "IMDB board with IEEE1394 present"] | — |

### 3.3 Agentes SBP-2, FIFOs e transações

| Digitar | Reg. (metade) | Campo / máscara | Esperado sem login | Esperado com login aceito | Lido |
|---|---|---|---|---|---|
| `inw reg 0x108c` | 44h ORB Fetch (alta) | **MAgtVld (TI0) `8000h`**; **MAgtBsy (TI1) `4000h`**; MShtFmt (TI3) `1000h`; MORB_Prior `0F00h`… CORB_Size (TI8–15) `00FFh` | `9008h` (MAgtVld, formato curto, ORB de 8 quadlets) | `9008h` | **9008h** (7/dez 17h02) |
| `inw reg 0x1088` | 44h ORB Fetch (baixa) | **CAg0Vld (TI16) `8000h`**; DrBSnp `0800h`; DrBFtEn `0400h`; CnxFtEn `0200h`; CShtFmt `0100h`; **CAg0Rdy (TI24) `0080h`** | `0F00h` ou parecido, **sem** `8000h` | com `8000h` | — |
| `inw reg 0x1090` / `inw reg 0x1094` | 48h Management Agent | offset do agente em quadlets | `4000h` / `0000h` = FFFF F001 0000, o mesmo da Config ROM (chave 54h = 004000h) [fato, FW HEX BA9BE] | igual | — |
| `inw reg 0x1098` / `inw reg 0x109c` | 4Ch Command Agent | offset do agente de comando | `0040h` / `0001h` (valor do set-configuration) [fato, FW HEX BA9E2] | **`4010h` / `0000h`** [fato, FW HEX BC3AF] | — |
| `inw reg 0x10a0` | 50h Agent Control (baixa) | Agent_NodeID | `FFFFh` (padrão, ninguém) | `FFC0h` + nó do PC (ex.: `FFC1h`) | — |
| `inw reg 0x10bc` | 5Ch Agent Status (alta) | **State0 (TI0–1)**: `0000h` reset, `4000h` ativo, `8000h` suspenso, `C000h` morto; DrBll0 `2000h`; UnStEn0 `1000h` | `0000h` (zera em todo bus reset) | `4000h` depois do primeiro comando | — |
| `inw reg 0x10c4` | 60h Transaction Timer (alta) | DTTxEd `8000h`, DRTxEd `4000h`, ATTxEd `2000h`, **MTTxEd `1000h`**, CTTxEd `0800h`, **ARTxEd `0200h`**; DTErr `0080h`, DRErr `0040h`, **ATErr `0020h`**, **MTErr `0010h`** (falhou buscar o ORB de gerenciamento), CTErr `0008h`, **ARErr `0002h`** (falhou uma autoresposta, p.ex. leitura da ROM) | `FA00h` (tudo terminado, sem erro) | `FA00h` | — |
| `inw reg 0x10c0` | 60h Transaction Timer (baixa) | DTRtry `8000h`, DRRtry `4000h`, ATRtry `2000h`, **MTRtry `1000h`**, CTRtry `0800h`, **ARRtry `0200h`** (retentativas por "ocupado"); TimrNo `00F0h` | `0000h` | `0000h` | — |
| `inw reg 0x105c` | 2Ch ATF Status (alta) | Ful `8000h`, AFl `4000h`, AEm `2000h`, **Emp `1000h`** | `1000h` (vazia) | `1000h` | — |
| `inw reg 0x1064` | 30h ARF Status (alta) | **Emp `1000h`**; **ARFThere = valor AND 01FFh** (quadlets esperando) | `1000h` | `1000h` | — |
| `inw reg 0x106c` | 34h MTQ Status (alta) | Emp `1000h` | `1000h` | `1000h` | — |
| `inw reg 0x1074` | 38h MRF Status (alta) | **Emp `1000h`**; **MRFThere = valor AND 01FFh** (ORB de gerenciamento parado na fila) | `1000h` | `1000h` (o firmware consome) | — |
| `inw reg 0x107c` | 3Ch CTQ Status (alta) | Emp `1000h` | `1000h` | `1000h` | — |
| `inw reg 0x1084` | 40h CRF Status (alta) | Emp `1000h`; CRFThere `01FFh` | `1000h` | `1000h` | "0 quads in CRF" |

Valores "esperado" desta seção são **[dedução]** (DS §3.4.11–3.4.24 + o que o firmware escreve, links/03 §1.2 e §4.3).

---

## 4. Endereços que NÃO devem ser lidos, e escritas existentes

**Não ler** (a leitura tira dados da fila ou mexe no estado) [fato, DS §3.4.27–3.4.49; links/03 §1.2]:

| Porta | Registrador | Por quê |
|---|---|---|
| 0x1100–0x1114 | 80h/84h/88h: dados da ARF, MRF, CRF | Ler consome o pacote; o firmware perde o ORB ou a resposta |
| 0x1158–0x115C | ACh: dados da DRF | Idem |
| 0x11F8–0x11FC | FCh: dados de Log/ROM | Avança o ponteiro do log/ROM; a ROM que o PC lê fica no mesmo bloco |
| 0x10E0–0x10F4, 0x1148–0x1154 | 70h–78h, A4h–A8h: entradas de pacote para transmitir | São registradores de escrita; ler não tem uso e o efeito não é documentado |
| portas terminadas em 2, 6, A, E | — | Endereço ímpar no chip [dedução] |

Leituras com efeito colateral pequeno, aceitáveis: `0x1008` zera o flag AckVld (só informativo, o firmware não parece usá-lo) [fato, DS §3.4.2; dedução quanto ao firmware]. `in reg` (8 bits) não deve ser usado no chip: o chip está ligado como dispositivo de 16 bits [fato, links/03 §1.1].

**Escritas que existem no console — NÃO USAR sem backup duplo e aprovação do Rafael:**

| Comando | O que faz | Risco |
|---|---|---|
| `outw reg <porta> <valor>` | [fato, FW HEX 4B59C] `out dx,ax` direto, sem confirmação | Escrever no 00h inverte a ordem dos bytes da interface e derruba o FireWire até religar; escrever em 08h/44h/48h desarma o agente; escrever no registrador 1 do PHY muda o gap count / provoca bus reset |
| `out reg <porta> <valor>` | [fato, console.md] `out` de 8 bits | Idem, e meia palavra num dispositivo de 16 bits |
| `wp …` | [console.md, conf. B] escreve memória/porta | Não rastreado |

---

## 5. Registradores do PHY (self-ID, portas, velocidade, contagem de nós)

**Resposta curta: o firmware não tem comando que leia o PHY, e o chip só entrega um registrador do PHY depois de um pedido escrito. Ler portas conectadas e velocidade exige escrita.** [fato, DS §3.4.8 e §11.2]

O que dá para saber **sem escrever**:
- **Contagem de nós e ID**: `inw reg 0x1048` (NodeSum) e `inw reg 0x104c` (NodeNum). O próprio console já imprime isso a cada bus reset ("node ID 0h of 2 nodes").
- **Self-ID sem erro**: BRFErr_Code em `0x1048` (= valor ÷ 4096). O link confere os pacotes de self-ID e marca o erro ali; é o mesmo "error code" da mensagem do console [fato, DS §3.4.9; FW HEX B32FC].
- **Raiz**: bit Root em `0x1008` (`8000h`).
- **Último registrador do PHY que chegou**: `inw reg 0x1040`. [fato, FW HEX BABDC] Sempre que o firmware força um bus reset ("auto bus reset", `test im`), ele pede o registrador **1** do PHY e o reescreve com o bit IBR. Então, se `0x1040` mostrar `01xxh`: `xx AND 3Fh` = gap count, bit `80h` = RHB, `40h` = IBR. Se mostrar `00xxh`, seria o registrador 0: `xx ÷ 4` = ID físico, `02h` = Root, `01h` = CPS (tensão do cabo presente) [não verificado se o PHY manda o registrador 0 sozinho depois do self-ID].
- **Pacotes de self-ID crus**: ficam no LOG/DRF e só saem lendo a porta FCh/ACh, que consome dados. **Não.**

O que **exige escrita** (só como referência; NÃO USAR sem backup duplo e aprovação):
- Ler o registrador `r` do PHY (0 a 7): escrever RdPy=1 e PhyRgAd=r no 20h e depois ler `0x1040`. No console isso seria `outw reg 0x1040 0x0000` seguido de `outw reg 0x1044 0x8r00` (ex.: `0x8000` para o registrador 0, `0x8200` para o 2), e então `inw reg 0x1040`. [dedução] A ordem baixa-depois-alta copia o firmware (BABDC); não se sabe se o chip aceita meia escrita fora dessa ordem.
- Registradores fixos que confirmariam o PHY: 2 → `E2h` (Extended=7, Num_Ports=2), 3 → `40h` (PHY_Speed=S400) [fato, DS Tabela 11-1].
- **Portas conectadas e velocidade do outro lado** (página 0: AStat/BStat, Ch, **Con**, **Bias**, Dis, **Peer_Speed**, Fault): é preciso **escrever** o registrador 7 do PHY (Page_Select=0, Port_Select=porta) e depois ler os registradores 8 e 9. Escrever no PHY muda o estado do barramento; **nunca** escrever o registrador 1 (gap count/IBR) [fato, DS §11.2–11.3].
- Substituto sem risco: a velocidade e as portas aparecem do lado do computador (Linux `firewire-core`, macOS `ioreg`).

---

## 6. Comandos de console ligados a FireWire / SCSI / SBP-2 / trace

Tabela do firmware: VA 0x4CC8E4, 164 entradas de 36 bytes [fato, conferida hoje no 6G_1094; handler = ponteiro − 0x400000].

| # | Comando | Handler HEX | Lê / grava | Seguro? |
|---|---|---|---|---|
| 2 | `hello` | 4F6DC | Só imprime a lista de comandos | **Sim** |
| 5 | `show status` | 469DC | Só leitura (modo, sense state) | **Sim** |
| 7 | `show errors` | 46CDC | Só leitura (erros ativos; procurar 60-85) | **Sim** |
| 9 | `show trace levels` | 4702C | Só leitura (nível de cada módulo; sci deve estar 3) | **Sim** |
| 10 | `show trace` | 46D7C | Reenvia o buffer de trace da RAM (boot inteiro + o que veio depois) | **Sim** (demora alguns segundos) |
| 13 | `set trace level <mód> <n>` | 470AC → 3B3E8 | **Grava o PMB na flash** [fato, registro: 3B3E8 grava PMB+0x1C+módulo e chama 40B98] e reinicia | **NÃO** sem aprovação. Já usado em 7/dez (sci 3). Desfazer depois: `set trace level sci 0` |
| 110 | `tr` | 472FC | Sem argumento = `show trace levels`; **com argumento chama 470AC/3B3E8 = grava o PMB** [fato, FW 47331/47366/47443] | Só `tr` sozinho; **com argumento, NÃO** |
| 14 | `show scsi ids` | 474EC | Só imprime os IDs SCSI do PMB | Sim (irrelevante para a IMDB) |
| 15 | `set scsi id` | 475EC → 54F4C | Muda o ID e chama o método +4 de cada unidade de interface (reinicia a unidade 1394) [fato, FW 4776A, 54F4C]; gravação na flash **não verificada** | **NÃO** |
| 73 | `show scsi status` | 4A48C → 54FEC → B1E0C | Só imprime o estado do pfi e lê o status da CRF (reg. 40h) [fato, FW BB51C] | **Sim** (na lista branca) |
| 28 | `test im 0` / `test im 1` | 49BEC | Aceita 0 ou 1, mas **sempre** chama a unidade 1 (a IMDB) [fato, FW 49CA8–49CAC]: método +8 = B1D3C = para a tarefa SCSI, reinicia o chip (pulso de reset, bus reset forçado, Config ROM regravada). Escrita **volátil** no chip; nenhuma gravação de flash nas rotinas lidas (B1D3C, BAF1C, BACDC, BA98C) | **Só com aprovação**. Não grava flash, mas derruba a ligação e reconfigura o chip. Útil como teste de "reinicializar sem religar" (com sci=3 deve reimprimir a Config ROM) [dedução] |
| 27 | `reconnect 1` | 499DC | Mesmo reinício do chip (unidade 1) e espera um flag que só o driver SCSI parece ligar (HEX B8CB4) [fato]; para a IMDB deve imprimir "Failed" mesmo quando dá certo [dedução] | **Só com aprovação** |
| 27 | `reconnect 1r` | 499DC | Repete o reinício em laço até apertar tecla [fato, FW 49AB4/49B8A] | **NÃO** |
| 95 | `inw reg <porta>` | 4B89C | Uma leitura de 16 bits na porta [fato] | **Sim, só nos endereços da seção 3** |
| 94 | `in reg <porta>` | 4B7AC | Leitura de 8 bits | Não usar no chip 1394 |
| 92 | `outw reg <porta> <valor>` | 4B59C | **Escrita** de 16 bits direta [fato] | **NÃO USAR sem backup duplo e aprovação** |
| 91 | `out reg <porta> <valor>` | 4B4AC | **Escrita** de 8 bits | **NÃO USAR sem backup duplo e aprovação** |
| 98 | `wp` | 4C0CC | Escreve memória/porta (conf. B) | **NÃO** |
| 99 | `mr` | 4C17C | Lê memória (conf. B) | Não necessário aqui |
| 162 | `set err <n>` | 4F5FC | Injeta um erro | **NÃO** |
| 74 | `delete task` | 4A4DC | Apaga uma tarefa do sistema | **NÃO** |
| 26 / 29 | `reboot` / `cold boot` | 4998C / 4993C | Reinício (sem gravar) | Só se for preciso; prefira desligar/ligar pelo botão |
| 30 | `boot mode` | 49CFC | Reinicia em modo de download | **NÃO** |
| 4 | `show stacks` | 4695C | Uso de pilha das tarefas | Sim (pouco útil aqui) |

Não existe comando de console que despeje a Config ROM ou os registradores do chip de uma vez: a ROM só sai no boot (ou num reinício do chip) com sci ≥ 1 [fato, links/03 §3: "READ CONFIG ROM" exige nível ≥ 1].

Mensagens do console que interessam (todas existem no firmware; as do pfi/dfi dependem do sci ≥ 1, que está em 3) [fato, strings HEX F3CC3–F5DF7]:
`pfi1 bus reset`, `pfi1 re-initializing`, `pfi1 bus ID … of N nodes, error code …`, `pfi1 auto bus reset`, `pfi1 SBP LOGIN` (e outras funções via "pfi1 SBP %s"), `pfi1 ML_PFI_AGENT_WRITTEN`, `pfi1 MAN TX ERROR`, `pfi1 SBP TX ERROR`, `pfi1 unsupported function N`, `pfi1 reconnect time-out`, `pfi1 transaction error: …`, `pfi1 ignoring mail …`, `ifi MTERR`, `ifi ATERR`, `dfi1 read empty MRF (…)`, `dfi1 timed-out waiting for data, CRF status: …`.

---

## 7. Roteiro de teste, em ordem

Antes de começar: scanner ligado, boot terminado (pode estar em NOT_READY pelo `halt adjust`), picocom gravando arquivo, um computador só no FireWire.

### (a) Cabo FireWire **desconectado**

| Passo | Digitar | Esperar | Concluir |
|---|---|---|---|
| a1 | `show scsi status` | "1394 unit 1 (IDLE,IDLE)", "of 1 nodes", "Login node ID: 3Fh", 0 errors | Firmware pfi vivo, sem login (normal sem cabo) |
| a2 | `inw reg 0x1004` e `inw reg 0x1000` | `4300h` e `8204h` | Barramento CPU ↔ chip lê o registrador de versão fora do boot |
| a3 | `inw reg 0x17fc` | `0402h` | CPLD da IMDB responde |
| a4 | `inw reg 0x1014` e `inw reg 0x1010` | `C500h` e `CA00h` | Bsy0=0, TrEn=1: link pronto para transmitir/receber. Se aparecer `0800h` ligado em 0x1014, o chip está respondendo "ocupado" a tudo |
| a5 | `inw reg 0x108c`, `inw reg 0x1088`, `inw reg 0x1090`, `inw reg 0x1094` | `9008h`, sem `8000h`, `4000h`, `0000h` | Management agent armado no mesmo endereço que a Config ROM anuncia |
| a6 | `inw reg 0x1024` e `inw reg 0x1020` | `A800h` e `00BDh` | Interrupções que o firmware precisa estão habilitadas |
| a7 | `inw reg 0x102c`, esperar ~10 s, `inw reg 0x102c` | valores diferentes; (valor ÷ 512) sobe ~10 | Clock de 24,576 MHz e relógio de ciclo correndo |
| a8 | `inw reg 0x104c` e `inw reg 0x1048` | `FFC0h`; `0040h` (ou `007Fh`) | Self-ID com 1 nó, erro 0 |
| a9 | `inw reg 0x1008` | bit `8000h` ligado | Sozinho, o scanner é raiz (coerente) |
| a10 | `inw reg 0x10c4` e `inw reg 0x10c0` | `FA00h` e `0000h` | Nenhuma transação pendente ou com erro |
| a11 | `inw reg 0x105c`, `0x1064`, `0x106c`, `0x1074`, `0x107c`, `0x1084` (um por linha, cada um com `inw reg` na frente) | `1000h` em todos | Todas as filas vazias |
| a12 | `inw reg 0x1054` | `3E80h` ou `0320h` | Responde a dúvida de links/03 §1.3 (se o segundo reset apaga a configuração do construtor). `0320h` não é defeito; só muda o tempo-limite para 100 ms |
| a13 | `inw reg 0x11f0`, `inw reg 0x11f4`, `inw reg 0x111c` | `4000h`, `0000h`, `0084h` | Config ROM marcada válida, log desligado |
| a14 | `inw reg 0x1040` | anotar | Base para comparar depois (seção 5) |

Se a1–a14 baterem: **interface CPU, interrupção, clock, link e agente estão configurados como o firmware quer.** Qualquer diferença é o primeiro alvo.

### (b) Cabo ligado ao PC **sem driver tentando login**

Preparar o PC: no Windows XP, deixar o "IEEE 1394 SBP2 Device" **desativado** no Gerenciador de Dispositivos antes de ligar o cabo; no Linux, sem o módulo `firewire_sbp2` carregado. A enumeração (leitura da Config ROM pelo barramento 1394) acontece mesmo assim.

| Passo | Digitar / fazer | Esperar | Concluir |
|---|---|---|---|
| b1 | Ligar o cabo, sem digitar | "pfi1 bus reset" … "of 2 nodes, error code 0h" | PHY e self-ID com o PC ok (já visto em 7/dez) |
| b2 | `inw reg 0x104c` e `inw reg 0x1048` | `FFC0h`; `0081h` | NodeSum 2, BRFErr 0, PC como gerente |
| b3 | `inw reg 0x1008` | `8000h` **apagado** | PC é a raiz. Se o scanner virar raiz com 2 nós, ele passa a mestre de ciclo (CyMas=1); anotar |
| b4 | Esperar 30 s olhando o console | Nenhuma linha, ou "pfi1 auto bus reset" a cada ~20 s | "auto bus reset" confirma a hipótese H3 (links/03 §4.2). Em 7/dez não apareceu; se continuar sem aparecer, H3 cai |
| b5 | `inw reg 0x10c4` e `inw reg 0x10c0` | `FA00h`; `0000h` | Se `ARErr` (`0002h`) ou `ARRtry` (`0200h`) aparecerem: as respostas da ROM ao PC falharam ou foram repetidas (problema de transmissão) |
| b6 | `inw reg 0x101c` e `inw reg 0x1018` | Sem `0010h` (HdrErr) e sem `0080h` (SntRj) em 0x101c; sem `0040h` (ARFRxd) e sem `0002h` (TxExpr) em 0x1018 | HdrErr = pacotes chegando corrompidos (cabo, PHY, alimentação); TxExpr = o chip não conseguiu transmitir |
| b7 | `show scsi status` | "of 2 nodes", login 3Fh, 0 errors | Sem login (normal: nenhum driver tentou) |

### (c) Com o Windows ou o Linux **tentando o login**

Não tocar no cabo depois de b7 (um bus reset apaga os bits presos). Disparar o login:
- **Windows XP**: Gerenciador de Dispositivos → "IEEE 1394 SBP2 Device" → Ativar.
- **Linux**: carregar o módulo `firewire_sbp2` (`sudo modprobe firewire_sbp2`) e ver o `dmesg`.

Logo depois (em até 1 minuto), no console:

| Passo | Digitar | O que procurar | O que significa |
|---|---|---|---|
| c1 | (só olhar) | "pfi1 SBP LOGIN", " - node ID…", "pfi1 ML_PFI_AGENT_WRITTEN", "MAN TX ERROR", "ifi MTERR", "unsupported function", "reconnect time-out" | Qualquer uma dessas linhas prova que **a escrita do PC chegou ao agente**. Com sci=3 elas aparecem [dedução forte, registro 16h57] |
| c2 | `inw reg 0x1018` | `0040h` (ARFRxd); `0001h`/`0020h` (AgntWr/MOREnd, normalmente já zerados pelo firmware) | **ARFRxd=1 sem AgntWr**: chegou um pedido do PC, mas não no endereço do agente (foi para a ARF como pedido comum) |
| c3 | `inw reg 0x1064` | ARFThere = valor AND 01FFh | Quadlets esperando na ARF confirmam c2. **Não ler a porta de dados (0x1100)** |
| c4 | `inw reg 0x101c` | `0010h` (HdrErr), `0080h` (SntRj), `1000h` (CmdSlf) | HdrErr = pacotes corrompidos no caminho; SntRj = fila cheia, mandou "ocupado"; CmdSlf = o PC escreveu RESET_START |
| c5 | `inw reg 0x10c4` | `0010h` (MTErr), `1000h` apagado (MTTxEd = 0) | **MTErr=1**: o chip recebeu o login, tentou **buscar o ORB no PC** e a leitura falhou (o PC não respondeu ou a resposta não voltou) |
| c6 | `inw reg 0x10c0` | `1000h` (MTRtry) | O PC respondeu "ocupado" à busca do ORB |
| c7 | `inw reg 0x1074` | MRFThere > 0 (Emp `1000h` apagado) | ORB de login buscado mas **o firmware não consumiu**: aponta para o descarte por erro de self-ID (H2, flag 0x60900) ou para a tarefa pfi travada |
| c8 | `inw reg 0x108c` | `4000h` (MAgtBsy) | Agente ocupado: escritas seguintes recusadas |
| c9 | `inw reg 0x1098`, `inw reg 0x10a0`, `inw reg 0x1034`, `inw reg 0x1088` | `4010h`; `FFC1h` (ou outro nó); `4100h`; com `8000h` | O firmware **aceitou** o login e armou o agente de comando |
| c10 | `inw reg 0x10bc` | `4000h` | O PC mandou o primeiro comando SCSI (agente ativo); `C000h` = morto |
| c11 | `show scsi status` | Login node ID diferente de 3Fh; contadores de erro | Confirmação pelo firmware |

Leitura dos resultados [dedução]:

| Resultado | Conclusão provável | Próximo passo |
|---|---|---|
| Nada em c1–c11 (nenhuma linha, nenhum bit, filas vazias, `FA00h`) | **A escrita do login não chegou ao chip** como pacote válido: o PC desistiu antes (p.ex. ROM rejeitada pelo CRC errado, H5) ou o pacote se perdeu antes do link | Ver do lado do PC (Linux `dmesg`: "login failed"/"timed out"/rcode); comparar com o CRC corrigido |
| HdrErr ou SntRj ligados | Pacotes chegam corrompidos ou a fila enche | Camada física: cabo, porta (trocar de porta 1 ↔ 2), 3,3 V e terra da IMDB |
| ARFRxd ligado, ARFThere > 0, sem login | O PC escreveu, mas num endereço que o agente não reconhece | Conferir no PC o endereço usado e a ROM lida |
| MTErr ou MTRtry ligados | Login chegou; a busca do ORB no PC falhou | Lado do PC (controlador OHCI, driver) ou transmissão do scanner |
| MRFThere > 0 | ORB buscado e não tratado pelo firmware | Erro de self-ID (BRFErr em `0x1048`) ou tarefa pfi |
| Linhas "SBP LOGIN" + `4010h` em 0x1098 | Login aceito: o FireWire funciona; o Código 10 vem dos comandos SCSI (H4: scanner em erro de calibração) | Resolver o erro 32 (stitching) e repetir |

---

## 8. Resumo: provado × dedução

| Item | Situação |
|---|---|
| Barramento CPU ↔ chip, CPLD, ID do chip | **Provado** [fato, boot 7/dez 16h48] |
| Interrupção do chip chega à CPU | **Provado** [fato, "pfi1 bus reset"] |
| PHY vê o PC; self-ID sem erro | **Provado** [fato, "of 2 nodes, error code 0h"] |
| Link transmite e recebe leituras (Config ROM) | **Provado** [fato, Windows mostrou nome e IDs] |
| Bsy0 = 0, TrEn = 1, agente de gerenciamento ligado e livre | **Provado** [fato, 0x1014 = C500h, 0x108c = 9008h; decodificação deste guia] |
| Nenhum login aceito desde o boot | **Provado** [fato, `show scsi status`: login 3Fh] |
| Sem erro de cabeçalho/FIFO/transmissão **na janela da leitura das 17h02** | **Provado só para aquela janela** (bits zerados a cada interrupção atendida) |
| Escrita do PC chega ao chip | **Não provado** — é o que o passo (c) testa |
| Clock/relógio de ciclo correndo | **Dedução** (sem self-ID nada funcionaria); passo a7 prova |
| Portas, Con/Bias, velocidade do outro lado | **Só com escrita no PHY** (seção 5) |

---

## 9. Limites

- O datasheet usado para o mapa é o da variante TSB43AA82A-EP (SGLS221, TI, dez/2003), lido por espelho público; o chip da placa é TSB43AA82 sem "A" e mostra revisão 4h (a do Vagner, 3h). Mapa suposto igual, como em links/03; os valores lidos em 7/dez batem com ele.
- A leitura isolada de uma metade do registrador funcionou em 7/dez (valores coerentes), mas o datasheet não descreve se o chip "trava" o quadlet entre as duas metades. [dedução] Se algum valor parecer sem sentido, ler a metade baixa e logo a alta.
- Nenhum `outw` foi feito ou é proposto para execução. A seção 5 só registra o que seria necessário.
- Este guia não usa o manual da Contex nem publica arquivos do fabricante.

## Fontes

- Firmware `6G_1094.bin`: tabela de comandos (VA 0x4CC8E4), handlers `inw reg` 4B89C, `outw reg` 4B59C, `test im` 49BEC, `reconnect` 499DC, `tr` 472FC, `set scsi id` 475EC, `show scsi status` 4A48C/B1E0C/BB51C; reinício do chip B1D3C/BAF1C/BACDC; pedido de bus reset ao PHY BABDC; máscara de interrupção BADE4; tarefa de interrupção B54BC–B55F7.
- TI, *TSB43AA82A-EP Data Manual* (SGLS221), §3.4.1–3.4.49 (registradores) e §11.2–11.3 (registradores do PHY). Referência completa em [research/firewire/2026-12-07-fontes-ti.md](../../research/firewire/2026-12-07-fontes-ti.md) e links/03 §0.
- Logs: `logs/console/2026-12-07-1636-1718-console-mudar-trace-arquivo-picocom.txt` (inw reg e `show scsi status`, GUID omitido), `logs/console/2026-12-07-1648-boot-IMDB-rafael-sci3.txt`.
- Análises: [links/03](../../analysis/links/03-firewire-imdb-sbp2.md), [console.md](../../analysis/pt-BR-raw/console.md), [comandos_seguros.txt](../../tools/console/comandos_seguros.txt).
