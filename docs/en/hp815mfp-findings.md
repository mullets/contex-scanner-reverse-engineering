# HP Designjet 815mfp scanner: findings


> Updated by [hp815mfp-updates-2026-12-05.md](hp815mfp-updates-2026-12-05.md): J12 is now the main console candidate, SafeRam is an I2C EEPROM, the factory model is Contex GB67M, panel LEDs are named L1-L4.
Labels: FACT, MEASURED, REPORTED, DEDUCTION, UNVERIFIED (see the README). Annotated photos are in [hardware/maps](../../hardware/maps/).

## 1. Hardware

| Item | Value | Label |
|---|---|---|
| Main board | `SUCF01` sticker on the APEX: variant F, revision 01 | FACT (photo) |
| CPU | IC2, Intel 386EX, 25 MHz part, X1 oscillator 50 MHz (CLK2) | FACT (photo, datasheet) |
| FPGAs | IC47 Altera FLEX EPF6016ATC100-3; IC69 Altera APEX EP20K200E. Both are reloaded at every boot. IC4, IC36 are other Altera logic | FACT |
| Flash / RAM | IC5 AMD flash (firmware, parameters, boot block); IC6, IC7 ST M68AW511A RAM | FACT |
| Cameras | 2 CBE camera boards on J13/J14 (J15/J16 empty). Which header is camera A or B is not documented | FACT / UNVERIFIED mapping |
| Interface board | IMDB01 on J21: TI TSB43AA82 FireWire controller, 3.3 V from the PSU via J2 | FACT |
| Panel | J5, 26 pins | FACT |
| Power supply | Mean Well **PPQ-1003D**: +3.3 V 10 A, +5 V 10 A, +12 V 2 A, +24 V 0.3 A; controller FAN4803CP-2 | FACT (label, datasheet) |
| Power connector | J18 (Molex Mini-Fit 2x4) | FACT |
| Switches | SW1/SW2 are unpopulated pads. Scanner-ID DIP and SW7 (boot mode) exist | FACT |
| Reset generator | Unknown (IC57, IC12, IC73, IC48 are unread/unmarked) | UNVERIFIED |

## 2. Power

Datasheet (Mean Well PPQ-1003D): minimum load 2 A on 5 V and 0.2 A on 12 V; only 3.3 V and 5 V are adjustable; total tolerance on 5 V is ±3 %; start-up 800 ms; rise time 50 ms; 50 A cold inrush; over-voltage protection on the two main channels latches until AC is cycled; no power-good signal exists. (FACT)

Measured on the board with the original PSU, good start, 4 Dec 2026 (MEASURED): 12V_CAM 12.19 V, 5V_CAM 5.27 V, +3 3.23 V, +5 5.03 V, APEX_SUP 1.79 V. All inside the manual's limits.

- Hard start = original PSU: with a PC ATX supply the scanner starts first time. MEASURED, n=1 per condition. That the original PSU is the cause is a strong DEDUCTION; the mechanism is not known.
- On a failed start +5 read 4.95 V; on a good start 5.1 V. The ATX runs the board at +5 = 4.65 V and still starts. So a simple "5 V threshold" explanation is **weakened**. Remaining candidates: rail ramp/sequence, J18 contact resistance, another rail moving with the trim-pot, transient sag. (DEDUCTION)
- The ATX is not a final fix: 5V_CAM 4.98 V and +5 4.65 V are below the manual's limits and it has no adjustment. (MEASURED)
- The drop from 5V_CAM to +5 (0.24 V on the PPQ, 0.33 V on the ATX) is probably not a series diode. The element is unidentified. (DEDUCTION)
- Reseating J18 several times is needed to get the panel to start with the PPQ. This points at J18 contacts or the PPQ output stage. (REPORTED symptom; cause UNVERIFIED)

## 3. Panel LEDs and errors

Manual table 7.3.1 (FACT, manual p.147-148): *Diagnostic* blinking with **Wait** 1-4x means camera A-D correction failed (errors 30-140..143). With **Ready** 1x = SUC, 2x = CBE/CBF, 3x = invalid scanner ID, 4x = IMB/IMD, 5x = smart card. All three LEDs blinking together = Boot Mode (SW7).

- 30-141 is a light-profile failure: more than 200 consecutive or 1500 total pixels not reaching white. Causes listed by the manual: dirty glass or white background, vertical position/alignment, lamp not lighting, corrupted basic calibration, defective CBE board.
- **Open**: whether the owner's unit blinks Ready or Wait 2x. This decides between "camera board / FPGA" (Ready 2x, errors 40-xx) and "light profile" (Wait 2x, 30-141). A scan-dump showed 30-141 (camera B), which would give Wait 2x. (UNVERIFIED)
- Without the interface board the panel shows Ready 4x; with it re-seated it returns to 2x. (MEASURED)
- In the firmware the LED shows only the *class* of the last error, not the camera. Removing a camera cable does not change the blink code. (FACT, firmware)

## 4. FireWire

- Windows enumerates the device ("HP Scanner 1394" / "Contex IEEE1394 SBP-2") but reports **Code 10** on 3 PCs, 2 interface boards, 2 ports, 2 cables, also in boot mode. The interface LED D4 blinks. (MEASURED/REPORTED)
- Expected config ROM values from the firmware: vendor `0x0008C3`, Unit_Spec `0x609E`, SW_Version `0x010483`, Cmd_Set `0x0104D8`, S100 speed. The board-ID port read by the firmware is `0x17FC` (IMDB identifies as `0x402`). (FACT, firmware)
- Windows reading the device name does **not** prove the interface board is healthy. macOS shows enumeration and the SBP-2 LUN (login) but not SCSI INQUIRY. Linux (`firewire-core`, `sbp2`: `config_rom`, `dmesg`, `lsscsi`) decides whether login works. (DEDUCTION)
- Contex WIDEsystem 5.0.1 is the last version that declares Windows XP; Windows 2000 is not listed in any version. (FACT)

## 5. Serial debug console (firmware)

- Console on a 386EX serial port at 115200 8N1. **SIO1** (0xF8F8: TXD1 pin 112, RXD1 pin 118) is what the code initialises first; SIO0 (0xF4F8, pins 129/131) is also to be probed. Which one is on a header is **UNVERIFIED**. (FACT for the code; the physical connector is not found)
- J12 (3 pins, no cable) read 0 V, 0 V and −5.6 V with the scanner on. A negative level suggests an RS-232 driver or a negative rail. J12 is probably not the console. Never connect a USB-serial RX or an ESP32 to a pin at −5.6 V. (MEASURED / DEDUCTION)
- The console has 164 commands (`hello` lists them). Unknown commands answer `Ha!`. Useful read-only ones: `show status`, `show errors`, `show error list`, `selftest`, `test im`, `read scanner type`, `show saferam`, `show keys`, `fantest`. **Destructive**: erase parameter blocks, delete saferam, store calibration, set sn, boot mode, out reg. Full list in [analysis/pt-BR-raw/console.md](../../analysis/pt-BR-raw/console.md).

## 6. Boot sequence (from firmware, printed on the console)

1 monitor sets up the CPU and serial → 2 `Starting exe...` → 3 `OS started` → 4 error and LED tasks → 5 `ini Reading SafeRam.` → 6 identifies board, switches, smart card, model → 7 `IMDB board with IEEE1394 present` or `IM board NOT present` → 8 paper-path and flash ID → 9 register test and panel read → 10 `Loading FPGA 6k/20k/CB... OK` → 11 memory tests (double buffer, tables, line RAM) → 12 lamp/motor board → 13 `sci initializing... done` → 14 `pkb initializing...`. **The panel is only updated at step 14**, so a dark panel does not say where the boot stopped. Last console line does. (FACT)

## 7. Firmware package 1094

- `fw60060-1094.exe` unpacks to `6G_1094.fir`, `CtxPrgm.exe`, seven FPGA images and `sixth.tbl`. The firmware covers the 815mfp (ID `1B`). (FACT)
- Error table: 246 entries of 20 bytes (details in [analysis/pt-BR-raw/erros.md](../../analysis/pt-BR-raw/erros.md)). Unit prefixes: 50 = SU (scan unit/FPGA/flash), 60 = IM (interface), 40 = CB (cameras), 70 = motor/lamp/fan, 30/32 = correction/stitch (DEDUCTION on meaning).
- The boot block lives in a separate flash sector (about 0x1D0000-0x1FFFFF) and is **not** in the package. A dead boot block needs an external programmer on IC5; rebuilding it without a dump is not feasible. (FACT / DEDUCTION)
- The firmware accepts READ BUFFER without limit over SCSI/SBP-2. Not tested on hardware. (FACT in code, UNVERIFIED in practice)

## 8. Never do without a double backup

Erase Parameter Blocks / profiles, delete saferam, store calibration, set serial number, boot mode or firmware write, `out reg`, changing the Scanner-ID DIP (erases stitching/calibration), swapping cameras between slots.
