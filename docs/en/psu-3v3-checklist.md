# PPQ-1003D supply — checklist of the 3.3 V circuit (mag-amp)

*Translated from [docs/pt-BR/fonte-3v3-checklist.md](../pt-BR/fonte-3v3-checklist.md). Historical: the PPQ-1003D was retired on 15 Dec 2026 and replaced by an ATX supply.*

14 Dec 2026. There is no official schematic: the functions below are **DEDUCTIONS** from position on the board (photo 17-IMG_5915) and from the report on the sister board PPQ-1003-R4 (research/psu/14, row "Placa irmã"). "Expected" values are FACT only where stated.

Safety: supply unplugged, C5 below 1 V before touching.
Method: measure in circuit first. If the measured value is **higher** than marked, the part is certainly bad. If lower, lift one leg and measure again.
Reference: the same points on Vagner's supply. Both fail the same way, so the comparison only catches differences between them, not a defect both share.

| Part | Probable function | Expected value | How to check |
|---|---|---|---|
| Green toroid (4 legs) | Mag-amp reactor or 3.3 V output inductor | Windings of tenths of an ohm | Continuity of each winding; no continuity between different windings |
| SHR2 | TL431, 3.3 V error amplifier | Replaced on 14 Dec (FACT) | — |
| Q4 | PNP 2SA1020, reset current source (FACT: replaced on 11 Dec) | — | Diode test: B-E and B-C ~0.6 V; C-E open |
| D21, D22 | Series reset diode and protection diode | Forward 0.5–0.7 V; reverse open | Diode test with one leg lifted. Read the marking (1N4148? zener?) |
| R76 | Q4 resistor (emitter or base) | ~5.1 Ω from the colour code (confirm) | Ohmmeter |
| R77, R78 | Bias between TL431 and Q4 | Read the colours; R78 is faded | Ohmmeter with one leg lifted |
| R81, R82, R83 + SVR2 | Divider that sets 3.3 V at the TL431 reference pin (2.5 V) | For 3.3 V: upper resistance ≈ 0.32 × lower | Measure each one; SVR2: measure the ends and see whether the wiper varies without jumps |
| C52 | TL431 compensation | Read the marking | Capacitance/ESR meter off the board |
| R85, D24 | OVP or pre-load path: function to be confirmed | Read colours and marking | Ohmmeter and diode test |
| Upright power resistor next to CN3 | **3.3 V pre-load** (on the sister board: 27 Ω across 3.3 V) | Read the colours | **Priority.** If open or high, the mag-amp has no minimum load and 3.3 V rises too high with no load (we measured a 3.84 V peak without load) |
| R84 | Not visible in photo 17; faded colours | — | Locate and measure |
| C44, C49, C51 | 3.3 V/5 V output, 1200 µF | New (FACT) | — |

## New test proposed (14 Dec): dummy load on 3.3 V
Basis: ST AN1007 (a lightly loaded mag-amp rises and overshoots at start-up) + our measurements (3.84 V peak unloaded; the ATX's 3.3 V fixes it).
Connect a **10 Ω / 5 W** resistor (wirewound, ceramic) between 3.3 V and COM, at the supply output (CN3: use the silkscreen "3.3V" and "G" next to the connector; see correction below). Current ≈ 0.33 A, dissipation ≈ 1.1 W (it gets hot, do not touch). With the scanner connected normally, test cold starts several times.
- If it starts first time: the cause is insufficient minimum load on 3.3 V (the board's pre-load resistor open/changed, or a design trait with this load). Solution: measure/replace the board's pre-load or keep the external resistor.
- If nothing changes: minimum load is ruled out; continue with the measurements in the table.
Not tested before (checked in the log).

## Quick check of the pre-loads, without disassembly (14 Dec)
FACT (REPORT by Cat6, research/psu/11, table D1): the PPQ-1003-R4 board has fixed load resistors of **27 Ω on 3.3 V, 51 Ω on 5 V and 270 Ω on 12 V** (2–3 W each).
With the supply unplugged, C5 discharged and J18 disconnected, measure with the ohmmeter at the output pins (red probe on the positive, wait for the reading to settle while the capacitors charge):
- 3.3 V × G (CN3): expected **a little below 27 Ω**.
- 5V × G (CN2): a little below 51 Ω.
- V3 (12 V) × G (CN2): a little below 270 Ω.
If 3.3 V reads far above 27 Ω (hundreds of Ω or kΩ), the pre-load is open: that is the fault. Do the same on Vagner's supply to compare.

## CORRECTION of pin numbering (14 Dec, 21:45)
FACT (Contex manual FSG/MTM/001, §3.3.2 and Fig. 3-1): CN3 pins **6–8 = 3.3 V** and **1–5 = GND**; CN2 pins **3–5 = 5 V**, **pin 2 = 12 V (V3)**, **pin 1 = 24 V (V4)**. It is the reverse of the numbering used before (datasheet/repo: CN3 1–3 = 3.3 V; CN2 1–3 = 5 V, 4 = 12 V, 5 = 24 V). To avoid mistakes, **go by the board silkscreen next to the connectors** ("3.3V", "G", "5V", "V3", "V4"), never by pin number.

## Reference with the same topology: 300 W ATX supply (smpspowersupply.com), block "MAGAMP REGULATOR FOR 3.3V" (14 Dec)
File sent by the owner; NOT published in the repository (third-party material). Values read by me from the image (FACT for that supply, DEDUCTION for the parallel with the PPQ):

| Function | ATX (value read) | PPQ-1003-R4 (probable counterpart) |
|---|---|---|
| Reset PNP transistor | Q7 2SA1273 | Q4 2SA1020 (already replaced) |
| Emitter resistor | R33 1 Ω | R76 (~5.1 Ω from colours) |
| PNP base-emitter | R34 1 kΩ | R77 or R78 |
| Base ← error amplifier | RC 33 Ω | R77 or R78 |
| Reset diodes (fast) | D18, D28, D27 = PR1003 (1 A, fast recovery) | D21, D22 — check marking: must be fast (FR10x/PR100x/UF400x), not 1N400x |
| Reference + divider | FB2/VREF2, R29 18 k 2 %, R35 96 k 2 %, R32 10 Ω | SHR2 (TL431) + R81/R82/R83 + SVR2 |
| Compensation | C28 1 µF | C52 |
| Rectifier snubber | R18/R19 10 Ω + C11/C12 2.2 nF, on each half | look for a ~10 Ω resistor + ~2.2 nF capacitor next to the 3.3 V rectifier; check |
| Rectifier | Q11 SBL3040PT | SBL3040PT (replaced by MBR3045PT) |
| **Minimum load on 3.3 V** | **R20 6.2 Ω 2 W (~0.53 A)** | **27 Ω (~0.12 A), according to Cat6** |

DEDUCTION: the ATX puts a minimum load ~4× larger on 3.3 V than the PPQ. Reinforces the test of the external 10 Ω / 5 W resistor between "3.3V" and "G".

## CLOSEST reference: 250 W ATX with PFC + forward (Vladimir Davydov / smpspowersupply), block "MAGAMP REGULATOR for 3.3V OUTPUT" (14 Dec, 22:00)
File sent by the owner; NOT published (third-party material). Same topology as the PPQ: PFC + single-switch forward + single mag-amp with discrete TL431. Values read from the image:

| Function | ATX-PFC ref. (read) | PPQ-1003-R4 (probable counterpart — DEDUCTION) |
|---|---|---|
| Mag-amp reactor | L301 (5 turns) | green toroid |
| Reset PNP | Q301 A673AC | Q4 2SA1020 |
| Emitter resistor | R303 10 Ω | R76 (~5.1 Ω) |
| Base-emitter | R304 390 Ω | R77 or R78 |
| TL431 compensation | R305 12 kΩ + C304 1 µF (105) | R7x + **C52** |
| Reference | IC301 TL431 | SHR2 |
| Divider | R308 560 Ω (upper), R309 2 kΩ + VR301 500 Ω + R310 2.2 kΩ (lower), C305 100 nF, R307/R311 10 Ω | R81/R82/R83 + SVR2 |
| Reset circuit diodes | D301–D304 = 1N4148 (fast); auxiliary Q302 2SB647 with R315 390 Ω | D21, D22 (check whether they are fast) |
| Rectifier snubber | R301 10 Ω + C301/C307 3.3 nF | look for it on the board |
| **3.3 V minimum load** | **R302 27 Ω** + C306 1 µF | **27 Ω** (same value!) |
| Output | C302/C303 3300 µF 10 V, L303 | 1200 µF ×3 |

DEDUCTIONS:
- A 27 Ω minimum load is the normal design value for this type of circuit; the external 10 Ω resistor remains useful as a test, but expectations are low. The main thing is to confirm that the board's 27 Ω is not open.
- **C52 is a strong suspect**: in the reference, the TL431 compensation capacitor is 1 µF. If on the PPQ it is a small electrolytic (1 µF/50 V) and not among those replaced, a dried C52 makes the loop slow at start-up → overshoot/delay on 3.3 V. Check whether it was replaced; if not, replace it.
- D21/D22 should be fast (1N4148 type), as in the reference.

## More references (14 Dec, 22:10)
- onsemi, "Inside the Power Supply" (C. Mullett), slides 63–64: typical reset circuit with TLV431 and values R1 24 Ω, R2 620 Ω, R3 1.3 kΩ, R4 2.05 kΩ, R5 1.25 kΩ (units of R1/R2 inferred); CR8 carries the reset current to the reactor; **CR9 prevents the reset transistor from saturating when CR8 is not conducting**; a resistor is fitted "to make the circuit less dependent on the transistor's characteristics". https://www.onsemi.com/site/pdf/inside_the_power_supply.pdf
  DEDUCTION: on the PPQ, D21 and D22 probably play the roles of CR8 and CR9. If CR9 (anti-saturation) fails open, the PNP saturates and reset goes wrong; a leaky diode changes the reset.
- smpspowersupply.com/atx-power-supply.html: 450 W ATX, 2-switch forward + PFC, 3.3 V by mag-amp L8 + Q15 + D14 + shunt M9. Schematic at https://www.smpspowersupply.com/powersupply_schematic.gif (blocked for us; the owner can download it).
- 450 W ATX (powersupply_schematic.gif, sent by the owner, not published): designators only, **no values**. 3.3 V structure: reactor L8; diodes D14 (reactor → reset circuit) and D22 (to ground), the same pair as the PPQ (D21/D22); PNP Q15 with D40/D41 on the base (protection/anti-saturation) and R143/R115/R116/R117; shunt M9 (TL431) "3.3V error amp" with C50/C51 compensation; **the PNP is powered from +12 V (+12V1)**, not from the 3.3 V itself.
  New check (DEDUCTION): find out, by continuity with the supply off, where Q4's emitter supply comes from (via R76): from 3.3 V, 5 V or 12 V. If it comes from a rail that rises late, the 3.3 V control only "wakes up" afterwards.
- 14 Dec, 22:15: more reference sources — (1) TI UC3838/UC3838A, a dedicated mag-amp controller: 100 mA reset current source, 2.5 V reference; the datasheet has a typical application (12 V/4 A, 50 kHz) with a reset network (values visible in the excerpt: 5 kΩ, 1 kΩ, 20 Ω). https://www.mouser.com/catalog/specsheets/uc3838a.pdf  (2) Traced schematic + parts list of the Delta DPS-200PB-185A (ATX supply with mag-amp) on the Badcaps forum, thread 82952 — attachments require a Badcaps login.

## Agent 4 (14 Dec, 22:15): start-up mechanisms — NEW tests suggested (checked: not in the log)
- **Order reversal:** the PPQ powers everything and the ATX's 3.3 V is switched on a few seconds LATER. If it fails → the problem is sequence (3.3 V late relative to 5 V), not the quality of 3.3 V. If it starts → it is the shape/value of the PPQ's 3.3 V.
- **Backfeed:** with the PPQ, disconnect only the board's 3.3 V and measure the 3.3 V rail on the board side with 5 V on. Above ~0.5 V = the board is being powered "from behind" by 5 V (chip protection diodes), which upsets the internal reset.
- **Summer for the DSO152 (1 channel):** 3.3 V → 10 kΩ and 5 V → 20 kΩ to the same node, 10 kΩ from the node to GND; a single-shot trigger shows two steps = order and delay between 5 V and 3.3 V.
- Sources cited: ADI "supervisors in multivoltage systems"; Magnetics Inc SR-6 (start-up runaway in mag-amps); US5521808 (mag-amp saturates in the first cycles → overshoot); ST AN1007; Xilinx XAPP450 (FPGA needs a monotonic ramp and inrush current); TI SLAA689 (ESD backfeed); AM29LV160 flash operates at 2.7–3.6 V, absolute maximum 4.0 V.

## Agent 3 (14 Dec, 22:35): 4 more schematics WITH values (elmedtech.com, links only; nothing published)
- Colors-IT 600T (PFC + 2-switch forward, the most similar): PNP 2SB772, emitter 4.7 Ω; base 100 Ω to TL431, 330 Ω cathode→3.3 V; compensation 100 nF + 1 kΩ (K–REF) and 100 nF + 1 kΩ (REF–sense); divider 910 Ω/2.7 kΩ; reset diodes FR104; snubber 4.7 Ω + 1 nF; fixed load 200 Ω; output 4700 + 3300 µF/10 V. https://elmedtech.com/schematics/power/comp/atx/Nuitek-colors_it-600t.pdf
- Sirtec HPC-360-302DF (SG6105): PNP 2SB772, emitter 1 Ω; base 1 kΩ B–E, 100 Ω to FB2, 1 µF base→GND; compensation 0.47 µF; diodes FR103; snubber 10 Ω + 2.2 nF; load 7.5 Ω 3 W (uncertain reading). https://elmedtech.com/schematics/power/comp/atx/Sirtec_hpc-360-302df.pdf
- Microlab 400 W (TL431): PNP 2SA928A without emitter resistor; base 10 Ω to cathode, 100 Ω cathode→3.3 V; compensation 4.7 µF K–REF; diodes 1N4148 + 39 Ω; fixed load 10 Ω. https://elmedtech.com/schematics/power/comp/atx/microlab_400w.pdf
- Colors-IT 400U: PNP 2SA733, emitter 4.7 Ω; 1 kΩ B–E; 39 Ω to FB2; compensation 2.7 kΩ + 100 nF; diode FR104 + 27 Ω; snubber 4.7 Ω + 10 nF. https://elmedtech.com/schematics/power/comp/atx/Nuitek-colors_it-400u.pdf

**Typical ranges (FACT, from 6 schematics):** emitter resistor 0–10 Ω (R76 ~5.1 Ω ok); TL431 compensation 0.1–4.7 µF (most common 0.47–1 µF); reset diodes ALWAYS fast (FR10x, PR100x, 1N4148, UF), sometimes with 27–39 Ω in series; snubber 4.7–10 Ω with 1–10 nF; fixed load on 3.3 V 10–200 Ω (the PPQ's 27 Ω within range); output 1000–4700 µF low-ESR.
Other schematics only as images in the index https://elmedtech.com/schematics/power/comp.html (Delta DPS-200PB-59 forward; AcBel API4PC01 400 W and atx-300p4-pfc with PFC; FSP145-60SP) — open in a browser if needed.

## Photos of 14 Dec, 22:30 (hardware/photos/2026-12-14_fonte-regiao-3v3) — reading
- FACT (photo): the **C52** position (capacitor symbol between R82 and R81, next to CN3) is **empty**, in the 14 Dec photos and also in the 8 Dec one. DEDUCTION: probably not fitted at the factory (optional footprint). The real compensation capacitor must be the **green component** next to it (designator hidden, starts with "C5…").
- FACT (photo): large upright resistor between CN3 ("3.3V") and the toroid — candidate for the **27 Ω fixed load**. Colours look red-violet-black, but the photo does not allow confirmation.
- FACT (photo): there is still a **large block of old glue** under the green toroid, touching the Q4/D21 area. DEDUCTION: the reset node is high-impedance; aged glue that conducts slightly creates leakage right there (a classic culprit in FAN4803-family supplies). Remove it.
- D22 has a wine/brown glass body (type not legible); D21's body is hidden under Q4. Read the marking of both, of the green component and of the white rectangular part next to SVR2.

## Photos of 14 Dec, 22:40 (IMG_6226–6233, same folder) — reading
- FACT (photo): the **green component** next to SVR2/R81/R83 is a **flat, dipped green, 2-terminal** part, like **C56** on the 5 V/12 V side (IMG_6232, near D23/R80). DEDUCTION: it is a **film (polyester) capacitor**; the designator is hidden under it (C5x). A film capacitor hardly dries out, so it is a **lesser** suspect than an electrolytic; still, read the printed value (e.g. 104 = 0.1 µF, 474 = 0.47 µF) and measure it off the board. C52 remains empty.
- FACT (photo): the "green" toroid's core is **two-coloured, green on top and blue underneath**. DEDUCTION (to confirm): it is the colour code of Micrometals iron powder mix -52, a typical **output inductor** material, not a mag-amp reactor (usually a small square-loop ferrite/amorphous core). With 4 legs (2 windings), it should be a coupled inductor/output filter. **Corrects the earlier description** that this toroid is the mag-amp reactor. The real reactor still needs to be located (probably a small core next to the 3.3 V rectifier, possibly under the glue).
- FACT (photo): in the photos with a wooden background (IMG_6227–6231) there are **2200 µF 16 V** capacitors next to the green toroid and no glue under the toroid; in those with a grey background (IMG_6220–6226, 6233) there is the glue block. REPORT (owner, 22:45): the wooden-background ones are **old photos** of the same supply, before the change to 1200 µF and the cleaning; the grey-background ones are current.
- FACT (IMG_6233): dark glue covered Q4/D21/D22 before that day's cleaning.
- REPORT (owner, 22:49): under the glue/green toroid there are **2 metal rings**. DEDUCTION (to confirm with a photo): candidates for the **3.3 V mag-amp reactor** (tape/amorphous core, sometimes in a metal case) and/or **suppressor beads ("spike killers")** on the rectifier leads. Photograph before touching; do not remove without noting the orientation.
- REPORT (owner, 22:50): the "2 rings" are **2 small pieces of copper** (probably the U-shaped wire jumpers seen near C49 in IMG_6222), not cores. The mag-amp reactor is still not located: look for a small core next to the 3.3 V rectifier (MBR3045PT), including near the heatsink.
