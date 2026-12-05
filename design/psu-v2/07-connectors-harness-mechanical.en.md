# 07 - Harness, connectors, mechanics and thermal for the PPQ-1003D low-voltage replacement board

Versão em português (principal): [07-connectors-harness-mechanical.md](07-connectors-harness-mechanical.md)

Date: 2026-12-05. Scope: HP Designjet 815mfp scanner (Contex GB67M), Mean Well PPQ-1003D output side.
Labels: **FACT** = read in a cited document, datasheet or photo; **UNVERIFIED** = plausible, not confirmed, or read only partly; **INFERENCE** = my reasoning from facts. **No pinout in this file is measured.** Everything marked "pin" must be checked with the procedure in section 2 before the board is plugged in.

## Resumo (pt-BR)

- A sequência física dos 13 pinos de saída é **a mesma** no datasheet e no manual: de cima para baixo, 3,3 V ×3, GND ×5, 5 V ×3, +12 V, +24 V. O manual só conta os pinos a partir da outra ponta. O conflito de numeração desaparece, mas a pinagem continua **NÃO MEDIDA**.
- O manual (Fig. 11-6 e 11-10, fiação secundária) mostra um único chicote de 13 fios saindo de CN3+CN2. Ele passa pelo **J10 da LME** (6 vias: +5,3 / +12 / +24 V) e termina no **J18 da SUC**. O ramal de 4 fios para o **J2 da placa de interface** sai desse chicote perto do J18. **J4 da LME é a lâmpada (±200 V)**, não alimentação: não ligar nada nele.
- O ventilador não é alimentado pela fonte: ele vai no **J7 da LME**, que controla a velocidade por um NTC. Ele sopra para dentro do chassi, ao lado da LME. A PPQ fica do outro lado da LME e não tem duto.
- A placa da PPQ-1003D mede **177,8 × 107,95 mm**. Os 4 furos têm Ø3,96 mm e ficam a 6,35 mm das bordas (padrão 165,1 × 95,25 mm). O valor "127 × 76,2 mm" do pedido é da PPT-125 e **não serve**.
- Proposta: placa nova com o mesmo contorno, os mesmos furos e headers JST VH genuínos (B8P-VH + B5P-VH) na mesma posição, para receber os plugues originais sem cortar fios. A entrada do barramento usa outro sistema de conector (Mini-Fit Jr ou borne), para não dar para trocar.
- 3 pinos VH por trilho de 10 A dão cerca de 3,3 A por pino, dentro de 7–10 A. O retorno (5 pinos COM) é o ponto mais apertado.
- Falta medir: comprimento, bitola e cores do chicote, altura dos espaçadores e a pinagem de J18, J10 e J2. Pergunte também **como a ATX foi ligada** no teste: o adaptador usado revela a pinagem do J18.

---

## 0. Corrections to the brief (read first)

| Brief says | Evidence says | Label | Source |
|---|---|---|---|
| Board outline "127 x 76.2 mm class" | PPQ-1003 board is **177.8 x 107.95 mm**, 40 mm tall. 127 x 76.2 mm is the PPT-125, a different, smaller Mean Well board | FACT | Datasheet PPQ-1003N-SPEC 2012-06-28 p.3 mechanical drawing (local copy `/tmp/ppq/tme.pdf`, rendered `/tmp/ppq/p-3.png`; online https://www.tme.com/Document/9923497fe6210b96881b334ee8c3edb1/PPQ-1003-SPEC.PDF); `research/psu/01-ppq-1003d-datasheet-family.md` §3 and §8 |
| "Lamp/motor board (LME, J4) takes power" | LME **J4 = lamp output** in the mains/HV area (±200 V). LME low-voltage input is **J10** (pin 4 +5.3 V, pin 5 +12 V, pin 6 +24 V). LME J1/J2/J4 are at line voltage | FACT | Service manual FSG/MTM/001 §3.4 and §3.4.1, Fig. 3-2, Fig. 3-3 (`/home/claude/agents/placa/man.txt` lines 1637-1646, 1799-1879) |
| "A fan also takes power" from the PSU | The fan plugs into **LME J7** (pins 3-4 fan, 1-2 NTC sensor). Its speed is set by the LME fan controller from +12 V | FACT | Manual §3.4.9 "Fan Speed Control" and Fig. 3-3 (man.txt lines 1773-1775, 1825-1830) |
| Datasheet vs manual pinout conflict | Both documents list the **same physical order**. The manual just counts from the other end (see §1.2) | FACT (both drawings) / pinout still UNVERIFIED | Datasheet p.3; manual Fig. 3-1 (`/home/claude/agents/fonte/m33-033.png`) |
| Contex PSU part number "058" not found (report 04) | Spare-parts list: "Switch Mode Power Supply, Adjusted **0080A058R01**"; fuse 0177A030402; "Insulation for SMPS 6738A201R01" | FACT | Manual SOG/PLS/013 (man.txt lines 9480, 9573, 9581-9582) |

## 1. Harness reconstruction

### 1.1 Topology (from the manual's wiring diagrams)

Source: Contex FSG/MTM/001, Fig. 11-6 "COUGAR 36, Secondary Wiring" (PDF page 188) and Fig. 11-10 "CHROMA Tx 40, CRYSTAL Tx 40, Secondary Wiring" (PDF page 192) in `/mnt/user-data/uploads/6f9300da-cougar_36.pdf` (same text as man.txt). Primary wiring: Fig. 11-9 (PDF page 191). GB67M is a Cougar 36-platform HP OEM unit (`docs/en/hp815mfp-updates-2026-12-05.md` §1, DEDUCTION there). The 815mfp uses an IMDB, which the manual lists for Tx models (§3.9). The two figures agree on everything below.

```
 MAINS: Power entry -> RFI filter -> LME J1 ("POWER INLET ... TO SMPS") -> SMPS CN1 (AC/L, AC/N)
        + FG/earth lead from the SMPS corner by CN1 to chassis earth          [Fig. 11-9, Fig. 3-3]

 LOW VOLTAGE (one bundle, about 13 conductors, drawn as a thick multi-wire line):
   SMPS CN3 (8) + CN2 (5) ──► over the LME ──► LME J10 (6-pin tap, wires fan into pins 1..6)
                                              └──► continues along the chassis ──► SUC J18 (8-pin)
                                                                                 └─ branch near J18 ──► IMx J2 (4-pin)
   LME J7 ──► fan (via an inline connector) ; LME J7 also carries the NTC sensor (fan speed)
```

| Observation | Label | Source |
|---|---|---|
| The SMPS drawing shows all 13 output conductors leaving CN3 and CN2 as one bundle | FACT (drawing) | Fig. 11-6 / 11-10, SMPS block |
| The bundle passes LME J10. The drawing shows the wires splaying into the six J10 positions and the bundle continuing | FACT (drawing) | same, LME block "J10 1..6" |
| The bundle ends at SUC J18, drawn as 2x4 | FACT (drawing) | same, SUx block |
| A separate thin cable runs from the bundle's bend at J18 to IMx J2 | FACT (drawing). That it is a **branch of the same harness** is INFERENCE (it starts where the bundle turns down to J18) | same, IMx block |
| 13 PSU conductors feed 6 + 8 + 4 = 18 terminations, so some conductors must be spliced or double-crimped (or J10 is a pass-through) | INFERENCE | arithmetic on the above |
| The +24 V conductor ends at LME J10 pin 6. The manual names only the LME stepper driver as a +24 V load | INFERENCE | manual §3.3.7 (man.txt 1557-1567) |
| No wire colours are given for the secondary harness. The primary drawing labels only "WHITE" mains leads | FACT (absence) | Fig. 11-9, 11-10 |
| No local photo shows the harness or the plugs. All PSU photos show the headers unplugged | FACT | `/home/claude/agents/fonte/crops/a80_top.jpg`; `research/psu/15-...md` §A.0 |

### 1.2 PSU end: CN2 / CN3 (JST VH, 3.96 mm)

Physical order along the output edge, CN3 first. Datasheet p.3 draws CN3 above CN2 on the right edge. The local photo `crops/a80_top.jpg` shows an 8-pin and a 5-pin white header side by side, 8-pin on the left.

| Position (physical, from the CN3 end) | Datasheet pin (PPQ-1003N 2012) | Manual pin (Fig. 3-1, §3.3.2) | Function per both docs | Spec at PSU (manual) | Label |
|---|---|---|---|---|---|
| 1 | CN3-1 | CN3-8 | +3.3 V (V1) | 3.3 V ±0.1 | UNVERIFIED (docs agree) |
| 2 | CN3-2 | CN3-7 | +3.3 V | | UNVERIFIED |
| 3 | CN3-3 | CN3-6 | +3.3 V | | UNVERIFIED |
| 4-8 | CN3-4..8 | CN3-5..1 | COM / GND | reference for all readings | UNVERIFIED |
| 9 | CN2-1 | CN2-5 | +5 V (V2), Contex trims to 5.3 V | 5.3 V +0/-0.1 | UNVERIFIED |
| 10 | CN2-2 | CN2-4 | +5 V | | UNVERIFIED |
| 11 | CN2-3 | CN2-3 | +5 V | | UNVERIFIED |
| 12 | CN2-4 | CN2-2 | +12 V (V3) | 12 V +1/-0 (Fig. 3-1: ±0.5) | UNVERIFIED |
| 13 | CN2-5 | CN2-1 | +24 V (V4) | 24 V ±1 | UNVERIFIED |

- FACT: the trimmers sit at the matching ends. "+3.3V ADJ" is near CN3 and "+5V ADJ" near CN2 on the datasheet. On the manual drawing SVR2 (+3.3 V) is at the CN3 end and SVR1 (+5.3 V) at the CN2 end. Silkscreen `SVR1` was read on our board (`research/psu/15-...md` §A.4).
- INFERENCE: the two drawings describe the same physical pins. Only the pin-1 convention differs (Mean Well's silkscreen pin 1 versus Contex's count). **Our board's pin-1 marks are still unphotographed** (photo list item 10 in report 15).
- Mating parts, FACT (datasheet): housing JST VHR, terminal SVH-21T-P1.1. The pole-specific housings are VHR-8N and VHR-5N (FACT, JST VH catalogue https://www.jst-mfg.com/product/pdf/eng/eVH.pdf). Whether the scanner plugs are VHR-xN or VHR-xM: UNVERIFIED.

### 1.3 Load end: connectors that take PSU power

| Connector | Type | Pins / functions known | Label | Source |
|---|---|---|---|---|
| **SUC J18** | Molex Mini-Fit Jr-type, 2x4, 4.2 mm, white, vertical. Latch on the row away from the board edge in the photo | Carries the rails measured on the SUC: 12V_CAM (+12 V, "supply for camera board, elevation motor"), 5V_CAM (+5.3 V), "+3" (+3.3 V), GND. "+5V" (5.1 V) is **derived on the SUC** from 5.3 V. **Pin assignment unknown.** 24 V on J18: unknown, probably absent | Type FACT (photo); pinout UNVERIFIED | Photos `/home/claude/agents/fonte/j18a.jpg`, `t_4927f9db.jpg`; manual §3.7.1 (man.txt 2204-2211); `docs/en/hp815mfp-findings.md` §1 |
| **LME J10** | 6-pin header, single row (drawing) | pin 4 +5.3 V, pin 5 +12 V, pin 6 +24 V. Pins 1-3 are not labelled in the manual; GND is the likely use (INFERENCE) | Pins 4-6 FACT (manual); pins 1-3 UNVERIFIED; connector family UNVERIFIED | Manual §3.4.1 and Fig. 3-2/3-3 (man.txt 1644-1646, 1832-1838) |
| **IMDB J2** | 2x2 white header, pins silk-marked 1/3 on one side and 2/4 on the other; Mini-Fit Jr-like | IMD needs +5.3 V (R34 top), +3.3 V (+3.3V_D1) and GND_T1. Likely 2 rails + 2 GND (INFERENCE). Repo note: "3.3 V from the PSU via J2" | Header FACT (photo); designator J2 FACT (manual drawing, repo); pinout UNVERIFIED | Photos `t_202a77bd.jpg` (crop shows "3" and "1"), `t_71c42430.jpg` ("3,4" / "1,2"); manual §3.9.1 (man.txt 2482-2487); `docs/en/hp815mfp-findings.md` §1 |
| LME J7 | 4-pin | 1-2 NTC sensor, 3-4 fan | FACT | Fig. 3-3 |
| SUC J19 | 3-pin white header beside J18 | unknown, maybe not power | UNVERIFIED | `t_4927f9db.jpg`; `analysis/pt-BR-raw/componentes.md` |

Mains-side connectors (**do not probe live**): SMPS CN1; LME J1 (power inlet / to SMPS), J2, J4 (lamp, ±200 V). FACT, manual §3.3.1 and §3.4 caution text.

### 1.4 Wire colours and gauge

UNKNOWN. No document or photo gives them. The owner must record them (step A1 in §2). Insulation is often printed with AWG/UL style (e.g. "UL1007 18AWG"). Note it.

## 2. Verification procedure (owner, multimeter)

Safety, FACT (manual §3.3.1, §3.4, Fig. 11-x warning label): CN1, the LME left half, J1, J2, J4 and the LME TP3-TP5 (±200 V) carry mains or high voltage. "Disconnect power plug and allow for 2 minutes discharge time". Never open the PSU or LME area with the mains cord in.

### A. Power off, mains cord out, 2 min wait

1. Photograph both ends of every plug (PSU CN2/CN3, J18, LME J10, IMDB J2) from the wire side and the mating side. Put a paint mark on the plug side that faces the PSU's pin-1 silkscreen. Write down each wire's colour, and the AWG if printed. Measure the run length PSU→J10, J10→J18 and branch→J2 with a string.
2. Unplug all five plugs. Build a continuity matrix: each of the 13 PSU-plug cavities against every cavity of J18 (8), J10 (6) and J2 (4). Use the beep range. Insert a 1.0-1.1 mm round test pin into the front of the cavity, or back-probe the crimp. **Never force a probe into the socket contact** (it spreads the leaf spring: the J18 contact problem may already be this). Expected (INFERENCE): the 3 "+3.3" positions reach J18 and J2; the 3 "+5" positions reach J18, J10-4 and J2; "+12" reaches J18 and J10-5; "+24" reaches only J10-6; the 5 COM positions reach the remaining J18 / J10 / J2 pins.
3. Reconnect J18, J10 and J2 only (PSU still unplugged). From each PSU-plug cavity, measure to the SUC test loops (Fig. 3-8; red loops beside IC76 in `t_4927f9db.jpg`): GND2 should read ~0 Ω on the 5 COM positions. 12V_CAM, 5V_CAM and "+3" should each read ~0 Ω (<0.5 Ω) on their own wire positions, because the manual says these rails come "from SMPS" directly (§3.5.6, §3.7.1). On the IMDB: GND_T1, R34 top (+5.3), +3.3V_D1. On the LME: test point GND, J10-4/5/6.
4. Short check: resistance from each rail position to GND. Any reading under ~1 Ω means stop and find the short. Expected values are tens of Ω to kΩ: these are board loads; note them.
5. Pin-1 orientation of J18: continuity of its GND pins to pad GND5 next to J18 (`j18a.jpg`), as `docs/en/hp815mfp-bench-checklist.md` Block 1 already proposes.

### B. Powered (old PPQ, the known-good start condition)

6. Plug everything back as original. Back-probe with thin needle probes from the wire side of the PSU plugs (meter COM on a COM position). Read the 13 positions at idle and while a scan runs (lamp and stepper on). Compare with the §1.2 spec column.
7. Drop per path: measure the same rail at the PSU plug and at the load test point at the same time (two meters, or quickly one after the other at the same load state). Do this for 5V_CAM, "+3" and 12V_CAM on the SUC, J10-4/5/6 on the LME, and R34 / +3.3V_D1 on the IMDB. Also measure GND2 to the PSU COM position (return drop). Record mV. This gives the harness + contact resistance under real current.
8. Current per rail: a DC clamp meter around each wire group at the PSU plug, idle and scanning. This answers open question 8 (`docs/en/open-questions.md`) and sizes the new board.

### C. ATX test rig (evidence already in hand)

9. **Ask how the ATX was connected** when "the scanner starts first time" (`docs/en/hp815mfp-test-log.md` row 3). If an adapter fed J18 (and J10?), its wiring is a working J18 pinout map. Photograph it. Do not reuse it with the new board until it has been checked against step 2.

## 3. Mechanical

### 3.1 PPQ-1003D outline and holes (FACT unless noted)

| Item | Value | Source |
|---|---|---|
| Board | 177.8 x 107.95 mm (7.0 x 4.25 in) | Datasheet 2012-06-28 p.3 |
| Height | 40 mm components; leads 3 mm max below the board | same |
| Mounting holes | 4 x Ø3.96 mm, centres 6.35 mm in from each edge, pattern **165.1 x 95.25 mm** | same |
| Outputs | CN3 and CN2 in one line along a short edge, CN3 nearer the "+3.3V ADJ" corner; CN1 (AC) and FG tab at the opposite corner | same; manual Fig. 3-1 |
| Older CUI/V-Infinity sheet | 178 x 108 x 38 mm | `research/psu/01-...md` §2 |
| Clearances | Mean Well open-frame manual: ≥5 mm insulation below the board, ~10 mm around it | https://www.meanwell.com/Upload/PDF/PCB_EN.pdf (via report 01 §5) |
| Scanner mounting | "SMPS mounting console" held by two screws; a separate insulation sheet "Insulation for SMPS 6738A201R01" | Manual §9.5 (man.txt 6425-6427); parts list (man.txt 9573) |
| Standoff height | **not given** by Mean Well or Contex | - |
| Earthing via holes | One corner hole on our board has a large plated ring (top-left in `crops/a80_top.jpg`, near the output corner). The PPQ-100 sheet says mounting hole M1 is the safety ground; for the PPQ-1003 this is drawing-only | Photo FACT; function UNVERIFIED (report 01 §3) |

### 3.2 Proposal

- INFERENCE / design choice: keep the new low-voltage board at **177.8 x 107.95 mm with the same four Ø3.96 mm holes (165.1 x 95.25 mm)**. It then drops onto the existing console and insulation sheet without drilling. The new B8P-VH + B5P-VH sit at the **same edge, order and spacing** as the PPQ's CN3/CN2. The original plugs, which are probably bundled tight, then reach without strain.
- Before copying hole plating: on the old board, measure continuity from each mounting hole to COM and to the FG tab. If a hole bonds COM or FG to the chassis, the new board must do the same (or deliberately not). Otherwise the scanner's ground reference changes. Isolate the holes from all rails by default, with a 0 Ω option to COM.
- Where the AC-DC unit can go (INFERENCE, needs measurement):
  1. Same console, stacked: an enclosed/U-bracket AC-DC module fixed beside or above the new board, if the clearance under the top cover allows.
  2. On the chassis floor next to the SMPS console, mains taken from the existing LME J1 → CN1 lead. That lead ends in a JST VH 3-pin (CN1 = B3P-VH, pin 2 empty; FACT, datasheet). An AC-DC with a VH input, or a short adapter, avoids cutting the mains harness.
  3. External brick: avoid, because it needs a new chassis entry.
  The AC-DC unit must be earthed. The manual's FG lead and the RFI filter remain upstream.
- **Measure in the chassis:** standoff height and thread (M3?); console outline and its two fixing screws; free height from the console to the top cover; distance to the LME edge; reach of the original CN2/CN3 plugs (can they move ±10 mm?); centre distance between CN3 pin 8 and CN2 pin 1 on the old board (JST VH plug housings are 31.62 mm (8 p) and 19.74 mm (5 p) long, so butted plugs need ≥7.86 mm pin-to-pin across the gap; computed from the JST catalogue); position of the FG lead; airflow path from the fan (§5); the space a 1-camera stepper-motor removal needs (manual §9.5 says the SMPS must be moved for it).

## 4. Connector selection for the new board

### 4.1 Output headers (mate with the existing plugs)

| Ref | Genuine part | Notes | Label / source |
|---|---|---|---|
| CN3-new | **JST B8P-VH** (labelled "(LF)(SN)"), top entry, 3.96 mm | Same as the PPQ's CN3 per datasheet | FACT: datasheet; JST VH catalogue https://www.jst-mfg.com/product/pdf/eng/eVH.pdf |
| CN2-new | **JST B5P-VH** "(LF)(SN)" | Same as CN2 | same |
| Alternative | B8P-VH-B / B5P-VH-B (PBT glass-filled body); side-entry B8PS-VH / B5PS-VH only if the plug direction changes | Keep top entry to match the original geometry | FACT: JST catalogue |
| Do NOT use | Shrouded B5P-VH-FB-B / B8P-VH-FB-B, unless the existing plug fits the shroud | The catalogue rates the shrouded type at 7 A with AWG 18 | FACT: JST catalogue |
| Spare plugs (for a test harness) | VHR-8N, VHR-5N + SVH-21T-P1.1 (AWG 22-18) or SVH-41T-P1.1 (AWG 20-16) | Crimp tool YC-160R class or the JST applicator; hand-crimp quality matters at these currents | FACT (part numbers) |

**Current rating, FACT (JST catalogue):** 10 A AC/DC per contact with AWG 16 on the standard header; 7 A with AWG 18 on the shrouded header. Temperature range −40 to +105 °C, including self-heating. JST note: "Do not branch in parallel current which exceeds the rated current… provide extra margin for each circuit." The PPQ datasheet only says "or equivalent".

**Pins per rail (INFERENCE from the ratings above):**

| Rail | Max current (PPQ rating) | Pins available | Per pin at full rating | With 30 % imbalance | Verdict vs 7 A (AWG 18) |
|---|---|---|---|---|---|
| +3.3 V | 10 A | 3 | 3.3 A | 4.3 A | OK |
| +5 V | 10 A | 3 | 3.3 A | 4.3 A | OK |
| +12 V | 2 A (3 A peak) | 1 | 2-3 A | - | OK |
| +24 V | 0.3 A (1 A peak) | 1 | ≤1 A | - | OK |
| COM | sum, up to 22.3 A | 5 | 4.5 A | 5.8 A | OK but the tightest. The harness layout decides how the return shares out |

So the existing 3+3+5+1+1 allocation is adequate. The new board must keep it, because it cannot change the harness. Real currents are probably well below the 10 A ratings (open question 8; measure in §2 step 8).

**LCSC / PCBWay availability (observed 2026-12-05 via the JLCPCB/LCSC parts library):** searching "B5P-VH(LF)(SN)" and "B8P-VH(LF)(SN)" returned **only compatible VH clones, no genuine JST**: CJT A3963WV-5P (C239412, 10 A, −40/+105 °C, 6666 in stock) and A3963WV-8P (C239415, 10 A, 1875 in stock); HCTL HC-VH-5A5/8A8 (7 A); HDGC3963WV-5P/8P (7.5 A); FG VH-5A5 (6 A, −25/+85 °C). Clone housings: CJT A3963H-8P, HCTL HC-VH-8Y (FACT, https://jlcpcb.com/parts/componentSearch?searchTxt=B8P-VH%28LF%29%28SN%29 and the C-number pages). Recommendation (INFERENCE): fit **genuine JST** (Digi-Key/Mouser, both ship to Brazil, import duty applies; UNVERIFIED for current stock) because the existing plugs are JST-family and the J18 contact history shows how sensitive this system is to contact quality. If assembly at JLCPCB/PCBWay is used, leave CN2/CN3 unpopulated and hand-solder the genuine parts. In Brazil, local electronics shops commonly sell generic "VH 3.96" headers. Their origin and rating are unknown, so do not use them here (UNVERIFIED).

### 4.2 Bus input from the AC-DC unit (keyed, cannot be confused with the outputs)

Design rule (INFERENCE): use a **different connector family and pitch** from VH, so no harness plug fits the wrong header.

| Option | Part | Rating | Comment |
|---|---|---|---|
| A (preferred) | Molex **Mini-Fit Jr 5566 vertical header**, 2x2 for one bus (+ and − on two contacts each), or 2x3 if two buses. Mating housing 5557-04R (39-01-2040) + 5556 terminals 39-00-0039 (24-18 AWG) | **9.0 A max per contact** (FACT: Molex 39-00-0039 page https://www.molex.com/en-us/products/part-detail/39000039). Polarised, latched; the D/square cavity shapes key it | At 24 V, 114 W is about 5-6 A, so one pair is enough and two pairs give margin. LCSC stocks Molex 39281083 (2x4, C293503, 10,907 pcs, listed 9 A) (FACT, JLCPCB search "5566-08A"). Check the exact 4-circuit MPN and the peg/no-peg option on molex.com before ordering (UNVERIFIED) |
| B | Pluggable terminal block, 5.08 mm, 2-pole with a screw-locked plug (e.g. Phoenix MSTB 2,5/2-GF-5,08 family) | ~12 A class (UNVERIFIED for the exact MPN) | Tool-free field replacement; key it with coding profiles |
| C | Fixed screw terminal | - | Avoid: no strain relief, easy to reverse polarity |

Add reverse-polarity protection on the bus anyway (INFERENCE): ideal-diode or P-FET plus a fuse.

## 5. Current per pin, wire gauge and voltage drop

FACT values: copper resistance AWG 16 ≈ 13.2 mΩ/m, AWG 18 ≈ 20.9 mΩ/m, AWG 20 ≈ 33.3 mΩ/m (standard AWG tables). Contact resistance: no reliable figure was read for VH (the JST PDF text was garbled at that line) or Mini-Fit Jr. The 5-10 mΩ per mated pair below is an assumption (UNVERIFIED).

**Worked estimate (INFERENCE, 1 m run assumed, AWG 18 assumed, both UNVERIFIED):** 5.3 V rail, 5 A to J18 through 2 conductors, return through 3 GND conductors carrying about 10 A in total:
- Supply wire: 5 A × 20.9 mΩ / 2 = 52 mV. Return: 10 A × 20.9 mΩ / 3 = 70 mV.
- Contacts: 2 interfaces (PSU plug + J18) per path. Supply 5 A × (2 × 7.5 mΩ / 2) ≈ 38 mV; return 10 A × (2 × 7.5 mΩ / 3) ≈ 50 mV.
- Total ≈ 0.2 V. That uses the whole manual window: 5.3 V max at the PSU, ≥5.1 V at the camera board (manual §3.3.3). It also matches the "re-seat J18 to start" symptom if one contact degrades.
- Data point: with the PPQ, 5V_CAM read 5.27 V on a good start (`docs/en/hp815mfp-findings.md` §2). The PSU-side voltage at that moment was not recorded, so the real drop is unknown. §2 step 7 measures it.

**Gauge check (INFERENCE):** AWG 18 is at the top of SVH-21T-P1.1 and the only gauge at which JST rates 7 A (shrouded); AWG 16 gives 10 A but needs SVH-41T-P1.1. With 3.3 A per conductor, AWG 18 is thermally fine. The issue is millivolts, not heat. A replacement harness, if ever made, should use AWG 16 / SVH-41T on the PSU side and the heaviest gauge Mini-Fit accepts (18 AWG with 39-00-0039) on J18.

**How remote sense could help (INFERENCE):**
1. No spare conductor exists in the harness, so true remote sense needs a **separate 2-wire sense lead**: a 2-pin header on the new board, clipped or soldered to the SUC test loops 5V_CAM / GND2 (and "+3" / GND2). Protect it with 10-100 Ω resistors from local output to each sense input, so an open sense lead falls back to local regulation. Clamp the compensation to about +150 mV, and keep OVP on the **local** voltage.
2. Without new wires: **load-line (I·R) compensation**. Measure the rail current with a shunt and raise the set-point by I × R_harness, where R_harness comes from §2 step 7. Simpler and harness-free, but it must be calibrated, and it over-compensates if a contact improves.
3. Either way, the set-point on the board should sit at the **5.30 V upper limit at no load** and rise with load, instead of the PPQ's fixed trim.

## 6. Thermal

| Item | Finding | Label / source |
|---|---|---|
| PPQ cooling requirement | Full load needs about 17-18 CFM forced air at 10 cm (100 % to 50 °C). Natural convection: 70 % load to 40 °C, 50 % at 60 °C | FACT, datasheet p.3 derating curve and "FAN 18CFM min." symbol |
| Scanner fan | One cooling fan, on LME J7, NTC-controlled from the operator-panel end. The drawing places it next to the LME and notes "**Airflow into scanner**". Spares list: 92 x 92 mm fan 0080C032R01 (some models) / 0080C021R01, with dust filter | FACT, manual §3.4.9; Fig. 11-6/11-10; parts list (man.txt 9564-9567) |
| Does it cool the PSU? | The SMPS sits **beyond the LME**, away from the fan, with no duct drawn. It gets whatever chassis airflow passes; the 18 CFM at 10 cm of the datasheet is not ensured | INFERENCE from Fig. 11-10 |
| New board losses | A 3.3/5.3/12/24 V buck set at 90-93 % efficiency dissipates about 8-12 W at the PPQ's 114 W rating, against about 44 W for the PPQ at 72 % (datasheet efficiency). Real load is lower | INFERENCE (arithmetic) |
| Copper for 10 A | IPC-2221 external-layer estimate: 10 A at 20 °C rise needs ~4.7 mm trace in 1 oz or ~2.4 mm in 2 oz (7.2 / 3.6 mm for 10 °C rise). The 22 A COM return needs ~14 mm in 1 oz or ~7 mm in 2 oz | INFERENCE (IPC-2221 formula I = 0.048·ΔT^0.44·A^0.725, computed here) |
| Layout | Use pours on both outer layers, 2 oz copper, a solid COM plane, and 4-6 vias per VH pin pad. Put the bucks near the CN2/CN3 edge, so the high-current path is short; inductors and FETs away from the electrolytics | INFERENCE |
| Header temperature | VH is rated to +105 °C including self-heating. The plug housing nylon and the old crimp are the weak points; keep the header pads cool with copper area | FACT (rating, JST catalogue) / INFERENCE |
| Measure | PPQ heatsink and new-board hot-spot temperature after 1 h of scanning with the covers on (thermocouple, tape-fixed). Tissue or anemometer test at the SMPS position with the fan running | to do |

## 7. Open items before PCB layout

1. §2 matrix results: the real pinout of J18, J10 (pins 1-3) and IMDB J2; colours and gauge; where splices are.
2. Real current per rail, idle and scanning (§2 step 8).
3. Harness and contact drop per rail (§2 step 7) → choose remote sense versus I·R compensation.
4. How the ATX was wired to the scanner (§2 step 9).
5. Old board: pin-1 silkscreen of CN2/CN3, CN3-to-CN2 spacing, mounting-hole bonding, standoff height (report 15 photo list item 10, plus §3.2).
6. Space for the AC-DC module and the routing of the mains lead from LME J1.

## Sources

- Contex FSG/MTM/001 service manual: text `/home/claude/agents/placa/man.txt`; PDF `/mnt/user-data/uploads/6f9300da-cougar_36.pdf`. Used: §3.3 (SMPS), §3.4 (LME), §3.5-3.9, §3.7.1, §9.5, Fig. 3-1/3-2/3-3, Fig. 11-6 (p.188), Fig. 11-9 (p.191), Fig. 11-10 (p.192), parts list SOG/PLS/013.
- Mean Well PPQ-1003N-SPEC 2012-06-28: https://www.tme.com/Document/9923497fe6210b96881b334ee8c3edb1/PPQ-1003-SPEC.PDF (local `/tmp/ppq/tme.pdf`, page 3 render `/tmp/ppq/p-3.png`).
- Repo: `research/psu/01-ppq-1003d-datasheet-family.md`, `04-contex-scanner-psu-reports.md`, `15-photo-inventory-and-part-datasheets.md`; `docs/en/hp815mfp-findings.md`, `hp815mfp-updates-2026-12-05.md`, `hp815mfp-test-log.md`, `hp815mfp-bench-checklist.md`, `open-questions.md`; `analysis/pt-BR-raw/componentes.md`.
- Photos: `/home/claude/agents/fonte/j18a.jpg`, `t_4927f9db.jpg` (J18, J19, IC76), `t_202a77bd.jpg`, `t_71c42430.jpg` (IMDB 2x2 header), `crops/a80_top.jpg` (PPQ headers, holes), `m33-033.png` (manual Fig. 3-1).
- JST VH catalogue: https://www.jst-mfg.com/product/pdf/eng/eVH.pdf
- Molex 39-00-0039 product page: https://www.molex.com/en-us/products/part-detail/39000039
- JLCPCB/LCSC parts search (2026-12-05): https://jlcpcb.com/parts/componentSearch?searchTxt=B5P-VH%28LF%29%28SN%29 ; …B8P-VH%28LF%29%28SN%29 ; …5566-08A ; …VHR-8N
