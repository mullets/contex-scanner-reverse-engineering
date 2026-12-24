# HP Designjet 815mfp scanner: status, December 2026

**Short version: the scanner works.** It starts reliably on a PC ATX supply, talks to Windows XP over FireWire, and scans end to end with JETimage (first full scan: 18 Dec 2026, 16:45). What is left is image quality and tidying up the power supply. Detailed, time-stamped notes are in Portuguese: [test log](../pt-BR/hp815mfp-registro-de-testes.md) and [current state](../pt-BR/estado-atual.md).

Labels: **FACT** (log, manual, code), **MEASURED**, **REPORTED** (owner saw it), **DEDUCTION**.

## What fixed what

| Problem | Cause | Fix | Label |
|---|---|---|---|
| FireWire **Code 10** on every PC, card, cable and Windows version (event 0x438 / C0000185) | The scanner does **not answer S400 packets**, although its PHY advertises S400. Windows' `SidSpeed` setting, which should slow the bus down, only applies to 1394b devices in the XP driver. | Patch 4 bytes of a **copy** of XP's `ohci1394.sys` so `SidSpeed=0` (S100) applies to every device; Windows then talks at S100 and the scanner works. Script (no Microsoft file distributed): [tools/xp-ohci1394-s100](../../tools/xp-ohci1394-s100/). Full story (PT): [como resolvemos](../pt-BR/firewire-codigo-10-como-resolvemos.md). | FACT, 15 Dec |
| Flat, dark light profiles; stitching failed | The new lamp's harness was **unplugged**. | Plugged back in. Lamp hours counter was never reset. | REPORTED, 15 Dec |
| Hard starts with the original Mean Well PPQ-1003D | Not isolated; a second PPQ behaved the same. | PPQ removed. A PC ATX supply (12 V only) starts the scanner every time. Final board planned: ATX → CPOWER 12→24 V converter + LM2596 modules for 12 / 5.3 / 3.3 V, same JST VH output connectors as the PPQ ([drawings](../../design/suporte-reguladores/LEIA-ME.md), not built yet). A new ATX with active PFC did **not** start on the first try (18 Dec): open. | REPORTED |
| Error **100-50195** "stitch write failed" | Manual: firmware-related range 50-100…50-217. | Firmware 079 flashed (did not clear it), then **Erase Parameter Blocks** in CtxPrgm cleared it. Stitching and calibration must now be redone. | REPORTED, 18 Dec |
| **JETimage 6.2.10 crashes** on start (`ifl.dll` 1.0.0.5, offset 0x71608, then 0x1ada5, then `msvcr100` `abort()`) | (1) The JETimage COM components were registered from a stray copy of the program on the Desktop. (2) The printer settings key (`Software\Ctx\Ji\Appl\Printers`, value "DeviceMode") was missing, and `ifl.dll` reads a NULL string in two places when it is. | Re-register the COM components from Program Files; import the factory JETimage settings (taken from the HP recovery image's `scanneruser`); two small guards in `ifl.dll`. All in one script: [tools/jetimage-patch](../../tools/jetimage-patch/). | FACT (disassembly, Dr. Watson log), 18 Dec |

## Installing from scratch

[tools/pacote-815mfp](../../tools/pacote-815mfp/) builds the XP install folder from HP's own recovery download (REL24.1): scanner driver `ctxhp.inf` "hp 815 mfp (1394)", JETimage, WIDEsystem 3.3.6, Scanner Maintenance, SCANtest6, Visual C++ runtimes, the S100 FireWire fix and the JETimage fix. Not yet run end to end on a clean XP.

## Open items

1. Measure the first scan (TIF): a few pixels of vertical offset at the camera seam, uneven brightness in camera A, a thin vertical line in camera B (dirt on the glass?).
2. Camera A tilt (Test 9 still shows a "dome" with low ends).
3. Redo stitching and calibration in Scanner Maintenance with the correct 815 target.
4. Build the regulator board; explain the failed first start with the PFC supply.
5. Network: XP only speaks SMB1; plan is FTP to the NAS.

If you own an 815mfp / Designjet 4200 with the same Code 10, the S100 fix is the part most likely to help you.
