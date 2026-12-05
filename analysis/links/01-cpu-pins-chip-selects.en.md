# 01 - 386EX CPU pins, chip-selects and GPIO bits vs. board components (SUCF01, firmware 6G_1094)

Versão em português (principal): [01-cpu-pins-chip-selects.md](01-cpu-pins-chip-selects.md)

## Resumo (pt-BR)

- O firmware programa CS0 (E/S 0x1000-0x17FF, placa IM via J21), CS1 (E/S 0x200-0x2FF, registros de controle), CS2 (E/S 0x600, porta de dados do buffer duplo), CS3 (E/S 0x300-0x33F, sem uso encontrado) e CS6 (E/S 0x8000-0xBFFF, registros dentro dos FPGAs). CS5 é desligado (o pino 128 fica como DACK0#). UCS e CS4 só são escritos na rotina de reboot (flash com A19=1; RAM em 0-0x7FFFF).
- A configuração dos FPGAs **não** usa GPIO do 386EX para nCONFIG/DCLK/DATA: esses três sinais saem de um registro externo em E/S 0x2C0 (FLEX 6k: bits 15/13/14; APEX 20k: bits 12/9/10) e, para os FPGAs das placas de câmera, do registro 0x2E0 (bits 1/0/2-5).
- Só os retornos são lidos por pinos da CPU: FLEX nSTATUS = P3.5 (pino 85), FLEX CONF_DONE = P1.2 (pino 104), APEX nSTATUS = P1.7 (pino 111), APEX CONF_DONE = P2.7 (pino 132).
- Console = SIO1 (TXD1 pino 112, RXD1 pino 118), divisor 7; com cristal de 50,000 MHz a taxa real calculada é ~111,6 kbaud (-3,1 % em relação a 115200). SIO0 (pinos 129/131) = enlace serial a 38400/19200.
- DMA: só o canal 0 (DRQ0 pino 117, DACK0# pino 128), modo fly-by, usado pela interface IM; interrupções da IM em INT1 (pino 82) e INT4 (pino 93).
- Não há nenhum acesso aos registros do watchdog do 386EX, nem rotina de "kick" de watchdog externo. O reset por software é só de CPU, via porta 0x92.
- Os bits 0-2 de P2LTC (pinos em modo CS) são usados como memória do motivo do reboot (frio / quente / download).
- Não verificado: o componente físico de cada sinal (sem esquema nem continuidade), o que fazem P1.0/P1.1/P1.5/P1.3/P3.7, e a programação de UCS/CS4/PINCFG feita pelo boot block, que não está nesta imagem.
- Numeração de pinos: usei a Tabela 1 (PQFP-132) do datasheet; a transcrição da Figura 2 fica 1 abaixo a partir do pino 101.

---

## 0. Conventions and sources

- **HEX** = file-map address of the firmware image (file offset = HEX - 0x20000; VA = 0x400000 + HEX). All code addresses below are HEX.
- **FACT** = seen directly in the code (address given), in the local datasheet text, or on a photo. **FACT-EXT** = register semantics taken from the Intel386 EX Embedded Microprocessor User's Manual (order no. 272485-002, chapters 5, 14, 16, 17), read online through a text-extraction tool on 2026-12-05; it is not among the local files. **DEDUCTION** = inference, basis stated. **UNVERIFIED** = not established.
- Nothing here was measured on the board. No schematic exists. Every "reaches component X" statement is a DEDUCTION unless marked otherwise.
- Local inputs used: `6G_1094.bin`, `rammap.pkl`, `agents/placa/386ex.md` (datasheet), `agents/placa/componentes.md` (photo survey), `agents/mapa/portas.md`, `modulos.md`, `console.md`, `agents/mapa_cpu/*.png`.
- Scripts written for this note: `tools/links/ex_disasm.py`, `ex_flow.py`, `ex_portsites.py`, `ex_callers.py`, `ex_bitops.py` (section 11).

### 0.1 Pin-number source and the off-by-one doubt

- FACT (`agents/placa/386ex.md`): the datasheet text holds two listings for the 132-pin PQFP. **Table 1** has 132 entries and lists pin 100 = Vss, 101 = P1.0, 110 = RESET, 115 = CLK2, 132 = P2.7. The transcription of **Figure 2** has only 131 entries: the Vss at pin 100 is missing, so every signal from P1.0 onwards appears one number lower (109 = RESET, 114 = CLK2, 131 = P2.7).
- DEDUCTION: Table 1 is the correct one. Basis: it is the only listing with 132 entries, and the figure listing is exactly Table 1 with one entry dropped.
- **All pin numbers in this note are Table 1 numbers.** For pins 1-99 both listings agree. For pins 101-132, subtract 1 to get the Figure-2 transcription number.
- UNVERIFIED: that IC2 is the 132-pin PQFP and where pin 1 is. The existing map `agents/mapa_cpu/mapa_cpu_foto16a938d3_upright.png` infers pin 1 from a corner dimple and assumes 33 pins per side; the pins were not counted.

---

## 1. Chip-selects

Register decode (FACT-EXT, manual ch. 14): `CSnADH[9:0]` = CA15:6, `CSnADL[15:11]` = CA5:1. For an I/O channel these compare with A15:A6 and A5:A1; for a memory channel with A25:A16 and A15:A11. `CSnADL` bit 9 = BS16, bit 8 = MEM (1 = memory), bit 7 = RDY (external READY# required), bits 4:0 = wait states. A mask bit of 1 removes that address bit from the comparison. `CSnMSKL` bit 0 = CSEN. `P2CFG` bit n = 1 puts CSn# on pin P2.n (n = 0..4). `PINCFG` bit 4 selects DACK0# (0) or CS5# (1) and bit 6 selects CS6# (0) or REFRESH# (1); both reset to 0.

All values below are FACT (code); the address ranges follow from the decode rule above.

| CS | CPU pin (Table 1) | Written at (HEX) | ADH / ADL / MSKH / MSKL | Resulting region | Bus, wait states, READY | Board target | Label for the target |
|---|---|---|---|---|---|---|---|
| CS0# | 122 (P2.0/CS0#) | 0x448E8-0x4490E | 0x0040 / 0x0206 / 0x001F / 0xF801 | I/O 0x1000-0x17FF | 16 bit, 6 WS, internal ready | IM interface board through J21 | DEDUCTION (strong), see 1.1 |
| CS1# | 123 (P2.1/CS1#) | 0x44910-0x44936 | 0x0008 / 0x0205 / 0x0003 / 0xF801 | I/O 0x0200-0x02FF | 16 bit, 5 WS | Control/status registers 0x220-0x2F0, hosted in logic that works before the FPGAs are loaded: IC4 and/or IC36 | DEDUCTION, see 1.2 |
| CS2# | 124 (P2.2/CS2#) | 0x44938-0x4495D | 0x0018 / 0x0202 / 0x0000 / 0x0001 | I/O 0x0600-0x0601 (one word) | 16 bit, 2 WS | Data port of the "double buffer" memory (ISSI SRAMs IC25/IC26/IC34/IC35 with the LVC161 address counters) | DEDUCTION, see 1.3 |
| CS3# | 125 (P2.3/CS3#) | 0x4495F-0x44984 | 0x000C / 0x0202 / 0x0000 / 0xF801 | I/O 0x0300-0x033F | 16 bit, 2 WS | Unknown. No access to 0x300-0x33F found in the image | UNVERIFIED, see 1.4 |
| CS4# | 126 (P2.4/CS4#) | reboot stub only: 0x4240D-0x42433 | 0x0000 / 0x0302 / 0x0007 / 0xF801 | memory 0x000000-0x07FFFF (512 KB) | 16 bit, 2 WS | System RAM IC6/IC7 | DEDUCTION, see 1.5 |
| CS5# | 128 (DACK0#/CS5#) | 0x44986 (MSKL = 0 only) | - | disabled | - | The pin is used as DACK0# (section 6) | FACT that the channel is disabled; pin function DEDUCTION |
| CS6# | 2 (CS6#/REFRESH#) | 0x4498F-0x449B5 | 0x0200 / 0x0206 / 0x00FF / 0xF801 | I/O 0x8000-0xBFFF | 16 bit, 6 WS | Registers inside FLEX IC47 (at least 0x8000-0x8002 and 0x8080) and the image pipeline (APEX IC69), reached through the bus buffers | DEDUCTION, see 1.6 |
| UCS# | 1 | reboot stub only: 0x4243C-0x4246C | 0x0008 / 0x0302 / 0x03F7 / 0xF801 | memory, any address with A19 = 1 | 16 bit, 2 WS | Flash IC5 | DEDUCTION, see 1.5 |

- FACT: `P2CFG` = 0x7F at 0x448C0, so pins 122-126 carry CS0#-CS4# (and pins 129/131 carry RXD0/TXD0).
- FACT: the init routine at 0x448E8 never writes the UCS or CS4 registers, and writes only `CS5MSKL`. FACT: `PINCFG` is written once in the whole image (0x4539E, sets bit 5 only).
- DEDUCTION: the run-time UCS and CS4 settings, and `PINCFG` bits 2, 4 and 6, come from the boot block, which is not part of this image. Their run-time values are UNVERIFIED.
- FACT (datasheet): the 386EX has a 16-bit external data bus. This contradicts the "32-bit bus formed by IC6 + IC7" wording in `componentes.md`.

### 1.1 CS0 = IM board

- FACT: ports 0x1004-0x1021 are read by the `sci` module with messages naming a FIFO count and DMA block counters (0xB4F66-0xB4FFA); 0x17FE/0x17FF get a walking-bit test with messages calling it "REG00" (0x54A1C-0x54B82).
- FACT (`modulos.md`): `sci` is the IM-board initialisation (SCSI controller).
- DEDUCTION: CS0# leaves the board on J21 towards the IM board. Basis: J21 is the IM connector in `componentes.md`; the route was not traced.

### 1.2 CS1 = control registers 0x200-0x2FF

- FACT: registers used in this range: 0x220, 0x230, 0x240, 0x250, 0x260, 0x270, 0x280, 0x2C0, 0x2E0, 0x2F0 (`portas.md` section 3).
- FACT: 0x2C0 drives the configuration lines of both on-board FPGAs (section 3), and 0x2C0 bits 2, 3 and 4 are toggled by the IM drivers (0xAB43C..., 0xB7F2C..., see `ex_bitops.py` output).
- DEDUCTION: 0x2C0 cannot be inside IC47 or IC69, because it must work while both are unconfigured. Candidates are the two pre-programmed Altera parts with program stickers, IC4 (`SUC.001-1`) and IC36 (`SUC.006-1`), possibly with LCX16374/LCX245 parts as the actual latch and read-back buffer. IC36 is the nearer one to J21. Which of them: UNVERIFIED.
- UNVERIFIED: whether the other CS1 registers (0x240-0x2F0) sit in the same device or in the FLEX. 0x2E0 and 0x280 are first needed after the FLEX and APEX are loaded (section 3.3), so they could be in either.

### 1.3 CS2 = 0x600

- FACT: 0x600 is a single 16-bit port, read in loops into a RAM array and written in three places (0x2CE2F, 0x2E6C1, 0x3266E; reads at 0x4A19D, 0x56649...). FACT (`console.md`): the `show db` command dumps the double buffers through ports 0x250 and 0x600.
- DEDUCTION: CS2# strobes the CPU-side data port of the double-buffer RAM. Basis: command text and the one-word decode. The four ISSI SRAMs are assigned to the "double buffer" in `componentes.md` at medium confidence only.

### 1.4 CS3 = 0x300-0x33F

- FACT: the channel is enabled. FACT: a scan for 16/32-bit immediates in 0x300-0x33F finds no I/O use (only unrelated constants at 0x39A44, 0x3B2AD, 0x39AEF, 0x3C54D, 0x243E0, 0xB790B, 0x4241B).
- UNVERIFIED: purpose. A computed port number would escape the scan.

### 1.5 CS4 and UCS (reboot stub)

- FACT: the stub at 0x42408-0x42470 is copied (0x100 bytes) to address 0x1000 and called there (0x42608-0x42624). It runs with interrupts off and does, in order: `out 0x92, 0`; CS4 = memory 0-0x7FFFF; `P1LTC` = 0xFF; `UCSMSKL` = 0 (UCS off); UCS = memory with A19 = 1; `out 0x92, 3`.
- FACT-EXT: port 0x92 bit 0 = CPU-only reset (peripherals keep their state), bit 1 = A20 gate.
- DEDUCTION: CS4# selects the system RAM (IC6/IC7). Basis: the stub executes at 0x1000 while UCS is switched off, and it has just made CS4 cover 0-0x7FFFF. This assumes linear = physical for low memory.
- DEDUCTION: UCS# selects the flash IC5. Basis: UCS is the channel active at the reset vector, and the stub re-creates a reset-like decode (A19 = 1) right before resetting the CPU.
- UNVERIFIED: flash size and the run-time flash mapping. With only "A19 = 1" decoded, half of each megabyte is not selected, so the boot block must reprogram UCS (or another channel) after reset.

### 1.6 CS6 = 0x8000-0xBFFF

- FACT: immediately after the FLEX reports CONF_DONE, and before the APEX is loaded, the code writes 0 to 0x8001 and 0x8002 (0x44B5B-0x44B6B).
- FACT: the interrupt handler on vector 0x75 works on register 0x8080 (0x598CC), and that same interrupt line is masked for the duration of the FLEX configuration (0x44A74, 0x44AE5).
- DEDUCTION: 0x8000-0x8002 and 0x8080 are registers inside FLEX IC47. Basis: the two facts above.
- FACT: 0x8002/0x8004 carry the camera access pair, and 0x8016-0x801A the line and gamma RAM access (`portas.md`). Which FPGA hosts them: UNVERIFIED.
- DEDUCTION: the CPU bus reaches the FPGAs through the LCX16245 parts next to IC47 (IC3, IC8) and the two LCX245 (IC1, IC9). Basis: placement only (`componentes.md`); not traced.

---

## 2. Port pins (P1, P2, P3)

Semantics (FACT-EXT, manual ch. 16): `PnCFG` bit = 1 selects the peripheral function. In I/O mode, `PnDIR` = 0 gives a push-pull output of `PnLTC`; `PnDIR` = 1 gives an open-drain output, which is a high-impedance input when `PnLTC` = 1. `PnPIN` reads the pin.

Init values (FACT, 0x44898-0x448DD): `P1LTC` = 0xD4, `P1DIR` = 0xDC, `P1CFG` = 0x00; `P2LTC` = (old & 0x1F) | 0xA0, `P2DIR` = 0xA0, `P2CFG` = 0x7F; `P3LTC` = 0x3C, `P3DIR` = 0xBC, `P3CFG` = 0x0F. Later `P3CFG` |= 0x3C at 0x4542A.

| Pin | No. (Table 1) | Mode after init (FACT) | Use in firmware (FACT, HEX) | Board signal / component |
|---|---|---|---|---|
| P1.0 | 101 | GPIO, push-pull, driven 0 | Never changed at run time; set to 1 only by `P1LTC` = 0xFF in the reboot stub (0x42435) | UNVERIFIED |
| P1.1 | 102 | GPIO, push-pull, driven 0 | Same as P1.0 | UNVERIFIED |
| P1.2 | 104 | GPIO input | Read at 0x44B0C and 0x44B92; message "FPGA 6k done warning" when 0 | DEDUCTION: CONF_DONE of FLEX IC47 |
| P1.3 | 105 | GPIO open-drain, driven 0 | Never read or changed; released by the reboot stub | UNVERIFIED |
| P1.4 | 106 | GPIO input | Never read | UNVERIFIED |
| P1.5 | 107 | GPIO, push-pull, driven 0 | Same as P1.0 | UNVERIFIED |
| P1.6 | 108 | GPIO input (HOLD not selected) | Never read | UNVERIFIED |
| P1.7 | 111 | GPIO input (HLDA not selected) | Read at 0x44CD9, 0x44D18, 0x45192; messages "FPGA 20k status warning" / "status check failed" when 0 | DEDUCTION: nSTATUS of APEX IC69 |
| P2.0-P2.4 | 122-126 | CS0#-CS4# | See section 1. The latch bits 0-2 are reused as a reboot-reason store (section 8) | Section 1 |
| P2.5 | 129 | RXD0 | SIO0 receive | Section 5 |
| P2.6 | 131 | TXD0 | SIO0 transmit | Section 5 |
| P2.7 | 132 | GPIO input (CTS0# not selected) | Read at 0x44CEF and 0x44D5F; message "FPGA 20k done warning" when 0 | DEDUCTION: CONF_DONE of APEX IC69 |
| P3.0 | 74 | TMROUT0 | Switched to GPIO and driven 1 for the duration of each FPGA load (0x44A3B-0x44A66, 0x44C4B, 0x44DFA), then back to TMROUT0 (0x44B6C, 0x44D34, 0x44EF9) | DEDUCTION: Timer-0 output feeds FPGA logic (section 7) |
| P3.1 | 75 | TMROUT1 | Timer 1 output, 1 kHz setting (0x778D6) | UNVERIFIED destination |
| P3.2 | 80 | INT0 | No handler installed for vector 0x09 | UNVERIFIED |
| P3.3 | 82 | INT1 | Vector 0x0D, IM interface 0 (section 4) | DEDUCTION: IM interrupt via J21 |
| P3.4 | 84 | INT2 (after 0x4542A) | Vector 0x0E (section 4) | DEDUCTION: sensor-change interrupt |
| P3.5 | 85 | INT3 (after 0x4542A); no handler, stays masked | Pin level read through `P3PIN` bit 5 at 0x44AEE, 0x44B40, 0x45178; messages "FPGA 6k status warning" / "status check failed" when 0 | DEDUCTION: nSTATUS of FLEX IC47 |
| P3.6 | 86 | GPIO, push-pull, driven 0 | Set to 1 before `hlt` and cleared after (0x3417F-0x3418E, helper 0x34708); pulsed high at 0x44248; cleared in the IM interrupt handlers (0xB596A, 0xB59BA, 0xB49EE, 0xB4BA1) | DEDUCTION: "CPU idle / power-save" output. Destination UNVERIFIED |
| P3.7 | 87 | GPIO open-drain, driven 0 (COMCLK not selected) | Never read or changed | UNVERIFIED |

Notes:

- FACT: the names "status" and "done" for the four FPGA read-back pins come from the firmware's own messages. DEDUCTION: "6k" = FLEX EPF6016A (IC47) and "20k" = APEX EP20K200E (IC69), from the part families.
- FACT: `P1LTC` is written only at 0x4489A and 0x42435; `P1DIR`, `P2DIR` only at init.
- DEDUCTION: 0xFF is the reset value of `P1LTC`, so the write in the reboot stub may only restore the reset state before the CPU-only reset. Whether P1.0/P1.1/P1.5 going high has a board function (flash or map control, for example) is UNVERIFIED.
- FACT: no access to the SIO modem registers (MCR/MSR at 0xF4FC, 0xF4FE, 0xF8FC, 0xF8FE) exists, consistent with P1.0-P1.4 being plain GPIO.

---

## 3. FPGA configuration lines

The three loaders are called from 0x44FA8 ("hsu initializing FPGAs"), which is called from the `ini` task at 0x42EC4 and 0x42F6C. Each loader makes up to three attempts. Bits are shifted out LSB first, with the clock bit raised in a second write.

### 3.1 FLEX 6k (IC47) - loader 0x44A28, bit shifter 0x44BC8

| Line | Where | Evidence (FACT, HEX) |
|---|---|---|
| nCONFIG | register 0x2C0 bit 15 | Cleared at 0x44A7F-0x44A8A, delay, set at 0x44A9C-0x44AA1, before any data |
| DATA0 | register 0x2C0 bit 14 | 0x44BEF (`or ax, 0x4000` when the data bit is 1) |
| DCLK | register 0x2C0 bit 13 | 0x44BF5 (`or ax, 0x2000` in the second write of each bit) |
| nSTATUS | CPU P3.5, pin 85 | 0x44AEE, "FPGA 6k status warning" |
| CONF_DONE | CPU P1.2, pin 104 | 0x44B0C, "FPGA 6k done warning" |

- FACT: three extra clock pulses follow the last byte (0x44C05-0x44C1F).
- FACT: slave-PIC input 5 is masked during the load and unmasked after it (0x44A74, 0x44AE5).
- FACT: failure raises error indexes 0x4D (status) or 0x4E (done) at 0x44B57 / 0x44BA8.

### 3.2 APEX 20k (IC69) - loader 0x44C38, bit shifter 0x44D98

| Line | Where | Evidence (FACT, HEX) |
|---|---|---|
| nCONFIG | register 0x2C0 bit 12 | Cleared at 0x44C84-0x44C8F, set at 0x44CA1-0x44CA6 |
| DATA0 | register 0x2C0 bit 10 | 0x44DBF (`or ax, 0x400`) |
| DCLK | register 0x2C0 bit 9 | 0x44DC5 (`or ax, 0x200`) |
| nSTATUS | CPU P1.7, pin 111 | 0x44CD9, "FPGA 20k status warning" |
| CONF_DONE | CPU P2.7, pin 132 | 0x44CEF, "FPGA 20k done warning" |

- FACT: failure raises error indexes 0x4F / 0x50 (0x44D30, 0x44D76).

### 3.3 Camera-board FPGAs ("CB") - loader 0x44DE8, bit shifter 0x44F58

| Line | Where | Evidence (FACT, HEX) |
|---|---|---|
| nCONFIG | register 0x2E0 bit 1 | Cleared at 0x44E37-0x44E42, set at 0x44E54-0x44E58 |
| DATA | register 0x2E0 bits 2-5, all four driven with the same value | 0x44F7F (`or ax, 0x3c`) |
| DCLK | register 0x2E0 bit 0 | 0x44F85 (`or ax, 1`) |
| nSTATUS | register 0x280 bit 10 | 0x44E9E, "FPGA CB status warning" |
| CONF_DONE | register 0x280 bit 11 | 0x44EB5, "FPGA CB done warning" |

- DEDUCTION: the four identical data bits feed up to four camera boards in parallel through J13-J16. Not traced.
- FACT: this loader is skipped when the caller passes a non-zero argument (0x45032, 0x45062).

### 3.4 Other bits of register 0x2C0

- FACT: init value 0x9064 (0x449F6): both nCONFIG bits high, bits 6, 5, 2 set.
- FACT: before a reboot, and at start-up when the reboot-reason latch is non-zero, bit 4 is cleared and bit 11 is set, right after a low-high pulse on 0x8015 bit 0 (0x425C9-0x425F0, 0x42E3A-0x42E61). Meaning UNVERIFIED.
- FACT: bits 2, 3, 4 are used by the IM drivers and bits 5-6 by the `das` module (0x59B87). Meaning UNVERIFIED.

### 3.5 Bitstream location

- FACT: the loaders take the data from VA 0x400000 + base + offset, where base comes from a pointer table or defaults to 0xB0000, and a container with the tag 0x43545846 is checked at that base (0x44FD0). Without the tag, fixed offsets and lengths are used (0x45041-0x45066).

---

## 4. Interrupt pins

Routing (FACT-EXT, manual ch. 5): master IR0 = Timer-0 output, IR1 = INT0, IR2 = slave, IR3 = SIO1, IR4 = SIO0, IR5 = INT1, IR6 = INT2, IR7 = INT3 (INT0-INT3 enabled by `P3CFG` bits 2-5). `INTCFG` bit 0 puts INT4 on slave IR0, bit 1 puts INT5 on slave IR1, bit 2 puts INT6 on slave IR5 (with SWAP = 0, DMA interrupt on slave IR4), bit 3 puts INT7 on slave IR6. Slave IR2/IR3 = Timer-1/Timer-2 outputs, IR7 = watchdog.

FACT: `INTCFG` = 0x0F at 0x45432. Master base vector 0x08, slave base 0x70 (0x45439-0x45468). Master mask 0xFB and slave mask 0xFF after init. Handlers are installed through 0x2AC08(vector, far pointer).

| Source | CPU pin (Table 1) | Vector | Handler / install (FACT, HEX) | What it serves | Label |
|---|---|---|---|---|---|
| Timer 0 | internal (output also on pin 74) | 0x08 | 0x67C4C (install 0x67C3D); 0x777BC (install 0x7780D) | Variable-rate tick, "hsu setting TMR0" | FACT |
| INT0 | 80 | 0x09 | none | - | FACT: unused |
| SIO1 | internal | 0x0B | 0x204F8 (install 0x20B6C) | Console receive | FACT |
| SIO0 | internal | 0x0C | 0x200B8 (install 0x2016B) | Serial link | FACT |
| INT1 | 82 | 0x0D | 0xB4AAC, 0xB595C and three more (installs 0xB4981, 0xB4B71, 0xB4E4C, 0xB5428, 0xB593C) | IM interface, instance with field +0x58 = 0 | DEDUCTION: IM interrupt line 0 through J21 |
| INT2 | 84 | 0x0E | 0x5403C (install 0x540AD), posts message 0x0C to the `pss` mailbox | Module that reads the sensor registers 0x270/0x280 ("dsnReadSensors" at 0x5418C) | DEDUCTION: sensor-change interrupt, wakes the power-save task |
| INT3 | 85 | 0x0F | none | Pin read as GPIO (FLEX nSTATUS) | FACT |
| INT4 | 93 | 0x70 | 0xB4ADC, 0xB59AC and three more (same install sites as INT1) | IM interface, other instance | DEDUCTION: IM interrupt line 1 through J21 |
| INT5 | 94 | 0x71 | 0x29628 (install 0x29699), posts message 0x0C to `pss`; unmasked at 0x298E6 after writes to register 0x240 | Panel / keyboard logic at 0x240 | DEDUCTION |
| Timer 1 | internal (output on pin 75) | 0x72 | 0x7786C (install 0x778CD), increments a counter | 1 kHz time base | FACT |
| Timer 2 | internal (output on pin 91) | 0x73 | 0x2AA48 (install 0x2ABE1) | Kernel tick | FACT |
| DMA | internal | 0x74 | 0x5489C (install 0x5488D), "CPU DMA OUT END" | End of DMA channel 0 transfer | FACT |
| INT6 | 95 | 0x75 | 0x598CC (install 0x59A3F), works on register 0x8080 | `das` (jam / encoder logic) | DEDUCTION: interrupt output of FLEX IC47 (masked while the FLEX is loaded) |
| INT7 | 96 | 0x76 | none | Pin is also TMRGATE1 (section 7) | FACT: no handler |
| Watchdog | internal (pin 114) | 0x77 | none; slave IR7 is never unmasked | - | FACT |

- FACT: the IM drivers pick their line from a table at HEX 0xCEF58: entry 0 = IRQ 5, entry 1 = IRQ 8. IRQ 5 = master IR5 = INT1 and IRQ 8 = slave IR0 = INT4 under the routing above.
- UNVERIFIED: NMI (pin 90) and SMI# (pin 73); no handler was looked for.

---

## 5. Serial ports

FACT-EXT: `SIOCFG` bits 0/1 = 1 clock SIO0/SIO1 from the internal SERCLK instead of the COMCLK pin; bits 6/7 = 0 leave the modem inputs on the pins. `PINCFG` bit 2 selects DACK1# (0) or TXD1 (1) on its pin.

| Port | Pins (Table 1) | Config (FACT, HEX) | Use | Board path |
|---|---|---|---|---|
| SIO1 | TXD1 = 112 (DACK1#/TXD1), RXD1 = 118 (DRQ1/RXD1) | Init 0x45488 called from 0x42351 with 115200; `SIOCFG` = 7 (0x45587); LCR = 3 (8N1); IER = 1; divisor written at 0x45566-0x45577 | Console ("Starting exe...") | UNVERIFIED. `componentes.md` gives IC48/IC72/J5 as a weak hypothesis only |
| SIO0 | RXD0 = 129 (P2.5), TXD0 = 131 (P2.6) | Init 0x20128 calls 0x45488 with port 0xF4F8; rates 38400 or 19200 (`portas.md`); `P2CFG` bits 5, 6 = 1 | Framed link starting with byte 0x55 (`portas.md`) | DEDUCTION in `portas.md`: lamp/motor board link. Connector UNVERIFIED |

- FACT: divisor = ((0xBDD8 / (baud >> 5)) + 1) >> 1 (0x45526-0x4553D). For 115200 this gives 7; for 38400 it gives 20; for 9600 it gives 81.
- DEDUCTION: with X1 = 50.000 MHz on CLK2, SERCLK = 12.5 MHz, so the real console rate is 12.5 MHz / (16 x 7) = about 111.6 kbaud, 3.1 % below 115200. Basis: SERCLK = CLK2 / 4 (recalled from the Intel manual, not re-read for this note) and the X1 marking in `componentes.md`; that X1 feeds CLK2 is itself a DEDUCTION there. The formula's constant corresponds to a 12.4416 MHz clock.
- FACT: this image never sets `PINCFG` bit 2. DEDUCTION: the boot block sets it; otherwise pin 112 would carry DACK1# and the console would have no output.
- FACT: DMA channel 1 is masked (`DMAGRPMSK` = 2 at 0x54996), so the shared DRQ1/RXD1 pin serves only as RXD1.
- FACT: no access to the synchronous serial unit (0xF480-0xF48A). Pins 77, 78, 79, 98 are unused by this image.

---

## 6. DMA pins

FACT-EXT: `DMACFG` = 0 selects the DRQ0 and DRQ1 pins as request sources. `PINCFG` bit 4 = 0 puts DACK0# on pin 128.

| Signal | Pin (Table 1) | Evidence (FACT, HEX) | Board path |
|---|---|---|---|
| DRQ0 | 117 (DRQ0/DCD1#) | `DMACFG` = 0 at 0x54973; only channel 0 is programmed (target at 0xF000/0xF087/0xF086, count at 0xF001/0xF098, requester at 0xF010/0xF011) in 0x5490C-0x549F2 | DEDUCTION: request from the IM interface logic (J21, IC36 area) |
| DACK0# | 128 (DACK0#/CS5#) | CS5 disabled at 0x44986; mode register 2 = 0xD0 (0x5498F), mode 0x48 or 0x44 for the two directions (0x549B5, 0x549EA) | DEDUCTION: fly-by strobe to the same logic |
| DRQ1 / DACK1# | 118 / 112 | Channel 1 masked | Used as RXD1 / TXD1 |
| EOP# / CTS1# | 113 | Not referenced | UNVERIFIED |

- FACT: the routine sits in the `sci` area and the terminal-count interrupt handler prints "CPU DMA OUT END" (0x548CC).
- UNVERIFIED: the value of `PINCFG` bit 4 at run time (the boot block could have changed it).

---

## 7. Timers and clock

FACT-EXT: `TMRCFG` bits 0/2/4 = 0 clock the counters from the internal prescaler; bits 1/3/5 = 1 connect the gate to the TMRGATEn pin. `PINCFG` bit 5 = 1 puts TMROUT2/TMRCLK2/TMRGATE2 on pins 91/89/92.

| Item | Pins (Table 1) | Config (FACT, HEX) | Notes |
|---|---|---|---|
| CLKPRS | - | 0x451D8 called with 0x7F2815: value = 25,000,000 / f - 2 = 1 | DEDUCTION: prescaler output about 8.33 MHz from a 25 MHz internal clock |
| Timer 0 | TMROUT0 = 74 | 0x45228: `P3CFG` bit 0 = 1, `TMRCFG` bits 1:0 = 0, control 0x34 (mode 2) | DEDUCTION: output goes to FPGA logic, because the pin is forced high during every FPGA load (section 2). Use UNVERIFIED |
| Timer 1 | TMROUT1 = 75; gate on INT7/TMRGATE1 = 96 | 0x45308: `TMRCFG` bit 2 = 0, bit 3 = 1; control 0x74 (mode 2) | FACT: counting is gated by pin 96. Source of that gate UNVERIFIED |
| Timer 2 | TMROUT2 = 91 (ERROR#/TMROUT2) | 0x45398: `PINCFG` |= 0x20, `TMRCFG` bits 5:4 = 0; control 0xB4 (mode 2) | Kernel tick. Coprocessor pins 89/91/92 are therefore not coprocessor signals |
| CLK2 | 115 | - | DEDUCTION (`componentes.md`): 50 MHz from X1 |

---

## 8. Reset, reboot and watchdog

- FACT: software reboot = routine 0x42478 (argument 1 = cold, 2 = warm, 3 = download request, jump table at 0x4262C), ending in the RAM stub of section 1.5, which resets the CPU through port 0x92 bit 0.
- FACT: the reboot reason is stored in `P2LTC` bits 0-2 (pins are in chip-select mode, so the latch is free storage that survives a CPU-only reset): cold = bit 2 cleared (0x4250B), warm = bit 1 cleared (0x425BC), download = bit 0 cleared (0x4257B). The init keeps bits 0-4 (0x448B3). The start-up code tests the inverted bits at 0x42DC0, 0x42E12, 0x42E2D, 0x42E84, 0x43054, 0x377F3 and 0xB1BA4.
- FACT: no instruction in the image loads any watchdog register address (0xF4C0-0xF4CA) into DX/EDX. The only byte pattern match (0x3CC54) is a string pointer push.
- FACT: no handler is installed for the watchdog interrupt (vector 0x77) and slave IR7 is never unmasked.
- FACT-EXT: after reset the watchdog unit runs as a free general-purpose timer and pulses WDTOUT (pin 114) periodically until software changes it; it becomes a locked watchdog only after a specific write sequence.
- DEDUCTION: this image does not service any 386EX watchdog. If the board wired WDTOUT to RESET, the image would be reset continuously, so either WDTOUT is not wired to reset or the boot block stops the timer. UNVERIFIED which.
- FACT: no periodic toggling of a GPIO bit was found in the timer handlers examined (0x67C4C, 0x777BC, 0x7786C, 0x2AA48). An external watchdog kicked through a register in CS1/CS6 space was not searched for exhaustively: UNVERIFIED.
- FACT: power-save path (0x33FEF-0x3401B, 0x3415A-0x34188): `PWRCON` = (old & 0xF6) | 6, then P3.6 = 1, then `hlt`. FACT-EXT: that value selects idle mode with internal ready for the halt cycle.
- UNVERIFIED: what drives RESET (pin 110). `componentes.md` lists IC57, IC12 and IC73 as unmarked candidates.
- FACT: board-level reset pulses issued by the firmware go through registers, not CPU pins: 0x8000 bit 0 (0x44278), 0x8080 bit 0 (0x4507A), 0x8015 bit 0 and 0x8016 bit 0 (0x45136-0x45158).

---

## 9. Signals not used by this image

FACT (no register access or handler found): HOLD/HLDA and LOCK# (P1.5-P1.7 in GPIO mode), SIO modem lines, SSIO pins 77/78/79/98, COMCLK (pin 87), REFRESH# (refresh registers 0xF4A0-0xF4A6 never loaded), CS5#, INT0, INT3 and INT7 as interrupts, DMA channel 1.

---

## 10. Open points and how to close them

1. Which device holds register 0x2C0 (IC4 or IC36): continuity from IC47 nCONFIG/DCLK/DATA0 and IC69 nCONFIG/DCLK/DATA0 back to an IC4 or IC36 pin.
2. The four read-back lines: continuity from CPU pins 85, 104 (FLEX nSTATUS, CONF_DONE) and 111, 132 (APEX nSTATUS, CONF_DONE) to the FPGA pins. This also checks the pin-1 inference and the Table-1 numbering in one step.
3. Console path: continuity from pins 112 and 118 to IC48/IC72/J5; expect about 111.6 kbaud if X1 really is 50.000 MHz on CLK2.
4. P1.0, P1.1, P1.5, P1.3, P3.6, P3.7 destinations: continuity from pins 101, 102, 107, 105, 86, 87.
5. WDTOUT (pin 114) and RESET (pin 110): trace both; check whether they are linked.
6. Boot block: reading the first 0x20000 bytes of the flash would give the real UCS/CS4/PINCFG programming.
7. CS3 (pin 125): check whether the pin is connected at all.

---

## 11. Scripts (in `tools/links/`)

All take paths as arguments and should be run with `python3 -I`.

| Script | Purpose |
|---|---|
| `ex_disasm.py` | Disassemble a range and name 386EX register ports |
| `ex_flow.py` | Same, plus resolution of string pointers through the RAM string map |
| `ex_portsites.py` | List every load of given port numbers with the following instructions |
| `ex_callers.py` | Find callers of a function and show the pushed arguments (used for the vector installs) |
| `ex_bitops.py` | Summarise the and/or/test masks applied to one port (per-bit usage) |
