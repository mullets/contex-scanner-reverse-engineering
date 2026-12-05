# 03 - 5.3 V / 10 A rail: converter selection and complete design

Versão em português (principal): [03-rail-5v3.md](03-rail-5v3.md)

## Resumo (pt-BR)

- Recomendação: controlador síncrono **ADI LTC3833** (TSSOP-20 com pad exposto, `LTC3833EFE#PBF`) com MOSFETs externos Infineon de 40 V, indutor Coilcraft XAL1010 de 3,3 µH e resistor shunt de 4 mΩ. O mesmo BOM serve para barramento de 24 V e de 12 V; só muda o divisor de UVLO no pino RUN.
- Por que ele: tem sensoriamento diferencial remoto de verdade (corrige até ±500 mV de queda no positivo e no terra), referência de ±0,67 % em temperatura (necessário para a janela de 5,2 a 5,3 V), soft-start por capacitor, RUN/PGOOD, OV interna em +7,5 % (≈5,64 V típico) e status PRODUCTION na ADI.
- Limitação importante: o LTC3833 só vai até **5,5 V** na saída e nos pinos SENSE. Por isso o ajuste fino fica assimétrico (≈5,00 a 5,44 V, nominal 5,25 V) e a queda até o conector precisa ficar abaixo de ~150 mV.
- Projeto: 354 kHz, ondulação de corrente de 3,5 A (24 V) e 2,5 A (12 V), limite de corrente mínimo ≈10,9 A, soft-start de 13 ms (22 nF), ripple calculado de 7 a 17 mVpp (meta 50 mVpp), eficiência estimada de 93 a 95 % a 10 A (≈3 W de perdas espalhadas por 4 peças) e ≈96 % a 5 A.
- Alternativas descartadas: LM61495 (soft-start fixo de 2,2 ms, OV de 110 a 114 %), TPSM63610 (só 8 A), LTM4641 (ótimo em proteção, mas BGA, ≈US$ 112 na LCSC e 88 % de eficiência), ISL8215M (obsoleto), SiC437 (28 V máx., pouca margem em 24 V), MPS MPM3519 (pré-lançamento).
- Pendências: confirmar no osciloscópio a compensação (valores calculados com ganho de corrente lido de gráfico), validar a margem de OV, e decidir se o OVP independente (TLV6700, opcional) desliga o conversor ou só sinaliza.

## How to read this file

- **VERIFIED**: read on the page or datasheet linked next to it (datasheets were read through a PDF-to-text extraction; section names are given instead of page numbers because the extraction lost page numbers).
- **UNVERIFIED**: not read in an opened source (memory, search snippet only, or general practice). Treat as a hypothesis.
- **INFERENCE**: my arithmetic or engineering judgement built on VERIFIED inputs. All calculations are shown.
- Distributor prices and stock are as observed on 5 Dec 2026 (JLCPCB/LCSC catalogue via its parts search). They change daily.
- Internal context comes from `research/psu/README.md` and `research/psu/08-load-requirements-and-ripple-measurement.md` in this repository.

## 1. Requirements and derived targets

| Requirement | Value used in this design | Status / origin |
|---|---|---|
| Output | 5.3 V, tolerance +0/-0.1 V at the board | Service manual figure, recorded in `research/psu/README.md` (VERIFIED in repo) |
| Set point chosen | **5.25 V** (centre of the 5.2-5.3 V window) | INFERENCE |
| Trim | about ±5 % wanted; achievable 5.00-5.44 V (see 4.8) | INFERENCE (limited by LTC3833 5.5 V max) |
| Load | 10 A ceiling, 3-6 A expected | Task brief |
| Input | 24 V or 12 V bus from certified AC-DC; design range 21.6-26.4 V and 10.8-13.2 V (±10 %) | INFERENCE (±10 % is my margin) |
| Start-up | monotonic, 5-20 ms; FPGAs need monotonic rise within 100 ms | `research/psu/08-...md` (VERIFIED in repo) |
| OVP | below about 5.75 V. Original PSU OVP was 5.75-6.75 V, latching | `research/psu/README.md` (VERIFIED in repo) |
| Ripple | ≤ 50 mVpp, 20 MHz BW | Task brief; measurement method in report 08 |
| 386EX supply range | 4.5-5.5 V | `research/psu/08-...md` (VERIFIED in repo) |

## 2. Candidate comparison

### 2.1 Table

| Part | Type | VIN range | IOUT | Package / assembly | External parts (approx.) | EN / PG / SS / OVP | Remote sense | Thermal note | Price and stock (LCSC/JLCPCB, qty 1) | Lifecycle | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **ADI LTC3833** [S1, S2] | Controller, ext. N-FETs | 4.5-38 V (VERIFIED S1) | set by FETs | TSSOP-20 with exposed pad (FE) or 3x4 mm QFN-20 (VERIFIED S1). FE leads visible; EP needs reflow | ~30 | RUN 1.2 V threshold; PGOOD ±7.5 %; SS cap with 1 µA; OV at +7.5 % turns BG on (VERIFIED S1) | **Differential, ±500 mV correction** (VERIFIED S1) | Losses spread over 2 FETs, inductor, shunt | `LTC3833EFE#PBF` $5.14, LCSC own stock 0, 2,145 from other suppliers with 51-53 business days; `LTC3833IFE#PBF` $13.18, 10 in stock [D1] (VERIFIED) | PRODUCTION, all 8 order codes; die-revision PCN Jan 2026 [S2] (VERIFIED) | **Recommended** |
| TI LM61495 [S5] | Monolithic 10 A | 3-36 V, 42 V transient (VERIFIED S5) | 10 A | VQFN-HR 4.5x3.5 mm (RPH), reflow, fine-pitch; X-ray advisable (INFERENCE) | ~8 | EN; RESET (PG) 92-96.5 %; **soft-start fixed, tSS 1.7-2.7 ms**; OV via RESET 110-114 % of FB shuts switching (VERIFIED S5) | No | EVM RθJA 21.6 °C/W (VERIFIED S5); all loss in one 16 mm² package | `LM61495RPHR` $5.40, 127 in stock [D2] (VERIFIED) | ACTIVE [S5] (VERIFIED) | Rejected: SS below 5 ms, OV up to 5.99 V at 5.25 V, no sense |
| TI LM25145 [S6] | Controller, ext. FETs, voltage mode | 6-42 V (VERIFIED S6) | set by FETs | VQFN-20 3.5x4.5 mm, wettable flanks (VERIFIED S6) | ~32 | EN; PGOOD 92 % / 108 %; SS 10 µA adjustable; 0.8 V ±1 % ref; no output OV shutdown found in the text read (VERIFIED S6) | No (single-ended via divider only) | Same as LTC3833 | `LM25145RGYR` $4.68, 100 in stock [D3] (VERIFIED) | ACTIVE [S6] (VERIFIED) | Runner-up: needs Type III compensation, ±1 % ref |
| ADI LTM4641 [S3, S4] | µModule 10 A, with crowbar/OV drivers | 4-38 V (4.5 V start) (VERIFIED S3/S4) | 10 A DC, 12 A peak | 15x15x5 mm BGA-144, **X-ray required** (INFERENCE) | ~15 | RUN, PGOOD, SS/track, programmable latching OV (default 11 % above nominal), crowbar MOSFET driver (VERIFIED S3) | **Differential** (VERIFIED S4) | 88 % at 5 V/10 A from 24 V, i.e. ~6.8 W in the module; still-air derating at 24 V→6 V starts near 50-60 °C (VERIFIED S3 efficiency table; derating INFERENCE from extracted curve) | `LTM4641IY#PBF` $112.50, 10 in stock; `LTM4641EY#PBF` $47.89, 0 stock [D4]; ADI 1k list from $38.65 [S4] (VERIFIED) | Not stated on the page read; original demo board marked obsolete [S4] (UNVERIFIED for the part) | Rejected: cost, BGA, heat |
| Vishay SiC437 [S9] | Monolithic 12 A | 3-28 V (VERIFIED S9) | 12 A | PowerPAK MLP44-24L 4x4 mm, reflow (VERIFIED S9 / D5) | ~12 | Status indication (PG), adjustable SS, tracking per D5 listing attributes (VERIFIED as listed); EN not checked, datasheet not opened | No | 12 A in 16 mm² | `SIC437AED-T1-GE3` $1.87, 4,739 in stock [D5] (VERIFIED) | Listed on Vishay site [S9]; status field not shown (UNVERIFIED) | Rejected for 24 V (only 4 V margin to 28 V); acceptable for a 12 V-only build |
| TI TPSM63610 [S7] | Module | 3-36 V (VERIFIED S7) | **8 A** (10 A peak) | B3QFN 7.5x6.5 mm | ~6 | Precision EN, PGOOD (VERIFIED S7) | No | EVM θJA 18.2 °C/W (VERIFIED S7) | not checked | ACTIVE (VERIFIED S7) | Rejected: 8 A < 10 A ceiling (would cover the 3-6 A real load) |
| Renesas ISL8215M [S8] | Module 15 A | 7-42 V (VERIFIED S8) | 15 A | HDA 19x13x5.3 mm | few | EN, PG, programmable SS, OV (VERIFIED S8) | No | n/a | not checked | **Obsolete, not recommended for new designs** (VERIFIED S8) | Rejected |
| MPS MPM3519 [S10] | Module 10 A | 3.3-36 V (VERIFIED S10) | 10 A (12 A peak) | ECLGA-29 7x7 mm, X-ray (INFERENCE) | few | not read | not read | n/a | not checked | **PRE-RELEASE** (VERIFIED S10) | Rejected: not released |
| TI LM25148 [S11] | Controller | 3.5-42 V (VERIFIED S11) | set by FETs | VQFN-24 | ~28 | Internal 3 ms soft-start ramp (VERIFIED S11) | No | - | not checked | ACTIVE (VERIFIED S11) | Rejected: soft-start below 5 ms |

Mouser/Digi-Key: a web search returned Digi-Key listing `LTC3833EFE#PBF` with 643 in stock at about $9 (qty 1) and Mouser with 72 in stock (UNVERIFIED: search excerpts only, pages not opened). PCBWay can buy from those distributors according to the task brief; the PCBWay parts-library price was not checked (UNVERIFIED).

### 2.2 24 V versus 12 V bus, for the candidates

- Every candidate except SiC437 accepts both buses with margin (INFERENCE from the VIN ranges above).
- At 24 V the top switch sees higher transition losses; the LTC3833 datasheet notes that above 20 V a higher-RDS(on), lower-Miller-capacitance top FET can be more efficient (VERIFIED S1, "Power MOSFET Selection"). This is why the design uses a small top FET and a large bottom FET.
- At 12 V the input current doubles (about 4.7 A DC at full load versus 2.35 A at 24 V, INFERENCE from 53 W / 0.94 / VIN), and the input-capacitor RMS current is near its maximum (VIN close to 2 x VOUT, see 4.7).

## 3. Recommendation

**ADI LTC3833 controller, TSSOP-20 FE package, with external 40 V N-MOSFETs.**

Reasons (all against the requirements in section 1):
1. **Accuracy for a 100 mV window.** Regulated differential feedback is 0.5985-0.6015 V at 25 °C and 0.594-0.606 V over line, load, common mode and 0-85 °C (VERIFIED S1, Electrical Characteristics). After a trim at 25 °C, the worst drift is about ±1 % (see 4.8). The ±1 % TI references would need the same trim but start wider.
2. **True remote sense** of both output and return (VERIFIED S1, "Output Voltage Programming and Differential Output Sensing"). With 10 A in the return path, ground drop matters as much as the positive drop.
3. **Required control pins**: RUN with 1.2 V precision threshold, PGOOD (low during soft-start, UVLO and RUN low), capacitor soft-start (VERIFIED S1).
4. **Built-in OV at +7.5 %** of the set point: top FET off, bottom FET on until OV clears (VERIFIED S1, "Fault Conditions"). At 5.25 V that is 5.64 V typical.
5. **Cool running**: losses split over four parts; EXTVCC can be fed from the 5.25 V output, which the datasheet lists as the highest-efficiency connection (VERIFIED S1, "INTVCC Regulator and EXTVCC Power").
6. **Assembly**: TSSOP leads are inspectable without X-ray; only the exposed pad (SGND) is hidden (INFERENCE). PRODUCTION status (VERIFIED S2).

**Known limitations (must be respected):**
- Output range 0.6-5.5 V; the datasheet states that "the maximum differential output voltage is 5.5V" (VERIFIED S1). SENSE+/SENSE- common-mode range is -0.5 to 5.5 V (VERIFIED S1). Since the shunt sits at the output, the **local** output (set point + connector drop correction) must stay ≤ 5.5 V. With 5.25 V set, the remote-sense correction budget is ≈ 0.2 V; keep the board drop ≤ 150 mV (INFERENCE).
- OV threshold tolerance is 5-10 % (VERIFIED S1, PGOOD upper threshold table), so OV can be anywhere from 5.51 to 5.78 V at a 5.25 V set point (INFERENCE). Typical 5.64 V meets "below about 5.75 V"; the worst case is 30 mV above.
- The OV comparator uses the same feedback divider. If the remote sense line opens, both regulation and OV are lost unless fallback resistors are fitted (section 4.11).
- Abs. max on VOUT/SENSE pins is 6 V, EXTVCC 6 V, VIN 40 V (VERIFIED S1).

Runner-up: TI LM25145 (no 5.5 V ceiling, 10 µA soft-start, but voltage-mode Type III compensation, ±1 % reference, no remote ground sense).

## 4. Design calculations (LTC3833)

Equations are from the LTC3833 datasheet Applications Information [S1] unless stated. Arithmetic is mine (INFERENCE).

### 4.1 Operating points

| Bus | VIN min / nom / max | Duty D = VOUT/VIN (5.3 V used for worst case) |
|---|---|---|
| 24 V | 21.6 / 24 / 26.4 V | 0.245 / 0.221 / 0.201 |
| 12 V | 10.8 / 12 / 13.2 V | 0.491 / 0.442 / 0.402 |

### 4.2 Switching frequency

RT [kΩ] = 41550 / f [kHz] - 2.2 (VERIFIED S1). Target 350 kHz to keep the 24 V transition loss low:
41550 / 350 - 2.2 = 116.5 kΩ → **RT = 115 kΩ** (the same value the datasheet design example picks).
Actual: f = 41550 / (115 + 2.2) = **354.5 kHz** (±10 % untrimmed, VERIFIED S1).

Minimum on-time check (worst case 26.4 V): tON = D/f = 0.201 / 354.5 kHz = **566 ns** ≫ 20 ns minimum (VERIFIED S1 limit). Minimum off-time at 10.8 V: (1 - 0.491)/354.5 kHz = 1.44 µs ≫ 90 ns (VERIFIED S1 limit). Ideal dropout: VIN(min) ≈ 5.3 / (1 - 90 ns x 354.5 kHz) = 5.3 / 0.968 = 5.47 V (INFERENCE, ignores IR drops).

### 4.3 Inductor

L = VOUT / (f · ΔIL(max)) · (1 - VOUT/VIN(max)), with ΔIL = 0.4 · IOUT(max) as starting point (VERIFIED S1).
For 24 V: L = 5.3 / (354.5k x 4 A) x (1 - 5.3/26.4) = 3.738 µH x 0.799 = 2.99 µH → **L = 3.3 µH**.

Resulting ripple ΔIL = VOUT/(f·L) · (1 - D) with VOUT/(f·L) = 5.3/(354.5k x 3.3 µ) = 4.531 A:

| VIN | 10.8 | 12 | 13.2 | 21.6 | 24 | 26.4 V |
|---|---|---|---|---|---|---|
| ΔIL (A p-p) | 2.31 | 2.53 | 2.71 | 3.42 | 3.53 | 3.62 |

One inductor serves both buses (35 % of 10 A at 24 V, 25 % at 12 V).

Peak current at the highest current limit (section 4.4): 15.25 A valley + 3.62 A = **18.9 A**. Required: Isat > 19 A, Irms > 10 A, low DCR.

Chosen: **Coilcraft XAL1010-332MED**: 3.3 µH ±20 %, Isat 27.4 A, Irated 18.2 A, DCR 4.1 mΩ (VERIFIED D6, LCSC listing). XAL1010-332MEB/MEC show DCR 3.7 mΩ with the same ratings but zero LCSC stock (VERIFIED D6). Alternative: Vishay **IHLP5050FDER3R3M01**, 3.3 µH, Isat 35 A, 18 A, DCR 6.8 mΩ (VERIFIED D7), about 0.3 W more copper loss at 10 A (INFERENCE).

### 4.4 Current sensing and current limit

Shunt sensing on the output side of the inductor (more accurate limit than DCR, VERIFIED S1). VRNG tied to INTVCC gives VSENSE(MAX) = 50 mV typical (VERIFIED S1, VRNG pin description). The electrical table row next to the VRNG = 2 V and 0 V rows gives 39 / 50 / 61 mV min/typ/max; its condition label was lost in extraction, and I take it to be the VRNG = INTVCC row (INFERENCE).

RSENSE = VSENSE(MAX) / (IOUT(MAX) - ΔIL/2) (VERIFIED S1). Using the **minimum** 39 mV and the 12 V worst case: 39 mV / (10 A - 1.15 A) = 4.4 mΩ → **RSENSE = 4 mΩ, 1 %, 2512**.

Valley-mode output limit = VSENSE/RSENSE + ΔIL/2 (INFERENCE from the datasheet's valley-current description):

| Case | Valley limit | + ΔIL/2 | Output current limit |
|---|---|---|---|
| Min, 10.8 V | 39/4 = 9.75 A | 1.15 A | **10.9 A** (> 10 A, ≈9 % margin) |
| Min, 24 V | 9.75 A | 1.77 A | 11.5 A |
| Typ, 24 V | 12.5 A | 1.77 A | 14.3 A |
| Max, 26.4 V | 61/4 = 15.25 A | 1.81 A | 17.1 A (peak 18.9 A) |

Sense ripple ΔVSENSE = ΔIL x 4 mΩ = 14.1 mV (24 V), 10.1 mV (12 V), 9.2 mV (10.8 V). The datasheet recommends ≥ 10 mV (VERIFIED S1); 10.8 V is marginally below, acceptable (INFERENCE).
Shunt dissipation: (10² + 3.62²/12) x 4 mΩ = **0.40 W** → 2 W part.
Sense filter: 2 x 10 Ω + 1000 pF near the pins, the datasheet's typical values (VERIFIED S1).
Foldback reduces the limit to about one quarter when the output collapses; it is disabled during soft-start (VERIFIED S1).

### 4.5 MOSFETs and loss budget

Gate drive is INTVCC ≈ 5.3 V, so logic-level FETs; most logic-level FETs stop at 30 V BVDSS (VERIFIED S1). For a 24 V bus I use 40 V parts (INFERENCE: 26.4 V plus ringing leaves a 30 V part with little margin).

| Position | Part | Data (LCSC listing, VERIFIED D8/D9) | Why |
|---|---|---|---|
| Top (MT) | **Infineon BSC093N04LSG** | 40 V, 9.3 mΩ @10 V, Qg 24 nC @10 V, Crss 16 pF, TDSON-8 5x6 | Low Qg/Crss for 24 V switching; the datasheet's 5.5 V/2 MHz example uses BSC093N04LS (VERIFIED S1) |
| Bottom (MB) | **Infineon BSC027N04LSG** | 40 V, 2.7 mΩ @10 V, Qg 85 nC @10 V, TDSON-8 5x6 | Conducts 78 % of the time at 24 V |

RDS(on) at 4.5 V gate and hot are not taken from the FET datasheets (not opened); I assume 15 mΩ (top) and 4.5 mΩ (bottom) at TJ ≈ 100 °C (UNVERIFIED, check the Infineon datasheets linked from D8/D9).

Loss estimate at 10 A, 5.3 V (INFERENCE; transition time 15 ns total assumed, UNVERIFIED):

| Loss | 24 V bus | 12 V bus |
|---|---|---|
| Top conduction D·I²·R | 0.221 x 100 x 0.015 = 0.33 W | 0.442 x 100 x 0.015 = 0.66 W |
| Top transition ½·VIN·I·t·f | 0.5 x 24 x 10 x 15 n x 354.5 k = 0.64 W | 0.32 W |
| Bottom conduction (1-D)·I²·R | 0.779 x 100 x 0.0045 = 0.35 W | 0.25 W |
| Bottom body diode (2 x 20 ns dead time, 0.8 V) | 0.11 W | 0.11 W |
| Inductor DCR (4.1 mΩ x 1.3 hot) + core (0.2 W assumed) | 0.54 + 0.2 = 0.74 W | 0.74 W |
| Shunt | 0.40 W | 0.40 W |
| Gate drive from EXTVCC: (≈12 + 42 nC) x 354.5 k x 5.3 V | 0.10 W | 0.10 W |
| Copper, connectors (≈3 mΩ) | 0.30 W | 0.30 W |
| **Total** | **≈3.0 W → η ≈ 94.6 %** | **≈2.9 W → η ≈ 94.7 %** |

At 5 A (24 V) the same method gives ≈1.1 W, η ≈ 96 %. The largest single dissipation is the top FET at ≈1 W; with θJA ≈ 40 °C/W (the value the datasheet example assumes for 5x6 FETs, VERIFIED S1) that is ≈40 °C rise. Runs without forced air at the expected 3-6 A (INFERENCE). Gate charge at 5 V is taken as half the 10 V figure (INFERENCE).

For a **12 V-only** build, the top FET may be a second BSC027N04LSG: conduction then dominates and drops to ≈0.15 W (INFERENCE).

### 4.6 Output capacitors and ripple

ΔVOUT ≤ ΔIL · (ESR + 1/(8·f·COUT)) (VERIFIED S1).

Bank: **4 x Murata GRM32ER71A476KE15L** (47 µF, 10 V, X7R, 1210, VERIFIED D10) + **1 x 330 µF / 10 V aluminium polymer, ESR 16 mΩ, 3.1 A** (VERIFIED D11) + footprint for a second polymer (DNP). Effective ceramic capacitance at 5.25 V assumed 50 % of nominal = 94 µF (UNVERIFIED: no DC-bias curve was opened).

Worst case 26.4 V, ΔIL = 3.62 A:
- Ceramics only: 3.62 x (0.001 + 1/(8 x 354.5k x 94 µ)) = 3.62 x (0.001 + 0.00375) = **17.2 mV p-p**.
- With the polymer (424 µF total): 3.62 x (0.001 + 0.00083) = **6.6 mV p-p**.
Both are well under 50 mVpp; the remaining budget covers switching spikes and probe pickup (INFERENCE). Measure as in report 08 (20 MHz, short ground, 0.1 µF + 47 µF at the probe point).

Load step (5 A, crossover 25 kHz from 4.13): ΔV ≈ ΔI / (2π·fc·COUT) = 5 / (2π x 25k x 424 µ) = **75 mV** (INFERENCE). That is 1.4 %, inside the ±7.5 % PGOOD window. Downstream boards add their own decoupling, which reduces it further.

### 4.7 Input capacitors

IRMS ≈ IOUT · (VOUT/VIN) · √(VIN/VOUT - 1), maximum IOUT/2 at VIN = 2·VOUT (VERIFIED S1).
- 24 V: 10 x 0.221 x √(3.528) = **4.15 A**; 12 V: **4.97 A**; 10.8 V: 5.0 A.

Bank: **4 x Murata GRM32ER71H106KA12L** (10 µF, 50 V, X7R, 1210, VERIFIED D12) placed at the top-FET drain / bottom-FET source loop, plus **1 x Panasonic EEHZA1H101P** (100 µF, 50 V hybrid polymer, 28 mΩ, VERIFIED D13) for bus damping. The LCSC listing gives its ripple rating as 300 mA at 100 Hz, which looks like a low-frequency figure; check the Panasonic datasheet for the 100 kHz rating (UNVERIFIED). The ceramics carry most of the RMS current (INFERENCE: roughly 1.0-1.3 A each).

Input ripple with effective ceramic capacitance ≈16 µF at 24 V (assumed 40 %, UNVERIFIED): ΔVIN ≈ I·D·(1-D)/(f·C) = 10 x 0.221 x 0.779 / (354.5k x 16 µ) = **0.30 V p-p** (INFERENCE). At 12 V (≈28 µF effective): 0.25 V p-p.

### 4.8 Feedback divider, trim and accuracy budget

VOUT = 0.6 V · (1 + RFB2/RFB1), divider placed near VOSNS+/VOSNS- (VERIFIED S1).
- RFB2 (top) = **80.6 kΩ 0.1 %** (Yageo RT0603BRD0780K6L, VERIFIED D14).
- RFB1 (bottom) = **10.0 kΩ 0.1 %** (Yageo RT0603BRD0710KL, VERIFIED D15) **in series with a 1 kΩ trimmer** wired as a rheostat (Bourns 3314J-1-102E, 1 kΩ cermet SMD, VERIFIED as a Digi-Key/Mouser listing excerpt [D16]; page not opened).

| Trimmer | RFB1 total | VOUT |
|---|---|---|
| 0 Ω | 10.0 k | 0.6 x (1 + 8.06) = **5.436 V** |
| 400 Ω (nominal) | 10.4 k | 0.6 x (1 + 7.75) = **5.250 V** |
| 1.0 kΩ | 11.0 k | 0.6 x (1 + 7.327) = **4.996 V** |
| 1.2 kΩ (pot +20 %) | 11.2 k | 4.918 V |

Trim range ≈ **-4.8 % / +3.5 %** around 5.25 V. The upper end is deliberately capped by the fixed 10.0 kΩ so the trim cannot reach the 5.5 V ceiling or the OV threshold. The trimmer is in the **bottom** leg so that an open wiper fails low (INFERENCE: wiper tied to one end; if it lifts, the full 1 kΩ is in circuit and VOUT goes to 5.0 V).

Divider current 5.25 / 91 kΩ = 58 µA ≫ VOSNS+ bias (±25 nA max, VERIFIED S1): error 25 nA x 9.2 kΩ = 0.2 mV (0.04 %, INFERENCE). VOSNS- sources 35 µA (VERIFIED S1); it flows in the sense return, not the divider.

Accuracy after trim at 25 °C (INFERENCE):
- Reference drift 0-85 °C: from 0.6 to 0.594-0.606 → ±1 % worst case (the ±0.67 % headline is for temperature alone, VERIFIED S2). The 0-85 °C row includes line, load and ±500 mV common mode, so this is a pessimistic bound.
- 0.1 %/25 ppm resistors: < 0.1 %. Trimmer tempco (100 ppm/°C per D16 excerpt) on 400 Ω of 10.4 kΩ: < 0.02 %.
- Result: 5.25 V ±53 mV worst case = 5.197-5.303 V. Practically the window is held (typical drift much smaller), but there is no margin for a hot cabinet. **Trim to 5.26-5.27 V at the connector after warm-up.**

Optional feed-forward capacitor CFF across RFB2 (DNP): the datasheet's 5.5 V example uses 22 pF with 165 kΩ (zero ≈ 44 kHz); the equivalent for 80.6 kΩ is ≈47 pF (INFERENCE). Fit only if the load-step test asks for more phase.

### 4.9 Soft-start, enable/UVLO, PGOOD and sequencing

- **Soft-start**: tSS = 0.6 V · CSS / 1 µA (VERIFIED S1). CSS = **22 nF** → 0.6 x 22 n / 1 µ = **13.2 ms** (window 5-20 ms). The 1 µA has no min/max in the table read; at ±20 % the ramp is 11-16.5 ms (INFERENCE). The ramp controls the output voltage, not the current limit, and foldback is off during the ramp (VERIFIED S1), so the rise follows the cap; monotonicity still has to be confirmed on the scope with the real load.
- **MODE/PLLIN**: tie to SGND (pulse-skipping at light load); 0 Ω option to INTVCC for forced continuous mode (VERIFIED S1 for both behaviours). Pulse-skipping avoids sinking current from a pre-biased output at start (INFERENCE; not stated in the text read).
- **RUN / UVLO**: RUN on-threshold 1.1-1.3 V rising, 70 mV hysteresis; below 0.75 V full shutdown (≈15 µA); internal 1.3 µA pull-up; RUN abs. max 6 V (VERIFIED S1). Divider from VIN:
  - 24 V bus: 140 kΩ / 10 kΩ → 1.2 x (1 + 14) = **18.0 V** turn-on; RUN at 26.4 V = 1.76 V (safe).
  - 12 V bus: 64.9 kΩ / 10 kΩ → 1.2 x (1 + 6.49) = **8.99 V** turn-on; RUN at 13.2 V = 1.76 V.
  - 1.3 µA x 9.3 kΩ ≈ 12 mV shift: negligible (INFERENCE).
- **External enable**: an open-drain from the sequencer (or a 2N7002 on the board, gate from an `EN` connector pin) pulls RUN to ground = OFF. Released or not driven = ON once the bus is above the UVLO point. A DNP pull-down position on the 2N7002 gate allows default-ON; fitting a pull-up instead gives default-OFF (INFERENCE).
- **PGOOD**: open drain, up to 6 V pull-up; low outside ±7.5 % of the set point, during soft-start, UVLO and RUN low; 10 µs delay to go high, 20 µs to go low (VERIFIED S1). Pull-up **100 kΩ to the local 5.25 V output**. Window at 5.25 V: 4.86-5.64 V typical (INFERENCE). If the 386EX board needs a longer reset delay, its own supervisor or an RC on the sequencer side has to provide it (INFERENCE).

### 4.10 Overvoltage protection

1. **Primary (built in)**: OV at +7.5 % (5-10 %) of the regulated point; TG off, BG on until the OV clears; current limit inactive during OV (VERIFIED S1). At 5.25 V: 5.64 V typical, 5.51-5.78 V worst case (INFERENCE). With a shorted top FET, BG turning on crowbars the input bus, so the board needs an input fuse sized for that fault (INFERENCE; fuse part not selected here, UNVERIFIED).
2. **Optional independent monitor (DNP block)**: TI **TLV6700DDCR** window comparator, 400 mV internal reference, 1.8-18 V supply, open-drain outputs, ACTIVE (VERIFIED S12 / D17). Supply from the local 5.25 V; divider on the local VOUT (not through the sense lines): Rtop **131 kΩ**, Rbot **10 kΩ** → 0.4 x (1 + 13.1) = **5.64 V** (INFERENCE; threshold accuracy and pinout not read, confirm in the TLV6700 datasheet). Output goes to an `OV_FLAG` connector pin. A DNP 0 Ω can also tie it to RUN. Trade-off: pulling RUN low switches off BG, which defeats the controller's own crowbar if the top FET is shorted. Pulling RUN low does protect against a lost feedback path. Recommended default: flag only.

### 4.11 Remote (Kelvin) sense

- The divider sits at the IC; its top end connects to a +SENSE trace and VOSNS- to a -SENSE trace, routed as a pair and Kelvin-connected at the output connector pins (VERIFIED S1, layout checklist). Correction range ±500 mV (VERIFIED S1), but limited here to ≈0.2 V by the 5.5 V SENSE common-mode ceiling (section 3).
- If the harness has spare wires, the sense pair can go off-board to the CPU board; then fit **fallback resistors** 10 Ω from +SENSE to local VOUT and 10 Ω from -SENSE to local ground, so an open sense wire falls back to local regulation instead of a runaway (INFERENCE; common practice, not in the datasheet text read). The VOSNS- 35 µA through 10 Ω adds 0.35 mV of error (INFERENCE).
- The VOUT pin (on-time calculation) goes to the **local** output (VERIFIED S1).

### 4.12 INTVCC, EXTVCC, bootstrap, VIN filter

- INTVCC LDO 5.3 V, 50 mA RMS max, ≥ 4.7 µF ceramic (VERIFIED S1) → **4.7 µF 10 V X7R 0805** at INTVCC/PGND.
- EXTVCC tied to the **local VOUT** (option 2 in the datasheet: highest efficiency when VOUT > 4.6 V). Switch-over at 4.6 V rising / 4.4 V falling; EXTVCC ≤ 6 V and < VIN (VERIFIED S1). Gate-drive current ≈ 54 nC x 354.5 kHz = 19 mA < 50 mA (INFERENCE). Without EXTVCC the LDO would dissipate ≈ 19 mA x 24 V = 0.46 W in the IC (INFERENCE).
- Bootstrap: CB **0.1 µF** X7R (0.1-0.47 µF, ≤ 10 % of CVCC), DB Schottky from INTVCC, 5-10 Ω in series with the BOOST pin against SW ringing (VERIFIED S1). Chosen: **SDM10K45-7-F** (45 V, 100 mA; the 5.5 V example uses SDM10K45, VERIFIED S1/D18) and **5.1 Ω**.
- VIN pin: RC filter referenced to SGND (VERIFIED S1): **2.2 Ω + 1 µF 50 V** (the 5.5 V example uses 2.2 Ω; 1 µF instead of 0.1 µF is my choice, INFERENCE).
- IC dissipation with EXTVCC: ≈ 19 mA x 5.3 V + 2 mA x 24 V ≈ 0.15 W → +6 °C with θJA 38 °C/W (FE package, VERIFIED S1) (INFERENCE).

### 4.13 Loop compensation (ITH network)

The datasheet gives a tuning procedure (OPTI-LOOP: RITH-CITH1 sets the dominant pole-zero, CITH2 filters noise, tune with a 20-100 % load step and watch ITH), not closed-form equations (VERIFIED S1). ADI's LTpowerCAD is the vendor tool for the final check (it is named in an ADI app note listed on the product page, VERIFIED S2 listing; the tool was not run). Starting values from the standard current-mode crossover relation (INFERENCE):

RITH = 2π · fc · COUT · (VOUT/VFB) · RSENSE / (gm · Gcs)

- gm(EA) = 1.7 mS (VERIFIED S1).
- Gcs = current-comparator gain, ΔVSENSE/ΔVITH ≈ 0.031 V/V near VRNG ≈ 1 V, read from the extracted "Current Sense Voltage vs ITH Voltage" curve (VRNG 0.9 V: 6→34 mV for ITH 1→2 V) (INFERENCE from graph data).
- fc = 25 kHz (≈ f/14); COUT = 424 µF effective; VOUT/VFB = 5.25/0.6 = 8.75; RSENSE = 4 mΩ.

RITH = 2π x 25k x 424 µ x 8.75 x 0.004 / (1.7 m x 0.031) = 2.331 / 5.27e-5 = **44.2 kΩ**.
CITH1: zero at fc/5 = 5 kHz → 1/(2π x 44.2k x 5k) = 720 pF → **680 pF** (fz = 5.3 kHz).
CITH2: pole near f/2 → 1/(2π x 44.2k x 177k) = 20 pF → **22 pF** (fp = 164 kHz).
Polymer ESR zero: 1/(2π x 16 mΩ x 330 µF) = 30 kHz, close to fc; it adds phase lead. If a second polymer or large downstream bulk is added, fc falls in proportion to COUT and phase margin stays positive; re-tune RITH (keep RITH·CITH1 constant to keep the zero, VERIFIED S1 rule).
Because Gcs comes from a graph, treat these as **starting values** and confirm with a load step (ITH overshoot indicates phase margin, VERIFIED S1).

### 4.14 What changes between a 24 V and a 12 V bus

| Item | 24 V bus | 12 V bus |
|---|---|---|
| RUN divider top | 140 kΩ (UVLO 18.0 V) | 64.9 kΩ (UVLO 8.99 V) |
| Duty | 0.22 | 0.44 |
| ΔIL | 3.53 A | 2.53 A |
| Output ripple (cer. only, worst) | 17 mV | 13 mV (INFERENCE, same formula) |
| Input DC current at 10 A | ≈2.35 A | ≈4.7 A: size connector, fuse and traces |
| Input RMS (caps) | 4.15 A | 4.97 A |
| Dominant top-FET loss | transition | conduction; optional BSC027N04LSG as top FET |
| Input cap voltage | 50 V parts needed | 50 V kept for a common BOM (25 V would do) |
| Efficiency estimate at 10 A | ≈94.6 % | ≈94.7 % |
| Everything else | identical BOM | identical BOM |

## 5. Connection list (text schematic)

LTC3833EFE pins (VERIFIED S1 pin descriptions; FE number first):

| Pin | Name | Connects to |
|---|---|---|
| 1 | PGOOD | R 100 k to local VOUT; to `PG` connector pin |
| 2 | SENSE+ | 10 Ω to RSENSE inductor-side pad (Kelvin); 1 nF across SENSE+/SENSE- at the IC |
| 3 | SENSE- | 10 Ω to RSENSE output-side pad (Kelvin) |
| 4 | VOUT | local VOUT |
| 5 | VOSNS- | -SENSE trace (Kelvin at connector GND pin); bottom of RFB1 |
| 6 | VOSNS+ | RFB2/RFB1 junction (RFB2 top to +SENSE trace) |
| 7 | TRACK/SS | CSS 22 nF to SGND |
| 8 | ITH | RITH 44.2 k + CITH1 680 pF to SGND; CITH2 22 pF to SGND |
| 9 | VRNG | INTVCC |
| 10 | RT | 115 k to SGND |
| 11 | RUN | divider from VIN (140 k or 64.9 k / 10 k); drain of Q3 (2N7002) for EN |
| 12 | EXTVCC | local VOUT |
| 13 | MODE/PLLIN | SGND via 0 Ω (alt. INTVCC) |
| 14 | VIN | 2.2 Ω from VIN, 1 µF to SGND |
| 15 | INTVCC | 4.7 µF to PGND; anode of DB |
| 16 | PGND | power ground at bottom-FET source |
| 17 | BG | gate of MB (BSC027N04LSG) |
| 18 | SW | switch node; CB negative terminal |
| 19 | TG | gate of MT (BSC093N04LSG) |
| 20 | BOOST | 5.1 Ω to CB/DB-cathode node |
| 21 (EP) | SGND | signal ground island; single-point tie to PGND |

Power path: VIN → CIN (4 x 10 µF + 100 µF) → MT drain; MT source = SW = MB drain → L1 3.3 µH → RSENSE 4 mΩ → local VOUT → COUT (4 x 47 µF + 330 µF) → connector.

## 6. Bill of materials

Prices: JLCPCB/LCSC catalogue, qty-1 purchase price, 5 Dec 2026 (VERIFIED at the URL in the Source column). "Stock 0" means the part has to come from PCBWay's own sourcing or Digi-Key/Mouser.

| Ref | Qty | Value / function | MPN (manufacturer) | Source (LCSC/JLC C#) | Price, stock | Alternative (also VERIFIED to exist unless marked) |
|---|---|---|---|---|---|---|
| U1 | 1 | Buck controller | LTC3833EFE#PBF (ADI) | C686231 [D1] | $5.14, 0 own / 2,145 other suppliers (51-53 business days) | LTC3833IFE#PBF C686235, $13.18, 10 in stock; LTC3833EUDC#PBF (QFN, C117385, X-ray advisable) |
| Q1 (MT) | 1 | Top FET 40 V | BSC093N04LSG (Infineon) | C148252 [D8] | $0.55, 743 | BSC093N04LSG-MS (MSKSEMI, C17702956, 14 mΩ: higher loss) |
| Q2 (MB) | 1 | Bottom FET 40 V | BSC027N04LSG (Infineon) | C534313 [D9] | $0.64, 2,305 | BSC027N04LSGATMA1-JSM (JSMSEMI, C55106956) |
| L1 | 1 | 3.3 µH, Isat 27.4 A | XAL1010-332MED (Coilcraft) | C3911672 [D6] | $12.63, 426 | XAL1010-332MEB (C43239891, $3.27, 0 stock); IHLP5050FDER3R3M01 (Vishay, C845099, 6.8 mΩ, 0 stock) [D7] |
| RS1 | 1 | 4 mΩ 1 % 2 W 2512 shunt | FMF25FPJR004-LH (PSA) | C105388 [D19] | $0.07, 3,034 | LR2512-23R004F4 (RALEC, 3 W, 25 ppm, C154687, 4,053 in stock) |
| CIN1-4 | 4 | 10 µF 50 V X7R 1210 | GRM32ER71H106KA12L (Murata) | C77102 [D12] | $0.29, 108,218 | - |
| CIN5 | 1 | 100 µF 50 V hybrid polymer | EEHZA1H101P (Panasonic) | C109086 [D13] | $0.79, 1,472 | - |
| COUT1-4 | 4 | 47 µF 10 V X7R 1210 | GRM32ER71A476KE15L (Murata) | C84494 [D10] | $0.83, 656 | - |
| COUT5 (+COUT6 DNP) | 1 (+1) | 330 µF 10 V polymer, 16 mΩ, 3.1 A, THT 6.3x8 | JBLE2331M010C080RLM (DMBJ) | C19270633 [D11] | $0.14, 617 | RYHS10V330UF8*8 (Honor Elec, 14 mΩ, 3.5 A, C48970302). Prefer a Japanese-brand SMD polymer if a verified MPN is found (none was checked) |
| CVCC | 1 | 4.7 µF 10 V X7R 0805 | GRM21BR71A475KA73L (Murata) | C86039 [D20] | $0.06, 0 stock | - |
| CB | 1 | 0.1 µF 50 V X7R 0603 | GRM188R71H104KA93D (Murata) | C77055 [D21] | $0.01, 1.3 M | - |
| CVIN | 1 | 1 µF 50 V X7R 0805 | GRM21BR71H105KA12L (Murata) | C77083 [D22] | $0.04, 116,507 | - |
| CSS | 1 | 22 nF 50 V X7R 0603 | GRM188R71H223KA01D (Murata) | C77056 [D23] | $0.03, 28,071 | 15 nF → 9 ms, 33 nF → 19.8 ms |
| CITH1 | 1 | 680 pF 50 V X7R 0603 | GRM188R71H681KA01D (Murata) | C97895 [D24] | $0.04, 0 stock | - |
| CITH2 | 1 | 22 pF 50 V C0G 0603 | GRM1885C1H220JA01D (Murata) | C77031 [D25] | $0.007, 0 stock | - |
| CF | 1 | 1 nF 50 V X7R 0603 (sense filter) | GRM188R71H102KA01D (Murata) | C71653 [D26] | $0.02, 73,254 | - |
| CFF | 0 | ≈47 pF C0G, DNP | - | - | - | tune on bench |
| DB | 1 | Bootstrap Schottky 45 V | SDM10K45-7-F (Diodes) | C139436 [D18] | $0.13, 8,909 | - |
| RFB2 | 1 | 80.6 kΩ 0.1 % 25 ppm 0603 | RT0603BRD0780K6L (Yageo) | C861568 [D14] | $0.04, 31 | - |
| RFB1 | 1 | 10.0 kΩ 0.1 % 25 ppm 0603 | RT0603BRD0710KL (Yageo) | C95204 [D15] | $0.02, 1.98 M | - |
| VR1 | 1 | 1 kΩ trimmer, rheostat | 3314J-1-102E (Bourns) | Digi-Key/Mouser [D16] (JLC lookup failed) | not read | - |
| RT | 1 | 115 kΩ 1 % 0603 | RC0603FR-07115KL (Yageo) | C137806 [D27] | $0.001, 72,505 | - |
| RITH | 1 | 44.2 kΩ 1 % 0603 | RC0603FR-0744K2L (Yageo) | C95684 [D28] | $0.002, 718 | - |
| RUV1 | 1 | 140 kΩ (24 V) **or** 64.9 kΩ (12 V) | RC0603FR-07140KL / RC0603FR-0764K9L (Yageo) | C185372 / C137692 [D29, D30] | $0.004 / $0.002 | - |
| RUV2, RF-pd | 2 | 10 kΩ 1 % 0603 | RC0603FR-0710KL (Yageo) | C98220 [D31] | $0.002 | - |
| RPG | 1 | 100 kΩ 1 % 0603 | RC0603FR-07100KL (Yageo) | C14675 [D32] | $0.002 | - |
| RF1, RF2, RS+ , RS- | 4 | 10 Ω 1 % 0603 (sense filter, sense fallback) | RC0603FR-0710RL (Yageo) | C109318 [D33] | $0.006 | - |
| RVIN | 1 | 2.2 Ω 1 % 0603 | RC0603FR-072R2L (Yageo) | C112307 [D34] | $0.007 | - |
| RBOOST | 1 | 5.1 Ω 1 % 0603 | RC0603FR-075R1L (Yageo) | C114626 [D35] | $0.006 | - |
| Q3 | 1 | EN pull-down | 2N7002 (CJ) | C8545 [D36] | $0.015 | L2N7002WT1G (LRC, SOT-323, C12778) |
| U2 (DNP) | 0/1 | Independent OV monitor | TLV6700DDCR (TI) | C2868382 [D17] | $1.86, 1,008 | TLV6700DSER (WSON, C2876178) |
| ROV1/ROV2 (DNP) | 0/2 | 131 k / 10 k | 10 k: RC0603FR-0710KL; 131 k: MPN not verified | - | - | - |
| F1 | 1 | Input fuse | not selected (UNVERIFIED) | - | - | ≈5 A slow (24 V) / ≈8 A slow (12 V), INFERENCE |

Rough BOM cost of the 5.3 V stage: ≈ $30 with the in-stock Coilcraft MED inductor, ≈ $20 with the MEB variant if PCBWay can source it (INFERENCE from the prices above).

## 7. Layout notes (from the LTC3833 PCB layout checklist [S1], VERIFIED unless marked)

1. 4-layer board with a solid ground plane right under the power-stage layer; wide planes for VIN, VOUT and PGND; flood unused copper. 2 oz outer copper for 10 A (INFERENCE).
2. Keep signal ground (SGND = exposed pad) separate from PGND; join them at one point with a narrow trace or a single via. Reference CSS, RT, CITH, divider and VRNG to SGND.
3. Put CIN ceramics, MT, MB, L1, RS1 and the primary COUT ceramics in one compact area. Top-FET drain right at CIN(+); bottom-FET source right at CIN(-). Keep the CIN-MT-MB loop as small as possible; COUT(-) close to CIN(-).
4. Keep the SW node compact but wide enough for 10 A.
5. Face BOOST, TG, SW, BG, PGND toward the power stage; keep these high-dV/dt traces away from VOSNS, SENSE, ITH, RT, VRNG.
6. Shunt close to the inductor on the output side, 4-wire Kelvin connection, SENSE traces as a differential pair, RC filter (10 Ω, 10 Ω, 1 nF) at the IC pins.
7. Divider RFB1/RFB2 and the trimmer next to VOSNS+/VOSNS-; route the +SENSE/-SENSE pair together and terminate at the output connector pins (Kelvin across the output there).
8. CVCC at INTVCC-PGND; CB at BOOST-SW, both as close as possible.
9. RC filter on the VIN pin, referenced to SGND.
10. Thermal: under each TDSON-8 FET and the inductor, ≥ 6 cm² of copper on top and bottom, stitched with thermal vias; no forced air assumed (INFERENCE).
11. Put the trimmer where it can be reached with the board installed, and add test points: VOUT local, VOUT at connector, PGOOD, ITH, TRACK/SS, SW (INFERENCE).
12. The FE exposed pad must be soldered (it is SGND) (VERIFIED S1); use a pasted, via-in-pad-free pattern per the PCBWay stencil rules (INFERENCE).

## 8. Bring-up checklist (INFERENCE)

1. Current-limited bench supply at 12 V (or 24 V), no load: check INTVCC 5.3 V, RUN threshold, soft-start ramp on TRACK/SS and VOUT (13 ms, monotonic), PGOOD rising after the ramp.
2. Trim to 5.26-5.27 V at the output connector with 3 A load; check the remote-sense correction by measuring local versus connector voltage at 10 A (local must stay ≤ 5.45 V).
3. Load steps 2→8 A at 1-10 µs edges; watch ITH and VOUT; tune RITH/CITH1 (keep their product constant to keep the zero).
4. Ripple with the report-08 method at 3, 6, 10 A and both bus extremes; target ≤ 50 mVpp.
5. OV test: inject a small current into VOSNS+ through a resistor until PGOOD drops and BG latches on; record the OV voltage (expect 5.5-5.8 V).
6. Thermal: 10 A for 30 min in the scanner enclosure; FET and inductor surface temperatures.
7. Short-circuit: confirm foldback and recovery.

## 9. Open points and risks

- 5.5 V ceiling of the LTC3833 (output, SENSE pins): little headroom over 5.25 V. Any decision to raise the set point to 5.3 V+ eats the remote-sense budget.
- OV worst case 5.78 V, slightly above "about 5.75 V". If this matters, fit the TLV6700 block and decide flag-only versus RUN-pulldown with the trade-off in 4.10.
- Gcs (comparator gain), MOSFET RDS(on) at 4.5 V, MLCC DC-bias derating and the 1 µA soft-start tolerance were not read from a datasheet. Compensation and loss numbers are estimates.
- LTC3833EFE#PBF has no LCSC own stock; order from Digi-Key/Mouser or accept the I-grade at $13.18.
- Real load current of the CPU/camera/lamp-logic boards is still unknown. Measure it before freezing RSENSE (a 6 A real maximum would allow 6 mΩ and a smaller inductor).

## Sources

Datasheets and manufacturer pages:
- [S1] ADI, *LTC3833 Fast Accurate Step-Down DC/DC Controller with Differential Output Sensing*, data sheet Rev F - https://www.analog.com/media/en/technical-documentation/data-sheets/3833f.pdf (sections used: Features, Absolute Maximum Ratings, Order Information, Electrical Characteristics, Typical Performance Characteristics, Pin Functions, Operation, Applications Information incl. Design Example and PC Board Layout Checklist, Typical Application "5.5V, 4A, 2MHz"). Single quote taken from this source.
- [S2] ADI, LTC3833 product page (features, lifecycle PRODUCTION per order code, PCN 25_0270, 1k price from $3.82) - https://www.analog.com/en/products/ltc3833.html
- [S3] ADI, *LTM4641* data sheet Rev E - https://www.analog.com/media/en/technical-documentation/data-sheets/4641fe.pdf
- [S4] ADI, LTM4641 product page - https://www.analog.com/en/products/ltm4641.html
- [S5] TI, *LM62460, LM61480, LM61495* data sheet Rev A - https://www.ti.com/lit/ds/symlink/lm61495.pdf ; product page https://www.ti.com/product/LM61495
- [S6] TI, *LM25145* data sheet - https://www.ti.com/lit/ds/symlink/lm25145.pdf ; product page https://www.ti.com/product/LM25145
- [S7] TI, TPSM63610 product page - https://www.ti.com/product/TPSM63610
- [S8] Renesas, ISL8215M product page - https://www.renesas.com/en/products/isl8215m
- [S9] Vishay, SiC437/SiC438 product page - https://www.vishay.com/en/product/75921/ (datasheet https://www.vishay.com/docs/75921/sic437.pdf not opened)
- [S10] MPS, step-down power modules list (MPM3519 PRE-RELEASE) - https://www.monolithicpower.com/en/products/power-modules/step-down.html
- [S11] TI, LM25148 product page - https://www.ti.com/product/LM25148
- [S12] TI, TLV6700 product page - https://www.ti.com/product/TLV6700

Distributor listings (JLCPCB/LCSC catalogue unless noted, observed 5 Dec 2026):
- [D1] LCSC search LTC3833 - https://www.lcsc.com/search?q=LTC3833
- [D2] https://jlcpcb.com/partdetail/TexasInstruments-LM61495RPHR/C2943584
- [D3] https://jlcpcb.com/partdetail/TexasInstruments-LM25145RGYR/C2876740
- [D4] https://jlcpcb.com/partdetail/AnalogDevices-LTM4641IYPBF/C690552 ; https://jlcpcb.com/partdetail/AnalogDevices-LTM4641EYPBF/C690550
- [D5] https://jlcpcb.com/partdetail/VishayIntertech-SIC437AED_T1GE3/C2071432
- [D6] LCSC search XAL1010-332 - https://www.lcsc.com/search?q=XAL1010-332
- [D7] https://jlcpcb.com/partdetail/VishayIntertech-IHLP5050FDER3R3M01/C845099
- [D8] LCSC search BSC093N04LS - https://www.lcsc.com/search?q=BSC093N04LS
- [D9] LCSC search BSC027N04LS - https://www.lcsc.com/search?q=BSC027N04LS
- [D10] https://jlcpcb.com/partdetail/MurataElectronics-GRM32ER71A476KE15L/C84494
- [D11] https://jlcpcb.com/partdetail/DMBJ-JBLE2331M010C080RLM_330UF10V/C19270633 ; https://jlcpcb.com/partdetail/HonorElec-RYHS10V330UF88/C48970302
- [D12] https://jlcpcb.com/partdetail/MurataElectronics-GRM32ER71H106KA12L/C77102
- [D13] https://jlcpcb.com/partdetail/PANASONIC-EEHZA1H101P/C109086
- [D14] https://jlcpcb.com/partdetail/YAGEO-RT0603BRD0780K6L/C861568
- [D15] https://jlcpcb.com/partdetail/YAGEO-RT0603BRD0710KL/C95204
- [D16] Digi-Key https://www.digikey.com/en/products/detail/bourns-inc/3314J-1-102E/86519 , Mouser and Newark (https://www.newark.com/bourns/3314j-1-102e/trimmer-smd-1k/dp/40Y9174, ±100 ppm/°C) listings (search excerpts only)
- [D17] https://jlcpcb.com/partdetail/TexasInstruments-TLV6700DDCR/C2868382
- [D18] https://jlcpcb.com/partdetail/DiodesIncorporated-SDM10K45_7F/C139436
- [D19] https://jlcpcb.com/partdetail/106603-FMF25FPJR004LH/C105388 ; https://jlcpcb.com/partdetail/RALEC-LR251223R004F4/C154687
- [D20] https://jlcpcb.com/partdetail/MurataElectronics-GRM21BR71A475KA73L/C86039
- [D21] https://jlcpcb.com/partdetail/MurataElectronics-GRM188R71H104KA93D/C77055
- [D22] https://jlcpcb.com/partdetail/MurataElectronics-GRM21BR71H105KA12L/C77083
- [D23] https://jlcpcb.com/partdetail/MurataElectronics-GRM188R71H223KA01D/C77056
- [D24] https://jlcpcb.com/partdetail/MurataElectronics-GRM188R71H681KA01D/C97895
- [D25] https://jlcpcb.com/partdetail/MurataElectronics-GRM1885C1H220JA01D/C77031
- [D26] https://jlcpcb.com/partdetail/MurataElectronics-GRM188R71H102KA01D/C71653
- [D27] https://jlcpcb.com/partdetail/YAGEO-RC0603FR07115KL/C137806
- [D28] https://jlcpcb.com/partdetail/YAGEO-RC0603FR0744K2L/C95684
- [D29] https://jlcpcb.com/partdetail/YAGEO-RC0603FR07140KL/C185372
- [D30] https://jlcpcb.com/partdetail/YAGEO-RC0603FR0764K9L/C137692
- [D31] https://jlcpcb.com/partdetail/YAGEO-RC0603FR0710KL/C98220
- [D32] https://jlcpcb.com/partdetail/YAGEO-RC0603FR07100KL/C14675
- [D33] https://jlcpcb.com/partdetail/YAGEO-RC0603FR0710RL/C109318
- [D34] https://jlcpcb.com/partdetail/YAGEO-RC0603FR072R2L/C112307
- [D35] https://jlcpcb.com/partdetail/YAGEO-RC0603FR075R1L/C114626
- [D36] https://jlcpcb.com/partdetail/9040-2N7002/C8545

Repository context: `research/psu/README.md`, `research/psu/08-load-requirements-and-ripple-measurement.md`.
