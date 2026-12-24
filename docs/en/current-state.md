# HP 815mfp: current state

*Translated from [docs/pt-BR/estado-atual.md](../pt-BR/estado-atual.md). The Portuguese file is updated first; if they differ, it is the reference. Shorter overview: [status, Dec 2026](hp815mfp-status-2026-12.md).*

## UPDATE — 23 Dec 2026: the scanner works
**Summary: the 815mfp starts, talks to the PC over FireWire and scans through JETimage** (first full scan on 18 Dec, 16:45). What is still missing is image-quality adjustment and the final assembly of the power supply. Time-stamped details are in the [test log](../pt-BR/hp815mfp-registro-de-testes.md).

| Part | State | Label and source |
|---|---|---|
| **FireWire** | Solved. The scanner does not answer at S400; with XP's `ohci1394.sys` changed so that `SidSpeed=0` applies, XP talks at S100 and Code 10 disappears. | FACT, 15 Dec 15:19; [how we solved it](firewire-code-10-how-we-solved-it.md); script [tools/xp-ohci1394-s100](../../tools/xp-ohci1394-s100/) |
| **PC** | iMac with Windows XP SP3 32-bit. | REPORT |
| **Supply** | The original PPQ-1003D is out. With an ATX (12 V only) the scanner started **every time**. A new ATX with active PFC **did not start first time** on 18 Dec. Plan: ATX + LM2596 regulators + 12→24 V converter on an acrylic plate ([drawings v5](../../design/suporte-reguladores/LEIA-ME.md)), not yet built. | REPORT, 18 Dec 12:27; FACT (records of 6 Dec) |
| **Firmware** | Version 079 (package `fw60079-1345`) flashed on 18 Dec. Previous version: Executable 1335. Check the new one on WIDEsystem's Info tab. | REPORT, 18 Dec 14:59 |
| **Parameters (PMB)** | "Erase Parameter Blocks" run on 18 Dec to clear 100-50195 (stitch write failed). The error went away (to be confirmed on the Status tab). Stitching and calibration were erased and must be redone in Scanner Maintenance. Confirm that `backup.pmb` was copied out of TEMP. | REPORT, 18 Dec 15:28 |
| **Lamp** | New; its harness was unplugged on 15 Dec and was reconnected. Hours counter not reset. | REPORT, 15 Dec 16:44 and 19:02 |
| **Cameras** | Light profiles back to ~75% in Test 9. Camera B improved with adjustment; A still has low ends ("dome"). | FACT (Test 9 photos), 18 Dec 13:41 and 14:11 |
| **JETimage** | Works with 3 fixes: JETimage factory settings in the registry, `ifl.dll` with 2 fixes (offsets 71608 and 1ada5) and the COM components re-registered from Program Files. All in `corrigir-tudo-XP.bat`. | FACT, 18 Dec 15:31–16:45; [tools/jetimage-patch](../../tools/jetimage-patch/) |
| **Install from scratch** | The builder [tools/pacote-815mfp](../../tools/pacote-815mfp/) creates the XP package from HP's official recovery (REL24.1), already with the JETimage fix. Not run end to end on a clean XP. | FACT (code), not fully tested |

**First scan (18 Dec 16:45), seen only in a photo of the screen:** vertical misalignment of a few pixels at the seam between the cameras; uneven brightness in the left half; a thin vertical line in the right half (dirt on the glass?); left edge of the sheet cut off. Still to be measured in the TIF file.

**Next steps**
0. Short items from 18 Dec, without an owner so far: confirm that `backup.pmb` was copied out of TEMP (it is the only copy of the old parameters); read the firmware version on WIDEsystem's Info tab; confirm on the Status tab that 100-50195 is gone; fit the RS-232 (DB9) port at the back of the scanner, requested on 16 Dec.
1. Measure the TIF of the 18 Dec scan (offset at the seam, brightness per camera, the line).
2. Adjust camera A's tilt in Test 9, using "Reference Image".
3. Redo stitching and calibration in Scanner Maintenance, with the right sheet for the 815 (do not run Test 11 with the Hawk-Eye sheet).
4. Build regulator board v5 (24 Dec: CPOWER 12→24 V on the chassis, 24 V voltmeter, 188 × 70 plate; [drawings](../../design/suporte-reguladores/LEIA-ME.md)); investigate the start with the PFC supply (reset RC / supervisor).
5. Save the scans to the QNAP (FTP recommended; XP only speaks SMB1).

---

## UPDATE — 14 Dec 2026
- PPQ's SVR1 adjusted: 5 V from 5.48 V down to 5.22 V average, under load. The start-up failure continued.
- With the correct voltages, no rail swap on the supply side makes the scanner start. **Reseating J18 on the main board does.** Suspects: J18's solder joints and contact on the board, and the main board's reset. Details in the test log (14 Dec).
- J18 map: grey = 5 V, brown = 3.3 V, blue = GND, red = 12 V; J18 has no 24 V.

## PAUSE — 10 Dec 2026, 15:51
Rafael paused the project indefinitely. This block summarises where everything stopped. The 7 Dec summary follows as history.

**FireWire**
- FACT: with the iMac and the scanner on the same power strip, there was an SBP-2 LOGIN, TEST UNIT READY, INQUIRY and LOGOUT after command 1Eh. That login was made by the **iMac's firmware during boot**, not by XP (log of 9 Dec, 10:32). The scanner's FireWire side answers correctly.
- FACT: the iMac's XP shows Code 10 with Contex driver 4.4.4.49877. The original PC with Windows 2000 only produces bus resets and no ReadRequest.
- Next step, on return: install WIDEsystem 3.9.1 build 38072 with the "HP Scanner (1394)" driver chosen by hand; test another FireWire card in the original PC; make the SCANdump (2 copies) as soon as the scanner is recognised.

**PPQ-1003D supply**
- Full recap: C44, C49 and C51 at 1200 µF low-ESR, and also the 8th capacitor. The supply still does not start first time.
- REPORT: **Vagner's supply does the same**. DEDUCTION: the cause is probably outside the supply (the start-up load, the test assembly or a trait of the model itself). The technicians consulted say the supplies are fine.
- The FAN4803 is U5. The PPQ-1003 is discontinued; the Jasper CM305-M1230 (LVPS of the Xerox 510DP) has the same voltages, but its pinout is still missing.
- Next step, on return: DSO152 on CN2's 5 V, under load, on a failing attempt, to see whether 5 V never rises, rises and falls, or goes above 5.75 V before falling.

**Reference documents**
- [test log](../pt-BR/hp815mfp-registro-de-testes.md) · [supply: components, purchases and datasheet](../pt-BR/fonte-ppq-lista-componentes.md) · [critical review of the supply](psu-critical-review-2026-12-09.md) · [supply retrospective](psu-retrospective-2026-12-08.md)
- Map, reconstructed schematic and identification sheet: `hardware/maps/fonte/`
- Third-party items (10 Dec): the draft to Henrik had not been sent. **Superseded on 18 Dec:** an e-mail with the solution was sent to Graham, Henrik and Mads. The Flux project was to be cancelled by Rafael by 10 Dec.

---

**Revised: 7 Dec 2026, evening (after the bench closed at ~17:16).**

This part summarises where the repair stood then. It contains no new measurement. Details and sources are in the [test log](../pt-BR/hp815mfp-registro-de-testes.md), the [day summary](hp815mfp-summary-2026-12-07.md) and the [console logs](../../logs/console/).

Labels: **FACT** (read in a log, manual or firmware), **MEASURED** (instrument), **REPORT** (said by Rafael, not checked), **DEDUCTION** (inference), **HYPOTHESIS** (to be tested).

See also: [board inventory](../../hardware/inventario-placas.md), [hypotheses table](hypotheses.md), [index of the 7 Dec tests](../../experiments/2026-12-07/README.md).

## 1. Configuration assembled at the end of the day

| Item | State | Label and source |
|---|---|---|
| Main board | **SUC-RAFA**: SUCF00, REV 00h | FACT, [log 16:48](../../logs/console/2026-12-07-1648-boot-IMDB-rafael-sci3.txt) |
| Firmware | Boot code 0041 (20 Sep 2002), Firmware 0077, Executable 1335 (5 Nov 2007), FPGA code 0021 (29 Aug 2005) | FACT, same log |
| FireWire board | **IMDB-RAFA**: TSB43AA82 revision 4h, screwed and grounded to the chassis | FACT (log) and REPORT (fixing, 17:10) |
| Cameras | Two CBIA (A and B); "CBs found: AB OK" | FACT, log |
| Supply | Original PPQ-1003D | REPORT, log 17:05 |
| Panel | Original, KBD switch 1Bh | FACT, log |
| Configuration DIP switch | 1 ON, 2 OFF, 3 ON, 4 ON, 5 OFF, 6 ON, 7 OFF, 8 OFF = D2h (6 ON selects CBIA) | MEASURED (switch reading) and FACT (log shows SCSI D2h) |
| White background plate | Temporary, from the Contex HD Ultra (6729D812R01) | REPORT |
| Thickness levers | Pushed to Normal (out of Extended Thickness) | REPORT, 15:28 |

### Parameters written to the PMB (SUC-RAFA flash)

| Field | Value | Who wrote it | How to undo (documented only; do not run without Rafael's decision) |
|---|---|---|---|
| Format and values | Format 2, factory default values since boot 6 | The firmware, on its own ("PMB format has changed (3->2)") | Cannot be undone; needs recalibration |
| Halt adjust on error | on | Rafael, 16:00 | `halt adjust off` |
| Trace level sci | 3 | Rafael, ~16:48 | `set trace level sci 0` |
| Write counter | **1017** | — | — |
| Calibration | time stamp −1, invalid profiles | — | Scanner Maintenance |

FACT: the three values above appear in the [16:48 log](../../logs/console/2026-12-07-1648-boot-IMDB-rafael-sci3.txt) ("Halt adjust on error: on (off)", "Trace level sci: 3 (0)", "Write counter: 1017").

### Computers

| Role | Machine | State |
|---|---|---|
| J12 console | Laptop **campvision2**, FTDI adapter with DB9, picocom at 111607 baud; SSH access from the Mac mini | REPORT (log 16:27) |
| FireWire host for the last test | White Core 2 Duo **iMac**, Windows XP SP3 (Boot Camp), Lucent/Agere FireWire ID 5811, WIDEsystem 5.0.1 Build 61487 | REPORT and FACT (kernel.log) |
| Original host | Panel PC **Advantech PPC-153T**, Windows 2000 SP4, VIA VT6306 FireWire card | REPORT |

DEDUCTION: the FireWire cable ended up connected to the iMac. The log does not say whether the panel PC stayed on the same bus.

## 2. Faults at the time

| Fault | What is seen | Label |
|---|---|---|
| FireWire | Windows XP on the iMac: **Code 10**. Event Viewer: source sbp2port, data **C0000185** (STATUS_IO_DEVICE_ERROR). Windows 2000 on the panel PC: "not working properly", code not noted | REPORT (event text did not reach the repository) |
| FireWire, scanner side | With sci=3, no login line. `show scsi status`: "Login node ID: 3Fh" (nobody logged in), error counters at zero | FACT, [log 16:36–17:18](../../logs/console/2026-12-07-1636-1718-console-mudar-trace-arquivo-picocom.txt) |
| Cameras | **ERROR 32-144 / 32-244**: stitching fails. Camera A: 0 wires. Camera B: candidates near pixels 1088–1089 and 1368–1378. The PMB expects ~1250 | FACT, [boot 7](../../logs/console/2026-12-07-boot7-placa-rafa-cameras-ligadas.txt) and [log 16:27](../../logs/console/2026-12-07-1627-show-status-show-trace.txt) |
| Scanner state | With halt adjust on, it stops in **NOT_READY** (mode 03h) after the first error 32 | FACT, log 16:27 |
| Supply start | The PPQ-1003D needs 1 to 4 attempts (reseating J18) to start | MEASURED (count of attempts that day) |

## 3. Findings confirmed on 7 Dec

Only items labelled FACT or MEASURED go here. Deductions are in the next section.

1. FACT: J12 is the console. True RS-232, 111607 baud. Pin 3 = TX, pin 1 = ground, pin 2 = RX.
2. FACT: SUC-VAGNER has FPGA code 0026 and gives ERROR 40-76 with the CBIA cameras, on any camera, port or supply. SUC-RAFA has FPGA code 0021 and loads both cameras.
3. FACT: at boot 6 the firmware rewrote SUC-RAFA's PMB with defaults (format 3 → 2). It was not our command.
4. FACT: the scanner had been in Extended Thickness ("pss EXT_THICK_ON") since boot 1. This suspended the start-up adjustment.
5. FACT: gain adjustment passes ("Adjust OK (BW)" and "(RGB)"). The cameras deliver images.
6. FACT: `halt adjust on` and `set trace level` write to flash. With halt adjust on, the adjustment loop stops at NOT_READY.
7. FACT: IMDB-RAFA is detected (TSB43AA82 4h). The chip answers the CPU bus, writes and rereads the Config ROM, and sees 2 nodes without error.
8. FACT: the Config ROM follows the SBP-2 format (Unit_Spec 0x00609E, Command_Set 0x0104D8, type 06 = scanner, Model_ID 0x25).
9. MEASURED: TSB43AA82 registers at 17:02. Bsy0 = 0 (not "busy"), MAgtVld = 1, MAgtBsy = 0, AgntWr = 0.
10. FACT (project calculation on the log): the CRCs of the root directory, unit directory and text leaves match. The bus info block header CRC was computed as wrong (written EBE1, expected 848B). Limit: the public logs omit the GUID, so that CRC cannot be reproduced from them alone.
11. MEASURED: IMDB-RAFA's +3.3V_A1. Without screws: 3.17–3.30 V (below the Contex range of 3.3 ± 0.1 V). Grounded: 3.20–3.35 V. Multimeter only; fast noise not measured.
12. FACT: IMDB-VAGNER gave "IM board NOT present" (ERROR 60-29/60-32) after touching the cable. REPORT: its connector has verdigris.
13. FACT: the DIP switch is right for CBIA (D2h, position 6 ON).

## 4. What was still deduction or hypothesis

- DEDUCTION: the SBP-2 login does not reach the chip as a valid write. Basis: no AgntWr, no login line with sci=3. Limit: a register snapshot does not prove no write happened, because the firmware clears interrupts.
- HYPOTHESIS: PPQ power/noise, ground, reset, Config ROM CRC, PHY damage, firmware refusing login in NOT_READY, or a Windows-side fault. Full table: [hypotheses](hypotheses.md).
- HYPOTHESIS: camera A out of position or focus, or an unsuitable white plate. Same table.

## 5. Next three tests (as of 7 Dec)

None of them writes to flash. None needs swapping boards with the scanner on.

| # | Test | What it separates | Plan |
|---|---|---|---|
| 1 | **Measurements on the TI chip** (multimeter, IMDB screwed): M1–M6 powered (3.3 V at several points, PWTST 1.8 V, /EN, TPBIAS of both ports with a cable, CPS) and D1–D3 unpowered (R0–R1, TPA/TPB to GND on both IMDBs, connector shield) | Chip's local supply and damage on one PHY port | [chip study, §4](firewire-ti-chip-study.md#4-measurements-on-the-chip-multimeter-scanner-on-imdb-screwed-down) |
| 2 | **Linux on the iMac** (live DVD) with `firewire_sbp2` and `dmesg -wT` logging, and the **J12 console logging at the same time** (sci=3 already on) | Host → chip write fails, scanner answers an SBP-2 error, or login works (Windows problem) | [chip study, §5](firewire-ti-chip-study.md#5-decisive-test-see-the-login-attempt-from-the-computer) and [review, step D](../pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md#etapa-d--observar-o-host-e-o-scanner-na-mesma-tentativa) |
| 3 | **Mechanical check of camera A**, scanner off, without loosening adjustment screws: fixing, guide pins, flat cable, vertical arm, stitch wire, photos of A and B from the same angle | Camera A displaced versus a cause common to both cameras | [camera step-by-step, §2](camera-alignment-step-by-step.md#2-check-without-a-computer-can-be-done-now-scanner-off) |

After these three: decide between the A–B–A supply comparison ([review §5, step C](../pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md#etapa-c--comparação-aba)), a board swap or firmware investigation.

## Evening update, 7 Dec
- Photos of all boards and both cameras in Git (see the day summary, "Evening" section).
- Camera: each camera covers ~640 mm, not 466.7 mm (Tx 36); target 6779D127 does not suit width/centre — see research/noite-2026-12-07/04-cameras-alinhamento.md.
- The supply remained Rafael's main suspect; next test: ripple on the IMDB + FireWire with a supply within range + Linux on the iMac.
