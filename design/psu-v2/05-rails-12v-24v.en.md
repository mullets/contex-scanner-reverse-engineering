# PSU v2 - 05: the 12 V and 24 V rails (24 V bus vs 12 V bus)

Versão em português (principal): [05-rails-12v-24v.md](05-rails-12v-24v.md)

Date: 5 Dec 2026. Scope: only the +12 V and +24 V rails of the custom low-voltage PCB (fabricated and assembled by PCBWay) that replaces the failed Mean Well PPQ-1003D. The 3.3 V and 5.3 V rails, connectors and the AC-DC choice are covered in other documents of this series.

## Resumo (pt-BR)

- **Recomendação: barramento de 24 V (Caso A).** O 24 V do motor sai do barramento por um eFuse (TPS26600) e o 12 V é gerado na placa por um buck síncrono (LM76003, 60 V/3,5 A) ajustado em ~12,6 V, seguido de um eFuse de 12 V (TPS259474A) com limite de corrente e corte por sobretensão.
- No Caso A o 12 V das câmeras fica regulado localmente e não "sente" os pulsos do motor nem a queda nos cabos; a corrente do barramento cai pela metade (cerca de 2,1 A de pico contra 4,2 A no Caso B).
- **Caso B (barramento de 12 V)** funciona, mas o 12V_CAM passa a depender do ajuste da fonte AC-DC (LRS-150-12 ajusta de 10,2 a 13,8 V, então é possível ficar em 12,0-13,0 V) e das quedas nos cabos; e a sobretensão da própria fonte (13,8-16,2 V) passa do limite das câmeras, por isso o eFuse com corte de sobretensão vira obrigatório.
- No Caso B o 24 V vem de um boost (LM51571). Um boost comum desligado entrega Vin - Vd (~12 V) na saída e não limita curto-circuito; a solução adotada é o mesmo eFuse TPS26600 na saída, que desconecta, limita corrente e bloqueia corrente reversa.
- Proteção contra motor travado ou ventilador em curto: disjuntor eletrônico de 1,2 A no 24 V e de 3,3 A no 12 V, com religamento automático; 2 x 470 µF + TVS SMBJ26A seguram a energia devolvida pelo motor.
- Todos os números de peças estão marcados VERIFIED / UNVERIFIED / INFERENCE; sufixos de encomenda (rolo) e alguns valores (Isat do indutor, limite de corrente do LM76003) ainda precisam ser conferidos antes do pedido à PCBWay.
- Atenção: o manual tem uma discrepância no 12 V (tabela diz +1/-0 V, a figura 3-1 diz ±0,5 V); o projeto mira ~12,5 V na carga, o que atende às duas leituras no caso típico.

---

## 0. Labels, sources and conventions

- **VERIFIED**: read by me on the cited page in this session.
- **UNVERIFIED**: not read on a primary page (or read only in a search snippet); must be checked before ordering.
- **INFERENCE**: my engineering reasoning or arithmetic from verified figures.
- Orderable suffixes (tape-and-reel codes such as `...R`, `-13`, `-E3/52`) are **UNVERIFIED** unless stated: the base device names below were seen on the pages cited; confirm the exact orderable code in each manufacturer's ordering addendum and in PCBWay's parts quote.
- Resistors are given as values only (generic 0603 thick film, tolerance stated); they are not MPNs.

Source list (all opened in this session):

| Id | Source | URL |
|---|---|---|
| M | Service manual text (local) | `/home/claude/agents/placa/man.txt`, sections 3.3, 3.4, 3.7 |
| R8, R9 | Earlier research in this repo | `/home/claude/repo/research/psu/08-load-requirements-and-ripple-measurement.md`, `09-replacement-options-brazil.md` |
| D1 | TI TPS2660x datasheet | https://www.ti.com/lit/ds/symlink/tps2660.pdf |
| D2 | TI TPS2663x datasheet | https://www.ti.com/lit/ds/symlink/tps2663.pdf |
| D3 | TI TPS25947 datasheet | https://www.ti.com/lit/ds/symlink/tps25947.pdf |
| D4 | ADI LTC4368 datasheet | https://www.analog.com/media/en/technical-documentation/data-sheets/LTC4368.pdf |
| D5 | MPS MP5921 datasheet (Mouser copy) | https://www.mouser.com/datasheet/2/277/MP5921-1839334.pdf |
| D6 | TI LM76002/LM76003 datasheet | https://www.ti.com/lit/ds/symlink/lm76003.pdf |
| D7 | TI LMR33630 datasheet | https://www.ti.com/lit/ds/symlink/lmr33630.pdf |
| D8 | ADI MAX17503 datasheet | https://www.analog.com/media/en/technical-documentation/data-sheets/MAX17503.pdf |
| D9 | Diodes AP64350 datasheet | https://www.diodes.com/assets/Datasheets/AP64350.pdf |
| D10 | MPS MP4572 product page (datasheet linked there) | https://www.monolithicpower.com/en/mp4572.html |
| D11 | TI LM5157/LM51571 datasheet | https://www.ti.com/lit/ds/symlink/lm5157.pdf |
| D12 | TI TPS55340 datasheet | https://www.ti.com/lit/ds/symlink/tps55340.pdf |
| D13 | ADI LT8362 datasheet | https://www.analog.com/media/en/technical-documentation/data-sheets/lt8362.pdf |
| D14 | TI TPS61378-Q1 datasheet | https://www.ti.com/lit/ds/symlink/tps61378-q1.pdf |
| D15 | Mean Well LRS-150 spec | https://www.meanwell.com/Upload/PDF/LRS-150/LRS-150-SPEC.PDF |
| D16 | Vishay SMBJ5.0A-SMBJ188A datasheet | https://www.vishay.com/docs/88392/smbj.pdf |
| D17 | Diodes PDS360 datasheet | https://www.diodes.com/datasheet/download/PDS360.pdf |
| D18 | Coilcraft XAL7070 datasheet (Mouser copy) and XAL7070-153 product page | https://www.mouser.com/datasheet/2/597/xal7070-270690.pdf ; https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xal/xal7070/xal7070-153/ |
| D19 | DigiKey GRM32ER71H106KA12L page | https://www.digikey.com/en/products/detail/murata-electronics/GRM32ER71H106KA12L/2548481 |
| D20 | DigiKey GRM32ER71E226KE15L page | https://www.digikey.com/en/products/detail/murata-electronics/GRM32ER71E226KE15L/2039040 |
| D21 | Mouser EEU-FC1V471 page | https://www.mouser.com/en/ProductDetail/Panasonic-Industry/EEU-FC1V471?qs=3olo1ghYtVTOKrCOZHCM7w%3D%3D |

Pages I tried and could not read: Littelfuse SMBJ asset link (404), Coilcraft and Murata guessed PDF links (404), direct `curl` downloads (blocked by the proxy). No fuse MPN was verified (see 6.4).

---

## 1. What the loads need

| Item | Value | Source / label |
|---|---|---|
| +12 V at SMPS CN2 pin 2 | +12 V +1/-0 V | M, section 3.3.2 table - VERIFIED |
| Same rail, label on Fig. 3-1 (SMPS test points) | "+12V±0.5" | M, Fig. 3-1 - VERIFIED (discrepancy with the table) |
| 12V_CAM on SUC board | +12 V +1/-0 V; feeds camera board and ATAC elevation motor | M, section 3.7.1 - VERIFIED |
| +12 V on LME J10 pin 5 | +12V+1/-0V | M, Fig. 3-2 - VERIFIED |
| +12 V users | LME and CBE/CBF boards, camera motor, fan, elevation motor via MDA | M, section 3.3.7 - VERIFIED |
| +24 V at CN2 pin 1 | +24 V ± 1 V; used only by the LME stepper motor driver | M, sections 3.3.2, 3.3.7 - VERIFIED |
| Fan | on LME J7, speed set by the LME from an NTC | M, section 3.4.9 - VERIFIED |
| LME board fuse | F1 T2.0AH/250V (which rail it protects is not stated) | M, section 3.4.6 - VERIFIED |
| PPQ-1003D ratings | CH3 12 V: 2 A rated, 0.2-3 A range; CH4 24 V: 0.3 A rated, 0-1 A range | R8 (Mean Well spec) - VERIFIED there, with that report's channel-mapping caveat |

Design targets used below (INFERENCE):

- **12 V rail**: 12.0-13.0 V at the load, 2 A continuous, 3 A peak. To also satisfy the stricter "±0.5 V" reading of Fig. 3-1 in the typical case, aim for about 12.4-12.5 V at the load. Worst-case window computed in each case below.
- **24 V rail**: 23.0-25.0 V at the load, 0.3 A continuous, 1 A peak; pulsed current and back-EMF from the stepper.
- The scanner's real per-rail current has not been measured yet (R8 lists it as an open test). All sizing below uses the PPQ-1003D ratings, which is conservative.

---

## 2. Bus candidates (the certified AC-DC unit)

Mean Well LRS-150 is used as the reference unit because its datasheet was opened; the same reasoning applies to other certified units with a trimmer.

| Item | LRS-150-12 | LRS-150-24 | Label |
|---|---|---|---|
| Adjust range | 10.2-13.8 V | 21.6-28.8 V | D15 - VERIFIED |
| Tolerance (incl. setup, line, load) | ±1.0 % | ±1.0 % | D15 - VERIFIED |
| Temperature coefficient | ±0.03 %/°C (0-50 °C) | same | D15 - VERIFIED |
| Over-voltage protection | 13.8-16.2 V, shuts down, re-power to recover | 28.8-33.6 V | D15 - VERIFIED |
| Overload | 110-140 % rated power, hiccup | same | D15 - VERIFIED |
| Ripple | 150 mVp-p | 200 mVp-p | D15 - VERIFIED |

**Can a typical 12 V unit be trimmed into 12.0-13.0 V at the load?** Yes: 12.0-13.0 V is inside the 10.2-13.8 V adjust range (VERIFIED range; INFERENCE conclusion). Budget for a 12.6 V setting:

- ±1 % tolerance: 12.6 × 0.01 = ±0.126 V
- temperature, 25 °C swing: 12.6 × 0.0003 × 25 = ±0.095 V
- bus at the board: 12.6 ± 0.22 V = 12.38-12.82 V (INFERENCE)

But the **OVP window of the 12 V unit (13.8-16.2 V) is above the camera rail's 13.0 V ceiling**, so a runaway AC-DC can put up to about 16 V on 12V_CAM before it shuts down. In Case B an over-voltage cut-off on the board is mandatory, not optional (INFERENCE from D15 and M).

The 24 V unit needs no such care: 24.0 V is well inside 21.6-28.8 V, and the ±1 V tolerance of the 24 V rail is wider than the unit's ±1 %.

---

## 3. Part comparisons

### 3.1 Protection stage (eFuse / OV / reverse / current limit)

| Part | Vin range / abs max | Reverse polarity | Reverse current | Current limit | OV | PG | Notes | Label |
|---|---|---|---|---|---|---|---|---|
| **TI TPS26600** (TPS2660x family) | 4.2-60 V; abs max -60 to 62 V (±70 V for 10 ms) | to -60 V, no external parts | blocks; reverse comparator about -10 mV | 0.1-2.23 A, I = 12 V / R(kΩ), ±5 % at 1 A; fast trip 1.87 × I + 15 mA in about 250 ns | adjustable cut-off (1.19 V ref, max setting 55 V) or 33 V default | PGOOD OR'd into FLT | RON 150 mΩ typ (up to 250 mΩ hot); HTSSOP-16 or VQFN-24; MODE pin selects circuit breaker / current limit, auto-retry / latch; IMON output | D1 - VERIFIED |
| TI TPS2663x (TPS26630/31 adjustable OV) | 4.5-60 V; 67 V abs | needs external N-FET on B_GATE | needs external N-FET | 0.6-6 A, I = 18 / R(kΩ), ±7 % | adjustable cut-off, 1.2 V ref | yes | RON 31 mΩ; power limit on some variants; more than the 24 V rail needs | D2 - VERIFIED |
| **TI TPS259474A / L** (TPS25947 family) | 2.7-23 V; 28 V abs | to -15 V (or VOUT - 21 V) | integrated back-to-back FETs | 0.5-6 A, R(Ω) = 3334 / I(A), ±10 % above 1 A; fast trip 2 × ILIM | adjustable OVLO, 1.20 V rising / 1.09 V falling, 1.2 µs | PG with adjustable PGTH | RON 28.2 mΩ typ, 45 mΩ max; 2 × 2 mm QFN-10; A = auto-retry 110 ms, L = latch; 474 = circuit breaker | D3 - VERIFIED |
| ADI LTC4368-1 / -2 | 2.5-60 V; protected -40 to 100 V | to -40 V | yes (-50 mV or -3 mV sense) | breaker at 50 mV / RSENSE, external sense resistor | OV/UV comparators, 500 mV | FAULT only | controller: needs two external N-FETs and a sense resistor | D4 - VERIFIED |
| MPS MP5921 | 4-16 V | - | - | up to 50 A | - | GOK | data-centre hot-swap power stage; wrong class for this job | D5 - VERIFIED; rejected (INFERENCE) |

Recommendation (INFERENCE):

- **24 V rail (both cases): TPS26600.** It covers 24 V with 60 V headroom, has integrated reverse-polarity and reverse-current blocking (stops motor back-EMF from back-feeding the bus), adjustable OV and UV, a 0.1-2.23 A limit that fits a 0.3 A / 1 A rail, and a circuit-breaker mode. Alternative: LTC4368-2 with external FETs (more parts) or TPS26630 with an external blocking FET.
- **12 V rail (both cases): TPS259474A.** Correct voltage class, 0.5-6 A limit, OVLO, PG, integrated reverse blocking, tiny package. Use the A (auto-retry) version; the L (latch) version is the alternative if a manual power cycle after a fault is preferred.
- An MPS, onsemi or Diodes eFuse in the right voltage class was not opened in this session, so none is offered here.

### 3.2 Buck 24 V to 12.6 V (Case A)

| Part | Vin (abs) | Iout | PG | EN | Other | Label |
|---|---|---|---|---|---|---|
| **TI LM76003** | 3.5-60 V (65 V abs) | 3.5 A | yes (open drain, 18 V max recommended) | precision, 1.204 V typ rising, 150 mV hysteresis | VFB 1.006 V typ (0.987-1.017); 300 kHz-2.2 MHz, 500 kHz if RT floats; internal 6.3 ms soft start; FPWM option; BIAS pin (tie to VOUT for 3.3-18 V); hiccup short protection; WQFN-30, 6 × 4 mm, RθJA 29.6 °C/W | D6 - VERIFIED |
| TI LMR33630 | 3.8-36 V | 3 A | yes | precision | 400 kHz / 1.4 / 2.1 MHz; output up to 24 V; HSOIC-8 or VQFN-12 | D7 - VERIFIED |
| ADI MAX17503 | 4.5-60 V (65 V abs) | 2.5 A | RESET (delayed power good) | EN/UVLO | internal compensation; FB ±1.1 %; 100 kHz-2.2 MHz; hiccup; TQFN-20 4 × 4 mm, θJA 33 °C/W | D8 - VERIFIED |
| Diodes AP64350 | 3.8-40 V | 3.5 A | **no PG pin** (pins: BST, VIN, EN, RT/CLK, FB, COMP, GND, SW) | precision | 0.8 V ±1 % ref; spread spectrum; SO-8EP | D9 - VERIFIED |
| MPS MP4572 | 4.5-60 V | 2 A | yes | yes | 0.8 V FB; QFN-12 2.5 × 3 mm; 0.45 ms internal soft start | D10 - VERIFIED |

Recommendation: **LM76003** (INFERENCE). It is the only candidate here with both 60 V input (large margin over the TVS clamp, see 4.1) and more than 3 A, plus PG and precision EN. LMR33630 is a good second choice only if the buck input is always behind an OV cut-off, because 36 V is too close to a 24 V-bus TVS clamp. MAX17503 is the alternative from a second vendor if 2.5 A is enough after the scanner's real 12 V current is measured. AP64350 lacks PG; MP4572 is 2 A.

### 3.3 Boost 12 V to 24 V (Case B)

| Part | Switch | Vin | Vout max | Disconnect | PG | Label |
|---|---|---|---|---|---|---|
| **TI LM51571** (LM5157 family) | integrated 50 V; peak limit 4.33-5.67 A (LM5157: 6.5-8.5 A); RDS(on) 45-90 mΩ | 2.9-45 V (BIAS) | 48 V | no (non-synchronous; supports SEPIC) | yes, FB < 90 % | D11 - VERIFIED |
| TI TPS55340 | 5 A, 40 V | 2.9-32 V | set by 40 V switch | no (non-synchronous) | not listed on page 1 | D12 - VERIFIED (page 1 only) |
| ADI LT8362 | 2 A, 60 V | 2.8-60 V | boost/SEPIC/inverting | no | not listed on page 1 | D13 - VERIFIED (page 1 only) |
| TI TPS61378-Q1 | synchronous, true load disconnect | 2.3-14 V | **18.5 V** | yes | yes | D14 - VERIFIED; cannot make 24 V, rejected |

Recommendation: **LM51571** (INFERENCE): its 4.33 A minimum limit leaves margin for 1 A at 24 V (see 5.2) while keeping inductor and diode stress lower than the 6.5 A LM5157; it has PGOOD, programmable UVLO/EN, soft start, FB-referred OVP (107-113 %) and selectable hiccup. TPS55340 is the alternative (5 A switch, 32 V input). LT8362's 2 A switch limits it to about 0.75 A at 24 V from 12 V (INFERENCE: (2 - 0.47) × 0.49 × 0.9). No MPS, onsemi or Diodes boost was opened in this session.

---

## 4. Case A - 24 V bus (recommended)

### 4.1 Block diagram

```
24 V bus (LRS-150-24 set to 24.4 V at the board)
  J_IN --F1--+--D1 SMBJ33CA (bidirectional TVS)--GND
             |
             +--> U1 TPS26600 (ILIM 1.2 A, OV 26.6 V, UV 20.1 V, breaker, auto-retry)
             |        --> C 2 x 470 uF + D3 SMBJ26A --> 24V_OUT (LME stepper)
             |
             +--> D2 PDS360 (reverse block) --> U2 LM76003 buck, 12.58 V, 500 kHz FPWM
                      PGOOD --> EN of U3
                  --> U3 TPS259474A (ILIM 3.33 A, OVLO 14.4 V, PG 11.6 V)
                      --> C 470 uF --> 12V_OUT (12V_CAM, LME, fan)
```

Why the TVS is bidirectional (INFERENCE): with a unidirectional TVS a reversed bus forward-biases it and blows the fuse. With SMBJ33CA the reversed bus (-24.4 V) is below its breakdown, U1 withstands -60 V (D1) and D2 blocks the buck branch (PDS360 60 V, D17), so nothing blows. Vishay states CA parts have the same characteristics in both directions (D16 - VERIFIED).

TVS coordination (D16 - VERIFIED values; INFERENCE coordination):

- SMBJ33CA: VWM 33 V (above 28.8 V, the highest the bus can be trimmed), VBR min 36.7 V, VC 53.3 V at 11.3 A.
- 53.3 V clamp is below U1's 62 V abs max (D1) and the LM76003's 65 V abs max (D6). It is above the LMR33630's 36 V operating limit (D7), which is why the LM76003 was chosen.

### 4.2 24 V branch: U1 TPS26600

- **Current limit.** Rail 0.3 A rated, 1 A peak (R8). Choose I(OL) = 1.2 A.
  - R(ILIM) = 12 / 1.2 = 10.0 kΩ (in the 5.36-120 kΩ allowed range; D1 Eq. 3 - VERIFIED formula).
  - Circuit-breaker threshold = 12 / 10.0 - 0.03 = 1.17 A (D1 Eq. 4).
  - Fast trip = 1.87 × 1.2 + 0.015 = 2.26 A, about 250 ns (D1).
  - MODE open: circuit breaker, FLT after about 4 ms, auto-retry 540 ms (TPS26600; D1 - VERIFIED).
- **OV / UV** with one string R1-R2-R3 (D1 Eqs. 10, 11; 1.19 V reference):
  - Choose R3 = 10.0 kΩ, R2 = 3.24 kΩ, R1 = 210 kΩ; total 223.24 kΩ.
  - V(OV) = 1.19 × 223.24 / 10.0 = 26.57 V (rail spec max 25 V, bus trim max 28.8 V).
  - V(UV) = 1.19 × 223.24 / (3.24 + 10.0) = 20.06 V.
  - String current at 24.4 V: 24.4 / 223.24 k = 109 µA, far above 20 × pin leakage (D1 design rule; INFERENCE that leakage is in the nA-µA range).
- **Start-up slew (dVdT).** dV/dt = 24.6 × 4.7 µA / C(dVdT) (D1 Eq. 1). Load = 2 × 470 µF on board plus the LME's own input capacitance (unknown; assume about 220 µF, INFERENCE), total about 1160 µF.
  - C(dVdT) = 220 nF gives 24.6 × 4.7e-6 / 220e-9 = 525 V/s, so 24.4 / 525 = 46 ms ramp.
  - Inrush = 1160 µF × 525 V/s = 0.61 A, below the 1.17 A breaker.
  - Cross-check: D1's own example (47 nF, about 10 ms to 23.9 V) gives 2460 V/s with the same formula; consistent.
  - Energy dissipated in U1 at start-up = ½ × 1160e-6 × 24.4² = 0.35 J over 46 ms (average 7.5 W). Check against D1's start-up thermal guidance before release - UNVERIFIED that this is inside its safe area; if not, raise C(dVdT) to 470 nF (about 100 ms).
- **Voltage at the load**: bus 24.4 V ± 1 % ± 0.75 % (temperature) = 23.97-24.83 V; minus U1 drop 0.3 A × 0.21 Ω = 0.06 V to 1 A × 0.25 Ω = 0.25 V; result 23.72-24.77 V, inside 23-25 V (INFERENCE).
- **Do not tie RTN to GND**: that disables reverse-polarity protection and can destroy the part; the PowerPAD goes to the RTN copper, not as the only RTN connection (D1 - VERIFIED). Copy the RTN connection exactly from D1's application circuit (detail UNVERIFIED here).
- FLT (open drain, 10-100 kΩ pull-up) drives a status LED and a test pad. SHDN (named in D1) can force the rail off from a jumper; check its polarity in D1 (UNVERIFIED).

### 4.3 Motor pulses and back-EMF on 24 V

- U1 blocks reverse current (D1 - VERIFIED), and the AC-DC output cannot sink current either (INFERENCE), so any energy the stepper returns goes into the local capacitors.
- Worst case assumed (INFERENCE; winding data unknown): 10 mH per phase, 1 A, both phases: E = 2 × ½ × 0.010 × 1² = 10 mJ.
  - With 470 µF from 24.4 V: V = √(24.4² + 2 × 0.010 / 470e-6) = √(595.4 + 42.6) = 25.26 V.
  - With 2 × 470 µF: V = √(595.4 + 21.3) = 24.83 V. **Use 2 × 470 µF** (EEU-FC1V471, 35 V; D21 - VERIFIED 470 µF, 35 V, 10 × 20 mm, 3000 h at 105 °C, AEC-Q200).
- Backstop clamp: **SMBJ26A** on 24V_OUT: VWM 26 V (above the 25 V rail maximum, so leakage is at most 1 µA), VBR 28.9-31.9 V, VC 42.1 V at 14.3 A (D16 - VERIFIED). At the low currents of a back-EMF event it clamps near VBR, below the capacitors' 35 V rating (INFERENCE). A carriage decelerating with significant mass could return more energy than computed; measure the rail during a fast stop on the bench.
- The capacitors also supply the chopper's pulsed current, so U1 sees an averaged current and does not trip on pulses (INFERENCE). Place them at the 24V_OUT connector.

### 4.4 12 V branch: D2 + U2 LM76003 + U3 TPS259474A

**D2 PDS360** (60 V, 3 A, VF 0.57 V typ at 3 A; POWERDI5; D17 - VERIFIED). At 1.12 A, VF is about 0.5 V (INFERENCE): 0.56 W. With RθJA 50-95 °C/W (D17, pad dependent) that is a 28-53 °C rise; use the large-pad layout (both pins connected, as D17 requires).

**U2 LM76003** (D6 - VERIFIED figures):

- PVIN = 24.4 - 0.5 = 23.9 V nominal; up to 28.3 V with the bus at its 28.8 V trim maximum.
- **Output voltage**: Vout = VFB × (1 + RFBT / RFBB). RFBB = 10.0 kΩ 0.1 %, RFBT = 115 kΩ 0.1 %:
  - nominal 1.006 × (1 + 11.5) = **12.575 V**
  - worst high: 1.017 × (1 + 115 × 1.001 / 9.99) = 12.74 V
  - worst low: 0.987 × (1 + 115 × 0.999 / 10.01) = 12.31 V
  - at the load, after U3 (2 A × 28-45 mΩ = 0.06-0.09 V) and harness (assume 0.05 V): **12.17-12.68 V worst case, about 12.47 V typical**, inside 12.0-13.0 V (INFERENCE). Typical also meets the "±0.5 V" reading.
- **Frequency**: RT floating gives 500 kHz (D6). D = 12.575 / 23.9 = 0.526; on-time 1.05 µs and off-time 0.95 µs, far above the 65 ns / 95 ns minimums (D6).
- **Mode**: SYNC/MODE high = forced PWM, constant frequency at light load (D6). Recommended so switching noise near the CCD stays at a fixed 500 kHz (INFERENCE). Tie it high through 100 kΩ to VCC (D6 advises not loading VCC; 33 µA is assumed acceptable - INFERENCE) or to 12V_OUT through a divider giving 3.3 V (SYNC abs max 5.5 V, D6).
- **EN/UVLO** (1.204 V rising, 150 mV hysteresis, D6): 140 kΩ over 10.0 kΩ gives start at 1.204 × 15 = 18.06 V and stop at 1.054 × 15 = 15.8 V.
- **BIAS** tied to VOUT (12.575 V is within the 3.3-18 V range TI recommends; D6) with 1 µF.
- **Soft start**: SS/TRK floating, internal 6.3 ms (D6).
- **PGOOD**: 100 kΩ pull-up to VOUT (12.6 V below the 18 V recommended maximum; D6). It drives U3's EN node.
- **Inductor** 15 µH, XAL7070-153MEC (15 µH, DCR 25.7 mΩ, 60 V; D18 product page - VERIFIED):
  - ΔI = (Vin - Vout) × D / (f × L)
  - at 23.9 V: (23.9 - 12.575) × 0.526 / (500e3 × 15e-6) = 0.79 A
  - at 28.3 V: (28.3 - 12.575) × 0.444 / 7.5 = 0.93 A
  - peak at 2 A: 2 + 0.47 = 2.47 A; at 3 A: 3.47 A.
  - Isat of the 15 µH value was not legible (the series table shows 12.8 A at 6.8 µH and 5.3 A at 22 µH; D18 - VERIFIED). An Isat of about 6-7 A is INFERENCE; confirm it exceeds the LM76003 current limit (limit value UNVERIFIED, not on the pages read).
  - Copper loss 2² × 0.0257 = 0.10 W.
- **Output capacitors**: 3 × GRM32ER71E226KE15L (22 µF ±10 %, 25 V, X7R, 1210; D20 - VERIFIED). Effective about 30 µF at 12.6 V after DC-bias derating (INFERENCE). Ripple = ΔI / (8 f C) = 0.93 / (8 × 500e3 × 30e-6) = 7.8 mV. Plus 1 × EEU-FC1V471 on 12V_OUT after U3 for fan and motor surges. The LM76003 has no COMP pin (internal compensation; D6 pin table). Check the output capacitance against TI's typical-application tables (D6 section 8.2, not read - UNVERIFIED).
- **Input capacitors**: 2 × GRM32ER71H106KA12L (10 µF, 50 V, X7R, 1210; D19 - VERIFIED; DigiKey marks it discontinued at DigiKey and lists Taiyo Yuden UMK325AB7106KM-T as a substitute, D19). RMS current = Iout × √(D(1-D)) = 2 × √(0.526 × 0.474) = 1.0 A, shared by two parts. Add a 100 µF / 50 V low-ESR electrolytic at J_IN to damp cable ringing (MPN not verified).
- **Thermal**: Pout = 12.575 × 2 = 25.2 W. Assume η about 94 % (INFERENCE; D6 shows 93 % at 2 A for 24 V to 5 V, and 12 V out is usually better). Loss = 25.2 × (1/0.94 - 1) = 1.6 W, about 1.5 W in the IC: 1.5 × 29.6 °C/W = +44 °C. Tj is about 94 °C at 50 °C ambient. Acceptable; use 4 layers and thermal vias in the pad.
- **Bus current**: Pin = 25.2 / 0.94 = 26.8 W; 26.8 / 23.9 = 1.12 A. With 0.3 A (typical) or 1 A (peak) on 24 V: **1.42 A typical, 2.12 A peak** from the 24 V unit.

**U3 TPS259474A** on 12V_OUT (D3 formulas - VERIFIED):

- ILIM 3.33 A: R(ILM) = 3334 / 3.3 = 1010 Ω, so use 1.00 kΩ, giving 3.33 A; fast trip 2 × 3.33 = 6.7 A. Circuit-breaker (474), auto-retry 110 ms (A suffix).
- **OVLO**: V = 1.20 × (R1 + R2) / R2. R1 = 110 kΩ, R2 = 10.0 kΩ gives 14.4 V rising; it re-enables below 1.09 × 12 = 13.08 V.
  - Why not 13.2 V (INFERENCE): the comparator hysteresis is 1.20 to 1.09 V, about 9 %. With a 13.2 V rising threshold the release point is 11.99 V, below the normal 12.6 V, so any brief spike would switch the rail off until the input fell, which in practice means a latch-off. 14.4 / 13.08 V keeps normal operation above the release point, still catches the gross faults (buck high-side short putting 24 V on the rail, AC-DC runaway in Case B), and the 13.0 V "+1 V" figure is a service tolerance, not an absolute limit of the camera parts (INFERENCE; camera-board absolute ratings unknown).
  - U3 IN abs max is 28 V (D3), so a 24.4 V buck short does not destroy U3.
- **EN/UVLO**: 80.6 kΩ over 10.0 kΩ gives 1.20 × 9.06 = 10.87 V on and 9.88 V off. U2 PGOOD (open drain) is wired to this node, so U3 turns on only after the buck is in regulation.
- **PG / PGTH**: 86.6 kΩ over 10.0 kΩ gives 1.20 × 9.66 = 11.59 V. PG drives an LED and a test pad.
- **dVdt**: load about 940 µF (470 µF here plus about 470 µF downstream, INFERENCE). For 0.5 A inrush: SR = 500 / 940 = 0.53 V/ms; C(dVdt) = 2000 / 0.53 = 3760 pF, so use 3.9 nF (ramp about 24 ms). No series resistor is needed below 10 nF (D3).
- Loss: 2² × 0.0282 = 0.11 W typ.

### 4.5 Case A fault behaviour

| Fault | What happens | Label |
|---|---|---|
| Stepper stalled | Chopper drivers regulate phase current, so supply current hardly rises; nothing trips | INFERENCE (LME driver IC not identified) |
| Stepper driver shorted | U1 fast trip at 2.26 A within about 250 ns; otherwise breaker at 1.17 A after about 4 ms; retries every 540 ms (duty below 1 %) | D1 figures VERIFIED; behaviour INFERENCE |
| Fan or 12 V motor shorted / stalled | U3 breaker at 3.33 A, fast trip 6.7 A, retry 110 ms; U2 cycle-by-cycle limit and hiccup as second layer | D3, D6 VERIFIED; INFERENCE |
| Buck high-side FET shorted | 24 V reaches U3 IN; OVLO opens at 14.4 V in about 1.2 µs | D3 VERIFIED; INFERENCE |
| AC-DC runs away to its OVP (up to 33.6 V) | U1 cuts 24V_OUT at 26.6 V; the buck keeps regulating (60 V part) | D15, D1, D6; INFERENCE |
| Bus reversed | U1 blocks (-60 V), D2 blocks the buck, bidirectional TVS does not conduct | D1, D17, D16; INFERENCE |

---

## 5. Case B - 12 V bus

### 5.1 Block diagram

```
12 V bus (LRS-150-12 trimmed to about 12.6 V at the load)
  J_IN --F1--+--D1 SMBJ15CA--GND
             +--> U1 TPS259474A (ILIM 5.0 A, OVLO 14.4 V, UV 10.9 V, PG 11.6 V) --> 12V_PROT
                    12V_PROT --> C 470 uF --> 12V_OUT (12V_CAM, LME, fan)
                    12V_PROT --> U2 LM51571 boost, 24.2 V, 435 kHz (UVLO node held low by U1 PG)
                                   --> D2 PDS360 --> Cout 4 x 10 uF
                                   --> U3 TPS26600 (ILIM 1.2 A, OV 26.6 V, UV 20.1 V; SHDN from U2 PGOOD)
                                   --> 2 x 470 uF + SMBJ26A --> 24V_OUT
```

TVS: SMBJ15CA, VWM 15 V (above 13.8 V, the 12 V unit's trim maximum), VBR min 16.7 V, VC 24.4 V at 24.6 A, below U1's 28 V abs max (D16, D3 - VERIFIED; INFERENCE coordination). A reversed bus (-12.6 V) is inside U1's -15 V capability (D3) and below the bidirectional TVS breakdown.

### 5.2 The plain-boost problem and how it is solved

A non-synchronous boost has a permanent DC path: input, inductor, diode, output. Consequences (INFERENCE, standard topology behaviour):

1. **Disabled is not off**: with the switch stopped, the output sits at Vin - VF, about 12.6 - 0.4 = 12.2 V. The LME stepper driver would see 12 V whenever the boost is "off" or starting.
2. **No short-circuit limit**: the switch current limit only limits current through the switch. A short at the output draws current through inductor and diode limited only by upstream protection.
3. **Uncontrolled inrush** into the output capacitors at power-up through the same path.

Options:

| Option | How | Verdict |
|---|---|---|
| Synchronous boost with true load disconnect | e.g. TPS61378-Q1 has "true load disconnect" | rejected: 18.5 V output maximum, 14 V input maximum (D14 - VERIFIED) |
| SEPIC | coupling capacitor blocks DC; LM5157 family supports SEPIC (D11) | works, but needs two inductors or a coupled inductor plus a coupling cap with high ripple current, and costs efficiency (INFERENCE) |
| Switch on the input | gate the boost input with an eFuse | removes the DC path when off, but the 24 V output then has no accurate current limit or reverse blocking |
| **Switch on the output (chosen)** | TPS26600 after the boost; SHDN held active until U2 PGOOD, and UV lockout at 20.1 V | disconnects when off (12.2 V is below its 20 V UV, so it stays off even without the PG gating), limits a short to 1.2 A / 2.26 A, blocks motor back-EMF from the boost, and is the **same block as Case A** |

### 5.3 U1 TPS259474A front end (12 V)

- ILIM 5.0 A: R = 3334 / 5 = 667 Ω, so use 665 Ω, giving 5.01 A. This covers 12 V load 2 A plus boost input 2.24 A at 1 A out (5.4), total 4.24 A peak; 2.67 A typical (2 A + 0.67 A).
- OVLO 14.4 V / release 13.08 V (110 kΩ / 10.0 kΩ, as in 4.4). Release 13.08 V is above the highest normal bus (12.82 V, section 2), so there is no false latch (INFERENCE).
- UVLO 10.87 V / 9.88 V (80.6 kΩ / 10.0 kΩ). PG 11.59 V (86.6 kΩ / 10.0 kΩ).
- dVdt 3.9 nF (load about 960 µF, inrush about 0.5 A; same arithmetic as 4.4).
- Loss: typical 2.67² × 0.0282 = 0.20 W; worst 4.24² × 0.045 = 0.81 W during peaks (needs copper; package RθJA was not read - UNVERIFIED).
- Voltage at the load: bus 12.38-12.82 V (section 2); minus U1 drop (0.08 V typ, 0.19 V at 4.24 A worst) and harnesses (assume 0.05 V in, 0.05 V out); result **12.04-12.64 V**. This is inside 12.0-13.0 V, but with only 40 mV margin at the low end, and the drop moves with motor current because the boost draws through the same path (INFERENCE).

### 5.4 U2 LM51571 boost (D11 figures - VERIFIED)

- **Output**: VREF 1.00 V (0.99-1.01). RFBT 232 kΩ / RFBB 10.0 kΩ, 0.1 %: 1 × (1 + 23.2) = **24.2 V**; worst case 23.91-24.49 V. After U3 (0.06-0.25 V): 23.66-24.43 V, inside 23-25 V.
- **Frequency**: RT 49.3 kΩ gives 440 kHz typ (D11 table). Use 49.9 kΩ, about 435 kHz (INFERENCE by interpolation: RT × f is about 21.7e9 at the two lower table points).
- **Duty** at the 12.0 V minimum input (VF 0.5 V): D = 1 - 12.0 / (24.2 + 0.5) = 0.514; Dmax is at least 90 % at low frequency (D11), so ample headroom.
- **Input current** at 1 A out, η 90 % (INFERENCE): 24.2 / 0.9 / 12.0 = 2.24 A. At 0.3 A: 0.67 A.
- **Inductor** 15 µH XAL7070-153MEC (same part as Case A): ΔI = Vin × D / (f L) = 12.0 × 0.514 / (435e3 × 15e-6) = 0.95 A.
  - Peak = 2.24 + 0.47 = 2.71 A, below the 4.33 A minimum limit.
  - Maximum output before limit: (4.33 - 0.47) × (1 - 0.514) × 0.9 = 1.69 A.
  - Inductor Isat should exceed the 5.67 A maximum limit for hard overloads; inferred about 6-7 A (UNVERIFIED, see 4.4).
- **Right-half-plane zero**: f(RHPZ) = Vout × (1 - D)² / (2π L Iout) = 24.2 × 0.236 / (2π × 15e-6 × 1) = 60.6 kHz. Keep loop crossover at or below 12 kHz (f(RHPZ) / 5). COMP network from TI's LM5157 quick-start calculator (named in D11; not opened).
- **Diode** D2 PDS360: 60 V and 3 A rated; average 1 A, peak 2.71 A; loss about 1 × 0.5 = 0.5 W at 1 A, 0.15 W at 0.3 A (D17; INFERENCE).
- **Switch**: RMS current ≈ Iin × √D = 2.24 × 0.717 = 1.61 A; conduction loss 1.61² × 0.09 = 0.23 W (90 mΩ max, D11).
- **Output capacitors**: ripple = Iout × D / (f C). For 100 mV (the PPQ 24 V ripple spec is 150 mVp-p, R8): C = 1 × 0.514 / (435e3 × 0.1) = 11.8 µF effective. Use 4 × GRM32ER71H106KA12L (about 16 µF effective at 24 V, INFERENCE), giving about 74 mV, plus the 2 × 470 µF after U3.
- **Soft start**: ISS 10 µA (D11). t ≈ CSS × VREF / ISS (INFERENCE form). 100 nF gives 10 ms.
- **UVLO/EN**: 1.5 V rising, 5 µA hysteresis current (D11). 60.4 kΩ over 10.0 kΩ from 12V_PROT gives start at 1.5 × 70.4 / 10 = 10.56 V; hysteresis about 5 µA × 60.4 kΩ = 0.30 V (INFERENCE). U1 PG (open drain) on this node holds the boost off until the 12 V front end is good.
- **MODE**: 62.0 kΩ to AGND: hiccup on, spread spectrum off (D11).
- **OVP**: FB at 107-113 % stops switching: 25.9-27.3 V (D11), so the boost stops if U3 opens under load.
- **PGOOD** (FB below 90 %, 21.8 V): abs max 18 V and sink limited to 1 mA above VBIAS (D11). Pull up to 12V_PROT through 100 kΩ, then to U3 SHDN (polarity check in D1 - UNVERIFIED).
- **BIAS** from 12V_PROT.

### 5.5 U3 TPS26600 on the boost output

Identical to 4.2: 10.0 kΩ ILIM (1.2 A), 210 kΩ / 3.24 kΩ / 10.0 kΩ OV-UV string (26.6 V / 20.1 V), 220 nF dVdT, MODE open, 2 × EEU-FC1V471 + SMBJ26A after it. Same back-EMF arithmetic (4.3).

### 5.6 Case B fault behaviour

| Fault | What happens | Label |
|---|---|---|
| Stepper driver shorted | U3 trips (1.17 A breaker / 2.26 A fast); boost goes to its OVP or hiccup and recovers | D1, D11; INFERENCE |
| Fan / 12 V motor shorted | U1 trips at 5 A; **the whole board, including 24 V, goes off** and retries every 110 ms | D3; INFERENCE |
| AC-DC runs away (13.8-16.2 V OVP band) | U1 OVLO opens at 14.4 V. Between 13.0 and 14.4 V the cameras are exposed; trimming discipline matters | D15, D3; INFERENCE |
| Bus reversed | U1 blocks to -15 V; bidirectional TVS idle | D3, D16; INFERENCE |

For better fault isolation in Case B, split U1 into two TPS259474A (one for 12V_OUT at 3.3 A, one for the boost input at 3.5 A). That costs one more part and still leaves 12V_CAM dependent on the bus trim.

---

## 6. BOMs

All values from sections 4-5. "Alt" = acceptable alternative. Passive tolerance and voltage as stated.

### 6.1 Case A (24 V bus) - recommended

| Ref | Function | MPN (base) | Alt | Key values | Label |
|---|---|---|---|---|---|
| U1 | 24 V eFuse | TI TPS26600 (PWP HTSSOP-16 or RHF VQFN-24) | ADI LTC4368-2 + 2 N-FETs + RSENSE; TI TPS26630 + blocking FET | RILIM 10.0 kΩ; R1/R2/R3 210 k / 3.24 k / 10.0 k; CdVdT 220 nF; MODE open | D1, D4, D2 VERIFIED |
| U2 | Buck | TI LM76003 (RNP WQFN-30) | ADI MAX17503 (2.5 A); TI LMR33630 (only behind OV cut-off) | RFBT 115 kΩ 0.1 %, RFBB 10.0 kΩ 0.1 %; EN 140 k / 10.0 k; RT open; SS open | D6, D8, D7 VERIFIED |
| U3 | 12 V eFuse | TI TPS259474A | TPS259474L (latch) | RILM 1.00 kΩ; OVLO 110 k / 10.0 k; EN 80.6 k / 10.0 k; PGTH 86.6 k / 10.0 k; CdVdt 3.9 nF | D3 VERIFIED |
| L1 | Buck inductor | Coilcraft XAL7070-153MEC (15 µH) | - | DCR 25.7 mΩ; Isat to confirm | D18 VERIFIED (Isat UNVERIFIED) |
| D1 | Bus TVS | Vishay SMBJ33CA (e.g. -E3/52 reel code) | - | VWM 33 V, VBR 36.7 V min, VC 53.3 V | D16 VERIFIED (reel code from Vishay's ordering pattern) |
| D2 | Buck reverse block | Diodes PDS360-13 | - | 60 V, 3 A, POWERDI5 | D17 VERIFIED |
| D3 | 24 V clamp | Vishay SMBJ26A | - | VWM 26 V, VBR 28.9-31.9 V | D16 VERIFIED |
| C 24V | Motor bulk | Panasonic EEU-FC1V471 × 2 | - | 470 µF 35 V | D21 VERIFIED |
| C 12V | 12 V bulk | Panasonic EEU-FC1V471 × 1 | - | 470 µF 35 V | D21 VERIFIED |
| Cin | Buck input | Murata GRM32ER71H106KA12L × 2 | Taiyo Yuden UMK325AB7106KM-T | 10 µF 50 V X7R 1210 | D19 VERIFIED |
| Cout | Buck output | Murata GRM32ER71E226KE15L × 3 | - | 22 µF 25 V X7R 1210 | D20 VERIFIED |
| C bulk in | Cable damping | 100 µF 50 V low-ESR electrolytic | - | - | MPN not verified |
| Misc | LM76003 support | 470 nF BOOT, 2.2 µF VCC, 1 µF BIAS (values from the pin table) | - | - | D6 VERIFIED |
| F1 | Backup fuse | SMD fuse, about 4 A, 32 V or higher | - | - | MPN not verified |

### 6.2 Case B (12 V bus)

| Ref | Function | MPN (base) | Alt | Key values | Label |
|---|---|---|---|---|---|
| U1 | 12 V front eFuse | TI TPS259474A | 2 × TPS259474A (split) | RILM 665 Ω; OVLO 110 k / 10.0 k; EN 80.6 k / 10.0 k; PGTH 86.6 k / 10.0 k; 3.9 nF | D3 VERIFIED |
| U2 | Boost | TI LM51571 (RTE WQFN-16) | TI TPS55340; TI LM5157 (6.5 A limit); ADI LT8362 if 24 V current is under about 0.7 A | RFBT 232 kΩ 0.1 %, RFBB 10.0 kΩ 0.1 %; RT 49.9 kΩ; CSS 100 nF; UVLO 60.4 k / 10.0 k; MODE 62.0 kΩ | D11, D12, D13 VERIFIED |
| U3 | 24 V output eFuse / disconnect | TI TPS26600 | as Case A | as Case A | D1 VERIFIED |
| L1 | Boost inductor | Coilcraft XAL7070-153MEC | - | 15 µH | D18 VERIFIED (Isat UNVERIFIED) |
| D2 | Boost rectifier | Diodes PDS360-13 | - | 60 V 3 A | D17 VERIFIED |
| D1 | Bus TVS | Vishay SMBJ15CA | - | VWM 15 V, VC 24.4 V | D16 VERIFIED |
| D3 | 24 V clamp | Vishay SMBJ26A | - | - | D16 VERIFIED |
| Cout boost | | Murata GRM32ER71H106KA12L × 4 | Taiyo Yuden UMK325AB7106KM-T | 10 µF 50 V | D19 VERIFIED |
| Cin boost | | Murata GRM32ER71E226KE15L × 2 | - | 22 µF 25 V | D20 VERIFIED |
| C bulk | 24 V × 2, 12 V × 1 | Panasonic EEU-FC1V471 | - | 470 µF 35 V | D21 VERIFIED |
| Misc | LM51571 support | VCC: 5 Ω in series with 1 µF (pin table) | - | - | D11 VERIFIED |
| F1 | Backup fuse | SMD fuse, about 7 A, 32 V or higher | - | - | MPN not verified |

### 6.3 Shared parts between the cases

TPS26600 block, TPS259474A, XAL7070-153MEC, PDS360, SMBJ26A, EEU-FC1V471 and both MLCCs are common to the two designs. Only the converter IC, the input TVS and the resistor values change (INFERENCE). That keeps the decision open late: a layout with both footprints is possible but not recommended (it adds untested paths).

### 6.4 Open items before ordering

- Orderable suffixes for TPS26600, TPS259474A, LM76003, LM51571 (UNVERIFIED).
- XAL7070-153 Isat; LM76003 high-side current limit (UNVERIFIED).
- Fuse MPN (none verified); the 100 µF / 50 V input electrolytic MPN.
- TPS2660 SHDN polarity, RTN wiring and start-up thermal limit from D1's application section.
- GRM32ER71H106KA12L lifecycle: DigiKey shows it discontinued there (D19, VERIFIED); a search snippet said Mouser lists it as scheduled for end of life (UNVERIFIED). Prefer the Taiyo Yuden substitute or whatever PCBWay stocks with the same rating.
- The LME stepper driver IC and the LME input capacitance (not in the manual pages read).

---

## 7. Layout notes (both cases)

1. **Input**: connector, fuse and TVS together at the board edge; TVS to ground with the shortest wide path. Bus electrolytic next to the TVS.
2. **TPS26600**: its RTN/PowerPAD copper is a separate local island tied to system ground only as D1's application circuit shows, not through a direct plane connection (D1 warning). Multiple vias from the PowerPAD into that island. RILIM and RIMON short and away from switch nodes (D1).
3. **TPS259474A**: 2 × 2 mm QFN; wide IN/OUT copper on two layers with via arrays for heat; RILM next to the pin.
4. **Buck hot loop** (Case A): Cin from PVIN to PGND as close as possible (D6 pin table insists on this); SW copper only as large as the inductor pad needs; FB divider at the FB pin, away from SW and L1; EP soldered with thermal vias into an inner ground plane.
5. **Boost hot loop** (Case B): switch SW pins, D2 and Cout form the high-di/dt loop; keep it minimal. The inductor input side is low di/dt. COMP and FB parts near AGND, which connects to PGND at one point.
6. **Ground**: 4 layers, 2 oz outer copper; one solid ground plane. Route 24 V motor return and 12V_CAM return so motor current does not flow under the 12V_CAM output path: separate output connector pins and a star point at the input connector (INFERENCE).
7. **Bulk capacitors** at the output connectors (they serve the cable and the load pulses); MLCCs at the converter.
8. **Test pads** on every rail, every PG/FLT and IMON; status LEDs on U1/U3 FLT/PG.
9. **PCBWay assembly**: QFN exposed pads need via-in-pad plugged/capped or vias just outside the pad, with a windowpane stencil aperture to avoid voids and float; request X-ray or AOI on U1-U3. Polarity marks on PDS360, SMBJ26A (unidirectional) and electrolytics; the CA TVS parts have no polarity (D16).

---

## 8. Which bus makes the two rails simpler and more robust

| Criterion | Case A, 24 V bus | Case B, 12 V bus |
|---|---|---|
| 12V_CAM accuracy | regulated on board: 12.17-12.68 V worst case at the load, independent of AC-DC trim and cable | set by AC-DC trimmer, ±1 % plus temperature plus cable and eFuse drop: 12.04-12.64 V, and it moves with motor current |
| Motor coupling into camera supply | motor pulses are on 24 V; the buck rejects them | boost input current shares the 12 V path with the cameras |
| Converter's natural behaviour | buck: 0 V when off, cycle-by-cycle limit and hiccup on shorts | boost: Vin - VF when off, no short-circuit limit; needs an extra disconnect |
| AC-DC failure exposure | runaway to 33.6 V is stopped at 26.6 V on 24 V; 12 V is unaffected | 12 V unit OVP band (13.8-16.2 V) is above the camera tolerance; relies on the 14.4 V OVLO |
| Bus current | 1.42 A typical, 2.12 A peak | 2.67 A typical, 4.24 A peak |
| Extra parts | Schottky D2 (0.56 W) | nothing extra, but the front-end eFuse carries everything |
| Fault isolation | 12 V and 24 V protected separately | a 12 V fault drops 24 V too, unless U1 is split |
| Converter dissipation | about 1.6 W at 2 A on 12 V | about 0.8 W at 0.3 A on 24 V (peak about 2.7 W at 1 A) |

**Recommendation: 24 V bus (Case A)** (INFERENCE). The camera rail, which has the tightest window (+1/-0 V, possibly ±0.5 V), is regulated locally and stays isolated from the motor and the cabling. The only rail taken straight from the bus is the one with the loosest tolerance (24 V ± 1 V). The buck is short-circuit tolerant by nature, the bus current halves, and every rail keeps its own protection. Case B is workable with the design in section 5, but it hands the camera-rail accuracy to a trimmer on the AC-DC unit and needs more protection logic to make the boost behave like a switched rail.

Not decided here: the 5.3 V and 3.3 V rails (10 A class) will also come from this bus; a 24 V to 5.3 V buck at 10 A runs at D of about 0.22, which is routine, so that side does not argue against 24 V (INFERENCE). Check it in the companion document.

---

## 9. Bench checks before the board goes into the scanner

1. Electronic load: 12V_OUT at 0.2 / 2 / 3 A, record voltage at the output connector; must stay 12.2-12.8 V.
2. 24V_OUT at 0.3 A and 1 A pulsed (1 kHz, 50 %); ripple under 150 mVp-p at 20 MHz bandwidth (Mean Well method, R8).
3. Short 24V_OUT and 12V_OUT (one at a time): confirm trip, retry period and case temperatures.
4. Hot-plug the bus with 1 m of cable: input overshoot below 40 V (Case A) or 20 V (Case B).
5. Reverse the bus briefly through a current-limited supply: no damage, fuse intact.
6. Back-EMF: in the scanner, capture 24V_OUT during the fastest carriage stop; it must stay under 26 V.
