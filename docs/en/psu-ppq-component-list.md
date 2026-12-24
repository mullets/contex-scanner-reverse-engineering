# PPQ-1003D power supply (board PPQ-1003-R4, 2001-11-02, batch 0309): component list

*Translated from [docs/pt-BR/fonte-ppq-lista-componentes.md](../pt-BR/fonte-ppq-lista-componentes.md).*

> **Update, 24 Dec 2026.** Historical document (8–14 Dec). The PPQ-1003D is no longer used: the 815mfp now runs on an ATX supply with DC-DC modules (see [cheap PSU solution](cheap-psu-solution.md), [new 12 V 250 W PSU](new-psu-12v-250w.md) and the v5 regulator board in `design/suporte-reguladores/`). The recap below did **not** fix the hard start. Current status: [status, Dec 2026](hp815mfp-status-2026-12.md).

Rafael's supply, taken apart on 8 Dec 2026. Photos: `hardware/photos/2026-12-08_psu-rafael-desmontada/` (15 photos).
Legend: **[read]** = read in the photo; **[check]** = incomplete reading, confirm on the part; **[deduction]** = function deduced from the circuit and position.

## Read in the photos of 8 Dec

| Ref. | What it is | Marking | Status |
|---|---|---|---|
| FS1 | 5×20 mm glass fuse | F 4A/250V (fast) | [read] |
| C1 | X2 mains filter capacitor | KNB1530 0.47 µF ±10 % 275 VAC MKP X2 | [read] |
| C2 | X2 capacitor (the other white block, near the L) | — | [check] |
| RTH1 | Inrush NTC thermistor (green disc) | — | [check] |
| ZNR1 | Varistor (dark green disc) | — | [check] |
| Y (several) | Blue ceramic Y capacitors | — | [check] |
| Common-mode filter | Choke on a black bobbin | "12280V" | [read] |
| **C5** | Input (bulk) electrolytic, Rubycon CE 85 °C | **400 V 100 µF** (confirmed by Rafael, 8 Dec) | [read] — missing: diameter × height, lead type, measured capacitance |
| **C20** | Small electrolytic, next to C21 and D7, near L1 (top left corner); it was glued | **1 µF 50 V** (Rafael, 8 Dec) | [read] — tester reading missing |
| **C21** | Small electrolytic, same as C20 and next to it | **1 µF 50 V** (Rafael, 8 Dec) | [read] — tester reading missing |
| **D6, D7** | Small diodes just below C20/C21 | marking to be read | [check] — [deduction] probably 1N4148 in the auxiliary supply (from L1) |
| **C19** | Electrolytic next to C20/C21 | **470 µF 25 V** (Rafael, 8 Dec) | [read] — tester reading missing; [deduction] reservoir for the start-up IC supply (the "navy-blue capacitor A" in image fonte-o-que-trocar.jpg) |
| **C9** | Small electrolytic near C5 (bulk), on the primary | **1 µF 100 V** (Rafael, 8 Dec); **legs and pads looked odd; it had to be cut to come out; solder CRACKED and in poor condition (Rafael)** | [read] — [deduction] possible electrolyte leak; replace and clean/inspect the pads and tracks around it |
| **C14** | Small primary electrolytic | **4.7 µF 100 V** (Rafael, 8 Dec) | [read] — [deduction] it is the "B" (near ZD1) in image fonte-o-que-trocar.jpg, which I had estimated at 50 V: the correct value is 100 V |
| L1 | PFC inductor (yellow coil) | TF-661 R4 0309 | [read] |
| T1 | Main transformer | TF-662 R2 0309, label CA33056902 | [read] |
| U3 | 8-pin DIP primary IC (PFC + PWM) | handwritten note on the heatsink: "CI 8 pinos DIP FAN4803" | [read: note] / [check: IC marking] *(corrected on 9 Dec: the FAN4803 is U5)* |
| U5 | 8-pin DIP secondary IC | — | [check] |
| U1, U2 | Optocouplers (4 pins) | — | [check] |
| SHR1 | TO-92 shunt regulator (TL431 or equivalent) | — | [deduction] / [check] |
| SCR1 | TO-92 thyristor of the overvoltage latch | BT169D (earlier sessions) | [check] |
| ZD1, ZD7, ZD8, ZD10, ZD11 | Zeners | — | [check] |
| Q4 | TO-92 transistor (secondary, near SVR2) | — | [check] |
| SVR1 / SVR2 | Adjustment trimpots (5 V / 3.3 V) | — | [read: position] |
| C (near SVR1) | Rubycon YXG electrolytic | 50 V 220 µF | [read] |
| C (3.3 V output, 2 pcs) | Electrolytics | 16 V 2200 µF | [read] |
| C (near LED1, 2 pcs) | Blue film capacitors | .033K 630 VCMC (33 nF 630 V) | [read] |
| C (primary) | Film | 15J100 (0.15 µF 100 V), 223J 100V (22 nF 100 V) | [read] |
| Output rectifiers | 2× TO-247/TO-3P + 2× TO-220 on the secondary heatsink | not legible in the photos | [check] |
| Primary transistors | 3× TO-220/TO-247 on the primary heatsink | not legible | [check] |
| CN1 / CN2 / CN3 | AC input (2 pins) / 5-pin output / 8-pin output | — | [read] |

## Visual observations (8 Dec)
- No electrolytic with a bulging top in the photos. That does not prove they are good: lost capacitance and high ESR do not show from outside.
- The tape on T1 and L1 is browned by heat (ageing). From the photos it looks cosmetic only.
- There is white or grey glue around capacitors and toroids on the secondary. **If any glue is dark brown and brittle, remove it**: old glue of that kind can become conductive.

## Finding: cracked solder (8 Dec 13:51)
- **Fact (Rafael):** C9's solder joint was cracked and in poor condition.
- **Deduction:** cracked solder is a classic cause of intermittent faults. A contact that opens and closes in the control IC's auxiliary supply explains "sometimes it starts, sometimes it doesn't". There may be other joints like this: check the whole underside, especially heavy or hot parts (T1, L1, C5, input choke, heatsink semiconductors, connectors CN1/CN2/CN3, toroids).

## Tester measurements (8 Dec)
| Ref. | Nominal | Measured | Vloss | ESR | Reading |
|---|---|---|---|---|---|
| C9 | 1 µF 100 V | 1007 nF and 1010 nF (2 readings) | 0.3 % / 0.2 % | "0" | Capacitance good. The "0" ESR on this kind of tester is unreliable for a 1 µF capacitor. Conclusion: C9's fault was the **cracked solder**, not the capacitor. Replace anyway (corroded legs). |
| C14 | 4.7 µF 100 V | 4793 nF | 1.0 % | "0" | Good: capacitance within tolerance and low Vloss. |
| C20/C21 (1st) | 1 µF 50 V | 930.7 nF | 1.2 % | 4.5 Ω | Good. |
| C20/C21 (2nd) | 1 µF 50 V | 960.6 nF | 1.2 % | "0" | Good. Both alike; preventive replacement of both. |
| **C19** | 470 µF 25 V | **384.6 µF** (−18 %) | 1.4 % | **2.1 Ω** | **BAD.** Capacitance at the edge of tolerance (−20 %); ESR **several times** higher than expected for 470 µF (expected < 0.5 Ω). [deduction] Weak start-up reservoir → the IC's VCC drops before the auxiliary supply takes over → start fails. **First concrete culprit.** |
| C5 | 100 µF 400 V | 83.32 µF (−17 %) | 0.5 % | 0.49 Ω | **Worn, but still within tolerance (±20 %).** ESR acceptable for 100 µF/400 V. An 85 °C part about 23 years old: preventive replacement (affects PFC ripple and hold-up time, less so the start). |
| **C32** | 1 µF 50 V (centre of the board) | 1009 nF | **3.6 %** | **25 Ω** | **BAD.** Right capacitance, but high ESR and loss. Must be replaced. |
| **C40** | 1 µF 50 V (centre of the board) | 1002 nF (2nd reading) | **5.5 %** | **67 Ω** | **BAD**, the worst so far. Must be replaced. |
| **C54** | 220 µF 50 V (Rubycon YXG, output side, near SVR1) | 184.7 µF (−16 %) | 0.8 % | **0.93 Ω** | **Worn.** Capacitance within tolerance, but ESR high for a low-impedance 220 µF (a new YXG is well below that). At the output, high ESR = more ripple: replace. |
| C43 | 22 µF 25 V (output side) | 21.63 µF (−2 %) | 0.9 % | 1 Ω | Good. ESR normal for 22 µF. |
| C55 | 47 µF 25 V (output side) | 47.76 µF | 2.1 % | 1.2 Ω | Good. ESR acceptable for an ordinary 47 µF; Vloss slightly higher than the others, but below 5 %. |
| **C51** | 2200 µF 16 V (3.3 V output; replaced by the previous technician) | 1835 µF (−17 %) | 0.6 % | **1.1 Ω** | **BAD.** A low-ESR 2200 µF output capacitor is in the hundredths of an ohm; 1.1 Ω is tens of times higher. [deduction] low-quality or wrong-type capacitor (not low-ESR) fitted in the earlier recap. On the 3.3 V output, high ESR = high ripple on the scanner's logic (possible link to the FireWire errors and exception 13 — not proven). |
| **C49** | 2200 µF 16 V (3.3 V output; replaced by the previous technician) | 1835 µF (−17 %) | 0.6 % | **1.2 Ω** | **BAD**, same as C51. Both from the earlier recap have the same high ESR: supports "ordinary/low-quality capacitor instead of a low-ESR one". |
| **C44** | 2200 µF 16 V (output; it was glued; Rafael had said C34 and corrected it) | 1939 µF (−12 %) | 0.6 % | **1.1 Ω** | **BAD** on ESR. Note: the three 2200 µF gave almost the same ESR (1.1–1.2 Ω). Check it is not the tester's limit: calibrate with the probes shorted and, if possible, measure a new low-ESR 2200 µF for comparison. Replace anyway (cheap and important at the output). |
| **C34** | 470 µF 35 V (output) | 383.2 µF (−18 %) | 0.8 % | **1.5 Ω** | **BAD.** Capacitance at the limit and high ESR for an output 470 µF. Replace with low-ESR. |
| **R17**, 15 kΩ start-up resistor (grey, brown-green-orange, next to C5) | 15 kΩ ±5 %, power | **14.75 kΩ** on the second multimeter. (The first multimeter, with a bad crocodile clip, gave an unstable reading, and the T7 gave "unknown or damaged part": readings discarded.) | — | — | **Good** (within 14.25–15.75 kΩ). No need to replace. |
| Start-up transistor (loose TO-220 next to R17) | 2SC4242, marking "C4242 F" | **Diode range** (from the front, legs down): left(+)→middle **0.419 V**; left(+)→right **0.450 V**; middle↔right **nothing** both ways. (Before: T7 unstable and hFE 0 on the multimeter — probably a leg badly seated or wrong order in the E-C-B socket; readings discarded.) | — | — | **Good by its junctions**: base on the left, both junctions conducting, no leakage or short between collector and emitter. 0.42–0.45 V is normal for a power transistor at the multimeter's low current. No need to replace. |

## FINAL shopping list — Santa Ifigênia, 8 Dec (doubled: Rafael's supply + Vagner's supply)
Same supply model (PPQ-1003D) in both; quantities = 2 × what Rafael's needs. All electrolytics **105 °C**, Japanese brand (Rubycon, Nichicon, Panasonic, Nippon Chemi-Con), same diameter and pitch as the original. Take the old capacitors along to compare size.

| Qty | Part | Where it goes (in each supply) |
|---|---|---|
| 2 | 100 µF 400 V | C5 |
| 2 | 1 µF 100 V | C9 |
| 2 | 4.7 µF 100 V | C14 |
| 2 | 470 µF 25 V (or 35 V), **low ESR** | C19 |
| 8 | 1 µF 50 V | C20, C21, C32, C40 |
| 2 | 220 µF 50 V, **low impedance** | C54 |
| 2 | 47 µF 25 V | C55 |
| 6 | 2200 µF 16 V (or 25 V in the same size), **low ESR** | C44, C49, C51 |
| 2 | 470 µF 35 V, **low ESR** | C34 |
| 4 | 1N4148 diode | D6, D7 (measured good; replacement optional) |
| optional 2 | 22 µF 25 V | C43 (measured good on Rafael's; useful for Vagner's) |
| optional 2 | 2SC4242 or MJE13007 | start-up transistor (measured good; spare) |
| 2 | **22 µF 50 V** (105 °C) | C43 — factory value, checked on Vagner's supply (9 Dec) |
| 1 | Solder flux (paste or "no-clean" liquid, not acid) | solder and desolder without lifting pads |
| 1 roll | 0.8 mm flux-core solder (Sn63/Pb37 or 60/40) | resolder everything |
| 1 (suggestion) | 2–3 mm desoldering braid | clean the pads |
| 1 | Replacement tip for the **Hikari SC-40** soldering iron (take the old tip to check the fit; for this board, a fine conical or small chisel tip) | Rafael's iron |

Pending: the last capacitor at the output end (not measured) and ZD1 on Vagner's supply (fitted or empty).

## Detailed shopping list (Rafael's supply)
All electrolytics: **105 °C**, good brand (Nichicon, Panasonic, Rubycon, Nippon Chemi-Con or Elna), radial, same diameter and pitch as the original. Buy only in Brazil.

| Qty | Part | For | Note |
|---|---|---|---|
| 1 (+1 spare) | Electrolytic 100 µF 400 V, 105 °C | C5 (bulk) | measured 83.3 µF / 0.49 Ω (worn); diameter × height and lead type missing |
| 1 (+2) | Electrolytic 1 µF 100 V, 105 °C | C9 | measured well; replaced because of the cracked solder and corroded legs |
| 1 (+1) | Electrolytic 4.7 µF 100 V, 105 °C | C14 | measured well (4.79 µF); preventive replacement, next to the IC |
| 1 (+1) | Electrolytic 470 µF 25 V (or 35 V), 105 °C, low ESR | C19 (start-up reservoir) | **measured bad: 384.6 µF, ESR 2.1 Ω**; must be replaced |
| 4 (+4) | Electrolytic 1 µF 50 V, 105 °C | C20, C21, **C32, C40** | C20/C21 measured well (preventive); **C32 (25 Ω) and C40 (67 Ω) bad** |
| 1 (+1) | Electrolytic 220 µF 50 V, 105 °C, low impedance (e.g. Rubycon YXG/ZLH, Nichicon HE, Panasonic FR) | C54 | 184.7 µF / 0.93 Ω (worn) |
| 1 (+1) | Electrolytic 47 µF 25 V, 105 °C | C55 | measured well (Vloss 2.1 %); preventive replacement by Rafael's decision |
| 3+ (+1) | Electrolytic 2200 µF 16 V, 105 °C, **low ESR** (Rubycon ZLH, Nichicon HE/HW, Panasonic FR/FM, Nippon KZE/KZH) | C51 and the other output 2200 µF | C51 (1.1 Ω), C49 (1.2 Ω) and C44 (1.1 Ω) **bad**; final quantity after the remaining ones |
| 1 (+1) | Electrolytic 470 µF 35 V, 105 °C, **low ESR** | C34 | 383.2 µF / 1.5 Ω (bad) |
| 2 (+5) | 1N4148 diode | D6, D7 | marking illegible; confirm in the test |
| (optional, spare) | 2SC4242 or MJE13007 transistor (TO-220, check B-C-E order) | start-up transistor | measured good on the diode range; only for a spare |

## Reassembly (8 Dec 16:00–17:20) — what came out and what went back
| Ref. | Removed | Fitted back | Status |
|---|---|---|---|
| C5 | 100 µF 400 V (measured) | new 100 µF 400 V 105 °C (slightly different size) | back |
| C9 | 1 µF 100 V (cracked solder) | new | back |
| C14 | 4.7 µF 100 V | new | back |
| C19 | 470 µF 25 V (bad) | new 470 µF 35 V | back |
| C20, C21 | 1 µF 50 V | new | back |
| C32, C40 | 1 µF 50 V (bad) | new | back |
| C34 | 470 µF 35 V (bad) | new | back |
| C43 | 22 µF 25 V | new — **forgotten in the first assembly; without it the supply switched on and tripped** | back (~16:00–17:00) |
| C44, C49, C51 | 2200 µF 16 V Ketuo (bad) | new, brand **HYNCDZ** (generic; ESR not measured) | back |
| C54 | 220 µF 50 V | new, brand **Ketuo** (provisional) | back |
| C55 | 47 µF 25 V | new | back |
| D6, D7 | one leg lifted only | resoldered | back |
| ZD8 | one leg lifted | resoldered with a splice (short leg) — **forgotten in the first assembly** | back |
| R17 (15 kΩ) | came out whole | the same one, resoldered on top — **forgotten in the first assembly** | back |
| Start-up transistor | came out whole | 2SC4242 (new or the original — confirm) | back |
| SCR1 (BT169D) | came out whole | the original, flat face on the side of the thick silkscreen band | back |

**Result at ~17:20:** the supply switches on and stays on by itself, with a **hiss**; on the scanner it **still does not start first time**. Continued on 9 Dec.

**Check from photos IMG_5875–5889 (board without the capacitors, ~15:00, before the purchase):** `hardware/photos/2026-12-08_psu-rafael-sem-capacitores/`
- Empty pads in the photos = exactly the parts noted: primary C5, C9, C14, C19, C20, C21; centre C32, C40; outputs C34, C43, C44, C49, C51, C54, C55. No removed part was left off the list.
- **Left on the board without measuring or replacing (fact, photo 06):** (1) a black **Ketuo** electrolytic lying between R52/R54 and the secondary heatsink, touching it. Probably the **"8th capacitor"** Rafael counted. Value to be read; by its brand, it should be from the same earlier recap as the bad 2200 µF. (2) A blue cylindrical part lying next to L5/the red toroid, near CN2: it may be an electrolytic; check the marking.
- **Deduction:** if the Ketuo has the same high ESR as the others and sits on an output, it may contribute to the hiss and the bad start. Replace it with the spare 2200 µF, if the value matches.

**Items to check (9 Dec):**
1. The output end had **8** capacitors, according to Rafael; only 7 appear in the list (C34, C43, C44, C49, C51, C54, C55). See whether an 8th came out and did not go back, or whether the count included another component.
2. Check on the board the polarity of **all** the new electrolytics (negative stripe × marked side), especially C5, C19 and C34.
3. Check the leg order of the 2SC4242 (base on the left, from the front) and the position of SCR1.
4. See whether any lifted pad was left without contact (C9 and those in the centre).
5. Measure the ESR of a spare HYNCDZ 2200 µF and the spare Ketuo 220 µF.
6. Find the source of the hiss (a pen tube as a stethoscope, without touching the primary).

## Shopping list 2 — Santa Ifigênia, 9 Dec
| Qty | Part | For | Why |
|---|---|---|---|
| 6 | **1200 µF 16 V** (or 25 V in the same size), 105 °C, **low ESR** | C44, C49, C51 (×2 supplies) | On Vagner's supply all three are 1200 µF: factory value. The 2200 µF came from the earlier repair. |
| 2 | **22 µF 50 V**, 105 °C | C43 (×2) | The factory one is 50 V (the current one is 25 V). |
| 2 | **4.7 µF 50 V**, 105 °C | C40 (Vagner's supply + spare) | C40 is 4.7 µF; in the 8 Dec purchase it went in as 1 µF. |
The 8 × 2200 µF 16 V bought on 8 Dec are kept as spares.

## Comparison with Vagner's supply (9 Dec, morning)
- **C40:** on Vagner's supply C40 is **4.7 µF 50 V**. Among the parts removed from Rafael's there was a **4.7 µF** (ESR 81 Ω, bad). On reassembly a 1 µF was fitted by mistake; it was replaced by an **Epcos 4.7 µF**. Inconsistency to clear up: the "C40" measured on 8 Dec gave 1002 nF, so labels were probably swapped between loose parts.
- **C43:** on Vagner's it is **22 µF 50 V**; on Rafael's a 22 µF 25 V went in. Replace with a 50 V one (on the shopping list).
- **2200 µF:** on Vagner's supply, C44, C49 and C51 are all **1200 µF** (Rafael, 9 Dec). Factory value = 1200 µF.
- Checked by reading on Rafael's board: C5 100 µF 400 V, C9 1 µF 100 V, C14 4.7 µF 100 V, C19 470 µF 35 V, C20/C21/C32 1 µF 50 V. C32 still has to be checked against Vagner's supply.

## Purchase made (8 Dec 15:40, Mult Comercial, Santa Ifigênia — R$ 90.60)
| Invoice item | Qty | For | Status |
|---|---|---|---|
| 100 µF 400 V | 2 | C5 | ok |
| 1 µF 100 V 5×11 | 2 | C9 | ok |
| 4.7 µF 100 V | 2 | C14 | ok |
| 470 µF 35 V | 4 | C19 + C34 (×2 supplies) | ok (35 V is fine for C19) |
| 220 µF 50 V 10×16 | 2 | C54 | ok |
| 47 µF 25 V | 2 | C55 | ok |
| 2200 µF 16 V | 8 | C44, C49, C51 (needs 6) | ok, +2 spare |
| 1 µF 50 V 5×11 | 8 | C20, C21, C32, C40 | ok |
| 1N4148 | 4 | D6, D7 | ok |
| 22 µF 25 V | 2 | C43 | ok |
| 2SC4242 | 2 | start-up transistor (spare) | ok |
| 60/40 solder wire | 1 | — | ok |
| PP-6900 "ponta de pro…" | 1 | probably a multimeter probe | — |

**Not on the invoice:** flux, desoldering braid, Hikari SC-40 iron tip, iron stand.
**To check:** the invoice shows no brand or series. Check on the capacitor bodies that they are **105 °C** and, for the output ones (2200 µF, 470 µF, 220 µF), that they are **low ESR**. Measure a new 2200 µF on the tester: this also shows whether the ~1.1 Ω ESR of the old ones was real or the instrument's limit.

## Empty ZD1 (8 Dec 14:17)
- **Fact (Rafael):** the ZD1 position has the full silkscreen, but **no component**.
- **Fact (Rafael, ~15:00):** on Vagner's supply ZD1 is also empty → **empty from the factory**; the start-up zener is ZD8 (measured good). On Vagner's supply the **BT169D (SCR1) had already been replaced** before.
- (Earlier:) empty from the factory (optional position) or removed in the earlier repair. Test: look at ZD1 on Vagner's PPQ supply. If a zener is there, ours was removed and must go back (read the value on Vagner's). If it is also empty there, it is a factory option, and the start-up zener should be ZD8.

## Earlier recap
- **Fact (Rafael, 8 Dec):** the 2200 µF 16 V capacitors replaced by the previous technician (C44, C49, C51…) are of the brand **Ketuo** (K-E-T-U-O). The three measured gave an ESR of 1.1–1.2 Ω.
- **Deduction:** a budget Chinese brand, without a low-ESR specification for a switch-mode supply output. Replace with a low-ESR series from a Japanese maker (Rubycon ZLH, Nichicon HE, Panasonic FR, Nippon Chemi-Con KZE).

## Bench note
- **Fact (Rafael, 8 Dec ~14:00):** the pads on this board are lifting with the solder when desoldering. Use more flux, a hot tip for a short time, never pull a leg with the solder half-melted. Loose pad → wire jumper from the leg to the track. Note which pads came loose.

## Next step
Measure each electrolytic off the board with the component tester (capacitance + ESR) and note it here. Close-up photos of the missing markings.

## Next replacements and checks (9 Dec 13:00)
**Replace (decided, based on a measurement or on Vagner's supply):**
- C44, C49 and C51: 1200 µF 16 V, low ESR, branded (factory value). They replace the HYNCDZ 2200 µF.
- C43: 22 µF 50 V (the value on Vagner's supply; currently a 25 V one).
- C54: replace the provisional Ketuo with a branded low-impedance 220 µF 50 V (Rubycon YXG/ZLH, Nichicon HE, Panasonic FR).
- 8th capacitor (Ketuo lying against the secondary heatsink): read the value and replace with the low-ESR equivalent, because it is from the same bad recap.

**Check before buying:**
- Blue part next to L5 and CN2: read the marking.
- Optocoupler (PC817 or similar) and TL431: ageing affects regulation. Measure first; replace only if there is drift.
- Output Schottky diodes: diode test off the circuit, or at least look for a short or leakage.
- SVR1 (adjustment trimpot): do not turn. Mark its position. If the 5 V wanders when it is touched, clean or replace it.
- Solder joints: redo those of the transformer, inductors, heatsinks and connectors (C9 already had a cracked joint).

## Mean Well PPQ-1003 datasheet (PPQ-1003N-SPEC, 2012-06-28; received on 9 Dec, not versioned here)
**Facts from the datasheet, model D:**
- Outputs: CH1 3.3 V 10 A (range 0–15 A); **CH2 5 V 10 A, range 2–15 A (minimum load 2 A)**; CH3 12 V 2 A; CH4 24 V 0.3 A.
- Adjustment: 3.3 V between 3.14 and 3.63 V; 5 V between 4.75 and 5.5 V. Maximum ripple 100 mVp-p on 3.3 V and 5 V and 150 mVp-p on 12 V and 24 V.
- Setup time 800 ms; rise 50 ms at full load; hold-up 18 ms.
- **OVP:** CH1 trips between 3.6 and 4.3 V, CH2 between 5.75 and 6.75 V. It **shuts down and latches**; it only recovers by switching off and on at the socket.
- Overload: current limiting between 105 and 135 %, with automatic recovery.
- Blocks: active start, PWM+PFC control (PFC at 67 kHz), **3.3 V regulated by a mag-amp**, 24 V with a regulator. There are 2 optocouplers: one for feedback (sensing) and one for the OVP.
- CN2: pins 1–3 = 5 V, 4 = 12 V, 5 = 24 V. CN3: pins 1–3 = 3.3 V, 4–8 = COM.
- Full load only with 18 CFM airflow; without airflow, at most 70 % load (up to 40 °C).

**Deductions:**
- Testing the supply with no load on the 5 V puts it outside its specification, and it may start badly or hiss. Bench tests need **≥ 2 A on the 5 V** (about 2.5 Ω and 10 W) or the scanner connected.
- "Doesn't start first time, starts the second" fits the OVP latching on an output overshoot at start-up, since only re-plugging at the socket releases it. Excess capacitance (2200 µF) or an unstable control loop could cause that overshoot. Check with the DSO152 on the rise of the 5 V and 3.3 V.
- Parts to check against the datasheet: the 2 optocouplers (U1 and U2), the sensing TL431 (SHR1), the 3.3 V mag-amp control (U5, Q4 and SVR2) and the 24 V regulator.

## Mean Well installation manual for open-frame supplies (INB-MN-PCB-EN, TME; received on 9 Dec)
- **Fact:** it is a generic installation manual that mentions the PPQ family. It has no schematic, part references or replacement procedure.
- **Useful facts:** **FG (frame ground) must go to mains earth**; leave ≥ 5 mm of insulation under the board and a Mylar film between it and the chassis; keep about 10 mm of clearance around it.
- **Deduction:** confirm that the supply's FG (hole M1 next to CN1) is earthed to the scanner's chassis and that the socket has earth. This relates to the ground effect seen on FireWire.

## 9 Dec 17:00
- **Fact (Rafael):** the FAN4803 is **U5** (8 pins, primary). The reference of the other 8-pin IC, on the secondary, has not yet been read (U3?). This corrects the table at the start of this document, which had U3 = FAN4803.
- **Fact (Mean Well Australia and distributors):** the PPQ-1003 is **discontinued**. The suggested replacement is the **QP-150-3D** (150 W, 4 outputs), which is **not a drop-in**: it is enclosed, with a fan, a different size and different connectors.
- **Fact (2017 datasheet):** for EMC, connect **M1, M2 and M3 electrically to chassis ground**.
- Sheet for identifying parts: `hardware/maps/fonte/identificar-fonte-ppq1003d.html` (26 items).
- **Facts (photos IMG_5914 and IMG_5915, silkscreen):** U1 is the left opto and U2 the right one. The secondary 8-pin IC sits below the optos, between R86/R57/R64/C33 and R66/R67. The **SCR1** silkscreen is **on the primary**, next to U5, near C25, C27 and R21. Q4 sits next to SVR2, with D21, D22 and R76–R78. ZD10 and ZD7 sit next to SVR1.
- **To check:** in IMG_5914, SCR1's holes look **empty**. If SCR1 is not fitted, the OVP latch does not work.
- **Deduction:** with SCR1 on the primary, the OVP opto should fire the SCR, which pulls down the FAN4803's VCC. That explains "switches off and only comes back when re-plugged".

## 10 Dec 13:00 — 1200 µF and 8th capacitor replaced
- **Fact (Rafael):** C44, C49 and C51 replaced with 1200 µF 16 V low-ESR 105 °C; the 8th capacitor (Ketuo) was also replaced. The behaviour is **the same**: it does not start first time.
- **Deduction:** the output capacitors are not the cause. Next suspects are the OVP latch (is SCR1 fitted?) and the start-up (FAN4803 VCC).
- **Next test, secondary only:** DSO152 on CN2's 5 V (pins 1–3, ground on COM), with a load (the scanner or ≥ 2 A). Switch on and see whether the 5 V never rises, rises and drops, or exceeds 5.75 V before dropping.

## 10 Dec 14:00 — Candidate supply for an A–B test: Jasper Electronics CM305-M1230
- **Facts (label):** model CM305-M1230, revision C1, part no. 03174-901, customer P/N 105E14293 Rev A. Input 100 to 240 V AC, 3.5 A. Output 300 W max: V1 3.3 V 7 A; V2 5 V 6 A; V3 12 V 2 A; V4 24 V 6 A; V5 5 V 0.25 A (standby).
- **Comparison with the PPQ-1003D:** **same voltages** (3.3 / 5 / 12 / 24 V). Lower rated currents on 3.3 V (7 vs 10 A) and 5 V (6 vs 10 A).
- **Deduction:** suitable for an A–B bench test with an **adapter harness** to the scanner's connectors, without touching the scanner. Before using it, its connector pinout is needed, and whether it needs an on signal (PS_ON or interlock). The scanner's real consumption has not been measured yet.
- **Documentation (10 Dec):** there is no public datasheet for the Jasper CM305-M1230. By the number 105E14293, it is the LVPS (low-voltage power supply) of the Xerox 105E14290–105E14293 family, sold for the **Xerox 510DP** (wide-format printer). The pinout and on signal should be in the **Xerox 510 service manual**. There is a Russian repair page for the model (svarka.deria.ru), without a pinout.
- **Search for the Xerox 510 service manual (10 Dec):** only operator manuals turned up (manualslib and manuals.plus) and the AccXES controller manual. The service manual with the LVPS pinout is not publicly available. **Route:** open the supply and work out the pinout from the board's silkscreen and with the multimeter.

## 10 Dec 15:50 — Vagner's supply behaves the same
- **Fact (Rafael):** Vagner's supply also does not start first time, just like his. The power-supply technicians consulted say the supply is fine.
- **Deduction:** with two identical supplies, from different units, showing the same symptom, the cause is probably **outside the supply**: in the load (the scanner at start-up), in the test setup (socket, power strip, no load or the wrong load) or in the design itself. That explains why the technicians find the supplies good.

## 11 Dec 2026 — Second intervention: semiconductors and start-up test

Bench record of Rafael's PPQ-1003D supply. This section complements the recap history of 8–10 Dec and does not replace the earlier records.

| Reported reference | Marking | Qty | Function | Status |
|---|---|---:|---|---|
| SHR1 | TL431A | 1 | Adjustable reference / shunt regulator | Replacement confirmed |
| ZD3 | 2SK2850 | 1 | N-channel MOSFET | Replacement confirmed |
| Q1 | 2SK1940 | 1 | N-channel MOSFET | Replacement reported |
| Q4 | A1020 (2SA1020) | 1 | PNP bipolar transistor | Replacement confirmed |
| U1 | PC123 | 1 | Optocoupler | Intervention reported; individual outcome not stated |
| U2 | PC123 | 1 | Optocoupler | Intervention reported; individual outcome not stated |
| J18 (reported) | FAN4803 | 1 | Combined PFC/PWM controller | Intervention reported; individual outcome not stated |
| U5 (reported) | LM358N | 1 | Dual operational amplifier | Replacement confirmed |
| SCR1 | BT169D | 1 | SCR thyristor | Intervention reported; individual outcome not stated |

Total: 9 semiconductors covered by the intervention. U1: pin-1 mark facing right in the reported bench orientation; U2: individual orientation not confirmed. The references J18/FAN4803 and U5/LM358N differ from the 9 Dec record; check the silkscreen and photos physically before changing the electrical map. ZD3/2SK2850 also deserves checking, as it is an unusual reference for a MOSFET. Do not confuse the J18 reported in this intervention with the J18 connector mentioned in the scanner diagnosis without evidence.

### Components not replaced — unavailable for purchase

| Marking | Qty | Stated description | Status |
|---|---:|---|---|
| FSF05A60 | 1 | Fast-recovery diode, 5 A / 600 V | Original, not replaced |
| SBL3040PT | 2 | Dual Schottky rectifier, 30 A / 40 V | Originals, not replaced |
| BYQ28X-200 | 1 | Dual fast-recovery rectifier, 200 V | Original, not replaced |

Total: 4 rectifiers not replaced because they were not commercially available. Board references not yet confirmed. Stated characteristics must be checked against datasheets before choosing equivalents. L7 was also mentioned and left untouched, with the part's identification pending. There is no confirmation of work on the 24 V regulator in this session.

### Test result

- The supply/scanner did not start correctly at the first attempt after the intervention.
- The manoeuvre at the start-up connector had to be repeated to start it, according to Rafael.
- The original fault remains; there is no evidence that the intervention solved it.
- No new ripple or waveform measurements were recorded in this session.
- The result does not prove that the supply is good nor that it is the only cause; consider the load, power sequencing, protection and the logic board's reset.

### Next steps

- Confirm the references and outcome of the pending individual replacements.
- Inspect solder joints, continuity and thermal mounting with the supply de-energised and the capacitors discharged.
- Characterise start-up and output ripple on the secondary with an oscilloscope, comparing a failed and a successful attempt, under a suitable load.
- Investigate the logic board's power sequencing and reset; do an A/B test with a supply proven to be compatible.
- Test the remaining rectifiers before deciding to replace them. Measurements on the primary only by a qualified technician with suitable instruments.

## 12 Dec — Search for the missing parts (Brazil)
| Original part | Found | Note |
|---|---|---|
| BYQ28X-200 (dual, ultrafast, 200 V, 10 A, TO-220F) | **GSV Eletrônica, R$ 3.85, in stock**: https://www.gsveletronica.com.br/diodo-byq28x-200 | It is the same part; no equivalent needed |
| SBL3040PT (dual Schottky, 40 V, 2×15 A, TO-247, common cathode) | No Brazilian shop found with the exact code. At Santa Ifigênia, ask for **MBR3045PT** or **STPS30L45CW** (45 V, 2×15 A, TO-247, common cathode) | Common equivalent in PC supplies; check forward drop (VF) and pinout in the datasheet before fitting |
| FSF05A60 (ultrafast, 600 V, 5 A, insulated package) | Exact code not found in Brazil. Ponto da Eletrônica has the **FSF05B60** (5 A, 600 V): https://www.pontodaeletronica.com.br/diodo-fsf05b60-5-amperes-600-volts.html | Variant B: **not confirmed** as an equivalent (recovery time and forward drop may differ). Check the datasheets. It must be **insulated**, because it goes on the heatsink |
| AN7924T | Already bought, on the bench | Only needs fitting |

**Before buying:** test the originals on the diode range, off the board. If they measure well, no need to replace.

### 12 Dec — Analysis of substitutes (datasheets)
| Original | Original's data | Substitute | Verdict |
|---|---|---|---|
| FSF05A60 (NIEC) | FRD 600 V, 5 A (Tc 107 °C), IFSM 80 A, VF 1.7 V, 2-pin TO-220F, insulated (digchip/NIEC) | **FSF05B60** (NIEC): 600 V, 5 A, IFSM 80 A, VF 1.7 V, trr 40 ns, 2-pin TO-220F (NIEC table of 600 V FREDs) | **Suitable.** Same ratings and same insulated package; the A's trr was not confirmed, but the B's (40 ns) is that of a fast diode, equal or better for the PFC |
| SBL3040PT (Vishay) | Dual Schottky, common cathode, 40 V, 30 A (2×15 A), VF 0.55 V at 15 A per diode, TO-247AD (Vishay datasheet) | MBR3045PT or STPS30L45CW | **Suitable**, with the same configuration and package, and 45 V. When buying, check: common cathode, centre pin = cathode, and VF ≤ ~0.55–0.6 V at 15 A (ST's "L" series has the lowest drop) |
| BYQ28X-200 | Dual ultrafast, 200 V, 10 A, TO-220F | The part itself, at GSV | No substitute needed |
| AN7924T | — | — | **WARNING:** in Panasonic's AN79xx series, "79" means a **negative** regulator. The PPQ-1003D has +24 V. Check the original part's marking on the board before fitting (perhaps it is an AN7824) |

### 12 Dec — Purchase links (rectifiers)
| Qty | Part | Link |
|---:|---|---|
| 1 | BYQ28X-200 | https://www.gsveletronica.com.br/diodo-byq28x-200 (R$ 3.85) |
| 1 | FSF05B60 (instead of the FSF05A60) | https://www.pontodaeletronica.com.br/diodo-fsf05b60-5-amperes-600-volts.html |
| 2 | MBR3045PT (instead of the SBL3040PT) | https://www.pontodaeletronica.com.br/diodo-mbr-3045pt-to-247.html · https://www.mamuteeletronica.com.br/diodo-schottky-mbr3045pt-31a-45v-to-247-28583 |
| 2 | TO-247 insulating mica (if the originals tear) | https://www.pontodaeletronica.com.br/mica-isolante-to-247.html |
Note: the MBR3045PT (onsemi) has a VF of 760 mV on Mouser's sheet, a little above the SBL3040PT (0.55 V at 15 A). It runs a little hotter, but regulation compensates the output. The lowest drop would be the STPS30L45CW, which I did not find in a Brazilian shop.

### 12 Dec — The HP kit's "IC Power Filter"
- **Fact (partshere):** the scanner's replacement supply is HP part **Q1278-60072** (also Q1261-60001; Q1277-60090 belongs to the 4500/820 line). The description says "power supply and the IC Power Filter, connect your existing switch".
- **Fact (listings):** the filter only appears sold **together with the supply**, as a kit, and only in the USA: LPS Computer (refurbished), Partshere (from US$ 139.93), Equipt (US$ 188.95 refurbished, US$ 217.53 new) and eBay (about US$ 70). Not sold in Brazil.
- **Deduction:** "IC" is probably "IEC". It is the **AC input line filter** (IEC socket module with EMI filter), hence the instruction to connect the existing switch. It filters mains noise; **no known relation to the start-up**. Check whether the scanner already has this module on the AC input.

## 14 Dec — What reports point to that has not yet been done on our board
Basis: `research/psu/13-controller-startup-deep-dive.md` (cases C1–C10), `research/psu/11`, `research/noite-2026-12-06/07-ppq-conserto.md`. A new search on 14 Dec found no new PPQ-1003 report.
- **PPQ-1003D:** the only public case is the Swedish thread (HP cc800ps): outputs cycling, no solution.
- **Confirmed culprits in the FAN4803 family NOT yet checked here:**
  1. **High-value resistors of the PFC bus divider (VFB) and of the VEAO programming, under old glue** (case C1, Corsair CM6800): the glue had become conductive and they read lower in circuit; cleaning the glue fixed it. Action: find these resistors near U5 (FAN4803), measure in and out of circuit, and scrape and clean the yellowed glue.
  2. **3.3 V regulator reference resistor that drifted high** (case C4): the 3.3 V overshot at start-up and the protection shut the supply down. Action: measure off the board the resistors around SVR2, Q4 and D21/D22 (R76, R77, R78, R85 and those of the SVR2 divider). Fits the pending measurement of the 3.3 V on CN3 during a failure.
  3. **~15 V zener intermittently shorting** (case C2): it passed the diode test. Action: measure the zener voltage of ZD8 and the VCC zeners under limited current (bench supply with a resistor), not only on the diode test.
  4. **Counterfeit FAN4803** (Elektroda report 2026): confirm the origin of the one replaced on 11 Dec.

## 14 Dec — Shopping list: Rua Vitória (Ponto da Eletrônica, Rua Vitória 119, tel. (11) 3337-2066)
| Qty | Part | For | Note |
|---:|---|---|---|
| 2 | **MBR3045PT** (TO-247, common cathode, 45 V, 30 A), SKU 001959, R$ 28.80 | 3.3 V/5 V rectifier (instead of the SBL3040PT), one for each supply | the site showed 7 in stock on 14 Dec |
| 2 | TO-247 insulating mica | fitting the MBR3045PT | |
| 3 | **TL431** (TO-92), preferably the A version | **SHR2**, the 3.3 V reference, never replaced (+1 for Vagner's supply, +1 spare) | check the TO-92 pinout against the old part before soldering |
| 1 | FSF05B60 (optional) | instead of the FSF05A60 | only if revising everything |

**Findings of 14 Dec in the 3.3 V area** (REPORT): there was glue over R76, R77, R78, D21, D22 and Q4, and it was removed; the 3.3 V reference is **SHR2 (TL431)**, different from SHR1, which was replaced on 11 Dec; R76 read by its colours is about 5.1 Ω 1 % (confirm with the multimeter); the colours of R78 and R84 are faded and they need measuring. The 4-leg toroid (mag-amp or two-winding inductor) was removed without a photo: note the orientation before refitting.

**14 Dec, ~19:00 — Rectifiers replaced (user REPORT):** the two SBL3040PT were replaced by MBR3045PT (Rua Vitória). Result: **nothing changed**, the start-up fault remains. The output Schottky rectifier is ruled out as the cause.
- 14 Dec ~19:20 (REPORT): the 4-leg toroid (the light-green core, over Q4/D21/D22, photo 17) went back on the board. The orientation was not documented.
- 14 Dec (user correction): the capacitor next to the red toroid (photo 17) is now **1200 µF**. The photo of 8 Dec shows the old 2200 µF, already replaced.
- 14 Dec: full checklist of the 3.3 V circuit in [psu-3v3-checklist.md](psu-3v3-checklist.md).
