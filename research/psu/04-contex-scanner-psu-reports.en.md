# 04 - Published reports on power-supply and start-up faults in Contex-built scanners (HP 815mfp / 4200 / cc800ps and siblings)

Versão em português (principal): [04-contex-scanner-psu-reports.md](04-contex-scanner-psu-reports.md)

## Resumo (pt-BR)

- A fonte PPQ-1003D (Mean Well) está confirmada em duas frentes: o adendo do manual Contex a lista para os modelos Sx 25 / XL 42, e um fórum sueco descreve exatamente essa fonte retirada de um HP cc800ps que "não ligava".
- O único técnico com experiência declarada nesses scanners (Copytechnet, "Kiran Otter") afirma que a fonte desses aparelhos é "notoriamente ruim" e recomenda trocá-la antes de qualquer outra coisa quando a partida é difícil, mesmo que ela pareça funcionar às vezes.
- Um caso publicado (815mfp, 2023) é quase idêntico ao nosso: só ligava depois de desconectar e reconectar a alimentação da placa principal; depois apareceram erros de placa SU*. Não há desfecho publicado.
- O manual manda medir na fonte: 3,3 V ±0,1 (CN3 pinos 6-8), 5,3 V +0/-0,1 (CN2 pinos 3-5), 12 V +1/-0, 24 V ±1; ajuste por SVR1 (5,3 V) e SVR2 (3,3 V); fusível F4A.
- Atenção: no tópico de 2024 deste mesmo equipamento está registrado 3,3 V = 2,9 V e 5 V = 5,5 V antes do ajuste - fora da tolerância do manual. Isso é coerente com falha de autoteste/FireWire.
- O mesmo técnico relata que o conector FireWire é frágil e que a placa de interface dele acabou morrendo; a peça HP é Q1278-60015 (FireWire), ainda anunciada como recondicionada.
- A peça HP da fonte é Q1278-60072; há unidade recondicionada à venda (LPS, US$ 80,96). A série PPQ-1003 está descontinuada pela Mean Well.
- NÃO encontrado: boletim de serviço da Contex sobre a fonte (área protegida por senha), o número de peça "058", esquema da PPQ-1003D, qualquer relato em português, espanhol, alemão, dinamarquês ou russo, vídeos, e taxas de falha numéricas.

Labels: **VERIFIED** = read on the fetched page or in the local manual; **REPORTED** = a person's anecdote on a page I read; **UNVERIFIED** = search snippet only, page not readable.

---

## 1. What the Contex service manual says (local copy `/home/claude/agents/placa/man.txt`)

Document: Contex FSG/MTM/001, page footer date 060511, covering Cougar/Chameleon 25 and 36, Chameleon Premier 36, Chroma Tx 40, Crystal Tx 40, Magnum XL 54, Cougar/Chameleon/Premier Tx 36; plus an addendum for GQ67D, GR67D, GN67D, GP67D. All VERIFIED.

| Item | Manual statement | Section |
|---|---|---|
| 3.3 V rail | +3.3 V ±0.1 V at CN3 pins 6, 7, 8 | 3.3.2 |
| "5 V" rail | +5.3 V +0/-0.1 V at CN2 pins 3, 4, 5 | 3.3.2 |
| 12 V rail | +12 V +1/-0 V at CN2 pin 2 (marked V3). Fig. 3-1 prints ±0.5 instead | 3.3.2, Fig. 3-1 |
| 24 V rail | +24 V ±1 V at CN2 pin 1 (marked V4) | 3.3.2 |
| Ground | CN3 pins 1-5 | 3.3 |
| Adjustment | Outputs are factory set and "should normally not be adjusted". 5 V must be at most 5.3 V at the SMPS and at least 5.1 V at the camera board (C46 bottom on CBE, C918 bottom on CBF); otherwise trim SVR1 | 3.3.3 |
| 3.3 V trimmer | SVR2 labelled "+3.3V Adjust" on the drawing; the text gives no procedure for it | Fig. 3-1 |
| Fuse | F1, F4A, IEC 127-2/2 | 3.3.4 |
| Load map | 3.3 V feeds SUC, CBE/CBF, IMB/IMD, SKD. 5.3 V feeds LME, CBE/CBF, SUC, IMB/IMD, MDA. 12 V feeds LME, CBE/CBF, camera motor, fan, ATAC motor. 24 V feeds the stepper driver on LME | 3.3.7 |
| Downstream checks | 5V_CAM +5.3 V +0/-0.2 V, "+3" +3.3 V ±0.1 V, +5V +5.1 V +0.1/-0.2 V on SUC | 3.7 |
| Interface board | R34 top +5.3 V +0/-0.2 V; +3.3V_D1 +3.3 V ±0.1 V on IMB and IMD | 3.8, 3.9 |
| "Does not power-up" | Check PSU connections, check all connectors are seated, check SMPS voltages, then check voltages on LME, CBE/CBF, IMB/IMD and SUC | 7.4 |
| Self-test | Hardware self-test covers SUC, IMB/IMD and CBE/CBF with all indicators on; errors 40/50/60 | 7.1 |
| LED codes | Diagnostic blinking + Ready blinking 1x = SUC error, 2x = CBE/CBF, 4x = IMB/IMD; all three blinking = boot mode | 7.3.1 |
| Interface errors | 60-85 = IMx 1394 chip error; 60-82 = USB chip error | 7.3.2 |
| Light profile | Error 30 causes listed: dirt, vertical position, lamp off, corrupted calibration, bad camera board. Supply voltage is not listed | 7.4 |
| PSU model | Addendum table gives "PPQ-1003D" for GN67D, GP67D, GQ67D and GR67D and refers to FSG/TSM/001 | Addendum, sect. 2 |

Notes:
- Section 3.3 of the main manual never names the PSU model. The connector names (CN1, CN2, CN3), two trimmers and F4A fuse match the Mean Well PPQ-1003 data sheet (section 4), so it is very likely the same unit for all listed models including Chroma Tx 40 (GB67M family). This is an inference, not a manual statement.
- No Contex PSU spare-part number appears in this text. The spare-part list is a separate document, SOG/PLS/013. The only part numbers found are 6799Dxxx items unrelated to the PSU. The reported number "058" could not be confirmed anywhere.

## 2. Forum reports

### 2.1 Copytechnet - "HP Designjet 815mfp Wide Format Scanner WON'T TURN ON" (2012, revived 2022-2023)
URL: https://www.copytechnet.com/forum/tech-support/hp/70307-hp-designjet-815mfp-wide-format-scanner-won-t-turn-on-help (page 1 and page 2 read) - VERIFIED as text, content REPORTED.

- 2012: an 815mfp was dead the day after calibration, with a faint ticking and no board LEDs. No resolution posted.
- Dec 2022: a second owner with the same symptom replaced "the power board under the top cover" without improvement. Monitor showed no scanner found.
- Technician Kiran Otter replied that the PSU in these units is "notoriously bad" and advised measuring it even though the unit powered up. He posted the manual's voltage diagrams.
- The owner then measured the PSU as fully in spec. LEDs became normal, yet the PC still did not see the scanner.
- Kiran Otter then pointed to the FireWire connector: he once had to wedge paper into it to hold contact, and his interface board eventually died. He suggested trying SCSI if fitted.
- Jan 2023, second 815mfp of the same owner: no start. Both power boards measured good. Unplugging the supply connector of the main board made fan and lamp start; re-plugging made the panel boot. Scanner Maintenance then returned "SUA board error" and an SCU/SUC board error.
- Kiran Otter's reading: a start that needs re-plugging suggests a weak PSU, and he would replace it first "even if it appears to work at times". He also identified the 815mfp scanner as a Contex Chroma Tx 40.
- Outcome: none published. A Nov 2024 follow-up question went unanswered.

Relevance: this is the closest published match to our hard-start symptom. One technician's opinion, no failure statistics.

### 2.2 Svenska ElektronikForumet - "Nätdel Mean Well PPQ-1003D" (Jan-Feb 2013, 26 posts)
URL: https://elektronikforumet.com/forum/viewtopic.php?t=64015 and `&start=15` (both pages read) - VERIFIED as text, content REPORTED.

- A hobbyist rescued an HP Designjet cc800ps scanner scrapped because it would not start: no panel LED, no fans.
- The PSU was labelled Mean Well PPQ-1003D. No output was stable; the on-board LED blinked.
- Behaviour was identical with and without load connected.
- Visual checks found nothing: no bulged capacitors, no cold joints, diodes and fuse fine.
- He replaced every electrolytic on the 3.3 V and 5 V outputs. No cure, but the blink rate dropped.
- Measured pattern: all outputs rise to about two thirds of nominal, collapse to zero, and repeat. About 70 cycles per minute, ticking in sync.
- ICs identified: FAN4803CP2 (PFC/PWM combo), HA17358A (dual op-amp), PC123 optocouplers.
- Suggestions from others: the small start-up electrolytic beside the primary controller; optocoupler and feedback loop; shorted secondary rectifier or snubber capacitor. One poster linked the cycle time to the PFC soft-start in the FAN4803 application note.
- Prices quoted: about 2700 SEK from a Mean Well distributor, about 1000 SEK via Mouser; an HP contact guessed around 4000 SEK fitted. HP declined to release a schematic.
- Outcome: thread ends without a fix. No schematic surfaced.

### 2.3 Copytechnet - "hp designjet scanner 4200 is not reconized" (2014)
URL: https://www.copytechnet.com/forum/tech-support/hp/90579-hp-designjet-scanner-4200-is-not-reconized - VERIFIED text, REPORTED content.
- Panel PC reports no scanner. Kiran Otter warns that FireWire cables and sockets on this model are "notoriously flimsy" and that a hanging cable strains the scanner-side socket. No resolution.

### 2.4 Copytechnet and HP Community - the 2024 threads about this same unit
URLs: https://www.copytechnet.com/forum/tech-support/hp/1588840-issue-connect-with-hp-designjet-815mfd-scanner-scanner-4200 and https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Problem-with-DesignJet-815MFD-Scanner-4200-Device-Recognized/td-p/9241764 - VERIFIED.

These are the owner's own posts (São Paulo non-profit, Nov 2024), so they are not independent evidence. Two points matter:
- The first post records that the 5.3 V rail read 5.5 V before trimming and that the 3.3 V rail read 2.9 V, with the question of how to adjust it. Both values are outside the manual limits in section 1. No later post says the 3.3 V rail was corrected.
- Replies from Kiran Otter: Code 10 is normally a driver matter; check the smart card is seated; his own unit stopped talking to any PC and was scrapped. He gave Q1278-60015 as a possible USB variant of the interface board and Q1277-60004 as the FireWire one, while saying he was unsure.
- The HP Community post received no replies.

Correction to the forum guess: the Wide Image Solutions page for Q1278-60015 describes it as the board with FireWire ports (section 3), so it is not a USB variant.

## 3. Parts listings

| Part | Source | Finding | Label |
|---|---|---|---|
| Q1278-60072 scanner PSU | https://www.lpscomputer.com/products/q1278-60001-designjet-815mfp-scanner-power-supply | Refurbished, live-tested, 12-month warranty, US$ 80.96, 2 in stock on 2026-12-05. Fits 815mfp, 4200 scanner, CC800 copier. PSU maker not named | VERIFIED |
| Q1278-60072 scanner PSU | https://wideimagesolutions.com/products/power-supply-for-the-hp-designjet-815mfp-5500mfp-4200-cc800-series-q1278-60072-new | "New", US$ 217.53, sold out. 100-240 VAC. Kit includes the PSU and a mains filter. Also lists 5500mfp and 4500 scanner as compatible. Maker not named | VERIFIED |
| Q1278-60072 / Q1261-60001 | https://www.partshere.com/hppartslist/hpparts.asp?part=Q1279A | Both listed as scanner power supplies for the 815mfp. Q1277-60090 is the PSU for the later T1100 MFP / 4500 scanner / 820 MFP | VERIFIED |
| Q1278-60015 interface board | https://wideimagesolutions.com/products/interface-board-for-the-hp-designjet-815mfp-5500mfp-4200-series-q1278-60015-refurbished | Refurbished, US$ 158.50, described as the FireWire I/O board, for 815mfp, 4200, 5500mfp | VERIFIED |
| Q1278-60002 / -69002 | partshere list above | Main logic board for 815mfp / 4200 scanner | VERIFIED |
| Same PSU listing on reach.dog | https://reach.dog/shop/wide-image-solutions/products/power-supply-for-the-hp-designjet-815mfp-5500mfp-4200-cc800-series-q1278-60072-new | Page returns 410 Gone | not readable |
| PPQ-1003D at SOS electronic | https://www.soselectronic.com/en-us/products/meanwell/ppq-1003d-198951 | Listed as 110 W, 3.3 V/10 A, 5 V/10 A, 12 V/2 A, 24 V | UNVERIFIED |
| PPQ-1003D on a repair-shop list | https://www.iernc.com/manufactures/M/M/ | An industrial repair company lists PPQ-1003D among Mean Well units on its repair list | VERIFIED |

No used-part listing was found that names "PPQ-1003D" or "Mean Well" together with an HP or Contex part number. The link between Q1278-60072 and the PPQ-1003D rests on the Swedish thread and the Contex addendum.

## 4. Mean Well PPQ-1003D data sheet

URL: https://media.onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf (file date 2017-07-14). Read through a machine summary of a badly extracted PDF; treat the figures marked "inferred" as needing a check against the PDF itself.

- VERIFIED: D variant outputs 3.3 V/10 A, 5 V/10 A, 12 V/2 A, 24 V/0.3 A; 114.2 W; input 90-264 VAC; active PFC; fuse F4A/250 V; board 177.8 x 107.95 x 40 mm.
- VERIFIED: connectors JST B3P-VH (CN1), B5P-VH (CN2), B8P-VH (CN3). This matches the pin counts in the Contex manual.
- VERIFIED: overload protection at 105-135 % with automatic recovery; over-voltage protection latches until mains is cycled.
- VERIFIED: set-up time 800 ms, hold-up 18 ms, MTBF 150.6 k hours.
- Inferred from a garbled table: adjustment range 3.14-3.63 V on the 3.3 V output and 4.75-5.5 V on the 5 V output; current range of the 5 V output starting at 2 A, which would mean a minimum load on that rail.
- Variants: A ends in -5 V, B in -12 V, C is 15 V/-15 V, D is 12 V/24 V. Only D fits the scanner.
- Status: Mean Well Australia marks PPQ-1003 as discontinued and names no drop-in replacement (https://www.meanwellaustralia.com.au/node/1851) - VERIFIED.

Observation: an over-voltage latch that needs a mains cycle, and a 5 V rail trimmed 0.3 V above nominal by Contex, are both consistent with a unit that sometimes needs several power cycles. This is my reasoning, not a published statement.

## 5. Which Contex models use the PPQ-1003D

- VERIFIED (manual addendum): GQ67D Cougar Sx 25, GR67D Chameleon Sx 25, GN67D Chroma XL 42, GP67D Crystal XL 42.
- REPORTED (Swedish thread): HP Designjet cc800ps scanner.
- Inferred (section 1): Cougar/Chameleon 25 and 36, Premier 36, Chroma/Crystal Tx 40, Magnum XL 54, Cougar/Chameleon/Premier Tx 36 share section 3.3 and therefore the same SMPS drawing.
- HP cross-reference: dealers list one PSU part for cc800ps, 815mfp, 4200 and 5500mfp scanners (section 3).
- Not established: whether the later HP 4500 / 820 / T1100 scanner PSU (Q1277-60090) is the same unit. Océ, Vidar, Xerox and Colortrac-branded siblings: nothing found.

## 6. Searched and not found

About 30 distinct searches were run (English, Portuguese, Spanish, German, Danish, Russian, plus Swedish by accident of the best hit). Nothing was found for:

- Contex service bulletins or technical notes on the PSU. https://contex.com/support/service-information is password-protected.
- The Contex spare-part number "058", or any Contex part number for the PSU.
- A schematic of the PPQ-1003D. HP refused one to the Swedish poster.
- Any numeric failure rate for the PSU or the interface board. Only one technician's "notoriously bad" and "notoriously flimsy".
- HP support documents about power or FireWire for the 815mfp/4200. HP's "Scanner Not Found" document (c04629165) is for the later HD Scanner series - UNVERIFIED, snippet only.
- Reports from Brazilian, Portuguese, Spanish, German, Danish or Russian technicians; YouTube videos; Océ CS40xx, Vidar, Xerox or Colortrac threads on this fault.
- A published case where replacing the PSU cured the "re-plug to start" symptom.

Pages that could not be read: ManualsLib (Contex XD2490 and Gx67D manuals, IP blocked), Manualzilla copy of the Contex manual, Scribd FSG/TSM/001 rev 2.4 (front matter only; it confirms the model list), the HP service manual PDF on barrister.com, Copytechnet thread 179088 on the 4500 HD scanner (server error).

## 7. What this means for our unit

1. Measure before buying. Use the section 1 table at the PSU connectors and again at SUC (5V_CAM, "+3") and at the interface board (R34, +3.3V_D1), under load, at cold start.
2. Resolve the 2024 reading of 2.9 V on the 3.3 V rail first. It feeds SUC, camera boards and the interface board, so a low 3.3 V rail could explain self-test, light-profile and FireWire faults together. SVR2 is the trimmer; the adjustment range should allow it if the unit is healthy.
3. A contact-sensitive DC plug points at the JST VH connectors or their solder joints as much as at the PSU itself. The manual's first two "does not power-up" steps are connector checks.
4. If the PSU cannot hold 3.3 V and 5.3 V within tolerance, the refurbished Q1278-60072 at LPS is the only in-stock source found.
5. The interface board has an independent published failure history, so a good PSU does not rule it out.
