# How we solved FireWire Code 10 on the HP Designjet 815mfp (Contex)

*Translated from [docs/pt-BR/firewire-codigo-10-como-resolvemos.md](../pt-BR/firewire-codigo-10-como-resolvemos.md). The Portuguese file is the reference if they differ.*

**Result (15 Dec 2026, 15:19):** Windows XP on the iMac started talking to the scanner over FireWire, after months of "This device cannot start (Code 10)". This page tells how we got there, separating **fact** (measured, read in code or in a log) from **deduction**. Time-stamped details are in the [test log](../pt-BR/hp815mfp-registro-de-testes.md) (Portuguese).

## In one sentence

The scanner **does not answer packets at S400** (400 Mbit/s), although its PHY advertises S400; Windows XP talks to it at S400, and Microsoft's `SidSpeed` setting, which should lower the speed, **only applies to FireWire 800 (1394b) devices**. Changing 4 bytes of `ohci1394.sys` so that `SidSpeed` applies to every device makes XP use S100, and the scanner works.

## The path

### 1. The symptom (Dec 2024 to Dec 2026)
- **Fact:** the scanner appears in Device Manager with the right name ("hp 815 mfp"), but with Code 10, on several PCs, FireWire cards (VIA, Agere, TI), cables and Windows versions (2000, XP, 7). The `sbp2port` event always carries **0x438 / C0000185**.
- **Fact:** the name appears because enumeration reads the scanner's Config ROM, and Windows does that read at **S100** (Microsoft documentation on the legacy bus).

### 2. What Windows does inside (reverse engineering of `sbp2port.sys`)
- **Fact:** 0x438 is the only error point in the LUN start-up. C0000185 only arises when the INQUIRY that Windows sends right after login **gets no answer** ([15-sbp2port-0x438.md](../../research/firewire-2026-12-08/15-sbp2port-0x438.md)).
- **Fact:** through the scanner's serial console (J12) and the registers of the TSB43AA82 chip, **nothing from Windows reached the chip**: not at the login agent, not at any other address, not even corrupted.
- **Fact:** under the same conditions, the iMac's EFI firmware completed the login.

### 3. Linux showed what Windows hid
On a Debian live USB stick, with the FireWire driver in debug mode:
- **Fact:** the scanner's PHY advertises **S400** (self-ID).
- **Fact:** when reading the ROM, Linux tries speeds from the top down: **the S400 read failed 3 out of 3 times** (`evt_missing_ack`) and it settled the scanner at **S200**.
- **Fact:** at S200, Linux did a **complete SBP-2 login**, with INQUIRY, REQUEST SENSE and TEST UNIT READY answered — the first time on any operating system.
- **Strong deduction:** the problem is **speed**: the scanner does not answer at S400, and Windows talks to it at S400.

### 4. Why `SidSpeed` did not help (reverse engineering of XP SP3 `ohci1394.sys`)
- **Fact:** Microsoft created the `SidSpeed` value (KB885222) to lower the FireWire speed. We had already set `SidSpeed=0` (S100), with no effect.
- **Fact (disassembly of versions 5.1.2600.5512 and 5706):** the driver reads `SidSpeed`, but when processing self-IDs it **only changes the speed of nodes that advertise themselves as 1394b** (code 11b). The scanner advertises S400 (10b), so the value was ignored for it ([17-sidspeed-ohci1394-xp.md](../../research/firewire-2026-12-08/17-sidspeed-ohci1394-xp.md)).

### 5. The fix
- Changing 2 bytes (`75 0E` → `90 90`, a conditional jump) makes `SidSpeed` apply to **all** nodes; another 2 bytes fix the file checksum.
- **Fact:** applied on the iMac at 15:16 (with XP shut down, from Linux, with a double copy of the original). At 15:19 XP **communicated with the scanner**; right after, SCANdump read the scanner's memory.
- Public script that applies the fix without distributing any Microsoft file: [tools/xp-ohci1394-s100](../../tools/xp-ohci1394-s100/).

## What was not the cause (ruled out by test)
- Version of `scsiscan.sys` and of the Contex/HP INF (factory driver `ctxhp.inf` installed: same error).
- Scanner cable and port; the controller's 1394a enhancements; gap count; time since bus reset.
- The unstable D8 bit of the borrowed IMDB board (answers "Bontdx" instead of "Contex"): with a correct INQUIRY, XP still showed Code 10.
- Physical DMA of the iMac's controller.

## Still open
- **Why the scanner does not answer at S400** (physical layer of the IMDB FireWire board, 3.3 V supply, or a design trait). The scanner's ROM declares the link at S100, which suggests Contex itself used S100.
- **Windows 2000:** the 2000 `ohci1394.sys` has no `SidSpeed`; the fix needs another approach.
- **Windows 7:** the new driver (`1394ohci.sys`) has no speed setting at all (Microsoft documentation). Windows 7 also ships the old driver ("1394 OHCI Compliant Host Controller (Legacy)"), which probably has the same code as XP — to be confirmed with the file.
- On the same scanner, other faults remained at that time: stitching error (too little light reaching the cameras — later found to be an unplugged lamp harness) and the PPQ-1003D power supply (since replaced by an ATX supply).

## Thanks
pgodfrey (Copytechnet), for the HP80 recovery CDs; Vagner, for the borrowed boards; Graham and everyone who answered on the forums.
