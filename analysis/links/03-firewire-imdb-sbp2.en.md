# 03 - FireWire interface (IMDB01 / TSB43AA82) and the SBP-2 path in firmware 6G_1094

> **7 Dec review:** static analysis of package `6G_1094`, not a verified dump of the installed Executable 1335. See the [current review](../../docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md). A cleared interrupt snapshot does not prove absence of earlier writes; firmware clears flags. Management-agent offsets use quadlets. The complete bus-info CRC needs the GUID quadlets omitted in public logs. Installed-code identity and host-side effects remain unproven.

Versão em português (principal): [03-firewire-imdb-sbp2.md](03-firewire-imdb-sbp2.md)

## Resumo (pt-BR)

- O firmware acessa o TSB43AA82 em E/S 0x1000-0x11FF (registro `A` do chip = porta `0x1000 + 2*A`, palavra baixa; `+4` = palavra alta) e o CPLD da IMDB em 0x17FC (ID da placa, 0x402) e 0x17FE (registro de controle; bit 5 = pulso de reset do chip).
- O erro 60-85 só é gerado no boot ("sci initializing"): teste de ID/endianness no registro 00h e "walking 1" nos registros C4h/BCh. Se o console mostra "1394 chip TSB43AA82 (x) found" sem 60-85, o barramento de dados/endereço via J21 está funcionando.
- A enumeração (Config ROM) é respondida sozinha pelo chip depois da inicialização; o LOGIN depende de interrupção (IRQ8, vetor 0x70) chegar à CPU e do firmware responder. Enumerar sem conseguir logar é compatível com linha de interrupção morta, mas isso é hipótese.
- No código do LOGIN não existe nenhuma consulta ao estado de erro do scanner. INQUIRY e REQUEST SENSE nunca viram CHECK CONDITION por erro de hardware; TEST UNIT READY força status GOOD. Os outros comandos (READ/WRITE BUFFER, SEND DIAGNOSTIC, SET WINDOW, SCAN...) retornam CHECK CONDITION chave 4 enquanto houver erro de hardware ativo.
- Após cada bus reset, se passarem ~20 s sem nenhum ORB de comando, o próprio scanner reinicializa o chip e força novo bus reset, em laço. A janela de reconexão é de 1 s.
- O CRC do cabeçalho da Config ROM é calculado sobre 0x420 quadlets em vez de 0x20 (erro de firmware); consequência nos hosts não verificada.
- Nada aqui prova a causa do Code 10. As hipóteses e os testes de bancada (console serial, Linux dmesg, macOS ioreg) estão na seção 6.
- Não foi possível ligar sinais a pinos de J21: as fotos abertas mostram a SUCF01 e a fonte, não a IMDB.

---

## 0. Conventions and sources

- HEX = file-map address in `6G_1094.bin` (file offset = HEX - 0x20000, VA = 0x400000 + HEX). RAM addresses are written `[0x...]`.
- Labels: **FACT** (firmware address, datasheet page or file cited), **DEDUCTION** (basis stated), **UNVERIFIED**.
- Datasheet: Texas Instruments, *TSB43AA82A-EP 1394 Integrated PHY and Link-Layer Controller, Data Manual*, SGLS221, December 2003 (141 pages), fetched from `https://datasheet.octopart.com/V62/04650-01XE-Texas-Instruments-datasheet-11551861.pdf`. Cited below as "DS p. x-y" (printed page). It is the "A-EP" variant; the plain TSB43AA82 manual (SLLS461) was not reachable. **DEDUCTION**: register map is the same, because every access pattern below matches it.
- TI bit numbering: bit 0 = MSB (DS p. 3-1). A firmware mask `0x08000000` is therefore "TI bit 4".
- Service manual text: `agents/placa/man.txt`. Earlier notes: `analysis/pt-BR-raw/{portas,modulos,erros,console}.md`.
- Tools written for this note (all take paths as arguments): `tools/links/fwq.py` (disassembly, callers, immediates, strings), `tools/links/regscan.py` (port accesses relative to the base port), `tools/links/regconst.py` (resolves the driver's table of register offsets and masks), `tools/links/summ.py` (condensed listing), `tools/links/vt.py` (vtable dump).
- Software objects (names from the firmware's own debug strings): `sci` = interface-board init; `pfi` = 1394 unit object and task (vtable HEX D42D4); `dfi` = TSB43AA82 driver (vtable HEX D432C); `hfi` = low-level chip helper; `ifi` = interrupt service task; `psp` = SCSI command processor; `mrs` = SCSI status/sense arbiter.

---

## 1. Port map 0x1000-0x17FF

### 1.1 Addressing rule

- **FACT** (HEX B1ABB): the pfi constructor sets the driver base port to 0x1000.
- **FACT** (HEX B775C write helper, B778C read helper): a 32-bit chip register is accessed as two 16-bit I/O cycles, low word at `base+off`, high word at `base+off+4`.
- **FACT** (HEX B7381): the value read at offset 0 is compared with 0x4300820x; DS p. 3-6 gives 4300 820h as the fixed Version field of register 00h. With that anchor, chip address `A` = `off / 2`.
- **DEDUCTION** (from the rule above): CPU address bit 1 selects chip address bit 0, CPU A2 selects the 16-bit half; the chip is used as a 16-bit device inside chip-select CS0 (I/O 0x1000-0x17FF, 16 bit, per `portas.md` line 27).
- **FACT** (HEX D4DE0-D4FB0): the driver keeps its port offsets and bit masks in a constant table; `regconst.py` resolves all of them. Every offset in the table is a multiple of 8 and maps onto a register that exists in DS Table 3-1 (p. 3-2 to 3-6).

### 1.2 TSB43AA82 registers used by the firmware

All rows are **FACT** for "port / where used" (addresses given) and **FACT** for the register name (DS section 3.4.x). The "purpose" column is **DEDUCTION** from the DS bit descriptions unless a debug string says it.

| Port (lo/hi) | Chip reg | DS name (page) | Firmware use (HEX) | Purpose |
|---|---|---|---|---|
| 0x1000/0x1004 | 00h | Version/Revision (3-6) | B729C | chip-ID and endianness self-test |
| 0x1010/0x1014 | 08h | Control (3-7) | B6FFC, BAD1E, BAEAC, B335C, B33DC, BC5D6 | TI bit 4 Bsy0 set during init / suspend, cleared at the end; TI bit 7 ACArbOn set; TI bit 10 RstTr |
| 0x1018/0x101C | 0Ch | Interrupt (3-9) | B705E (write FFFFFFFF), B553D | clear all; read and acknowledge in the service task |
| 0x1020/0x1024 | 10h | Interrupt mask (3-9) | BAE24, BC4A6, BC510 | enables TI bits 0,2,4,24,26,27,28,29,31 (Int, Breset, Endslf, ATFEnd, MOREnd, COREnd, DTFEnd, DRFEnd, AgntWr) |
| 0x1040/0x1044 | 20h | PHY access (3-11) | BABDC | read PHY reg, write it back with 0x40 OR-ed in: bus reset request |
| 0x1048/0x104C | 24h | Bus reset (3-11) | BAB6C | bus number, node number, BRFErr_Code, node count |
| 0x1050/0x1054 | 28h | Time limit (3-12) | B7077 | written 0x3E8008E0: SplitTimeOut 0x3E80 (2 s), RetryInterval 8, RtryLmt 0xE |
| 0x1058/0x105C | 2Ch | ATF status (3-12) | B70C6, B7185, BB30C | size field 0x80, ATFClr (TI 19) |
| 0x1060/0x1064 | 30h | ARF status (3-13) | B70DE, BB21C | size field 0x8E, ARFClr, ARFThere |
| 0x1068/0x106C | 34h | MTQ status (3-13) | B710A, BBA40 | MTQClr |
| 0x1070/0x1074 | 38h | MRF status (3-14) | B7134, BB33C, B55AA | MRFClr, MRFEmp test |
| 0x1078/0x107C | 3Ch | CTQ status (3-14) | B7090, BB9E4 | size field 0x10, CTQClr |
| 0x1080/0x1084 | 40h | CRF status (3-15) | B70A8, BB42C, BB56B | size field 0x40, CRFClr, CRFThere |
| 0x1088/0x108C | 44h | ORB fetch control (3-16) | BAE4A, BB0DC, BC445, BC617, B5782 | MAgtVld (TI 0), MAgtBsy (TI 1), CAg0Vld (TI 16), DrBSnp (TI 20), CAg0Rdy (TI 24) |
| 0x1090/0x1094 | 48h | Management agent (3-17) | BA9BE | written 0x00004000 |
| 0x1098/0x109C | 4Ch | Command agent (3-17) | BA9E2, BC3AF | 0x00010040 at set-configuration, 0x00004010 at login |
| 0x10A0/0x10A4 | 50h | Agent control (3-17) | BC3D3-BC421, BC56F | initiator node ID, WrNdID (TI 14), AgntVld (TI 12) |
| 0x10B8/0x10BC | 5Ch | Agent status (3-19) | BB13B, BC381, BC5AC, B57E4 | DrBll0, Rst0 (TI 5), Dead0 (TI 4), DrBClr0 (TI 6) |
| 0x10C0/0x10C4 | 60h | Transaction timer control (3-20) | B557B, BBE44 | DTErr/DRErr/ATErr/MTErr/CTErr tests |
| 0x10E0, 0x10E8, 0x10F0 | 70h, 74h, 78h | Write-First / -Continue / -Update (3-22) | BBE90-BBEE7 | builds read/write request packets ("dfi ReadRequest", "dfi WriteRequest") |
| 0x1100, 0x1108, 0x1110 | 80h, 84h, 88h | ARF / MRF / CRF read (3-22, 3-23) | BB29E, BB3BE, BB5CB | response, management ORB, command ORB |
| 0x1118/0x111C | 8Ch | Config ROM control (3-23) | B75E5 | written 0x00840084 (ROM size 0x84 bytes) |
| 0x1120/0x1124 | 90h | DMA control (3-23) | BC7FD, BCBDD, BCD73 | data FIFO enable, direction, packetizers |
| 0x1128/0x112C | 94h | Bulky interface control (3-25) | BC8A2, BCC76 | bulky-data interface mode (0x1680 / 0x0370 in SendImage) |
| 0x1130, 0x1138 | 98h, 9Ch | DTF/DRF size, available (3-26) | BC92B, BD2F1 | |
| 0x1148, 0x1150 | A4h, A8h | DTF first/continue, update (3-27) | BD5F8, BD64E | PIO data-in |
| 0x1160-0x117C | B0h-BCh | DTF control (3-27) | BCAEC, BCE3E-BCE8B, B73C5 | block size/count, destination ID and offset; BCh also used by the self-test |
| 0x1180-0x119C | C0h-CCh | DRF control (3-28 ff.) | BD29E, B73A2 | C4h also used by the self-test |
| 0x11C8/0x11CC | E4h | DTF/DRF page count (3-32) | BCE02 | page-table mode |
| 0x11F0/0x11F4 | F8h | Log/ROM control (3-38) | B7604-B772C | 0x8000, 0x8400, then 0x4000 |
| 0x11F8/0x11FC | FCh | Log/ROM data (3-39) | B765C, B76E5 | Config ROM write and read-back |

- **FACT** (HEX BAFEC-BB0C4, string "dfi%c saving id: %.8s %.16s"): before a deliberate bus reset the driver writes the 8+16 identity characters into registers E4h, B8h, BCh, C4h, C8h, CCh. **DEDUCTION**: the chip is used as scratch storage for the identity across a restart. **UNVERIFIED**: who reads it back (not in this image).

### 1.3 CPLD / board registers (IC1 "IMD.002-1" by deduction)

| Port | Access | Firmware use (HEX) | Label |
|---|---|---|---|
| 0x17FE/0x17FF | 16-bit R/W, called "REG00" in debug strings | 54A1C: walking-1 then walking-0 over 16 bits, read back and compare | FACT |
| 0x17FC | 16-bit read | 54B90: board ID, cached in `[0x4E764]`; 0x402 prints "IMDB board with IEEE1394 present" (HEX 55126) | FACT |
| 0x17FE bit 5 | set, delay loop, clear | B6FCE, B701C, BACF3, BAF33, always followed by setting Bsy0 in reg 08h | FACT; meaning "reset strobe to the 1394 chip" is DEDUCTION |
| 0x17FE bit 6 | cleared at pfi init (B1B18); set by B5A1A, cleared by B5A08; set in SendImage (BCED0) | FACT; meaning "enable bulk-data handshake" is DEDUCTION |
| 0x17FE bit 7 | cleared at pfi init (B1B08) and in SendImage (BCD22) | FACT; meaning UNVERIFIED |
| 0x17FA | used only by the USB/SCSI drivers (`portas.md` line 114) | FACT (earlier note) |

- **DEDUCTION**: these registers live in the IMDB CPLD because they answer inside CS0 at an address the TSB43AA82 (8 address bits, DS p. 3-1) cannot decode, and because 0x17FC returns a board-specific ID.
- **UNVERIFIED**: whether bit 5 drives the chip's hard reset pin. If it does, the Time-limit and FIFO-size writes made once in the constructor (section 2.2 step 6) are lost by the second pulse in BACDC and datasheet defaults apply.

---

## 2. Initialisation and the 60-85 self-test

### 2.1 "sci initializing" (HEX 54BBC)

1. **FACT** (54BBC): prints "sci initializing... ".
2. **FACT** (54A1C): REG00 test at 0x17FE; on success reads 0x17FC. On failure the ID is forced to 0 ("IM board NOT present", HEX 550A5).
3. **FACT** (54CD6-54CE3): for ID 0x402 the code calls `0x44748(0, 2)` and then `0x54D9C(slot=1, type=3)`. Jump table HEX 54F30: type 3 allocates 0x9F8 bytes and runs the pfi constructor B1A5C.
4. **FACT** (54ED8): if the object is NULL, error 0xCC is raised with " (IM%c)".
5. **FACT** (B1A7C): pfi init allocates the dfi driver (0x68 bytes), base 0x1000, stores the slot number (dfi+0x58 = 1), clears 0x17FE bits 7 and 6, creates its mailbox.
6. **FACT** (B1BA4-B1BCE): reads port 0xF86A, and if any of bits 0-2 is 0 prints "REBOOTED" and sets `[pfi+0x86C]=1`. **DEDUCTION**: warm-restart detection.
7. **FACT** (B586C): creates the "ServiceIsr" task (HEX B54BC) and installs the interrupt handler: slot 0 uses vector 0x0D (handler B595C), slot 1 uses vector 0x70 (handler B59AC).
8. **FACT** (BA92C, B6FBC): sets bit 2 of port 0x2C0, calls `0x446A8(3)`, clears bit 4 of 0x2C0, then runs the chip constructor (2.2).

### 2.2 Chip constructor (HEX B6FBC) and self-test (HEX B729C)

1. **FACT** (B6FCE-B6FF9): pulse 0x17FE bit 5.
2. **FACT** (B6FFC-B700D): reg 08h |= 0x08000000 (Bsy0: DS p. 3-7, "ack_busy_X is sent to all incoming packets").
3. **FACT** (B729C-B731B): read reg 00h (value V1); write FFFFFFFF; read (V2); write 0.
4. **FACT** (B7336-B7386): read again (V3). Pass conditions: V3 == V1; low16(V1) == high16(V2); high16(V1) == low16(V2); (V1 & 0xFFFFFFF0) == 0x43008200. DS p. 3-6: writing FFFFFFFF swaps host-interface endianness, writing 0 restores it.
5. **FACT** (B74C5): if a comparison fails, error 0x55 is raised with " (failed to read chip ID: %08X %08X)" and ports 0x1000/0x1004 are dumped. (B74A5): if only the ID differs, error 0x55 with "(chip ID unknown: %08Xh)". Error index 0x55 is "ERROR 60-85: IMx, 1394 chip error" (`erros.md` line 107).
6. **FACT** (B739D-B7498): for v = 1, 2, 4 ... 0x40000000: write v to reg C4h and ~v to reg BCh, read both back; a mismatch raises error 0x55 with " (%04Xh: %08Xh<>%08Xh)" (port offset 0x188 or 0x178, read value, expected value).
7. **FACT** (B701A-B71D0): second reset pulse and Bsy0; reg 0Ch = FFFFFFFF; reg 28h = 0x3E8008E0; regs 3Ch = 0x10, 40h = 0x40, 2Ch = 0x80, 30h = 0x8E; then TI bit 19 (xxxClr) set in 34h, 38h, 3Ch, 40h, 2Ch, 30h.
8. **FACT** (callers: B729C only from B7015; B6FBC only from BA981): the self-test runs once per boot. There is no later re-test.

What 60-85 does and does not tell:

- **DEDUCTION** (from steps 3-6): a pass proves chip select, read/write strobes, D0-D15 in both halves and at least address lines distinguishing 00h, BCh, C4h. It exercises no interrupt, no PHY, no cable-side function.
- **DEDUCTION**: "enumerates on the PC" plus "no 60-85" leaves the interrupt line, the PHY/link behaviour after login, and firmware state as the open areas.

### 2.3 pfi task start (HEX B318C) and chip bring-up (HEX BACDC)

1. **FACT** (B3199): the task first calls dfi method +0x0C = BACDC.
2. **FACT** (BACEC): mask the board interrupt (HEX B71DC writes the 8259 mask at 0xF021/0xF0A1 using the IRQ number from table HEX CEF58: slot 0 = 5, slot 1 = 8).
3. **FACT** (BACF3-BAD79): reset pulse; reg 08h |= Bsy0; reg 08h |= TI bit 7 (ACArbOn).
4. **FACT** (BADE1): "set configuration" (BA98C, section 3).
5. **FACT** (BADE4-BAE47): interrupt mask register written (see table).
6. **FACT** (BAE4A-BAEA1): reg 44h |= TI bit 0 (MAgtVld). DS p. 3-16: from here the chip fetches a management ORB by itself when the initiator writes the management agent register.
7. **FACT** (BAEA7-BAF04): unmask the interrupt, clear Bsy0.

---

## 3. Configuration ROM as built by the firmware (HEX BA98C)

**FACT** for every value (immediates at BAA04-BAADD); layout names from IEEE 1394 / SBP-2 and DS Figure 5-1 (p. 5-1), which shows the same keys.

| ROM offset | Value | Meaning | Source |
|---|---|---|---|
| 0x00 | 0x0420xxxx | bus info header: info_length 4, crc_length 0x20, CRC filled in | immediate 0x04200000 at BAA17 |
| 0x04 | 0x31333934 | "1394" | BAA32 |
| 0x08 | 0x00FF2000 | node options | BAA3E |
| 0x0C | 0x0008C3nn | vendor 0x0008C3 + chip_ID_hi | `0x8C300 | ([0x486D8] & 0xFF)` at BAA2D-BAA45 |
| 0x10 | `[0x486DC]` | chip_ID_lo | BAA09 |
| 0x14 | 0x0004xxxx | root directory, 4 entries | BAA04 |
| 0x18 | 0x030008C3 | Module_Vendor_ID 0x0008C3 | BAA4A |
| 0x1C | 0x8100000E | vendor text leaf, offset 0x0E quadlets | BAA51 |
| 0x20 | 0x0C0083C0 | Node_Capabilities | BAA58 |
| 0x24 | 0xD1000001 | unit directory, offset 1 | BAA5F |
| 0x28 | 0x000Axxxx | unit directory, 10 entries | BAA66 |
| 0x2C | 0x1200609E | Unit_Spec_ID 0x00609E | BAA6D |
| 0x30 | 0x13010483 | Unit_SW_Version 0x010483 | BAA74 |
| 0x34 | 0x3800609E | Command_Set_Spec_ID 0x00609E | BAA7B |
| 0x38 | 0x390104D8 | Command_Set 0x0104D8 | BAA82 |
| 0x3C | 0x54004000 | Management_Agent offset 0x4000 quadlets = FFFF F001 0000 | BAA89 |
| 0x40 | 0x3A000A08 | Unit_Characteristics | BAA90 |
| 0x44 | 0x3D000004 | key 0x3D, value 4 (reconnect timeout in SBP-2 naming) | BAA97 |
| 0x48 | 0x14060000 | Logical_Unit_Number: device type 6 (scanner), LUN 0 | BAA9E |
| 0x4C | 0x1700nnnn | Model_ID = 16-bit `[0x4865C]` | BAAA5, BAAEA-BAAFF |
| 0x50 | 0x81000006 | model text leaf, offset 6 | BAAAC |
| 0x54-0x64 | leaf, 4 quadlets | vendor text; default "Contex  ", overwritten with 9 bytes from `[0x4865E]` | BAAB3-BAABA, BAAFD-BAB02 (HEX 3AEA8 mode 1) |
| 0x68-0x80 | leaf, 6 quadlets | model text; default "Scanner 00      ", overwritten with 17 bytes from `[0x48667]` | BAAC8-BAADD, BAB0B-BAB0D (HEX 3AEA8 mode 2) |

- **FACT** (HEX 3A025-3A058): the same RAM strings `[0x4865E]` (8 chars) and `[0x48667]` (16 chars) are the SCSI INQUIRY vendor and product fields.
- **DEDUCTION** (string "\n%.8s%.16s (%s - %s)" printed at HEX 37D56 from the same addresses; model records such as "hp 815mfp" near file offset 0xAB553 in `fir_strings.txt`): the strings come from the model table selected by scanner type, so an HP-badged unit does not announce "Contex". **UNVERIFIED**: exact text on this unit.
- **FACT** (B75CC): the ROM is loaded as: reg 8Ch = 0x00840084; reg F8h = 0x8000 then 0x8400; 33 quadlets to reg FCh; F8h = 0x8400; optional read-back print "READ CONFIG ROM" only at debug level >= 1; F8h = 0x4000 (TI bit 17 ROMValid, DS p. 3-38). After that the chip answers Config ROM reads by itself (DS p. 3-38, ROMValid description).
- **DEDUCTION**: Config ROM enumeration on the PC needs no CPU activity after BACDC has run once.

### 3.1 CRC routine and a header-CRC defect

- **FACT** (HEX B753C): the CRC helper takes a pointer to a header quadlet, uses the header's upper 16 bits as the number of following quadlets, runs the CRC-16 nibble algorithm, and stores the result in the lower 16 bits. It is called for root directory, unit directory, both leaves, then the bus-info header (BAB1B-BAB4A).
- **FACT**: for the directory and leaf headers the upper 16 bits are the length (4, 0xA, 4, 6), which is correct. For the bus-info header 0x04200000 the upper 16 bits are 0x0420, so the loop runs over 1056 quadlets, although the ROM is 33 quadlets and crc_length says 0x20.
- **DEDUCTION**: the rom_crc field is computed over the ROM plus about 4 KB of whatever follows on the task stack and object, so it will normally not match a CRC taken over crc_length quadlets, and it may differ from boot to boot.
- **UNVERIFIED**: effect on hosts. All three PCs showed a device name, so the ROM was read; whether any Windows component rejects a bad bus-info CRC later is not known.
- **FACT** (HEX 3AEA8): the text copy writes 9 and 17 bytes. The 9th vendor byte lands in the top byte of the model-leaf header; the 17th model byte lands one byte past the local buffer. **DEDUCTION**: harmless when those bytes are NUL (they are the string terminators), which is the expected case.

---

## 4. SBP-2 path

### 4.1 Interrupt service task (HEX B54BC)

**FACT** for each line (addresses given); interrupt bit names from DS p. 3-9, 3-10.

| Interrupt bit (reg 0Ch) | Condition | Mail posted to pfi | HEX |
|---|---|---|---|
| Breset (TI 2) | - | 0x40000000 ("bus reset") | B55FA |
| Endslf (TI 4) | - | 0x20000000 (self-ID done) | B561C |
| ATFEnd (TI 24) | ATErr clear / set in reg 60h | 1 / "ifi ATERR" | B56BB |
| MOREnd (TI 26) | MTErr set | 3, "ifi MTERR" | B5706 |
| MOREnd (TI 26) | MRF not empty **and** `[0x60900] != 1` | 0 (management request) | B571F-B573D |
| COREnd (TI 27) | CTErr clear | 5 (command ORB) | B5782-B5838 |
| DTFEnd / DRFEnd (TI 28 / 29) | error bit clear / set | 1 / 3 | B5635, B5678 |
| AgntWr (TI 31) | - | 0x0C ("ML_PFI_AGENT_WRITTEN") | B5843 |

- **FACT** (B32FC-B330F): `[0x60900]` is set to 1 when the BRFErr_Code field of reg 24h is non-zero after self-ID, and cleared when it is zero. The print is "pfi%c bus ID %Xh, node ID %Xh of %d nodes, error code %Xh".
- **DEDUCTION**: after a bus reset with a self-ID error (codes on DS p. 3-11) a management ORB is fetched by the chip but dropped by the firmware: no login response, no status.

### 4.2 Bus reset handling and the two timers

- **FACT** (B3280-B329F, B1C7C): on the bus-reset mail the task prints "pfi%c bus reset", suspends the chip (Bsy0 + interrupt mask, HEX B335C), prints "pfi%c re-initializing", sets `[pfi+0x86C]=1`, records the tick count in `[pfi+0x9F0]` with `[pfi+0x9F4]=1`, and resumes (HEX B33DC).
- **FACT** (B319C-B31C8): while `[pfi+0x86C]` is non-zero the mailbox wait uses a timeout of `(1000000/[HEX C4A8C]) * 20` ticks; `[HEX C4A8C]` = 5000. (B202E-B2049): the same divisor converts ticks to seconds, so the timeout is 20 s.
- **FACT** (B31E6-B320B): on timeout the task prints "pfi%c auto bus reset" and calls pfi method +0x08 (HEX B1D3C): stop, "saving id", reset pulse, PHY bus-reset request (BABDC), 7 delays, full chip bring-up (BACDC).
- **FACT** (B2AA0): `[pfi+0x86C]` is cleared only when a command ORB has been fetched successfully. (B1CE1): it is set again by every bus reset.
- **DEDUCTION**: connected to a host that never sends a command ORB, the scanner generates a bus reset roughly every 20 s for as long as that lasts.
- **FACT** (B1FDE-B20A3): on the first management ORB after a bus reset the firmware prints "pfi%c bus reset timeout: %d sec, elapsed: %d sec" with the constant 1, and if more than 1 s elapsed prints "pfi%c reconnect time-out" and forgets the login (node ID 0xFFFF, EUI-64 all ones).
- **DEDUCTION**: the reconnect window is 1 s, consistent with reconnect_hold = 0 in the login response (4.3).

### 4.3 Management ORB and LOGIN (HEX B1F8C, B210C, B215C, B219C, B259C)

1. **FACT** (B1FC3-B1FDC): 11 quadlets are read from the MRF into `pfi+0x878...`. Fields used later: initiator node ID `[+0x87E]`, ORB address `[+0x87C]`/`[+0x880]`, login-response address `[+0x88C]`/`[+0x890]`, function byte `[+0x896]`, status-FIFO address `[+0x89C]`/`[+0x8A0]`.
2. **FACT** (B20AD-B2105): for function 0 (LOGIN), and for RECONNECT while a login exists, the firmware sends a quadlet read request to the initiator at FFFF F000 040C, then (B2134-B2149) at FFFF F000 0410, and stores the two answers as the initiator EUI-64 (`[+0x92C]`, `[+0x928]`). State name "GET_EUI64".
3. **FACT** (B269C-B26E1): a transmit error in the management state machine prints "pfi%c MAN TX ERROR" and calls pfi method +0x08, the same full re-init plus bus reset as in 4.2.
4. **FACT** (B21DC-B21F0, tables HEX B2568 / B2584): function dispatch: 0 LOGIN, 1 QUERY_LOGINS, 3 RECONNECT, 7 LOGOUT, 0xC ABORT TASK SET, 0xE LOGICAL UNIT RESET. Every other code prints "pfi%c unsupported function %d" and sets status 1.
5. **FACT** (B21F7-B226E): LOGIN is accepted when no login exists (`[+0x93A] == 0xFFFF`) or when the requester's EUI-64 equals the stored one. Any other requester gets status 8 (string table: "RESOURCES UNAVAILABLE"). The branch that would set status 4 at B222E cannot be reached with differing EUI-64 values.
6. **FACT** (B226E-B22AE): accepted login: a 12-byte block write to the login-response address with quadlets 0x000C0000, 0x0000FFFF, 0xF0010040. In SBP-2 terms: length 12, login_ID 0, command_block_agent FFFF F001 0040, and (not sent, length is 12) reconnect_hold 0.
7. **FACT** (B22B1-B230B, BC3AC-BC500): the request context is copied as the active login; reg 4Ch = 0x00004010 (0x4010 quadlets = F001 0040, matching step 6 and DS p. 3-17); reg 50h gets the initiator node ID with WrNdID; reg 44h |= CAg0Vld; the AgntWr interrupt is enabled.
8. **FACT** (B259C-B2616): status block, 8 bytes, to the status FIFO: first quadlet `((0x4100 | status) << 16) | ORB_offset_hi`, second quadlet ORB_offset_lo. The status-FIFO address of a successful login is kept in `[0x5F6BC]`/`[0x5F6C0]` and used for all later command status (B2B8C).
9. **FACT** (B231C-B23A9): RECONNECT succeeds only if a login exists and the EUI-64 matches; otherwise status 4 ("ACCESS DENIED" in the string table).
10. **FACT** (whole range B1F8C-B2669 inspected): none of these functions reads the error-module variables (`[0x22C00]`, the active-error vector 0x22D28...) or any scanner-state flag. The only state consulted is the login record, the bus-reset timestamp and `[0x60900]`.

What a login needs, in order (**DEDUCTION** from 2.3, 4.1, 4.3):

1. Chip brought up, Bsy0 cleared, MAgtVld set (firmware ran BACDC to the end).
2. The chip's interrupt reaches the CPU on the vector installed for slot 1.
3. Last self-ID finished with BRFErr_Code = 0.
4. The host answers two quadlet reads of its own Config ROM (EUI-64).
5. The host accepts a block write to its login-response buffer and one to its status FIFO.
6. For later reconnects: the RECONNECT ORB arrives within 1 s of the bus reset.

### 4.4 Command ORBs (HEX B2A8C, BB55C)

- **FACT** (BB56B-BB5C9): on the command-ORB mail the driver waits until CRF status shows at least 11 quadlets (up to 11 polls one tick apart), otherwise prints "dfi%c timed-out waiting for data, CRF status: %08Xh".
- **FACT** (BB5CB-BB7CD): 11 reads of reg 88h; debug prints name the fields: OrbHigh/OrbLow, NextOrbHigh/Low, DataDescriptorHigh/Low, ReturnPacketControlInfo, "scsi cdb:" (12 bytes).
- **FACT** (B2A9D-B2ACE): on success `[pfi+0x86C]=0`, a watchdog is armed (HEX 5A48C) and the SCSI processor is started (HEX 2AE68, which creates the psp task at HEX 2B568).
- **FACT** (B2BDC-B2C16): a transmit error here prints "pfi%c SBP TX ERROR" and performs an agent reset ("dfi AGENT RESET", HEX BC35C).
- **FACT** (regscan over HEX BA98C-BD905: no access to 0xF0xx): the 1394 driver never programs the 386EX DMA controller. Image data ("dfi%c SendImage", HEX BCB9C) is set up only through chip regs 90h/94h/98h/B0h-BCh, CPLD 0x17FE bits 6/7 and main-board ports 0x240/0x260/0x2C0 (HEX 446A8). **DEDUCTION**: bulk data goes from the main-board data path straight into the chip's bulky-data interface by hardware handshake.

### 4.5 SCSI dispatcher (HEX 2B568, table HEX C4BE8)

**FACT**: command table (opcode, handler HEX): 00 TEST UNIT READY 31D08; 03 REQUEST SENSE 2F468; 12 INQUIRY 2C408; 16 RESERVE 2F558; 17 RELEASE 2F3C8; 1B SCAN 2F608; 1C RECEIVE DIAGNOSTIC 2F2F8; 1D SEND DIAGNOSTIC 30C88; 24 SET WINDOW 30FC8; 25 GET WINDOW 2C138; 28 READ 2C898; 2A SEND 2F9D8; 31 OBJECT POSITION 2C518; 34 GET DATA BUFFER STATUS 2BF98; 3B WRITE BUFFER 31D28; 3C READ BUFFER 2DF28.

- **FACT** (2B725-2B753): an opcode not in the table raises error 0x96.
- **FACT** (2B5C3-2B5EF): CDB byte 1 bits 3-5 non-zero raises error 0xA8. (2B63C-2B681): a non-zero LUN for any command except INQUIRY and REQUEST SENSE raises error 0xA9.
- **FACT** (2C408-2C4C3, 39FC8): INQUIRY returns device type 6, version 2, response format 2, additional length 0x1F, vendor and product from RAM (section 3), and 0x7F in byte 0 for a non-zero LUN. The handler has no branch on any error state.
- **FACT** (31D08-31D25): TEST UNIT READY prints its name, calls HEX 5440C (sets `[0x4E750]=1`, "forced GOOD") and returns 0.

### 4.6 How the scanner's error state reaches the SCSI status (HEX 544AC, 5474C)

- **FACT** (2AFF8-2B01C; callers of the "pre-status" variant 2AE38 are only in the USB code at AB541-AD99A): on the 1394/SCSI path the status is computed once, at the end of each command, by `544AC(opcode, unit, 0)`.
- **FACT** (544AC, in order): (1) interface code from the unit (`[pfi+0x44]`); (2) psp code `[0x35950]`; (3) if `[0x4E750]` is set: "mrs forced GOOD", return; (4) error-module code `[0x22C00]` (HEX 20D78); then mrs, pop, pio, psc, pad, pho codes. Each code is passed to 5474C; the first that qualifies gives status 2 (CHECK CONDITION) with sense key/ASC/ASCQ = the three bytes of the code.
- **FACT** (5474C, tables HEX CE900 and CEB50): a code qualifies when `class_mask(code) & opcode_bit(opcode)` is non-zero. Opcode bits: REQUEST SENSE 0x1, INQUIRY 0x2, GET DATA BUFFER STATUS 0x4, OBJECT POSITION 0x8, READ 0x10, READ BUFFER 0x20, RECEIVE DIAGNOSTIC 0x40, RELEASE 0x80, RESERVE 0x100, SCAN 0x200, SEND 0x400, SET WINDOW 0x800, SEND DIAGNOSTIC 0x1000, TEST UNIT READY 0x2000, WRITE BUFFER 0x4000, GET WINDOW 0x8000.
- **FACT** (table HEX CE900, 74 entries): every sense code with key 4 (04/91/xx, 04/A0/1x, 04/B0/xx) has class mask 0xFFFFFFFC, except 04/0C/00 (0x1000). Only 05/24/00 and 0B/4A/00 have 0xFFFFFFFF. 02/29/00 has 0xFFFFDFFC.
- **FACT** (`erros.md` section 1 and table): hardware errors carry sense values 0x4B0xx, 0x4A0xx, 0x491xx; error 60-85 carries 0x4B00B.

Resulting behaviour while a hardware error is active (**DEDUCTION** from the facts above, valid if the active error's sense code is one of the key-4 codes with mask 0xFFFFFFFC):

| Request | Answer | Basis |
|---|---|---|
| LOGIN, RECONNECT, QUERY_LOGINS | unchanged | 4.3 item 10 |
| INQUIRY | GOOD, normal data | opcode bit 0x2 not in 0xFFFFFFFC |
| REQUEST SENSE | GOOD, returns the stored sense (key 4) | opcode bit 0x1 not in mask; handler 2F468 |
| TEST UNIT READY | GOOD | "forced GOOD" precedes the error-module check |
| READ BUFFER, WRITE BUFFER, SEND DIAGNOSTIC, SET/GET WINDOW, SCAN, READ, SEND, RESERVE, RELEASE, OBJECT POSITION, GET DATA BUFFER STATUS | CHECK CONDITION, key 4 | opcode bits inside mask |

- **FACT** (table entry 02/29/00, mask 0xFFFFDFFC): the "power on / reset" condition also spares TEST UNIT READY, INQUIRY and REQUEST SENSE.
- **UNVERIFIED**: which sense code the specific camera/calibration error on this unit latches, and whether it is in the error-module slot or another module's slot.

### 4.7 What this means for "Code 10" (hypotheses only)

None of the following is established. Each is a hypothesis with its firmware basis.

- **H1 - interrupt never reaches the CPU.** Basis: enumeration is chip-autonomous (section 3); login is not (4.1, 4.3). Prediction: Config ROM readable, login times out on every host, scanner console never prints "pfi1 bus reset". Two interface boards failing alike would point at the main-board side of J21 or the CPU pin. **UNVERIFIED**.
- **H2 - self-ID error flag.** Basis: `[0x60900]` drops management ORBs (4.1). Prediction: console prints "error code" non-zero; hosts see login time-outs. **UNVERIFIED**.
- **H3 - 20 s self bus reset / 1 s reconnect.** Basis: 4.2. Prediction: on a host with no driver sending commands, a bus reset about every 20 s; a Windows driver that logs in but is slow to send its first command, or slow to reconnect, loses the login. Whether Windows turns that into Code 10 is **UNVERIFIED**.
- **H4 - driver start command rejected because of the latched hardware error.** Basis: 4.6: login, INQUIRY and TEST UNIT READY succeed, but READ BUFFER / WRITE BUFFER / SEND DIAGNOSTIC return CHECK CONDITION key 4. If the Contex driver's start sequence uses one of those and treats the failure as fatal, the device would show Code 10 while the scanner is in error. What the Windows SBP-2 port driver and the Contex driver actually send at start is **UNVERIFIED** (no driver was analysed here).
- **H5 - bad bus-info CRC.** Basis: 3.1. Present on every unit running this firmware if the deduction holds, so by itself it does not explain a unit-specific failure. **UNVERIFIED**.
- **Not supported by the code:** a scanner error state making the firmware refuse or ignore LOGIN (4.3 item 10), or changing the INQUIRY data (4.5).

---

## 5. Lines on J21 this depends on

- **FACT** (`portas.md` line 27): I/O 0x1000-0x17FF is chip-select CS0, 16-bit, 6 wait states. **DEDUCTION**: CS0# (386EX pin "P2.0/CS0#", `agents/placa/386ex.md`), RD#/WR#, D0-D15 and the low address lines must cross J21 to the IMDB; the split between the chip (0x1000-0x11FF) and the CPLD registers (0x17FC-0x17FF) is decoded on the IMDB.
- **FACT** (HEX CEF58, B586C, 54CDF): the IMDB 1394 unit is slot 1, IRQ number 8, vector 0x70. (`portas.md` line 41): slave 8259 base vector is 0x70, INTCFG = 0x0F, P3CFG |= 0x3C.
- **DEDUCTION** (Intel386 EX interrupt structure, recalled from the Intel manual, not from a page in the local notes): vector 0x70 is slave IR0, which INTCFG bit 0 connects to the external pin INT4 ("INT4/TMRCLK0" in `386ex.md`). **UNVERIFIED** against the manual page and against the board.
- **FACT** (HEX B595C, B59AC): both handlers clear bit 6 of port 0xF872 (P3LTC) before posting the mail and sending EOI. **UNVERIFIED**: what P3.6 drives.
- **FACT** (HEX B54E8, 549FC): on a wake-up of the service task with a non-zero mail value, it masks slave IR4 at 0xF0A1, writes 0xF00D and reads 0xF008 (386EX DMA registers), then clears 0x17FE bit 6. Apart from that the 1394 driver does not use the CPU DMA (4.4).
- **FACT** (`man.txt` Fig. 3-13 text, lines 2545-2556): the IMD block diagram labels "DMA1" between SUC and the IEEE 1394 controller, with a 49.152 MHz oscillator. **DEDUCTION**: "DMA1" is the bulk-data request/acknowledge pair between the main-board data path and the chip's bulky-data interface. **UNVERIFIED**: whether it is also wired to the 386EX DRQ1/DACK1# pins.
- **FACT** (0x17FE bit 5, section 1.3): the chip reset strobe is a CPLD register bit, so it needs no dedicated J21 line beyond the bus.
- **Not determinable here:** J21 pin numbers, the CPLD equations, IC7/IC8 direction control. The four upload photos opened (02605ca3, 1c0c6a94, 62291901, 2ac6c574) show the SUCF01 main board (J21 and the labelled device "SUC.006-1" beside it) and a power supply, not the IMDB; the remaining uploads were not opened.

---

## 6. Bench observations that confirm or kill each hypothesis

### 6.1 Scanner service console (SIO1, 115200, per `console.md`)

| Look for | Meaning |
|---|---|
| "sci initializing...", "IMDB board with IEEE1394 present", "1394 chip TSB43AA82 (xh) found", no "ERROR 60-85" | section 2 passed: bus to the chip is good |
| "IM board NOT present" or "IM board NOT known (%04Xh)" | REG00 test or ID read failed: J21 bus / CPLD |
| After plugging the cable: "pfi1 bus reset", "pfi1 re-initializing", "pfi1 bus ID .. node ID .. of N nodes, error code 0h" | interrupt path works; kills H1. Non-zero error code supports H2 |
| No "pfi1 bus reset" at all while the PC lists the device | supports H1 |
| "pfi1 SBP LOGIN" followed by " - node ID: .., EUI64: .." | login accepted by the firmware |
| "pfi1 MAN TX ERROR", "ifi MTERR", "ifi ATERR" | host did not answer the EUI-64 reads or the response/status writes |
| "pfi1 auto bus reset" every ~20 s | supports H3: no command ORB arrives |
| "psp1 INQUIRY: n", "psp1 TEST UNIT READY", then "mrs CHK_CONDITION err: %08X" on another command | supports H4; the hex value is the sense code |
| "pfi1 reconnect time-out" | host reconnect later than 1 s |

Some of these lines print only at debug level >= 1 or 2 (`[[0x102B4]+0x24]`); the console command that sets the level is in `console.md` (**UNVERIFIED** here which one).

### 6.2 Linux (firewire-core, firewire-sbp2)

- `dmesg` after plugging: a "created device fwN: GUID 0008c3..." line confirms the ROM and gives the EUI-64 (expect vendor 0008C3). No such line: PHY/cable problem, outside this analysis.
- `xxd /sys/bus/firewire/devices/fwN/config_rom` (or `hexdump`): compare with the table in section 3; recompute the bus-info CRC over 32 quadlets. A mismatch with correct directory CRCs confirms 3.1.
- "firewire_sbp2: fwN.0: logged in to LUN 0000" kills H1 and H2 for that boot. "failed to login to LUN 0000" or a login time-out with the ROM readable supports H1/H2.
- With `firewire-sbp2` unloaded or blacklisted: periodic bus-reset / "rediscovered device" lines about every 20 s confirm 4.2 (H3). No periodic resets kills that deduction.
- After login: `sg_inq`, `sg_turs`, `sg_requests` on the generic SCSI node. Expected with the scanner in error: INQUIRY good (type 6), TEST UNIT READY good, REQUEST SENSE returning key 4. Then one READ BUFFER via `sg_raw`: CHECK CONDITION with key 4 supports H4; GOOD kills it for that error.
- "reconnect failed" / "error status" lines after a bus reset relate to the 1 s window.

### 6.3 macOS

- `ioreg -p IOFireWire -l -w0`: an IOFireWireDevice with "Vendor_ID" 0x8c3 and a GUID, an IOFireWireUnit with "Unit_Spec_ID" 0x609e and "Unit_SW_Version" 0x10483, and an SBP-2 LUN object with "Command_Set" 0x104d8, "Device_Type" 6 and management agent offset 0x4000 confirm section 3.
- **UNVERIFIED**: whether macOS logs in to a type-6 unit without a vendor driver. If it does not, the 20 s bus resets of 4.2 should be visible as the device node being rebuilt periodically; if the node stays stable for minutes with no login, the 4.2 deduction is wrong.

### 6.4 Windows

- Device Manager, Details tab: which node carries Code 10 (the SBP-2 child or a function driver above it) and its hardware IDs. Code 10 on the SBP-2 child itself points at login (H1-H3); Code 10 only on the driver above it points at commands (H4). **UNVERIFIED** mapping, to be read together with 6.1.
- Repeat with the scanner free of the camera/calibration error if that can be arranged: a change in result supports H4; no change points back to H1-H3.

---

## 7. Open items

- Datasheet used is SGLS221 (TSB43AA82A-EP), not the plain-part manual.
- 0x17FE bits 5-7 semantics, P3.6, and the INT4 routing are deductions without schematic or continuity evidence.
- The boot code is not in this image; whether it also programs the chip (and reads the "saved id") is unknown.
- The Windows SBP-2 port driver and the Contex driver were not analysed; every statement about Code 10 is a hypothesis.
- psp handlers other than INQUIRY, TEST UNIT READY and REQUEST SENSE were not read in detail.
- The watchdog armed at HEX 5A48C when a command starts was not traced.
