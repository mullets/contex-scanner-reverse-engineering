Versão em português (principal): [10-firewire-codigo10.md](10-firewire-codigo10.md)

## Resumo (pt-BR)

- **FATO, o mais importante:** a Contex lista a família GB67D (Cougar 36 = Vidar Atlas 36, Chameleon 36, Tx, Sx, XL) como "descontinuada e sem suporte". O último pacote para ela é o **WIDEsystem 3.6.3 build 26795 (jan/2009)**, só para **Windows de 32 bits: 2000, XP, Server 2003 e Vista**. O Windows 7 não aparece na lista. A família irmã G600 recebeu o 3.9.1 com Windows 7, mas a GB67D não. O WIDEsystem atual (5.3.4, de 2017, ou o 7.x) não traz nenhum Cougar ou Chameleon na lista de scanners suportados.
- **FATO:** o driver Contex (`ctxwia.inf`) reconhece o scanner por IDs que contêm o texto da Config ROM: `SBP2\CONTEX__&SCANNER_00______&CMDSETID104D8`, `...SCANNER_BOOT...` e `SBP2\WFS_____&SCANNER...`. São os textos-padrão do firmware ("Contex", "Scanner 00", Command_Set 0x0104D8). **Dedução:** se a unidade HP anunciar "hp"/"815mfp", o INF da Contex não casa com ela, e quem instala é o INF do software HP 3.0.1. Ter os dois pacotes instalados cria dois candidatos para o mesmo aparelho. Vale conferir em Detalhes → IDs de hardware qual texto aparece e qual INF foi usado.
- **FATO (Microsoft):** o Código 10 quer dizer que um driver *foi carregado e falhou ao iniciar*. Driver ausente dá Código 28. A receita da Contex ("ícone amarelo porque conectou antes de instalar") é para o caso de driver ausente. Por isso pode não ser a mesma falha.
- **FATO (KB 894480):** no XP SP1/SP2, aparelhos 1394 podem dar Código 10 ao ligar o PC, quando há um *bus reset* durante a enumeração. A correção é o `sbp2port.sys` 5.1.2600.2650. **Dedução:** o firmware do scanner provoca um bus reset a cada ~20 s quando não recebe comandos, o que combina com esse mecanismo. Há também a KB 319274 (Win2000: Código 10 ao conectar com o PC já ligado; corrigida no `ohci1394.sys` 5.0.2195.5032) e a KB 303382 (o `sbp2port` do Win2000 não tem Unsolicited Status Register).
- **FATO (data manual TI SGLS221, §14.2):** o TSB43AA82A pede **VCC de 3,0 a 3,6 V** (nominal 3,3 V), /RESET em nível baixo por **≥ 2 ms** depois de ligar, e cristal de 24,576 MHz com ±100 ppm no total (recomenda-se cristal de ±30 ppm). Os **2,9 V já medidos ficam abaixo do mínimo**. Ainda não se sabe se esse valor chega ao chip na placa IMDB.
- **FATO:** a TI marca o TSB43AA82A como **obsoleto**. A única errata (SLLZ012) é um travamento do PHY que causa uma *tempestade de bus resets* e derruba o barramento. Isso não combina com uma ROM que é lida normalmente.
- **FATO:** o Linux (`firewire-sbp2`, kernel atual) se liga a qualquer unidade com Unit_Spec 0x609E / SW 0x010483, que é o que este scanner anuncia. Ou seja, o Linux tenta o login sem precisar de driver de fabricante, o que serve de teste. O SANE não tem backend para Contex, Vidar ou HP Designjet.
- **FATO:** no Mac, a Contex teve driver próprio (`ContexSBP2.kext`, dentro do WIDEcapture 2.0 para Photoshop 7), só para **PowerPC com OS X 10.2.8 a 10.4**. O macOS 26 (Tahoe) removeu o FireWire. O último que ainda tem é o macOS 15.
- **FATO (notas do Scanner Maintenance):** a versão 2.1.2 corrigiu "o scanner não era detectado depois de *Erase Parameter Block*". A versão listada para a GB67D é a 2.1 build 3185, anterior a essa correção. Para o erro 30, um guia Contex de família irmã aponta, nesta ordem: vidro ou fundo branco sujos, posição vertical da câmera, lâmpada apagada, calibração básica corrompida (Erase Parameter Blocks) e placa CBx.

---

Labels used below: **FACT** = read on the fetched page or document. **REPORT** = forum or user anecdote, read on the page. **UNVERIFIED** = search snippet only, or my own deduction (marked "deduction").

Scope: only Fault 2 (FireWire Code 10) and the camera/profile error. Items the brief lists as known are not repeated. Where an item was already in the repo (`research/psu/10-firewire-and-supply-noise.md`, `analysis/links/03-firewire-imdb-sbp2.md`), I only cross-reference it.

## Fault 1: PSU start

Out of scope for this report. One cross-link only: the TSB43AA82A minimum supply of 3.0 V (Fault 2, section 2.5) means the owner's 2.9 V reading on the 3.3 V rail is below the chip's recommended range, *if* that rail feeds the IMDB board without further regulation (deduction; the board's local supply path is not documented).

## Fault 2: FireWire Code 10

### 2.1 Contex support status for this exact family (new)

- **FACT.** The Contex "XL & TX Series" support page lists, under "These models are discontinued and no longer supported": Contex COUGAR 36 / Vidar Atlas 36 (GB67D), CHAMELEON 36 (GD67D), COUGAR/CHAMELEON 25, Tx 36, Sx 25, Tx 40, XL 42/54 and the Premier models. The page offers firmware "Version 60 Build 1094", Scanner Maintenance 2.1 build 3185 (Oct 2005) and **WIDEsystem 3.6.3 build 26795 (Jan 2009)**. Operating systems: "Windows 32-bit only: Windows Vista, Windows XP, Windows Server 2003, Windows 2000". Mac: "Power PC Macintosh: 10.2.8, 10.3, 10.4 (Firewire Only)". https://contex.com/support/xl-tx-series/
- **FACT.** For comparison, the sibling G600 series (GU67D etc.) page gives WIDEsystem 3.9.1 (Apr 2011) and lists Windows 7 32/64-bit, Vista and XP. https://contex.com/support/g600-series/
- **UNVERIFIED (deduction).** Contex never published Windows 7 or 64-bit support for the GB67D family. Tests on Windows 7/10 PCs therefore run outside anything the vendor validated, even before the 1394 stack change. The original Windows 2000 PC is the only fully supported host in the owner's set.
- **FACT.** Firmware "Version 60 Build 1094" on that page matches the unit's firmware 6G_1094 (the repo already uses this name). So the unit runs the last public firmware for the family. https://contex.com/support/xl-tx-series/
- **FACT.** The WIDEsystem 5.3.4 release notes list supported scanners (IQ, SD, HD, HD Ultra, CG...). No Cougar, Chameleon, G600 or other GB67x model is on the list. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%205.3.4%20Build%2075330.pdf
- **FACT.** The same notes, change 23294 in version 4.0: "Unsupported scanners will not be recognized by the software". So installing any WIDEsystem from 4.0 onward on the panel PC may not help this scanner. Source as above.

### 2.2 WIDEsystem release notes: what they say about FireWire/drivers

I read the release notes for 3.2.4 (which carries the history back to 2.0), 3.8.0, 5.0.1 ("Final XP Edition") and 5.3.4.

- **FACT.** No entry in any of them mentions FireWire, IEEE 1394, SBP-2 or IMDB. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%203.2.4%20Build%203129.pdf
- **FACT.** 3.2.4 runs on Windows 2000, XP and Server 2003. Its drivers are STI/WIA-compliant. Source as above.
- **FACT.** Driver-related entries that matter here (same document): 126 (3.0) "Firmware download ... prevents potential Windows deadlocks!"; 249 (3.1) "driver is made robust, towards scanner reboots when the scanner is use by an application. WinXP and Win Me only"; 251 (3.2) "handles critical situations around scanner reboots (eg. after leaving standby mode)"; 313 (3.4) "We now handle PC standby/hibernate situations".
- **FACT.** 3.8.0 lists XP, Server 2003 and Vista. Windows 2000 is gone. 3.4.7 adds "Verying that OS is the correct match for the scanner" (11893). https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%203.8.0%20Build%2030112.pdf
- **UNVERIFIED (deduction).** Entries 249 and 251 show that early Contex drivers on Windows 2000 were fragile when the scanner rebooted under them. That can include a firmware-initiated chip re-init and bus reset. I found nothing more specific.

### 2.3 How Windows names this device, and the Contex INF (new)

- **FACT (Microsoft).** For a device on the SBP-2 port driver, Windows builds the hardware/compatible IDs `SBP2\VendorName&ModelName&CmdSetIdn`, `SBP2\Gen`, `Gen` and `SBP2\n&d`. Device type 6 maps to `GenScanner`. On the 1394 bus the IDs are `1394\VendorName&ModelName` and `1394\UnitSpecId&UnitSwVersion`. https://learn.microsoft.com/en-us/windows-hardware/drivers/install/identifiers-for-1394-devices
- **FACT.** A driver database lists the Contex "1394 Scanner" under `SBP2\CONTEX__&SCANNER_00______&CMDSETID104D8`, INF `ctxwia.inf`, version 4.4.0.49877 (2 Jan 2013). https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/1394-scanner/
- **FACT.** The same database lists, also under `ctxwia.inf`, "Scanner in Boot Mode": `SBP2\CONTEX__&SCANNER_BOOT____&CMDSETID104D8`, `1394\CONTEX__&SCANNER_BOOT____&CMDSETID104D8`, the blank-string forms `SBP2\&&CMDSETID104D8` / `1394\&&CMDSETID104D8`, and USB `VID_0CEF&PID_0000`. https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/scanner-in-boot-mode/
- **FACT.** It also lists "Wide Format Scanner": `SBP2\WFS_____&SCANNER_________&CMDSETID104D8`, USB `VID_0CEF&PID_0055`. https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/wide-format-scanner/
- **UNVERIFIED (deduction).** These strings match the firmware analysis in `analysis/links/03-firewire-imdb-sbp2.md` §3: default vendor leaf "Contex  ", default model leaf "Scanner 00      ", Command_Set 0x0104D8, overwritten from the model table. So:
  1. A Contex driver binds by the vendor/model *text*. An HP-badged unit whose ROM says something like "hp"/"815mfp" will not match these IDs (except the blank-string form, if the strings were empty). It must be bound by an INF from the HP 3.0.1 package.
  2. With HP 3.0.1 and WIDEsystem both installed, two INFs can claim the device, via the HP-specific ID and the generic `GenScanner`/`SBP2\&&...` forms. Windows ranks hardware-ID matches above compatible-ID matches, which is general Windows behaviour I did not re-read here. Which one wins depends on what the HP INF lists.
  3. The Device Manager **Details → Hardware Ids** and **Driver details** (which .sys files) of the yellow-bang node tell (a) which strings the ROM really announces and (b) which package owns the device. If the strings read `CONTEX__&SCANNER_00`, the model table/smart card was not applied. That would fit the earlier copytechnet remark that the smart card supplies the model designation (already in the repo).
- **FACT (Microsoft).** Code 28 = "The drivers for this device are not installed". https://learn.microsoft.com/en-us/windows-hardware/drivers/install/cm-prob-failed-install . Code 10 = a driver in the stack failed start (already in the repo, `research/psu/10`, §3.1).
- **UNVERIFIED (deduction).** The Contex guide's "yellow icon, no functional drivers" case (known) is the Code 28 situation. The owner sees Code 10, so a driver *was* bound and failed to start. Removing and reinstalling (the Contex remedy) may still help if the wrong package's driver is bound, but it does not address a login failure.

### 2.4 Microsoft KBs that produce Code 10 on 1394/SBP-2 (new)

- **FACT.** KB 894480: "A code 10 error occurs in Device Manager when you restart a Windows XP-based computer that is connected to an external 1394 device". Some 1394 devices are not enumerated correctly at startup. The problem "occurs when the IEEE 1394 bus is reset". Fixed by hotfix `sbp2port.sys` 5.1.2600.2650 (8 Apr 2005), for XP SP1/SP2. https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/894/480.HTM
- **UNVERIFIED (deduction).** The firmware analysis (repo, §4.2) says the scanner re-initialises the chip and forces a bus reset about every 20 s while no command ORB arrives. A host driver that is sensitive to resets during start (the KB 894480 class of bug) would then fail repeatedly. It only applies to XP. Any XP test machine should have SP3 or this hotfix.
- **FACT.** KB 319274 (Windows 2000): "A 1394 device does not start if you plug in device after the computer starts". Device Manager shows code 10 "(failed start)", more likely after repeated plugging. Cause: `Ohci1394.sys` "does not correctly allocate requested Isoch resources". Fix: `Ohci1394.sys` 5.0.2195.5032 (6 Mar 2002). https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/319/274.HTM
- **UNVERIFIED (deduction).** The scanner is asynchronous-only (the TSB43AA82A link "does not support isochronous service", data manual §5), so the isoch-allocation cause probably does not apply. But "plug in after boot, Code 10" is exactly the Windows 2000 scenario. Check the `ohci1394.sys` version on the panel PC and test with the scanner powered *before* Windows boots (Contex's own guide says: turn on the PC, and when Windows is loaded, turn on the scanner; https://contex.com/wp-content/uploads/2018/06/Opguide_WFS_600-Ge-28feb_2007.pdf).
- **FACT.** KB 303382: Windows 2000 `Sbp2port.sys` does not support the SBP-2 Unsolicited Status Register (SP1/SP2 confirmed). Device firmware must work around it. https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/303/382.HTM
- **FACT.** KB 329847: Windows 2000 `Sbp2port.sys` mishandles storage devices removed during S1/S3. Fixed in SP4 (`sbp2port.sys` 5.0.2195.6103). Not Code 10, but SP4 is a baseline worth checking. https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/329/847.HTM
- **FACT.** KB 811048 (XP): SBP-2 devices not connected after restart; fix in `1394bus.sys`, included in XP SP2. https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/811/048.HTM
- **FACT.** KB 233307 (Windows 2000 general 1394 troubleshooting): only OHCI controllers work natively; loopback cabling causes bus-reset storms; "Device appears, then disappears" is usually the device's own power management. https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/233/307.HTM
- **FACT.** For Windows 8/8.1 Microsoft supplies `1394_ohci_legacydriver.msi`, because 1394bus.sys/ohci1394.sys were removed. Steps: install the MSI, install `Legacy1394.inf`, then in Device Manager pick "Generic 1394 OHCI compliant host controller (Legacy)". https://support.microsoft.com/en-us/kb/2970191
- **REPORT.** The same legacy MSI made a Hasselblad Flextight (FireWire) work on Windows 10 Pro with a TI-chipset card. The author warns against USB-to-FireWire adapters. https://richardman.photo/2020/05/using-hasselblad-flextight-scanners-on-windows-10/

### 2.5 TSB43AA82A (iSphynx II): supply, clock, reset, errata, status (new values)

Source for the first five items: TI, *TSB43AA82A-EP Data Manual*, SGLS221, Dec 2003 (the -EP variant; same core). https://datasheet.octopart.com/V62/04650-01XE-Texas-Instruments-datasheet-11551861.pdf

- **FACT.** §14.2 Recommended Operating Conditions: supply voltage VCC **3 / 3.3 / 3.6 V** (min/nom/max). Absolute maximum VDD −0.3 V to 4 V (§14.1).
- **FACT.** §14.2: "Power-up reset time, tpu, XRESETP input: **2 ms** min". XRESETP VIH = 0.6 × VDD, VIL = 0.3 × VDD.
- **FACT.** Pin table (XI/XO): "a 24.576-MHz parallel resonant fundamental mode crystal". §12.2: total variation must stay below ±100 ppm; a ±30 ppm crystal is recommended; the TI EVM uses a crystal specified for 20 pF load.
- **FACT.** TPBIAS 1.86 V nominal, each used port decoupled with 1.0 µF. FILTER0/1 needs one 0.1 µF ±10 % capacitor for the PLL.
- **FACT.** §5: the link core "does not support isochronous service".
- **UNVERIFIED (deduction).** The owner's 2.9 V reading is 0.1 V under VCC min. Out-of-range operation can make the chip run but misbehave. No TI document says *how* it fails at 2.9 V. A 2.9 V rail also changes the XRESETP threshold (0.6 × VDD ≈ 1.74 V) and slows any RC reset. The repo's `research/psu/10` already covers the rest of the noise/reset argument.
- **FACT.** TI product page: TSB43AA82A status **OBSOLETE**; 144-pin LQFP. Errata listed: SLLZ012 "Errata For the 1394 Physical Layer Devices" (Jan 2002). https://www.ti.com/product/TSB43AA82A
- **FACT.** SLLZ012 covers TSB43AA82 (SLLS461B) and TSB43AA82A (SLLS512). One erratum: a receiving PHY can lock up if a peer is powered off or unplugged while transmitting. The locked node "does not complete the collection of valid SelfID's", another node "continuously issue[s] bus resets", and the whole network stops until a hard reset (/RESET, PD or power cycle). TI says it "has never been reported in normal use". https://www.ti.com/lit/pdf/sllz012
- **UNVERIFIED (deduction).** The lock-up signature (no valid self-IDs, endless resets) does not match "ROM read OK, name shown on 3 PCs". Even so, a full power cycle of scanner and PC between tests rules it out at no cost.
- **FACT.** The full data manuals SLLS461B (TSB43AA82) and SLLS512 (TSB43AA82A) exist by number (cited in SLLZ012). Fetching `ti.com/lit/pdf/slls512` failed (site error). The public sheet SLLA205 says "For a complete datasheet ... contact support@ti.com". https://www.ti.com/lit/ds/symlink/tsb43aa82a.pdf
- **FACT.** A TI engineer on E2E (thread about another 1394 part): "The TSB43AA82 is a very complex device and if they do not have 1394 experience, this device is not one we would recommend." https://e2e.ti.com/administrators1/f/1/t/31346 . Replacing the chip is a 144-pin LQFP job, and new parts are obsolete stock (deduction).

### 2.6 HP Q1278-60015 and the interface board

- **FACT.** An HP parts list names Q1278-60015 "PC Board - Interface Board For ... DesignJet 815 MFP Printer/ DesignJet Scanner 4200". It does not say USB or FireWire. https://www.partshere.com/hppartslist/hpparts.asp?part=Q1279A
- The copytechnet claim that Q1278-60015 is the USB board and Q1277-60004 the FireWire board is already in the repo (`research/psu/11`). The parts list above neither confirms nor refutes it.
- **FACT.** Contex Mac compatibility notes list COUGAR 36 / CHAMELEON 36 / CHAM. PREMIER 36 / COUGAR 25 / CHAMELEON 25 with **USB 1.1** interface (and older Cougar 36 with SCSI), while G600, Tx, Sx and XL models are listed with FireWire. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/WIDEcapture/Mac%20Compatability%20Notes.pdf
- **UNVERIFIED (deduction).** So the GB67D platform shipped with USB 1.1 or SCSI interface modules as well as FireWire. The firmware also carries USB and SCSI drivers (repo, `analysis/links/03`, §1.3: port 0x17FA used "only by the USB/SCSI drivers"). A USB 1.1 IM board would bypass the 1394 stack completely, if one can be found and the firmware accepts it. Not verified for an HP-badged unit.
- **FACT.** An eBay listing sells an "HP DESIGNJET 815 MFP 4200 firewire PCI card" (PCI card with three USB ports and an internal power connector). The photos could not be retrieved, so the chipset is unknown. https://www.ebay.com/itm/257196652734

### 2.7 Host controllers: TI vs VIA vs Agere/LSI vs NEC

- No Contex or HP document found that names a recommended chipset.
- **FACT.** Kodak Alaris supports only two cards for its FireWire iSeries scanners: a custom Koutech KEC 1582T (PCI, part 4F5114) and a SIIG v2.0 (PCIe). "Other cards may not work reliably with Kodak iSeries scanners." https://www.kodakalaris.com/en/document/7906
- **REPORT.** Flextight on Windows 10: the author recommends a TI chipset, 1394a. https://richardman.photo/2020/05/using-hasselblad-flextight-scanners-on-windows-10/
- **FACT.** Linux bug 8404, "SBP2 data corruption on VIA controller" (VT6307 rev 46): many low-level transport failures, "Serial EEPROM has suspicious values" (max packet size read as 2 bytes). Closed WILL_NOT_FIX; the maintainer advised replacing the card. https://bugzilla.kernel.org/show_bug.cgi?id=8404
- **UNVERIFIED (deduction).** For bench tests, prefer a TI (TSB43AB2x / XIO2213) or Agere/LSI FW32x card. Avoid VIA VT630x for SBP-2 work. The original Windows 2000 PC already fails, so the card is not the root cause (agrees with `research/psu/10`, §3.5).

### 2.8 Linux, SANE, macOS (new detail)

- **FACT.** Current Linux `drivers/firewire/sbp2.c` matches units with `specifier_id = 0x0000609e` and `version = 0x00010483` (lines 1254-1262 of torvalds/master, fetched 5 Dec 2026). https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/sbp2.c
- **UNVERIFIED (deduction).** The scanner's ROM advertises Unit_Spec_ID 0x00609E and Unit_SW_Version 0x010483 (repo §3), so `firewire-sbp2` binds and logs in by itself. A type-6 LUN then appears only as a SCSI generic node (`/dev/sgN`). The `sg_inq`/`sg_turs` plan in the repo (§6.2) therefore needs no vendor driver.
- **FACT.** The SANE supported-devices list (sane-mfgs) has no entry for Contex, Vidar, Colortrac or HP Designjet scanners. http://www.sane-project.org/sane-mfgs.html
- **FACT.** The open-source "contex-scanning" project drives a modern Contex (IQ FLEX) on Linux only via WINE and Contex's own `ctx_scan_2000.dll`. No native protocol driver. https://github.com/MerlijnWajer/contex-scanning
- **FACT.** Contex WIDEcapture 2.0 for Mac (Photoshop 7 plug-in, "Contex Wide Format Scanning 2.0") installs `ContexAPI.Bundle` and **`/System/Library/Extensions/ContexSBP2.kext`**. Requirements: OS X 10.2/10.3 with FireWire or USB. Check: the scanner model name must appear in Apple System Profiler under FireWire. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/WIDEcapture/Installation_instr_WideCapture_2-0.pdf
- **FACT.** The compatibility notes add: PowerPC Macs only, OS 10.2.8, 10.3 and 10.4, USB 2.0 not supported; Scanner Maintenance for Mac runs over USB and FireWire. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/WIDEcapture/Mac%20Compatability%20Notes.pdf
- **UNVERIFIED (deduction).** A PowerPC Mac (G4/G5) on 10.4 with this kext is a second, completely independent SBP-2 host stack with a vendor driver. If it logs in and scans, the scanner is healthy. If it fails the same way, the scanner side is at fault. The 2011 MacBook Pro already seen recognising the device (repo) is Intel and cannot load a PPC kext.
- **FACT.** Apple removed FireWire from macOS 26 Tahoe. For FireWire devices "you'll need to keep a Mac running macOS 15 Sequoia or earlier". https://tidbits.com/2025/09/19/support-for-firewire-removed-from-macos-26-tahoe/

### 2.9 Other scanner vendors on Code 10 / FireWire

- **FACT.** Sony support article on "This device cannot start. Code 10": update the driver; "This issue has been known to occur when using lesser quality cables", so try "a different, higher quality i.Link® cable". https://www.sony.ca/en/electronics/support/articles/00024853 (The owner already changed cables, so this is weak here.)
- **FACT.** Microtek FireWire scanners: install the scanner driver first, power off the scanner, connect one FireWire cable only, power on and wait until the lights stop blinking; the device should then appear under Imaging Devices. https://manualmachine.com/microtek/firewireinterfacescanners/10161727-troubleshooting-tips
- **FACT.** Epson scanner troubleshooting (pt-BR page): check that the scanner is not listed *more than once* in Device Manager; uninstall it under Imaging devices, disconnect, reinstall the scan software. https://files.support.epson.com/htmldocs/ex10kg/ex10kgrf7/trble_4.htm (Relevant to the HP 3.0.1 + WIDEsystem double install.)
- **REPORT.** OSR NTDEV, 2001: a scanner vendor's developer (signed "Sune") says their SBP-2 scanner "installs fine under Win2000" as an imaging device (`\\.\SCANNER0`) but `IOCTL_SCSI_GET_INQUIRY_DATA` fails with ERROR_NOT_SUPPORTED; over SBP-2 it worked on Mac OS 9. https://community.osr.com/t/sbp2-scanner-under-win2000/6754 . Whether this was Contex (a Danish company, and "Sune" is a Danish name) is pure speculation (deduction).
- **REPORT.** OSR NTDEV, 2003: an SBP-2 camera registered under the Imaging class with an INF loads `scsiscan.sys` on top of `sbp2port.sys`, with no pass-through driver needed. https://community.osr.com/t/sbp2port-sys-sbp2-device-the-final-straw/17078
- **UNVERIFIED (deduction).** On Windows 2000/XP the likely stack for this scanner is OHCI → 1394bus → sbp2port → (scsiscan.sys or a vendor .sys from the INF). A Code 10 on the Imaging-class node means the top driver's start failed. That can be because sbp2port's login failed underneath it, or because the vendor driver rejected the device. The driver-file list in Device Manager shows which.

## Other (camera/profile, equivalents, parts sources)

### Camera / light-profile error (30-xx / 40-xx)

- **FACT.** Contex *Technical Service Guide* FSH/TSG/001 (scanners HA68A/HB68A/HC68A, a later family with the same "100-30140" error naming): "Error 100-30140, Light Profile Correction Failed (Color Channels) / 100-30240 (B/W Channel). Error 30 is displayed if a larger number of pixels cannot be adjusted up to the required White-Signal Level." Causes, in its order: dirt on the glass plate or white background plate (clean first); then SCANtest Test 9 light profiles; incorrect vertical positioning; lamp does not turn on; "Corrupted Basic Calibration. Try to Erase Parameter Blocks ... Remember to run Scanner Maintenance after"; defective CBx board. https://www.scribd.com/document/272729363/FSHTSG1-1-0-contex-scanner-sm (read on the page; not downloaded)
- **FACT.** Scanner Maintenance release notes (2.4.2, history back to 1.6): 2.1.2 change 331 "Fix: 'Erase Parameter Block. The scanner was not detected after erase was performed."; 1.8 change 185 "'Missing Light Profiles' problem fixed by rescanning"; 1.8 change 190 "New White/Black point for Chameleon Basic and Premiere scanners. Important if firmware is newer than Release 42"; 2.4.0 change 17618 "Suggest erasing Parameter block (Old calibration) if SM fails". https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/Scanner%20Maintenance/ScanMaint%20Release%20Notes/Version%202.4.2%20Build%2044461.pdf
- **UNVERIFIED (deduction).** The GB67D page offers Scanner Maintenance 2.1 build 3185 (Oct 2005), i.e. *before* the 2.1.2 fix for "not detected after erase". If anyone ran Erase Parameter Blocks on this unit with SM 2.1 or older, a detection problem afterwards is a documented side effect. Ask the owner whether an erase was ever done. The notes say 2.4.2 runs on XP to Windows 7; whether it supports GB67D is not stated.
- **FACT.** HP TWI doc, System Error 32-144 (stitching): the processor cannot detect exactly one image of the stitching wire; "Possible causes are a dirty glass plate or one of the cameras is out of adjustment". http://www.computercareonline.com/TWI_Docs/bpp90182/default.html
- **FACT.** The HP quick reference guide lists touch-screen error codes. "No scanner was found" → check power and the FireWire cable at both ends, then Rescan. "If the light continues to flash, there may be camera position errors. In this case, contact HP Support." https://h10032.www1.hp.com/ctg/Manual/bpp03938.pdf
- Cross-reference: the repo's firmware analysis (§4.6) says an active key-4 hardware error does **not** block LOGIN, INQUIRY or TEST UNIT READY, only later commands. A latched 30-141 should therefore not by itself give a Code 10 at login; it could at a later driver step (deduction already in the repo, hypothesis H4).

### Equivalents

- **FACT.** Same Contex page: full model/rebrand list for the GB67D-generation platform, with codes GA..GR67D, plus Vidar Select M36 (GG67D) and Vidar Select MP36 (GM67D), which are not in the brief's list. https://contex.com/support/xl-tx-series/
- **FACT.** G600 family rebrands: Vidar Atlas/Select/Flash/Spectra/Surveyor/Latitude 600e, Toucan G25 = Lynx 25e. https://contex.com/support/g600-series/

### Parts and software sources

- Cross-reference: HP doc c00264132 (a "Scanner not found" bug specific to HP 3.0.1, with the fallback "use a previous recovery CD version (prior to 3.0.1)") was found by the Eastern-Europe agent (`07-europa-leste-turco.md`). It matters because the owner has 3.0.1 installed.
- **FACT.** Contex still hosts the last GB67D software set (WIDEsystem 3.6.3, Scanner Maintenance 2.1, firmware 60/1094) and the Mac WIDEcapture 2.0 package on its support pages (links above). Files were not downloaded.

## Searches run

| # | Query | Lang | Tool | Useful result |
|---|---|---|---|---|
| 1 | Contex WIDEsystem release notes FireWire IEEE 1394 driver | EN | WebSearch | none |
| 2 | Contex scanner FireWire card recommended Texas Instruments chipset | EN | WebSearch | generic vendor notes |
| 3 | "sbp2port" scanner "code 10" FireWire | EN | WebSearch | Linux source only |
| 4 | Contex WIDEsystem readme FireWire "IEEE 1394" scanner driver Windows | EN | Firecrawl | none |
| 5 | Contex scanner "yellow" exclamation Device Manager FireWire WIDEsystem | EN | Firecrawl | Contex guides (known) |
| 6 | Contex Chameleon OR Cougar FireWire card troubleshooting "WIDEsystem" PDF | EN | Firecrawl | WIDEsystem older page, 2006 op guide |
| 7 | Vidar Atlas OR "Vidar Select" scanner FireWire driver Windows | EN | Firecrawl | XL & TX support page |
| 8 | site:contex.com Cougar Chameleon 36 support WIDEsystem discontinued | EN | Firecrawl | XL&TX, G600, HD pages |
| 9 | Contex scanner Macintosh FireWire driver OS X 10.4 TWAIN Mac | EN | Firecrawl | contex-scanning repo |
| 10 | SANE backend Contex wide format scanner Linux FireWire sbp2 | EN | Firecrawl | SANE lists, WIDEcapture page |
| 11 | "815mfp" OR "Scanner 4200" FireWire card panel PC HP Designjet scanner software 3.0 | EN | Firecrawl | HP quickref, parts lists, eBay card |
| 12 | TSB43AA82A errata OR "known issues" OR problem iSphynx | EN | Firecrawl | 0 results |
| 13 | Windows 2000 SBP-2 hotfix sbp2port.sys device "Code 10" IEEE 1394 KB | EN | WebSearch | KB 894480, 303382, 329847, 811048 |
| 14 | Nikon Coolscan IEEE1394 "code 10" device manager FireWire driver | EN | WebSearch | sevenforums (not opened; earlier fetch failed per repo) |
| 15 | Imacon Flextight FireWire Windows "code 10" OR "cannot start" scanner | EN | WebSearch | Flextight Win10, Microtek tips |
| 16 | "scsiscan" 1394 scanner SBP-2 Windows still image driver "sbp2" | EN | WebSearch | OSR threads, treexy Contex 1394 |
| 17 | site:ftp.zx.net.nz sbp2port 1394 Windows 2000 hotfix device not start | EN | WebSearch | KB 319274, 233307 |
| 18 | Microsoft SBP-2 device identification "SBP2\" "CmdSetId" hardware ID format | EN | WebSearch | MS identifiers page |
| 19 | site:e2e.ti.com TSB43AA82 | EN | Firecrawl | E2E 31346 |
| 20 | TSB43AA82A data manual SLLS512 recommended operating conditions crystal 24.576 MHz reset | EN | Firecrawl | none (used SGLS221) |
| 21 | Contex scanner "error 30" OR "30-141" OR "30-140" camera correction profile | EN | Firecrawl | Contex FSH TSG |
| 22 | HP Designjet 815mfp OR "scanner 4200" OR cc800ps camera error calibration light profile | EN | Firecrawl | HP TWI 32-144, HP docs |
| 23 | FireWire Scanner "Code 10" Gerätemanager "kann nicht gestartet werden" 1394 SBP2 | DE | WebSearch | generic |
| 24 | escáner FireWire "código 10" administrador de dispositivos 1394 "no se puede iniciar" | ES | WebSearch | Sony, Epson generic |
| 25 | IEEE1394 スキャナ "コード 10" デバイスマネージャ SBP-2 開始できません | JA | WebSearch | generic (Sony) |
| 26 | scanner FireWire "código 10" "não pode ser iniciado" 1394 gerenciador de dispositivos | PT | WebSearch | owner's own threads (known) |
| 27 | VIA VT6306 OR VT6307 FireWire card SBP-2 scanner problem not recognized TI chipset works | EN | WebSearch | kernel bug 8404 |
| 28 | Hasselblad Flextight FireWire card recommendation Texas Instruments chipset Windows 7 legacy | EN | WebSearch | Flextight Win10 again |
| 29 | Contex Großformatscanner FireWire Treiber Gerätemanager gelbes Ausrufezeichen | DE | WebSearch | none specific |
| 30 | Contex スキャナ IEEE1394 ドライバ 認識しない WIDEsystem | JA | WebSearch | treexy Contex boot-mode / WFS IDs |
| 31 | сканер Contex FireWire "код 10" OR "запуск этого устройства невозможен" 1394 | RU | WebSearch | none specific |
| 32 | scanner Contex FireWire "code 10" "ce périphérique ne peut pas démarrer" 1394 traceur HP 815mfp | FR | WebSearch | none new |
| 33 | macOS Tahoe 26 FireWire support removed IOFireWireFamily | EN | WebSearch | TidBITS |

Pages opened in full (beyond search snippets): the Contex XL&TX, G600, HD, WIDEsystem (current and older) and WIDEcapture pages; WIDEsystem release notes 3.2.4, 3.8.0, 5.0.1 and 5.3.4; Scanner Maintenance 2.4.2 notes; WIDEcapture 2.0 install instructions and Mac compatibility notes; Contex UG12198 (no FireWire content); MS KBs 894480, 319274, 303382, 329847, 811048, 233307 and 2970191; MS Learn identifiers-for-1394 and Code 28; TI product page, SLLZ012, SLLA205 and SGLS221; TI E2E 31346; three treexy pages; two OSR threads; the copytechnet 1588840 thread (re-read; nothing new beyond the repo); Linux sbp2.c; the kernel.org bug 8404; the linux1394 about page; the SANE manufacturer list; richardman.photo; Kodak 7906; Sony 00024853; Microtek tips; the Epson ex10kg page; the HP quickref bpp03938; HP TWI 32-144; the Scribd FSH TSG page; the eBay listing; TidBITS.

## Not found

- Any Contex/HP document that names a recommended or forbidden 1394 host-controller chipset for the Cougar/Chameleon/815mfp family.
- Any WIDEsystem or Scanner Maintenance release note that mentions FireWire, IEEE 1394, SBP-2 or IMDB.
- The HP 3.0.1 software's INF, its hardware IDs, or HP release notes for 3.0.1 (the HP driver page is a dynamic app and returned no file list).
- The plain TSB43AA82 / TSB43AA82A full data manuals (SLLS461B / SLLS512): the TI link failed and no mirror was found. Values above come from the -EP manual SGLS221.
- Any report, in any language, of a Contex/Vidar/HP 815mfp FireWire Code 10 other than the owner's own HP Community and copytechnet threads (other agents found the same).
- The chipset of the original HP FireWire PCI card (eBay photos could not be retrieved).
- Nikon Coolscan Windows 7 thread on sevenforums: not opened (an earlier fetch failed per the repo); Contex Gx67D troubleshooting page on manualslib: blocked ("Your ip blocked").
- Japanese, German, Russian, French and Spanish searches returned only generic Code 10 pages, with nothing on Contex, iSphynx or SBP-2 scanners.
