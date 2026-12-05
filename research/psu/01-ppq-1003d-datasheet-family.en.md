# Mean Well PPQ-1003D and the PPQ-100 / PPQ-1003 family: datasheets, specs, EOL, siblings

Versão em português (principal): [01-ppq-1003d-datasheet-family.md](01-ppq-1003d-datasheet-family.md)

Research date: 2026-12-05. Scope: the PSU itself (HP Designjet 815mfp / Contex scanner supply).
Claim labels: **VERIFIED** = read on the fetched page/PDF; **REPORTED** = forum or distributor anecdote;
**UNVERIFIED** = could not be opened or confirmed; **INFERENCE** = my reasoning, not a source statement.

## Resumo (pt-BR)

- Localizei e li três revisões oficiais do datasheet da série PPQ-1003 (21/02/2012, 28/06/2012 "PPQ-1003N" e 17/07/2015) e uma versão antiga da CUI/V-Infinity (VPPQ-1003D, mesma fonte com outra marca, ainda com norma UL1950), que é a mais próxima de uma unidade de 2005.
- Dado mais importante para o defeito: o canal de +5 V exige carga mínima de 2 A e o de +12 V exige 0,2 A (faixa de corrente 2~15 A e 0,2~3 A); +3,3 V e +24 V não têm carga mínima. A Mean Well afirma que, abaixo da carga mínima, a tensão fica instável ou fora da tolerância.
- A sobretensão (OVP em 3,3 V: 3,6~4,3 V; em 5 V: 5,75~6,75 V) desliga a saída e só volta religando a entrada AC. A sobrecarga volta sozinha (limitação de corrente constante nas revisões de 2012/2015; "hiccup" na versão antiga da CUI).
- Tempo de partida especificado: 800 ms de setup e 50 ms de subida em plena carga; hold-up de 16 ms (versão antiga) ou 18 ms.
- Conectores: CN1 = JST B3P-VH (AC), CN2 = JST B5P-VH (pinos 1-3 = +5 V, 4 = +12 V, 5 = +24 V), CN3 = JST B8P-VH (pinos 1-3 = +3,3 V, 4-8 = COM); par: carcaça JST VHR e terminal SVH-21T-P1.1.
- Os trimpots aparecem no datasheet apenas como "+3.3V ADJ" e "+5V ADJ" (os nomes SVR1/SVR2 não aparecem em nenhuma revisão lida). O diagrama de blocos mostra "active start circuit", amplificador magnético para o 3,3 V e dois optoacopladores (realimentação e OVP).
- A série está descontinuada (distribuidor: últimos pedidos até 30/09/2017). Não existe substituto direto com 3,3/5/+12/+24 V: a QP-150-3D sugerida por semelhança tem 5/3,3/24/−12 V, sem +12 V.
- Não encontrei esquema, engenharia reversa, lista de componentes nem teardown do PPQ-1003 ou dos irmãos; nem o aviso de EOL da própria Mean Well, nem o número de arquivo UL específico do PPQ-1003.

## 1. Datasheets located (all revisions found)

| # | Document | Revision / date | Status | URL |
|---|----------|-----------------|--------|-----|
| 1 | Mean Well PPQ-1003 series (A/B/C/D), 3 pages | File name PPQ-1003-SPEC 2012-02-21 | VERIFIED (text extracted from PDF) | https://allchip.ru/content/pdfs/271/8680669.pdf |
| 2 | Mean Well PPQ-1003 series, 3 pages | File name PPQ-1003N-SPEC 2012-06-28 | VERIFIED (pages rendered and read) | https://www.tme.com/Document/9923497fe6210b96881b334ee8c3edb1/PPQ-1003-SPEC.PDF |
| 3 | Mean Well PPQ-1003 series, 3 pages | PDF title "PPQ-1003-20150717" (2015-07-17) | VERIFIED (tables read; page-3 drawing only as text) | https://onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf |
| 4 | CUI / V-Infinity VPPQ-1003D (rebrand of the same unit, 3.3/5/12/24 V), 2 pages | Undated; cites UL1950 / EN60950, so older than #1-#3 | VERIFIED | https://datasheetbank.com/pdf-view/VPPQ-1003D-CUI.pdf |
| 5 | Mean Well PPQ-100 series (B/C/D, no 3.3 V rail), 2 pages | Dated 2003-03-21 | VERIFIED | https://www.dessy.ru/include/images/ware/pdf/p/ppq100.pdf |
| 6 | Mean Well PPQ-100 series, 2 pages | Late revision (EN55032, 3-year warranty); no date read | VERIFIED | https://www.power-supplies-australia.com.au/sites/default/files/specifications/MEAN%20WELL%20PPQ-100%20DATA%20SHEET.pdf |
| 7 | "PPQ-1003_12" copy on dtsheet | Unknown | UNVERIFIED (site blocks fetching) | https://dtsheet.com/model/3045834 |
| 8 | Astrodyne-branded PPQ-1003 listing | Unknown | UNVERIFIED (download link redirects to a parts index) | https://www.electronicsdatasheets.com/manufacturers/astrodyne-tdi/parts/ppq1003d |
| 9 | Other mirrors (eeworld, datasheets.com, Mean Well Australia 2024 copy of PPQ-100) | Unknown | UNVERIFIED (not opened) | https://en.eeworld.com.cn/datasheet/view/2564489.html ; https://www.datasheets.com/mean-well/ppq-1003c ; https://www.meanwellaustralia.com.au/sites/default/files/2024-09/MEAN%20WELL%20PPQ-100%20DATA%20SHEET.pdf |

Notes:
- TME's product page for PPQ-1003D links document #2 and marks the product as withdrawn (VERIFIED): https://www.tme.com/us/en-us/details/ppq-1003d/open-frame-power-supplies/mean-well/
- No datasheet contemporary with the scanner (2004-2006) under the Mean Well name was found. Document #4 is the closest proxy.
- INFERENCE: the file name changing to "PPQ-1003N" in June 2012 together with efficiency rising from 72 % to 76.5 % and inrush from 40 A to 50 A suggests a redesign in 2012. A 2005 unit should be compared against #4 and #1, not #2/#3.

## 2. PPQ-1003D specifications by revision

Channel naming on all revisions: CH1/V1 = +3.3 V, CH2/V2 = +5 V, CH3/V3 = +12 V, CH4/V4 = +24 V. This matches the unit's own label (local photo `/home/claude/agents/fonte/t_7b8ee6e0.jpg`: "MODEL: PPQ-1003D ... V1 +3.3V, V2 +5V, V3 +12V, V4 +24V").

| Parameter | CUI VPPQ-1003D (old, #4) | 2012-02-21 (#1) | 2012-06-28 "N" (#2) | 2015-07-17 (#3) |
|---|---|---|---|---|
| Rated current 3.3 / 5 / 12 / 24 V | 10 / 10 / 2 / 0.3 A | same | same | same |
| **Current range (min ~ max)** | 0~15 A / **2~15 A** / **0.2~3 A** / 0~1 A | same | same | same |
| Rated power | 114.2 W | 114.2 W | 114.2 W | 114.2 W |
| Ripple and noise (max, p-p) | 100 / 100 / 180 / 150 mV | 100 / 100 / 150 / 150 mV | 100 / 100 / 150 / 150 mV | 100 / 100 / 150 / 150 mV |
| Adjust range | "+10 % / -5 %" (CH1, CH2) | 3.14~3.63 V; 4.75~5.5 V; 12 V and 24 V not adjustable | same | same |
| Voltage tolerance | ±3 / ±3 / ±6 / ±6 % | ±3 / ±3 / ±6 / ±6 % | ±3 / ±3 / +7, -2 / ±6 % | ±3 / ±3 / +7, -2 / ±6 % |
| Line regulation | ±1 / ±1 / ±2 / ±1 % | same | same | same |
| Load regulation | ±2 / ±2 / ±6 / ±1 % | same | same | same |
| Setup, rise time | 800 ms, 50 ms at full load | 800 ms, 50 ms | 800 ms, 50 ms | 800 ms, 50 ms |
| Hold-up time | 16 ms at full load | 18 ms | 18 ms | 18 ms |
| Efficiency (typ.) | 72 % | 72 % | 76.5 % | 76.5 % |
| Inrush (cold start) | 40 A | 40 A | 50 A | 50 A |
| AC current | 1.65 A/115 V, 0.85 A/230 V | same | same | same |
| Leakage current | <1 mA / 240 VAC | same | same | same |
| Overload | 105~135 %, **hiccup**, auto recovery | 105~135 % of rated power, **constant current limiting**, auto recovery | same as #1 | same as #1 |
| Over-voltage | CH1 3.6~4.3 V; CH2 5.75~6.75 V (recovery not stated) | same thresholds; **output shuts down, AC must be cycled to recover** | same | same |
| Over-temperature protection | none listed | none listed | none listed | none listed |
| Switching frequency | PFC 67 kHz, PWM 134 kHz ("optional") | same | same | not readable in text extraction |
| Working temperature | -10~+60 °C with derating | same | same | same |
| Withstand voltage | I/P-O/P 3 kVAC, I/P-FG 1.5 kVAC, O/P-FG 0.5 kVAC | same | same | I/P-FG raised to 2 kVAC |
| Safety standards | UL1950, TUV EN60950 | UL60950-1, TUV EN60950-1 | same | same |
| EMC emission | CISPR22 / EN55022 Class B | EN55022 Class B, EN61000-3-2,-3 | same | EN55032 Class B |
| MTBF | not given | 150.6 k h min, MIL-HDBK-217F, 25 °C | same | same |
| Dimensions | 178 x 108 x 38 mm | 177.8 x 107.95 x 40 mm | same | same |
| Weight / packing | 0.5 kg | 0.62 kg; 24 pcs / 15.5 kg | same | same |
| Warranty | 2 years | 2 years | 2 years | not readable in text extraction |

All cells VERIFIED against the document in the column header (URLs in section 1).

Derating (VERIFIED, #2 and #3, same curve in #4):
- With about 17 CFM forced air at 10 cm: 100 % load up to 50 °C, falling to roughly 80 % at 60 °C.
- Natural convection: 70 % load up to 40 °C, 60 % at 50 °C, 50 % at 60 °C.
- Input-voltage derating: 90 % load at 90 VAC, 100 % from 100 VAC upward.
- The mechanical drawing in #2 shows a fan symbol with "18CFM min." next to the board.

Datasheet notes (VERIFIED, #1-#3): parameters are taken at 230 VAC, rated load, 25 °C; ripple is measured with 20 MHz bandwidth on a 12-inch twisted pair with 0.1 uF and 47 uF across it; tolerance figure includes set-up, line and load regulation; heat sinks HS1 and HS2 must not be shorted together. The older CUI sheet adds that load regulation is measured from 20 % to 100 % load with the other outputs at 60 %, and that total load must stay within rated power.

### What this means for the fault (INFERENCE, clearly not a source statement)

- The +5 V rail is specified only from 2 A upward and the +12 V rail from 0.2 A. If the scanner draws less than that during the first moments of power-up, the supply is outside its specified operating area. Mean Well's FAQ (section 5) says that without the minimum load the output is unstable or out of tolerance. This should be measured, not assumed: +5 V and +12 V current at power-on.
- The OVP latches until AC is cycled. A latched OVP would need the mains plug to be pulled, while the reported workaround is re-plugging the DC connector; so a latched OVP does not fit the symptom as described unless AC is also being cycled.
- No capacitor-life statement exists in any PPQ datasheet revision.

## 3. Connectors, trim pots, fuse, mounting (PPQ-1003, VERIFIED in #1 and #2; #3 tables agree)

| Ref | Header on board | Pin assignment | Mating housing | Crimp terminal |
|---|---|---|---|---|
| CN1 (AC in) | JST B3P-VH or equivalent | 1 = AC/L, 2 = no pin, 3 = AC/N | JST VHR or equivalent | JST SVH-21T-P1.1 or equivalent |
| CN2 (DC out) | JST B5P-VH or equivalent | 1, 2, 3 = V2 (+5 V); 4 = V3 (+12 V); 5 = V4 (+24 V) | JST VHR or equivalent | JST SVH-21T-P1.1 or equivalent |
| CN3 (DC out) | JST B8P-VH or equivalent | 1~3 = V1 (+3.3 V); 4~8 = COM | JST VHR or equivalent | JST SVH-21T-P1.1 or equivalent |

- The datasheet gives the housing family only ("VHR"); the exact pole-count part numbers (for example VHR-5N, VHR-8N) are not printed there. UNVERIFIED by this research; take them from the JST VH catalogue.
- Earth: a separate FG tab near CN1; mounting hole M1 is the safety ground (PPQ-100 sheet #6 states this explicitly and recommends bonding M1-M4 to chassis; VERIFIED for PPQ-100, drawing-only for PPQ-1003).
- Trim pots: labelled only "+3.3V ADJ" (near CN3) and "+5V ADJ" (near CN2) on the drawing. The designators SVR1/SVR2 do not appear in any revision read. Which silk-screen designator maps to which rail must be read from the board. VERIFIED (absence), #1 and #2.
- Fuse: FS1, drawn as "AC FUSE F4A/250V". VERIFIED, #2.
- Mounting: 4 holes of 3.96 mm; hole pattern 165.1 x 95.25 mm; board 177.8 x 107.95 mm; height 40 mm plus 3 mm maximum lead protrusion below. VERIFIED, #2.
- PPQ-100 (non-3.3 V sibling) differs: CN1 is a 5-pin B5P-VH (1 = FG, 3 = L, 5 = N); CN2 pins 1,2 = V2, 3 = NC, 4 = V3, 5 = V4; CN3 pins 1~4 = V1, 5~8 = COM. VERIFIED, #6. Do not mix the two pinouts.

## 4. Block diagram (PPQ-1003, VERIFIED from page 3 of #2; #1 text agrees)

Signal chain as drawn:
1. Input, then EMI filter and rectifiers, with FG reference.
2. PFC circuit, then power switching stage and main transformer.
3. A block named "ACTIVE START CIRCUIT" fed from the rectified input and feeding the "PWM & PFC CONTROL" block (the single controller; on the real unit this is the FAN4803CP-2 seen in the local photo).
4. Secondary side:
   - V4 (+24 V): rectifiers and filter followed by a separate "REGULATOR" block (post-regulated).
   - V3 (+12 V): rectifiers and filter only (cross-regulated, hence the ±6 % load regulation and the 0.2 A minimum load).
   - +3.3 V: a block marked "MA & CONTROL" (magnetic amplifier post-regulator) followed by rectifiers and filter.
   - +5 V: rectifiers and filter; this is the rail the main loop senses.
5. A "DETECTION CIRCUIT" on +3.3 V / +5 V drives one optocoupler back to the controller (feedback).
6. An "O.V.P." block drives a second optocoupler back to the controller (the latching over-voltage shutdown).

Consequences for the repair (INFERENCE): there are two optocouplers, one in the regulation loop and one in the OVP path; replacing "the optocoupler" should identify which one. The start circuit is an active one, so the start-up path contains semiconductors in addition to resistors and the controller's VCC capacitor.

PPQ-100 block diagram (VERIFIED, #6): same structure without the mag-amp branch, single "fosc 70 kHz", regulators on V3 and V4.

## 5. Mean Well application notes / FAQ / manuals that apply

| Topic | What the source says (paraphrased) | Status | URL |
|---|---|---|---|
| Minimum load | Multi-output models can require a minimum load per output; it is read from the "current range" row; without it the output can be unstable or outside tolerance. | VERIFIED | https://www.meanwell.com/qa.aspx?c=9 (Q3) |
| Overload protection types and recovery | Defines foldback, constant-current, over-power, hiccup and shut-off; recovery is either automatic or by re-applying AC. | VERIFIED | https://www.meanwell.com/qa.aspx?c=9 (Q13) |
| Shutdown that clears after power cycling | Attributed in general to overload or over-temperature protection. | VERIFIED | https://www.meanwell.com/qa.aspx?c=9 (Q4) |
| Inrush | Large half-cycle current at every switch-on; rapid on/off cycling is discouraged. | VERIFIED | https://www.meanwell.com/qa.aspx?c=9 (Q6) |
| MTBF vs life cycle | MTBF is a statistical figure (MIL-HDBK-217F); "life cycle" is estimated from electrolytic-capacitor temperature rise. No figure is given for PPQ. | VERIFIED | https://www.meanwell.com/qa.aspx?c=9 (Q10) |
| Ripple measurement | 20 MHz bandwidth, short ground, 0.1 uF plus 47 uF at the test point. | VERIFIED | https://www.meanwell.com/qa.aspx?c=9 (Q14) |
| Open-frame installation manual | Keep at least 5 mm insulation below the board and about 10 mm around; FG must be earthed; supplies above 120 W may need forced air; altitude derating. Dated 2023-11-21. PPQ is not in its family list but PPT is. | VERIFIED | https://www.meanwell.com/Upload/PDF/PCB_EN.pdf |
| Lifetime and reliability article | Not available (page returns "content not found"). | UNVERIFIED | https://www.meanwell.com/newsInfo.aspx?c=5&i=739 |
| Parallel operation, cross-regulation app note specific to PPQ | Nothing found. | not found | - |

## 6. End of life and replacements

| Claim | Status | URL |
|---|---|---|
| PPQ-1003 is shown as a discontinued product by Mean Well Australia; variants listed there are A/B/C only; no alternative is named. | VERIFIED | https://www.meanwellaustralia.com.au/node/1851 |
| A Mean Well authorized distributor lists PPQ-1003B as discontinued with final orders due by 2017-09-30. | VERIFIED (distributor page) | https://www.onlinecomponents.com/en/mean-well/ppq1003b-11952740.html |
| The same distributor names QP-150-3B as the recommended replacement for PPQ-1003B. | VERIFIED (distributor page) | same URL |
| TME marks PPQ-1003D as withdrawn from its offer. | VERIFIED | https://www.tme.com/us/en-us/details/ppq-1003d/open-frame-power-supplies/mean-well/ |
| Mean Well's current "End of Life" and "Discontinued" lists (updated 2026-06-30) do not contain PPQ at all, because they only go back to 2024. | VERIFIED | https://www.meanwell.com/EndOfLife.aspx ; https://www.meanwell.com/DiscontinuedProducts.aspx |
| Mean Well's product search returns no PPQ-1003 entry. | VERIFIED (empty result) | https://www.meanwell.com/webapp/product/search.aspx?prod=PPQ-1003 |
| QP-150 series rails: QP-150-3D = 5 V 10 A, 3.3 V 10 A, +24 V 2.5 A, -12 V 0.6 A; QP-150B/-3B = 5 / 3.3 / +12 / -12 V. No QP-150 model offers +12 V and +24 V together with 3.3 V and 5 V. | VERIFIED | https://www.meanwellaustralia.com.au/products/QP-150 |
| Therefore no single current Mean Well catalogue model was identified as a drop-in for the PPQ-1003D rail set (3.3 / 5 / +12 / +24 V). | INFERENCE from the row above; a full catalogue scan was not done | - |
| Mean Well's own EOL notice for PPQ-1003 with its official replacement suggestion. | not found | - |

Sibling status: PPT-125 is still current (datasheet dated 2024-10-30) and PPS-125 is listed as discontinued by Mean Well Australia (search result title only, UNVERIFIED): https://www.meanwellaustralia.com.au/products/PPS-125

## 7. Safety-agency information

| Claim | Status | URL |
|---|---|---|
| Datasheets state UL60950-1 and TUV EN60950-1 approval (UL1950 / EN60950 on the older CUI sheet); the 2012 sheet shows PFC, cULus recognized, TUV, CB and CE marks. | VERIFIED | section 1, #2 and #4 |
| Mean Well's UL recognized-component file for ITE/AV power supplies is QQJQ2.E183223. The current listing includes PPT-125 and PPS-125 models; PPQ models do not appear in it. | VERIFIED (third-party copy of a UL Product iQ printout, undated) | https://manuals.plus/m/9bf7e57940a80a194619cbfa0027679d76fa298a178eef60877bd0b7d5b8b85f |
| That PPQ-1003 was covered by file E183223 while in production. | UNVERIFIED (plausible, not confirmed) | - |
| TUV certificate number, CB report number. | not found | - |

## 8. Teardowns, schematics, repair reports

| Item | Finding | Status | URL |
|---|---|---|---|
| Schematic or reverse-engineered schematic of PPQ-1003 / PPQ-100 | None found in English, German, Russian, Chinese, Portuguese or Spanish searches. | not found | - |
| Component list / BOM | None found. | not found | - |
| Teardown or board photos of PPQ-1003 | None found beyond distributor product photos. | not found | - |
| Schematics of siblings PPT-125, PPS-125, PPD-100 | None found. No source confirms that these use FAN4803/ML4803; the current PPT-125 is a different, smaller board (127 x 76.2 mm, 100 kHz, hiccup OVP with auto recovery, 1 A minimum on CH1). | VERIFIED for the PPT-125 data; controller IC unconfirmed | https://www.power-supplies-australia.com.au/sites/default/files/specifications/MEAN%20WELL%20PPT-125%20DATA%20SHEET.pdf |
| HP Designjet 815mfp service-forum thread | A service technician states that the power supply in these scanners has a bad reputation and advises replacing it first when the unit needs unplugging and re-plugging to start; in that thread the supply voltages nevertheless measured correct. | REPORTED | https://www.copytechnet.com/forum/tech-support/hp/70307-hp-designjet-815mfp-wide-format-scanner-won-t-turn-on-help |
| Badcaps thread on used Mean Well enclosed supplies | Owner measured roughly doubled ESR on the small electrolytics (0.47, 10 and 47 uF) and recapped them; different model family, generic evidence only. | REPORTED | https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/general-electronics-technical-discussion/3153889-meanwell-switching-power-supplies-intermittent-every-capacitor-under-100uf |
| Local photo of the actual unit | Label "PPQ-1003D"; controller marked FAN4803 (CP2); primary bulk capacitor is a Rubycon part marked 85 °C, 100 uF; silk-screen shows SCR1, RTH1, ZD8, CN1 "AC/N". No values were read beyond these. | VERIFIED (local image) | `/home/claude/agents/fonte/t_7b8ee6e0.jpg` |

## 9. PPQ-100 (non-3.3 V sibling) quick reference

VERIFIED from #5 (2003) and #6 (late revision):
- PPQ-100D rails: 5 V 8 A, 24 V 2 A, 12 V 0.6 A, -12 V 0.6 A; minimum loads 2 A on CH1 and 0.3 A on CH2.
- Setup 800 ms at 230 VAC and 1200 ms at 115 VAC; rise 50 ms; hold-up 16 ms (2003) or 24 ms (late).
- Overload 105~135 %, auto recovery (late revision says hiccup); OVP on CH1 5.75~6.75 V, late revision says shut down and re-power to recover.
- Only CH1 adjustable (4.75~5.5 V). MTBF 162.5 k h. Single oscillator at 70 kHz. Late revision: 3-year warranty.

## Not found

- Any Mean Well-branded PPQ-1003 datasheet dated before 2012 (the unit is from about 2005). The CUI VPPQ-1003D sheet is the only older document.
- Mean Well's own EOL / last-buy notice for PPQ-1003 and its official successor recommendation. The 2017-09-30 date comes from one distributor.
- A drop-in replacement with +3.3 V, +5 V, +12 V and +24 V on one unit.
- Schematic, reverse-engineered schematic, BOM, service manual or teardown for PPQ-1003, PPQ-100, PPT-125, PPS-125 or PPD-100.
- Confirmation that sibling series use FAN4803 / ML4803.
- The designators SVR1 / SVR2 in any datasheet (only "+3.3V ADJ" and "+5V ADJ").
- Any capacitor-life or design-life statement for this model.
- UL file confirmation specific to PPQ-1003, TUV certificate or CB report numbers.
- Application notes on parallel use or cross regulation specific to this family; Mean Well FAQ category 10 was not opened.
- Exact mating housing part numbers by pole count (the datasheet says only "JST VHR").
- Sources that could not be opened: dtsheet.com copy (blocked), electronicsdatasheets.com download (redirect), sunpower-uk product page (404), Mean Well lifetime article (404), thomasnet news item (redirected to a generic page).

## Method

About 25 distinct web searches (English, German, Russian, Chinese, Portuguese, Spanish) plus direct reading of the PDFs and pages listed above. Direct downloads with curl were blocked by the session's network policy, so documents were read through the scraping tool; PDF #2 was rendered to images and read visually, PDF #1 by text extraction.
