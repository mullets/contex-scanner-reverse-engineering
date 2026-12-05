# 05 - Boot chain, flash map, reset/watchdog and serial console linked to the SUCF01 hardware

Versão em português (principal): [05-boot-flash-reset-serial.md](05-boot-flash-reset-serial.md)

Scope: HP Designjet 815mfp (Contex Cougar/Chameleon family), main board SUCF01, firmware package `6G_1094.fir` (application revision 1094, "Min. boot code revision=0030"). Static analysis only. Nothing here was verified on the real board unless it says MEASURED.

## Resumo (pt-BR)

1. O pacote `.fir` NÃO contém o bloco de boot, mas contém mais do que o aplicativo: em 0xF8000 há um estágio de 16 bits (ETS Monitor 9.1 da Phar Lap) que o bloco de boot chama em modo real; é ele que passa a CPU para modo protegido e entrega o controle ao aplicativo (entrada 0x22920, `main` em 0x42338).
2. A flash IC5 aparece em 0x400000. Blocos de parâmetros em 0x000000 e 0x010000 (flash "top boot"), aplicativo em 0x020000, monitor em 0x0F8000, bloco de boot a partir de 0x1D0000 até o topo (dedução forte). O firmware aceita 20 códigos de flash (AMD, Fujitsu, Atmel, ST), de 2 MB ou 4 MB.
3. A "SafeRam" não está na flash: é uma EEPROM I2C tipo 24C16 (duas cópias, em 0x000 e 0x400). O IC12 (SO-8) é o candidato natural.
4. Nenhum watchdog é habilitado nem atendido pelo aplicativo ou pelo monitor. Se a CPU sair do reset com a alimentação ainda instável, nada a recupera: fica travada e muda até desligar e ligar. Isso combina com o sintoma (hipótese, não prova).
5. O console é a SIO1 do 386EX para TX e RX: TXD1 = pino 112, RXD1 = pino 118, 8N1, divisor 7. Com cristal de 50 MHz a taxa real é cerca de 111 600 baud (bit de 8,96 µs), 3 % abaixo de 115 200.
6. Nada sai pelo console antes de o sistema operacional iniciar a tarefa `err`; um travamento anterior é silencioso.
7. IC48 (TSSOP-20 com quatro capacitores em volta) é compatível com um transceptor RS-232 do tipo 3222. O pino de -5,6 V do J12 é compatível com a saída TX em repouso; J12 é o principal candidato a console RS-232 (dedução; confirmar com osciloscópio).
8. Gerador de reset: não identificado. IC57 (SOT-23-5 ao lado da CPU) é o principal candidato; o RESET do 386EX é ativo em nível ALTO (pino 110).
9. O plano de medição no fim do documento é só de leitura. Nunca ligar RX de adaptador TTL de 3,3 V nem ESP32 ao J12 (nível RS-232 negativo) e lembrar que a CPU provavelmente trabalha em 5 V.

## Conventions

- **HEX** = file-map address used in all notes of this repository. File offset in the flat image = HEX - 0x20000. Linear address seen by the CPU = 0x400000 + HEX. Because the flash is decoded at 0x400000 (section 1.2), **HEX is also the flash offset inside IC5**.
- **FACT** = read directly in the code, a datasheet or a photo (source given). **DEDUCTION** = inference, basis given. **UNVERIFIED** = not established.
- "Manual" = Intel386 EX Embedded Microprocessor User's Manual (Feb. 1995). "Datasheet" = Intel386 EX datasheet 272420, Table 1 (132-pin PQFP). Both are the text copies already used by earlier notes.
- CPU pin numbers assume IC2 is the 132-pin PQFP. The pin count of IC2 has not been counted on the board: UNVERIFIED. The earlier OCR of the pin *figure* is shifted by one from pin 100 on; the numbers below come from Table 1, which has all 132 rows.
- Tools used are in `tools/links/` (section 7). No firmware bytes are reproduced here.

---

## 1. Flash IC5 as the firmware sees it

### 1.1 Identification routine and accepted devices

| Statement | Label |
|---|---|
| Routine at HEX 0x401A8 copies a 0x100-byte helper from HEX 0x406E8 to RAM 0x4B410 and runs it there with interrupts off. The helper writes AAh, 55h, 90h to two unlock addresses, reads the 16-bit word at 0x400000 (manufacturer) and at 0x400002 (device), then writes AAh, 55h, F0h to leave ID mode. | FACT (0x401A8-0x401DD, 0x406E8-0x4073D) |
| ID value = (manufacturer << 16) \| device, stored at RAM 0x4B518. | FACT (0x401E3, 0x4072D-0x4073B) |
| First attempt uses unlock addresses 0x40AAAA / 0x405554. It is kept only if the manufacturer word is 001Fh (Atmel). Otherwise the routine repeats with 0x400AAA / 0x400555 (AMD-style). | FACT (0x401C9-0x40208) |
| Manufacturer switch: 01h "AMD", 04h "FUJITSU", 1Fh "Atmel", 20h "ST". Any other value raises error 99 ("Unknown flash device type") and falls back to 2 MB defaults. | FACT (0x40225-0x4023A, table at 0x40574, 0x4051E) |
| The routine is called from `mml` initialisation (0x3753E, inside 0x37528, called by the `ini` task at 0x42D93) and from 0x40A07. It runs after the console is up, so its result is printed ("Flash: <maker> <device>"). | FACT |

Accepted IDs, obtained by running every ID through the decision code (`tools/links/flash_ids.py`). Size is RAM 0x4B930, parameter block addresses are RAM 0x4B40C (first) and 0x4B408 (second). All FACT.

| ID | Name printed | Flash size | Parameter block 1 | Parameter block 2 |
|---|---|---|---|---|
| 01 2249 | AMD AM29LV160DB | 2 MB | 0x400000 | 0x408000 |
| 01 22C4 | AMD AM29LV160DT | 2 MB | 0x400000 | 0x410000 |
| 01 22D2 | AMD AM29X160DT | 2 MB | 0x400000 | 0x410000 |
| 01 22D8 | AMD AM29X160DB | 2 MB | 0x400000 | 0x408000 |
| 01 22F6 | AMD AM29LV320DT | 4 MB | 0x400000 | 0x410000 |
| 01 22F9 | AMD AM29LV320DB | 4 MB | 0x400000 | 0x410000 |
| 04 2249 | FUJITSU MBM29LV160BE | 2 MB | 0x400000 | 0x408000 |
| 04 22F6 | FUJITSU MBM29LV320TE | 4 MB | 0x400000 | 0x410000 |
| 04 22F9 | FUJITSU MBM29LV320BE | 4 MB | 0x400000 | 0x410000 |
| 1F 00C0 | Atmel AT49x16x4 | 2 MB | 0x410000 | 0x418000 |
| 1F 00C2 | Atmel AT49x16x4T | 2 MB | 0x400000 | 0x410000 |
| 1F 00C8 | Atmel AT49BV322A | 4 MB | 0x400000 | 0x410000 |
| 1F 00C9 | Atmel AT49BV322AT | 4 MB | 0x400000 | 0x410000 |
| 20 2249 | ST M29W160DB | 2 MB | 0x400000 | 0x408000 |
| 20 224B | ST M29x160BB | 2 MB | 0x400000 | 0x408000 |
| 20 225E | ST M29DW323DT | 4 MB | 0x400000 | 0x410000 |
| 20 225F | ST M29DW323DB | 4 MB | 0x400000 | 0x410000 |
| 20 22CA | ST M29W320DT | 4 MB | 0x400000 | 0x410000 |
| 20 22CB | ST M29W320DB | 4 MB | 0x400000 | 0x410000 |
| 20 22CC | ST M29x160BT | 2 MB | 0x400000 | 0x410000 |

Notes:

- 22D2h / 22D8h are the top/bottom-boot codes of the 5 V Am29F160D, with manufacturer 01h. FACT ([Am29F160D datasheet](https://docs.rs-online.com/f0d4/0900766b808c64fd.pdf)). That explains the "AM29X160" names: one entry covers the 5 V part.
- 22C4h / 2249h as top/bottom-boot codes of the Am29LV160D are quoted from memory of the AMD datasheet and agree with the names the firmware prints. UNVERIFIED against the datasheet in this session.
- Which entry IC5 really is (label `SUC.008-1` covers the marking): UNVERIFIED. The console line "Flash: ..." or `FLASH manufacturer: %04Xh, device: %04Xh` (printed by 0x5DCCC when the debug level allows) answers it without touching the chip.

### 1.2 Where the flash sits in the address space

| Statement | Label |
|---|---|
| The application is linked for linear 0x400000 + HEX and reads the flash directly at 0x400000 + offset (ID words at 0x400000/0x400002, parameter blocks at 0x400000, FPGA data at 0x400000 + start). | FACT (0x4070A, 0x4026E, 0x44AC6) |
| The 16-bit stage in the package programs UCSADH (F43Ah) = 0040h and UCSMSKH (F43Eh) = 003Fh, i.e. UCS base 0x400000 with a 4 MB window, and CS4MSKH (F426h) = 000Fh, i.e. RAM chip select extended to 0-0xFFFFF. | FACT (HEX 0xF8040-0xF8054); window decode per Manual ch. 14 |
| Top of flash T = 0x400000 + size (RAM 0x4B934). | FACT (0x404CA-0x404CF) |
| The 386EX enables UCS for the whole 64 MB space at reset and fetches from 3FFFFF0h. | FACT (Manual 14.3) |
| Therefore, at reset, a 2 MB flash is read at its offset 0x1FFFF0: the reset vector is in the last sector, which is the boot-sector end of a top-boot device. | DEDUCTION (flash address lines assumed wired 1:1 to CPU A20-A1; consistent with every address in the code) |

### 1.3 Layout (flash offsets; add 0x400000 for the CPU address)

| Offset | Content | Label |
|---|---|---|
| 0x000000 | Parameter block 1 ("PMB"). Read by 0x40748 ("Reading PMB block %Xh"), structure length 0x638 bytes, CRC-32 (polynomial EDB88320h, routine 0x40108) over at most 0x2000 bytes. | FACT |
| 0x010000 (top-boot 16 Mbit and all 32 Mbit entries), 0x008000 (bottom-boot 16 Mbit), 0x018000 (Atmel 00C0) | Parameter block 2 (second copy). Before the ID is known, 0x400000 / 0x402000 are used as provisional addresses (0x409E6-0x409F6). | FACT |
| 0x020000 | Application header (entry pointer at 0x20020 = linear 0x422920; segment descriptors at 0x20070-0x2009F: a TSS and data segment based at 0x420000 and flat 4 GB code and data). | FACT (bytes decoded as descriptors) |
| 0x022920 | Application entry stub (ETS/Phar Lap start-up, tag "INT3"). | FACT |
| 0x0D5420-0x0F6A3E | "ROMINIT" record list: 6071 records that the entry code unpacks into RAM 0x8000-0x6265B. | FACT (loader 0x230FC; `raminit.py info`) |
| 0x0F8000-0x0FD00F | 16-bit stage: relocation stub + "ETS Monitor 9.1" (Phar Lap) with its configuration table. | FACT (strings and code at 0xF8000, 0xF9220) |
| 0x0FD010-0x1CFF27 | Not in the package (hex2bin fills it with FFh). | FACT |
| B - 0xD4 (= 0x1CFF2C) | Start of the light-profile area ("mmlGetPfbStartAdr"); the package stores 0x100000 here; default 0x180000 if erased. | FACT (0x37543-0x37553; value in package) |
| B - 0x90 | FPGA code start ("mmlGetFpgaStartAdr"); default 0xB0000 if erased. Not written by the `.fir`. The FPGA loader reads from 0x400000 + this value. | FACT (0x37563-0x37577, 0x44AB1-0x44AC6) |
| B - 0xD0 / -0xC0 / -0xB0 | "Firmware" stamp (time, date, revision). Not in the `.fir`. | FACT (0x374A8-0x374C6) |
| B - 0x80 / -0x70 / -0x60 | "FPGA code" stamp. Not in the `.fir`. | FACT (0x37501-0x37517) |
| B - 0x50 / -0x40 / -0x30 | "Executable" stamp. In the package these three fields are the last bytes of the image, at 0x1CFFB0 / 0x1CFFC0 / 0x1CFFD0. | FACT (0x374E6-0x374FC) |
| **B = boot start** | Read at run time: if the dword at T - 0x74 is not FFFFFFFFh, B = 0x400000 + that value, else B = 0x400000 + dword at T - 0x70 (RAM 0x4B938). | FACT (0x404D4-0x4051C) |
| **B = 0x1D0000** | Because the package puts its "Executable" stamp exactly at 0x1D0000 - 0x50/-0x40/-0x30. So the boot area is 0x1D0000-0x1FFFFF on a 2 MB device (192 KB: three 64 KB sectors plus the 32/8/8/16 KB sectors). | DEDUCTION (strong; the real value is in the boot block, which is not in the package) |
| T - 0x74 | "BOOT_FIRM_STAMP_TOP" (printed at 0x404DC). | FACT |
| T - 0x70 | Boot start offset ("mmlGetFlashBootStartAdr"). | FACT (0x37587-0x37591) |
| T - 0x64 | Upper limit used by the protection check (0 means 0x200000). | FACT (0x5DD49-0x5DD50) |
| T - 0x60 | One configuration byte copied to RAM 0x49060. | FACT (0x37498) |
| T - 0x50 / -0x40 / -0x30 | "Boot code" stamp: time, date, 4-character revision. | FACT (0x374CB-0x374DC) |

Sector sizes for a 16 Mbit top-boot part of this family: SA0-SA30 are 64 KB, then 32 KB at 1F0000h, 8 KB at 1F8000h, 8 KB at 1FA000h and 16 KB at 1FC000h; bottom-boot parts have 16/8/8/32 KB at the bottom. FACT ([Am29F160D datasheet](https://docs.rs-online.com/f0d4/0900766b808c64fd.pdf); the 3 V pin-compatible family uses the same map, see for example the [A29L160 datasheet](https://www.farnell.com/datasheets/59674.pdf)). The firmware's choice of 0x000000 + 0x010000 for top-boot parts and 0x000000 + 0x008000 for bottom-boot parts matches these maps (DEDUCTION: on a bottom-boot part block 1 spans the 16+8+8 KB sectors and block 2 the 32 KB sector).

Protection check (FACT, 0x5DCCC-0x5DD87): in steps of 0x2000 the code asks the flash for the protection status of every address below the boot start and raises error 90 ("Sector in writeable area of FLASH locked") if one is protected; then it checks from the boot start up to the limit and prints "WARNING: FLASH boot sector is unprotected" if one is not. So the design expects the boot sectors to be hardware-protected.

### 1.4 SafeRam is not in the flash

| Statement | Label |
|---|---|
| SafeRam is read and written through an I2C object at RAM 0x4B94C. Device address byte = A0h \| ((offset >> 7) & 0Eh): the three block-select bits of a 24C16-type EEPROM. | FACT (0x5DC3C-0x5DCB5 read, 0x5DBEC write) |
| Two copies of 0x15C bytes: "lower" at EEPROM offset 0x000, "upper" at 0x400, each with CRC-32 and a timestamp; the most recent valid one is used. | FACT (`ini` task 0x429B8-0x42D10; strings "ini (lower)/(upper) SafeRam ...") |
| I2C wiring given to the constructor at 0x422E8: data line read on P1PIN (F860h) bit 4, driven through P1LTC (F862h) bit 4; clock = bit 11 of the 16-bit register at I/O 0x2E0. | FACT |
| P1.4 is CPU pin 106 (P1.4/RI0#). | FACT (Datasheet Table 1) |
| Offsets up to 0x55B need at least a 16 Kbit device. IC12 (SO-8, unmarked, near IC5) is the natural candidate for this EEPROM. | DEDUCTION (package type and position only) |

### 1.5 What "boot mode" changes

| Statement | Label |
|---|---|
| Manual 3.2 / 3.11.4: SW7 = ON on the SCSI-ID switch of the smart-card-reader board forces Boot Mode at power-on; all three panel LEDs blinking = Boot Mode. | FACT (service manual, lines 1477-1481, 5625 of `man.txt`) |
| Console commands `boot mode` and `firmware` call the reboot routine 0x42478 with mode 3; `cold boot` uses 1, `reboot` uses 2. | FACT (console.md; jump table at 0x4262C) |
| The routine writes a 3-bit code into the low bits of P2LTC (F86Ah): bit 2 cleared = COLD, bit 1 cleared = WARM, bit 0 cleared = DOWNLOAD ("REQUESTING DOWNLOAD"). Then it pulses I/O 0x8015 bit 0 and 0x2C0 bits 4/11, copies 0x100 bytes of code to RAM 0x1000 and jumps there. | FACT (0x424F6-0x42626) |
| The RAM copy (HEX 0x42408) clears port 92h, reprograms CS4 = memory 0-0x7FFFF and UCS = memory with only A19 compared, sets P1LTC = FFh and writes 3 to port 92h. | FACT |
| Port 92h bit 0 resets the CPU core without resetting the peripherals; bit 1 = 1 leaves A20 ungated. | FACT (Manual 5.x, Figure 5-13) |
| P2CFG = 7Fh, so P2.0-P2.4 are chip-select pins and their latch bits drive nothing: bits 2:0 of P2LTC are a scratch register that survives the core-only reset. A real RESET sets P2LTC to FFh. | FACT (0x448AF-0x448C0; Manual: P2LTC reset state FFh) |
| After restart the `ini` task reads the inverted code: 0 = hardware reset, bit 2 = cold reboot, bits 1:0 = warm or download (0x42DC0-0x42E36). | FACT |
| The boot block reads the same code and stays in download mode when bit 0 is cleared; SW7 is the hardware way to get the same result. | DEDUCTION (the boot block is not available) |
| In boot mode the application, the monitor and everything in sections 2-3 below do not run; only the boot block does. | DEDUCTION |

### 1.6 What the application expects from the boot block and is NOT in the package

1. The reset vector and all real-mode start-up code at the top of the flash. FACT that none of it is in the package (highest package byte is 0x1CFFD4).
2. The tables at T - 0x74 ... T - 0x30 (boot start, stamps). FACT that the application reads them (1.3). If they read as FFh the code falls back to defaults or prints empty stamps.
3. A working RAM chip select before the package code runs: the first instructions at 0xF8000 copy 32 KB to RAM at 0x38000 with no test. FACT.
4. Flash visible at linear 0xF8000 in real mode (UCS still decoding the top half of the first megabyte): the stub at 0xF8000 is linked for segment F800h and uses it as its copy source. FACT for the code; "the boot block jumps to F800:0000" is a DEDUCTION.
5. PINCFG bit 2 (TXD1 on the package pin). The application only ORs 20h into PINCFG (0x4539E) and the monitor's own port set-up is skipped (2.2). So TXD1 must have been enabled earlier. DEDUCTION: by the boot block.
6. Low wait-state and bus-size values of UCS and CS4 (the stub changes only the high address and mask words). FACT.
7. The decision between normal start and download (SW7, P2LTC code, and probably a CRC: the string "BOOT_BAD_CRC" exists in the application's tables). DEDUCTION.
8. Whatever is done about the watchdog timer (section 2.4). UNVERIFIED.

---

## 2. From reset to the first console print

### 2.1 Sequence

| # | Stage | What happens | Label |
|---|---|---|---|
| 0 | RESET pin (active high, pin 110) | Must stay high at least 16 CLK2 cycles; "there is no special noise filter on RESET, so the signal delivered to it must be a clean signal". | FACT (Manual 6.4.1) |
| 1 | Boot block (not in package) | Real mode at 3FFFFF0h, UCS selects the whole space. Content unknown. | FACT / UNVERIFIED |
| 2 | Stub at HEX 0xF8000 (16-bit) | Interrupts off; copy 0x8000 bytes from F800:0 to 3800:0; continue at 3800:0040; program UCS to 0x400000 (4 MB) and CS4 to 1 MB; copy the 0x8000 bytes back to F800:0, which is now RAM; jump to F901:0210. | FACT (0xF8000-0xF806E, 0xF81F8) |
| 3 | ETS Monitor 9.1 (HEX 0xF9220, runs from RAM) | Data segment 0100h (RAM 0x1000), stack 0x32F0; clears its stack area; initialises the two interrupt controllers through the PC-compatible ports 20h/21h/A0h/A1h (0xFB394). | FACT |
| 3a | Generic 386EX board set-up inside the monitor (0xFB29A-0xFB392) | Would write port 92h, enable expanded I/O (ports 22h/23h), **WDTSTATUS = 01h**, refresh unit, PWRCON, CLKPRS, all port registers, PINCFG = 24h, SIOCFG = 80h, UCS and CS4. It runs only when the configuration word at monitor offset 0x678 is 1; in this image the word is 2, so the block is **skipped**. | FACT (0xFB222-0xFB237; word at HEX 0xF9688) |
| 3b | Mode switch | `lgdt`, `lidt`, set CR0 bit 0, far jump to selector 8 (0xFB94D-0xFB967). The reverse path to real mode is at 0xFB98E. | FACT |
| 3c | Monitor serial configuration | Table holds port F8F8h (SIO1) and 115200 (HEX 0xF96B8, 0xF96F4). Whether the monitor prints a banner on its own: UNVERIFIED. | FACT / UNVERIFIED |
| 4 | Application entry HEX 0x22920 | Expects 32-bit flat segments and a valid FS. Calls the ROMINIT unpacker 0x230FC (copies 0x8000-0x6265B into RAM, no read-back). On a bad record it prints through the kernel and stops (4a). | FACT |
| 5 | Kernel init 0x23C58, C start-up 0xBE100, static constructors (e.g. the I2C object at 0x422E8) | | FACT (call chain 0x2298C, 0x22994) |
| 6 | `main` HEX 0x42338 | Port set-up 0x44898; chip selects CS0-CS3, CS6, CS5 off (0x448E8); UART set-up 0x45488(115200, F8F8h); queue "Starting exe..."; write logic registers 0x240-0x2E0 (0x449B8); interrupt controller, CLKPRS, timer 0; interrupts on; OS init 0x2AB98; create task `ini` (0x42958); start scheduler 0x29ED8. | FACT |
| 7 | Task `ini` | Queues "OS started"; 0x20A48 installs the SIO1 receive interrupt (vector 0Bh, handler 0x204F8) and creates the `err` tasks; "ini Reading SafeRam." follows. | FACT |
| 8 | **First characters on the wire** | The print routine 0x20F38 only formats into a 64 KB ring at RAM 0x23318. Bytes are sent by the `err` task loop (0x21ADA...) or by the flush routine 0x20E98. So "Starting exe..." leaves the pin only after step 7. | FACT |

4a. Silent or near-silent stops in the traced path (all FACT for the code):

- 0x2804C: after a ROMINIT error ("Can't unpack ROMINIT data ...") interrupts are disabled, a kernel print is attempted, then `int3` in an endless loop.
- 0x423F7: if the `ini` task cannot be created, a message is queued and the code loops forever. The message is never sent because no task drains the ring yet.
- Every polled transmit loop waits for LSR bit 5 with no time-out (for example 0x20EDB-0x20EEB).
- No instruction in the package reads back or tests the CPU RAM before using it. The monitor contains a memory-sizing routine (pattern 55AAA55Ah, 0xFB3D2); whether it is called is UNVERIFIED.

### 2.2 Chip selects as programmed by the package

| Who | Channel | Result | Label |
|---|---|---|---|
| Stub 0xF8040 | UCS | base 0x400000, 4 MB window (high words only) | FACT |
| Stub 0xF8040 | CS4 | mask extended to 1 MB (RAM 0-0xFFFFF) | FACT |
| `main` 0x448E8 | CS0, CS1, CS2, CS3, CS6 | I/O ranges 0x1000-0x17FF, 0x200-0x2FF, 0x600, 0x300-0x33F, 0x8000-0xBFFF; CS5 disabled | FACT (values), DEDUCTION (decode; see portas.md) |
| Reboot helper 0x42408 | CS4, UCS | back to the power-on style map before the core reset | FACT |

All of these values have bit 7 (RDY) of the low address word clear. With RDY clear, "Bus READY is ignored" and the cycle ends after the programmed wait states (FACT, Manual Figure 14-x, CSnADL). So an unconfigured Altera device cannot hang a bus cycle inside these ranges. An access outside every range would depend on the external READY# (pin 32): DEDUCTION, not seen in the traced path.

### 2.3 Altera devices

| Statement | Label |
|---|---|
| IC47 (FLEX 6000, photo `04_TP13-19_D3-5_IC47_J5.png` reads EPF6010ATC100-3) and IC69 (APEX 20K200E) are RAM-based and are loaded by the firmware at every start ("Loading FPGA 6k...", "Loading FPGA 20k...", "Loading FPGA CB..."). | FACT (0x44A28, strings at RAM 0x11A24, 0x11A6C, 0x11AB4) |
| For the 6k device the firmware pulses bit 15 of register 0x2C0 low then high, sends the data from the flash, then checks P3.5 (pin 85) and P1.2 (pin 104) for "status" and "done". On a wrong level it prints a warning and repeats, up to 3 attempts; then errors 50-77 / 50-78 (6k) or 50-79 / 50-80 (20k). | FACT (0x44A72-0x44B3A; error texts) |
| So a FLEX/APEX left in a bad state by the power ramp is re-configured by the firmware and, if that fails, reported on the console and LEDs. It is not a silent failure. | DEDUCTION from the above |
| Registers 0x240-0x2E0 (chip select CS1) are written by `main` before any FPGA is loaded, and one of them (0x2C0 bit 15) is the configuration line of the 6k device; 0x2E0 bit 11 is the I2C clock of SafeRam. They must therefore live in a device that works without being loaded: a non-volatile CPLD. IC4 (`SUC.001-1`) or IC36 (`SUC.006-1`) are the candidates. | DEDUCTION |
| The firmware never tests that device before using it. If it failed to initialise at power-up, the expected symptom is the FPGA "status" error or a SafeRam read failure on the console, not a dark console. | DEDUCTION |
| Part family of IC4 / IC36 and their power-up requirements. | UNVERIFIED (markings hidden by labels) |

### 2.4 Watchdog

| Statement | Label |
|---|---|
| No code in the 32-bit application loads any watchdog register address F4C0h-F4CAh into DX (`io_scan.py IMAGE 20000 F4C0-F4CF` gives no hit; the few raw byte matches are inside other instructions). | FACT (limit: an address computed at run time would escape a static scan) |
| The only watchdog write in the whole package is WDTSTATUS = 01h (CLKDIS, stops the WDT clock) at HEX 0xFB2AD, inside the monitor block that is skipped in this image (2.1 step 3a). | FACT |
| After reset the WDT is a free-running general-purpose timer that times out after 64K clock cycles and pulses WDTOUT; watchdog mode needs a lock-out sequence written to F4C8h, which the package never does. | FACT (Manual 10.2.2) |
| WDTOUT (pin 114) is driven high for sixteen CLK2 cycles at each time-out. | FACT (Datasheet 3.5) |
| Hence: unless the boot block does it, the internal watchdog is neither enabled as a watchdog nor serviced. Nothing in the package restarts a CPU that has stopped. | DEDUCTION |
| Whether WDTOUT is wired anywhere, and whether an external supervisor with its own watchdog input exists. | UNVERIFIED |

### 2.5 Could a brown-out or a slow supply ramp leave the board in a state the firmware does not recover from?

All DEDUCTION unless marked. Inputs: the facts above; the measured rails (+5 = 5.0 V, +3 = 3.2 V, APEX_SUP 1.79 V; componentes.md); the earlier deduction that the 25 MHz 386EX runs from +5 while flash, RAM and logic run from +3.3 V.

1. **CPU released before memory is valid.** The CPU and the memories are on different rails. A reset generator that watches only one rail can release RESET while the other rail is still rising. The CPU then fetches garbage from 3FFFFF0h, leaves the boot block's path and stops (shutdown or a wild loop). With no watchdog (2.4) the only recovery is a new RESET pulse, i.e. cycling power. The console stays silent because nothing is sent before step 8.
2. **Reset pulse missing or dirty.** The Manual asks for a clean RESET of at least 16 CLK2 cycles and states that the pin has no noise filter. A slow or non-monotonic +5 ramp around the supervisor threshold, or a supply that sags when the load switches in, can give a short or chattering RESET. A second sag after RESET has fallen is not seen at all if the supervisor threshold is lower than the voltage the CPU or flash needs.
3. **Flash command state.** Am29-type parts need a set-up time after VCC is valid (50 µs in the datasheets cited in 1.3) and return to read mode through their RESET# pin. If IC5's RESET# is not driven by the same reset signal, a glitch could leave it out of read mode; then the reset vector reads status data. UNVERIFIED wiring.
4. **Clock.** X1 (50 MHz) must be running while RESET is high. The oscillator start-up time versus the reset delay is UNVERIFIED.
5. **What the firmware does recover:** FLEX/APEX configuration (3 attempts), SafeRam (second copy), parameter blocks (second copy). **What it does not:** the CPU itself, the CPLD holding registers 0x240-0x2E0, RAM contents.
6. Fit with the symptom: "dark until the connector is re-plugged several times, fine with an ATX supply" is what item 1 or 2 predicts, since each re-plug is a new ramp and a new reset attempt. The earlier measurement that the board starts with +5 as low as 4.65 V on the ATX supply argues against a plain "threshold too high" cause and for a ramp/sequence cause. This is a hypothesis; the capture in section 5 (RESET, +5, +3 on one screen, failed start versus good start) is what would confirm or kill it.

---

## 3. Serial console

### 3.1 Which UART

| Statement | Label |
|---|---|
| Console transmit = SIO1. 277 code sites write the data register F8F8h; all the print paths (ring drain 0x20E98, `err` task 0x21ADA, error dumps) use F8F8h / F8FDh. | FACT (byte scan confirmed by disassembly of the drain and task loops) |
| Console receive = SIO1. The only read of F8F8h as receive data is the interrupt handler 0x204F8, installed on vector 0Bh (master IR3) with mask bit 3 cleared (0x20B51-0x20B8E). | FACT |
| SIO0 (F4F8h) is a different link: receive handler 0x200B8 on vector 0Ch (IR4) fills a 256-byte ring; transmit frames start with 55h; rates 38400 or 19200. It is the lamp/motor board link. | FACT (0x20128, 0x3DE5C...) / DEDUCTION for the peer (portas.md) |
| The monitor's configuration also names F8F8h and 115200. | FACT (HEX 0xF96B8, 0xF96F4) |
| The older note that SIO0 is the more used port had the two addresses swapped; F8F8h is SIO1 (PC address 2F8h) and F4F8h is SIO0 (3F8h). | FACT (Manual, DLL0/DLL1 addresses F4F8h/F8F8h) |

### 3.2 Set-up, pin multiplexing, baud rate

| Item | Value | Label |
|---|---|---|
| Routine | 0x45488(baud, port); called with (115200, F8F8h) from `main` 0x42351 and again from 0x20B38 | FACT |
| Accepted rates | 300, 600, 1200, 2400, 4800, 9600, 14400, 19200, 38400, 57600, 115200; anything else becomes 115200 | FACT (0x45497-0x4551F) |
| Divisor | ((48600 / (baud / 32)) + 1) / 2 with integer division: **7** for 115200, 20 for 38400 | FACT (0x45526-0x4553D) |
| Line format | LCR = 03h: 8 data bits, no parity, 1 stop | FACT (0x45592) |
| Interrupts | IER = 01h (receive only); transmit is polled on LSR bit 5 | FACT (0x4559D) |
| SIOCFG (F836h) | 07h: baud clock of SIO0, SIO1 and SSIO = internal SERCLK; modem inputs taken from the pins (bits 7, 6 = 0) | FACT (0x45587; Manual Figure 11-11) |
| SERCLK | CLK2 / 4 | FACT (Manual 11.x: "CLK2, divided by four") |
| Real rate | With X1 = 50.0000 MHz on CLK2: 12.5 MHz / (16 x 7) = **111 607 baud, bit time 8.96 µs**, 3.1 % below 115200 (8.68 µs). The constant 48600 corresponds to a 12.4416 MHz clock; the rounding of 6.75 up to 7 causes the offset either way. | FACT (arithmetic) + DEDUCTION (X1 feeds CLK2; supported by the 25 000 000 constant in the CLKPRS code 0x451D8) |
| TXD1 pin | Pin 112 (DACK1#/TXD1). Needs PINCFG (F826h) bit 2 = 1. The application never sets it (it only ORs 20h at 0x4539E). | FACT (Datasheet Table 1; Manual Figure 11-7) |
| RXD1 pin | Pin 118 (DRQ1/RXD1), an input shared with DRQ1; no multiplexer bit. | FACT |
| SIO0 pins | P2CFG = 7Fh puts TXD0 on pin 131 and RXD0 on pin 129. | FACT (0x448C0; Manual Figure 11-9) |
| Idle level at the CPU | High (logic 1) on pin 112 both as TXD1 idle and as inactive DACK1#. About +5 V if the CPU runs on +5. | DEDUCTION |
| Receive specials | Byte BDh received triggers a register dump starting "Current CS:EIP:"; other bytes go to the command line handler. | FACT (0x20517-0x20561) |

### 3.3 Level shifter and connector candidates

| Statement | Label |
|---|---|
| IC48 is a 20-lead fine-pitch package with a faint, unreadable three-line marking, and has four ceramic chip capacitors placed around it, two per side (photos `z_ic48.jpg`, `04_TP13-19_D3-5_IC47_J5.png`). | FACT (photo) |
| A 3 V RS-232 transceiver of the "3222" type exists in 20-pin TSSOP and needs four 0.1 µF charge-pump capacitors (pins C1+, C1-, C2+, C2-, V+, V-). Its driver output swings about ±5.4 V into 3 kΩ and its receiver input has about 5 kΩ to ground. | FACT ([TI MAX3222E datasheet](https://www.ti.com/lit/gpn/MAX3222E); ST sells the same function as [ST3222E](https://www.st.com/en/interfaces-and-transceivers/st3222ec.html)) |
| IC48 is therefore a plausible RS-232 transceiver, and the empty identical footprint IC72 beside it a second, unpopulated one. | DEDUCTION (package + four capacitors; marking not read) |
| J12 is a 3-pin header about 3 cm from IC48, beside pad GND3 and above J5 (photo `05_J12_J5_SW1.png`). It measured 0 V / 0 V / -5.6 V with power on. | FACT (photo) / MEASURED (owner) |
| An idle RS-232 transmit line is negative; -5.6 V with no load is what a 3.3 V charge-pump driver gives. The two 0 V pins would then be ground and the receiver input (pulled to ground by its 5 kΩ). | DEDUCTION |
| So J12 = RS-232 console (TX, RX, GND) fed by IC48 from TXD1/RXD1 is the leading hypothesis. This revises the earlier note that J12 is "probably not the console". | DEDUCTION |
| Alternatives not excluded: IC48 serves J5 (26-pin) or the SIO0 link; the -5.6 V is a bias rail for something else; J12 is the smart-card-reader port mentioned in componentes.md. | UNVERIFIED |
| No trace from pins 112/118 to IC48 or J12 has been followed. | UNVERIFIED |

---

## 4. Reset generator candidates

Requirement (FACT): the 386EX RESET input is active **high** (pin 110). A common active-low supervisor would need an inverter or would go through a CPLD.

| Ref | What the photo shows | Candidate roles | How to tell (power off unless stated) |
|---|---|---|---|
| IC57 | Small 5-lead package (three leads on one side, two on the other), no readable marking, beside the CPU and connectors J11/J17, with a chip capacitor and a resistor next to it (`z_ic57.jpg`). Earlier note counted 6 leads; the photo is not sharp enough to be sure. | (a) Reset supervisor in SOT-23-5 (types with manual-reset and/or watchdog input, some with both polarities). (b) Single logic gate (for example the inverter that makes RESET active high). (c) Small regulator. | 1. Continuity from CPU pin 110 to each IC57 lead. A direct hit makes it the reset driver. 2. Find its ground lead with the ohmmeter against GND3: single gates have ground on pin 3; supervisors and small regulators usually on pin 2. 3. Power on, scope: a supervisor output changes state once, 100-600 ms after the rail crosses its threshold. 4. Macro photo with side light for the 3-4 character top code. |
| IC12 | SO-8, unmarked, beside a 100 µF capacitor (`z_ic12.jpg`), near IC5. | (a) I2C EEPROM holding SafeRam (section 1.4): pin 4 ground, pin 8 supply, pin 5 data, pin 6 clock, pins 1-3 strapped. (b) 8-pin supervisor of the 705/706/708 class (supply on pin 2, ground on pin 3; the 708 type has an active-high output). (c) Other. | 1. Which pins are ground and supply: 4/8 points to the EEPROM (or a 7705-type supervisor), 3/2 to a 70x supervisor. 2. Continuity pin 5 to CPU pin 106 (P1.4) proves the EEPROM. 3. Power on, scope pin 5/6: short bursts during "ini Reading SafeRam." = I2C. A line that changes once at power-up = reset. |
| IC73 | Small 5-lead package beside the 330 µF and 22 µF capacitors, between D3-D5 and TP13-TP19 (`z_ic73.jpg`, `04_...png`). | (a) Small LDO, e.g. the APEX_PLL 1.8 V source (componentes.md leaves that rail's origin open). (b) Supervisor for one rail. | 1. DC on its leads with power on: a steady 1.8 V on one lead and 3.3 V on another = regulator. 2. Continuity to the APEX_PLL test loop. 3. Continuity to CPU pin 110 (expected: none). |
| CPLD (IC4 / IC36) | - | May combine a supervisor output, port-92 style soft resets and board resets, and may drive pin 110 itself. | Follow pin 110 with the ohmmeter; if it ends on an Altera pin, the supervisor is one step further back. |

Reference for the 3-lead/5-lead supervisor class: push-pull active-low (809) and active-high (810) versions exist, with thresholds from 2.32 V to 4.63 V, a 140 ms minimum / 240 ms typical time-out, and an output valid down to 1 V. FACT ([MAX803/809/810 datasheet](https://cdn.sparkfun.com/assets/e/e/e/f/e/MAX809_Datasheet.pdf)). Pin positions quoted above for 5-lead supervisors, single gates, 70x supervisors and 24Cxx EEPROMs are from memory of the usual pin-outs: UNVERIFIED, check the datasheet of whatever part the marking reveals.

Software evidence about reset sources (FACT): the firmware distinguishes a hardware reset from its own core resets only through P2LTC (section 1.5); it has no register that reports "watchdog reset" or "brown-out".

---

## 5. Read-only probing plan

Rules for every step: measuring only. No console command that writes (`boot mode`, `erase ...`, `delete saferam now`, `store ...`, `set sn`, `out reg`, `born on`). No jumper, no pull-up/pull-down added, no connection that drives a pin. Use a x10 probe; ground on pad GND3 or GND2. CPU pin numbers assume the 132-pin PQFP; confirm pin 1 (dot) and count before trusting a number.

### 5.1 Warnings

- **Never connect the RX input of a 3.3 V USB-TTL adapter, an ESP32 or any logic-level input to J12.** One pin sits at -5.6 V and, if it is an RS-232 output, swings to about +5.5 V. Only an oscilloscope, or the receive pin of a real RS-232 port, may look at it.
- Do not connect any adapter's TX to the board at this stage. Listening is enough.
- CPU pins 112/118/110 are probably 5 V logic. A 3.3 V-only logic analyser or ESP32 input is not safe there either; use the scope, or a 5 V tolerant analyser.
- The CPU leads are 0.635 mm pitch. A slipped probe can short RESET (110) to P1.7 (111) or TXD1 (112) to EOP# (113). Prefer a via, a resistor pad or a transceiver pin on the same net once found by continuity (power off).
- Flash IC5: look only. No programmer clip while the board is powered, no write, no erase, no unprotect.

### 5.2 Steps

| # | Point | Instrument | Expected on a good start | What a failed start would show |
|---|---|---|---|---|
| 1 | J12, the pin at -5.6 V (reference: J12 pin that is 0 Ω to GND3) | Scope, DC coupling, 5 V/div, 20 µs/div, single trigger on rising edge at 0 V, armed before power-on | If it is the console TX: rest at about -5.5 V, then bursts swinging to about +5.5 V. Shortest pulse = one bit = **8.96 µs** (8.68 µs if the clock deduction is wrong). Start bit is the positive level, data LSB first, inverted logic. First text expected: "Starting exe...", "OS started", "ini Reading SafeRam." | Flat -5.6 V for the whole attempt = the firmware never reached the `err` task (stopped at or before step 7 of 2.1), or J12 is not the console. |
| 2 | J12, power off | Ohmmeter from each pin to GND3 | Ground pin: about 0 Ω. Receiver input: 3-7 kΩ. Driver output: high or undefined. | - |
| 3 | IC48, power off | Ohmmeter | One pair of adjacent J12 pins continuous with two IC48 leads on the same side (driver output and receiver input are neighbours on the 3222 pin-out: 8/9 or 16/17). Two IC48 leads continuous with CPU pins 112 and 118. | No continuity: IC48 serves another connector; repeat towards J5. |
| 4 | CPU pin 112 (TXD1), or the IC48 logic input found in step 3 | Scope, 2 V/div, 20 µs/div, trigger falling edge | Rest high (about 5 V, or 3.3 V if level-shifted); frames with low start bit, 8 data bits, high stop bit; bit 8.96 µs; a full character is about 90 µs. | Stays high: no output. Stays low or mid-level: pin not configured as TXD1 or CPU not running. |
| 5 | CPU pin 110 (RESET) with +5 (red loop "+5") and +3 (loop "+3") | Scope, 3 or 4 channels, 1 V/div, 50 ms/div, single shot on the +5 rising edge; repeat at 1 ms/div around the RESET falling edge | RESET rises with the rail, stays high until both rails are inside tolerance, then falls once, cleanly. Typical supervisors hold it 140-560 ms. Minimum the CPU needs: 16 CLK2 cycles = 0.32 µs. | (a) RESET falls while +3 is still below about 3.0 V or +5 below about 4.5 V. (b) RESET never high. (c) Several edges (chatter). (d) RESET stuck high. Any of these localises the fault to the supply ramp or the reset generator. Save both a failed and a good capture, original supply and ATX. |
| 6 | CPU pin 1 (UCS#), or IC5 chip-enable (TSOP-48 pin 26, from memory; confirm by continuity to CPU pin 1) | Scope, 2 V/div, 1 µs/div, trigger on RESET falling | Low-going pulses start within microseconds after RESET falls (first fetches from the boot block) and continue. | No pulses: CPU not running (clock, supply or RESET). Pulses that stop after a short time: CPU started and then halted, which is the "garbage fetch" picture of 2.5 item 1. |
| 7 | CPU pin 115 (CLK2) or the X1 output pin | Scope of 200 MHz or more, short ground spring | 50 MHz, present before RESET falls. | Absent or late: oscillator start-up problem. |
| 8 | CPU pin 114 (WDTOUT) | Scope, 2 V/div, 1 ms/div; then 100 ns/div | Either steady low (watchdog clock stopped by the boot block) or 0.32 µs high pulses every 2.6 ms (free-running default: 65536 cycles of 25 MHz). Both are compatible with a working unit. | Useful with step 5: if RESET pulses in step with WDTOUT, the watchdog output is wired into the reset path. |
| 9 | CPU pin 85 (P3.5) and pin 104 (P1.2) | Scope, 2 V/div, 100 ms/div | Both go high after each "Loading FPGA 6k..." phase. | Low after three attempts = error 50-77 / 50-78; then look at the CPLD and the 3.3 V rail, not at the CPU. |
| 10 | IC12 pins 5 and 6 (if step 4.IC12 shows the EEPROM pin-out) | Scope, 2 V/div, 100 µs/div | Bursts of I2C activity right after "OS started" (the SafeRam read: address byte A0h, later A8h for the upper copy). | No activity although the console printed "ini Reading SafeRam.": I2C clock register (CPLD) or EEPROM problem. |
| 11 | IC5 reset input (TSOP-48 pin 12, from memory) | Scope with RESET (pin 110) | Low while RESET is high, high afterwards, same edges. | Tied permanently high or released at a different time: see 2.5 item 3. |
| 12 | Panel LEDs and D3-D5 | Eyes | Normal start pattern. | All three panel LEDs blinking = Boot Mode (the boot block is alive and chose download: SW7 or CRC). Dark panel alone says nothing: the panel is driven late. |

Reading the result of steps 1/4 together with 5/6:

| Console | RESET (step 5) | UCS# (step 6) | Meaning |
|---|---|---|---|
| Text appears | normal | running | CPU and boot chain are fine; follow the last console line. |
| Silent | abnormal | none or brief | Supply ramp / reset generator: the hardware cause the symptom suggests. |
| Silent | normal | running continuously | Stopped inside the boot block, the monitor or before the `err` task; or in Boot Mode. Check LEDs (step 12). |
| Silent | normal | none | CPU not running with a good reset: clock (step 7) or CPU supply. |

Serial settings for listening once the port is confirmed: 115200 8N1 on a real RS-232 port. If the text is garbled, set the adapter to 111600 baud; the board is 3.1 % slow by design (section 3.2).

---

## 6. Open points (UNVERIFIED)

1. Everything inside the boot block: reset vector, RAM/chip-select set-up, SW7 reading, CRC check, watchdog handling, PINCFG. Only a read of IC5 above 0x1D0000 would show it; that is outside this read-only plan.
2. B = 0x1D0000 (deduced from the stamp position) and the wiring of the flash address lines.
3. Identity of IC5, IC12, IC48, IC57, IC73 and of the CPLDs IC4 / IC36.
4. Net list: pins 112/118 to IC48 to J12; pin 110 to its driver; pin 114; IC5 reset input.
5. IC2 package (132-pin assumed) and supply voltage (5 V deduced).
6. Whether the ETS monitor prints anything by itself, and whether its memory test runs.
7. Whether X1 really feeds CLK2 (sets the exact baud rate).
8. The brown-out hypothesis of 2.5: plausible, not demonstrated. One good and one failed power-up capture (step 5) decide it.
9. The meaning of the dword 0x60000 stored at B - 0xD8 and the real FPGA start address written by the downloader.

## 7. Tools (in `tools/links/`, all read-only, paths as arguments)

| Script | Use | Example |
|---|---|---|
| `dis32.py` | Disassemble a range, 32-bit or 16-bit | `dis32.py 6G_1094.bin 20000 F8000 70 16` |
| `dis_annot.py` | Same, with initialised-RAM strings and 386EX register names as comments | `dis_annot.py 6G_1094.bin 20000 D5420 42958 6C0` |
| `raminit.py` | Rebuild the RAM image from the ROMINIT records; print strings or bytes at RAM addresses | `raminit.py 6G_1094.bin 20000 D5420 s 10430` |
| `xref_imm.py` | References to a constant, or to a RAM string found by text | `xref_imm.py 6G_1094.bin 20000 --str D5420 "Reading SafeRam"` |
| `io_scan.py` | Where a port number is loaded into DX, with the kind of access | `io_scan.py 6G_1094.bin 20000 F4C0-F4CF` |
| `flash_ids.py` | Table of accepted flash IDs and geometry (about 80 s) | `flash_ids.py 6G_1094.bin 20000 D5420` |

`6G_1094.bin` is the flat image produced from the `.fir` by `tools/firmware/hex2bin.py`; it is not stored in the repository.

## 8. Sources

- Firmware package `6G_1094.fir` (addresses as HEX above) and service manual text (`man.txt`), both supplied by the owner; not redistributed.
- Intel386 EX Embedded Microprocessor User's Manual (1995): chapters 5 (port 92h), 6 (reset, clocks), 10 (watchdog), 11 (serial, pin configuration), 13 (ports), 14 (chip selects). Intel386 EX datasheet 272420: Table 1, section 3.5.
- [Am29F160D datasheet](https://docs.rs-online.com/f0d4/0900766b808c64fd.pdf): IDs 01h / 22D2h / 22D8h, sector maps, tVCS, RESET# timing.
- [A29L160 datasheet](https://www.farnell.com/datasheets/59674.pdf): 3 V 16 Mbit boot-sector flash, same sector maps and command set (used only as a family example).
- [TI MAX3222E datasheet](https://www.ti.com/lit/gpn/MAX3222E): 20-pin RS-232 transceiver, pin-out, capacitors, output swing, receiver input resistance. [ST3222E product page](https://www.st.com/en/interfaces-and-transceivers/st3222ec.html).
- [MAX803/MAX809/MAX810 datasheet](https://cdn.sparkfun.com/assets/e/e/e/f/e/MAX809_Datasheet.pdf): 3-lead reset supervisors, polarities, thresholds, time-out.
- Photos: `/mnt/user-data/uploads/*`, crops `z_ic12.jpg`, `z_ic48.jpg`, `z_ic57.jpg`, `z_ic73.jpg`, maps `hardware/maps/04_TP13-19_D3-5_IC47_J5.png`, `05_J12_J5_SW1.png`.
