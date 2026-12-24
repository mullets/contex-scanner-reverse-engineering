# HP Designjet 815mfp: updates of 5 Dec 2026

> **Update, 24 Dec 2026 — read first.** This document is from the fault-finding stage (5–7 Dec). Since then: **Code 10** was solved (the scanner does not answer at S400; XP forced to S100: [how we solved it](firewire-code-10-how-we-solved-it.md)); the **camera without signal** was the lamp harness unplugged (15 Dec); **start-up** works on an ATX supply (the PPQ-1003D is gone); and the scanner **scans through JETimage** since 18 Dec. Current situation: [status, Dec 2026](hp815mfp-status-2026-12.md).

New photos from the owner (nameplate, operator panel, configuration DIP switch, camera board, the original PC's FireWire card) and five static analyses that link the firmware to the board components. The firmware work is **static only**: nothing in sections 5 and 6 was measured on the scanner. Photos are in [hardware/photos](../../hardware/photos/).

## 1. Nameplate

- **FACT** (photo): the label reads **Contex, GB67M, Made in Denmark**, UL Listed I.T.E. E125496.
- **FACT** (service manual): `GB67D` is the Cougar 36 / Cougar 36 Plus. The `M` variant is not in the manual's list.
- **FACT** (photo): the ruler on the scanner is marked 42".
- **DEDUCTION**: GB67M is the HP OEM variant of the Cougar 36 platform with a wider scan area. Not confirmed.
- Year of manufacture: not visible on the photographed part of the label.

## 2. Operator panel: names for the LEDs

The HP panel is laid out differently from the Contex drawing in the manual, so we name the LEDs by position and treat the function as a deduction until tested.

| Name | Position | In the photo | Probable function (manual 7.2) |
|---|---|---|---|
| **L1** | next to the power key | green | Power (green/red) |
| **L2** | middle, figure icon | off | Diagnostic (red only) |
| **L3** | hourglass icon | yellow | Wait (yellow) |
| **L4** | lower left, sheet icon | red | Ready (green/red, follows the paper) |

**Hypothesis to test**: if L4 is Ready, a steady red L4 with no paper means "original guide plate in Extended Thickness position" (manual 7.2), in which case Wait blinks and the manual says to lower the guide plate. That matches the "Lower original guide plate" warning seen in the test software. The fault would then be the guide-plate sensor path, not a camera. A still photo cannot decide; a 30 s video and inserting a sheet (L4 should change colour if it is Ready) will.

## 3. Configuration DIP switch (next to the smart-card reader)

Read from two dark photos, ON taken as the side marked "ON". Medium confidence.

| Pos | Silkscreen | Reading |
|---|---|---|
| 1 | SCSI ID | ON |
| 2 | SCSI ID | OFF |
| 3 | SCSI ID | ON |
| 4 | SCSI0 TERM. | ON |
| 5 | SCSI0 SYNC. OFF | OFF |
| 6 | SCSI1 SYNC. OFF | unreadable |
| 7 | BOOT MODE | OFF |
| 8 | TEST MODE | OFF |

What earlier notes called "SW7" is position 7 of this switch. Do not move any position.

## 4. FireWire card of the original PC

PCI card, three ports, **VIA VT6306** (date code 0531 = week 31 of 2005), LM2574 regulator for bus power. (FACT, photo.) The date code suggests the system was assembled from mid-2005 on (DEDUCTION). The photo says nothing about whether the card works.

## 5. Firmware-to-hardware links (static analysis)

Full reports, each with a Portuguese summary and FACT / DEDUCTION / UNVERIFIED labels:

| Report | Main points |
|---|---|
| [01 CPU pins and chip-selects](../../analysis/links/01-cpu-pins-chip-selects.md) | CS0 = I/O 0x1000-0x17FF (interface board, J21); CS1 = 0x200-0x2FF; CS2 = 0x600 (double buffer); CS6 = 0x8000-0xBFFF (FPGA registers). FPGA configuration lines come from an external register at 0x2C0, not from CPU GPIO. Only the returns reach CPU pins: FLEX nSTATUS pin 85, CONF_DONE pin 104; APEX nSTATUS pin 111, CONF_DONE pin 132. DMA channel 0 (pin 117) and INT1/INT4 (pins 82/93) serve the interface board. No watchdog access anywhere |
| [02 FPGA registers and peripherals](../../analysis/links/02-fpga-registers-peripherals.md) | Registers 0x240-0x2E0 exist before the FPGAs are loaded, so they live in non-volatile logic (IC4/IC36 or discrete registers). Panel LEDs are shifted out serially on 0x240 (bit 15 data, bit 10 clock); keys return on 0x280 bit 3. Paper sensors are 0x280 bits 6-9, active low; **bit 8 is the Extended-Thickness (guide plate up) sensor**. Lamp = 0x250 bit 2 (0 = on) |
| [03 FireWire / SBP-2](../../analysis/links/03-firewire-imdb-sbp2.md) | The config ROM is answered by the chip alone; login needs an interrupt to reach the CPU, and the boot self-test (60-85) does not test that interrupt. Login, INQUIRY and TEST UNIT READY do not depend on the scanner's error state; working commands return CHECK CONDITION while a hardware error is latched. After a bus reset, 20 s without a command makes the scanner re-initialise and reset the bus again, in a loop. The bus-info CRC is computed over the wrong length |
| [04 Cameras and image path](../../analysis/links/04-cameras-image-path.md) | Camera detection is a per-slot echo test (slot bits in port 0x8002). 30-14x fires when more than 200 adjacent or 1500 total gains saturate, i.e. the profile pixel is below 1/4 of target. The check stops at the first failing camera, so 30-141 alone implies camera A passed. 30-141 blinks **Wait** 2x; any camera-board error (40-xx) blinks **Ready** 2x. The correction never checks that the lamp is lit |
| [05 Boot, flash, reset, serial](../../analysis/links/05-boot-flash-reset-serial.md) | The package holds the application plus a 16-bit monitor stage, not the boot block. Flash: parameter blocks at 0x000000 and 0x010000, application at 0x020000, boot block from about 0x1D0000. **SafeRam is not in flash: it is an I2C EEPROM of the 24C16 type** (IC12 is the candidate). Console = SIO1 for TX and RX (pins 112/118), divisor 7: about 111.6 kbaud with a 50 MHz oscillator, not exactly 115200. Nothing is printed before the error task runs, so an early hang is silent |

### Corrections to earlier notes

- **J12**: report 05 argues that IC48 (TSSOP-20 with four capacitors around it) looks like an RS-232 transceiver and that −5.6 V on J12 matches an idle TX line. That makes J12 the **main candidate for the console**, the opposite of our earlier "probably not". Both are deductions; an oscilloscope on J12 during power-on settles it (expect bursts with a bit time near 8.96 µs).
- **Baud rate**: about 111.6 kbaud calculated, 3 % below 115200. A terminal at 115200 usually works but may show occasional wrong characters.
- **IC47**: the photo reading is `EPF6016ATC100-3`. Earlier summaries said EPF6010A.
- **No watchdog**: a CPU that leaves reset badly is not recovered by anything. This is compatible with the dark-panel symptom, not proof of it.
- **SafeRam**: a "flash backup" does not cover it; the EEPROM must be read separately.

## 6. What this adds to the bench plan

1. Video of the panel naming L1-L4; insert a sheet to identify L4.
2. Check the guide-plate (Extended Thickness) sensor and its mechanism before anything about cameras.
3. On a failed start, with the scope: RESET (pin 110, active high) and the four FPGA status/done pins (85, 104, 111, 132), measured on a via or passive part, never on the pin.
4. Scope on J12 at power-on (10x probe, no adapter connected).
5. On Linux, leave `dmesg -w` running for 2 minutes and look for bus resets every ~20 s.
6. Three FireWire outcomes: no enumeration (hardware); enumeration without login (interrupt path / J21); login works (FireWire is fine, the latched error is what the driver trips on).
