# 12 - Schematic hunt, platform siblings and reference circuits (Mean Well PPQ-1003D / board PPQ-1003-R4)

Versão em português (principal): [12-schematic-hunt-and-siblings.md](12-schematic-hunt-and-siblings.md)

Research date: 2026-12-05 (round 2). Scope: circuit-level information only.
Labels: **VERIFIED** = read by me on the fetched page/PDF; **REPORTED** = a forum poster's statement, read by me on the fetched page, not independently confirmed; **UNVERIFIED** = search-result title/snippet only, or content I could not open; **INFERENCE** = my reasoning, not a source statement.
Nothing here was measured on our unit. Values from a sibling, an eval board or another owner's board are never our unit's values until read on the bench.

## Resumo (pt-BR)

- Continua não existindo esquema oficial, manual de serviço ou BOM públicos da PPQ-1003. Mas achei uma **descrição textual, peça por peça, de uma placa PPQ-1003-R4 / PPQ-1003D** feita por um técnico romeno (elforum.info, 2011). É a melhor fonte de circuito encontrada até agora; o desenho que ele anexou só abre com login no fórum.
- Segundo esse relato, o "active start circuit" é um **regulador série**: um resistor de 15 kΩ vindo da tensão retificada pulsante (antes do diodo do boost), um transistor **2SC4242** com **zener de 13,6 V na base**, e o emissor alimentando o capacitor de VCC. Depois o enrolamento auxiliar do **indutor do PFC** assume. VCC medido em funcionamento: 14,6 V.
- Eletrolíticos pequenos citados na alimentação do CI: **dois de 1 µF/50 V, um de 4,7 µF/50 V e um de 470 µF/25 V**. Um membro experiente manda trocar os quatro sem confiar no capacímetro; os dois de 1 µF são os mais suspeitos.
- A proteção de sobretensão usa o segundo optoacoplador e um **tiristor BT169D** no primário (bate com o "SCR1" da serigrafia). O laço principal usa um amplificador operacional duplo ("6358") acionando um **PC123**; o **TL431 fica no regulador de 3,3 V** junto com um 2SA1020.
- Um blog espanhol (2013) consertou quatro PPQ-1003-R4 de HP 815mfp e lista como defeitos mais comuns: não liga, tensões erradas e **partida aleatória ou dependente da temperatura**. Não diz quais peças trocou.
- Irmãs de plataforma confirmadas por evidência: **LPP-150-12** (FAN4803 + 2SK1940 + 2SK2850 + LM358 + optos 817 + transistor de partida TT2146 em TO-220) e as séries com a assinatura 67/134 kHz (LPP-100, SP-100, SP-150, AD-155). A PPT-125 **não** é irmã (100 kHz).
- Referências com valores: nota AN-42043 da Micro Linear e a placa de avaliação FEB107 da Fairchild (240 W). Nelas a partida é só por resistores (2 × 20 kΩ 3 W) e os capacitores do enrolamento auxiliar são cerâmicos; na Mean Well são eletrolíticos, que envelhecem.
- Hipótese minha (não é fonte): zener de 13,6 V menos a queda base-emissor dá cerca de 13 V, só uns 0,5 V acima do limiar máximo de partida do CI (12,5 V). Tolerância do zener e temperatura podem deixar a partida marginal. A confirmar medindo.
- Fotos: encontrei endereços de fotos de revendedores, mas este ambiente não conseguiu abrir nenhuma imagem; nada foi lido delas.

## 1. Direct hit: owner-written circuit description of a PPQ-1003-R4 / PPQ-1003D

Source: elforum.info (Romanian), thread "FAN4803 (ML4803)", 3 pages, posts by user Cat6 between 2011-03-25 and 2011-05-03.
- Page 1: https://www.elforum.info/topic/33851-fan4803-ml4803/
- Page 2: https://www.elforum.info/topic/33851-fan4803-ml4803/page/2/
- Page 3: https://www.elforum.info/topic/33851-fan4803-ml4803/page/3/

Identification (VERIFIED that the poster says so): outputs 3.3 V 10 A, 5 V 10 A, 12 V 2 A, 24 V 0.3 A; "PPQ-1003-R4" printed on the component side, on the solder side and on a label on the 400 V capacitor C1; the poster then found the spec sheet and names the model PPQ-1003D. Same board name as ours (our silkscreen: PPQ-1003-R4, 2001-11-02). The board's date code and equipment are not given, so component-level revision differences from our 2003 unit cannot be excluded.

The poster describes the circuit by comparing it with the FAN4803 datasheet application drawing ("page 10"), so several designators below (C11, R26, R27, CR1, Q3, Q5, L2, U3) are **datasheet designators used as a vocabulary, not PPQ silkscreen designators**.

### 1.1 Start-up and VCC supply ("active start circuit") - all REPORTED

| Item | What the poster states | Note |
|---|---|---|
| Start-up resistors of the datasheet (two in series from the boost bus) | Not present on this board | |
| Start feed | A single 15 kΩ resistor, fed from the pulsating 100 Hz rectified voltage, taken before the boost diode | So the start circuit sees the rectified line, not the 380 V bus |
| Pass transistor | 2SC4242, said to be wired "common base" | A zener-referenced base with the load on the emitter is electrically an emitter follower (INFERENCE) |
| Reference | Zener of 13.6 V on the transistor base | |
| Output of the regulator | Emitter feeds the stabilised voltage to the VCC reservoir capacitor (the datasheet's C11 position) | |
| Running supply | The PFC MOSFET drives the boost choke, whose secondary winding supplies the IC once running | Same principle as the datasheet |
| VCC measured running (pin 7) | 14.6 V, steady, but noisy | On a faulty unit with low outputs |
| Pin 6 (ILIMIT) | No voltage seen | Same faulty unit |
| Small electrolytics in the IC supply | Two 1 µF/50 V, one 4.7 µF/50 V, one 470 µF/25 V | Values named by member danb1974 from the posted supply drawing and confirmed by the owner, who measured them good with a capacitance meter only |
| Hand-drawn supply schematic | Posted as an attachment on 2011-04-08 | Not visible to guests; UNVERIFIED content |
| Full hand-traced schematic of the board | The owner says on 2011-05-03 that he drew it | Not posted in the thread |

Part data for 2SC4242: NPN, 450 V VCBO, 400 V VCEO, 7 A, 40 W, TO-220. VERIFIED on a datasheet summary page: https://www.datasheetcafe.com/2sc4242-datasheet-pdf/

Advice given in the thread by danb1974 (REPORTED): without an ESR meter, replace every electrolytic except the big bulk one; replace the two 1 µF/50 V and the 4.7 µF/50 V first, then the 470 µF/25 V; the two 1 µF parts are the prime suspects when the IC supply misbehaves; a capacitance reading near nominal proves nothing if ESR has risen tenfold. He also asks to scope pin 7 for swinging between the on and off thresholds, and pin 6 for spikes.

### 1.2 Power stage and secondary - all REPORTED

| Function | Part named |
|---|---|
| Main converter switch (single MOSFET forward stage) | 2SK2850 |
| PFC switch | 2SK1940 |
| 3.3 V and 5 V rectifiers | 2 × SBL3040PT (dual Schottky 30 A, 40 V) |
| 12 V rectifier | BYQ28X-200 (dual, 10 A, 200 V) |
| 24 V rail | AN7924 three-terminal regulator wired with its output pin to ground and its ground pin to the +24 V output |
| Heatsink | The four parts above share it |
| 3.3 V regulation (taken from the same winding as 5 V) | 2SA1020 PNP plus a TL431 |
| Main regulation | A dual op-amp marked "6358" (LM358 pinout) driving the LED of a PC123 optocoupler |
| Over-voltage protection | A second optocoupler fed through two zeners, given as 3.6 V (on 3.3 V) and 5.4 V (on 5 V); it conducts only when a rail exceeds its zener |
| OVP on the primary | The second opto's transistor fires a BT169D thyristor |
| Bleeder (dummy load) resistors | 27 Ω on 3.3 V, 51 Ω on 5 V, 270 Ω on 12 V, each 2-3 W |
| Primary snubber | A resistor in series with a diode, with 10 nF across the diode |
| Main transformer | Primary 36 turns, about 0.6 Ω; secondaries are copper strip (one wide, one narrow) |

Mapping to our silkscreen (INFERENCE): SCR1 = the BT169D OVP latch; U1/U2 = the two optocouplers; U5 = the dual op-amp; SHR1 = the TL431; SVR1/SVR2 = the two trimmers. This must be confirmed by reading the parts.

Consequences for the README plan (INFERENCE):
- The TL431 sits in the 3.3 V post-regulator (the block diagram's "MA & CONTROL"; a PNP driven by a TL431 is the usual mag-amp reset stage). The 5 V loop error amplifier is the op-amp. "Replace the TL431" therefore targets the 3.3 V rail, not the main loop.
- A latching SCR on the primary explains the datasheet's "re-power on to recover": the start regulator keeps feeding the SCR its holding current while mains is present.
- The bleeders dissipate roughly 0.4 W, 0.5 W and 0.5 W continuously (my arithmetic from the values above); electrolytics next to them run warm.

### 1.3 Fault history of that unit (REPORTED)

- Symptom: all outputs low and noisy, no power available; transformer running warm. Not the same symptom as ours.
- FAN4803 replaced: no change. All passives and semiconductors tested out of circuit: nothing found. Transformer rewound/inspected: good.
- The owner saw 33 kHz at the transformer where 134 kHz was expected and suspected shorted turns; the helper suspected the IC running in bursts for lack of VCC filtering.
- Outcome: abandoned on 2011-05-03, unresolved. The small electrolytics were never replaced, only capacitance-checked.
- Later posts (2013): another member with a dead FAN4803 is told that a very low resistance across the IC supply pins means the IC is gone, and to replace or ESR-check all small electrolytics during the repair.

## 2. Second direct hit: repair shop post on four PPQ-1003-R4 from HP 815mfp

Source: Electronica Pascual blog (Spain), post dated 2013-06-04: http://electronicapascual.com/blog/?p=2133 (VERIFIED text).
- A workshop repaired four of these supplies from HP 815mfp wide-format scanners.
- It lists the most frequent faults as: no start, wrong output voltages, and start-up that is random or depends on temperature.
- No parts, values or causes are given.
- Its five images were hosted on Dropbox public links, which no longer resolve (see section 6).

Why this matters: an independent source describes exactly our symptom as a typical failure of this model.

## 3. Platform siblings: what is evidenced, what is not

### 3.1 Evidence table

| Model | Evidence of shared platform | Label | URL |
|---|---|---|---|
| LPP-150-12 (open frame, single output, PFC) | FAN4803 in DIP-8; main switches 2SK1940 and 2SK2850 (the same pair as the PPQ-1003-R4 report); LM358 for current/short protection; 817-type optocouplers; a TO-220 transistor TT2146M beside resistors R16 and R17 | REPORTED | http://monitor.espec.ws/section31/topic203580next.html (post of 2013-08-25) |
| LPP-150-12 | FAN4803; TO-220 TT2146 in the PFC area with an 8.7 kΩ 1 W resistor in its collector | REPORTED | Archived copy of rom.by thread (2011-12-05): http://web.archive.org/web/20200222004713/http://www.rom.by/forum/Promyshlennyj_BP_Mean_Well_LPP-150-12_resheno |
| LPP-150, LPP-100, SP-100, SP-150, AD-155 | Datasheet block diagrams print PFC 67 kHz and PWM 134 kHz, the FAN4803-2 signature that the PPQ-1003 sheet also prints | VERIFIED (frequencies); sharing the controller is INFERENCE | https://www.meanwell.com/Upload/PDF/LPP-150/LPP-150-SPEC.PDF ; https://www.meanwell.com/Upload/PDF/LPP-100/LPP-100-SPEC.PDF ; https://www.meanwell.com/Upload/PDF/SP-100/SP-100-SPEC.PDF ; https://www.meanwell.com/Upload/PDF/SP-150/SP-150-SPEC.PDF ; https://www.meanwell.com/Upload/PDF/AD-155/AD-155-SPEC.PDF |
| SP-150, AD-155 | Block diagram has a block combining constant-current limiting with a start circuit | VERIFIED (text extraction) | same SP-150 and AD-155 URLs |
| SP-100-24 | U3 is a FAN4803; that unit's pin 7 measured shorted; no start-circuit details | REPORTED | https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/47014-meanwell-sp-100-24 |
| AD-155C | FAN4803; thread has board photos but no circuit details and no fix | REPORTED | https://www.eevblog.com/forum/repair/smps-meanwell-ad-155c-buffer-psu-no-voltage-on-output/ |
| Unnamed Mean Well switcher with 2SK2850 and an AZ431 | No output; both small primary electrolytics measured 7 Ω and 20 Ω ESR; owner reports it solved: "Problem erledigt, es waren beide kleinen Elkos in Primärkreis hochohmig." A moderator adds that such small capacitors typically cause no start, late start or start only when warm | REPORTED; model unknown, so platform membership is INFERENCE from the MOSFET | https://forum.electronicwerkstatt.de/phpBB/topic134860_f23_bxtopic_timexDESC_by1_bz0_bs0.html |
| PPT-125 | Block diagram prints a single 100 kHz; no "active start" or mag-amp block | VERIFIED: **not** the same controller platform | https://www.meanwell.com/Upload/PDF/PPT-125/PPT-125-spec.pdf |
| ASP-150 | No frequencies in the extracted block diagram | Undetermined | https://www.meanwell.com/Upload/PDF/ASP-150/ASP-150-SPEC.PDF |
| PPQ-100 (non-3.3 V) | Round 1 read a single 70 kHz on its sheet | Undetermined (could be a -1 version or another IC) | see report 01 |
| PPS-125, PPD-100/125, PPS-200, PD/PT/PQ | Nothing found on controller or circuit | Not found | - |

### 3.2 What the LPP-150-12 reports add about the start regulator (REPORTED)

- rom.by, 2011: the terminal would not start with this supply. The TO-220 transistor ran very hot; 180 V was measured across its 8.7 kΩ collector resistor. That is about 21 mA and 3.7 W in a 1 W resistor (my arithmetic). The repair was completed and returned to the customer, but the poster never said what he replaced.
- rom.by, 2016 (page 2, http://web.archive.org/web/20200205113604/http://www.rom.by/forum/Promyshlennyj_BP_Mean_Well_LPP-150-12_resheno?page=1): a technician servicing payment terminals says every unit of this model overheats R17 until the board under it crumbles, and that T1 whistles.
- espec.ws, 2013: the TT2146M measured about 10 Ω between all pins (shorted) and R16, R17 beside it were open, after liquid contamination on the primary.
- TT2146 data: Sanyo NPN, 500 V VCBO, 400 V VCEO, 7 A, 40 W, TO-220. VERIFIED on a summary page: https://www.datasheetcafe.com/tt2146-datasheet-transistor-sanyo/
- INFERENCE: a 400 V NPN in TO-220 with a kΩ-range collector resistor is the same series start regulator as the 2SC4242 stage described for the PPQ-1003-R4. Sustained heat in that stage means it is still carrying the IC supply when it should have been switched off by the auxiliary winding, or the transistor is leaky. LPP-150 designators and values (R16, R17, 8.7 kΩ) are **not** PPQ-1003 values.

## 4. Published reference circuits with values (FAN4803 / ML4803)

Sources (all VERIFIED, text extracted from the PDFs):
- Micro Linear Application Note 42043 (also headed "Application Note 75"), March 1999, "ML4803 240W Off-Line Power Supply with PFC": http://u.dianyuan.com/bbs/u/70/2323271225283294.pdf
- Fairchild FEB107-001 User's Guide, "240W PFC/PWM Combo Evaluation Board", featured product FAN4803, PCB "FAN4803EVAL Rev B": https://www.hestore.hu/prod_getfile.php?id=5118 (a second copy, Rev 2.0 of 2005-03-02, exists at https://datasheet.octopart.com/FEB107-Fairchild-datasheet-164850.pdf but refuses automated fetching: UNVERIFIED)
- FAN4803 datasheet Fig. 12: already tabulated in report 02, section 5.

The three documents describe the same 12 V 20 A design; the user guide states the FAN4803 replaces the ML4803 and that either IC works on the board. It is a 240 W single-output unit with a -1 controller and two-switch forward stage: **a reference for principles, not for PPQ-1003 values**.

### 4.1 VCC and start-up network of the reference design

| Function | Ref. | Value / part as printed in the FEB107 parts list |
|---|---|---|
| Start-up resistors, boost bus to VCC | R26, R27 | 20 kΩ, 5 %, 3 W metal oxide film, two in series |
| VCC reservoir | C11 | 1000 µF, 25 V electrolytic (Panasonic ECA-1EM102) |
| Auxiliary winding on the boost choke | L2 | 1.7 mH choke (Premier Magnetics TSD-1274); AN-42043 gives the turns ratio as 102 : 4 |
| Coupling / pump capacitors from the winding | C9, C21 | 1 µF, 50 V, Z5U ceramic |
| Pump diodes | CR8, CR15 | 1N4148 |
| Series resistor into VCC | R31 | 10 Ω, 0.25 W |
| VCC bypass | C6, C22 (1 µF Z5U), C28 (1 µF 25 V 1206), C27 (ceramic) | |
| Zeners | CR5, CR9 | 1N5246B, 16 V, 0.5 W |
| Schottkys | CR7, CR10, CR11, CR12 | 1N5818 |
| Controller | U1 | FAN4803CP-1 |
| Reference and opto | U2, U3 | TL431CLP; MOC8102 (alt. MOC8112) |
| Bulk and output capacitors | C1, C2 | 220 µF 450 V; 2200 µF 16 V |
| Small transistor | Q1 | 2N3906 |
| Power MOSFETs | Q2-Q5 | IRF840B class, 500 V (four pieces: PFC and two-switch forward) |
| Boost diode, output rectifier | CR1, CR2 | ISL9R460P2 (600 V, 4 A); MBR3060PT |

What the application note says about VCC (VERIFIED, paraphrased):
- It argues for taking VCC from the boost choke and not from the main transformer: after a load dump the PWM duty collapses, so a transformer winding could not lift VCC to the VCC-OVP point, while a choke winding tracks the bus and can.
- R31 is chosen so that VCC-OVP (15.5 to 16.5 V) corresponds to a bus between 426 V and 450 V.
- The internal clamp (16.7 to 18.3 V, under 10 mA) is what limits VCC while the IC is fed only through the high-impedance start resistors; a low-impedance VCC source must stay below 16.7 V.
- The compensation and VCC networks must let VEAO reach 6 V before VCC reaches 12 V, or PFC soft-start is lost.
- The user guide repeats the layout rule of a 1 µF ceramic directly between VCC and IC ground.

### 4.2 Third-party equipment using this IC

| Unit | What is public | Label | URL |
|---|---|---|---|
| FSP300-601U (FSP Group, FAN4803 + WT7510) | Thread asking for a schematic; none linked. Useful number: resistance across the IC supply pins about 168 Ω on the dead IC versus tens of kΩ on a good board | REPORTED | https://forum-monitor.net.ru/threads/588985/ |
| Unbranded Chinese 230 V to 48 V supply (thread starter of the elforum topic) | IC marking sanded off, identified as FAN4803 by pinout; died after heat finished off all small and medium electrolytics | REPORTED | https://www.elforum.info/topic/33851-fan4803-ml4803/ |
| Any monitor / TV / printer service manual with an ML4803 or FAN4803 schematic | None found | Not found | - |

## 5. What a typical "active start circuit" is, and what ages in it

### 5.1 Two start-up styles compared

| | Resistor start (datasheet, AN-42043, FEB107) | Active start (PPQ-1003-R4 as REPORTED; LPP-150 as REPORTED) |
|---|---|---|
| Source | Boost bus (about 380 V when running) | Rectified, unsmoothed line, ahead of the boost diode |
| Element | 2 × 20 kΩ 3 W, about 3.7 W lost continuously | High-voltage NPN in TO-220 as a zener-referenced series regulator; one kΩ-range power resistor |
| Start voltage on VCC | Rises until the IC's 12 V turn-on, clamped by the IC at about 17.5 V | Fixed at zener voltage minus one base-emitter drop |
| Handover | None needed; resistors stay in circuit | When the choke winding lifts VCC above the zener-set level, the base-emitter junction reverse-biases and the transistor stops conducting (INFERENCE from the topology) |
| Benefit | Simple | Fast start at low line and almost no standing loss |

### 5.2 Margin calculation for the reported PPQ values (INFERENCE, my arithmetic)

- Zener 13.6 V minus about 0.6 to 0.7 V gives roughly 12.9 to 13.0 V at the emitter.
- The FAN4803 turn-on threshold is 11.5 / 12 / 12.5 V (report 02). The nominal margin over the worst-case threshold is therefore only about 0.4 to 0.5 V.
- A 5 % zener tolerance is about ±0.7 V; a zener run at low current sits below its nominal voltage; base-emitter drop grows by about 2 mV per °C as the board gets colder. Any of these, or leakage loading the node, can put the regulator output at or under the turn-on threshold.
- In that state the IC either never starts or starts late and erratically, with temperature dependence. This fits the Spanish workshop's fault list and our symptom, but it is not proven and the 13.6 V figure is one poster's reading.
- At 100 to 127 V mains the current available through the feed resistor is about half of that at 230 V, so the regulator has less headroom to carry the IC (2.5 to 4 mA plus the gate charge of two MOSFETs) until the choke winding takes over. Mean Well specifies set-up time at 230 V.

### 5.3 Parts that age, in order of suspicion (INFERENCE unless a source is named)

1. The two 1 µF/50 V electrolytics. If they sit where the reference design has C9 and C21, they carry the 67 kHz choke-winding current that feeds VCC; the reference design uses ceramics there. Small-can electrolytics dry out fastest. Named as prime suspects by a forum helper (REPORTED, section 1.1) and consistent with the German case of two small primary electrolytics at 7 Ω and 20 Ω (REPORTED, section 3.1).
2. The 470 µF/25 V VCC reservoir: bridges the IC from turn-on (12 V) down to turn-off (9.1 V) until the winding delivers.
3. The 4.7 µF/50 V: position unknown (VEAO soft-start, VCC decoupling or SCR gate filter are all plausible); a leaky part on VEAO would break the "6 V before 12 V" rule of section 4.1.
4. The base zener: leakage or a soft knee lowers the start voltage directly.
5. The feed resistor (15 kΩ reported): metal-film and metal-oxide power resistors drift high or open after years of heat; on the LPP-150 the equivalent resistor chars the board (REPORTED).
6. The pass transistor: gain loss or leakage; found shorted on one LPP-150 (REPORTED).
7. The pump diodes (1N4148 class in the reference) and any series resistor to VCC.
8. The BT169D and its gate network: a sensitive-gate SCR (distributor listings give 400 V, 0.8 A, about 0.2 mA gate current: UNVERIFIED snippet, https://www.digikey.co.uk/en/products/detail/ween-semiconductors/BT169D-112/1155208) can be triggered by noise or leakage if its gate filter capacitor has faded; that would look like a random refusal to start that clears on an AC cycle.
9. Solder joints of the hot parts (feed resistor, TO-220 legs, bleeders).

### 5.4 Bench checks this suggests (primary side: isolation transformer mandatory, see report 07)

- Read and record the real designators and values of the start regulator: feed resistor, transistor marking, zener marking, and all electrolytics up to 470 µF on the primary.
- Cold, unpowered: measure the feed resistor out of circuit, the zener with a current-limited supply through 10 kΩ, and ESR of the 1 µF, 4.7 µF and 470 µF parts.
- Powered through an isolation transformer: DC voltage on the zener and on pin 7 before the IC starts (expected about 13.6 V and about 13 V if the report applies to our board) and after (about 14.6 V reported). A pre-start pin-7 voltage at or under 12.5 V would confirm the margin problem.
- Scope pin 7 during a failed start: sawtooth between about 12 V and 9 V = bootstrap not taking over; flat below 12 V = regulator too low; collapsed near 1 V = SCR latched or IC shorted.
- Resistance across pins 7 and 2 with power off: a very low reading condemns the IC (REPORTED rule of thumb, sections 1.3 and 4.2).

## 6. PCB photos found online

This environment could not open any image file (direct image downloads are blocked by the session's network policy, the web-fetch tool failed on image URLs and the scraper returns no pixels). **No marking was read from any online photo.** URLs are listed so they can be opened by hand.

| Image / page | What it should show | Readable markings |
|---|---|---|
| https://www.snshipspare.svship.com/data/products/648077f934ba9-1686140921.jpg (page https://www.snshipspare.svship.com/productDesc.php?pid=14042) | "Mean Well PPQ-1003-R4 Power Supply PCB Q1277-60090", new open box, described as PSU for Q1277A/Q6685A Rev A (VERIFIED page text) | Not viewed |
| https://www.thebestpartinc.com/image/cache/catalog/products/ppq-1003-r4-800x800.jpg (page https://www.thebestpartinc.com/ppq-1003-r4.html) | Listing titled PPQ-1003-R4 / PPQ-1003A; the page itself warns the photo may be representative and describes the "A" variant (3.3/5/12/-5 V) | Not viewed; may not be a D |
| https://wideimagesolutions.com/cdn/shop/files/3274_large_405b418b-cbb9-4b50-8879-51633acb5f2f.webp (page https://wideimagesolutions.com/products/power-supply-unit-for-the-hp-designjet-820mfp-815mfp-4500-4520-5500mfp-t1120-t1100-series-q1277-60090-refurbished) | Refurbished HP scanner PSU Q1277-60090, 500 × 484 px, probably the caged assembly | Not viewed; too small for markings |
| Electronica Pascual post images, e.g. .../Fuente%20PPQ-1003-R4_1.JPG (top and bottom view) and .../Fuente%20PPQ-1003-R4.JPG (four units on the bench), under https://dl.dropboxusercontent.com/u/25013786/Blog/Fuente%20PPQ-1003-R4/ | Top and bottom of a PPQ-1003-R4 | Dead links (old Dropbox public folder); an archived copy was not found |
| elforum thread attachments (oscillograms, pin-7 traces, hand-drawn FAN4803 supply circuit of the PPQ-1003-R4) | The only known drawing of the start circuit | Login required at elforum.info; the single archived capture (2025-01-24) is a guest view |
| https://forum.electronicwerkstatt.de/phpBB/thumb.php?img=120410_1393961607x156672_mw1.JPG (also ..._mw2.JPG, ..._mw3.JPG) | Unnamed Mean Well with 2SK2850 | Not viewed |
| https://i.imgur.com/Jdb4jnX.jpg , https://i.imgur.com/3LRjfAH.jpg , https://i.imgur.com/3RPJ0GY.jpg | AD-155C board (sibling, different layout) | Not viewed |
| https://www.ebay.de/itm/175631194610 | eBay listing titled PPQ-1003-R4 | Listing ended (404) |

## 7. Leads worth following by hand

1. Register at elforum.info and open the 2011-04-08 attachment in the thread of section 1; message user Cat6 to ask for the full hand-traced schematic he mentions on 2011-05-03.
2. Write to Electronica Pascual (contact shown on the blog) and ask which parts they replace on PPQ-1003-R4 units.
3. Open the dealer photos of section 6 in a browser and compare capacitor positions with our board.
4. Ask Mean Well technical support for the PPQ-1003 schematic or at least the start-circuit part list; no public copy exists.

## 8. Conflicts and cautions

- The elforum description is one person's reading of one board, partly expressed in datasheet designators. Zener values in particular (13.6 V, 3.6 V, 5.4 V) are his measurements or readings and are unusual standard values.
- His unit was never repaired, so nothing in that thread is a confirmed cure.
- The German "two small primary electrolytics" cure is on an unidentified Mean Well model.
- Reports 02 and 07 assumed resistor start-up from the bus; if the elforum description applies to our board, the start feed comes from the unsmoothed rectified line through a series regulator, and the "start-up resistors drifting high" scenario changes into "regulator output too close to the turn-on threshold".
- FEB107 parts-list oddities (a capacitor line printed as nF with a µF part number) were copied as printed where used; they do not affect the VCC table.

## Searched and not found

Tools: built-in web search (standard and extended), Firecrawl search and scrape (including Wayback Machine pages), web fetch, TinyFish fetch. About 50 distinct queries in English, Chinese, Russian, German, Polish, Romanian/Spanish results, Japanese, Korean, plus mixed Spanish/French/Italian terms.

Query families tried:
- "PPQ-1003D" / "PPQ-1003" / "PPQ-1003-R4" with schematic, circuit diagram, service manual, teardown, repair, photos, PCB (EN); with fuente/reparar, sursa, Netzteil/Reparatur, alimentation, zasilacz (ES, RO, DE, FR, PL); with 维修 / 拆解 / 不启动 / 电路图 / 原理图 (ZH); with ремонт / схема / не запускается (RU).
- HP part numbers "Q1277-60090", "Q1277-60057" with power supply, PSU, photo; HP Designjet 815mfp / cc800ps / 4500 scanner PSU repair, recap, capacitor values; Contex scanner Mean Well PSU intermittent.
- Siblings: PPQ-100 (A/B/C/D), PPT-125, PPS-125, PPS-200, PPD-100/125, LPP-100, LPP-150, SP-100, SP-150, SP-200, AD-155, ASP-150 with schematic / FAN4803 / ML4803 / repair in EN, RU (схема, ремонт, запуск, транзистор, стабилитрон), ZH (明纬, 电路图, 启动电路, 三极管, 稳压管), PL (naprawa, schemat, nie startuje), DE (Schaltplan, startet nicht), JA (ミンウェル 電源 修理 回路図), KO (민웰 파워서플라이 수리 회로도).
- Site-targeted: elektrotanya, eserviceinfo/manualslib-type "service manual" queries, forum-monitor.net.ru, radiokot, remont-aud, rom.by, espec.ws, elektroda, mikrocontroller.net, electronicwerkstatt, badcaps, EEVblog, mydigit, dianyuan, 51hei, elecfans, endless-sphere.
- Component fingerprints: "2SC4242", "BT169", "2SK2850" + "2SK1940", "TT2146", R16/R17 with FAN4803 or Mean Well.
- Reference designs: Fairchild FEB107 / FAN4803 evaluation board user guide and BOM; Micro Linear ML4803 evaluation kit / AN-42043; third-party monitor, TV, printer or industrial supplies with ML4803/FAN4803 schematics.
- Listings: eBay / dealer pages for PPQ-1003A/B/C/D and PPQ-1003-R4.
- Mean Well datasheets fetched for block-diagram comparison: LPP-150, LPP-100, SP-100, SP-150, AD-155, ASP-150, PPT-125.

Not found:
- Any official or leaked schematic, service manual or BOM for PPQ-1003, PPQ-100, PPT-125, PPS-125/200, PPD-100/125, LPP-100/150, SP-100/150 or AD-155.
- Any complete reverse-engineered drawing of the PPQ-1003; the only known drawing is the login-only attachment in section 1.
- Any teardown article or video of a PPQ-1003x.
- Any readable capacitor brand/value, optocoupler type or reference type from a photo (no image could be opened here).
- Chinese, Taiwanese, Japanese or Korean forum posts on PPQ/PPT/PPD; Chinese results were generic Mean Well repair articles.
- The controller IC of PPS-125, PPD-100/125, PPS-200 and ASP-150.
- A stated cure for the LPP-150-12 rom.by case, or the page-10 document hidden in the FSP300-601U thread.
- Pages that could not be read: rom.by live site (502/522, read via archive instead), xunsouzaixian.com Mean Well PFC repair page (403), octopart FEB107 copy (robots), archived elforum pages older than 2025, Wayback CDX domain search (service temporarily offline).
