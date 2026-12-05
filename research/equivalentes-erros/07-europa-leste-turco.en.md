# 07 — Europa do Leste e Turquia (romeno, tcheco, eslovaco, húngaro, búlgaro, sérvio/croata, grego, turco)

Versão em português (principal): [07-europa-leste-turco.md](07-europa-leste-turco.md)

## Resumo (pt-BR)

- **O tópico romeno do elforum foi lido inteiro (3 páginas, 2010–2013).** O esquema que o usuário "Cat6" desenhou da PPQ-1003-R4 foi postado só como imagem. O texto, porém, descreve quase toda a placa: Q3 2SK2850 (PWM), Q5 2SK1940 (PFC), 2SC4242 de partida, 2x SBL3040PT (3,3/5 V), BYQ28X200 (12 V), **AN7924 montado "invertido" para gerar os 24 V**, 2SA1020 + TL431 no 3,3 V, LM358 ("6358"), dois PC123S, BT169D e resistores de carga mínima interna (27 Ω / 51 Ω / 270 Ω). **FATO/RELATO**
- **O FAN4803 é alimentado por um enrolamento auxiliar do indutor PFC (L2)**, depois da partida pelo 2SC4242 (15 kΩ + zener 13,6 V). O datasheet diz que esse é o arranjo típico do FAN4803. O mesmo datasheet dá o UVLO: liga em 12 V (11,5–12,5) e desliga em 9,1 V. **FATO**
- **Dedução nova:** a partida pelo 2SC4242 entrega cerca de 13,0 V, só 0,5 a 1,5 V acima do UVLO. Com zener derivado, 2SC4242 fraco ou capacitores de 1 µF/4,7 µF/470 µF ruins, a fonte pode ficar na beira da partida, o que bate com o "só liga depois de replugar o J18". **NÃO VERIFICADO (dedução)**
- **A sobretensão (OVP) trava a fonte por tiristor (BT169D)** e só rearma com corte da rede AC. Limiares do datasheet: 3,6–4,3 V no 3,3 V e 5,75–6,75 V no 5 V. Os 5,5 V medidos ainda ficam abaixo do disparo. Os 2,9 V medidos ficam fora da tolerância de ±3% (3,2–3,4 V). **FATO (datasheet) + dedução**
- **Lista de capacitores do relato romeno:** um moderador mandou trocar os dois 1 µF/50 V, o 4,7 µF/50 V e o 470 µF/25 V da alimentação do CI antes de qualquer outra coisa. O autor não trocou (mediu com capacímetro e achou "bons"), não consertou e comprou outra fonte (Tailândia, 250 lei). **RELATO**
- **Equivalente: o Contex Cougar 36 usa outra fonte, a "LME BOARD 6741A-3/-4".** Num relato de 2024, um Cougar trava na inicialização com erros na placa SUC e na de câmera, com tensões OK e capacitores já trocados. **RELATO**
- **Documento HP c00264132 (software 3.0.1, a mesma versão do usuário):** "scanner not found" aparece se o JetImage estiver aberto quando a lâmpada desliga pelo agendamento. A correção é fechar o software ou voltar para um CD de recuperação anterior ao 3.0.1. O documento está em inglês, fora do idioma do meu escopo, mas não consta da lista do que já se sabe. **FATO**
- **Fontes de reposição na região:** a Mean Well eslovaca diz que a PPQ-1003D "não é mais vendida". Uma loja tcheca ainda lista a peça (919 Kč, prazo sob consulta), mas a descrição do anúncio é de outro modelo (PPQ-100D, com saídas diferentes). **Cuidado para não confundir PPQ-100D com PPQ-1003D.** **FATO**
- **Húngaro, tcheco, búlgaro, sérvio/croata, grego e turco:** nenhum tópico sobre PPQ-1003, FAN4803 em scanner, Contex ou 815mfp, nem sobre Código 10 FireWire em scanner (lista de buscas abaixo).

---

## Fault 1: PSU start

### 1.1 elforum.info — topic "FAN4803 (ML4803)", read in full (pages 1–3)

Thread: https://www.elforum.info/topic/33851-fan4803-ml4803/ (35 replies, 2010-04 to 2013-12). The board is identified as **PPQ-1003-R4** ("scrie de 3 ori… pe condensatorul C1") and then as **PPQ-1003D**. Outputs as posted: 3.3 V/10 A, 5 V/10 A, 12 V/2 A, 24 V/0.3 A.

The poster ("Cat6") drew the schematic and attached it, but **only as images** ("I-am facut si schema de pe placa", 2011-05-03; the start-up circuit photo was posted 2011-04-08). The images are not reachable as text. Everything below is what the posts say **in text**.

**Primary / start-up (RELATO, page 1, post of 2011-03-28 with comment id 456327 and post id 456507):**
- The start-up does not use the datasheet's R26/R27. A single **15 kΩ resistor**, fed from the 100 Hz rectified pulsating voltage *before diode CR1*, drives a transistor (**2SC4242**) whose base sits on a **13.6 V zener**. The emitter output goes to **C11** (the VCC capacitor). https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=456327
- "2SC4242 … which feeds the FAN4803 at first, mounted in common-base connection" (as written by the poster). **Q3 = 2SK2850** is the PWM MOSFET driving the main transformer, single-ended. **Q5 = 2SK1940** is the PFC MOSFET driving inductor **L2**, "which from its secondary feeds the FAN4803". https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=456507
- After start, the IC runs from an auxiliary winding on the **PFC inductor**. Moderator "danb1974" called this an "interesting way, usually a dedicated winding of the main transformer is used". https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=461279 — **Contradiction (FATO):** the FAN4803 datasheet says "VCC is typically produced by an additional winding off the boost inductor or PFC Choke, providing a voltage that is proportional to the PFC output voltage". So this is the reference design, not an oddity. https://www.mouser.com/ds/2/308/FAN4803-1-1191942.pdf

**Secondary / feedback (RELATO, post id 456507):**
- 2x **SBL3040PT** Schottky (30 A/40 V) for 3.3 V and 5 V; **BYQ28X200** (10 A/200 V) for 12 V. All on the heatsink.
- **24 V comes from an AN7924** (a negative regulator) wired with its output to ground and its ground pin to +24 V.
- **3.3 V is derived from the same winding as 5 V**, using a **2SA1020 PNP + TL431**. Dedução: that pair is the classic mag-amp reset driver, so this agrees with the "mag-amp post-regulator" already in our notes. **NÃO VERIFICADO (dedução)**
- A dual op-amp marked "**6358**" (LM358 pinout) drives the LED of a **PC123S** (U3), the regulation optocoupler.
- A **second optocoupler** is fed from the 3.3 V and 5 V rails through two zeners (**3.6 V** and **5.4 V**). It conducts only when the rails rise above those values, so it is an OVP sense. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=456507
- On the primary side, that second optocoupler's transistor fires a **BT169D thyristor**, i.e. a latching shutdown. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=459322
- **Built-in dummy loads:** 27 Ω on 3.3 V, 51 Ω on 5 V, 270 Ω on 12 V, all 2–3 W. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=456507 — Dedução: about 0.12 A, 0.1 A and 0.044 A. That is far below the datasheet's 2 A minimum on 5 V, so the PSU relies on the scanner's main board for most of its minimum load. **NÃO VERIFICADO (dedução)**

**Measurements reported on that (defective) unit (RELATO):**
- VCC (pin 7) **14.6 V, stable but very noisy**. No voltage on pin 6 (ILIMIT). Outputs stable, low and noisy. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=459322
- PWM frequency measured at **33 kHz**. The poster noted the CP-2 should run PWM at 134 kHz. https://www.elforum.info/topic/33851-fan4803-ml4803/page/2/
- Transformer: primary 0.6 Ω, 36 turns, copper-strip secondaries. The poster unwound it and declared it good. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=462709

**Advice given (RELATO):**
- danb1974: without an ESR meter, replace every small electrolytic except C1. Scope pin 7 to see whether it oscillates between the IC's on/off thresholds. Check pin 6 for spikes that trip protection, check the primary snubber, then the feedback. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=458445
- danb1974: suspects the IC filter capacitor and the chip "running in bursts". https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=460450
- danb1974: "I would change **the two 1 µ/50 V and the 4µ7/50 V** before starting to debug such a thing; actually also the **470 µ/25 V**. The two 1 µ are the most suspect if something is wrong on the IC supply." https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=461279
- danb1974: capacitance readings are meaningless here; replace them regardless, because ESR can be 10x higher with normal capacitance. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=463245
- nostrom: check the output capacitors, the optocouplers and the OVP circuit. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=457025

**Outcome (RELATO):** not repaired. "Incredible, all parts checked… none defective. I made the schematic of the board. I give up." https://www.elforum.info/topic/33851-fan4803-ml4803/page/2/ The poster had ordered a new unit from Thailand (about 2 months, 250 lei). https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=459862 He never replaced the electrolytics; he only measured them with a capacitance meter (comment 462709).

**Page 3 (2013) (RELATO):** another user has a PSU with a dead FAN4803. The advice: a dead IC shows very low resistance on its supply pin; FAN4803 is available on eBay (about US$6 from China); replace all small electrolytics. The part offered was "FAN4803CP1". **Dedução:** the PPQ uses CP-2; CP-1 runs PWM at 67 kHz instead of 134 kHz and is **not** a drop-in. https://www.elforum.info/topic/33851-fan4803-ml4803/page/3/

### 1.2 How these facts bear on our symptom

- **FATO (FAN4803 datasheet):** UVLO enable 11.5–12.5 V (typ. 12 V), disable 9.1 V (hysteresis 2.4–3.4 V). Start-up current 150–400 µA. VCC-OVP 15.5–16.8 V shuts down the PFC. Internal clamp 16.7–18.3 V. Pin 7 = VCC, pin 6 = ILIMIT (1.5 V), pin 5 = VDC (opto feedback). https://www.mouser.com/ds/2/308/FAN4803-1-1191942.pdf
- **FATO (Mean Well datasheet, PPQ-1003D column):** 3.3 V 0–15 A, **5 V 2–15 A**, 12 V 0.2–3 A, 24 V 0–1 A. Tolerance ±3 % on 3.3 V/5 V. Adjust range 3.14–3.63 V and 4.75–5.5 V. **OVP CH1 3.6–4.3 V, CH2 5.75–6.75 V, "shut down o/p voltage, re-power on to recover"**. Setup time 800 ms. https://www.meanwell.com/Upload/PDF/PPQ-1003/PPQ-1003-SPEC.PDF
- **NÃO VERIFICADO (dedução) — start margin.** Zener 13.6 V minus Vbe (about 0.6 V) gives about 13.0 V on C11. That is only 0.5–1.5 V above the UVLO enable threshold. A low-drifted zener, a leaky C11, or a weak 2SC4242/15 kΩ path could leave VCC hovering at the threshold. That would give random or "second try" starting, and temperature dependence, which matches the Spanish workshop note already in our list. Measuring pin 7 at power-on (does it reach 12 V? does it saw-tooth between 9 and 12 V?) would test this directly.
- **NÃO VERIFICADO (dedução) — hand-over.** Once running, VCC comes from the PFC choke aux winding. At light load the PFC duty falls, and the FAN4803 also cuts the PFC on a sudden load drop. If that winding's rectifier capacitors (the 1 µF/4.7 µF named by danb1974) have high ESR, VCC can sag below 9.1 V right after start. Re-plugging J18 changes the load the instant the PSU comes up, and an ATX supply (no PFC-choke VCC, standby rail) would not show this.
- **NÃO VERIFICADO (dedução) — OVP latch.** The BT169D latch holds until the AC is removed. If the "won't start" state were an OVP latch, re-plugging J18 alone should **not** clear it. So the J18 behaviour points more to a start/hand-over problem than to OVP. The 5.5 V measured is below the 5.75 V minimum trip, and the zener + LED threshold (5.4 V + about 1 V) is also above it.
- **NÃO VERIFICADO (dedução) — 2.9 V on 3.3 V.** This is out of tolerance (3.2–3.4 V) while 5 V is high. That pattern fits a weak mag-amp/2SA1020/TL431 branch, or a feedback loop that over-drives 5 V to lift 3.3 V. The 2SA1020/TL431 pair and its capacitors are worth checking.

### 1.3 Other regions
- Hungarian (hobbielektronika.hu internal search): "PPQ-1003", "PPQ" and "815mfp" return no hits. "FAN4803" returns only the general SMPS topic, with an unrelated SP-200 mention. https://www.hobbielektronika.hu/forum/index.php?sf=FAN4803
- Czech/Slovak, Bulgarian, Serbian/Croatian, Greek, Turkish: no PPQ-1003 or FAN4803 start-up threads found (see "Searches run").

---

## Fault 2: FireWire Code 10

- No topic found in Romanian, Czech, Slovak, Hungarian, Bulgarian, Serbian/Croatian, Greek or Turkish about Code 10 ("cod 10", "kód 10", "10-es kód", "kod 10", "κωδικός 10") on a Contex/HP scanner or on TSB43AA82-based devices.
- **Out of language scope, but not in the "already known" list (FATO):** HP document c00264132, "HP Designjet cc800ps, 815mfp and 4200 Scanner – Scanner not Found Message". It applies **only to version 3.0.1 software**: if JetImage is open when the scheduled lamp-off happens, "scanner not found" appears and the touchscreen must be rebooted. Fix: exit JetImage before leaving the unit, or "use a previous recovery CD version (prior to 3.0.1)". https://support.hp.com/ee-en/document/c00264132 — This is not Code 10, but it is a 3.0.1-specific detection failure on the same system, and HP's fallback (older recovery CD) is relevant.
- Related equivalent (RELATO): a 2024 Contex Cougar 36 owner reports the scanner "stays in the initialization sequence with errors on the SUC board and camera board" after a long idle period. He had replaced the PSU (LME 6741A-4) capacitors and found voltages OK; no answer was posted. https://www.elforum.info/topic/120185-service-manual-contex-cougar-36/?do=findComment&comment=2207740

---

## Other (camera/profile, equivalents, parts sources)

**Equivalents**
- **Contex Cougar 36 / Cougar Tx 36 use a different PSU: "LME BOARD 6741A-3"** (2016) and "6741A-4" (2024). The 2016 owner had burnt parts with unreadable markings and solved it by buying another PSU. **RELATO** https://www.elforum.info/topic/120185-service-manual-contex-cougar-36/ — So PPQ-1003 findings may not transfer to Cougar-branded units, and LME 6741A is a second search key for Cougar/Vidar Atlas units. **NÃO VERIFICADO (dedução)**

**Parts sources (Central Europe / Turkey)**
- Mean Well's Slovak distributor JDC: PPQ-1003D "**Tento produkt sa už nepredáva**" (no longer sold). Its spec line matches the D variant (3.3 V 0–15 A, 5 V 2–15 A, 12 V 0.2–3 A, 24 V). **FATO** https://www.meanwell.sk/napajacie-zdroje/open-frame/open-frame-standard/ppq-100/show/ppq-1003d-open-frame
- czech-meanwell.cz (MI6 s.r.o.) lists "PPQ-1003D", 919 Kč incl. VAT, availability "Poptat termín" (ask for lead time). **But its description is for PPQ-100D** (5 V/8 A, 24 V/2 A, 12 V/0.6 A, −12 V/0.6 A), a different pinout and output set. Confirm the exact part before ordering. **FATO** https://www.czech-meanwell.cz/meanwell/PPQ-1003D-Mean-Well-Spinany-zdroj-otevreny-ctyrhlad-d4976.htm
- TME (Slovak site) still has a PPQ-1003D product page; stock was not visible in what I read. **FATO (page exists) / stock NÃO VERIFICADO** https://www.tme.eu/sk/details/ppq-1003d/otvorene-zdroje/mean-well/
- Mouser Turkey listing for PPQ-1003D shows a lifecycle status of "Geçersiz". **NÃO VERIFICADO (search snippet only)** https://www.mouser.com.tr/tr/ProductDetail/MEAN-WELL/PPQ-1003D?qs=V9a8iPeg90z%2FAhuwNVkZ8A%3D%3D
- FAN4803CP2 replacement: a TI E2E thread asks for an alternative to FAN4803CP2 (67/134 kHz) and names UCC28516 as a candidate, noting it is at LTB (last-time-buy). **NÃO VERIFICADO (search snippet only)** https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/1364547/ucc28516-alternative-to-fan4803cp2

**Camera / profile errors (30/40):** nothing found in my languages.

---

## Searches run

| # | Query | Language / site | Result |
|---|---|---|---|
| 1 | `site:elforum.info PPQ-1003` | RO | 0 |
| 2 | `"PPQ-1003" sursa Mean Well` | RO | datasheets only |
| 3 | `"PPQ-1003D"`, `"PPQ-1003-R4"`, `"PPQ-1003" forum` | any | 0 relevant |
| 4 | `elforum.info PPQ-1003 sursa` (WebSearch) | RO | 0 relevant |
| 5 | `elforum mean well PPQ-1003 2SC4242 pornire` | RO | 0 relevant |
| 6 | `elforum.info sursa Mean Well nu porneste scanner HP Designjet` | RO | generic elforum threads |
| 7 | elforum internal search `?q=PPQ-1003` | RO | blocked (login required) |
| 8 | `site:elforum.info "PPQ"` | RO | **topic 33851 (FAN4803)** |
| 9 | `site:elforum.info "Mean Well" sursa nu porneste` | RO | unrelated |
| 10 | `site:elforum.info FAN4803` | RO | topic 33851, topic 77118 (generic, read), SMPS build thread |
| 11 | `site:elforum.info Contex scanner` | RO | **topic 120185 (Cougar 36)** |
| 12 | `site:elforum.info Designjet sursa plotter`, `… scanner A0 plotter HP sursa` | RO | 0 |
| 13 | `site:elforum.info "LME" 6741A sursa` | RO | topic 120185 only |
| 14 | `site:elforum.info firewire cod 10 dispozitiv nu poate porni` | RO | unrelated |
| 15 | `site:forum.softpedia.com Contex scanner OR "Designjet 815"` | RO | 0 |
| 16 | `Contex skener zdroj nestartuje` | CS | Contex official pages only |
| 17 | `site:forum.hw.cz Mean Well zdroj nenaběhne`, `site:forum.hw.cz FAN4803` | CS | 0 |
| 18 | `forum.hw.cz zdroj Mean Well nenaběhne po zapnutí PFC` (WebSearch) | CS | unrelated |
| 19 | `site:elweb.cz PPQ zdroj Mean Well` | CS | 0 |
| 20 | `velkoformátový skener Contex FireWire chyba ovladač` | CS | Contex guides (EN) |
| 21 | `"Contex" skener "FireWire" ovladač "kód 10"` (WebSearch) | CS | unrelated |
| 22 | `"Designjet 815" skener`, `"Designjet 815" OR "Designjet 815mfp" fórum oprava skener` | CS/SK | HP/manual pages only |
| 23 | `"FAN4803" zdroj nestartuje oprava` (WebSearch) | CS/SK | elektroda (PL, out of scope) |
| 24 | `site:hobbielektronika.hu PPQ-1003` / `FAN4803` / `Contex szkenner` | HU | FAN4803 → generic SMPS/ATX threads |
| 25 | hobbielektronika internal search: `PPQ-1003`, `PPQ`, `FAN4803`, `Contex`, `Designjet`, `815mfp` | HU | no relevant hits ("Nincs találat" for PPQ-1003, 815mfp) |
| 26 | `elektrotanya PPQ-1003 OR "Mean Well PPQ" schematic` | HU | 0 |
| 27 | `Contex tarayıcı arıza güç kaynağı` | TR | generic |
| 28 | `HP Designjet 815 tarayıcı firewire hata kodu 10` | TR | HP error-code pages (EN) |
| 29 | `Mean Well PPQ-1003 güç kaynağı çalışmıyor` | TR | Mean Well pages |
| 30 | `site:donanimhaber.com Contex tarayıcı` | TR | 0 relevant ("context" false hits) |
| 31 | `site:elektroniksohbet.com FAN4803` | TR | 0 |
| 32 | `plotter tarayıcı Designjet 815mfp scanner 4200 forum` (location TR) | TR | **HP c00264132** |
| 33 | `"FAN4803" besleme arıza forum` (WebSearch) | TR | unrelated |
| 34 | `geniş format tarayıcı Contex arıza firewire sürücü` | TR | driver sites |
| 35 | `Contex скенер захранване не тръгва` | BG | Contex pages only |
| 36 | `FAN4803 захранване не тръгва форум` | BG | generic PC-PSU threads, FAN4803 datasheet |
| 37 | `site:hardwarebg.com Contex скенер OR плотер Designjet 815` | BG | 0 |
| 38 | `Contex skener napajanje ne radi Designjet 815` | SR/HR | unrelated |
| 39 | `"FAN4803" napajanje ne pali forum` (WebSearch) | SR/HR/SL | pcekspert (PC, unrelated, read) |
| 40 | `site:hlektronika.gr FAN4803 OR "Mean Well" τροφοδοτικό δεν ξεκινάει` | EL | unrelated |
| 41 | `Contex σαρωτής plotter HP Designjet 815 επισκευή` | EL | HP pages only |
| 42 | `site:insomnia.gr Contex scanner OR σαρωτής Contex` | EL | price list only |
| 43 | `"PPQ1003" OR "PPQ-1003D" OR "PPQ-1003-R4"` + regional words for PSU | multi | distributor listings (CZ/SK/TR) |
| 44 | `Q1278-60072 OR Q1278-60015 OR "Contex GB67M"` | any | 0 |
| 45 | `WIDEsystem Contex driver FireWire "cod 10" OR "kód 10" OR "kod 10" OR "10-es kód"` | multi | 0 |

Pages opened: elforum topic 33851 p.1–3, topic 120185, topic 77118; Mean Well PPQ-1003 spec PDF; FAN4803 datasheet (Mouser, pp. 1–4); HP c00264132; meanwell.sk PPQ-1003D; czech-meanwell.cz PPQ-1003D; TME (sk) PPQ-1003D; hobbielektronika internal search (6 queries); pcekspert thread (summary).

## Not found

- **The schematic image** drawn by "Cat6" on elforum (attachments not readable; the forum search needs a login). The text description in 1.1 is all that was available.
- Any other PPQ-1003 / PPQ-1003D / PPQ-1003-R4 repair thread in RO, CS, SK, HU, BG, SR/HR, EL or TR.
- Any thread in these languages on HP Designjet 815mfp / cc800ps / Scanner 4200, or on Contex Chameleon/Cougar FireWire Code 10, TSB43AA82, IMDB01 or SUCF01.
- Any page with the HP part numbers Q1278-60072 / Q1278-60015 in these languages.
- Anything on camera/light-profile errors 30/40 in these languages.
- forum.hw.cz and elweb.cz: no hits through external search, and their internal search was not reachable in a usable way.
