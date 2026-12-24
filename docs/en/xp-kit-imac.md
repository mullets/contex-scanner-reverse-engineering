# Windows XP kit on the white iMac (Boot Camp) for the HP 815mfp (5 Dec 2026)

*Translated from [docs/pt-BR/kit-xp-imac.md](../pt-BR/kit-xp-imac.md).*

> **Update, Dec 2026:** the iMac's XP did show Code 10 too; it was solved by forcing S100 ([how we solved it](firewire-code-10-how-we-solved-it.md)). The iMac is now the scanning station.

Goal: see whether the scanner works on a Texas Instruments FireWire controller (the iMac's) without Code 10. If it works, the iMac becomes the dedicated station that sends files to the QNAP.

## What to install, in order

| # | What | Version | Link | Note |
|---|---|---|---|---|
| 0 | Test on macOS before rebooting into XP | — | `system_profiler SPFireWireDataType` and `ioreg -r -c IOFireWireDevice -l -w0`, 3 times 10 s apart | Shows whether the scanner appears with the right values and whether it disappears and returns every ~20 s. **Correction (report 34):** macOS does not do an SBP-2 login without a driver, so no login in `ioreg` is expected and says nothing. Remove the serial number before sharing the output. |
| 1 | Windows XP with Service Pack 3, 32-bit | SP3 | already installed (check with `winver`) | If still on SP2: install Boot Camp 2.1 **before** SP3 (Apple requirement). |
| 2 | Boot Camp, Windows XP drivers | 2.1 | https://support.apple.com/kb/DL830 | Only if XP lacks a driver. FireWire uses Microsoft's own driver (1394 OHCI) and does not depend on Boot Camp. |
| 3 | Boot Camp, update | 2.2 | https://support.apple.com/en-kz/106439 | Optional; needs 2.1 installed. |
| 4 | Contex **WIDEsystem** | 3.9.1, build 38072 (April 2011) | https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/WIDEsystem391-38072.zip | Page: https://contex.com/support/g600-series/ (lists Windows XP 32-bit). Release notes: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%203.9.1%20Build%2038072.pdf |
| 5 | Scanner driver, chosen by hand | — | Device Manager | See the step-by-step below. |

Older alternative, if 3.9.1 does not install on XP: WIDEsystem 3.6.3, build 26795 (January 2009), from the Tx family page: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/WIDEsystem363-26795.zip

## Corrections from the night of 6 Dec (reports 01, 02 and 03 in research/noite-2026-12-06)

- **Use the .zip.** The .exe links on Contex's pages give error 403; the .zip ones work.
- **Plan B:** WIDEsystem 4.3.1 (build 50307, Jan 2013, still lists XP 32-bit); the driver database shows "HP Scanner (1394)" in `ctxwia.inf` 4.4.0.49877 from 2013, with hardware ID `SBP2\HP______&SCANNER_________&CMDSETID104D8`. Risk: from 4.0 on, Contex warns that unsupported scanners may be refused by the program.
- **Before installing, note the device's hardware IDs** in Device Manager (Properties → Details).
- **Work as Administrator** (in the published XP case, accounts without admin rights prevented installation).
- **Order recommended by HP:** install the software before connecting the scanner.
- **What decides:** the scanner appearing in the list is not enough. The real test is the SBP-2 login (no Code 10 in Device Manager, or `sg_inq` working on Linux; macOS `ioreg` does not show login, see step 0).
- **Extra diagnosis:** `devcon stack` (Microsoft, KB 311272) shows each device's filters and driver, before deleting anything in the registry.
- **Optional test later:** Nextimage 1.7.0 without a key (test mode), only after WIDEsystem sees the scanner.

## Driver step-by-step (method published on Copytechnet for the 815mfp/4200)

Source: https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/99971-how-to-install-an-hp4200-815mfp-scanner-on-windows-7 (written for Windows 7; on XP the menus have similar names).

1. Install WIDEsystem 3.9.1 and restart. If the program opens, close it.
2. Switch on the scanner, wait for boot, connect the FireWire cable to the iMac.
3. Device Manager → "Contex hp815mfp IEEE 1394 SBP2 Device" → Update driver.
4. Choose to install from a specific location → "Don't search, I will choose the driver" (list).
5. Class **Imaging devices** → manufacturer **Contex A/S** → model **HP Scanner (1394)**.
6. Accept the not-recommended / unsigned driver warning.
7. Open WIDEsystem: the scanner should appear.
8. Test scan: WIDEsystem ships WIA drivers; on XP the "Scanner and Camera Wizard" works with CCD scanners (our case).

## What NOT to do on XP

- **Do not** update firmware with Contex packages: the firmware on the G600 page (1.1.1) is another family; ours is 6G_1094 (Tx family).
- **Do not** run calibration or write anything through Scanner Maintenance without the double backup.
- **You may** use WIDEsystem's SCANdump: it saves the scanner's non-volatile memory to a file in the TEMP folder. It serves as a backup of the parameters. Do not publish the file (it may contain the serial number).

## Relevant history
- Code 10 on the PC with a VIA controller; on the iMac (TI) the scanner appears in the list (test log, lines 15 and 17).
- Report on Copytechnet (thread 99935): another owner had a blue screen with the generic SBP-2 driver on XP/Vista/7 before finding the method above.
