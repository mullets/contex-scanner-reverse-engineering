# Plan — (A) factory driver stack on the iMac's XP and (B) recovery of the panel PC (15 Dec 2026)

*Translated from [docs/pt-BR/roteiro-kit-fabrica-xp-e-recovery-painel.md](../pt-BR/roteiro-kit-fabrica-xp-e-recovery-painel.md).*

> **Update, Dec 2026:** the factory stack alone did not cure Code 10; the cause was the FireWire speed ([how we solved it](firewire-code-10-how-we-solved-it.md)).

Rules: double backup before writing; no firmware; scanner always switched on **after** the PC; J12 console logging (sci=3) in every test; no network/internet on the panel PC.

## A. iMac XP with the factory stack (ctxhp.inf + CtxScsi.dll + Win2000 scsiscan.sys)
Kit on the Mac mini: `Downloads/Kiran Otter - software 815mfp/kit-fabrica-xp/` (taken from the HP 24.1 image; check SHA256.txt). Take it to XP on a USB stick.
| File | SHA-256 (start) | Origin |
|---|---|---|
| ctxhp.inf | f96922928d2c | C:\WINDOWS\INF of image 24.1 |
| CtxScsi.dll | 8fe294fd85a9 | Build 56424 (Feb 2014) |
| scsiscan.sys | 014a8801a6ff | 5.00.2195.1 (Win2000), same as in WIDEsystem 3.9.1 |

### A1. Backup (2 copies: USB stick + Mac)
1. Create a restore point: Start → Programs → Accessories → System Tools → System Restore.
2. Copy: `C:\WINDOWS\system32\drivers\scsiscan.sys`, `C:\WINDOWS\system32\dllcache\scsiscan.sys`, `C:\WINDOWS\setupapi.log`, and the `C:\WINDOWS\inf\oem*.inf` files containing "Contex" (Start → Search, text "CmdSetId104d8").
3. Export in regedit: `HKLM\SYSTEM\CurrentControlSet\Enum\SBP2` and `...\Control\Class\{6BDD1FC6-810F-11D0-BEC7-08002BE2092F}`.
4. Note the current scsiscan.sys version (right click → Properties → Version).

### A2. Install
1. FireWire cable **disconnected**. Device Manager → View → Show hidden → under "Imaging devices" and the scanner's SBP2 item: **Uninstall**.
2. Copy `CtxScsi.dll` to `C:\WINDOWS\system32\`.
3. Replace scsiscan.sys: first in `C:\WINDOWS\system32\dllcache\`, then in `C:\WINDOWS\system32\drivers\`. If Windows File Protection warns and asks for the CD, click **Cancel** and confirm **Yes** (keep the files).
4. Restart XP. Check that `drivers\scsiscan.sys` is version 5.00.2195.1.
5. Scanner console logging. **Switch on the PC, wait for Windows to load, connect the cable/scanner.**
6. When the wizard asks for a driver: "Install from a specific location" → "Don't search" → "Have Disk" → kit folder → choose **"hp 815 mfp (1394)"**. If Windows already bound another driver, do it in Device Manager: Update driver → same path.

### A3. Note
- Device Manager: code (10 or OK), Driver tab → Details (file list).
- Console: any `pfi1 SBP LOGIN` / `MANAGEMENT_REQ` line?
- Event Viewer (System): sbp2port/scsiscan errors and the data bytes.
- End of `C:\WINDOWS\setupapi.log`.
- If it is OK: open WIDEsystem; **first thing = SCANdump (2 copies)**, before any scan.

### A4. Undo
Put back scsiscan.sys from the backup (dllcache and drivers), delete the copied CtxScsi.dll, uninstall the device, restart and reinstall ctxwia.inf 4.4.4 through "Have Disk". Or use the restore point.

## B. Recovery of the panel PC (Advantech PPC-153T) with HP80_CD1/CD2
The CDs are a **Norton Ghost** image (Dec 2007, Windows 2000) with a boot floppy. The image contains firmware **6G_1335.fir** (the same Executable 1335 the scanner already runs) and 6G_0621.fir. **Do not accept any firmware update the software offers.**
Note: the panel today is already a Win2000 SP4 "System Version 8.0" restored with these CDs and, on 9 Dec, it also did not log in. The recovery gives a clean starting point; on its own it should not cure Code 10.

### B1. Double backup of the current disk (mandatory; Ghost may wipe the whole disk)
1. Shut down, remove the panel's 2.5" IDE disk. USB → 2.5" IDE (44-pin) adapter, bought in Brazil.
2. On the Mac: `diskutil list` (find the disk, e.g. /dev/disk6) → `sudo dd if=/dev/rdisk6 of=~/Downloads/painel-hdd.img bs=1m` → `shasum -a 256 painel-hdd.img`.
3. Second copy on the QNAP, check the same hash. Only then continue.
4. Put the disk back in the panel.

### B2. Burn the CDs
- ISOs on the Mac mini: `Downloads/Kiran Otter - software 815mfp/HP80 recuperacao 815mfp/`. CD1 is 735,238,144 bytes: use an **80 min/700 MB CD-R**.
- Mac with a burner: Finder → right click on the ISO → "Burn Disk Image" (or `hdiutil burn HP80_CD1.iso`). Without a burner: burn on a Windows PC (ImgBurn) or use a USB burner.
- Check the burned CDs (Finder mounts them; same size).

### B3. Restore
1. FireWire cable **disconnected** from the panel; no network.
2. BIOS (Del at start-up): CD-ROM first in boot order. If it asks for a BIOS password, stop and note it (HP c00046654).
3. Boot from CD1. Follow the Ghost screens; switch to CD2 when asked. Do not interrupt.
4. When done, remove the CD and restart. Note everything that appears (versions, messages).

### B4. First use
1. Without the scanner: note "System Version", software version (WIDEsystem/JETimage), Contex driver in Device Manager.
2. Look in the software for any automatic firmware update option and leave it off.
3. Console logging; switch on the panel, wait for Windows; then switch on the scanner and connect the cable.
4. Note as in A3 (code, console login, events).
