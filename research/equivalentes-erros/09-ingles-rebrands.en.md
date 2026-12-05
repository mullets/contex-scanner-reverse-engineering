# 09 - English sources, focused on equivalent names and rebrands (Vidar, Contex, HP, OEMs)

Versão em português (principal): [09-ingles-rebrands.md](09-ingles-rebrands.md)

Research date: 2026-12-05. Scope: English-language sources about the rebrands and siblings of the HP Designjet 815mfp scanner (Contex label GB67M) and the two faults. Everything already listed in the common brief is not repeated.

Labels: **FATO** = read on the fetched page or document. **RELATO** = a forum poster's anecdote, read on the page. **NÃO VERIFICADO** = search snippet only, or my own deduction (marked "dedução").

## Resumo (pt-BR)

- **FATO, novo e importante para a "identidade" do scanner:** o manual de serviço HP (cc800ps/815mfp/4200) traz a chave DIP de ID no painel do operador com um valor diferente para cada modelo HP: cc800ps `00011000`, 815mfp `00011011`, 4200 `00100101`. O manual Contex local diz que, se a chave mudar, o scanner apaga stitching e calibrações na próxima partida, e que um valor indefinido dá "Invalid Scanner ID" (Ready pisca 3 vezes). Ninguém deve mexer nessa chave sem anotar a posição atual.
- **FATO, contradiz uma equivalência do brief:** o Vidar Atlas 36 / Contex Cougar 36 (GB67D) tem só **USB 1.1 e SCSI**, sem FireWire. Os modelos com placa IEEE 1394 (IMDA) são só os "Tx" e "XL" (Cougar/Chameleon/Premier Tx 36, Chroma/Crystal Tx 40, Magnum XL 54). A letra "GB" em GB67M não prova equivalência com GB67D: o HP 4200 é **GC67M**, e GC67D é o Chameleon 25 (25"). Dedução: o parente mais próximo do 815mfp é a família Tx (técnicos dizem Chroma ou Crystal Tx 40), não o Cougar 36.
- **FATO:** as placas do nosso aparelho (SUCF01 e IMDB01) **não aparecem** na tabela de variantes do manual Contex (que lista SUCA/B/C/D/G/H e IMDA). Dedução: são variantes exclusivas HP; uma placa IMDA de um Vidar/Contex Tx pode não servir direto no lugar da IMDB.
- **FATO (manual HP):** "No scanner found" → cabo e depois placa de interface; erro 60-xxx (29 a 34, 82, 83) = "touch screen does not detect the scanner" → rodar SCANtest 6 teste 7 e trocar a placa de interface. Scanner morto (sem LED, sem ventilador) → fonte e depois Driver Board (LME). O número Q1278-60044 do manual é a fonte do **PC do painel**, não do scanner.
- **FATO:** os boletins técnicos Contex desta família (FSG/TSB/001 a 004) tratam de correia da câmera, ajuste do driver da lâmpada, ATAC e placa de câmera. **Nenhum** é sobre fonte ou FireWire.
- **FATO, ferramenta útil (Vidar):** "Continuous Self-Test mode" (Forward + Reverse durante o Init) faz o scanner reiniciar e se autotestar em laço até achar um erro, que o WIDEsystem mostra. Serve para pegar falhas intermitentes de partida na bancada. Vale para os modelos Tx/XL da Vidar; para o HP é dedução.
- **FATO (Vidar):** suporte 64 bits só para as séries e/SD/HD; os Tx e os HP OEM ficaram só com drivers de 32 bits (até Vista/XP).
- **FATO:** os OEMs que de fato venderam Contex: HP, Vidar, Ideal, Océ e GTCO/CalComp. **KIP usava scanners Graphtec** e Colortrac é fabricante concorrente; Xerox e Ricoh: nada achado. O GTCO CalComp ScanPlus IV 436CX (CCD 7.500 px RGB+P, placa FireWire, smart card, 12 mm) tem a ficha de um Tx 36 (dedução).
- **Substituto da PPQ-1003D:** nenhum substituto documentado pela Contex ou pela HP. O único número de peça Contex achado para a fonte "ajustada" é **0080A058R01** (lista de descontinuados), e só um trecho de busca o liga ao fusível F4A do manual técnico. Ninguém no eBay vende a PPQ-1003D hoje; a Q1278-60072 recondicionada da LPS aparece no eBay por US$ 89,06.

---

## Fault 1: PSU start

### 1.1 HP service manual (cc800ps / 815mfp / 4200), troubleshooting chapter
Source: Scribd copy of the "hp designjet scanner series service manual" (162 pages). I read the text Scribd shows on the page. I did not download the file. https://www.scribd.com/document/518970983/cc800-815-4200-series

- **FATO** - Problem 19 "The system does not power up", Q5: "Is the Scanner dead, that is, no fan noise and no LEDs lit?". If yes: "Check, and if necessary replace: 1 - Power Supply Unit 2 - Driver Board". Q6: if the scanner hangs with all LEDs on, erase the parameter block, update the firmware, then replace the main board. https://www.scribd.com/document/518970983/cc800-815-4200-series
- **FATO** - Problem 20 (original will not load): try replacing Driver Board, Power Supply Unit, Feed Motor, Main Board, in that order. https://www.scribd.com/document/518970983/cc800-815-4200-series
- **FATO** - The lamp section says to check that the Driver Board is connected to the Power Supply Unit if the lamp does not work. https://www.scribd.com/document/518970983/cc800-815-4200-series
- **FATO** - "No Power Output from Power Supply Unit → Replace the Power Supply Unit (P/N Q1278-60044)" sits inside the **Panel PC (Touch Screen) Problems** section, next to SDRAM, CD-ROM and floppy faults. So Q1278-60044 is the panel-PC supply, not the scanner SMPS (Q1278-60072). https://www.scribd.com/document/518970983/cc800-815-4200-series
- **FATO** - An eBay listing sells "Q1278-60008 Designjet 815mfp, 4200 Scanner PC Power Supply", so there is also a third PSU part number for the panel PC. Don't confuse it with the scanner SMPS. https://www.ebay.com/sch/i.html?_nkw=815mfp+power+supply
- Dedução: the HP flow puts the LME "Driver Board" right after the PSU for a dead scanner. That fits the 2023 Copytechnet case (already known), where fan and lamp, which are LME loads, came on only when the SUC plug was pulled.

### 1.2 Vidar operator-panel guide: Continuous Self-Test and Boot mode
Source: Vidar FAQ PDF "Scanner Operation - Panel and Indicators" (2006), archived. https://web.archive.org/web/20070306044454id_/http://support.vidar.com/FAQ/FAQ_oppanel.pdf

- **FATO** - Scope: model IDs GQ67D, GR67D, GM67D, GL67D, GK67D (25" FireWire/USB and 36" FireWire/SCSI), HA68A, GN67D, GP67D, GH67D. https://web.archive.org/web/20070306044454id_/http://support.vidar.com/FAQ/FAQ_oppanel.pdf
- **FATO** - Start-up sequence: all LEDs on (Init), then the Power LED turns green (the panel is enabled for a short time), then Power green + Wait yellow (self-adjustment), then only Power green (ready). https://web.archive.org/web/20070306044454id_/http://support.vidar.com/FAQ/FAQ_oppanel.pdf
- **FATO** - Continuous Test mode: press Paper Forward and Paper Reverse together during the Init sequence. The scanner then reboots and re-runs Init in a loop. It stops on the first error, which WIDEsystem reports. You leave this mode with the rear outlet switch. https://web.archive.org/web/20070306044454id_/http://support.vidar.com/FAQ/FAQ_oppanel.pdf
- **FATO** - Firmware Boot mode: hold the Power key during the same window. The Power LED turns red and the others flash. This is meant for recovery after an interrupted firmware update. https://web.archive.org/web/20070306044454id_/http://support.vidar.com/FAQ/FAQ_oppanel.pdf
- NÃO VERIFICADO (dedução): the HP panel has the same Diagnostic/Wait/Ready/Power LEDs (HP manual LED table, 1.3 below), so the key combination probably works on the 815mfp too. Continuous Test would be a way to make an intermittent start or init fault repeat on the bench, with WIDEsystem logging the error.

### 1.3 Same SMPS in a further sibling: Contex ACS aperture-card scanners
- **FATO** - The Contex ACS aperture-card scanner maintenance manual (ASG/MTM/001, 2003-11-28) has the same SMPS section as the wide-format manual: CN3 pins 6-8 at 3.3 V ±0.1, CN2 pins 3-5 at 5.3 V +0/-0.1, 12 V +1/-0, 24 V ±1. It has the same SVR1/SVR2 trimmers and the same F1 F4A fuse. https://manualzilla.com/doc/5999655/cover-page---contex-support
- Dedução: the ACS 4200/4600 aperture-card scanners (Vidar also sold an "ACS 4600") almost certainly use the same Mean Well supply. That makes them one more possible source of a used PPQ-1003D.

### 1.4 Forum and Q&A reports in English (new to this series)
- **RELATO** - Copytechnet, HP 4200 (Q1280A, "Contex Model GC67M"), error 50-195 "stitch write failed" plus "SM firmware error". Kiran Otter blames a dry-rotted rubber O-ring used as the belt of the camera-adjustment motor, which he says a hardware store can supply. The owner says the trouble started after someone left the cameras loose. Not a PSU fault, but it gives the 4200 code. https://www.copytechnet.com/forum/tech-support/hp/132620-system-error-50-195-on-hp-designjet-scanner-4200-and-sm-firmware-error-etc
- **RELATO** - Copytechnet "designjet 815mfp error07144" (2011): question only, no replies. https://www.copytechnet.com/forum/tech-support/hp/57395-designjet-815mfp-error07144
- NÃO VERIFICADO - Fixya title "I have a Contex Chameleon TX 36" scanner that will not power up...no response of any kind". The page returned HTTP 406 and could not be read. https://www.fixya.com/support/t8688668-contex_chameleon

## Fault 2: FireWire Code 10

### 2.1 Only Tx/XL models have FireWire; the Cougar/Atlas 36 does not
- **FATO** - Vidar support page "Atlas 36": Model ID GB67D, "USB 1.1 and SCSI Interfaces". OS list: USB 1.1 or SCSI on Windows 2000/XP/Vista; Mac only with USB. No FireWire. https://web.archive.org/web/20091124035030/http://support.vidar.com/productsupport/atlas36
- **FATO** - Contex TSM FSG/TSM/001: GB67D = Cougar 36 with USB and SCSI interface; GD67D = Chameleon 36 with USB only; GE67D/GF67D (Chroma/Crystal Tx 40) with IEEE 1394 and SCSI (IMDA); GK67D/GL67D/GM67D (Tx 36) with IEEE 1394 and SCSI (IMDA). https://www.scribd.com/document/252620203/FSG-TSM-001-2-4
- **FATO** - Contex local manual FSG/MTM/001, interface-board markings: IMBA (Cougar 25/36), IMBB (Chameleon 25/36/Premier 36), IMDA for all Tx 36, Tx 40 and Magnum XL 54. Controller boards: SUCA (Cougar/Chameleon 25/36), SUCD (Premier 36), SUCB (Chroma Tx 40, Cougar Tx 36), SUCC (Crystal Tx 40, Chameleon Tx 36), SUCG (Premier Tx 36), SUCH (Magnum XL 54); SUCL/SUCM in the Sx 25/XL 42 addendum. Local file `/home/claude/agents/placa/man.txt`, sections 3.7-3.9, and https://www.scribd.com/document/252620203/FSG-TSM-001-2-4 for the model table.
- Dedução: our unit's **SUCF01** and **IMDB01** do not appear in any Contex retail table, so they are probably HP-only variants. A Vidar or Contex IMDA board is the closest electrical relative, but nothing confirms that it is interchangeable.

### 2.2 The scanner ID switch decides which model the scanner says it is
- **FATO** - HP service manual, system error 08-147 (Diagnostic flashing, Ready flashes 3 times): "Error related to the switch setting on the Operators Panel". ID switch settings (0=OFF, 1=ON): cc800ps `00011000`, 815mfp `00011011`, scanner 4200 `00100101`. Error 08-149 (Ready flashes 5 times) = Smart Card invalid, not seated, or the reader is badly connected to the controller board. https://www.scribd.com/document/518970983/cc800-815-4200-series
- **FATO** - Contex local manual section 3.10.4: DIP SW1 to SW8 on the SKD operator panel. Cougar 25 = 0x10, Cougar 36 = 0x11, Chameleon 25 = 0x12, Chameleon 36 = 0x13, Premier 36 = 0x19, Chroma Tx 40 = 0x20, Crystal Tx 40 = 0x21, Magnum XL 54 = 0x22, Cougar Tx 36 = 0x23, Chameleon Tx 36 = 0x26, Premier Tx 36 = 0x27. "An undefined switch setting may cause the 'Invalid Scanner ID' Error Code". The value is stored in flash on the SUC board. If it changes, "all other stored scanner parameters (including Stitching, Basic Calibration and Color Calibration) will be cleared". Local file `/home/claude/agents/placa/man.txt`, section 3.10.4.
- Dedução (bit order taken from the Contex table, where SW1 is the most significant bit): HP 815mfp = 0x1B, cc800ps = 0x18, 4200 = 0x25. None of these is in the Contex retail list, which fits the HP-only SUCF/IMDB boards.
- Dedução, link to Code 10: another report in this series found that the Contex INF matches the 1394 device by the name string the scanner reports (`SBP2\Contex__&HP_815MFP_______...`). Our unit shows its correct name in Device Manager, so the ID switch and SUC firmware are giving a valid identity. The Code 10 then comes after enumeration (start/login), not from a wrong model ID.
- Practical warning (dedução): photograph the ID switch before any panel or board work. A bumped switch silently wipes the calibration (see the error 30/40 notes).

### 2.3 HP and Vidar driver and OS facts
- **FATO** - HP document c00014045: "No scanner was found" → check the scanner is on and the FireWire cable is connected at both ends, then press Rescan. Error (13496) = "initializing or warming up", wait until only the power light is on. Error (-6) = no scanner selected or not present. https://support.hp.com/us-en/document/c00014045
- **FATO** - HP service manual: "No scanner found" Q2-Q3: are the USB or FireWire cables connected? Have you run the Rescue Disk? If yes: 1 - replace the interface cable, 2 - replace the interface board. System error 60-xxx (29 to 34, 82, 83), with Ready flashing 4 times = "The touch screen does not detect the Scanner": run SCANtest 6 Test 7 (Complete Hardware Test) to verify, then replace the interface board. https://www.scribd.com/document/518970983/cc800-815-4200-series
- **FATO** - Vidar OS chart (2011 capture): 64-bit support only for SD, HD, FLEX and e-series models (e.g. Atlas 600e GU67D). The Tx models are not on that list. Legacy WIDEsystem plug-ins only for Windows XP 32-bit and 2000. https://web.archive.org/web/20110214172004/http://support.vidar.com/swcompatibility/default.htm
- **FATO** - Contex "XL & TX Series" page: last WIDEsystem 3.6.3 build 26795 (January 2009), firmware "Version 60 Build 1094", Windows 32-bit only (Vista, XP, Server 2003, 2000), Mac PowerPC FireWire only. The page also lists every Contex/Vidar name pair. https://contex.com/support/xl-tx-series/
- **RELATO** - Copytechnet (2016): a technician upgraded the original Pentium III 850 MHz / 256 MB panel PC from OEM Windows 2000 to retail Windows XP. ELO touch driver 5.5.3 (serial) was needed. Scanner Maintenance and scanning then "works perfectly". He calls the scanner "the equivalent of a Contex Crystal Tx 40". https://www.copytechnet.com/forum/tech-support/hp/105925-designjet-815mfp-designjet-4200-touchscreen-pc
- **RELATO** - Reddit (2026): an owner restoring a Contex Chameleon Tx 36 (GL67D) runs it over **SCSI** on Windows XP, where WIDEsystem and Scanner Maintenance see it. https://www.reddit.com/r/ScanSnap/comments/1wzqn46/looking_for_photos_and_a_few_details_on_a_contex/
- **RELATO** - Same owner, separate post: two PCIe FireWire cards (TI TSB43AB23 behind an ASMedia ASM1083 PCIe-to-PCI bridge) stopped a Dell OptiPlex 7010 from completing POST. He ordered a conventional PCI card with an LSI/Agere controller for the Contex. No FireWire success reported yet. https://www.reddit.com/r/SleepingOptiplex/comments/1wki8wc/dell_optiplex_7010_tower_project_reverse/
- Dedução: the Tx family has a SCSI port on the IMD board (Kiran Otter suggested SCSI too, already known). If our IMDB01 has a SCSI connector fitted, SCSI is a way to test SUC and firmware health without involving the 1394 chip at all.

## Other (camera/profile, equivalents, parts sources)

### 3.1 Camera / light-profile errors 30 and 40 (HP manual)
- **FATO** - Error 30-xxx: if cleaning and Scanner Maintenance were already done → check camera adjustment, replace the camera board if needed. Error 32-xxx: upgrade firmware, check the stitching wire, check camera adjustment, replace the main board. Error 40-xxx: if the lamp does not light → lamp, then driver board, then main board; if it lights → clean and run Scanner Maintenance, then lamp, then camera boards. Error 50-17 to 50-99 → Scanner Maintenance; 50-100 to 50-217 → erase the parameter block, update firmware, run Scanner Maintenance, replace the main board. https://www.scribd.com/document/518970983/cc800-815-4200-series
- **FATO** - Camera-correction errors: run SCANtest 6 Test 9 and look at the light profile. Causes listed include "Corrupted Basic Calibration - Erase the parameter block and run the Scanner Maintenance", and replacing the camera board. https://www.scribd.com/document/518970983/cc800-815-4200-series
- Dedução: a changed scanner ID switch (2.2) also clears Basic Calibration, which would cause the same error 30/40 picture until Scanner Maintenance is run again with a valid sheet.

### 3.2 Model equivalence table (verified pairs)
| Contex | Vidar | Model ID | Interface | Source |
|---|---|---|---|---|
| Cougar 25 | Atlas 25 | GA67D | USB + SCSI | https://contex.com/support/xl-tx-series/ |
| Chameleon 25 | Select 25 | GC67D | USB | https://contex.com/support/xl-tx-series/ |
| Cougar 36 | Atlas 36 | GB67D | USB 1.1 + SCSI | https://web.archive.org/web/20091124035030/http://support.vidar.com/productsupport/atlas36 |
| Chameleon 36 | Select 36 | GD67D | USB | https://contex.com/support/xl-tx-series/ |
| Chameleon Premier 36 | Select M36 | GG67D | USB | https://contex.com/support/xl-tx-series/ |
| Chroma Tx 40 | Atlas 40 | GE67D | 1394 + SCSI (IMDA) | https://contex.com/support/xl-tx-series/ |
| Crystal Tx 40 | Select 40 | GF67D | 1394 + SCSI (IMDA) | https://contex.com/support/xl-tx-series/ |
| Cougar Tx 36 | Atlas P36 | GK67D | 1394 + SCSI (IMDA) | https://contex.com/support/xl-tx-series/ |
| Chameleon Tx 36 | Select P36 | GL67D | 1394 + SCSI (IMDA) | https://contex.com/support/xl-tx-series/ |
| Premier Tx 36 | Select MP36 | GM67D | 1394 + SCSI (IMDA) | https://contex.com/support/xl-tx-series/ |
| Magnum XL 54 | Atlas P54 | GH67D | 1394 + SCSI | https://contex.com/support/xl-tx-series/ |
| Chroma XL 42 | Atlas P42 | GN67D | 1394 + USB | https://contex.com/support/xl-tx-series/ |
| Crystal XL 42 | Select P42 | GP67D | 1394 + USB | https://contex.com/support/xl-tx-series/ |
| Cougar Sx 25 | Atlas SP25 | GQ67D | 1394 + USB | https://contex.com/support/xl-tx-series/ |
| Chameleon Sx 25 | Select SP25 | GR67D | 1394 + USB | https://contex.com/support/xl-tx-series/ |
| (Vidar only) | Atlas H42 / Select H42 | GS67D / GT67D | - | https://contex.com/support/xl-tx-series/ |
| Cougar G600 | Atlas 600e | GU67D | 600e series (64-bit drivers) | https://contex.com/support/g600-series/ |

The interface column for rows 12-15 comes from the Vidar panel guide's icon table (1.2). The table on the Contex page does not give interfaces.

- **FATO** - HP Scanner 4200 42" Q1280A = "Contex Model GC67M" (forum poster's statement of the label). https://www.copytechnet.com/forum/tech-support/hp/132620-system-error-50-195-on-hp-designjet-scanner-4200-and-sm-firmware-error-etc
- Dedução: GC67D is the 25" Chameleon, so HP "M" codes are a separate numbering. GB67M ≠ GB67D.
- **RELATO, conflicting:** Kiran Otter calls the 815mfp scanner a Chroma Tx 40 (already known). pgodfrey calls it a Crystal Tx 40 (2.3). In 2017 Kiran also wrote "GTCO/Calcomp made the scanner on the HP CC800PS/815MFP/820MFP/4200/4500/4520/T1100MFP/T1200 HD & SD scanners". That clashes with the Contex label on our unit. https://www.copytechnet.com/forum/tech-support/hp/119069-maintenance-calibration-sheets-for-hp-designjet-scanner-4200-and-if-possible-4500-too

### 3.3 Which OEM brands actually sold Contex scanners
- **FATO** - Digital Engineering 24/7: "Contex scanners are sold under a variety of names, including Ideal/Contex, Océ, HP, GTCO/CalComp, and Vidar". The same article: "Graphtec scanners are included as part of scan/print/copy systems from KIP and Paradigm Imaging". Colortrac is described as a separate manufacturer. https://www.digitalengineering247.com/article/large-format-scanners-suited-for-engineering
- **FATO** - Contex timeline: Vidar Systems acquired in 2002; Ideal Scanners and Systems acquired in 2007. https://contex.com/insights/contex-100-years-of-inventions
- **FATO** - FLAAR report: Contex scanners were sold in the USA by Ideal and in Europe by HP; HP began with the cc800ps combo (a Contex scanner on a Designjet 800ps). The XES/Xerox scanners carried the "Synergix" name. The report does not say who made them. http://www.wide-format-printers.org/2FLAAR_reports/free/fineart/705732_Wide_Format_Scanners_G_VI.pdf
- **FATO** - GTCO CalComp ScanPlus IV 436CX data sheet (rev 3/05): 36", single 4-linear CCD with 7,500 pixels (RGB triplets + panchromatic B/W), FireWire and USB 2.0, FireWire interface board included, WIDEsystem kit, Smart-Card upgrade, 0.47" (12 mm) media, 180 W. https://cdn.thomasnet.com/ccp/01057019/132596.pdf
- NÃO VERIFICADO (dedução): the 7500 x (3+1) CCD, the smart-card BASIC/PLUS upgrade and the 1394 board all match the Contex Tx 36 description in FSG/MTM/001, so the 436CX is probably a rebadged Tx 36-class unit.
- **FATO** - contexparts.com sells parts "for your Contex, Vidar, GTCO/Calcomp, IDEAL or Oce scanner". https://www.contexparts.com/
- **RELATO** - The Reddit Chameleon Tx 36 owner says calibration sheet P/N 6779D126 "appears to have also been used with some HP DesignJet and Océ" systems; Contex packed P/N 6799D116 / 6799D116R01. https://www.reddit.com/r/ScanSnap/comments/1wzqn46/looking_for_photos_and_a_few_details_on_a_contex/
- Not found: any Ricoh, KIP or Xerox model confirmed as a Contex Cougar/Chameleon/Tx rebadge. Another report in this series (05) found a Polish thread on an Océ TCS 400 (Contex-built) with a similar Device Manager symptom.

### 3.4 Service bulletins
- **FATO** - FSG/TSM/001 rev 2.4 (2006-05-11) lists the family's technical service bulletins: FSG/TSB/001 Camera Alignment (Camera Motor Drive Belt), FSG/TSB/002 Lamp Driver Adjustment, FSG/TSB/003 ATAC Calibration on XL 42, FSG/TSB/004 Camera Spare Part Board 6735D001R01. There is none on the PSU or the interface board. https://www.scribd.com/document/252620203/FSG-TSM-001-2-4
- **FATO** - The spare-part list for the family is SOG/PLS/013 rev 1.8 (covers Cougar/Chameleon 25/36, Premier 36, Tx 40, Tx 36, Magnum XL 54, Sx 25). Not found online. https://www.scribd.com/document/252620203/FSG-TSM-001-2-4
- Dedução: TSB/001 (camera motor drive belt) matches Kiran's O-ring explanation for error 50-195 on the 4200 (1.4).

### 3.5 PPQ-1003D substitute and Contex part numbers
- **FATO** - contexparts.com discontinued list includes "Switch Mode Power Supply, Adjusted | 0080A058R01", "85W SMPS, Triple Output | 0080A062R01" and "Power Supply (SMPS) – 1 | 0080A074R01". It also lists "IMGA, Interface Module, IEEE 1394 and USB | 6841A001R01", "IMHA ... IEEE 1394 and USB | 6746D001R01", IMBA 6734D001R01, IMBB 6734D002R01, SUCA 6732D001RA1, SUCD 6732D004RA1, LMEA 6741A001R01. https://www.contexparts.com/discontinued-model/
- NÃO VERIFICADO (search snippet only) - A Scribd snippet of FSG/TSM/001 shows "SMPS (0080A058R01) F4A, IEC127-2/2, UL R/C, 5 x 20 mm. 0177A060202" and "Switch Mode Power Supply, Adjusted CTX-Z07H, 68W SMPS, Triple Output". The spare-part pages did not load in the scraped copy. https://www.scribd.com/document/252620203/FSG-TSM-001-2-4
- Dedução: 0080A058R01 ("Adjusted", fuse F4A) is very likely Contex's own part number for the factory-trimmed PPQ-1003D used in this family. It is discontinued. No Contex or HP document found names a different supply as a drop-in substitute.
- **FATO** - LPS lists the refurbished Q1278-60072 on eBay at US$ 89.06 with seller notes "Refurbished and tested", item specifics "Country of Origin: China", 30-day returns. https://www.ebay.com/itm/377694347677
- **FATO** - A UK eBay seller lists Q1278-60072 as "New" for US$ 70 or best offer, with compatibility cc800ps, 4200 and "DesignJet 4500 Series" and "Country of Origin: Denmark". The 4500 claim contradicts the dealer lists in report psu/04 (4500 uses Q1277-60090). https://www.ebay.co.uk/itm/167979655856
- **FATO** - A US eBay listing sells an "HP CAMERA Mother Board Fire Wire Power Supply Etc Parts Lot DESIGNJET 815 MFP" as "For parts or not working", US$ 299, no returns. https://www.ebay.com/itm/256269054186
- **FATO** - eBay.com search for "PPQ-1003D": 0 results on 2026-12-05. https://www.ebay.com/sch/i.html?_nkw=PPQ-1003D
- **FATO** - Hess Computers lists the LMEA board (6741A001R01) as fitting Contex Cougar/Chameleon 25/36, Premier 36, Magnum 54, Crystal/Chroma 40 and Vidar Atlas/Select 25/36/40/54. That is one more cross-brand confirmation that the LME is shared. https://www.hesscomputers.com/Contex_ideal_wide_format_large_format_scanners_parts_consumables.html

## Searches run

All in English unless noted. Tools: Firecrawl search and scrape, Wayback Machine through Firecrawl, ScrapeCreators Reddit, eBay providers.

1. `site:copytechnet.com 815mfp`
2. `Vidar "Atlas 36" scanner power supply` (0 results)
3. `"Vidar" "Select 36" OR "Atlas P36" OR "Select P36" OR "Atlas 600e" scanner`
4. `"Cougar 36" OR "Chameleon 36" Contex scanner problem` (0 results)
5. `site:copytechnet.com "4200" scanner designjet`
6. `site:copytechnet.com contex scanner`
7. `site:copytechnet.com "cc800ps" OR "cc800" OR "vidar" OR "chroma tx"` (0 results)
8. `copytechnet "Designjet 815mfp / Designjet 4200 Touchscreen PC"`
9. `"GB67M" OR "GC67M" Contex HP scanner` (0 results)
10. `"Q1278-60072" OR "Q1278-60015" power supply scanner`
11. `Contex OEM scanner Océ Xerox KIP rebrand wide format "Contex" manufactured`
12. `Vidar Systems IDEAL Scanners Contex acquisition history`
13. `Océ "TC4" OR "CS4036" OR "CS4042" scanner Contex`
14. `site:contexparts.com power supply`
15. `Contex scanner "power supply" "6799D" OR "6700D" OR "0040D" Chameleon Cougar`
16. `"0080A058" OR "0080A058R01" Contex`; `"0080A058R01"`; `Scribd FSG/TSM/001 "0080A058R01" SMPS F4A`
17. `"PPQ-1003D" OR "PPQ-1003" scanner replacement OR substitute OR equivalent`
18. Wayback: vidar.com → /wideformat/ → sitemap → support.vidar.com → FAQ → FAQ_oppanel.pdf → productsupport/atlas36, atlasp36 (not archived), atlas40 (not archived) → swcompatibility
19. `"support.vidar.com" FAQ firewire OR 1394 OR "power supply"`
20. `Contex scanner FireWire "IEEE 1394" troubleshooting "WIDEsystem" not detected driver`
21. `"815mfp" OR "scanner 4200" firewire "code 10" OR "yellow exclamation" OR "not recognized"`
22. Reddit (ScrapeCreators): `815mfp scanner`, `Contex scanner firewire`, `Designjet 4200 scanner`, plus two threads read in full
23. `Océ scanner "made by Contex" OR "manufactured by Contex" OR "Contex OEM"`
24. `Xerox wide format scanner Contex OEM "Xerox" "Contex" 6204 OR 8825 OR "Wide Format Scan System"`
25. `"IDEAL Scanners" "Contex" OEM history "Ideal" wide format scanner brand`
26. `Océ scanner "Contex" Chroma OR Crystal OR Cougar OR Chameleon OR "Tx 40" rebadged`
27. `GTCO CalComp wide format scanner Contex "ScanPlus" OR "Cougar" OR "Chameleon"`
28. `ebay "PPQ-1003D" OR "PPQ-1003" Mean Well power supply`
29. `ebay Contex scanner power supply "Chroma" OR "Crystal" OR "Cougar" OR "Chameleon" OR "Vidar" SMPS`
30. eBay UK/DE provider: `PPQ-1003D` (UK, DE), `Q1278-60072`, `Q1278-60015`, `Contex scanner power supply`; eBay.com pages `PPQ-1003D`, `815mfp power supply`
31. `site:eevblog.com OR site:badcaps.net Contex scanner OR "815mfp" OR "PPQ-1003"` (0 results)
32. `site:fixya.com OR site:ifixit.com "815mfp" OR "scanner 4200" OR "cc800ps" OR "Contex" scanner`
33. `support.hp.com "Designjet 815mfp" scanner troubleshooting document power firewire`
34. `site:widescansystems.com power supply OR SMPS OR "815mfp" OR "4200"` (0 results)
35. `"Contex" wide format scanner power supply repair not starting forum`
36. `"Vidar" scanner "firewire" OR "1394" not detected "Atlas" OR "Select" OR "Titan" driver problem`

## Not found

- Any English forum, EEVblog, Badcaps, iFixit or Reddit thread about a PPQ-1003D start fault in a Vidar, GTCO/CalComp, Océ or Ideal-branded scanner.
- Any English report of FireWire Code 10 on a Vidar Atlas P36 / Select P36 / Atlas 40 / Select 40, or on a GTCO ScanPlus IV.
- Vidar knowledge-base articles: the FAQ was a search form, and the individual entries (support.vidar.com/FAQ/NNNN.htm) were not reachable without the search.
- Vidar "Technical Restricted Support" and Contex "service information" or "error codes" pages: password-protected.
- Archived Vidar support pages for Atlas P36 and Atlas 40: not in the Wayback Machine.
- The Contex spare-part list SOG/PLS/013 and the text of TSB/001-004.
- A documented direct replacement for the PPQ-1003D in any Contex, Vidar or HP document.
- Any Ricoh, KIP or Xerox product confirmed to be a Contex Cougar/Chameleon/Tx rebadge (KIP used Graphtec).
- The Fixya "Chameleon TX 36 will not power up" answer: the page returned HTTP 406.
- Any current eBay listing of a bare PPQ-1003D (US, UK, DE).
