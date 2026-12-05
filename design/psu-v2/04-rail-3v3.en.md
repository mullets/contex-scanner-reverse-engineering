# PSU v2, document 04: the 3.3 V rail (10 A ceiling) and the protected interface-board output

Versão em português (principal): [04-rail-3v3.md](04-rail-3v3.md)

Version 0.1, 5 Dec 2026. Design proposal, not built, not simulated, not measured.

## Resumo (pt-BR)

- Recomendação: **ADI LT8648S** (Silent Switcher 2, 3-42 V de entrada, 15 A, soft-start por capacitor, PG, EN de precisão, compensação externa), a 400 kHz, com indutor de 2,2 µH, 4x47 µF + 2x100 µF cerâmicos + 330 µF de polímero. Funciona igual com barramento de 12 V ou 24 V; com 24 V a perda sobe de cerca de 1,8 W para 2,7 W a 10 A.
- Por que não o TI LM61495 (mais barato e com estoque na LCSC): partida fixa de 2,2 ms (fora dos 5-20 ms pedidos e insuficiente para 4,7 mF na carga) e 10 A sem margem. Ele fica como plano B, se o trilho de 5,3 V usar a família TI.
- Comunalidade: o datasheet do LT8648S traz um projeto de 5 V/15 A, então o **mesmo CI** pode servir 3,3 V e 5,3 V (sincronizados em 180° pelo CLKOUT). Isso depende da escolha do outro agente.
- Preço: na LCSC o LT8648S está caro e com pouco estoque (US$ 47-60); o preço de lista ADI é US$ 8,19 (1k). Comprar via DigiKey/Mouser ou consignar à PCBWay (estoque não verificado).
- Proteção em dois níveis: TPS3702 (precisa, lenta, 3,51-3,58 V) desliga o EN; comparador TLV3201 + referência LM4040 (40 ns, 3,60-3,61 V) aciona um crowbar MOSFET e uma trava que mantém o conversor desligado até religar o barramento.
- Saída protegida para a placa de interface (FireWire): **eFuse TPS259470A** (28 mΩ, limite de 2 A, OVLO em 3,49 V, bloqueio de corrente reversa, partida em ~3,5 ms) + ferrite e cerâmicos. O polyfuse foi descartado: lento, sem OVP e queda até 80 mV.
- Conflitos a decidir: o 01-requirements pede OVP de 3,70-3,90 V e margem de 5 % entre ajuste e OVP; isso não cabe junto com "OVP abaixo de 3,6 V" e ajuste de ±5 %. Aqui o ajuste ficou em 3,15-3,39 V.

## 0. Labels, sources and conflicts

- **VERIFIED**: read on the page given (manufacturer datasheet or product page; "listing" means the LCSC/JLCPCB parts page, which is a distributor's data, not the manufacturer's).
- **UNVERIFIED**: not read on an opened page (memory, typical practice, or a page not opened).
- **INFERENCE**: my calculation or engineering judgement from VERIFIED data. All arithmetic is shown.

Source key (all opened on 5 Dec 2026):

| Key | Document | URL |
|---|---|---|
| S1 | LT8648S/LT8648SP datasheet, Rev E | https://www.analog.com/media/en/technical-documentation/data-sheets/lt8648s.pdf |
| S2 | LT8648S product page (status, list price) | https://www.analog.com/en/products/lt8648s.html |
| S3 | LM62460/LM61480/LM61495 datasheet, Rev A (SNVSBZ4A) | https://www.ti.com/lit/ds/symlink/lm61495.pdf |
| S4 | LM61495 product page | https://www.ti.com/product/LM61495 |
| S5 | TPSM63610 product page | https://www.ti.com/product/TPSM63610 |
| S6 | ISL8215M datasheet | https://www.mouser.com/datasheet/2/698/REN_isl8215m_DST_20170620-1529275.pdf |
| S7 | MPS step-down power module list | https://www.monolithicpower.com/en/products/power-management/power-modules/step-down.html |
| S8 | TPS25947xx eFuse datasheet, Rev C | https://www.ti.com/lit/ds/symlink/tps25947.pdf |
| S9 | TPS3702 datasheet, Rev A | https://www.ti.com/lit/ds/symlink/tps3702.pdf |
| S10 | TLV320x comparator datasheet, Rev C | https://www.ti.com/lit/ds/symlink/tlv3201.pdf |
| Lxx | LCSC/JLCPCB listings: URL per part in the BOM (section 7) | jlcpcb.com/partdetail/... |

Text extraction caveat: S1, S3, S6 and S8 were read through a PDF-to-text tool. A few tables came out with shuffled columns; where that matters it is flagged.

**Conflicts with `01-requirements.md` (to be decided by the coordinator/owner):**

1. Task brief: OVP "below about 3.6 V". `01-requirements` table R-PROT-01: 3.3 V OVP trip 3.70-3.90 V. This design uses the brief (slow OV 3.51-3.58 V, crowbar 3.60-3.61 V). Moving to 3.70-3.90 V only changes two resistor values (section 5.10).
2. R-V-07 asks for 5 % between the top of the adjust range and the OVP minimum. With OVP minimum 3.51 V, 5 % margin puts the top of the trim at 3.34 V. With a ±5 % trim the top would be 3.465 V, which is above both the OVP and the manual tolerance (3.40 V). This design trims 3.15-3.39 V nominal (worst case 3.10-3.42 V), leaving 2.7 % to the OVP minimum. INFERENCE.
3. R-PROT-04 asks for an overcurrent limit at 120-140 % of the ceiling (12-14 A). The LT8648S top-switch limit is 24-34 A (S1, VERIFIED), so the IC cannot provide it. Section 5.13 lists options.

## 1. What the rail must do (recap)

| Item | Value | Basis |
|---|---|---|
| Input | 24 V bus (provisional, `02-acdc-front-end` chose 24 V) or 12 V | Task; 02 doc |
| Output | 3.30 V, ±0.1 V at the board; target window 3.26-3.34 V | Task; R-V-01 |
| Trim | about ±5 % requested; limited here to 3.15-3.39 V (conflict 2) | Task; R-V-07 |
| Current | 10 A continuous ceiling, 13 A for 100 ms at start | Task; R-I-01 |
| Ripple | ≤ 33 mVpp at 20 MHz BW (task); ≤ 30 mVpp (R-RIP-01) | |
| Start | Monotonic, 5-20 ms; pre-bias safe; external load up to 4.7 mF | Task; R-RAMP-03/05 |
| Light load | Forced PWM, no burst | R-I-06 |
| Signals | EN, PG; OVP below about 3.6 V | Task |
| Loads | SUC main board (logic, SRAM, FLEX/APEX I/O), camera boards, interface board (TSB43AA82, separate 4-wire lead) | Task; 01 doc table |

## 2. Candidate comparison

Weighting used: (a) works from **both** 12 V and 24 V; (b) 10 A continuous with margin and no forced air; (c) adjustable soft-start, EN, PG; (d) quiet (PLL); (e) assembly at PCBWay; (f) price and stock; (g) family commonality with the 5.3 V rail.

| | **ADI LT8648S** | TI LM61495 | TI TPSM63610 (module) | TI LM5146 (controller) | TI TPS56C215 | Renesas ISL8215M (module) |
|---|---|---|---|---|---|---|
| Input range | 3-42 V (S1, VERIFIED) | 3-36 V, 42 V transient; 3.7 V to start (S3, VERIFIED) | 3-36 V (S5, VERIFIED) | 5.5-100 V (listing L-LM5146, VERIFIED listing) | 4.5-17 V (listing, VERIFIED listing). **12 V bus only** | 7-42 V (S6, VERIFIED) |
| Current | 15 A (S1) | 10 A (S3) | **8 A**, 10 A peak (S5) | set by external FETs | 12 A (listing) | 15 A (S6) |
| Package / assembly | 36-lead LQFN 7x4 mm, QFN footprint, exposed pads (S1) | VQFN-HR 16, 4.5x3.5 mm, wettable flanks (S3) | B3QFN-22 6.5x7.5x4 mm (S5; listing) | VQFN-20 3.5x4.5 + 2 FETs (listing) | VQFN-HR 18, 3.5x3.5 (listing) | HDA-22 19x13x5.3 mm (S6) |
| Soft-start | SS pin, 2 µA into a capacitor (S1) | **Fixed** 1.7-2.7 ms (S3) | not checked (UNVERIFIED) | adjustable (listing) | adjustable (listing) | SS/TRK pin, 2 µA; 1.5 ms if open (S6) |
| PG / EN | PG window ±7.75 %; EN/UV 0.98 V rising (S1) | RESET (PG) 94 %/112 % window; precision EN 1.263 V (S3) | PG, EN (S5) | PG, EN (listing) | PG, EN (listing) | PGOOD ±12.5 %, EN (S6) |
| Compensation | External RC on VC (S1) | Internal (S3) | Internal (UNVERIFIED) | External (UNVERIFIED) | Internal D-CAP3 (UNVERIFIED) | External COMP pin (S6 pin table) |
| Remote sense | No | No | No | No (UNVERIFIED) | No (UNVERIFIED) | RS pin (S6, VERIFIED) |
| Thermal data | θJA 15 °C/W on demo board, 26 °C/W JEDEC (S1) | θJA 21.6 °C/W on EVM, 51.3 JEDEC (S3) | not read | spread over FETs | not read | θJA 11.7 °C/W (S6) |
| Efficiency 3.3 V / 10 A | 94.8 % at 12 V, 92.5 % at 24 V (S1 curve, see note) | 5 V-out curves only read: 93.2 % at 13.5 V, 92.4 % at 24 V, 10 A (S3) | not read | depends on FETs | not read | not read |
| LCSC (1 pc, 5 Dec 2026) | US$ 59.60, 13 in stock (EV); JV US$ 14.40, 0 stock (listing) | US$ 5.40, 127 in stock (listing) | US$ 13.08, 631 in stock (listing) | US$ 3.96, 198 in stock (listing) | US$ 1.24, 1047 in stock (listing) | US$ 48.05, 0 stock, not purchasable (listing) |
| Manufacturer price | US$ 8.19 at 1k (S2) | US$ 6.78 (1-99), 3.685 (1k+) (S4) | not read | not read | not read | not read |
| Mouser / DigiKey | UNVERIFIED (not opened) | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED |
| Lifecycle | PRODUCTION (S2) | ACTIVE (S4) | ACTIVE family page (S5) | UNVERIFIED | UNVERIFIED | UNVERIFIED |
| Verdict | **Recommended** | Plan B (TI family) | Too little current for a 10 A ceiling | Works, most parts, most layout risk | Only if bus = 12 V | Big, out of stock at LCSC |

Note on the S1 efficiency figure: the "Efficiency at 3.3VOUT" table was read with the 12 V and 24 V columns plausible and the 36 V column implausible (extraction shuffle), and the switching frequency of that curve was not shown in the extraction. Treat the 12 V and 24 V numbers as VERIFIED with that caveat.

Others looked at and set aside:

- **ADI LT8640S** (6 A) and **LT8645S** (8 A, 65 V): same Silent Switcher family, current too low for a 10 A ceiling (LT8640S 6 A; LT8645S 8 A; listings L-LT8640S, L-LT8645S, VERIFIED listing). If the 5.3 V agent picks one of these, the LT8648S is the family member that covers 10 A with the same design style.
- **ADI LTM4641** µModule: 4.5-38 V, 10 A, 0.6-6 V out, BGA-144 15x15x5 mm, US$ 112.50 at LCSC (listing L-LTM4641, VERIFIED listing). BGA and price rule it out.
- **MPS**: the only 36 V / 10 A module in the list (MPM3519) is marked PRE-RELEASE; MPM3685 (15 A, configurable soft-start, differential remote sense) is limited to 16 V input (S7, VERIFIED). MPM3685 is attractive only if the bus is 12 V.
- **TI LM61495 with an external soft-start trick** (capacitor from VOUT to FB): possible but it gives an exponential tail, interacts with the loop and with hiccup restarts. Not recommended. INFERENCE.

## 3. Recommendation and BOM-commonality logic

**Use one LT8648SEV#PBF per 10 A rail, at 400 kHz, forced continuous mode, with external compensation.**

Reasons:

1. Same circuit from a 12 V or a 24 V bus (3-42 V, S1). Minimum on-time 25 ns typ / 40 ns max (S1) against 312 ns needed at 26.4 V (section 5.1).
2. 15 A rating against a 10 A ceiling: one-third margin, and the 13 A start-up allowance of R-I-01 is inside the rating.
3. SS pin gives a monotonic, adjustable ramp (S1: the output tracks the SS voltage, the SS capacitor is discharged on EN low, UVLO or thermal shutdown). During soft-start FCM is disabled and negative inductor current is not allowed (S1), which gives the pre-bias behaviour R-RAMP-03 asks for.
4. Silent Switcher 2 with internal input and boost capacitors (S1) keeps the hot loop inside the package: lowest HF noise of the candidates for the FireWire PLL. INFERENCE from S1's architecture description.
5. FCM selectable (float SYNC/MODE, S1), spread spectrum can be left off (its ~3 kHz triangular modulation, S1, would add a low-frequency component; INFERENCE that it is better off for the PLL).
6. CLKOUT gives a 180° out-of-phase clock in FCM (S1): if the 5.3 V rail uses the same IC, its SYNC pin takes this clock, so the two converters interleave and share one frequency (no beat products). INFERENCE.
7. S1 itself contains a 5 V / 15 A, 400 kHz reference design (Figure 9) beside the 3.3 V / 15 A one (Figure 10), so **one IC type can cover both 3.3 V and 5.3 V**. VERIFIED that the figures exist; their suitability for 5.3 V is for the 5.3 V document to confirm.

Commonality outcomes:

| 5.3 V agent's choice | What this document does |
|---|---|
| LT8648S | Identical IC, inductor, capacitors and compensation style. Best case. |
| LT8640S / LT8645S | Same family and design style; keep LT8648S here (they cannot do 10 A). |
| LM61495 (TI) | Coordinator decides: either accept two families, or use plan B (section 9) and accept the fixed 2.2 ms start. |
| TPSM63610 / other TI module | 8 A is not enough for this rail's ceiling. Plan B (LM61495) is pin-compatible with LM61480/LM62460 (S3), so the same footprint family can be shared. |
| LM5146 | LM5146 can also do this rail but needs two FETs and voltage-mode compensation; not detailed here. |

Purchasing: LCSC stock and price for ADI parts are poor (section 2). Order from ADI, DigiKey or Mouser and either let PCBWay buy them from there or consign them (UNVERIFIED: stock at those distributors was not checked). The TI and passive parts are cheap and stocked at LCSC.

## 4. Block diagram (3.3 V section of the PCB)

```
 BUS (12 or 24 V) ──F1 7 A──┬── Cin ── U1 LT8648S ── L1 2.2 µH ──┬── Cout ──┬── 3V3_MAIN → CN3 (+3.3 V pins)
                            │         EN/UV ← divider + EN_ALL     │          │
                            │         SS ← Css 33 nF               │          ├── U5 TPS259470A eFuse ── FB1 ── 3V3_IF → J_IF (interface lead)
                            │         PG → PG_3V3                  │          │
                            │                                      │          ├── U2 TPS3702CX33 (slow OV) ─→ EN low + FAULT
                            │                                      │          ├── U3 TLV3201 + U4 LM4040 (fast OV) ─→ Q1 crowbar
                            └── latch (Q2/Q3/Q4) ←──────────────────┘          └── trim + optional remote sense to FB
```

## 5. Detailed design (LT8648S)

### 5.1 Operating points and switching frequency

RT for 400 kHz: S1 gives RT = 44.8/fSW(MHz) - 5.9 (kΩ) → 44.8/0.4 - 5.9 = 106.1 kΩ; S1 Table 1 lists 105 kΩ for 0.4 MHz. **RT = 105 kΩ 1 %.** VERIFIED formula and table, INFERENCE choice.

Duty cycle and on-time (ideal D = VOUT/VIN):

| VIN | D | tON = D/fSW |
|---|---|---|
| 10.8 V (12 V −10 %) | 0.306 | 764 ns |
| 12 V | 0.275 | 687 ns |
| 21.6 V (24 V −10 %) | 0.153 | 382 ns |
| 24 V | 0.137 | 344 ns |
| 26.4 V (24 V +10 %) | 0.125 | 312 ns |

- Highest frequency allowed (S1 eq. 3): fSW(MAX) = (VOUT + VSW(BOT)) / (tON(MIN) · (VIN − VSW(TOP) + VSW(BOT))) = 3.37 / (40 ns × (26.4 − 0.18 + 0.07)) = 3.37 / 1.05 µs = **3.2 MHz** at 26.4 V. 400 kHz is far below. INFERENCE.
- Lowest VIN without skipped cycles (S1 eq. 4, tOFF(MIN) = 100 ns max): (3.37)/(1 − 0.4 MHz × 100 ns) − 0.07 + 0.18 = 3.37/0.96 + 0.11 = **3.62 V**. Any bus sag down to a few volts still regulates. INFERENCE.
- Why 400 kHz and not 1-2 MHz: S1's 12 V → 3.3 V curves give 95.3 % (400 kHz), 94.0 % (1 MHz), 90.7 % (2 MHz) at 10 A (VERIFIED, S1 "12VIN to 3.3VOUT Efficiency vs Frequency"). The loss difference at 2 MHz (2.2 W vs 1.2 W at 12 V in) is not acceptable without forced air. INFERENCE.

### 5.2 Inductor

S1 first-choice formula (eq. 5): L = (VOUT + VSW(BOT))/fSW(MHz) × 0.2 = 3.37/0.4 × 0.2 = 1.69 µH. S1's own 3.3 V / 400 kHz design uses 2.2 µH (Figure 10, Table 2). **L = 2.2 µH.** INFERENCE.

Ripple (S1 eq. 8): ΔIL = VOUT/(L·fSW) · (1 − VOUT/VIN(MAX)); VOUT/(L·fSW) = 3.3/(2.2 µH × 400 kHz) = 3.75 A.

| Bus | VIN(MAX) used | ΔIL | IL(PEAK) at 10 A = 10 + ΔIL/2 |
|---|---|---|---|
| 12 V | 13.2 V | 3.75 × 0.75 = 2.81 A | 11.4 A |
| 24 V | 26.4 V | 3.75 × 0.875 = 3.28 A | 11.6 A |

ΔIL is 28-33 % of 10 A. Maximum output current (S1 eq. 7) = ILIM − ΔIL/2 with ILIM at least 24 A at high duty, 30 A typ at low duty (S1): ≥ 22 A, far above the need. INFERENCE.

Selection (DCR below 4 mΩ is S1's guidance for efficiency; ISAT above IL(PEAK)):

| | Bourns **SRP1265A-2R2M** (primary) | Coilcraft XAL7070-222MEC (alternate, smaller) |
|---|---|---|
| L | 2.2 µH ±20 % | 2.2 µH ±20 % |
| ISAT / IRMS | 37 A / 22 A | 19.6 A / 17.8 A |
| DCR | 4.2 mΩ | 6.33 mΩ |
| Size | 13.5 x 12.5 mm | 7.2 x 7.5 mm |
| Source | listing L-SRP1265A, VERIFIED listing | listing L-XAL7070, VERIFIED listing |

Copper loss at 10 A: IRMS = √(10² + ΔIL²/12) = √(100 + 3.23²/12) = √100.87 = 10.04 A; P = 10.04² × 4.2 mΩ = **0.42 W** (SRP1265A) or × 6.33 mΩ = 0.64 W (XAL7070). At 4 A: IRMS = √(16 + 0.87) = 4.11 A → 0.07 W / 0.11 W. Core loss not computed (UNVERIFIED; manufacturer calculators needed). INFERENCE.

R-DER asks for ISAT ≥ 1.3 × current-limit setting. With a 24-34 A internal limit that would need ≥ 44 A. S1 states the part tolerates operation with a saturated inductor during overload or short circuit thanks to its peak-current-mode architecture (VERIFIED, S1 "Inductor Selection"). Accept the 37 A SRP1265A and record the deviation. INFERENCE.

### 5.3 Output capacitors and ripple

Chosen bank (placed at the converter, before CN3):

- 4 × 47 µF 10 V X7R 1210 (Murata GRM32ER71A476KE15L)
- 2 × 100 µF 6.3 V X7S 1210 (Murata GRM32EC70J107ME15L)
- 1 × 330 µF 6.3 V polymer tantalum, 18 mΩ ESR at 100 kHz (Panasonic 6TPE330MIL)
- 2 × 100 nF 0603 next to the output connector pins

DC-bias derating at 3.3 V is not in the listings. Assumed: 47 µF/10 V keeps about 60 % (28 µF), 100 µF/6.3 V keeps about 45 % (45 µF). UNVERIFIED; check with Murata SimSurfing before ordering. Effective ceramic C = 4 × 28 + 2 × 45 = 202 µF.

Ripple at 24 V (worst ΔIL 3.28 A):
- Capacitive: ΔIL/(8 · fSW · C) = 3.28/(8 × 400 kHz × 202 µF) = 3.28/646 = **5.1 mV**.
- ESR: 6 ceramics of about 2-4 mΩ each in parallel ≈ 0.6 mΩ (UNVERIFIED value) → 3.28 × 0.6 mΩ = **2.0 mV**.
- Sum about 7 mVpp plus switching-edge spikes. With the hot loop inside the package (S1), an estimate of **≤ 15 mVpp** at the test point is reasonable, against the 33 mVpp (task) and 30 mVpp (R-RIP-01) limits. INFERENCE, must be measured.

At 12 V: ΔIL 2.81 A → 4.3 mV + 1.7 mV, lower still.

Why the polymer: it adds bulk for load steps and its ESR damps the resonance formed by the harness inductance and the scanner board's own capacitance (up to 4.7 mF assumed by R-RAMP-05). INFERENCE.

### 5.4 Input capacitors

RMS current in Cin: ICIN = IOUT · √(D(1−D)) with D = VOUT/(VIN·η):

| Bus | η (S1 curve) | D | ICIN(RMS) at 10 A | Bus current at 10 A |
|---|---|---|---|---|
| 12 V | 94.8 % | 0.29 | 10 × √(0.29 × 0.71) = **4.54 A** | 33/0.948/12 = **2.90 A** |
| 24 V | 92.5 % | 0.149 | 10 × √(0.149 × 0.851) = **3.56 A** | 33/0.925/24 = **1.49 A** |

Bank: 4 × 10 µF 50 V X7R 1210 (Murata GRM32ER71H106KA12L) + 2 × 100 nF 50 V 0603 as COPT1/COPT2 on each side of the package, as S1 asks (two < 1 µF caps close to the VIN pins plus one ≥ 10 µF nearby; VERIFIED S1 "Low EMI PCB Layout"). 50 V rating suits both buses.

Input ripple with an assumed 14 µF effective (4 × 10 µF at 24 V bias, about 35 %, UNVERIFIED): ΔVIN = IOUT·D(1−D)/(fSW·C) = 10 × 0.127/(400 kHz × 14 µF) = **0.23 V** at 24 V; 10 × 0.206/(5.6) = **0.37 V** at 12 V. Acceptable for the converter; a bulk electrolytic on the bus (front-end document) takes care of the lower frequencies. INFERENCE.

Ripple-current share: 4.54 A over 4 parallel 1210 X7R parts is about 1.1 A each. Murata ratings for that were not read (UNVERIFIED). At 12 V, add a fifth 10 µF if the self-heating check fails.

Optional input filter: S1's EMI version uses a ferrite bead in the VIN path (Figure 10 text shows "FB1 BEAD"). Leave a 0 Ω/bead footprint in series from F1 to Cin. INFERENCE.

### 5.5 Feedback divider and trim (3.3 V)

S1: FB regulates to 0.600 V; 0.598-0.602 V at 25 °C and 0.594-0.604 V over temperature (VERIFIED). FB input current ±20 nA (VERIFIED). S1 designs use R1 = 100 kΩ (VERIFIED, Table 2 note).

VOUT = 0.6 V × (1 + RTOP/RBOT).

- RTOP = 100 kΩ (fixed).
- RBOT = 21.5 kΩ fixed + 2 kΩ trimmer (Bourns 3214W-1-202E, 5-turn) wired as a rheostat in series.

| Trimmer | RBOT | VOUT |
|---|---|---|
| 0 Ω | 21.5 kΩ | 0.6 × (1 + 4.651) = **3.391 V** |
| 1 kΩ (mid) | 22.5 kΩ | 0.6 × 5.444 = **3.267 V** |
| 2 kΩ | 23.5 kΩ | 0.6 × 5.255 = **3.153 V** |

Set to 3.30 V at about 0.73 kΩ (RBOT = 100k/(3.3/0.6 − 1) = 22.22 kΩ). Worst case, VREF at 0.604 V and resistors at 0.1 %: top end 0.604 × (1 + 100/21.5 × 1.002) = **3.419 V**. Bottom end with VREF 0.594 V and the trimmer at +10 % (2.2 kΩ): 0.594 × (1 + 100/23.7) = 3.100 V. INFERENCE.

- Use 0.1 %, 25 ppm/°C thin-film resistors for RTOP and the 21.5 kΩ. Ratio error then ±0.2 % × 0.819 = ±0.16 % of VOUT; with VREF ±1 %, an untrimmed board lands at 3.26-3.34 V. With 1 % parts it would be ±1.64 % ratio error, 3.21-3.39 V. INFERENCE. (0.1 % MPN not verified in this pass; any 0603 thin-film 0.1 %/25 ppm part.)
- Fail-safe: the trimmer is in the bottom leg, wired so that a lifted wiper gives the **maximum** resistance (wiper tied to the end that is not RBOT-fixed). An open bottom leg drives VOUT down, not up. INFERENCE.
- Phase-lead capacitor CPL across RTOP: S1 asks for one (4.7-47 pF) and uses 33 pF at 3.3 V/400 kHz (VERIFIED). Zero at 1/(2π × 100 kΩ × 33 pF) = 48 kHz. INFERENCE.
- Loop-injection footprint: a 0 Ω (fit) / 20 Ω (for a Bode measurement) resistor between the output and the top of RTOP. INFERENCE.

### 5.6 Soft-start (5-20 ms)

S1: internal 2 µA pull-up on SS (1.94-1.99 µA over temperature in the typical curve); FB follows SS until SS reaches about 1 V; the measured curve gives FB = 0.18/0.37/0.51/0.59/0.60 V at SS = 0.2/0.4/0.6/0.8/1.0 V (VERIFIED). SS is pulled to ground by an internal 200 Ω FET in shutdown and faults (VERIFIED).

With **CSS = 33 nF** (Samsung CL10B333KB8NNNC):
- SS reaches 0.6 V after 33 nF × 0.6 V / 2 µA = 9.9 ms (output at about 0.51/0.60 = 85 %).
- 90 % of VOUT (FB 0.54 V, SS ≈ 0.67 V): 33 nF × 0.67/2 µA = **11.1 ms**.
- 10 % of VOUT (SS ≈ 0.07 V): 1.2 ms. 10-90 % rise ≈ **9.9 ms**; full regulation at SS = 1 V after 16.5 ms.
- Inrush into an external 4.7 mF load: C · ΔV/Δt = 4.7 mF × (0.8 × 3.3 V)/9.9 ms = **1.25 A** on top of the load. Into the converter's own ~0.5 mF: 0.19 A. INFERENCE.

Alternatives: 22 nF gives 90 % at 7.4 ms; 47 nF gives 15.7 ms. Both inside 5-20 ms. INFERENCE.

Sequencing with the other rails (R-SEQ-01): if 5.3 V and 12 V also use SS-pin converters with the same CSS, all FB pins follow the same ramp shape, so each rail rises proportionally to its set-point and 5.3 V stays above 3.3 V throughout. Another option is to tie the SS pins together with one capacitor sized for the summed pull-up currents (S1 allows SS to be driven externally for tracking, VERIFIED). INFERENCE.

### 5.7 Compensation

S1 data (VERIFIED, Electrical Characteristics): error-amp gm = 1.45 mS typ (1.1-1.8), VC-to-switch-current gain 18 A/V, error-amp gain 600 V/V. S1 Table 2 for 3.3 V/400 kHz with 3 × 47 µF: RC = 6.65 kΩ, CC = 820 pF, CPL = 33 pF.

This design has more output capacitance (202 µF ceramic plus the 330 µF polymer). Effective C near the crossover assumed **420 µF** (ceramic plus part of the polymer; the polymer is ESR-limited above 1/(2π × 18 mΩ × 330 µF) = 27 kHz). INFERENCE.

Crossover for a current-mode buck: fC ≈ gm · RC · GCS · (VREF/VOUT) / (2π · COUT).
- Target fC = 25 kHz (fSW/16): RC = 2π · 25 kHz · 420 µF / (1.45 mS × 18 × 0.1818) = 65.97/4.745 m = 13.9 kΩ → **RC = 13.7 kΩ** (check: fC = 1.45 m × 13.7 k × 18 × 0.1818 / (2π × 420 µ) = 24.6 kHz).
- Load pole at 10 A: 1/(2π × 0.33 Ω × 420 µF) = 1.15 kHz. Put the compensator zero between that and fC/5: CC = 1/(2π × 13.7 kΩ × 3 kHz) = 3.87 nF → **CC = 3.9 nF** (fZ = 2.98 kHz).
- High-frequency pole CF from VC to GND: **47 pF** (pole at 1/(2π × 13.7 k × 47 p) = 247 kHz, about fSW/2), filters switching noise on VC.
- CPL = 33 pF as above.
- Load step estimate (50 % step, 5 A): ΔV ≈ ΔI/(2π · fC · C) = 5/(2π × 25 kHz × 420 µF) = **76 mV**, inside the 3.20-3.40 V dynamic window (R-V-05) from 3.30 V. INFERENCE.

Keep footprints so the S1 Table 2 set (6.65 kΩ / 820 pF) can be fitted if the polymer is left off. **Verify with the LTspice model and a bench Bode plot before release** (model availability UNVERIFIED). Note that with the larger bank the S1 Table 2 zero (29 kHz) would sit above the new crossover (12 kHz) and cost phase margin; that is why the values were recomputed. INFERENCE.

### 5.8 EN/UV, PG, mode pins

- **EN/UV**: threshold 0.98 V rising, 0.94 V falling (S1 pin text; EC table 0.93-1.03 V, VERIFIED). Divider from the bus, RBOT = 10.0 kΩ:
  - 24 V bus: RTOP = 182 kΩ → on at 0.98 × (1 + 18.2) = **18.8 V** (17.9-19.8 V with threshold spread), off at 0.94 × 19.2 = 18.0 V.
  - 12 V bus: RTOP = 86.6 kΩ → on at 0.98 × 9.66 = **9.47 V** (8.98-9.95 V), off at 9.08 V.
  - This is the **only** BOM difference between buses on this rail (one resistor). INFERENCE.
  - The EN node is wired-OR with: EN_ALL (open-drain from the board sequencer), U2's OV output, and the latch transistor Q4 (section 5.10). Any of them pulls EN low.
- **PG**: open drain, low until FB is within ±7.75 % (window 6-9.5 %), also low when EN/UV is low, VIN or INTVCC is too low, or in thermal shutdown; valid above VIN = 3 V; pull-down resistance up to 2 kΩ (S1, VERIFIED). Window at 3.30 V: 3.044 V and 3.556 V nominal. Pull up with 10 kΩ to 3V3_MAIN (or to the supervisor's rail). PG_3V3 also drives the eFuse enable (section 6).
- **SYNC/MODE**: leave floating for FCM (leakage < 1 µA required, S1). Or drive from the 5.3 V converter's CLKOUT (sync mode is also FCM, S1). Do not tie high (that selects spread spectrum, S1).
- **BIAS**: tie to VOUT (S1: for 3.3 V to 25 V outputs) with 100 nF local.
- **INTVCC**: 1 µF X7R to GND, no external load (S1). **BST**: leave floating (S1, boost capacitor is internal).
- **CLKOUT**: route to a 0 Ω link for the 5.3 V converter's SYNC; otherwise float (S1).

### 5.9 Efficiency and thermal at 10 A and 4 A

Efficiency from S1 "Efficiency at 3.3VOUT" (VERIFIED with the caveat in section 2): 12 V: 94.8 % at 10 A, 95.5 % at 4 A; 24 V: 92.5 % at 10 A, 90.5 % at 4 A.

Loss P = POUT × (1/η − 1):

| Case | POUT | η | Total loss | Inductor copper (5.2) | IC + rest (difference) |
|---|---|---|---|---|---|
| 24 V, 10 A | 33 W | 92.5 % | 33 × 0.0811 = **2.68 W** | 0.42 W | about 2.26 W |
| 24 V, 4 A | 13.2 W | 90.5 % | 13.2 × 0.105 = **1.39 W** | 0.07 W | about 1.32 W |
| 12 V, 10 A | 33 W | 94.8 % | 33 × 0.0549 = **1.81 W** | 0.42 W | about 1.39 W |
| 12 V, 4 A | 13.2 W | 95.5 % | 13.2 × 0.0471 = **0.62 W** | 0.07 W | about 0.55 W |

The S1 curve was taken with ADI's own inductor, so the split is approximate. INFERENCE.

Junction temperature, using θJA 15 °C/W (S1 demo board) to 26 °C/W (JEDEC board, S1) and an ambient of 50 °C in the PSU bay (assumed, UNVERIFIED):
- 24 V, 10 A: 2.26 W × 15-26 °C/W = 34-59 °C rise → **TJ 84-109 °C** (E grade rated −40 to 125 °C, S1 order table).
- 12 V, 10 A: 1.39 W → 21-36 °C rise → TJ 71-86 °C.
- 4 A, either bus: under 35 °C rise.

Cross-check with S1 Figure 8 (case temperature rise, demo board, 400 kHz, 2.2 µH; output voltage not stated in the extraction): 24 V: 32 °C at 9 A, 45 °C at 12 A → about 36 °C at 10 A, about 20 °C at 4 A by interpolation; 12 V: 21 °C at 9 A, 34 °C at 12 A → about 25 °C at 10 A, about 8 °C at 4 A. VERIFIED data points, INFERENCE interpolation.

Conclusion: convection-cooled operation at the 10 A ceiling is plausible on a 4-layer board with 2 oz outer copper and a via field under the exposed pads; 24 V costs about 0.9 W more than 12 V at 10 A. The real load is expected to be lower (01 doc, R-BUS-02). INFERENCE.

### 5.10 Over-voltage protection (two tiers plus latch)

Why two tiers: a regulation fault (bad divider, trim slip) needs a precise, gentle shutdown; a shorted high-side switch puts the bus on the rail and needs a crowbar within microseconds (R-PROT-03). The TPS3702 has a 19 µs typical high-to-low propagation delay (S9, VERIFIED), too slow for the second case: at a few A/µs of fault current into about 0.5 mF the rail can rise by volts in tens of µs (INFERENCE). Hence a 40 ns comparator for the crowbar (S10, VERIFIED).

**Tier 1, slow and precise: U2 TPS3702CX33DDCR.**
- Facts (S9, VERIFIED): VDD 2-18 V; separate SENSE input; threshold accuracy ±0.9 % over temperature (±0.25 % typ); "C" option = ±4 % window with SET high (±9 % with SET low); hysteresis 0.55 % typ; open-drain OV and UV outputs; SENSE input current 1 µA typ, 1.5 µA max at 5 V; tpd(HL) 19 µs typ.
- With SET high the OV threshold at SENSE is 3.3 × 1.04 = 3.432 V. That would collide with the trim range, so SENSE is fed through a small divider: Ra = 3.32 kΩ (top), Rb = 100 kΩ (bottom), 1 %.
  - Trip at VOUT = 3.432 × (1 + 3.32/100) = **3.546 V**.
  - Range: 3.432 × 0.991 × 1.0332 = 3.514 V to 3.432 × 1.009 × 1.0332 + 1.5 µA × 3.32 kΩ = 3.583 V → **3.51-3.58 V**. INFERENCE.
  - The UV output then sits at 3.168 × 1.0332 = 3.27 V and is **not used** (leave it unconnected; PG of U1 does the UV job).
- VDD from 3V3_MAIN through 100 Ω with 100 nF. OV output goes Hi-Z below VDD UVLO (S9, VERIFIED note 3), which is the safe direction.
- OV output → EN/UV node of U1 (immediate stop, SS capacitor discharged) and → FAULT_3V3 line to the supervisor. Non-latching by itself.

**Tier 2, fast crowbar: U3 TLV3201AIDBVR + U4 LM4040A25IDBZR + Q1 CSD17575Q3.**
- TLV3201 (S10, VERIFIED): 40 ns propagation delay, push-pull output, 2.7-5.5 V supply.
- LM4040A25 (listing L-LM4040A25, VERIFIED listing): 2.5 V shunt reference, ±0.1 %, 45 µA minimum cathode current.
- CSD17575Q3 (listing L-CSD17575Q3, VERIFIED listing): 30 V N-MOSFET, 1.9 mΩ at VGS 10 V, VGS(th) 1.4 V, 60 A, 23 nC at 4.5 V, 3.3 x 3.3 mm.
- Supply: U3 and U4 run from a 5 V housekeeping rail that is up before 3.3 V (defined in the sequencer document). Reason: below 2.7 V the comparator's output is not specified (S10 gives 2.7 V minimum), and a comparator powered from the rail it watches could glitch during the ramp. If no housekeeping rail exists, power U3 from 3V3_MAIN and accept that a start-up glitch must be ruled out on the bench. INFERENCE.
- Reference: U4 from the 5 V housekeeping rail through 4.7 kΩ → (5 − 2.5)/4.7 k = 0.53 mA. INFERENCE.
- Divider on IN+: 4.42 kΩ (top) / 10.0 kΩ (bottom), 0.1 %, plus 100 pF to ground (τ = 3.07 kΩ × 100 pF = 0.3 µs, to ignore ESD-type spikes).
  - Trip: 2.5 × (1 + 0.442) = **3.605 V**. With ±0.1 % reference, ±0.1 % resistors and 1 mV offset (listing, ÷0.69 at the divider): **3.60-3.61 V**. INFERENCE.
  - Margin to tier 1 maximum (3.583 V): ≥ 15 mV, so regulation drifts trip tier 1 first. INFERENCE.
- Output → 10 Ω → Q1 gate (10 kΩ gate pull-down). With 5 V drive, Q1 is well enhanced (RDS(on) at 4.5 V not read, UNVERIFIED). Q1 drain on 3V3_MAIN at the output capacitors, source to power ground with a short, wide return.
- Q1 must survive until the input element opens. Its energy is the output-capacitor charge plus fault current until F1 or the bus supply's limit acts. At 20 A through about 3 mΩ, dissipation is 1.2 W during the event (INFERENCE). Check the SOA curve in the TI datasheet (not opened; UNVERIFIED).

**Latch (keeps U1 off after a crowbar event until the bus is cycled).**
- Q2 MMBT3904 (NPN) + Q3 MMBT3906 (PNP) as a two-transistor thyristor fed from the bus through 47 kΩ: holding current (24 − 1.4)/47 k = 0.48 mA at 24 V, (12 − 1.4)/47 k = 0.23 mA at 12 V. Base-emitter resistors 10 kΩ (Q2) and 47 kΩ (Q3) against noise triggering. Trigger: U3 output → 4.7 kΩ → Q2 base. Q4 MMBT3904 driven from the latch pulls EN/UV low and also drives FAULT_3V3. MMBT3904/3906 VCEO 40 V (listings, VERIFIED listing), fine for a 24 V bus.
- Reset: removal of bus power, or a RESET_LATCH input from the supervisor (optional transistor across Q2 base-emitter). INFERENCE; simulate before layout.
- If the board supervisor already latches all rails on FAULT (R-PROT-04), the local latch can be left unpopulated.

**Input element.** F1 = Littelfuse 0451007.MRL, 7 A, 125 V DC, 50 A interrupting, melting I²t 10.32 A²s (listing L-0451007, VERIFIED listing). Normal bus current 2.90 A (12 V) or 1.49 A (24 V) at 10 A out (section 5.4). Whether F1 actually opens during a crowbar event depends on how much current the AC-DC unit delivers before its own protection acts (02 doc: constant-current overload, 105-140 %). The front-end eFuse or bus switch is what guarantees interruption (R-PROT-03). With a 24 V bus a lower rating (4-5 A) would open faster; not verified here. INFERENCE.

To move to the 01-requirements range (3.70-3.90 V): use Ra = 9.09 kΩ on U2 (3.432 × 1.0909 = 3.744 V) and change the crowbar divider to 5.49 k/10 k (2.5 × 1.549 = 3.87 V). INFERENCE.

### 5.11 Remote sense

The LT8648S has no differential sense input. Options, in order of preference:

1. **Default, local sense** (0 Ω link JP1 from the output capacitors to the top of RTOP). Compensate the measured harness drop with the trim (07 doc §2 step 7 measures it). The 07 doc estimates about 0.2 V of drop on the 5.3 V path at 5 A over 1 m of AWG 18 with contacts (INFERENCE there).
2. **Positive-only remote sense**: remove JP1, fit a 100 Ω fallback from the local output to the top of RTOP, fit JP2 (0 Ω) to a SENSE+ pin on a 2-pin header that is wired to the SUC "+3" test loop. The 100 Ω against 100 kΩ shifts VOUT by 0.1 %. This corrects the supply-wire drop but **not** the return-wire drop. INFERENCE.
   - Do not move the bottom of RBOT to a remote ground: it makes the error worse. With remote-ground offset VG, the regulated differential becomes 3.3 V − VG × (RTOP + RBOT)/RBOT = 3.3 V − 5.5 × VG. INFERENCE (algebra on the divider).
   - Failure mode: a sense wire shorted to ground drives the converter to maximum output. Tier 1 and the crowbar sense the **local** rail, so they catch it; that is why OVP must stay on local sensing (also stated in the 07 doc).
3. **True differential sense**: footprint for a unity-gain difference amplifier whose output feeds RTOP, with its correction range clamped to about +150 mV. Part not selected (needs a precision rail-to-rail op-amp and 0.1 % resistors). INFERENCE.

### 5.12 HF noise and the FireWire PLL

- FCM, fixed 400 kHz, spread spectrum off, optionally synchronised with the 5.3 V rail: all switching energy sits at 400 kHz harmonics (INFERENCE). The TSB43AA82's crystal and PLL frequencies were not read here (UNVERIFIED); check that no low harmonic of 400 kHz (or of the 5.3 V rail's frequency) lands on them.
- The interface lead gets its own post-filter after the eFuse (section 6).
- The +3.3 V test point and the ripple measurement method follow R-TP-01 (tip-and-barrel across the output capacitor).

### 5.13 Overcurrent (gap against R-PROT-04)

The LT8648S limits peak switch current at 24-34 A (S1), with no hiccup timer. Options to meet a 12-14 A limit:

- a 1 mΩ 4-terminal shunt in the 3V3_MAIN path (also needed for R-TP-03) with a current-sense amplifier and comparator into EN_ALL through a ≥ 200 ms timer (part not selected);
- or accept the internal limit plus F1 and the front-end eFuse, and write the deviation into the requirements.

INFERENCE; decision for the coordinator.

## 6. Protected 3.3 V output for the interface board (J_IF)

Context: in the original harness the 4-wire interface-board lead (to IMD J2, 2x2) branches off the main harness near J18 (07 doc §1, VERIFIED there as manual drawing + photos). A separately protected output means a **new short lead** from a new board connector J_IF to IMD J2 (2x2 Mini-Fit Jr type per the 07 doc). That lead probably also carries 5.3 V (07 doc, INFERENCE there); the 5.3 V side belongs to the 5.3 V document.

### 6.1 eFuse vs polyfuse

| | **TI TPS259470ARPWR eFuse** | Bourns MF-MSMF200-2 polyfuse | Plain fuse |
|---|---|---|---|
| Series resistance | 28.2 mΩ typ at 25 °C, 45 mΩ max over temperature (S8) | 20 mΩ min initial, 80 mΩ max after trip (listing) | low |
| Drop at 1 A | 28-45 mV | 20-80 mV | small |
| Current limit | adjustable 0.5-6 A, ±10 % above 1 A (S8) | hold 2 A / trip 4 A, time to trip not given in listing | one-shot |
| Response | 400 µs current-limit settling after timer (S8, t_LIM) | slow (seconds class, UNVERIFIED) | depends |
| Over-voltage | adjustable OVLO disconnect (S8) | none | none |
| Reverse current | blocked ("true reverse current blocking", S8 title) | conducts | conducts |
| Soft start | dVdt capacitor (S8) | none | none |
| Fault flag | FLT open-drain (S8) | none | none |
| Voltage rating | 2.7-23 V (S8) | 8 V max (listing) | |
| Price / stock (LCSC) | US$ 1.38, 7651 in stock (listing) | US$ 0.06, 5721 in stock (listing) | |

**Choice: TPS259470A eFuse.** It limits a short on the lead without upsetting the 10 A rail, disconnects the PHY if 3V3_MAIN goes over-voltage (an independent third OV path for the most sensitive load), blocks back-feed from the interface board during power-down (R-SEQ-03 concern), ramps its output slowly and reports faults. The polyfuse is cheaper but slow, gives no OV protection and its post-trip resistance would eat the ±0.1 V budget. INFERENCE.

Variant choice (S8 Device Comparison, VERIFIED): 470A = adjustable OVLO, active current limit, FLT output, auto-retry. 474L = adjustable OVLO, circuit breaker (2 µs response after the timer), PG output, latch-off. Use **TPS259470ARPWR**; footprint-compatible alternative **TPS259474LRPWR** if a latch-off circuit breaker is preferred (LCSC US$ 1.30, 2540 in stock, listing). Do not use TPS259472x here: its fixed 3.8 V clamp (3.65-4.10 V, S8) is above the 3.6 V target and it requires VIN below the clamp.

### 6.2 eFuse design

All thresholds from S8 (VERIFIED): EN/UVLO rising 1.20 V (1.183-1.223), falling 1.09 V; OVLO rising 1.20 V (1.183-1.223), falling 1.09 V; ILIM programming R_ILM = 3334/I_LIM (Ω, A), table values 3.32 kΩ → 1.007 A (0.85-1.15 A), 1.65 kΩ → 2.03 A (1.80-2.20 A); fast-trip 201 % of ILIM; IN UVP 2.53 V rising; ITIMER pull-up 2.57 V via 15 kΩ, discharge current 1.8 µA (1.2-2.5 µA), threshold ΔV 1.51 V (1.286-1.741 V); dVdt 1800 pF → 0.87 V/ms rise at 2.7 V input, 1.09 V/ms at 12 V.

- **Current limit**: interface-board current is unknown (OD-1). Start with **R_ILM = 1.65 kΩ** → 2.03 A (1.80-2.20 A). If the measured current is under 0.5 A, change to 3.32 kΩ → 1.0 A. INFERENCE.
- **OVLO** (divider from IN): RTOP 19.1 kΩ, RBOT 10.0 kΩ → 1.20 × 2.91 = **3.49 V** (3.44-3.56 V). Lowest trip 3.44 V stays above the highest trimmed set-point that the board should see in service (3.40 V manual limit). INFERENCE.
- **Enable**: EN/UVLO driven by PG_3V3 (pulled up to 3V3_MAIN by 10 kΩ). The interface output starts only after the main rail is in its PG window, then ramps by its own dVdt. INFERENCE.
- **Start-up**: CdVdt = 1.8 nF. At 3.3 V input the rise rate lies between S8's 0.87 V/ms (2.7 V) and 1.09 V/ms (12 V), about 0.9 V/ms → 3.3 V in about **3.7 ms**. Into an assumed 100 µF on the interface board: 100 µF × 0.9 V/ms = 0.09 A inrush. INFERENCE.
- **ITIMER**: 4.7 nF → blanking ≈ C × ΔV/I = 4.7 nF × 1.51 V / 1.8 µA = **3.9 ms** (range 2.4-6.8 ms with the S8 limits). Lets the interface board's own capacitors charge without tripping. The formula is my reading of the S8 parameters, INFERENCE.
- **FLT**: open-drain to the supervisor FAULT bus (pull-up there).
- **Drop**: at 1 A, 28-45 mV (eFuse) + 38 mΩ × 1 A = 38 mV (bead DCR, listing) = 66-83 mV. At 3.30 V on 3V3_MAIN the interface board sees about 3.22-3.23 V before harness drop. That is inside 3.3 V ±0.1 V only if the lead is short and the current is well below 1 A. If OD-1 shows more current, drop the bead in favour of a lower-DCR part or raise the main set-point to 3.34 V. INFERENCE.

### 6.3 Post-filter for the PHY

After the eFuse: ferrite bead Murata BLM31KN601SN1L (600 Ω at 100 MHz, 2.9 A, 38 mΩ DCR, 1206; listing, VERIFIED listing) then 22 µF 10 V X7R 1206 (GRM31CR71A226KE15L) + 100 nF at J_IF. A bead plus a ceramic can form an underdamped LC at a few tens of kHz: measure the step response; if it rings, add a small series-R electrolytic or polymer across the output. Bead impedance with DC bias not read (UNVERIFIED). INFERENCE.

## 7. Bill of materials (3.3 V rail + interface output)

Prices: LCSC/JLCPCB purchase price for 1 piece on 5 Dec 2026 (listing). "Listing" URL = where the MPN was seen. Jelly-bean resistors: only 0603WAF1003T5E (100 kΩ, 1 %) was opened; the other values are the same Uni-Royal 0603WAF series, exact codes UNVERIFIED.

| Ref | Qty | Function | MPN (manufacturer) | LCSC | Price / stock | Listing / datasheet | Alternative |
|---|---|---|---|---|---|---|---|
| U1 | 1 | Buck, 15 A | **LT8648SEV#PBF** (ADI) | C2840907 | US$ 59.60 / 13 (ADI list US$ 8.19 at 1k, S2) | https://jlcpcb.com/partdetail/AnalogDevices-LT8648SEVPBF/C2840907 ; S1 | LT8648SJV#PBF (C7458523, US$ 14.40, 0 stock), LT8648SHV#PBF (C5370224); plan B LM61495RPHR (section 9) |
| L1 | 1 | 2.2 µH, 37 A sat, 4.2 mΩ | **SRP1265A-2R2M** (Bourns) | C2831487 | US$ 1.24 / 247 | https://jlcpcb.com/partdetail/BOURNS-SRP1265A2R2M/C2831487 ; https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2110190930_BOURNS-SRP1265A-2R2M_C2831487.pdf | XAL7070-222MEC (Coilcraft, C3911470, US$ 8.19 / 271) |
| C1-C4 | 4 | Cin 10 µF 50 V X7R 1210 | GRM32ER71H106KA12L (Murata) | C77102 | US$ 0.29 / 108 218 | https://jlcpcb.com/partdetail/MurataElectronics-GRM32ER71H106KA12L/C77102 | any 10 µF 50 V X7R 1210 |
| C5, C6 | 2 | COPT1/2 100 nF 50 V 0603 | CL10B104KB8NNNC (Samsung) | C1591 | US$ 0.006 / 2.5 M | https://jlcpcb.com/partdetail/1943-CL10B104KB8NNNC/C1591 | |
| C7-C10 | 4 | Cout 47 µF 10 V X7R 1210 | GRM32ER71A476KE15L (Murata) | C84494 | US$ 0.83 / 656 | https://jlcpcb.com/partdetail/MurataElectronics-GRM32ER71A476KE15L/C84494 | |
| C11, C12 | 2 | Cout 100 µF 6.3 V X7S 1210 | GRM32EC70J107ME15L (Murata) | C393041 | US$ 0.48 / 12 513 | https://jlcpcb.com/partdetail/370488-GRM32EC70J107ME15L/C393041 | |
| C13 | 1 | Bulk 330 µF 6.3 V polymer, 18 mΩ | 6TPE330MIL (Panasonic) | C134173 | US$ 1.46 / 1531 | https://jlcpcb.com/partdetail/PANASONIC-6TPE330MIL/C134173 | |
| C14, C15 | 2 | 100 nF at CN3 pins; BIAS bypass | CL10B104KB8NNNC | C1591 | as above | as above | |
| C16 | 1 | INTVCC 1 µF 50 V 0805 | FCC0805B105K500FT (FOJAN) | C5137478 | US$ 0.016 / 820 109 | https://jlcpcb.com/partdetail/FOJAN-FCC0805B105K500FT/C5137478 | |
| C17 | 1 | CSS 33 nF | CL10B333KB8NNNC (Samsung) | C21117 | US$ 0.013 / 608 110 (basic) | https://jlcpcb.com/partdetail/21829-CL10B333KB8NNNC/C21117 | 22 nF or 47 nF (5.6) |
| C18 | 1 | CC 3.9 nF | CL10B392KB8NNNC (Samsung) | C170145 | US$ 0.011 / **8** | https://jlcpcb.com/partdetail/181530-CL10B392KB8NNNC/C170145 | any 3.9 nF X7R/C0G 0603 |
| C19 | 1 | CPL 33 pF C0G | FCC0603N330J500CT (FOJAN) | C5137624 | US$ 0.004 / 627 117 | https://jlcpcb.com/partdetail/FOJAN-FCC0603N330J500CT/C5137624 | |
| C20 | 1 | CF 47 pF C0G | FCC0603N470J500CT (FOJAN) | C5137501 | US$ 0.005 / 276 135 | https://jlcpcb.com/partdetail/FOJAN-FCC0603N470J500CT/C5137501 | |
| R1 | 1 | RTOP 100 kΩ 0.1 % | thin film 0.1 %, 25 ppm (MPN not verified) | | | | 0603WAF1003T5E (1 %, C25803) only if trimmed |
| R2 | 1 | RBOT fixed 21.5 kΩ 0.1 % | thin film 0.1 % (MPN not verified) | | | | |
| RV1 | 1 | Trim 2 kΩ, 5-turn | 3214W-1-202E (Bourns) | C780199 | US$ 1.88 / 254 | https://jlcpcb.com/partdetail/BOURNS-3214W_1202E/C780199 | 3214W-1-502E (5 kΩ, C780196) with a 2.2 kΩ parallel resistor |
| R3 | 1 | RT 105 kΩ 1 % | 0603WAF series (code UNVERIFIED) | | | | |
| R4 | 1 | RC 13.7 kΩ 1 % | 0603WAF series | | | | 6.65 kΩ if polymer omitted |
| R5, R6 | 2 | EN divider 182 kΩ (24 V) or 86.6 kΩ (12 V) / 10.0 kΩ | 0603WAF series | | | | |
| R7 | 1 | PG pull-up 10 kΩ | 0603WAF series | | | | |
| R8 | 1 | Loop-injection 0 Ω (20 Ω for Bode) | 0603 | | | | |
| JP1/JP2/R9 | 3 | Sense links (0 Ω / DNP / 100 Ω) | 0603 | | | | |
| F1 | 1 | Input fuse 7 A, 125 V DC | 0451007.MRL (Littelfuse) | C99548 | US$ 0.25 / 5308 | https://jlcpcb.com/partdetail/Littelfuse-0451007MRL/C99548 | 0451015.MRL (15 A, C44480) not recommended (too high) |
| U2 | 1 | Slow OV supervisor | TPS3702CX33DDCR (TI) | C2068031 | US$ 1.39 / 2885 | https://jlcpcb.com/partdetail/TexasInstruments-TPS3702CX33DDCR/C2068031 ; S9 | TPS3702CX33DDCT (C2650205, small reel) |
| R10, R11 | 2 | U2 SENSE divider 3.32 kΩ / 100 kΩ 1 % | 0603WAF series | | | | |
| U3 | 1 | Fast comparator 40 ns | TLV3201AIDBVR (TI) | C105188 | US$ 0.83 / 20 874 | https://jlcpcb.com/partdetail/TexasInstruments-TLV3201AIDBVR/C105188 ; S10 | TLV3201AIDCKR (SC-70, C130037) |
| U4 | 1 | 2.5 V reference ±0.1 % | LM4040A25IDBZR (TI) | C9421 | US$ 2.07 / 3823 | https://jlcpcb.com/partdetail/TexasInstruments-LM4040A25IDBZR/C9421 | LM4040C25IDBZR (±0.5 %, C44215) widens the trip band to about ±0.6 % |
| R12, R13 | 2 | Crowbar divider 4.42 kΩ / 10.0 kΩ 0.1 % | thin film (MPN not verified) | | | | |
| Q1 | 1 | Crowbar MOSFET 30 V 1.9 mΩ | CSD17575Q3 (TI) | C529277 | US$ 1.06 / 6116 | https://jlcpcb.com/partdetail/TexasInstruments-CSD17575Q3/C529277 ; https://www.lcsc.com/datasheet/lcsc_datasheet_2005151136_Texas-Instruments-CSD17575Q3_C529277.pdf | CSD17575Q3T (C2865030, small reel) |
| Q2, Q4 | 2 | Latch NPN, EN pull-down | MMBT3904 (FOSAN) | C2926158 | US$ 0.008 / 35 935 | https://jlcpcb.com/partdetail/FOSAN-MMBT3904/C2926158 | |
| Q3 | 1 | Latch PNP | MMBT3906LT1G (onsemi) | C53444 | US$ 0.017 / 454 695 | https://jlcpcb.com/partdetail/onsemi-MMBT3906LT1G/C53444 | MMBT3906 (CJ, C2143) |
| U5 | 1 | eFuse for J_IF | **TPS259470ARPWR** (TI) | C3662799 | US$ 1.38 / 7651 | https://jlcpcb.com/partdetail/TexasInstruments-TPS259470ARPWR/C3662799 ; S8 | TPS259474LRPWR (C2864845, latch-off circuit breaker) |
| R14 | 1 | R_ILM 1.65 kΩ 1 % (2 A) | 0603WAF series | | | | 3.32 kΩ (1 A) |
| R15, R16 | 2 | OVLO divider 19.1 kΩ / 10.0 kΩ 1 % | 0603WAF series | | | | |
| C21 | 1 | dVdt 1.8 nF | CL10B182KB8NNNC (Samsung) | C154498 | **0 stock, not purchasable** | https://jlcpcb.com/partdetail/165840-CL10B182KB8NNNC/C154498 | any 1.8 nF X7R 0603 |
| C22 | 1 | ITIMER 4.7 nF | FCC0603B472K500CT (FOJAN) | C5137561 | US$ 0.005 / 30 258 | https://jlcpcb.com/partdetail/FOJAN-FCC0603B472K500CT/C5137561 | |
| FB1 | 1 | Ferrite 600 Ω @ 100 MHz, 2.9 A | BLM31KN601SN1L (Murata) | C668306 | US$ 0.53 / 3848 | https://jlcpcb.com/partdetail/MurataElectronics-BLM31KN601SN1L/C668306 | 0 Ω if drop is a problem |
| C23 | 1 | J_IF 22 µF 10 V X7R 1206 | GRM31CR71A226KE15L (Murata) | C91604 | US$ 0.13 / 21 320 | https://jlcpcb.com/partdetail/MurataElectronics-GRM31CR71A226KE15L/C91604 | |
| C24 | 1 | J_IF 100 nF | CL10B104KB8NNNC | C1591 | | | |

Rough cost of the actives at LCSC (1 piece): U1 59.60 + U2 1.39 + U3 0.83 + U4 2.07 + Q1 1.06 + U5 1.38 = US$ 66.33, of which U1 is 90 %. Buying U1 at around the ADI list price brings the active total near US$ 15. INFERENCE.

## 8. Layout notes

1. Follow S1 Figure 1: Cin, L1 and Cout on the same side as U1, connected on that layer; COPT1/COPT2 (0603, < 1 µF) right at each VIN/GND pin group, the 10 µF parts next to them; an unbroken ground plane on the layer just below; SW copper only as large as L1's pad needs; FB, RT, VC, SS small and shielded by ground from SW (VERIFIED S1 "Low EMI PCB Layout").
2. Exposed pads (pins 37-42) soldered, with a via field to inner and bottom ground planes; extend ground copper around U1 (S1). Use 2 oz outer copper (01 doc R-DER). Ask PCBWay for X-ray or at least an AOI check of the LQFN; their stencil should follow ADI's land pattern (package drawing link on S2).
3. FB divider, CPL, RC/CC/CF next to U1. Route the sense trace from the output capacitors (or JP1/JP2) as a separate trace, not along the power path.
4. Crowbar Q1 and the slow/fast OV taps sit **at the output capacitor bank**, Kelvin-connected, not at the far end of a trace. Q1's source goes to the power ground near Cout.
5. The 3V3_MAIN path to CN3 carries 10 A: polygon pour on two layers, or ≥ 6 mm on 2 oz outer copper (R-DER asks ≤ 20 °C rise; trace-width check UNVERIFIED). Keep CN3's three +3.3 V and its GND pins in one low-inductance loop with Cout.
6. Keep the 400 kHz hot loop and L1 away from J_IF and its lead. Place U5, FB1 and C23 next to J_IF.
7. Test points: TP across C7-C10 for the ripple probe (R-TP-01), TP on SS, PG, EN, FAULT; the 4-terminal shunt footprint of R-TP-03 in series with 3V3_MAIN.
8. Thermal: keep L1 and U1 apart enough that their heat spots do not overlap; no tall parts that block convection over U1.
9. Bus-dependent assembly: only R5 changes (182 kΩ for 24 V, 86.6 kΩ for 12 V). Silk-screen both values.

## 9. Plan B: TI LM61495 (if the 5.3 V rail goes to TI)

What changes, from S3 (VERIFIED unless marked):

- 3-36 V input (3.7 V to start), 10 A rating, RDS(on) 21/13 mΩ typ, high-side short-circuit limit 14-20 A, low-side 9.8-12.9 A.
- FB reference 1.000 V (0.99-1.01). RFBB = RFBT/(VOUT − 1): with RFBT = 100 kΩ → 43.5 kΩ → 43.2 kΩ gives 3.315 V. Trim: 3.20 V needs RFBB = 100/(3.2 − 1) = 45.5 kΩ and 3.37 V needs 100/2.37 = 42.2 kΩ, so RFBB = 42.2 kΩ + 5 kΩ trimmer (3214W-1-502E) → 1 + 100/42.2 = 3.370 V down to 1 + 100/47.2 = 3.119 V. INFERENCE.
- RT: 40.2 kΩ for 400 kHz (S3 example), or tie RT to VCC.
- **Soft-start fixed at 1.7-2.7 ms** (tSS). Inrush into 4.7 mF: 4.7 mF × 3.3 V × 0.9 / 2.2 ms = 6.3 A, plus 10 A load = 16.3 A, above the 14 A minimum high-side limit. S3 says hiccup is disabled during soft-start, so it would ride the current limit. INFERENCE: works, but not the controlled 5-20 ms ramp the brief asks for.
- RESET (PG) window 94 % / 112 % (110-114 %): its OV indication is at 3.63-3.76 V, above the 3.6 V target, so the same external tier 1/tier 2 OVP is needed.
- Thermal: θJA 21.6 °C/W on the EVM (S3). At 10 A from 24 V the IC loss is my estimate of about 2.4 W (conduction 100 A² × (0.137 × 28.6 mΩ + 0.863 × 17.8 mΩ) = 1.93 W at 100 °C RDS(on) from the S3 curve, plus about 0.4 W switching). That is a 52 °C rise → TJ about 102 °C at 50 °C ambient. INFERENCE.
- Spread spectrum: tie SPSP to GND to disable; SYNC/MODE high for FPWM (S3).
- Cost: US$ 5.40 at LCSC (127 in stock), US$ 3.685 at 1k from TI (S4, listing).

Plan C (12 V bus only): TPS56C215 (12 A, 4.5-17 V, adjustable soft-start, US$ 1.24 at LCSC; listing) or MPS MPM3685 (16 V, 15 A, differential remote sense; S7). Not designed here.

## 10. 12 V vs 24 V bus: what differs on this rail

| Item | 12 V bus | 24 V bus |
|---|---|---|
| Duty / tON | 0.275 / 687 ns | 0.137 / 344 ns |
| Inductor ripple (worst) | 2.81 A | 3.28 A |
| Output ripple (capacitive) | 4.3 mV | 5.1 mV |
| Cin RMS current at 10 A | 4.54 A | 3.56 A |
| Input ripple (14 µF eff.) | 0.37 V | 0.23 V |
| Bus current at 10 A out | 2.90 A | 1.49 A |
| Efficiency at 10 A / 4 A | 94.8 % / 95.5 % | 92.5 % / 90.5 % |
| Total loss at 10 A / 4 A | 1.81 W / 0.62 W | 2.68 W / 1.39 W |
| BOM change | R5 = 86.6 kΩ | R5 = 182 kΩ |
| Fault on a shorted high-side switch | 12 V on 3.3 V loads | 24 V on 3.3 V loads |
| Fuse F1 | 7 A fits | 7 A fits; a lower rating would open faster (UNVERIFIED) |

All rows INFERENCE from sections 5.1-5.10.

## 11. Verification before ordering and on the bench

1. LTspice (or vendor model) run: start-up at 0 A and 10 A with 0.5 mF and 4.7 mF external load, load step 5 A at 1 A/µs, Bode at 3 A and 10 A; check phase margin ≥ 45°.
2. Simulate the crowbar and latch: rail rise with a shorted high-side switch (bus through L1), confirm the rail stays below 4.6 V (FPGA absolute maximum per the 01 doc) and that the latch holds with 12 V and 24 V.
3. Bench (resistive loads first, R-TEST of the 01 doc): ripple at 0, 4 and 10 A by the Mean Well method; SS shape (monotonic, 5-20 ms); OV trip of both tiers with an external supply on the output (converter disabled); eFuse current limit and OVLO; thermal image at 10 A for 30 min.
4. Measure harness drop, then decide between trim compensation and remote sense.

## 12. Open items

- Real current on 3.3 V and on the interface lead (OD-1): sets ILIM of U5, the trim set-point and whether the 10 A sizing can be relaxed.
- The 5.3 V agent's family choice (section 3 table).
- Coordinator decisions on the three conflicts in section 0.
- Mouser/DigiKey stock and price for LT8648S (not checked).
- MPNs for 0.1 % resistors and a TVS for live-plug transients on 3.3 V (R-HP-01); a 3.3 V-standoff TVS was not verified here.
- Whether a 5 V housekeeping rail exists for U3/U4 (sequencer document).
- TSB43AA82 PLL/crystal frequencies versus 400 kHz harmonics.
- Overcurrent at 12-14 A (section 5.13).
