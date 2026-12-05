# 04 - Nordic sources (Danish, Swedish, Norwegian, Finnish) + archived Contex (Allerød) support pages

Versão em português (principal): [04-nordicos.md](04-nordicos.md)

Scope: Nordic forums and sites, plus the old Contex support site (contex.com / support.contex.com, 1998-2011) read through the Wayback Machine. Date of research: 2026-12-05.

Labels: **FATO** = read on the page or document. **RELATO** = forum anecdote that was read. **NÃO VERIFICADO** = search snippet only, or my own deduction (marked "dedução").

## Resumo (pt-BR)

- **Os fóruns nórdicos não têm nada novo.** A busca interna do Elektronikforumet confirma que o único tópico sobre PPQ-1003D / cc800ps / Designjet-scanner é o já conhecido (t=64015). O termo "PPQ*" dá 26 resultados, todos nele. "contex" dá 1 resultado, sem relação. Os outros 30 tópicos do autor não trazem continuação. Em dinamarquês, norueguês e finlandês não achei nada.
- **Detalhe do tópico sueco relido:** quem sugeriu o capacitor de partida do primário (Mathias@Åland) diz que o defeito típico desse capacitor é a fonte "deixar de partir depois de uma falta de energia, mesmo com os capacitores grandes bons". Isso se parece com o nosso sintoma de partida intermitente. É RELATO genérico, não é sobre a PPQ-1003D.
- **Achado de equivalência:** no site da própria Contex, o Cougar 36 de catálogo (GB67D) tem **só USB 1.1 + SCSI**, sem FireWire. Os 36" com FireWire da Contex são a linha Tx: Cougar Tx 36 GK67D, Chameleon Tx 36 GL67D e Premier Tx 36 GM67D (FireWire + SCSI). Dedução: o GB67M da HP com placa IMDB01 é uma variante OEM. Os parentes de software mais próximos no lado FireWire são os Tx, não o GB67D.
- **Guia Contex do painel (FAQ_oppanel.pdf, arquivado):** descreve a sequência de LEDs na partida (Init com todos os LEDs acesos → Power verde → Power + Wait → pronto). Também descreve o **modo Continuous Self-Test** (segurar Paper Forward + Paper Reverse durante o Init): o scanner reinicia sem parar até achar um erro, que aparece no WIDEsystem. E o **modo Firmware Boot** (segurar Power). Isso ajuda a ver se a placa principal termina o Init depois de religar o J18 e a forçar a falha intermitente. Ressalva: o guia lista os modelos Tx/Sx/XL, não o GB67.
- **FAQ Contex #0286:** os drivers de barramento do Windows XP têm um bug. Desligar o cabo FireWire, gravar firmware ou rodar o ScanTest6 com WIDEsystem, JETimage, WIDEimage, WIDEmail **ou qualquer outro software de scanner** aberto pode exigir reiniciar o PC. Dedução: com o HP 3.0.1 e o WIDEsystem instalados juntos, isso é um caminho plausível para o dispositivo travar em erro.
- **FAQ #0291:** depois de reiniciar o scanner ou atualizar o firmware, ele pode "travar" ou aparecer como "Unavailable". É um bug do Windows XP na camada STI, corrigido no **SP1**. **FAQ #0295:** mais de um dispositivo FireWire no XP sem SP2 é um problema da Microsoft (KB 329256).
- **Erro de câmera:** a FAQ #0270 diz que Error 30 = "Unable to Adjust Camera". Passos: limpar vidro e fundo branco, reiniciar, rodar o Scanner Maintenance, procurar objeto solto e baixar a guia de entrada. A FAQ #0288 diz que, depois do firmware release 17 ou mais novo, Cougar/Chameleon podem não ajustar câmeras e pode ser preciso ajuste pelo distribuidor.
- **Caminho alternativo de diagnóstico (dedução):** a Contex tinha um Scanner Maintenance para Mac OS X 10.2.8-10.4 (PowerPC) via FireWire, que funcionava nos Tx 36. Um Mac PowerPC antigo testaria o link 1394 sem a pilha do Windows. Pode não reconhecer o ID OEM da HP.
- A página de material de serviço da Contex continua protegida por senha (modificada em out/2026). O índice do Wayback mostra que existiam boletins técnicos, listas de códigos de erro e tabelas de firmware restritas. Não abri nenhum.

---

## Fault 1: PSU start

### 1.1 Swedish ElektronikForumet thread, re-read in full
- URL: https://elektronikforumet.com/forum/viewtopic.php?t=64015 (page 1) and https://elektronikforumet.com/forum/viewtopic.php?t=64015&start=15 (page 2). 26 posts, 28 Jan-8 Feb 2013. Both pages re-read on 2026-12-05.
- **FATO:** the content matches what is already summarised in `research/psu/11-threads-read-in-full.md` section B. Nothing was added to the thread after 8 Feb 2013. No fix and no outcome. https://elektronikforumet.com/forum/viewtopic.php?t=64015&start=15
- **RELATO (nuance not recorded before):** Mathias@Åland (29 Jan 2013) says the small electrolytic beside the primary switching IC feeds the IC at start-up. When it degrades "the supply can't manage to start". It commonly gives up when it sits in a hot spot, "and the fault usually shows up as the supply no longer starting after a power interruption, although the larger capacitors are OK". He adds he has no experience of this exact unit. https://elektronikforumet.com/forum/viewtopic.php?t=64015
  - NÃO VERIFICADO (dedução): our unit starts on a re-plug of J18 but not reliably from mains-on. This fits a marginal start-up (VCC hold-up) capacitor better than a dead one. This agrees with the earlier PSU reports. It is still untested on a PPQ-1003D.
- **RELATO:** the poster says HP Sweden gave him the user manual but refused a schematic. HP would not sell to private persons and sent him to its repair shops. The HP contact guessed about 4000 SEK for a PSU swap with labour. https://elektronikforumet.com/forum/viewtopic.php?t=64015
- **RELATO:** another member (bizon) says Mouser sold the PPQ-1003D for about 1000 SEK with VAT in 2013. A Swedish Mean Well distributor had quoted 2700 SEK. https://elektronikforumet.com/forum/viewtopic.php?t=64015

### 1.2 Other threads on the same forum
- **FATO:** the forum's own search for `PPQ*` returns 26 posts, all in t=64015. No second thread on this supply exists there. https://elektronikforumet.com/forum/search.php?keywords=PPQ*&terms=all&sr=posts
- **FATO:** the search for `designjet` (topics) returns 4 topics. The only scanner one is t=64015. The others are a 2010 repair of an HP DesignJet 430 printer PSU in the "Senaste reparationen" mega-thread, a 2022 print-job request and a 2015 Windows thread. https://elektronikforumet.com/forum/search.php?keywords=designjet&terms=all&sr=posts
- **FATO:** the search for `contex` returns 1 post, about ARM "context switch" (misspelt). It is not a scanner thread. https://elektronikforumet.com/forum/search.php?keywords=contex&sr=posts
- **FATO:** the poster's 31 own topics include no follow-up on the PSU or the scanner. The one later topic close in time (t=64191, "Byta kondensator på chassikort", 5 Feb 2013) belongs to another member and is about a Kortek monitor chassis. https://elektronikforumet.com/forum/search.php?author_id=14225&sr=topics

### 1.3 Contex start-up behaviour (useful to tell PSU from main board)
Source: Contex FAQ document "Scanner Operation - A guide to your scanner's panel indicator behavior" (FAQ_oppanel.pdf, 11 pages, archived Jan 2007). https://web.archive.org/web/20070118215206id_/http://support.contex.com/FAQ/FAQ_oppanel.pdf
- **FATO:** the scope table covers model IDs GQ67D, GR67D, GM67D, GL67D, GK67D (25" FireWire/USB and 36" FireWire/SCSI), HA68A, GN67D, GP67D and GH67D. GB67D/GB67M is not listed.
- **FATO:** the outlet switch at the back powers the scanner up in ON mode. The panel Power key then toggles ON/OFF (hold it down). The Power LED is green when ON and red when OFF. In OFF (red) the scanner can be woken by the WIDEsystem timer.
- **FATO:** start-up phases. (1) Init sequence: ALL LEDs lit and panel input disabled. (2) Near the end of Init the Power LED turns green while the others stay lit; the panel is now enabled for Firmware Boot or Continuous Self-Test. (3) Self-adjustment: Power green and Wait yellow, the others off. (4) Ready: Power green only.
- **FATO:** a flashing Diagnostics LED means the self-test found an error. Read it in WIDEsystem, Status tab. Diagnostics and Wait flashing together may mean the scan area needs cleaning and camera calibration. If it continues after maintenance there may be camera position errors that need service.
- **FATO:** Continuous Test mode. During Init, press Paper Forward and Paper Reverse together. The scanner then "continuously reboots itself and performs its Init-Sequence each time". It stops when the test hits an error, which is reported through WIDEsystem. To abort, turn the outlet switch off and on.
- **FATO:** Firmware Boot mode. Hold Power during the window in phase 2. The Power LED turns red and the others flash. It is meant for recovery from an interrupted firmware update.
- NÃO VERIFICADO (dedução): (a) If the 815mfp panel follows this pattern, the LED stage reached after a mains-on vs after a J18 re-plug tells whether the logic board fails in Init or never gets valid rails. (b) Continuous Test mode is a cheap way to repeat many warm/cold Init cycles while logging rails. (c) The guide does not list GB67, and the HP panel may differ.

### 1.4 Contex FAQ on "Power on or Reset has occurred"
- **FATO:** FAQ #0269. When the Wait light flashes and the software reports "Power on or Reset has occurred", the usual cause is that the scanner could not self-adjust for over two hours, often because the insertion slot is raised for thick media. Suggested fixes: lower it and wait 2-10 minutes, reboot the scanner, or unplug for a few minutes to re-initialise. https://web.archive.org/web/20030606002220id_/http://contex.com/FAQs/0269.htm (read through a page summary)
- NÃO VERIFICADO (dedução): if this message shows up on our unit, check the guide plate position before blaming the PSU.

### 1.5 Contex service material
- **FATO:** https://contex.com/support/service-information is still "Protected: Service Material", password only. Page metadata shows it was modified on 2026-10-19. https://contex.com/support/service-information
- NÃO VERIFICADO (archive index only, pages not opened): the Wayback index of support.contex.com lists restricted pages named `restrictedsupport/technicalbulletins`, `restrictedsupport/errorcodelists`, `restrictedsupport/restrictedfirmware/firmwaretables.htm#60`, `restrictedsupport/servicemanuals/`, `restrictedsupport/sparepartslists/`, and a service-manual file `supportfiles/service_manuals/FSG_TSM_001(2.4).pdf`. They existed; I did not open or download them. Index query: https://web.archive.org/cdx/search/cdx?url=support.contex.com/*&output=txt&collapse=urlkey&fl=original&limit=5000

---

## Fault 2: FireWire Code 10

### 2.1 Which Contex models really have FireWire (equivalence matters for drivers)
- **FATO:** Contex support page "COUGAR 36 Scanner", model ID **GB67D**: "36" wide format color/monochrome scanner. USB 1.1 and SCSI Interfaces." OS list: Windows Vista/2000/XP/2003 with USB 1.1, Windows Vista/2000/XP with SCSI, PowerPC Mac with USB 1.1. **No FireWire.** https://web.archive.org/web/20070425205503/http://support.contex.com/productsupport/cougar36/
- **FATO:** Contex support page "COUGAR Tx 36", model ID **GK67D**: "Firewire and SCSI interfaces". Windows Vista/2000/XP/2003 Server with FireWire, PowerPC Mac 10.2.8-10.4 with FireWire. https://web.archive.org/web/20100118125531/http://support.contex.com/productsupport/cougartx36
- **FATO:** the 2004 Contex technical overview lists the interfaces: Cougar 36" Tx, Chameleon Tx 36", Premier Tx 36" and Magnum XL 54" have FireWire + SCSI; Cougar/Chameleon 25", Sx 25", Hawk-Eye Cx 36" and Chroma/Crystal XL 42" have FireWire + USB2. It says "A FireWire card is supplied with the scanner". OS with FireWire: Windows ME, 2000, XP and Power Macintosh. https://web.archive.org/web/20040708112435id_/http://www.contex.com/cbl2004/technicaloverviews/TO_scannerline_2004.pdf
- **FATO:** the 2003 press release on the Cougar Tx 36 calls FireWire the "Plug-and-Play (PnP) FireWire connection" and SCSI the alternative interface. https://web.archive.org/web/20040218225610id_/http://contex.com/pressroom/releases/2003/PR_march2003_COUGARTX36.htm
- NÃO VERIFICADO (dedução): HP's GB67**M** (Cougar-class optics and FireWire IMDB01 board) does not match any Contex-branded catalogue model. Contex's own GB67D has no FireWire, so Contex driver packages for "Cougar 36" assume USB/SCSI. On the FireWire side, the closest relatives are GK67D/GL67D/GM67D. The device ID the HP unit reports in Device Manager is what decides which INF can bind.

### 2.2 Contex FAQs on FireWire / STI under Windows
- **FATO:** FAQ #0286 "WIDEsystem 2.0 XP troubleshooting": "WinXP has some problems in their bus drivers that can have unpleasant affects on scanning applications (especially, but not exclusively, WIDEsystem). The bug is seen when the scanner is rebooted or just unplugged while specific applications are running." The listed dangerous situations are firmware download, running ScanTest6, and unplugging the FireWire or USB cable. During these, WIDEsystem, JETimage, WIDEimage, WIDEmail and any third-party scanner application must be closed, "If you forget ... you may be required to reboot your PC." None of these can damage the scanner hardware. https://web.archive.org/web/20030621231014id_/http://www.contex.com/FAQs/0286.htm
- **FATO:** FAQ #0291 "Hang-up problems with STI interface on Windows XP": after rebooting the scanner or installing a firmware upgrade, the scanner may hang or be marked "Unavailable" in Scanners and Cameras. Contex and Microsoft fixed this bug in the Windows Still Image driver layer, and the fix is in Windows XP Service Pack 1. Reboot after patching. https://web.archive.org/web/20030102010524id_/http://www.contex.com/FAQs/0291.htm
- **FATO:** FAQ #0295: more than one FireWire scanner/device at once on Windows XP fails. This is a Windows XP problem described in Microsoft KB 329256, fixed in XP SP2 or by a Microsoft hotfix. https://web.archive.org/web/20030621234349id_/http://www.contex.com/FAQs/0295.htm
- **FATO:** FAQ #0284 (WIDEsystem 1.x on XP) recommends: remove WIDEsystem from the Startup folder, disable one-touch button events in scanner properties, run WIDEsystem only for diagnostics and then exit it, and reboot the PC if a scanner is unplugged during use and applications hang. https://web.archive.org/web/20030621225924id_/http://www.contex.com/FAQs/0284.htm (read through a page summary)
- NÃO VERIFICADO (dedução): our host runs Windows 2000 with both HP 3.0.1 and Contex WIDEsystem installed. These FAQs point at two checks. (1) Make sure only one scanner stack (HP or WIDEsystem) loads at boot; disable the other's tray/monitor. (2) Never hot-plug the 1394 cable or power-cycle the scanner while either application is open, then reboot the PC and re-test. The FAQs cover XP; whether Windows 2000 shares the STI/bus-driver bug is not stated.

### 2.3 Installation order (confirmation of what is already known)
- **FATO:** Contex "Scanner Installation - Quick Guide": install WIDEsystem *before* connecting the scanner or installing any scanner application. Windows then finds the drivers WIDEsystem installed. Click "Yes" at the "Digital Signature Not Found" dialog. With SCSI, connect with the PC off. WIDEsystem must always be installed before Scanner Maintenance, scan applications or firmware downloads. https://web.archive.org/web/20090218040205/http://support.contex.com/supportfiles/guides_quick/Installation-QuickGuide/scanner_software_installation.htm
- This matches the known "install WIDEsystem first, else yellow icon" guidance. The new detail is the unsigned-driver prompt: on Windows 2000, a driver-signing policy set to "Block" would stop the INF from installing (dedução).

### 2.4 Last Contex driver versions and OS limits
- **FATO:** the WIDEsystemNET download page (Feb 2008 capture) lists version **3.4.8 (build 15137, February 2007)** for the whole Gx67D family, including GB67D, GK67D, GL67D, GM67D, GG67D and others. It adds "MS Vista support" and fixes. Earlier versions: 3.4.6 (Aug 2006) and 3.4.5 (Aug 2006). https://web.archive.org/web/20080209193708/http://support.contex.com/software/WIDEsystem/default.htm
- **FATO:** the Contex OS compatibility chart says WIDEsystemNET supports Windows Vista, XP, 2000 and 2003 Server, "only 32 bit version supported" for Vista/XP. https://web.archive.org/web/20090214023913/http://support.contex.com/swcompatibility/default.htm

### 2.5 A non-Windows test host
- **FATO:** Contex's Mac compatibility table lists Cougar Tx 36, Chameleon Tx 36, Premier Tx 36 (and Sx 25, XL 42, Magnum XL 54, G600 models) on FireWire with PowerPC Macs, Mac OS X 10.2.8/10.3/10.4. It marks "Runs with Scanner Maintenance for Mac: Yes", with WIDEcapture 2.0 for Photoshop 7. https://web.archive.org/web/20090218061307/http://support.contex.com/maccompatibility/default.htm
- NÃO VERIFICADO (dedução): if a PowerPC Mac with FireWire on 10.4 is available, Contex Scanner Maintenance for Mac would test the 1394 link and the scanner's self-test reporting without the Windows 1394/STI stack. The HP-OEM device may not be recognised by Contex Mac software. I found no source on this.

---

## Other (camera/profile, equivalents, parts sources)

### Camera / adjustment errors
- **FATO:** FAQ #0270 "Error 30: Unable to Adjust Camera <x>". It is often caused by an unclean glass plate or white background plate. Steps: clean the scan area, reboot the scanner, run Scanner Maintenance. If it persists, remove loose objects from the optical path. If it still persists, lower the Original Guide Plate (insertion slot) on both sides. Last step: dealer service. Last reviewed 27 Feb 2006. https://web.archive.org/web/20080209111025id_/http://support.contex.com/FAQ/0270.htm
- **FATO:** FAQ #0288: after upgrading a Cougar/Chameleon to firmware release 17 or later, "my scanner cannot adjust one or more cameras". Note the error message and contact the distributor, "as your scanner might need to be adjusted". https://web.archive.org/web/20030621231954id_/http://www.contex.com/FAQs/0288.htm
- **FATO:** FAQ #0266 "Unable to stitch error" (flashing Diagnostics LED) is usually dirt on the glass or white background. Clean, run Scanner Maintenance, then call the distributor. https://web.archive.org/web/20030621220359id_/http://www.contex.com/FAQs/0266.htm (read through a page summary)
- **FATO:** the quick guide says the scanner should be on for 1 hour before running maintenance, so the maintenance results are correct. https://web.archive.org/web/20090218040205/http://support.contex.com/supportfiles/guides_quick/Installation-QuickGuide/scanner_software_installation.htm
- NÃO VERIFICADO (dedução): the firmware here is 6G_1094. Whether "release 17" in Contex numbering corresponds to it is unknown. If the camera error appeared after a firmware change, FAQ #0288 suggests a mechanical/camera re-adjustment, which is not a fault of the PSU or the 1394 board.

### Model ID table (equivalents, confirmed from Contex)
- **FATO:** the WIDEsystemNET page lists: Magnum G600 GX67D; Chroma G600/HS 42 GS67D; Crystal G600/HS 42 GT67D; Premier G600 GW67D; Cougar G600 GU67D; Chameleon G600 GV67D; Hawk-Eye G36 HC68A; Toucan G25 GY67D; Hawk-Eye Cx 36 HA68A; Hawk-Eye Mx 36 HD68A; Magnum XL 54 GH67D; Chroma XL 42 GN67D; Crystal XL 42 GP67D; Cougar Sx 25 GQ67D; Chameleon Sx 25 GR67D; Chroma Tx 40 GE67D; Crystal Tx 40 GF67D; Cougar Tx 36 GK67D; Chameleon Tx 36 GL67D; Cougar 36 GB67D; Chameleon 36 GD67D; Cougar 25 GA67D; Chameleon 25 GC67D; Chameleon Premier 36 GG67D; Premier Tx 36 GM67D. https://web.archive.org/web/20080209193708/http://support.contex.com/software/WIDEsystem/default.htm
- New compared with the brief: Chroma Tx 40 = GE67D, Crystal Tx 40 = GF67D, Chameleon Premier 36 = GG67D, Premier Tx 36 = GM67D, Magnum XL 54 = GH67D, plus the G600 IDs.

### Parts sources (Nordic)
- **RELATO:** Mouser (Swedish site) listed the PPQ-1003D at about 1000 SEK with VAT in Jan 2013; a Swedish Mean Well distributor quoted 2700 SEK. https://elektronikforumet.com/forum/viewtopic.php?t=64015
- No Nordic second-hand listing of a Contex Cougar/Chameleon, HP 815mfp/4200/cc800ps scanner, or a PPQ-1003D was found on finn.no, blocket or tori.fi in the searches made. The only finn.no hit opened was an HP DesignJet T1700 printer, which is unrelated.

---

## Searches run

Forum-internal (Svenska ElektronikForumet phpBB search, guest; a flood limit of about 20 s per search applied):
- `PPQ*` (posts) - sv: 26 hits, all t=64015
- `designjet` (topics, posts) - sv: 4 topics / 5 posts, only t=64015 relevant
- `contex` (posts) - sv: 1 irrelevant hit
- author_id=14225 topic list - sv: 31 topics, no follow-up
- `cc800ps`, `815mfp`, `storformatsskanner`, `firewire skanner`: not run, because the forum was not reachable from the shell (proxy refusal) and the guest flood limit blocked repeated searches. A stealth-proxy retry was refused by policy and not pursued.

Web search (Firecrawl and WebSearch):
- `site:elektronikforumet.com Contex scanner` - sv
- `elektronikforumet PPQ-1003 OR "cc800ps" OR "815mfp" OR "Designjet 4200"` - sv/en
- `"nätaggregat" "startar inte" skanner HP Designjet` - sv
- `elektronikforumet storformat skanner HP Designjet nätdel` - sv
- `"Mean Well" PPQ-1003 site:elektronikforumet.com OR site:elektronikforum.dk OR site:diskusjon.no` - sv/da/no
- `Contex skanner strømforsyning starter ikke` - da/no
- `Contex scanner strømforsyning starter ikke` - da/no
- `site:elektronikforum.dk scanner strømforsyning` - da
- `"Contex" "Cougar" scanner fejl OR problem OR virker ikke` - da
- `"Contex" storformatscanner firewire fejl` - da
- `"Contex" scanner "Cougar" OR "Chameleon" site:dk` - da
- `eksperten.dk OR ingenioeren.dk "Contex" skanner` - da
- `"Mean Well" strømforsyning starter ikke elkondensator opstart` - da/no
- `firewire "kode 10" enheden kan ikke starte 1394 TI driver legacy` - da
- `diskusjon.no OR hardware.no Contex skanner firewire` - no
- `HP Designjet 815mfp skanner OR scanner feil OR fejl OR fel OR vika` - no/da/sv/fi
- `firewire "kod 10" enheten kan inte startas skanner` - sv
- `"Contex" skanneri virtalähde OR firewire vika` - fi
- `Contex suurkuvaskanneri OR laajakuvaskanneri vika virtalähde` - fi
- `firewire "koodi 10" laite ei käynnisty io-tech OR muropaketti` - fi
- `"Contex" scanner Allerød service FireWire 1394 Cougar driver problem` - en
- `"Contex A/S" Allerød scanner service engineer former "Cougar" OR "Chameleon" OR "IMDB" firmware` - en

Wayback Machine:
- CDX index of `contex.com/*` (2003-2011) and `support.contex.com/*`; opened: FAQ index, FAQs 0263-0295 (most), 0270, 0274, 0281, 0307, FAQ_oppanel.pdf, product support pages for Cougar 36 and Cougar Tx 36, WIDEsystem download page, quick installation guide, OS compatibility chart, Mac compatibility page, 2004 technical overview PDF, 2004 replaceable-parts page, 2003 Cougar Tx 36 press release. Release-note pages for WIDEsystem were not captured (404 / empty).

## Not found

- Any Danish, Norwegian or Finnish forum thread on Contex wide-format scanners, the HP 815mfp/4200/cc800ps scanner, the PPQ-1003D, or FireWire Code 10 on a Contex/HP scanner. diskusjon.no hits were about DV cameras and VueScan, not scanners of this family.
- Any second Swedish thread; any follow-up or fix by the 2013 poster.
- Public blogs or pages by former Contex employees or Nordic technicians describing PSU or FireWire faults of the Cougar/Chameleon family. LinkedIn profiles were not searched individually, to avoid collecting personal data with no technical yield.
- A Contex FAQ that mentions the power supply, PSU start-up, or the IMDB01/1394 board by name. The archived FAQs about FireWire are #0286, #0291 and #0295, all about Windows XP bus/STI drivers, not hardware.
- Any Contex statement on the HP-OEM model ID GB67M.
- Contex public pages listing PSU spare parts for the Gx67D family. The 2004 replaceable-parts page covers only glass, lamps, white background and dust filters, for XL 42 / Magnum XL 54 / Hawk-Eye.
- Restricted Contex technical bulletins and error-code lists: they exist in the archive index but are login-only and were not opened.
