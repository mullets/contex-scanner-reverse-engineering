# Scanner FireWire: block-by-block test using only the J12 console

*Translated from [docs/pt-BR/firewire-teste-pelo-console.md](../pt-BR/firewire-teste-pelo-console.md). Historical: the cause of Code 10 turned out to be the link speed (S400), found from the host side on 15 Dec — see [how we solved it](firewire-code-10-how-we-solved-it.md). The register map below remains a useful reference.*

Date: 7 Dec 2026, evening. Board: IMDB with the TI TSB43AA82 ("iSphynx II": 2-port PHY, link and SBP-2 agent in the same chip). Firmware studied: package `6G_1094` (the scanner runs Executable 1335). Complements the [chip study](firewire-ti-chip-study.md), the [firmware analysis](../../analysis/links/03-firewire-imdb-sbp2.md) and the [test log](../pt-BR/hp815mfp-registro-de-testes.md).

Goal: split the chip into blocks and say, for each, **what to type on the console** to see whether it works, without touching the hardware and without writing anything.

Labels: **[fact, source]** = read in the firmware (HEX address), in the datasheet (DS, section) or in the log; **[deduction]** = my conclusion from the facts, not yet checked on the scanner.

---

## 0. Safety rules (read before typing anything)

1. **Never start a line with a digit, `+`, `/`, `*` or `-`.** That drops into the hidden test menu ("Run test:"); test 23 writes the EEPROM. Every command in this guide starts with a letter (`inw`, `show`).
2. **Never press Enter on an empty line.**
3. **Never connect TTL to J12.** J12 is RS-232; use only the FTDI RS-232 adapter already built (J12 diagram in the repository).
4. Type **in lower case**, one command per line, and wait for the answer (`OK!` and the value, or ` Ha!` = unknown command) before the next. Check the line before Enter.
5. **Do not publish the scanner's GUID/EUI-64** (it appears in `show scsi status` and in the Config ROM). In the examples below it is `[GUID omitted]`. When copying logs to the repository, delete that field.
6. **Forbidden without a double backup and Rafael's approval:** `outw reg`, `out reg`, `wp`, `set trace level`, `tr` with an argument, `set scsi id`, `set err`, `delete task`, `reconnect … r`, and any erase/write command (full list in section 6).
7. Read **only the addresses in the table in section 3.** There are chip addresses where the read itself consumes data (section 4).
8. `inw reg` is **not** on the whitelist of `tools/console/j12_console.py` (because the address is free). So it is typed directly in picocom, as on 7 Dec, always with the log file on (`picocom -g file.txt`).

State left on 7 Dec [fact, log 17:16]: `halt adjust on` and `trace sci=3` written to the PMB. sci=3 is what makes the firmware print the FireWire messages (pfi/dfi). **Do not touch it now**: it is needed for the tests below.

---

## 1. How the registers appear on the console

- [fact, FW HEX B1ABB, B775C, B778C] The chip sits at I/O ports 0x1000–0x11FF. Each 32-bit chip register, at address `A`, is read as two 16-bit words:
  - **low half** at port `0x1000 + 2·A`;
  - **high half** at port `0x1000 + 2·A + 4`.
- [fact, DS §3] TI numbers bits the other way round: **TI bit 0 = the most significant** bit of the register.
- Conversion to what the console shows (" %04Xh"):
  - **high half** (port+4) = TI bits 0 to 15. TI bit `n` is worth `8000h >> n`. E.g.: TI 4 = `0800h`.
  - **low half** (port) = TI bits 16 to 31. TI bit `n` is worth `8000h >> (n − 16)`. E.g.: TI 31 = `0001h`.
  - [strong deduction] Consistent with the readings of 7 Dec: `inw reg 0x1014` = `C500h` gives exactly the bits the firmware sets and the datasheet defaults (section 3).
- [fact, FW HEX 4B89C] `inw reg <port>` does **a single** 16-bit read (`in ax,dx`) and prints the value. It takes one argument only, 0 to FFFFh; with two arguments or out of range it answers with the error message and reads nothing. The command itself writes nothing; the effect depends on what lives at that port.
- [deduction] Use only ports ending in 0, 4, 8 or C. Those ending in 2, 6, A, E fall on odd chip addresses (misaligned half word).

---

## 2. Block map and the command that exercises each one

| Block | What it does | How to see it on the console (existing command) | State on 7 Dec |
|---|---|---|---|
| **CPU interface** (386EX bus ↔ chip, IMDB CPLD) | Register read/write | Boot: "IMDB board with IEEE1394 present", "hfi chip ID", "1394 chip TSB43AA82 (4h) found", no ERROR 60-85. Now: `inw reg 0x1004`, `inw reg 0x1000`, `inw reg 0x17fc` | **Proven** [fact, log 16:48]: ID self-test and walking-1 passed (links/03 §2.2) |
| **XINT interrupt → CPU IRQ8** | Notifies the firmware | "pfi1 bus reset" message on every cable change; `inw reg 0x1024`/`0x1020` (mask) | **Proven** [fact, logs 7 Dec]: "pfi1 bus reset" appears |
| **24.576 MHz clock and PLL** | Time base of PHY and link | `inw reg 0x102c` twice, ~10 s apart (the chip's cycle timer) | Indirect: without a clock there would be no self-ID. Timer reading: **not done** |
| **PHY** (2 ports, arbitration, self-ID) | Connects to the cable, builds the tree | "pfi1 bus ID 3FFh, node ID 0h of N nodes, error code 0h"; `inw reg 0x104c`, `inw reg 0x1048` (self-ID result checked by the link); `inw reg 0x1008` (Root bit) | **Proven** for "sees the other node" [fact]: 2 nodes, error 0. Ports, speed and Con/Bias: only with a write (section 5) |
| **Link: transmitter/receiver** | Asynchronous packets, acks | `inw reg 0x1014`/`0x1010` (Control); latched bits of `0x101c`/`0x1018` (header errors, full FIFO, unexpected requests) | Receive/transmit of reads: **proven** (the PC read the Config ROM). Host write: **not proven** |
| **FIFOs** (ATF/ARF, MTQ/MRF, CTQ/CRF, DTF/DRF) | Packet queues | Only the **status** registers: `0x105c`, `0x1064`, `0x106c`, `0x1074`, `0x107c`, `0x1084`; `show scsi status` ("quads in CRF") | Not read (only "0 quads in CRF") |
| **Config ROM** | 1394/SBP-2 identity read by the PC | Boot with sci=3 prints WRITE/READ CONFIG ROM; `inw reg 0x11f0` (ROMValid); `inw reg 0x111c`/`0x1118` (size) | **Proven**: written and reread identically; PC read it. Header CRC wrong [fact, calculation 17:10] |
| **Auto-response** (the chip answers ROM reads on its own) | Responses without the CPU | `inw reg 0x10c4` (ARTxEd/ARErr bits), `inw reg 0x10c0` (ARRtry) | Not read |
| **Management agent** (receives the LOGIN) | PC write to FFFF F001 0000 → fetches the ORB | `inw reg 0x108c` (MAgtVld/MAgtBsy), `inw reg 0x1094`/`0x1090` (agent address), `inw reg 0x1074` (MRF), `inw reg 0x10c4` (MTErr); console: "pfi1 SBP LOGIN" | Agent **on and free** [fact, 17:02]: MAgtVld=1, MAgtBsy=0. **Never received a login** [fact, `show scsi status`] |
| **Fetch agent / command ORB** | After login, fetches the SCSI commands | `inw reg 0x109c`/`0x1098`, `0x10a0`, `0x1088` (CAg0Vld), `0x1034` (AgRdy0), `0x10bc` (State0), `0x1084` (CRF); `show scsi status` | Never got there (no login) |
| **Chip interrupts** | Event bits | `inw reg 0x101c`/`0x1018` (pending), `0x1024`/`0x1020` (mask) | Read 17:02: no mask bit pending; AgntWr=0, MOREnd=0 |
| **SBP-2/SCSI firmware** (pfi, dfi, psp) | Login, status, commands | `show scsi status`; messages with sci=3; `show status`; `show errors` | "1394 unit 1 (IDLE,IDLE)", login 3Fh, 0 errors |

---

## 3. Useful registers (read only)

"Expected" column = **[deduction]** from the datasheet (DS = TI SGLS221, TSB43AA82A-EP, §3.4) and from what the firmware writes (links/03 §1.2 and §2.3). The map of the chip without "A" was assumed identical, as in links/03 §0. Where there is a real reading, it is in the last column.

### 3.1 Identity, control and interrupts

| Type | Reg. (half) | Field / TI bit → mask on the console | Expected on a healthy link | Read |
|---|---|---|---|---|
| `inw reg 0x1004` | 00h Version (high) | Version, high part | `4300h` | — |
| `inw reg 0x1000` | 00h Version (low) | Version, low part + Revision (last 4 bits) | `8204h` on Rafael's IMDB (rev. 4); `8203h` on Vagner's (rev. 3) [deduction from the boot's "hfi chip ID: 43008204"] | — |
| `inw reg 0x100c` | 04h Misc (high) | C (TI3) `1000h` = can be bus manager; LKON (TI4) `0800h`; LPS (TI5) `0400h` = link on; Ping_Timer `01FFh` | `1400h` (C=1, LPS=1) | — |
| `inw reg 0x1008` | 04h Misc (low) | **Root (TI16) `8000h`**; AckErr (TI23) `0100h`; ATAck (TI24–27) `00F0h`; AckVld (TI31) `0001h` | Alone on the cable: Root=1. With the PC: Root=0 if the PC is root (the scanner is node 0) | — |
| `inw reg 0x1014` | 08h Control (high) | IDVal (TI0) `8000h` = bus reset data valid; RxSId (TI1) `4000h`; RSIsel (TI2) `2000h`; **Bsy0 (TI4) `0800h`** = answers "busy" to everything; TrEn (TI5) `0400h` = transmitter/receiver on; ACArbOn (TI7) `0100h`; RstTr (TI10) `0020h` | `C500h`: IDVal, RxSId, TrEn, ACArbOn; **Bsy0 = 0** | **C500h** (7 Dec 17:02) |
| `inw reg 0x1010` | 08h Control (low) | SplTrEn (TI16) `8000h`; RetryEn (TI17) `4000h`; Ackpnd (TI18) `2000h`; MAAckConf (TI19) `1000h`; CyMas (TI20) `0800h`; CyTmrEn (TI22) `0200h`; RxUnexp (TI24) `0080h` | `CA00h` (factory default; the firmware does not touch this half, as far as was read) | — |
| `inw reg 0x101c` | 0Ch Interrupt (high) | Int (TI0) `8000h`; PhInt `4000h`; **Breset (TI2) `2000h`**; CmdSlf (TI3) `1000h`; Endslf (TI4) `0800h`; Phypkt (TI5) `0400h`; **SntRj (TI8) `0080h`** = sent "busy" because of a full FIFO; PhRRx (TI9) `0040h`; IFAcc `0020h`; **HdrErr (TI11) `0010h`** = packet with bad header CRC; TCErr `0008h`; CySec (TI13) `0004h`; Cyst (TI14) `0002h` | Mask bits (Int, Breset, Endslf) = 0; HdrErr = 0; SntRj = 0 | **0006h** = CySec + Cyst |
| `inw reg 0x1018` | 0Ch Interrupt (low) | DRHUpdate (TI16) `8000h`; FaGap (TI17) `4000h`; TxRdy (TI18) `2000h`; CyDne (TI19) `1000h`; CyPnd `0800h`; CyLst (TI21) `0400h`; CyArbF `0200h`; **ATFEnd (TI24) `0080h`**; **ARFRxd (TI25) `0040h`** = an ordinary request arrived in the ARF; **MOREnd (TI26) `0020h`** = management ORB fetched; CORend (TI27) `0010h`; DTFEnd `0008h`; DRFEnd `0004h`; **TxExpr (TI30) `0002h`** = transmitter gave up; **AgntWr (TI31) `0001h`** = PC wrote to an agent | Mask bits = 0; ARFRxd = 0; TxExpr = 0 | **7400h** = FaGap, TxRdy, CyDne, CyLst |
| `inw reg 0x1024` | 10h Mask (high) | same bits as 0Ch | `A800h` (Int, Breset, Endslf) [fact, FW HEX BADE4: mask A80000BDh] | — |
| `inw reg 0x1020` | 10h Mask (low) | same | `00BDh` (ATFEnd, MOREnd, CORend, DTFEnd, DRFEnd, AgntWr). `0000h` right after a bus reset = firmware still handling (B335C suspends) | — |
| `inw reg 0x102c` | 14h Cycle Timer (high) | Seconds_Count (TI0–6) = **value ÷ 512** (0–127); the rest is part of Cycle_Count | Changes on every read; two reads ~10 s apart → seconds go up ~10 (wraps to 0 after 127) | — |
| `inw reg 0x1034` | 18h Diagnostics (high) | AckTardy (TI1) `4000h`; **AgRdy0 (TI7) `0100h`** = command agent 0 ready (only after login); MAAckconf `0002h` | `4000h` without login; `4100h` with login | — |

7 Dec reading, now decoded [strong deduction]:
- `0x1014 = C500h`: IDVal=1, RxSId=1, **TrEn=1** (transmitter and receiver on), ACArbOn=1, **Bsy0=0**. Settles the log's "to check".
- `0x101c/0x1018 = 0006h/7400h`: only isochronous-cycle and bus-idle events (CySec, Cyst, FaGap, TxRdy, CyDne, CyLst). **HdrErr=0, SntRj=0, ARFRxd=0, TxExpr=0, Phypkt=0.**
- [fact, FW HEX B553D–B55F7] The firmware's interrupt task reads 0Ch and writes back **the whole value**, which also clears the bits outside the mask. So these "latched" bits are valid **since the last interrupt serviced** (normally the last bus reset), not since boot. The 17:02 reading came after several bus resets, so it **does not cover** the login attempt at 16:53. Hence plan 5(c): read right after the attempt, without touching the cable.

### 3.2 Bus, PHY and Config ROM

| Type | Reg. (half) | Field / mask | Expected | Read |
|---|---|---|---|---|
| `inw reg 0x104c` | 24h Bus Reset (high) | BusNumber (TI0–9) = value ÷ 64; **NodeNum (TI10–15) = value AND 003Fh** (scanner's physical ID) | `FFC0h` = bus 3FFh, node 0 (matches "bus ID 3FFh, node ID 0h") | — |
| `inw reg 0x1048` | 24h Bus Reset (low) | **BRFErr_Code = value ÷ 4096** (0 = self-ID without error; codes 1–8 and F in DS §3.4.9); **NodeSum = (value ÷ 64) AND 3Fh**; CFRContID (isochronous manager) = value AND 3Fh | Without cable: NodeSum 1 → `0040h` (or `007Fh` if nobody is contender). With the PC: NodeSum 2 → `0081h` (PC = node 1 as manager) | — |
| `inw reg 0x1044` | 20h PHY Access (high) | RdPy `8000h`, WrPy `4000h` (pending requests), PhyRgAd `0F00h`, PhyRgData `00FFh` | `0000h` or the remainder of the firmware's last request | — |
| `inw reg 0x1040` | 20h PHY Access (low) | **PhyRxAd = (value ÷ 256) AND 0Fh**, **PhyRxData = value AND FFh**: the last PHY register that reached the link | See section 5: if PhyRxAd = 1, it is PHY register 1 (read by the firmware when requesting a bus reset); if 0, it is register 0 (ID, Root, CPS) [not verified] | — |
| `inw reg 0x1054` | 28h Time Limit (high) | SplitTimeOut | `3E80h` if the firmware's value stuck; `0320h` if a chip reset after the constructor went back to default (open question in links/03 §1.3) | — |
| `inw reg 0x1050` | 28h Time Limit (low) | RetryInterval / RtryLmt / ORBTimer | `08E0h` (same in both cases) | — |
| `inw reg 0x111c` and `inw reg 0x1118` | 8Ch Config ROM Control | AR_CSR_Size | `0084h` / `0084h` [fact, FW HEX B75E5 writes 00840084h] | — |
| `inw reg 0x11f0` | F8h Log/ROM Control (low) | XLOG (TI16) `8000h`; **ROMValid (TI17) `4000h`** = chip answers ROM reads; LogCD `2000h`; LogFull `1000h`; LogThere `0FFFh` | `4000h` [fact, FW HEX B772C leaves F8h = 4000h] | — |
| `inw reg 0x11f4` | F8h Log/ROM Control (high) | Log bits (LogATF, LogARF, LogMAgnt…) | `0000h` (log off) | — |
| `inw reg 0x17fc` | IMDB CPLD | Board ID | `0402h` [fact, FW HEX 54B90/55126: 402h = "IMDB board with IEEE1394 present"] | — |

### 3.3 SBP-2 agents, FIFOs and transactions

| Type | Reg. (half) | Field / mask | Expected without login | Expected with login accepted | Read |
|---|---|---|---|---|---|
| `inw reg 0x108c` | 44h ORB Fetch (high) | **MAgtVld (TI0) `8000h`**; **MAgtBsy (TI1) `4000h`**; MShtFmt (TI3) `1000h`; MORB_Prior `0F00h`… CORB_Size (TI8–15) `00FFh` | `9008h` (MAgtVld, short format, 8-quadlet ORB) | `9008h` | **9008h** (7 Dec 17:02) |
| `inw reg 0x1088` | 44h ORB Fetch (low) | **CAg0Vld (TI16) `8000h`**; DrBSnp `0800h`; DrBFtEn `0400h`; CnxFtEn `0200h`; CShtFmt `0100h`; **CAg0Rdy (TI24) `0080h`** | `0F00h` or similar, **without** `8000h` | with `8000h` | — |
| `inw reg 0x1090` / `inw reg 0x1094` | 48h Management Agent | agent offset in quadlets | `4000h` / `0000h` = FFFF F001 0000, the same as the Config ROM (key 54h = 004000h) [fact, FW HEX BA9BE] | same | — |
| `inw reg 0x1098` / `inw reg 0x109c` | 4Ch Command Agent | command agent offset | `0040h` / `0001h` (set-configuration value) [fact, FW HEX BA9E2] | **`4010h` / `0000h`** [fact, FW HEX BC3AF] | — |
| `inw reg 0x10a0` | 50h Agent Control (low) | Agent_NodeID | `FFFFh` (default, nobody) | `FFC0h` + the PC's node (e.g. `FFC1h`) | — |
| `inw reg 0x10bc` | 5Ch Agent Status (high) | **State0 (TI0–1)**: `0000h` reset, `4000h` active, `8000h` suspended, `C000h` dead; DrBll0 `2000h`; UnStEn0 `1000h` | `0000h` (cleared at every bus reset) | `4000h` after the first command | — |
| `inw reg 0x10c4` | 60h Transaction Timer (high) | DTTxEd `8000h`, DRTxEd `4000h`, ATTxEd `2000h`, **MTTxEd `1000h`**, CTTxEd `0800h`, **ARTxEd `0200h`**; DTErr `0080h`, DRErr `0040h`, **ATErr `0020h`**, **MTErr `0010h`** (failed to fetch the management ORB), CTErr `0008h`, **ARErr `0002h`** (an auto-response failed, e.g. a ROM read) | `FA00h` (all finished, no error) | `FA00h` | — |
| `inw reg 0x10c0` | 60h Transaction Timer (low) | DTRtry `8000h`, DRRtry `4000h`, ATRtry `2000h`, **MTRtry `1000h`**, CTRtry `0800h`, **ARRtry `0200h`** (retries because of "busy"); TimrNo `00F0h` | `0000h` | `0000h` | — |
| `inw reg 0x105c` | 2Ch ATF Status (high) | Ful `8000h`, AFl `4000h`, AEm `2000h`, **Emp `1000h`** | `1000h` (empty) | `1000h` | — |
| `inw reg 0x1064` | 30h ARF Status (high) | **Emp `1000h`**; **ARFThere = value AND 01FFh** (quadlets waiting) | `1000h` | `1000h` | — |
| `inw reg 0x106c` | 34h MTQ Status (high) | Emp `1000h` | `1000h` | `1000h` | — |
| `inw reg 0x1074` | 38h MRF Status (high) | **Emp `1000h`**; **MRFThere = value AND 01FFh** (management ORB stuck in the queue) | `1000h` | `1000h` (the firmware consumes it) | — |
| `inw reg 0x107c` | 3Ch CTQ Status (high) | Emp `1000h` | `1000h` | `1000h` | — |
| `inw reg 0x1084` | 40h CRF Status (high) | Emp `1000h`; CRFThere `01FFh` | `1000h` | `1000h` | "0 quads in CRF" |

The "expected" values in this section are **[deduction]** (DS §3.4.11–3.4.24 + what the firmware writes, links/03 §1.2 and §4.3).

---

## 4. Addresses that must NOT be read, and existing writes

**Do not read** (the read removes data from the queue or changes state) [fact, DS §3.4.27–3.4.49; links/03 §1.2]:

| Port | Register | Why |
|---|---|---|
| 0x1100–0x1114 | 80h/84h/88h: ARF, MRF, CRF data | Reading consumes the packet; the firmware loses the ORB or the response |
| 0x1158–0x115C | ACh: DRF data | Same |
| 0x11F8–0x11FC | FCh: Log/ROM data | Advances the log/ROM pointer; the ROM the PC reads is in the same block |
| 0x10E0–0x10F4, 0x1148–0x1154 | 70h–78h, A4h–A8h: packet entries to transmit | They are write registers; reading has no use and the effect is undocumented |
| ports ending in 2, 6, A, E | — | Odd address on the chip [deduction] |

Reads with small, acceptable side effects: `0x1008` clears the AckVld flag (informational only, the firmware does not seem to use it) [fact, DS §3.4.2; deduction for the firmware]. `in reg` (8-bit) must not be used on the chip: the chip is wired as a 16-bit device [fact, links/03 §1.1].

**Writes that exist on the console — DO NOT USE without a double backup and Rafael's approval:**

| Command | What it does | Risk |
|---|---|---|
| `outw reg <port> <value>` | [fact, FW HEX 4B59C] direct `out dx,ax`, without confirmation | Writing to 00h reverses the interface's byte order and drops FireWire until power-cycle; writing to 08h/44h/48h disarms the agent; writing PHY register 1 changes the gap count / triggers a bus reset |
| `out reg <port> <value>` | [fact, console.md] 8-bit `out` | Same, and a half word on a 16-bit device |
| `wp …` | [console.md, conf. B] writes memory/port | Not traced |

---

## 5. PHY registers (self-ID, ports, speed, node count)

**Short answer: the firmware has no command that reads the PHY, and the chip only delivers a PHY register after a written request. Reading connected ports and speed requires a write.** [fact, DS §3.4.8 and §11.2]

What can be known **without writing**:
- **Node count and ID**: `inw reg 0x1048` (NodeSum) and `inw reg 0x104c` (NodeNum). The console already prints this at every bus reset ("node ID 0h of 2 nodes").
- **Self-ID without error**: BRFErr_Code in `0x1048` (= value ÷ 4096). The link checks the self-ID packets and flags the error there; it is the same "error code" as the console message [fact, DS §3.4.9; FW HEX B32FC].
- **Root**: Root bit in `0x1008` (`8000h`).
- **Last PHY register that arrived**: `inw reg 0x1040`. [fact, FW HEX BABDC] Whenever the firmware forces a bus reset ("auto bus reset", `test im`), it requests PHY register **1** and rewrites it with the IBR bit. So if `0x1040` shows `01xxh`: `xx AND 3Fh` = gap count, bit `80h` = RHB, `40h` = IBR. If it shows `00xxh`, it would be register 0: `xx ÷ 4` = physical ID, `02h` = Root, `01h` = CPS (cable power present) [not verified whether the PHY sends register 0 on its own after self-ID].
- **Raw self-ID packets**: they sit in LOG/DRF and only come out by reading port FCh/ACh, which consumes data. **No.**

What **requires a write** (reference only; DO NOT USE without a double backup and approval):
- Reading PHY register `r` (0 to 7): write RdPy=1 and PhyRgAd=r to 20h and then read `0x1040`. On the console this would be `outw reg 0x1040 0x0000` followed by `outw reg 0x1044 0x8r00` (e.g. `0x8000` for register 0, `0x8200` for 2), and then `inw reg 0x1040`. [deduction] The low-then-high order copies the firmware (BABDC); it is unknown whether the chip accepts a half write out of that order.
- Fixed registers that would confirm the PHY: 2 → `E2h` (Extended=7, Num_Ports=2), 3 → `40h` (PHY_Speed=S400) [fact, DS Table 11-1].
- **Connected ports and the other side's speed** (page 0: AStat/BStat, Ch, **Con**, **Bias**, Dis, **Peer_Speed**, Fault): PHY register 7 must be **written** (Page_Select=0, Port_Select=port) and then registers 8 and 9 read. Writing to the PHY changes the bus state; **never** write register 1 (gap count/IBR) [fact, DS §11.2–11.3].
- Risk-free substitute: speed and ports show up on the computer's side (Linux `firewire-core`, macOS `ioreg`). *(This is how the S400 problem was eventually found.)*

---

## 6. Console commands related to FireWire / SCSI / SBP-2 / trace

Firmware table: VA 0x4CC8E4, 164 entries of 36 bytes [fact, checked that day in 6G_1094; handler = pointer − 0x400000].

| # | Command | Handler HEX | Reads / writes | Safe? |
|---|---|---|---|---|
| 2 | `hello` | 4F6DC | Only prints the command list | **Yes** |
| 5 | `show status` | 469DC | Read only (mode, sense state) | **Yes** |
| 7 | `show errors` | 46CDC | Read only (active errors; look for 60-85) | **Yes** |
| 9 | `show trace levels` | 4702C | Read only (level of each module; sci should be 3) | **Yes** |
| 10 | `show trace` | 46D7C | Resends the RAM trace buffer (whole boot + what came after) | **Yes** (takes a few seconds) |
| 13 | `set trace level <mod> <n>` | 470AC → 3B3E8 | **Writes the PMB to flash** [fact, log: 3B3E8 writes PMB+0x1C+module and calls 40B98] and restarts | **NO** without approval. Already used on 7 Dec (sci 3). Undo later: `set trace level sci 0` |
| 110 | `tr` | 472FC | Without argument = `show trace levels`; **with an argument calls 470AC/3B3E8 = writes the PMB** [fact, FW 47331/47366/47443] | Only `tr` alone; **with an argument, NO** |
| 14 | `show scsi ids` | 474EC | Only prints the PMB's SCSI IDs | Yes (irrelevant for the IMDB) |
| 15 | `set scsi id` | 475EC → 54F4C | Changes the ID and calls method +4 of each interface unit (restarts the 1394 unit) [fact, FW 4776A, 54F4C]; flash write **not verified** | **NO** |
| 73 | `show scsi status` | 4A48C → 54FEC → B1E0C | Only prints the pfi state and reads the CRF status (reg. 40h) [fact, FW BB51C] | **Yes** (on the whitelist) |
| 28 | `test im 0` / `test im 1` | 49BEC | Accepts 0 or 1, but **always** calls unit 1 (the IMDB) [fact, FW 49CA8–49CAC]: method +8 = B1D3C = stops the SCSI task, restarts the chip (reset pulse, forced bus reset, Config ROM rewritten). **Volatile** write to the chip; no flash write in the routines read (B1D3C, BAF1C, BACDC, BA98C) | **Only with approval**. Does not write flash, but drops the link and reconfigures the chip. Useful as a "reinitialise without power-cycling" test (with sci=3 it should reprint the Config ROM) [deduction] |
| 27 | `reconnect 1` | 499DC | Same chip restart (unit 1) and waits for a flag only the SCSI driver seems to set (HEX B8CB4) [fact]; for the IMDB it should print "Failed" even when it works [deduction] | **Only with approval** |
| 27 | `reconnect 1r` | 499DC | Repeats the restart in a loop until a key is pressed [fact, FW 49AB4/49B8A] | **NO** |
| 95 | `inw reg <port>` | 4B89C | One 16-bit read at the port [fact] | **Yes, only at the addresses in section 3** |
| 94 | `in reg <port>` | 4B7AC | 8-bit read | Do not use on the 1394 chip |
| 92 | `outw reg <port> <value>` | 4B59C | Direct 16-bit **write** [fact] | **DO NOT USE without a double backup and approval** |
| 91 | `out reg <port> <value>` | 4B4AC | 8-bit **write** | **DO NOT USE without a double backup and approval** |
| 98 | `wp` | 4C0CC | Writes memory/port (conf. B) | **NO** |
| 99 | `mr` | 4C17C | Reads memory (conf. B) | Not needed here |
| 162 | `set err <n>` | 4F5FC | Injects an error | **NO** |
| 74 | `delete task` | 4A4DC | Deletes a system task | **NO** |
| 26 / 29 | `reboot` / `cold boot` | 4998C / 4993C | Restart (no write) | Only if needed; prefer switching off/on with the button |
| 30 | `boot mode` | 49CFC | Restarts in download mode | **NO** |
| 4 | `show stacks` | 4695C | Task stack usage | Yes (of little use here) |

There is no console command that dumps the Config ROM or the chip registers in one go: the ROM only comes out at boot (or on a chip restart) with sci ≥ 1 [fact, links/03 §3: "READ CONFIG ROM" requires level ≥ 1].

Console messages of interest (all exist in the firmware; the pfi/dfi ones depend on sci ≥ 1, which is at 3) [fact, strings HEX F3CC3–F5DF7]:
`pfi1 bus reset`, `pfi1 re-initializing`, `pfi1 bus ID … of N nodes, error code …`, `pfi1 auto bus reset`, `pfi1 SBP LOGIN` (and other functions via "pfi1 SBP %s"), `pfi1 ML_PFI_AGENT_WRITTEN`, `pfi1 MAN TX ERROR`, `pfi1 SBP TX ERROR`, `pfi1 unsupported function N`, `pfi1 reconnect time-out`, `pfi1 transaction error: …`, `pfi1 ignoring mail …`, `ifi MTERR`, `ifi ATERR`, `dfi1 read empty MRF (…)`, `dfi1 timed-out waiting for data, CRF status: …`.

---

## 7. Test plan, in order

Before starting: scanner on, boot finished (it may be in NOT_READY because of `halt adjust`), picocom logging to a file, only one computer on FireWire.

### (a) FireWire cable **disconnected**

| Step | Type | Expect | Conclude |
|---|---|---|---|
| a1 | `show scsi status` | "1394 unit 1 (IDLE,IDLE)", "of 1 nodes", "Login node ID: 3Fh", 0 errors | pfi firmware alive, no login (normal without a cable) |
| a2 | `inw reg 0x1004` and `inw reg 0x1000` | `4300h` and `8204h` | The CPU ↔ chip bus reads the version register outside boot |
| a3 | `inw reg 0x17fc` | `0402h` | The IMDB CPLD answers |
| a4 | `inw reg 0x1014` and `inw reg 0x1010` | `C500h` and `CA00h` | Bsy0=0, TrEn=1: link ready to transmit/receive. If `0800h` is set in 0x1014, the chip is answering "busy" to everything |
| a5 | `inw reg 0x108c`, `inw reg 0x1088`, `inw reg 0x1090`, `inw reg 0x1094` | `9008h`, without `8000h`, `4000h`, `0000h` | Management agent armed at the same address the Config ROM advertises |
| a6 | `inw reg 0x1024` and `inw reg 0x1020` | `A800h` and `00BDh` | The interrupts the firmware needs are enabled |
| a7 | `inw reg 0x102c`, wait ~10 s, `inw reg 0x102c` | different values; (value ÷ 512) rises ~10 | 24.576 MHz clock and cycle timer running |
| a8 | `inw reg 0x104c` and `inw reg 0x1048` | `FFC0h`; `0040h` (or `007Fh`) | Self-ID with 1 node, error 0 |
| a9 | `inw reg 0x1008` | bit `8000h` set | Alone, the scanner is root (consistent) |
| a10 | `inw reg 0x10c4` and `inw reg 0x10c0` | `FA00h` and `0000h` | No transaction pending or in error |
| a11 | `inw reg 0x105c`, `0x1064`, `0x106c`, `0x1074`, `0x107c`, `0x1084` (one per line, each with `inw reg` in front) | `1000h` on all | All queues empty |
| a12 | `inw reg 0x1054` | `3E80h` or `0320h` | Answers the links/03 §1.3 question (whether the second reset erases the constructor's configuration). `0320h` is not a fault; it only changes the timeout to 100 ms |
| a13 | `inw reg 0x11f0`, `inw reg 0x11f4`, `inw reg 0x111c` | `4000h`, `0000h`, `0084h` | Config ROM marked valid, log off |
| a14 | `inw reg 0x1040` | note it | Baseline to compare later (section 5) |

If a1–a14 match: **CPU interface, interrupt, clock, link and agent are configured as the firmware wants.** Any difference is the first target.

### (b) Cable connected to the PC **without a driver attempting login**

Prepare the PC: on Windows XP, leave "IEEE 1394 SBP2 Device" **disabled** in Device Manager before connecting the cable; on Linux, without the `firewire_sbp2` module loaded. Enumeration (reading the Config ROM over the 1394 bus) happens anyway.

| Step | Type / do | Expect | Conclude |
|---|---|---|---|
| b1 | Connect the cable, without typing | "pfi1 bus reset" … "of 2 nodes, error code 0h" | PHY and self-ID with the PC ok (already seen on 7 Dec) |
| b2 | `inw reg 0x104c` and `inw reg 0x1048` | `FFC0h`; `0081h` | NodeSum 2, BRFErr 0, PC as manager |
| b3 | `inw reg 0x1008` | `8000h` **clear** | PC is root. If the scanner becomes root with 2 nodes, it becomes cycle master (CyMas=1); note it |
| b4 | Wait 30 s watching the console | No line, or "pfi1 auto bus reset" every ~20 s | "auto bus reset" confirms hypothesis H3 (links/03 §4.2). It did not appear on 7 Dec; if it keeps not appearing, H3 falls |
| b5 | `inw reg 0x10c4` and `inw reg 0x10c0` | `FA00h`; `0000h` | If `ARErr` (`0002h`) or `ARRtry` (`0200h`) appear: the ROM responses to the PC failed or were retried (transmission problem) |
| b6 | `inw reg 0x101c` and `inw reg 0x1018` | No `0010h` (HdrErr) and no `0080h` (SntRj) in 0x101c; no `0040h` (ARFRxd) and no `0002h` (TxExpr) in 0x1018 | HdrErr = packets arriving corrupted (cable, PHY, power); TxExpr = the chip could not transmit |
| b7 | `show scsi status` | "of 2 nodes", login 3Fh, 0 errors | No login (normal: no driver tried) |

### (c) With Windows or Linux **attempting the login**

Do not touch the cable after b7 (a bus reset clears the latched bits). Trigger the login:
- **Windows XP**: Device Manager → "IEEE 1394 SBP2 Device" → Enable.
- **Linux**: load the `firewire_sbp2` module (`sudo modprobe firewire_sbp2`) and watch `dmesg`.

Right after (within 1 minute), on the console:

| Step | Type | What to look for | What it means |
|---|---|---|---|
| c1 | (just watch) | "pfi1 SBP LOGIN", " - node ID…", "pfi1 ML_PFI_AGENT_WRITTEN", "MAN TX ERROR", "ifi MTERR", "unsupported function", "reconnect time-out" | Any of these lines proves that **the PC's write reached the agent**. With sci=3 they appear [strong deduction, log 16:57] |
| c2 | `inw reg 0x1018` | `0040h` (ARFRxd); `0001h`/`0020h` (AgntWr/MOREnd, normally already cleared by the firmware) | **ARFRxd=1 without AgntWr**: a request from the PC arrived, but not at the agent's address (it went to the ARF as an ordinary request) |
| c3 | `inw reg 0x1064` | ARFThere = value AND 01FFh | Quadlets waiting in the ARF confirm c2. **Do not read the data port (0x1100)** |
| c4 | `inw reg 0x101c` | `0010h` (HdrErr), `0080h` (SntRj), `1000h` (CmdSlf) | HdrErr = packets corrupted on the way; SntRj = queue full, sent "busy"; CmdSlf = the PC wrote RESET_START |
| c5 | `inw reg 0x10c4` | `0010h` (MTErr), `1000h` clear (MTTxEd = 0) | **MTErr=1**: the chip received the login, tried to **fetch the ORB from the PC** and the read failed (the PC did not answer or the answer did not come back) |
| c6 | `inw reg 0x10c0` | `1000h` (MTRtry) | The PC answered "busy" to the ORB fetch |
| c7 | `inw reg 0x1074` | MRFThere > 0 (Emp `1000h` clear) | Login ORB fetched but **the firmware did not consume it**: points to discard because of a self-ID error (H2, flag 0x60900) or a stuck pfi task |
| c8 | `inw reg 0x108c` | `4000h` (MAgtBsy) | Agent busy: following writes refused |
| c9 | `inw reg 0x1098`, `inw reg 0x10a0`, `inw reg 0x1034`, `inw reg 0x1088` | `4010h`; `FFC1h` (or another node); `4100h`; with `8000h` | The firmware **accepted** the login and armed the command agent |
| c10 | `inw reg 0x10bc` | `4000h` | The PC sent the first SCSI command (agent active); `C000h` = dead |
| c11 | `show scsi status` | Login node ID other than 3Fh; error counters | Confirmation by the firmware |

Reading the results [deduction]:

| Result | Probable conclusion | Next step |
|---|---|---|
| Nothing in c1–c11 (no line, no bit, empty queues, `FA00h`) | **The login write did not reach the chip** as a valid packet: the PC gave up earlier (e.g. ROM rejected because of the wrong CRC, H5) or the packet was lost before the link | Look from the PC side (Linux `dmesg`: "login failed"/"timed out"/rcode); compare with the corrected CRC |
| HdrErr or SntRj set | Packets arrive corrupted or the queue fills | Physical layer: cable, port (swap port 1 ↔ 2), the IMDB's 3.3 V and ground |
| ARFRxd set, ARFThere > 0, no login | The PC wrote, but at an address the agent does not recognise | Check on the PC the address used and the ROM read |
| MTErr or MTRtry set | Login arrived; the ORB fetch from the PC failed | PC side (OHCI controller, driver) or scanner transmission |
| MRFThere > 0 | ORB fetched and not handled by the firmware | Self-ID error (BRFErr in `0x1048`) or pfi task |
| "SBP LOGIN" lines + `4010h` in 0x1098 | Login accepted: FireWire works; Code 10 comes from the SCSI commands (H4: scanner in calibration error) | Solve error 32 (stitching) and repeat |

---

## 8. Summary: proven × deduction

| Item | Status |
|---|---|
| CPU ↔ chip bus, CPLD, chip ID | **Proven** [fact, boot 7 Dec 16:48] |
| The chip's interrupt reaches the CPU | **Proven** [fact, "pfi1 bus reset"] |
| PHY sees the PC; self-ID without error | **Proven** [fact, "of 2 nodes, error code 0h"] |
| Link transmits and receives reads (Config ROM) | **Proven** [fact, Windows showed name and IDs] |
| Bsy0 = 0, TrEn = 1, management agent on and free | **Proven** [fact, 0x1014 = C500h, 0x108c = 9008h; decoding in this guide] |
| No login accepted since boot | **Proven** [fact, `show scsi status`: login 3Fh] |
| No header/FIFO/transmission error **in the window of the 17:02 reading** | **Proven only for that window** (bits cleared at each interrupt serviced) |
| The PC's write reaches the chip | **Not proven** — this is what step (c) tests |
| Clock/cycle timer running | **Deduction** (without self-ID nothing would work); step a7 proves it |
| Ports, Con/Bias, other side's speed | **Only with a PHY write** (section 5) |

---

## 9. Limits

- The datasheet used for the map is that of the TSB43AA82A-EP variant (SGLS221, TI, Dec 2003), read from a public mirror; the chip on the board is TSB43AA82 without "A" and shows revision 4h (Vagner's, 3h). Map assumed identical, as in links/03; the values read on 7 Dec match it.
- Reading one half of a register alone worked on 7 Dec (consistent values), but the datasheet does not say whether the chip "latches" the quadlet between the two halves. [deduction] If a value looks meaningless, read the low half and then immediately the high half.
- No `outw` was done or is proposed for execution. Section 5 only records what would be needed.
- This guide does not use the Contex manual nor publish manufacturer files.

## Sources

- Firmware `6G_1094.bin`: command table (VA 0x4CC8E4), handlers `inw reg` 4B89C, `outw reg` 4B59C, `test im` 49BEC, `reconnect` 499DC, `tr` 472FC, `set scsi id` 475EC, `show scsi status` 4A48C/B1E0C/BB51C; chip restart B1D3C/BAF1C/BACDC; bus reset request to the PHY BABDC; interrupt mask BADE4; interrupt task B54BC–B55F7.
- TI, *TSB43AA82A-EP Data Manual* (SGLS221), §3.4.1–3.4.49 (registers) and §11.2–11.3 (PHY registers). Full reference in [research/firewire/2026-12-07-fontes-ti.md](../../research/firewire/2026-12-07-fontes-ti.md) and links/03 §0.
- Logs: `logs/console/2026-12-07-1636-1718-console-mudar-trace-arquivo-picocom.txt` (inw reg and `show scsi status`, GUID omitted), `logs/console/2026-12-07-1648-boot-IMDB-rafael-sci3.txt`.
- Analyses: [links/03](../../analysis/links/03-firewire-imdb-sbp2.md), [console.md](../../analysis/pt-BR-raw/console.md), [comandos_seguros.txt](../../tools/console/comandos_seguros.txt).
