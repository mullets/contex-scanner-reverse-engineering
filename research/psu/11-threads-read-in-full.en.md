# 11 - Forum threads read in full (round 2)

Versão em português (principal): [11-threads-read-in-full.md](11-threads-read-in-full.md)

Date of research: 2026-12-05. Scope: every page and every post of the threads listed in reports 03 and 04, plus new threads found by searching. Everything below is anecdote: REPORTED by third parties, not measured on our unit, and no cause is established for our PPQ-1003D.

## Resumo (pt-BR)

- Todos os tópicos-alvo foram lidos por inteiro: copytechnet (8 tópicos), elektronikforumet (2 páginas, 26 posts) e HP Community (2 tópicos; um terceiro está arquivado e ilegível). Nenhum deles termina com uma peça defeituosa identificada na fonte.
- Achado novo 1: tópico romeno (elforum.info, 3 páginas, 36 posts, 2011) sobre uma PPQ-1003D com placa marcada "PPQ-1003-R4". Traz a lista de componentes mais completa já publicada (MOSFETs, diodos, optoacopladores PC123S, amplificador 6358, TL431, tiristor BT169D da proteção, zeners de 3,6 V e 5,4 V, eletrolíticos pequenos do primário) e medições (14,6 V no pino 7, 33 kHz). Terminou sem conserto.
- Achado novo 2: oficina espanhola (Electronica Pascual, 2013) consertou várias PPQ-1003-R4 de scanners HP 815mfp e lista como defeitos mais frequentes: não liga, tensões erradas e "partida aleatória ou dependente da temperatura". Não diz qual peça.
- Achado novo 3: tópico do próprio dono de jan/2026: a fonte foi revisada e recapeada por profissional e a placa de interface foi trocada, mas o scanner continua exigindo religar o conector na placa SUC. O tópico de nov/2024 confirma 5,5 V (ajustado para 5,3 V) e 3,3 V em 2,9 V.
- No caso do outro 815mfp (2023), o ventilador e a lâmpada partiram quando o conector da placa principal foi DESLIGADO, e o painel só subiu ao religar. Isso é observação do autor do post, sem medição.
- Nos dois casos de fonte em soluço/tensão baixa (sueco e romeno), os eletrolíticos pequenos do primário (2 x 1 µF/50 V, 4,7 µF/50 V, 470 µF/25 V) foram apontados por terceiros, mas nunca foram trocados: a hipótese ficou sem teste público.
- Anúncios ligam a placa PPQ-1003-R4 também ao código HP Q1277-60090 (scanners posteriores), o que amplia as fontes de reposição.
- Não lidos: anexos (fotos, PDF) do copytechnet, imagens da HP Community e do blog espanhol, e um tópico HP arquivado (5708909). Buscas em Reddit, badcaps, EEVblog, fóruns russos, poloneses, alemães e chineses não acharam nada novo.

Labels: **VERIFIED** = text read on the fetched page. **UNVERIFIED** = search snippet or listing summary only. **REPORTED** = a poster's statement; **INFERENCE** = my reading, not a source statement.

---

## A. Copytechnet (HP forum)

Kiran Otter is a "Service Manager" member who states he owned and serviced one of these scanners; Plotterguy is an owner repairing three 815mfp scanners; the Nov 2024 and Jan 2026 posts are by the owner of our unit ("the owner" below).

### A1. "HP Designjet 815mfp Wide Format Scanner WON'T TURN ON! HELP!"
- URL: https://www.copytechnet.com/forum/tech-support/hp/70307-hp-designjet-815mfp-wide-format-scanner-won-t-turn-on-help (page 2: same URL + `/page2`)
- Pages: 2. Posts: 16. Read: both pages, all 16 posts. VERIFIED. Attachments (2 manual diagrams, 10 photos): could not be downloaded.

| # | Date | Handle | Content (REPORTED) |
|---|---|---|---|
| 1 | 2012-12-10 | jdichter | Scanner shut down after calibration; dead the next day. The smaller power board under the glass was tested for blown parts, nothing found. Other cords and outlets tried. Slight ticking; no board LEDs. Never posted again |
| 2 | 2012-12-10 | JustManuals | Advert for a service manual |
| 3 | 2022-12-18 | Plotterguy | Same symptom on his 815. Replaced "the power board under the top cover": no improvement |
| 4 | 2022-12-18 | D Hook | Asks if the monitor comes on |
| 5 | 2022-12-18 | Plotterguy | Panel PC boots and shows no scanner found. Console LEDs on, not flashing. Lamp on. Feed jogs only in increments. FireWire seated. 2 photos |
| 6 | 2022-12-18 | Kiran Otter | Thinks the scanner fails to boot, so likely main PCA; but says the PSU in these is "notoriously bad" and to check its voltages even though it powers up. Attaches two service-manual voltage diagrams |
| 7 | 2022-12-18 | Plotterguy | Will test |
| 8 | 2022-12-20 | Plotterguy | PSU "checked out 100%" (no figures given). Console now shows green power and amber hourglass. Panel PC still does not see the scanner. On the board at the right: amber LED blinking at position 04, solid green at 05, no red at 03. Fan runs, lamp on. Asks what the card holder is. 4 photos |
| 9 | 2022-12-21 | Kiran Otter | Says it is now booting. Suggests holding the FireWire cable in different positions; he once had to jam paper in the connector; his board eventually failed. Try SCSI if fitted. Points to LPS for board Q1278-60015. If not that, main PCA, though the LEDs described are normal |
| 10 | 2022-12-21 | Plotterguy | Will work across the machine before buying parts; has two more scanners |
| 11 | 2023-01-04 | Plotterguy | **815mfp no. 2**: nothing at switch-on. Both power boards "checked out good". Unplugging the power connector of the main board (right side) made the fan run and the lamp come on; plugging it back made the console LEDs light and the scanner boot to panel (board LEDs green and orange). He calls this a trick he found "lately". After warm-up: paper-feed LED blinks green every 3 s, "man" icon red. Scanner Maintenance: stitching message, then "SUA board error", "SCSI Status good", internal error "SCU board error", looping. 4 photos |
| 12 | 2023-01-04 | Kiran Otter | Cannot map SUA/SCU. Board order left to right: SMPS, LME, SUC, IMB; cameras CBE/CBF. The 815mfp scanner is a Contex Chroma Tx 40. From the re-plug description he would "maybe suspect" a weak PSU and replace it first even if it works at times. Thinks the board errors may come from hot-plugging the supply |
| 13 | 2023-01-04 | Plotterguy | Reads the Contex manual as naming the Tx 40 interface board SUCx and will focus there because of the re-plug; will re-check the PSU. Scanner no. 1 boots but does not see the control panel; swapping panels did not help |
| 14 | 2023-01-04 | dalewb74 | Asks about firmware update |
| 15 | 2023-01-05 | Plotterguy | Has only the 2 original CDs |
| 16 | 2024-11-22 | the owner | Asks whether the connection issue was fixed. No answer |

- Measurements: none numeric. "Checked out" twice without values; LED states as above.
- Parts named or replaced: "power board under the top cover" replaced, no change (#3); interface board Q1278-60015 suggested; PSU replacement suggested, not done.
- Hypotheses: main PCA (Kiran, technician opinion); weak PSU (Kiran, technician opinion, explicitly tentative); FireWire connector/interface board (Kiran, from his own unit); interface/SUC board (Plotterguy, owner guess).
- Outcome: none. Plotterguy promised to report and did not.
- INFERENCE: in post 11 the fan and lamp started when the board connector was pulled, not when it was put back. Fan and lamp are 12 V loads on the LME board per the manual. One reading is that the supply (or the LME) only came up once the SUC load was removed; another is that the LME is held off by a signal from the SUC. The post does not allow choosing. It is the only published description of the order of events.

### A2. "Issue connect with HP DesignJet 815MFD Scanner (Scanner 4200?)" (owner's thread, Nov 2024)
- URL: https://www.copytechnet.com/forum/tech-support/hp/1588840-issue-connect-with-hp-designjet-815mfd-scanner-scanner-4200
- Pages: 1. Posts: 9. Read: all. VERIFIED. Not independent evidence (our unit).
- Measurements (REPORTED by the owner, 2024-11-20): "5.3 V" rail read 5.5 V before adjustment and 5.3 V after; 3.3 V rail read 2.9 V, with the question of how to adjust it. No later post in the thread says 3.3 V was corrected.
- Other statements by the owner: original Windows 2000 panel PC, HP software 3.0.1; device listed by name with Code 10; WIDE software does not find it; FireWire cable replaced; second PC and FireWire card tried; FireWire port checked with a multimeter; interface board recapped, no change; a 2011 MacBook Pro recognises the device; front panel shows the amber "waiting" light; on the main board the green LED is steady and the yellow blinks slowly; considering replacing the Texas Instruments IC on the interface board.
- Kiran Otter (technician): Code 10 is a driver matter; uninstall, unplug, re-detect. FireWire sockets on the scanner are flimsy; he wedged a folded card under the plug; later his I/O card failed for good. Check the smart card behind the front strip is seated; he believes the PC will not recognise the scanner without it. The amber light probably means the scanner wants camera stitching and should not block communication. His own scanner stopped talking to any PC and was scrapped. Says other interface-board versions have USB; gives Q1278-60015 as "the USB version" and Q1277-60004 as FireWire, while saying he may be wrong. Recommends a later Contex/HD Pro scanner instead. Names widescansystems.com as a source.
- Outcome: none.
- Note: report 04 found the Wide Image Solutions listing for Q1278-60015 describing it as the FireWire board, and in A3 Kiran himself calls Q1278-60015 "the interface board". The USB identification is unconfirmed.

### A3. "HP 815MFP - Scanner problem :/" (owner's thread, Jan 2026) - NEW, not in round 1
- URL: https://www.copytechnet.com/forum/tech-support/hp/1648425-hp-815mfp-scanner-problem
- Pages: 1. Posts: 3. Read: all. VERIFIED. Not independent evidence (our unit).
- 2026-01-28, the owner (REPORTED): same Code 10 picture. Adds that the scanner does not power up normally and only initialises after the power cable is disconnected and reconnected "directly on the main board (SUC)". Steps since 2024: interface board replaced, no change; PSU sent for professional service, tested, declared within specification and recapped; waiting for a new FireWire card.
- 2026-01-29, dalewb74: link to a generic Code 10 video (not watched).
- 2026-02-22, Kiran Otter (technician): on his units the weight of the FireWire cable slowly pulled the connector off the board; lifting the cable restored communication; his attempt to repair the board failed. Suggests another I/O board and says the main board may still be suspect. Part numbers given: interface Q1278-60015, main Q1261-60002.
- Measurements: none numeric.
- Outcome: none.
- Notes: (1) the re-plug symptom is stated as persisting after a professional recap of the PSU; which capacitors were replaced is not stated. (2) Kiran's main-board number Q1261-60002 differs from the partshere list in report 04 (Q1278-60002 / -69002).

### A4. "hp designjet scanner 4200 is not reconized"
- URL: https://www.copytechnet.com/forum/tech-support/hp/90579-hp-designjet-scanner-4200-is-not-reconized
- Pages: 1. Posts: 5 (2014, plus one 2024 question by the owner). Read: all. VERIFIED.
- javier4065: software does not detect the scanner; later says only the panel reports no scanner. NeoMatrix asks for details. Kiran Otter: FireWire cables and connectors are "notoriously flimsy"; try another cable, do not let it hang, especially at the scanner end.
- No measurements, no parts, no outcome.

### A5. "HP 815mfp" (driver thread)
- URL: https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/99935-hp-815mfp
- Pages: 1. Posts: 4 (Aug 2015). Read: all. VERIFIED. 2 images not viewed.
- pgodfrey: his 815mfp works on the original Windows 2000 panel PC. On XP/Vista/7 with the FireWire card moved over, the generic SBP2 driver blue-screened every time; WIDEsystem contained no usable driver; Contex suggested the Crystal Tx 40 driver, which did not work; one old Vista disk worked once. Itanic (says he has worked on these): no newer driver means a dead end. pgodfrey then solved it (see A6).
- No power-supply content. Outcome: solved by manual driver selection.

### A6. "How to install an HP4200/815mfp scanner on Windows 7"
- URL: https://www.copytechnet.com/forum/tech-support/hp/99971-how-to-install-an-hp4200-815mfp-scanner-on-windows-7
- Pages: 1. Posts: 1 (2015-08-06). Read. VERIFIED. PDF attachment (819.7 KB) not downloadable.
- pgodfrey's procedure (REPORTED working on Windows 7 64-bit): install WIDEsystem 3.9.1 build 38072; in Device Manager the scanner appears as "Contex hp815mfp IEEE 1394 SBP2 Device"; update driver manually, class Imaging devices, manufacturer Contex A/S, model "HP Scanner (1394)"; accept the warnings. The old Contex download link in the post was not tested.
- Relevance: gives the exact device string a healthy unit enumerates with, and shows that a wrong driver binding alone produces a non-working device.

### A7. "HP Designjet 815MFP Scanner error"
- URL: https://www.copytechnet.com/forum/tech-support/other-brands/56890-hp-designjet-815mfp-scanner-error
- Pages: 1. Posts: 1 (2011-11-17, jonbonse). Read. VERIFIED. Asks about scanner error 32; no replies.

### A8. "Designjet 4500 HD Scanner" (panel PC supply, not the scanner SMPS)
- URL: https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/179088-designjet-4500-hd-scanner
- Pages: 1. Posts: 14 (Feb 2024). Read: all (round 1 could not fetch it). VERIFIED. 3 photos not viewed.
- D Hook: panel PC boot loop, then long beeps and dark screen after 8 months unused. A shop tested the PC supply as OK. RAM reseated and replaced, CMOS battery replaced: no change. Opening the supply showed bulging capacitors; a new supply cured it at once. Original unit: Kentek FATX250 (250 W).
- Lance15: T1100 MFP panel PC with no power; its FSP180-50PLA (180 W) had the 5 V rail shorted; replaced with the same model. Says LPS sent the wrong panel-PC supply twice.
- Kiran Otter: suspected RAM seating, then the hard drive.
- Relevance: different supply (ATX in the panel PC). Kept only as one more anecdote where a supply passed a shop test and was still the fault.

---

## B. Svenska ElektronikForumet - "Nätdel Mean Well PPQ-1003D"

- URL: https://elektronikforumet.com/forum/viewtopic.php?t=64015 and https://elektronikforumet.com/forum/viewtopic.php?t=64015&start=15
- Pages: 2. Posts: 26 (28 Jan - 8 Feb 2013). Read: both pages, all 26 posts, to the end. VERIFIED.
- Photos: none were posted. rikkitikkitavi asked for pictures on 3 Feb; the owner answered with part markings only. No component list beyond three ICs. No schematic.

Chronology (REPORTED):
1. Sforskarn (hobbyist, no SMPS experience by his own statement): HP Designjet cc800ps scanner scrapped because it would not start; no panel LED, no fans. Supply labelled Mean Well PPQ-1003D. No output is steady, all "wander"; the on-board LED blinks. Same with the output connectors attached or removed. Guesses a primary-side fault because all rails are affected. Distributor price 2700 SEK.
2. maDa: replace it with a PC supply plus a separate 24 V unit. hcb (moderator): look for swollen electrolytics.
3. Sforskarn: no bulging or leaking capacitors. Prefers to repair. HP gave a user manual but refused a schematic; an HP contact guessed about 4000 SEK fitted.
4. PHermansson: check solder joints. Sforskarn: no cold joints, no burnt parts, no broken tracks, all diodes checked with an ohmmeter, fuse intact.
5. Mathias@Åland (says he has repaired a number of SMPS, none of this model): measure or replace the small electrolytic next to the primary switching IC, which feeds the IC at start; commonly fails when mounted in a hot spot.
6. bizon: Mouser has the unit for about 1000 SEK; otherwise replace the capacitors on the 5 V and 3.3 V outputs, since those appear to be the regulated ones.
7. Sforskarn to Mathias: the supply does start, it just does not regulate. kimmen: capacitors can be bad with no visible sign. ElectricNooB / rikkitikkitavi: side discussion about an ESR meter kit (an instrument reading 22 mΩ on parts specified at 60 mΩ maximum; not about this supply).
8. 1 Feb, Sforskarn: replaced all electrolytics on the 3.3 V and 5 V outputs. No result. Hears a faint ticking.
9. RoPa: ticking means repeated start attempts; check over-current and over-voltage protection; an oscilloscope would show it; faults can be on the primary or in the transformer; check flyback diodes and ceramic snubber capacitors at the diodes.
10. Sforskarn: protections should not matter with no load; behaviour is identical loaded or alone. No oscilloscope.
11. RoPa: a protection may be faulty and tripping needlessly, or tripping correctly and masking the fault. Asks: output values, tick rate, diodes, 400 V on the primary capacitor, a polyfuse stuck open. Use the application notes of the ICs.
12. Danny: either a secondary short or missing feedback. Measure rectifier cathodes to secondary ground; replace the optocoupler.
13. rikkitikkitavi: also thinks secondary short with over-current trip and restart; the tick is the transformer being magnetised at each start. Argues a broken feedback loop would give full voltage or zero instead.
14. 3 Feb, Sforskarn: optocouplers are PC123; two ICs, FAN4803CP2 and HA17358A.
15. 5 Feb, Sforskarn: all outputs rise to about two thirds of nominal, drop to zero, and repeat endlessly. After the capacitor change the LED blinks at a clearly lower rate.
16. 7 Feb, Sforskarn: tick and LED blink are synchronous, about 70 per minute.
17. 8 Feb, RoPa (last post): that period resembles the PFC soft-start time in the datasheet application example; after soft-start it should begin switching but drops out. Would measure every part of the optocoupler feedback loop.

- Measurements: outputs reach about 2/3 of nominal then 0; about 70 cycles per minute (roughly 0.86 s period); blink rate lower after output recap than before (no figure); identical loaded and unloaded.
- Parts named: FAN4803CP2, HA17358A, PC123 (plural). Parts replaced: all electrolytics on the 3.3 V and 5 V outputs (values not given).
- Parts suggested and never reported as checked: small electrolytic beside the primary IC; optocoupler; rectifier diodes for shorts (diodes were "ohmed OK" earlier); snubber ceramics; 400 V on the bulk capacitor.
- Outcome: none. The thread stops after RoPa's post; the owner never reported a fix or a replacement.

---

## C. HP Support Community

### C1. "Problem with DesignJet 815MFD Scanner 4200: Device Recognized but Not Communicating"
- URL: https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Problem-with-DesignJet-815MFD-Scanner-4200-Device-Recognized/td-p/9241764
- Pages: 1. Posts: 1 (2024-11-19, the owner's post). Read. VERIFIED. 4 photos not viewed. Thread locked, zero replies.
- Content (REPORTED): same Code 10 description as A2. States the PSU was tested and all outputs were within specification. This was written one day before the copytechnet post that records 5.5 V and 2.9 V, so the two statements by the same author do not agree; the copytechnet one carries the numbers.

### C2. "Designjet 4200 wide format scanner drivers"
- URL: https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Designjet-4200-wide-format-scanner-drivers/td-p/5484238
- Pages: 1. Posts: 5 distinct (Feb - Aug 2016; the "solution" post is shown twice). Read: all. VERIFIED.
- 610bob: panel PC died; cannot obtain the scanner software CD Q1279-61001. jasonmiamifl: HP no longer offers the driver. Two more users ask for XP drivers. Mikeg81 (HP employee, speaking personally): there are no drivers; without the original touch panel, contact Contex for licensed software; refers to another thread (C3).
- No power or hardware content.

### C3. "HP DesignJet 4200 Scanner" (message 5708909)
- URL: http://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-and-Digital-Press/HP-DesignJet-4200-Scanner/m-p/5708909
- NOT READ. The site redirects to an "Archived" page with no content. The Wayback Machine has no capture for either URL form (checked through an archive lookup); a direct archive fetch was blocked.

### C4. Other HP Community hits
- No other 815mfp / 4200 / cc800ps scanner thread about Code 10, power or "recognised but not working" was found. Search hits were printer threads (Designjet 800ps not powering on, T1600, T520, 110plus) and are out of scope; they were not read.

---

## D. New sources found in this round

### D1. elforum.info (Romania) - "FAN4803 (ML4803)" - a PPQ-1003D with low outputs
- URL: https://www.elforum.info/topic/33851-fan4803-ml4803/ (pages 2 and 3: add `page/2/`, `page/3/`)
- Pages: 3. Posts: 36 (15 + 15 + 6; Apr 2010 - Dec 2013). Read: all three pages, all posts. VERIFIED. Attachments mentioned in the text (FAN4803 datasheet, three oscillograms, two scope photos of pin 7, a hand-drawn schematic of the IC supply, photos of a capacitor tester, a PDF booklet) are no longer present in the page HTML.
- Who: Cat6 is the repairer (methodical, has a scope, no ESR meter, by his own words little transformer experience). nostrom is an experienced TV repairer. danb1974 opened the thread about a different supply and appears experienced with this IC.

Chronology (REPORTED):
1. 2010-04-02, danb1974: a Chinese 230 V to 48 V supply with a sanded 8-pin PFC+PWM IC matching the FAN4803 pinout; it died over time from heat that ruined all small and medium electrolytics. Asks for an equivalent IC.
2. 2011-03-25, Cat6: supply with FAN4803, outputs 3.3 V 10 A, 5 V 10 A, 12 V 2 A, 24 V 0.3 A. Voltages are low and it delivers no power when connected to its equipment (equipment not named). Measured passive and active parts on both sides, then replaced the FAN4803 (cost 39 lei): same fault. Suspects shorted turns in the transformer.
3. 03-28, Cat6: differences from the datasheet circuit on page 10: one MOSFET drives the main transformer; start-up is a single 15 k resistor from the 100 Hz rectified voltage (taken before diode CR1) feeding a transistor with a 13.6 V zener on its base, whose emitter supplies C11. All primary parts checked good. Fed 4-5 V and 10-11 V into the secondaries to test the dual diodes: good.
4. nostrom: SMPS generally do not run without load; check the output-voltage monitoring circuit.
5. Cat6, full description: dummy-load resistors 27 Ω on 3.3 V, 51 Ω on 5 V, 270 Ω on 12 V (2-3 W each). Primary: 2SK2850 switches the main transformer; 2SK1940 is the PFC switch on inductor/transformer L2, whose secondary feeds the FAN4803; 2SC4242 is the start-up transistor. Secondary: 2 x SBL3040PT (3.3 V and 5 V), BYQ28X200 (12 V), AN7924 regulator for 24 V wired with its output to ground and its ground pin to +24 V; these four on the heatsink. 3.3 V is derived from the same winding as 5 V using a 2SA1020 PNP and a TL431. Regulation: IC "6358" (dual op-amp, LM358 pinout) drives the LED of a PC123S optocoupler. A second optocoupler is fed from the 3.3 V and 5 V rails through two zeners, 3.6 V and 5.4 V, and conducts on over-voltage. All zeners, resistors, capacitors (capacitance meter, removed from board) and small diodes tested. The transformer ran hot; primary 0.6 Ω.
6. 03-29, Cat6: the board is marked PPQ-1003-R4 on both sides and on capacitor C1 (400 V); from the specification he identifies it as PPQ-1003D.
7. nostrom: does not believe the transformer is damaged. Check or replace the output capacitors and the optocouplers; check the OVP circuit.
8. 04-01, Cat6: oscillograms of transformer primary and of the 5 V and 12 V secondaries show 33 kHz, whereas he reads the datasheet as 67 kHz / 134 kHz for the CP2 suffix. Takes the low frequency as a sign of a shorted winding.
9. danb1974: without an ESR meter, replace every electrolytic except C1; small ones can be bad without bulging. Scope pin 7 to see if it sits steady or swings between the IC's on and off thresholds; see whether the low outputs are steady or fluctuating; check the primary snubber if the transformer overheats; look for spikes on pin 6; last, the feedback circuit.
10. 04-04, Cat6: pin 7 is steady at 14.6 V, not fluctuating, but very noisy. Pin 6 shows no voltage, and nothing at start that would latch the IC off. Snubber good (resistor in series with a diode, 10 nF across the diode). Outputs steady, low and noisy. One optocoupler is on all the time; the other only on over-voltage. On the primary the over-voltage optocoupler's transistor fires a BT169D thyristor.
11. 04-05, Cat6: has ordered a new supply (250 lei, two months, from Thailand).
12. danb1974: asks whether the IC's filter capacitor was replaced; suspects the IC is running in bursts for lack of filtering.
13. 04-08, Cat6: on auto-scale pin 7 shows no periodic shape. Posted pin 7 at plug-in and at unplug, and a drawing of the IC supply: the capacitor beside the IC "is good"; start-up via 2SC4242, then supply from the PFC circuit. Transformer removed for unwinding.
14. nostrom: thinks the transformer is good; have a TV shop test it first.
15. danb1974: would replace the two 1 µF/50 V and the 4.7 µF/50 V before anything else, and the 470 µF/25 V at the same stage; the two 1 µF are the most suspect if the IC supply misbehaves. Notes the unusual choice of feeding the IC from the PFC inductor instead of a winding on the main transformer.
16. 04-12, Cat6: the two 1 µF, the 4.7 µF and the 470 µF read correct on his capacitance meter, so he considers them good. The transformer, once opened, is good: 36 primary turns, copper-strip secondaries.
17. 04-13, danb1974: Cat6 has misunderstood; without an ESR meter those capacitors must be replaced whatever the capacitance reads, because ESR can be ten times higher with capacitance still near nominal.
18. 04-28 and 05-03, Cat6: new ferrite arrived. Every part on both sides checked, none defective, shorted or dried. He drew a schematic from the board (not posted in the surviving page). Gives up: "Il las balta". Transformer not reassembled.
19. Dec 2013, catalin004: has a supply (model not stated) with a dead FAN4803; already replaced the electrolytics. danb1974: a very low resistance on the IC supply means the IC is dead; replacements about 6 USD from China or 13 GBP in Europe; again advises replacing or ESR-testing all small electrolytics; sells a FAN4803CP1.

- Measurements: pin 7 (VCC) 14.6 V steady, noisy; pin 6 no voltage; switching 33 kHz seen at the transformer; outputs low and steady (no values); transformer primary 0.6 Ω, 36 turns; dummy loads 27 / 51 / 270 Ω; OVP zeners 3.6 V and 5.4 V; start zener 13.6 V; start resistor 15 k.
- Parts replaced: FAN4803 (no change). Transformer unwound (found good). No capacitor was replaced.
- Outcome: unresolved; unit abandoned and a new supply ordered.
- INFERENCE: (1) this is the only public component-level description of the PPQ-1003 "R4" board and it matches the Swedish markings (FAN4803CP2, PC123, a 358-type dual op-amp). Our board should be checked against it before ordering parts. (2) The description matches the datasheet block diagram in report 01: active start circuit, two optocouplers, OVP latch on the primary (here a BT169D thyristor). The 2SA1020 + TL431 on the 3.3 V output is probably the control of the 3.3 V post-regulator; the poster did not mention a mag-amp core. (3) The low-output, non-cycling behaviour here differs from the Swedish hiccup and from our intermittent start. (4) The small primary electrolytics were suspected twice by the most experienced poster and were never replaced, so this thread neither supports nor refutes them.

### D2. Electronica Pascual blog (Spain) - "Reparar Fuente PPQ-1003-R4"
- URL: http://electronicapascual.com/blog/?p=2133
- Single post, 4 June 2013, no comments. Read in full. VERIFIED. All five images are dead links (old Dropbox public folder), so the pictured boards and the data table could not be seen.
- Content (REPORTED by a repair workshop): the post shows the repair of several quad-output switching supplies model PPQ-1003-R4 used in HP 815mfp wide-format scanners; a caption mentions four units on the bench. It lists the most frequent faults as: will not switch on, output voltages not correct, and "encendido aleatorio o dependiente de la temperatura" (random or temperature-dependent start).
- No measurement, no part named, no method. Outcome: implied repaired, not stated per unit.
- Relevance: the only source found that (a) comes from someone who repaired several of these units and (b) names random or temperature-dependent start as a typical fault of this exact supply in this exact scanner. It does not say what cures it. The workshop might be worth contacting (my suggestion).

### D3. Listings that tie PPQ-1003-R4 to HP part numbers
- https://ramautomations.com/products/mean-well-ppq-1003-r4-power-supply-pcb-q1277-60090 - "Mean Well PPQ-1003-R4 Power Supply PCB Q1277-60090", described as "PSU SV for Q1277A/Q6685A Rev A", USD 999, shown in stock. Read through a machine summary of the fetched page, not the raw page.
- https://www.snshipspare.svship.com/productDesc.php?pid=14042 - same title and description, "New - Open Box", quote only. Read through a page summary.
- https://thebestpartinc.com/en-gb/product/ppq-1003-r4 - title only: "PPQ-1003-R4 PPQ-1003A 100W Quad Output with PFC". UNVERIFIED, not opened. The "A" suffix in this title conflicts with the D variant; treat as a seller's guess.
- https://www.lektronix.pl/equipment/mean-well-ppq-1003d/128781 - an industrial repair company states it repairs the PPQ-1003D and offers exchange units with 24-month warranty. VERIFIED; no fault information.
- https://impactcomputers.com/power-supplies/hewlett-packard-hp-q1261-60001 - returned by a "PPQ-1003" search; page could not be fetched. UNVERIFIED.
- INFERENCE: report 04 left open whether the later scanner supply Q1277-60090 (T1100 MFP / 4500 scanner / 820 MFP) is the same unit. Two sellers label a Mean Well PPQ-1003-R4 board with Q1277-60090, which suggests the same board family. "R4" is the PCB marking and does not by itself tell the output variant (A/B/C/D); a Q1277-60090 unit must be confirmed as 12 V / 24 V before use.

### D4. Checked and found irrelevant
- https://www.circuitsonline.net/forum/view/message/2570627 - a Metrix OX8627 oscilloscope thread (read via summary). Not a Mean Well or scanner supply. Mentioned only because a search returned it.

---

## Consolidated table - every stated measurement

| Source | Unit | Quantity | Value (REPORTED) | Condition |
|---|---|---|---|---|
| A2 | our 815mfp | "5.3 V" rail | 5.5 V before trim, 5.3 V after | Nov 2024, measured by the owner, point of measurement not stated |
| A2 | our 815mfp | 3.3 V rail | 2.9 V | Nov 2024; no later correction posted |
| C1 | our 815mfp | all rails | "within specification" (no figures) | written one day before A2 |
| A3 | our 815mfp | all rails | "within specifications" after professional service and recap (no figures) | Jan 2026 |
| A1 #8 | Plotterguy 815 no. 1 | PSU | "checked out 100%" (no figures) | static check with manual diagrams |
| A1 #8 | same | board LEDs | amber blinking at 04, green solid at 05, no red at 03 | after boot |
| A1 #11 | Plotterguy 815 no. 2 | both power boards | "checked out good" (no figures) | before the re-plug trick |
| A1 #11 | same | console | feed LED blinks green every 3 s; "man" icon red | after warm-up |
| B | PPQ-1003D (cc800ps) | all outputs | rise to about 2/3 nominal, fall to 0, repeat | loaded or unloaded, same |
| B | same | cycle rate | about 70 per minute, tick and LED synchronous | after output recap |
| B | same | blink rate | clearly lower after replacing 3.3/5 V output electrolytics | no figure |
| D1 | PPQ-1003D (R4 board) | FAN4803 pin 7 (VCC) | 14.6 V steady, very noisy | running, outputs low |
| D1 | same | FAN4803 pin 6 | no voltage | running and at start |
| D1 | same | switching frequency at transformer | 33 kHz | poster expected 67/134 kHz |
| D1 | same | outputs | low, steady, noisy (no figures) | on its load: no power |
| D1 | same | main transformer primary | 0.6 Ω; 36 turns | out of circuit |
| D1 | same | dummy-load resistors | 27 Ω (3.3 V), 51 Ω (5 V), 270 Ω (12 V), 2-3 W | read from parts |
| D1 | same | OVP sense zeners | 3.6 V (3.3 V rail), 5.4 V (5 V rail) | removed and tested |
| D1 | same | start-up regulator | 15 k resistor, 13.6 V zener on base of 2SC4242 | read from board |
| D1 | same | test injection into secondaries | 4-5 V and 10-11 V, DC and 50 Hz | to test rectifiers |
| A8 | panel PC ATX (4500 HD) | supply | shop test "OK", yet bulging caps found; new supply cured | different supply type |
| A8 | panel PC ATX (T1100 MFP) | 5 V rail | shorted | different supply type |

## Consolidated table - every part named

| Part | Role as described (REPORTED) | Source | Replaced? Result |
|---|---|---|---|
| FAN4803CP2 | PFC + PWM controller | B, D1 | D1: replaced, no change |
| FAN4803CP1 | variant sold by a forum member for another supply | D1 | not applicable |
| HA17358A / "6358" | dual op-amp driving the feedback optocoupler | B, D1 | no |
| PC123 / PC123S (two) | feedback optocoupler and over-voltage optocoupler | B, D1 | suggested in both threads, never replaced |
| TL431 + 2SA1020 (PNP) | 3.3 V output derived from the 5 V winding | D1 | no |
| BT169D | thyristor on the primary fired by the OVP optocoupler | D1 | no |
| Zeners 3.6 V and 5.4 V | OVP sensing on 3.3 V and 5 V rails | D1 | tested good |
| 2SC4242 + 13.6 V zener + 15 k | start-up regulator for the IC supply | D1 | tested good |
| 2SK2850 | main switching MOSFET | D1 | tested good |
| 2SK1940 | PFC MOSFET; PFC inductor L2 secondary feeds the IC | D1 | tested good |
| SBL3040PT x 2 | Schottky rectifiers, 3.3 V and 5 V | D1 | tested good |
| BYQ28X200 | rectifier, 12 V | D1 | tested good |
| AN7924 | regulator for the 24 V output, floating connection | D1 | no |
| C1 (400 V bulk) | primary bulk capacitor, carries the PPQ-1003-R4 marking | D1 | no |
| C11 | capacitor at the IC supply | D1 | judged good by capacitance only |
| 2 x 1 µF/50 V, 4.7 µF/50 V, 470 µF/25 V | small electrolytics around the IC supply; named as prime suspects by danb1974 | D1 | not replaced (capacitance read normal) |
| "Small electrolytic next to the primary IC" | start-up supply of the controller | B (Mathias@Åland) | not reported as checked |
| Electrolytics on 3.3 V and 5 V outputs | output filter | B | all replaced: fault remained, hiccup rate fell |
| Snubber: resistor + diode, 10 nF across diode | primary snubber | D1 | tested good |
| Dummy-load resistors 27 / 51 / 270 Ω | bleeders on 3.3 / 5 / 12 V | D1 | tested good |
| Main transformer | suspected shorted turns | D1 | unwound, found good |
| Fuse | F1 | B | intact |
| "Power board under the top cover" | scanner board (which one is not clear) | A1 #3 | replaced, no change |
| Interface board Q1278-60015 | FireWire I/O board (called "USB version" once, unconfirmed) | A1, A2, A3 | our unit: replaced, no change (A3) |
| Q1277-60004 | given once as the FireWire interface board | A2 | no |
| Q1261-60002 | given as the main board | A3 | no |
| Q1277-60090 | HP number printed in listings for a PPQ-1003-R4 board | D3 | not applicable |
| Q1279-61001 | scanner software CD | C2 | not applicable |
| Smart card | believed to carry the model identity | A2 | re-seated, no change |
| TI IC on the interface board | owner considered replacing it | A2 | not reported |
| Kentek FATX250, FSP180-50PLA | panel-PC ATX supplies | A8 | replaced, cured |

## Hypotheses offered, by whom

| Hypothesis | By | Standing of the author | Tested in the thread? |
|---|---|---|---|
| PSU of these scanners is weak / notoriously bad; replace first when a re-plug is needed | Kiran Otter (A1) | service technician, owned one | no |
| Main PCA fails to boot | Kiran Otter (A1) | technician | no |
| FireWire socket / interface board failure from cable strain | Kiran Otter (A1-A4) | technician, own unit failed this way | our unit: board replaced, no change (A3) |
| Code 10 is a driver matter | Kiran Otter (A2); pgodfrey's case (A5/A6) supports it for a healthy scanner | technician / owner | A5 solved by driver choice; our unit not solved |
| Board errors caused by hot-plugging the DC connector | Kiran Otter (A1) | technician, guess | no |
| Interface/SUC board at fault because re-plug is needed | Plotterguy (A1) | owner, guess | no |
| Small electrolytic feeding the primary IC at start | Mathias@Åland (B); danb1974 (D1) | experienced hobbyist repairers | never tested in either thread |
| Output capacitors on 5 V / 3.3 V | bizon (B); nostrom (D1) | hobbyist; TV repairer | B: replaced, not a cure |
| Protection (OCP/OVP) tripping, faulty or masking a fault | RoPa (B); nostrom (D1) | experienced hobbyist; TV repairer | D1: OVP parts tested good statically |
| Secondary short with over-current hiccup | Danny, rikkitikkitavi (B) | experienced forum members | diodes "ohmed OK"; not pursued |
| Broken feedback / bad optocoupler | Danny, RoPa (B); nostrom (D1) | as above | never tested |
| Cycle time equals PFC soft-start; drops out when PWM should begin | RoPa (B) | from the datasheet | no |
| Shorted turns in main transformer | Cat6 (D1) | repairer, own guess | refuted: transformer good |
| High ESR with normal capacitance in small electrolytics | danb1974 (D1) | experienced | not tested (no ESR meter, parts not replaced) |
| Random or temperature-dependent start is a typical fault of this model | Electronica Pascual (D2) | repair workshop with several units | statement only, no cause given |

## What the full reading adds to round 1 (INFERENCE unless marked)

1. The intermittent or random start now has three separate written mentions for this supply in this scanner family: Plotterguy's second 815mfp (A1), the Spanish workshop's list of typical faults (D2), and our unit (A3). None names the part.
2. Two component-level attempts on a PPQ-1003D ended unresolved (B, D1). In both, the small electrolytics of the controller supply were recommended and not replaced. A public test of that hypothesis therefore does not exist; round 1's count of "suggested" stands, with zero confirmations.
3. D1 supplies probable identities for parts our photos could not resolve (PC123S optocouplers, 358-type op-amp, TL431, BT169D, 3.6 V and 5.4 V OVP zeners). These are from one sibling board and must be confirmed by reading our own.
4. The 5 V OVP sense in D1 uses a 5.4 V zener in series with an optocoupler LED, on a rail that Contex sets to 5.3 V and that our unit once showed at 5.5 V. The trip point depends on the LED drop and series parts and was not measured by the poster; the Mean Well range (5.75-6.75 V, report 01) remains the reference. This only reinforces round 1's advice to capture start-up peaks.
5. VERIFIED from A3: the owner reported in Jan 2026 that the re-plug symptom persisted after a professional recap of the PSU. Which capacitors were changed is unknown, so the small primary ones may or may not have been included.
6. In A1 #11 the 12 V loads came alive when the SUC connector was removed. If our unit behaves the same, noting whether fan and lamp start on unplugging or on re-plugging would be a free observation that separates "supply does not come up with the SUC attached" from "SUC does not come out of reset".
7. Driver binding matters independently of hardware (A5/A6): a healthy 815mfp enumerates as "Contex hp815mfp IEEE 1394 SBP2 Device" and still needs the Contex imaging driver selected by hand on newer Windows.

---

## Unread / not found

Not read:
- Copytechnet attachments: 12 images in A1 (including Kiran Otter's two voltage diagrams), 2 images in A5, 3 in A8, and the PDF in A6. Direct download failed (no response through the proxy); the scraper returns only thumbnails' links.
- HP Community: the 4 photos in C1; thread 5708909 (C3) entirely - archived by HP, no Wayback capture, archive fetch blocked.
- elforum.info attachments (oscillograms, pin 7 captures, the partial schematic, datasheet, booklet): absent from the current pages.
- Electronica Pascual images (5): dead Dropbox links.
- impactcomputers.com Q1261-60001 page: fetch failed. thebestpartinc.com listing: not opened.
- Links inside the threads that were not opened in this round: the Mean Well spec PDF and the Mouser link in B (product data, covered in report 01); the ESR-meter kit page in B; the old Contex WIDEsystem download in A6; the LPS interface-board link and the ManualsLib Cougar 36 link in A1 (ManualsLib was blocked in round 1 and was not retried); the Wide Image Solutions link in A2 (read in round 1); the YouTube link in A3; widescansystems.com.
- Copytechnet's own search could not be used; other threads by Plotterguy or Kiran Otter on these scanners may exist and were not found by web search.

Searched and not found (about 20 searches; English, Swedish, Romanian, Spanish, Portuguese, Polish, German, Russian, Chinese keywords):
- No further thread on "PPQ-1003", "PPQ-1003D", "PPQ-1003-R4", "PPQ-100" on Reddit, badcaps, EEVblog, elektroda, mikrocontroller.net, radiokot, monitor.net.ru, hobbielektronika, yoreparo or Chinese sites. Russian and Chinese queries returned shops and unrelated reviews only.
- No thread at all on fixyourownprinter, printertechs or plottertechs for the 815mfp / cc800ps / 4200 scanner.
- No forum thread naming Q1278-60072, Q1261-60001 or Q1278-60015 with a fault description; only parts listings.
- No thread on Contex Cougar / Chameleon / Chroma / Crystal / Magnum scanners with a power-supply fault; only service-manual pages.
- No published case, in any language, where a named component cured an intermittent start of a PPQ-1003D, and none where replacing the whole PSU was reported to cure the re-plug symptom.
- No schematic of the PPQ-1003. Cat6 (D1) says he drew one; it is not online in the thread.
