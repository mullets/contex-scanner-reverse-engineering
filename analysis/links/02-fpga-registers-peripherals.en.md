# 02 - FPGA / CPLD registers and peripherals (SUCF01, firmware 6G_1094)

Versão em português (principal): [02-fpga-registers-peripherals.md](02-fpga-registers-peripherals.md)

## Resumo (pt-BR)

- Os registradores 0x240-0x2F0 (CS1) são testados e usados ANTES de carregar os FPGAs, e dois deles (0x2C0 e 0x2E0) são justamente os pinos de configuração dos FPGAs. Logo, não ficam no FLEX nem no APEX: ficam em lógica não volátil (CPLD IC4/IC36 e/ou registradores discretos LCX16374/LCX16245). Qual chip exato: não verificado.
- O firmware chama esses registradores de "SU register 1, 2, 3, 6, 8" (0x240, 0x250, 0x260, 0x2C0, 0x2E0) e "Reg5" (0x280).
- A carga dos FPGAs é serial por bit-bang: 6k por 0x2C0 bits 15/14/13, 20k por 0x2C0 bits 12/10/9, FPGA das câmeras (CB) por 0x2E0 bits 1/5..2/0. Status e done são lidos em pinos do 386EX (P3.5, P1.2, P1.7, P2.7) e em 0x280 bits 10/11.
- Os blocos 0x8000.. ("FPGA1") e 0x8080.. ("FPGA3": motor de passo e contador de posição) só existem depois da carga.
- Painel: a tarefa `pbl` mantém uma palavra de 8 bits de LEDs e a envia em série por 0x240 (bit 15 = dado, bit 10 = clock); as teclas voltam por 0x280 bit 3. A classe do erro escolhe uma linha de uma tabela de piscadas (Ready pisca 1x = SUC, 2x = CB, 3x = ID, 4x = IM, 5x = smart card).
- Sensores de papel: 0x280 bits 6..9, ativos em nível baixo. Bit 8 gera EXT_THICK_ON/OFF (guia do original levantada).
- Placa LM (J4): lâmpada = 0x250 bit 2 (0 = ligada); identificação "Variant/Revision/Status" por um enlace de 3 fios (0x2C0 bit 5, 0x280 bit 12, 0x8080 bit 12), que divide linhas com o motor de passo.
- Não verificado: qual CI implementa cada registrador, quais sinais vão para D3-D5 e a pinagem de J4/J5/J6-J10/J8.

## Conventions

- HEX = file-map address of `6G_1094.bin` (file offset = HEX - 0x20000, VA = 0x400000 + HEX). RAM = address in the initialised-RAM image.
- **FACT** = read in the disassembly or in a file (address or file given). **DEDUCTION** = inference, basis stated. **UNVERIFIED** = not established.
- Bit numbers are bit 0 = LSB. "RMW" = read-modify-write (`in`, mask, `out`).
- Tools used (all take paths as arguments): `tools/links/l02_adis.py` (annotated disassembly), `tools/links/l02_regscan.py` (per-port access and mask scan), `tools/links/l02_pbl_table.py` (LED task tables).

## 1. Which chip implements which register

### 1.1 Evidence

| # | Statement | Label |
|---|---|---|
| 1 | Chip select CS1 decodes I/O 0x200-0x2FF, 16-bit, 5 wait states; CS6 decodes 0x8000-0xBFFF, 16-bit, 6 wait states (values written at HEX 0x448E8..0x449B7; decode in `portas.md`). | FACT (values), DEDUCTION (mask polarity) |
| 2 | `hsu` port init (HEX 0x449B8) writes 0x240, 0x250, 0x260, 0x2C0, 0x2E0 as the first hardware action after the console comes up. | FACT |
| 3 | The self test "SU registers..." (HEX 0x5EA9C) does a walking-bit write/read-back on 0x240, 0x250, 0x260, 0x2C0, 0x2E0 and names them register 1, 2, 3, 6, 8 (HEX 0x5DD8C, 0x5DEAC, 0x5DF0C, 0x5DF6C, 0x5DFCC). It runs before `hsu initializing FPGAs` (HEX 0x44FA8) in the `ini` task. | FACT |
| 4 | The FPGA configuration pins are bits of 0x2C0 and 0x2E0 (section 5). A register that drives nCONFIG/DCLK/DATA of an FPGA cannot be inside that FPGA. | FACT + DEDUCTION |
| 5 | 0x280 is called "Reg5" by the firmware (string at RAM 0x13DFC, used at HEX 0x4E452). 0x270 is then register 4. | FACT (Reg5), DEDUCTION (Reg4) |
| 6 | 0x280, 0x270 and 0x2F0 are read in `mml` init (HEX 0x37398..0x373F5) and in the keyboard test (HEX 0x296D8), both before the FPGA load. | FACT |
| 7 | Right after the 6k FPGA reports CONF_DONE the loader writes 0 to 0x8001 and 0x8002 (HEX 0x44B5B..0x44B6B), before the 20k is loaded. | FACT |
| 8 | The self tests "FPGA1 registers" (0x8000, 0x8001, 0x8002; HEX 0x5EC6C) and "FPGA3 registers" (0x8086, 0x8088, 0x808E, 0x8090; HEX 0x5ED3C) run only after both loads (called from HEX 0x450B6..0x450C3). | FACT |
| 9 | The board carries several 74LCX16374 16-bit registers and 74LCX16245 buffers besides the two labelled Altera parts IC4 and IC36 (`componentes.md`). | FACT (photo reading by another note) |

### 1.2 Conclusion

- Registers 0x220-0x2F0 are implemented in logic that is alive at power-up: the CPLDs IC4 (SUC.001-1) / IC36 (SUC.006-1) and possibly discrete LCX16374 (write) / LCX16245 (read-back) parts with the CPLD doing the address decode. **DEDUCTION** from items 2, 3, 4, 6, 9.
- Which of IC4 or IC36 holds them: **UNVERIFIED**. Weak hint: 0x2C0 bits 2-4 are only used by the interface-module drivers (section 2.6) and IC36 sits next to J21 (IM connector).
- 0x8000-0x8002 are inside the FLEX 6k (IC47). **DEDUCTION** from item 7 (writing them between the two loads only makes sense if the 6k implements them).
- The rest of 0x8003-0x8027 and 0x8080-0x8090: in a loaded FPGA, but 6k versus 20k is **UNVERIFIED**. The firmware names the blocks "FPGA1" (0x8000..) and "FPGA3" (0x8080..), names inherited from older boards with FPGA01..FPGA08 (error texts 22-28).
- Note: the task sheet names IC47 as EPF6010A; `componentes.md` reads the package marking as EPF6016ATC100-3. The firmware only says "6k". The 6k image is 32385 bytes in the legacy packages. **FACT** (file sizes in `agents/fpga/bin/seg`).

## 2. Register table

Module names follow `modulos.md`. Addresses are examples, not exhaustive lists.

### 2.1 0x240 - "SU register 1" (read/write, 16 bit)

| Bit | Dir | Meaning | Where (HEX) | Label |
|---|---|---|---|---|
| 15 | W | Panel serial data out | 0x50EEC (pkb LED/key exchange), 0x50D9C | FACT (role from the shift loop) |
| 10 | W | Panel serial clock | same | FACT |
| 14, 12, 9 | W | Cleared together with 15 and 10 (mask 0x29FF) in every panel access | 0x50D16.. | FACT; purpose UNVERIFIED |
| 15..9 | W | Column/data lines of the alternative (matrix) panel driver | 0x5119C | FACT |
| 7..5 | W | 3-bit select of the alternative panel driver | 0x5119C | FACT |
| 13, 11 | W | Two lines of the sensor/guide object built at 0x5412F (with P3.7 and P1.3 of the 386EX) | 0x540EC | FACT (assignment), DEDUCTION: I2C-like link to the ATAC guide controller |
| 8 | W | Short pulse (set, delay, clear) | 0x44813 (`0x44748(1,..)`) | FACT; target UNVERIFIED |
| 3 | W | Data bit of a 2-wire debug code (with 0x260 bit 15) | 0x446A8, 0x44748 | FACT; see section 2.9 |
| 1 | W | Set during the debug frame and during power-down entry/exit | 0x44769, 0x33FF5, 0x34160 | FACT; target UNVERIFIED |
| all | W | Init value 0 | 0x449CB | FACT |

The register test excludes bits 8 and 1 (mask 0x102, HEX 0x5DD97). **FACT**.

### 2.2 0x250 - "SU register 2" (read/write, 16 bit)

| Bit | Dir | Meaning | Where (HEX) | Label |
|---|---|---|---|---|
| 2 | RW | Lamp control, 0 = lamp on, 1 = off. Called "Lamp bit" by the self test. Preserved across init. | 0x44858 (lamp on/off), 0x5EB6D, 0x449D4 | FACT |
| 4..3 | W | 2-bit fan speed code; also written by `set sol feed` (bit 3) and `set sol gear` (bit 4) | 0x4A609 (`fan`), 0x5D79B (LM status handler), 0x4CDA0, 0x4CE43 | FACT; the two uses are model dependent (DEDUCTION) |
| 7..5 | W | Stepper current code. 0xE0 is written at motor stop and before LM communication | 0x59B71, 0x5998A, 0x59E51, 0x5D621 | FACT (das prints "current %d") |
| 9, 8 | W | Pulsed low then high in the buffer tests | 0x4A138, 0x4A156, 0x6633F | FACT; DEDUCTION: double-buffer 0/1 reset |
| 13 | W | Toggled in the same tests | 0x4A0EF | FACT; purpose UNVERIFIED |
| others | W | Init value (in AND 4) OR 0x7F2 | 0x449D4 | FACT |

### 2.3 0x260 - "SU register 3" (read/write, 16 bit)

| Bit | Dir | Meaning | Where (HEX) | Label |
|---|---|---|---|---|
| 15 | W | Clock/second bit of the debug code (with 0x240 bit 3) | 0x446A8, 0x44748 | FACT |
| 14 | W | Set by hardware tests | 0x6DB74 (hts) | FACT; purpose UNVERIFIED |
| 10, 9, 8 | W | Three outputs switched in sequence at power-down and power-up | 0x33F03..0x33F4D, 0x34098, 0x340C8, 0x340F8 (pss), 0x43114 (ini) | FACT; DEDUCTION: power/enable lines; target UNVERIFIED |
| 7, 6 | W | Set once at init | 0x44A0D | FACT |
| 3, 1 | RW | Preserved at init; changed by the SCSI interface task | 0x449E6, 0xAEF9B..0xAF00B | FACT |

### 2.4 0x270 - register 4 (read only, 16 bit)

| Bit | Meaning | Where (HEX) | Label |
|---|---|---|---|
| 7..0 | "SCSI switch setting": if 0xFF the stored/default value is used | 0x37768 (mml) | FACT; DEDUCTION: DIP switch of the smart-card reader board (manual 3.11.4) |
| 10..8, 15 | Part of the board variant code (section 2.8) | 0x373B8..0x373DD | FACT |
| 13 | Sensor input for hardware type 2, active low | 0x541EB | FACT |
| 14 | Extra panel input (sixth bit of the panel input vector) | 0x50D78 | FACT |

### 2.5 0x280 - "Reg5" (read only, 16 bit)

| Bit | Meaning | Where (HEX) | Label |
|---|---|---|---|
| 0, 1, 2, 5 | Panel inputs (matrix driver reads bits 0 and 5; power-key path reads bits 1 and 2) | 0x5123F..0x5130C, 0x51160 | FACT |
| 3 | Panel serial data in (keys, ID switch, revision) | 0x50D51, 0x50E2D | FACT |
| 9..6 | Four sensor inputs, active low (section 4) | 0x541C4, 0x54212 | FACT |
| 10 | CB (camera board) FPGA status | 0x44EA5, 0x451B1 | FACT |
| 11 | CB FPGA done | 0x44EB9 | FACT |
| 12 | LM serial data in. Also shown by `fantest` and used in the variant code | 0x44348 (pin table), 0x4E43B, 0x373AB | FACT |
| 15..13 | Part of the board variant code; bit 13 also shown by `fantest` | 0x373B0, 0x4E444 | FACT |

### 2.6 0x2C0 - "SU register 6" (read/write, 16 bit)

| Bit | Dir | Meaning | Where (HEX) | Label |
|---|---|---|---|---|
| 15 | W | 6k FPGA nCONFIG (pulsed low) | 0x44A83, 0x44A9C | FACT |
| 14 | W | 6k FPGA DATA | 0x44BEF | FACT |
| 13 | W | 6k FPGA DCLK | 0x44BF5 | FACT |
| 12 | W | 20k FPGA nCONFIG | 0x44C88, 0x44CA1 | FACT |
| 10 | W | 20k FPGA DATA | 0x44DBF | FACT |
| 9 | W | 20k FPGA DCLK | 0x44DC5 | FACT |
| 11 | W | Cleared by hardware tests, set at reboot | 0x6DBA2, 0x425EB | FACT; purpose UNVERIFIED |
| 6..5 | RW | Stepper microstep code (das prints 1 << code "micro steps") | 0x59BA6, 0x59CB4 | FACT |
| 5 | W | LM serial data out (same bit) | 0x443AB (pin table: port 0x2C0, bit 5) | FACT |
| 4, 3, 2 | W | Interface-module control lines; bit 4 cleared at reboot | 0xAB440 (pus), 0xB7F30.. (dfi), 0x425DF | FACT; exact function UNVERIFIED |
| all | W | Init 0x9064 | 0x449F6 | FACT |

The register test excludes bits 15 and 12 (mask 0x9000, HEX 0x5EB00). **FACT**.

### 2.7 0x2E0 - "SU register 8" (read/write, 16 bit)

| Bit | Dir | Meaning | Where (HEX) | Label |
|---|---|---|---|---|
| 0 | W | CB FPGA DCLK | 0x44F85 | FACT |
| 1 | W | CB FPGA nCONFIG | 0x44E3B, 0x44E54 | FACT |
| 5..2 | W | CB FPGA DATA, the same bit on four lines | 0x44F7F | FACT; DEDUCTION: one line per camera connector J13-J16 |
| 6 | W | Smart-card line 4 | 0xB48AB | FACT |
| 7 | W | Smart-card line 3 (inverted, 10 ms delay on release) | 0xB484F | FACT; DEDUCTION: reset or power |
| 8 | W | Smart-card clock (line 2) | 0xB47FA, 0x5CE12 | FACT |
| 10..9 | RW | 2-bit page/select used with the LIN and gamma RAM access | 0x66DAA, 0xA5994, 0x66D75 | FACT |
| 14 | W | Used in gamma RAM tests | 0x67337 | FACT |
| 15 | W | Used in index RAM tests | 0x5F857 | FACT |
| all | W | Init 0x82 | 0x44A00 | FACT |

Smart-card data is not on this register: it uses 386EX port 1 bit 6 (write P1LTC 0xF862, read P1PIN 0xF860), pin table pushed at HEX 0x37710. **FACT**.

### 2.8 0x2F0, 0x220, 0x230 (read only) and 0x600

| Port | Meaning | Where (HEX) | Label |
|---|---|---|---|
| 0x2F0 bits 7..0 | Board revision number, stored in RAM 0x48720 | 0x373F5 | FACT |
| 0x2F0 high bits | High nibbles of two 20-bit counters whose low words are 0x220 and 0x230 | 0x4E2F6..0x4E327 | FACT; DEDUCTION: double-buffer fill counters (`pcd status`) |
| 0x600 | Single 16-bit data port on CS2, read and written by pts/hts/psp | 0x56654, 0x2CE3A | FACT; function UNVERIFIED |

Board variant code (HEX 0x37398): `code = (0x280.12 << 7) | (0x280[15:13] << 4) | (0x270.15 << 3) | 0x270[10:8]`, stored in RAM 0x4925C; the variant letter is `0x40 + (code AND 0x1F)` (RAM 0x48334). For a board marked SUCF01 the expected values are letter 'F' (code low bits = 6) and revision 1. **FACT** (formula), **DEDUCTION** (expected values, from the sticker).

### 2.9 Debug outputs and LEDs D3-D5

- `0x446A8(n)` (HEX) writes a 2-bit code on 0x260 bit 15 and 0x240 bit 3; it is called 26 times, all from interface-module code (0xAB453..0xBD349). **FACT**.
- `0x44748(0, code)` sends a 4-bit code serially (frame = 0x240 bit 1, data = 0x240 bit 3, clock = 0x260 bit 15); `0x44748(1, ..)` pulses 0x240 bit 8. Callers: CPU exception stubs (0x45881) and interface-module code. **FACT**.
- The manual (3.7.7) says the three SUC LEDs are for debugging only. That these signals drive D3-D5: **UNVERIFIED** (candidate only; D3-D5 sit next to IC47, which would instead point to FPGA outputs).

### 2.10 FPGA registers (exist only after the load)

| Port | Dir | Meaning | Where (HEX) | Label |
|---|---|---|---|---|
| 0x8000 bit 0 | W | Reset pulse after load; also cleared in power-down | 0x44278, 0x3416D | FACT |
| 0x8000-0x8002 | RW | "FPGA1 registers" (test at 0x5EC6C, error 22) | 0x5EC6C | FACT |
| 0x8002 / 0x8004 | RW | Index/data pair for camera-board access (about 3000 code sites) | `portas.md` | FACT |
| 0x8015 bit 0, 0x8016 bit 0 | W | Reset pulses after load and at reboot | 0x45138..0x45158, 0x42E3A | FACT |
| 0x8016-0x8018 | RW | LIN RAM access | `portas.md` | FACT |
| 0x8019-0x801A | RW | Gamma RAM access | `portas.md` | FACT |
| 0x8080 bit 0 | W | "FPGA3" reset pulse | 0x4507A, 0x59B52 | FACT |
| 0x8080 bit 2 | W | Jam detection enable (`set jam`) | 0x4EA71 | FACT |
| 0x8080 bit 4 | R | Jam flag (`show jam`) | 0x4EADF | FACT |
| 0x8080 bit 5 | W | Stepper direction | 0x59E91, 0x59EA3 | FACT ("Checking direction" test 0x5EF21) |
| 0x8080 bit 6 | W | Stepper run | 0x59EB5, 0x59E32 | FACT |
| 0x8080 bit 11 | W | Set during LM serial exchange | 0x5D62E, 0x5D64E | FACT |
| 0x8080 bit 12 | W | LM serial clock | 0x443C5 (pin table) | FACT |
| 0x8082 / 0x8084 | R | 32-bit step/position counter (low/high) | 0x5EE82..0x5EE8E | FACT |
| 0x8086 / 0x8088 | W | 32-bit value written by pop/das | 0x59144, 0x59885 | FACT; DEDUCTION: position compare |
| 0x808A / 0x808C | R | 32-bit value read by pop | 0x590BD | FACT; DEDUCTION: latched position |
| 0x808E / 0x8090 | W | Step-frequency setting (test expects 9950..10050 Hz) | 0x5A144, 0x5EE38..0x5EF03 | FACT |

## 3. Operator panel (J5 candidate)

### 3.1 LED state word

`pbl` (task entry HEX 0x45DCC) keeps a steady word and a blink word and calls the setter HEX 0x29768, which stores the word in RAM 0x34760. Bit meanings come from the mail names (table at VA 0x4CC59C) and their handlers. **FACT**.

| State bit | Mails (hex) | Name in firmware | Panel LED |
|---|---|---|---|
| 0x01 | 1B/1C/1D | ERROR_OFF / TEST / ERROR | Diagnostic (DEDUCTION: it is the "F" bit of every error pattern) |
| 0x02 | 15/16/17 | WAIT_OFF / WAIT / REQ_ADJ (blink) | Wait |
| 0x04 | 18/19/1A | READY_OFF / READY / SCANNING (blink) | Ready |
| 0x08 | 22/23 | DIANOSTICS_OFF / DIANOSTICS | Diagnostic |
| 0x10 | 26/27 | PAPER_GREEN_OFF / PAPER_GREEN | Ready, green |
| 0x20 | 24/25 | PAPER_RED_OFF / PAPER_RED | Ready, red |
| 0x40 | 20/21, 2A/2B | POWER_GREEN, ATAC_MODE | Power, green |
| 0x80 | 1E/1F | POWER_RED | Power, red |

Unnamed mails 0x2D / 0x2E clear / set bits 0x30 (Ready red + green) and lock the READY and PAPER mails (HEX 0x46054, 0x46066). **FACT**. DEDUCTION: this is the "extended thickness" Ready-LED colour scheme of manual section 7.2.

### 3.2 From state word to pins

Serial panel driver HEX 0x50EEC, six output bits (**FACT**):

| Serial bit | Source state bits | LED (DEDUCTION) |
|---|---|---|
| 0 | 0x02 | Wait |
| 1 | 0x01 OR 0x08 | Diagnostic |
| 2 | 0x04 OR 0x10 | Ready green |
| 3 | 0x20 | Ready red |
| 4 | 0x40 | Power green |
| 5 | 0x80 | Power red |

- Data on 0x240 bit 15, clock on 0x240 bit 10, input sampled on 0x280 bit 3 after each bit. **FACT**.
- The same exchange returns the keys: one bit sampled before the six clocks (value 0x40) and six bits mapped through the jump table at HEX 0x5111C to key masks 0x04, 0x02, 0x80, 0x08, 0x10, 0x20. **FACT**. Which mask is which key: **UNVERIFIED**.
- HEX 0x50D9C clocks 19 bits in: bits 7-14 give the 8-bit "dip setting" (Scanner ID switch) and bits 15-18 the keyboard revision; `pkb` accepts revision 1 or 2 (HEX 0x296D8). Otherwise the matrix driver (HEX 0x5122C, 0x5135C) is used. **FACT**.
- A key press raises slave-PIC input 1 (vector 0x71, installed at HEX 0x29678); the handler posts mail 0x0C to `pss`. **FACT**.
- "Ghost keys" (Stop, Power, Reverse, Forward, App 1-3) are injected through serial port SIO0 (strings "err Service of SIO0. Key - ..."). **FACT**. So SIO0 is not only an LM link, as `portas.md` assumed.
- That the panel cable is J5 (26 pins): **UNVERIFIED**. The panel needs few lines (data, clock, data in, interrupt, power), so the connector size does not decide it.

### 3.3 Error class to blink count

- `setError` (HEX 0x21508) posts field +0x0C of the error-table entry to the `pbl` mailbox (`erros.md`). Values 3..0x11 are "classes". **FACT**.
- For a class mail `pbl` restarts a step list in RAM 0x11C8C: 17 steps of 12 bytes per class (time in microseconds, set/clear flag, LED mask). After each step it waits the step time (HEX 0x4609A..0x460EB). A step with mask 0 ends the list and it restarts. **FACT**.
- Power bits are forced on top of the pattern (HEX 0x46106..0x46130). **FACT**.

Decoded table (output of `l02_pbl_table.py`; "N x" = number of 250 ms on-pulses per cycle of about 3.5 s; "on" = lit for the whole cycle except a 250 ms gap at its start):

| Mail | Name | Diagnostic (0x01) | Wait (0x02) | Ready (0x04) | Manual 7.3.1 |
|---|---|---|---|---|---|
| 01 | BOOT | 500 ms on/off, all three together | same | same | Boot mode |
| 02 | BOOT_BAD_CRC | 100 ms on/off, all three | same | same | not listed |
| 03 | ERR_GENERAL | 500 ms on/off | off | off | "refer to section below" |
| 04-07 | ERR_LIN_CAMERA_A..D | on | 1x, 2x, 3x, 4x | off | Correction of camera A..D |
| 08-09 | ERR_LIN_CAMERA_E, F | on | 5x, 6x | off | not listed |
| 0A | ERR_SUA | on | off | 1x | Error on SUC |
| 0B | ERR_CB | on | off | 2x | Error on CBE/CBF |
| 0C | ERR_KBD_ID | on | off | 3x | Invalid Scanner ID |
| 0D | ERR_IM | on | off | 4x | Error on IMB/IMD |
| 0E | PBL_MDA | on | off | 5x | not listed |
| 0F | ERR_SMC | on | off | 5x | Invalid Smart Card |
| 10 | PBL_ACS_POWERDWN | - | 100 ms flash every 2 s | - | not listed |
| 11 | PBL_SELFTEST | 100 ms | 100 ms | (bits 0x30) 100 ms | not listed |

FPGA errors 77-80 carry class 0x0A (Ready 1x) and errors 75-76 class 0x0B (Ready 2x) (`erros.md`). **FACT**.

With class 0x12 (ERR_STOP, no error) the output is `steady XOR blink`, the blink word being applied every other half second (HEX 0x46164..0x461C8). **FACT**.

## 4. Paper and guide sensors

Raw read: HEX 0x540EC. Debounce: HEX 0x5304C (per-bit counters, thresholds at VA 0x4CE8C8). Dispatcher: `psn` task HEX 0x52D9C. **FACT**.

| Sensor word bit | Source | Handler (HEX) | Mails posted | Meaning |
|---|---|---|---|---|
| 0 | NOT 0x280 bit 6 | 0x5325C | pio 5 on activation, pio 6 on release | Paper entry sensor (DEDUCTION: mail 5 = SNS_PAPER_IN) |
| 1 | NOT 0x280 bit 7 | 0x530DC | pio 4 on activation, pio 6 on release; pss 0x0C if asleep | Scan-start / exit sensor (DEDUCTION: mail 4 = SNS_SCAN_START, 6 = SNS_PAPER_OUT) |
| 2 | NOT 0x280 bit 8 | 0x5317C | pss 5 when active, pss 4 when released | Guide plate raised = extended thickness (DEDUCTION: 5 = EXT_THICK_ON, 4 = EXT_THICK_OFF) |
| 3 | NOT 0x280 bit 9 | 0x5317C (when flag RAM 0x486C3 bit 0 is set) | pss 4 when active, pss 5 when released | Same function with inverted sense on other models |
| 7, 8, 9 | ATAC guide status bits 0x10, 0x20, 0x40 read over the guide link | 0x536AC, 0x5372C, 0x537AC | - | PSN_AUTOGUIDELOWER / UPPER / ROLLER (only when RAM 0x486C2 is non-zero) |

- Mail numbers to names: the name strings are stored in reverse index order; the `pss` anchors 0 = REQ_ADJ, 7 = SCI_TEST_MODE, 8 = FATAL_ERROR, 0x0B = PPW_POWERDOWN (known from `modulos.md`) fit this order, which gives 4 = EXT_THICK_OFF and 5 = EXT_THICK_ON. **DEDUCTION**.
- "Lower Original Guide Plate" is manual wording (section 7.2: Wait LED blinking when the plate is set for extended thickness). The firmware condition behind it is EXT_THICK_ON, that is sensor word bit 2 / 0x280 bit 8 low on a board without ATAC. **DEDUCTION**.
- Connectors: four active-low inputs (0x280 bits 6-9) and four 3-pin connectors in a row (J6, J7, J9, J10). One input per connector is likely. **DEDUCTION**. Which bit is on which connector: **UNVERIFIED** (needs continuity or `inw reg 280` while actuating each sensor).
- Console check: `show status` prints "Sensor status: %04Xh" (the debounced word); `inw reg` reads the raw port.

## 5. Lamp and motor board, LME (J4 candidate)

| Function | Register / bit | Where (HEX) | Label |
|---|---|---|---|
| Lamp on/off | 0x250 bit 2, 0 = on. `0x44858(1)` = on, `0x44858(0)` = off | 0x44858; callers pss 0x33D73, pts 0x557B4, `blink light` 0x49DA0 | FACT |
| Lamp bit self test | Toggles the lamp and reads 0x250 bit 2 back; error 18 with text "(Lamp bit)" | 0x5EB41..0x5EC3B | FACT |
| Fan speed | 0x250 bits 4..3 | 0x4A609, 0x5D79B | FACT |
| Fan/aux status | 0x280 bits 12, 13 ("Reg5") | 0x4E43B | FACT |
| Stepper current | 0x250 bits 7..5 | 0x59B71 | FACT |
| Stepper microstep | 0x2C0 bits 6..5 | 0x59BA6 | FACT |
| Stepper direction, run | 0x8080 bits 5, 6 | 0x59E91, 0x59EB5 | FACT |
| Step frequency | 0x808E / 0x8090 | 0x5A144 | FACT |
| Position counter | 0x8082 / 0x8084 | 0x59F7D | FACT |
| Jam detection | 0x8080 bit 2 (enable), bit 4 (flag) | 0x4EA71, 0x4EADF | FACT |

### 5.1 "LM board: Variant=, Revision=, Status="

- `initLmBoard` (HEX 0x44348) reads a board-type letter from the parameter block (HEX 0x3DD58): 'G' builds an "LMG" object, 'F' an "LMF" object. Both get the same three pin descriptors: (0x2C0, bit 5), (0x280, bit 12), (0x8080, bit 12). **FACT**.
- The generic 3-wire class (HEX 0x5299C) uses descriptor 1 as data out, descriptor 2 as data in, descriptor 3 as clock, and exchanges 12 bits MSB first. **FACT**.
- The read (HEX 0x5D5AC): refuses if the motor is moving ("LM board communication aborted due to motor movement"), sets 0x250 bits 7..5, sets 0x8080 bit 11, exchanges 12 bits, clears 0x8080 bit 11. **FACT**.
- Decoding (HEX 0x5D66B..0x5D687): first byte high nibble + 0x40 = variant letter, low nibble = revision; the next 4 bits become status bits 15..12. **FACT**.
- Status bits (HEX 0x5D6CC, LMF handler): bit 15 = FAN3 error, bit 14 = FAN4 error, bit 12 = lamp detached (error 220 "Lamp cartridge detached", lamp switched off), bit 13 = "LAMP SATURATION WARNING". **FACT**.
- 0x2C0 bit 5 is both the LM data-out line and the low microstep bit. That explains the lock-out between LM communication and motor movement. **DEDUCTION**.
- That these lines leave the board on J4: **UNVERIFIED** (the block diagram only says "stepper motor control - LME").

## 6. FPGA load

### 6.1 Package selection

- `sixth.tbl` maps "<board variant><revision>-<scanner ID hex>" to a firmware and one or two FPGA packages. For board variant F it has `F00-0x1B` and `F00-0x25`, each with `SUCA00_0026.fpg` and `SUCA09_0018.fpg`. **FACT** (file `fw/x_fw/sixth.tbl`).
- Variant A uses `SUCA00_0026` for IDs 0x10-0x17 and `SUCA09_0018` for 0x90-0x97; B, C, G, H use `SUCA_05_0014`; L/M/N use `SUCA0A_0007` or `SUCA09_0018`; a few entries use `SUEA0C_0003/0005`. **FACT**.
- Which of the two files CtxPrgm picks for an F board, and what decides it: **UNVERIFIED**. The two packages differ in all three images; the camera-board image is 49739 bytes in SUCA00_0026 and 234456 bytes in SUCA09_0018 (sizes in `agents/fpga/bin/seg`), so the camera-board type is the likely criterion. **DEDUCTION**.
- Each `.fpg` carries a trailer at flash 0x1CFF40..0x1CFFA4: end address (+0x18), length (+0x20), start address (+0x30: 0x160000 for SUCA00_0026, 0x150000 for SUCA09_0018, 0x200000 for SUEA0C) and a time/date/revision text. **FACT** (parsed with `agents/fpga/parse.py`).

### 6.2 What the firmware does (HEX 0x44FA8)

1. Takes the start address from `[ [RAM 0x4B938] - 0x90 ]`; if it is 0xFFFFFFFF it uses 0xB0000. **FACT**. DEDUCTION: this is the trailer field at flash 0x1CFF70.
2. If the image starts with the magic 0x43545846 it prints "hsu FPGA Magic found" and reads a table: count, then (offset, length) for 20k, 6k, CB; data starts at 8 x count + 8. Only the SUEA packages have this header. **FACT**.
3. Otherwise fixed layout: 20k at offset 0, length 0x3C0F2; 6k at offset 0x3C0F2, length 0x7E81; CB at offset 0x43F73, length from RAM 0x48810. **FACT**. This matches the SUCA packages.
4. Order: 6k, 20k, then CB (CB is skipped when the argument is non-zero). **FACT**.

| Step | 6k (HEX 0x44A28) | 20k (HEX 0x44C38) | CB (HEX 0x44DE8) |
|---|---|---|---|
| nCONFIG pulse | 0x2C0 bit 15 | 0x2C0 bit 12 | 0x2E0 bit 1 |
| Data, LSB first | 0x2C0 bit 14 | 0x2C0 bit 10 | 0x2E0 bits 5..2 |
| Clock | 0x2C0 bit 13 | 0x2C0 bit 9 | 0x2E0 bit 0 |
| Extra clocks at end | 3 | none | none |
| Status input (must be 1) | 386EX P3 bit 5 (0xF870) | P1 bit 7 (0xF860) | 0x280 bit 10 |
| Done input (must be 1) | P1 bit 2 (0xF860) | P2 bit 7 (0xF868) | 0x280 bit 11 |
| Tries | 3 | 3 | 3 |
| Error if status stays 0 | 77 "FPGA 6k status error" | 79 "FPGA 20k status error" | 75 "FPGA CB status error" |
| Error if done stays 0 | 78 "FPGA 6k done error" | 80 "FPGA 20k done error" | 76 "FPGA CB done error" |

- During the 6k load slave-PIC input 5 is masked and 386EX P3 bit 0 is switched to plain port mode. **FACT** (HEX 0x44A3B..0x44A7B).
- After the loads: reset pulses on 0x8000 bit 0 and 0x8080 bit 0, the FPGA1 and FPGA3 register tests, the CB register test, then HEX 0x450E8 re-reads P3 bit 5, P1 bit 7 and 0x280 bit 10 and prints "hsu FPGA 6k / 20k / CB status check failed" if one is low. **FACT**.
- The "FPGA3" test also runs the step generator at 10 kHz and checks the counter (error 81 "FPGA03 function error"). **FACT** (HEX 0x5EE38..0x5EF13).

### 6.3 Bench use (read-only checks on the console)

- `inw reg 280`: bit 10 and bit 11 high = camera FPGAs configured; bits 6-9 = sensors.
- `inw reg 2c0`: bits 15 and 12 high in normal operation.
- Errors 77/79 mean the FPGA never released nSTATUS (supply, nCONFIG path, CPLD); 78/80 mean the bit stream was clocked but not accepted (wrong package for the device, data/clock path). **DEDUCTION** from the Altera passive-serial scheme the pin roles follow.

## 7. Open points

| Item | Status | What would settle it |
|---|---|---|
| IC4 versus IC36 versus discrete registers for 0x220-0x2F0 | UNVERIFIED | Readable markings under the stickers; continuity from an LCX16374 output to a known signal (for example lamp line on J4) |
| 6k versus 20k for 0x8003-0x8027 and 0x8080-0x8090 | UNVERIFIED | Console: after a forced 20k failure, check whether 0x8080 still reads back |
| Signals behind D3-D5 | UNVERIFIED | Scope on the LEDs while an IM task runs |
| Connector pinouts (J4, J5, J8, J6/J7/J9/J10) | UNVERIFIED | Continuity; `inw reg 280` while actuating sensors |
| Key mask to key name | UNVERIFIED | `show keys` while pressing each key |
| 0x250 bits 13, 9, 8; 0x260 bits 14, 10-8, 7-6; 0x2C0 bit 11; 0x600 | Function UNVERIFIED | Further disassembly of hts/pcd |
| Which FPGA package an F board receives | UNVERIFIED | CtxPrgm.exe selection code |
