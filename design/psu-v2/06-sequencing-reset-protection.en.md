# 06 - Sequencing, power-good / reset assistance and protection layer (PSU v2)

Versão em português (principal): [06-sequencing-reset-protection.md](06-sequencing-reset-protection.md)

Date: 5 Dec 2026. Status: design on paper. Nothing here has been built, simulated or measured.
Scope: the supervisory layer of the custom low-voltage PCB that replaces the Mean Well PPQ-1003D in the HP Designjet 815mfp (Contex GB67M, main board SUCF01). It sits between the 24 V bus (doc 02) and the rail converters/eFuses (docs 03 and 05, and the 3.3 V document that is still to be written). Requirement IDs (R-xxx) refer to [`01-requirements.md`](01-requirements.md).

## Resumo (pt-BR)

- **Sequenciador recomendado: ADI ADM1186-1** (4 canais, QSOP-20). Ele liga os trilhos em ordem e **confere cada um** (limiar de 0,6 V ±0,8 %) antes de passar ao próximo. Desliga na ordem inversa e corta tudo em microssegundos se algum trilho cair. Não precisa de firmware. O LM3880 foi descartado: se o enable cai no meio da partida, ele termina de ligar e só desliga uns 120 ms depois, o pior caso para uma queda de rede.
- **Ordem padrão, tipo ATX (R-SEQ-01):** 3,3 V, 5,3 V e 12 V saem juntos por eFuses com rampas de 4,9 / 5,4 / 5,2 ms. O 5,3 V sobe mais rápido que o 3,3 V e um Schottky SS34 garante 5,3 V ≥ 3,3 V − ~0,3 V. Os 24 V (motor) só ligam depois dos três conferidos. Pontes de 0 Ω permitem trocar a ordem sem refazer o layout.
- **Partida limpa:** os trilhos ficam desligados até o barramento passar de 22,3 V e ficar estável por **1,03 s** (TPS3808 com CT = 180 nF). Depois vêm rampas rápidas e monotônicas, parecidas com a reconexão a quente que "conserta" o scanner hoje.
- **Queda de rede:** abaixo de 20,5-20,8 V o PWR_OK cai na hora; 1 ms depois desliga o 24 V e 3 ms depois o resto, com descarga ativa. Só religa depois de **no mínimo 1,03 s desligado**, o que garante reset completo da placa (que não tem watchdog).
- **Proteções:** OVP independente por trilho (TPS3700) que corta tudo e trava. Crowbar com SCR no 3,3 V e no 5,3 V. eFuses com limite de corrente e corte por sobretensão. Proteção contra inversão de polaridade e TVS na entrada. Sensor de temperatura (100 °C). Três travas de falha com LEDs e um botão REINICIAR, que também serve para fazer um ciclo de energia limpo quando o scanner trava.
- **Saída opcional de reset** num conector reserva: open-drain ativo baixo (nPWR_OK) e, por opção na montagem, ativo alto de 5,3 V. **Não ligar no pino 110 da CPU** antes de identificar o gerador de reset da placa: puxar esse pino para baixo *solta* o reset.
- Pontos que contrariam o doc 01 (para decidir): descarga até 10 % em ~11 ms, e não em 1 ms; trava na primeira falha de corrente, e não após 3 tentativas; o limite de subtensão do 24 V tem de ficar abaixo do limite do barramento.

## 0. How to read this file

- **VERIFIED**: read by me in this session on the manufacturer page or datasheet whose URL is given in the same row. Datasheets were read through a text-extraction fetch tool, so page numbers are not given.
- **UNVERIFIED**: not confirmed in a source I opened (general engineering knowledge, or a value I could not find).
- **INFERENCE**: my own design reasoning or arithmetic on VERIFIED numbers.
- Project facts (CPU, FPGAs, PPQ behaviour) come from the repository reports named in brackets, e.g. [P08 §1] = `research/psu/08-...md` section 1, [L05] = `analysis/links/05-boot-flash-reset-serial.md`.
- No quotations are used; everything is paraphrased.

**Assumptions taken from sibling documents (not re-verified here)**: bus = 24 V from the Mean Well AC-DC unit chosen in doc 02 (16 ms hold-up); 24 V rail = bus passed through a TPS26600 eFuse (doc 05); 12 V rail = buck with PGOOD feeding a TPS259474 eFuse whose EN/UVLO node is a divider from the buck output (doc 05); 5.3 V rail = synchronous buck controller with RUN (1.2 V threshold, bus-UVLO divider) and open-drain PGOOD, soft-start 13 ms (doc 03). The 3.3 V converter is assumed to have the same kind of interface. If a sibling document changes, re-check sections 3 and 6.

---

## 1. What the loads need and what the original did

| Fact | Consequence for this layer | Label / source |
|---|---|---|
| APEX 20KE and FLEX 6000: VCC rise ≤ 100 ms and monotonic; any VCCINT/VCCIO order; pins may be driven before power | Each rail must ramp once, monotonically, well under 100 ms; order between 3.3 V and 5.3 V is not dictated by the FPGAs | VERIFIED in [P08 §1.1-1.2] |
| FPGA brown-out in user mode: stops, holds nSTATUS low, must be reconfigured; in passive schemes the host restarts it | A partial dip is worse than a clean power cycle | VERIFIED in [P08 §1.3] |
| 386EX (5 V part): VCC 4.5-5.5 V, abs max 6.5 V, other pins −0.5 V to VCC + 0.5 V; RESET active HIGH on pin 110, Schmitt input, no noise filter, ≥ 16 CLK2 cycles | (a) No 3.3 V signal may drive a CPU pin while the CPU's 5 V is absent → **5.3 V must not lag 3.3 V**. (b) Reset assistance must be a clean edge and must respect the active-high polarity | VERIFIED in [P08 §2], [L05 §2, §4] |
| No firmware watchdog; a CPU released badly stays hung until power is cycled | Never re-apply power to a partly charged board; enforce a minimum off time with discharged rails | VERIFIED in [L05 §2.4] |
| Am29F-type flash (IDs match Am29F160D): write lock-out below VLKO 3.2-4.2 V; tVCS 50 µs | Fast, monotonic 5.3 V ramp shortens the time spent between VLKO and 4.5 V | VERIFIED in [P08 §3], [L05 §1.3] |
| MIC29302 (APEX 1.8 V core) is fed from a PSU rail; enable on at ≥ 2.4 V, off ≤ 0.8 V; 7 mA minimum load | The 1.8 V core inherits the ramp shape of its input rail, so the input rail's ramp must be monotonic | VERIFIED in [P08 §5] |
| PPQ-1003D: set-up 800 ms, rise 50 ms, no power-good, no stated rail order, latching OVP | The scanner has lived with roughly simultaneous rails rising in about 50 ms. The plan below stays inside that envelope (all logic rails within ~6 ms, 24 V within ~0.2 s) | VERIFIED in [P07 §1], [P08 §6.1] |
| On the PPQ, 3.3 V comes from a mag-amp on the 5 V winding, which can only subtract from that winding | 3.3 V most likely rose with or slightly after 5 V; ATX also requires 5 V ≥ 3.3 V during the ramp | Mag-amp VERIFIED in [P14 §2.1]; ordering INFERENCE; ATX rule VERIFIED in [P08 §6.3] |
| Board start-up "cured" by live re-plugging (fast edge, new reset attempt) | A fast, clean, monotonic ramp after a stable bus is the closest controlled equivalent | INFERENCE from [P07 §3], [L05 §2.5] |
| Load map: 3.3 V and 5.3 V feed SUC **and** the interface board (IMB/IMD); 12 V feeds LME, camera boards, motors, fan; 24 V only the stepper driver on LME | Interface board and main board must see the *same* rail node, switched by the same eFuse | VERIFIED in [P04 §1] |

### 1.1 Latch-up and back-powering risks (INFERENCE unless noted)

1. **3.3 V before 5.3 V**: 3.3 V outputs (FPGAs, interface board, LVC logic) would drive into an unpowered 386EX, outside its VCC + 0.5 V limit. Classic latch-up/back-power path → **forbidden**. Guard: 5.3 V eFuse ramps faster (0.98 V/ms) than 3.3 V (0.68 V/ms), plus an SS34 Schottky from 3.3 V (anode) to 5.3 V (cathode). If 3.3 V ever leads, the diode feeds 5.3 V from 3.3 V and keeps V5.3 ≥ V3.3 − VF.
2. **5.3 V before 3.3 V**: CPU outputs drive unpowered 3.3 V parts. The FPGAs tolerate it (VERIFIED in [P08 §1]). The interface board's 1394 chips are UNVERIFIED. This is the ATX order the board already accepts, so it is the lesser risk and is kept short (≤ ~1 ms skew in the default set-up).
3. **Partly back-powered 3.3 V rail**: while 3.3 V is off and 5.3 V is on, clamp diodes inside 3.3 V parts can lift the 3.3 V rail to an undefined level. The 3.3 V discharge FET (on whenever 3.3 V is disabled) holds it near 0 V.
4. **12 V / 24 V before logic**: motor and lamp drivers with unpowered logic can turn outputs on uncontrolled. So logic goes first and 24 V last; at power-down 24 V goes first.
5. **Interface board vs main board**: if each board had its own eFuse, one could trip while the other stays powered, and J21 signals would back-power the dead board. **Rule: one eFuse per rail, feeding one rail node, and both boards' wires leave from that node.** Sensing (ADM1186, TPS3700, crowbar) sits on that node.
6. **Host PC through FireWire**: with the scanner off and the 1394 cable plugged into a powered PC, the PHY may be back-fed from the cable. UNVERIFIED; measure the 3.3 V rail with the scanner off and the cable connected (test TP-B5 in section 8).
7. **Our own outputs back-fed by the scanner**: the eFuses chosen block reverse current or are off. Converters see no pre-bias because they run behind open eFuses (section 3.2).

---

## 2. Block diagram (text)

```
 J_BUS 24 V ──F1──┬─ D1 SMBJ33CA (bidir TVS)
                  │
                  └─ Q1 CSD18532Q5B (reverse block, driven by U1 B_GATE; Q2 BSS138 on DRV)
                        │ node VIN_P ──► U2 TPS7A1633 ──► VAUX 3.3 V (housekeeping, always on)
                        │            └─► LED "VIN" (green)
                  U1 TPS26631 eFuse: UVLO 16.8/15.7 V, OVP 27.7 V, ILIM 6 A, dVdT 220 nF, auto-retry,
                        │         SHDN ◄── latched OV (L_OV)
                        ▼
                  VBUS_P ── C_BULK 4 × 1000 µF/35 V
                   │   │
                   │   └─► rail converters (always enabled by their own bus-UVLO; killed only by L_OV)
                   │          3V3_CONV  5V3_CONV  12V_CONV   (24 V = VBUS_P)
                   │             │          │         │           │
                   │        U14 eFuse  U15 eFuse  12 V eFuse  24 V eFuse     ◄── EN nodes = AND of:
                   │        TPS259822  TPS259823  TPS259474   TPS26600            converter PGOOD,
                   │             │          │         │           │               CTRL_x (sequencer),
                   │          3V3_OUT    5V3_OUT   12V_OUT     24V_OUT            input-UVLO divider
                   │             │ SS34 ►───┤         │           │
                   │      crowbar SCR1  crowbar SCR2  │           │
                   │      discharge Q   discharge Q  discharge Q discharge Q
                   │             └────────┴─────────┴───────────┴──► JST VH outputs (doc 07)
                   │
                   └─► U3 TPS3808 "BUS/RUN": SENSE = VBUS_P divider + hysteresis, CT 180 nF (1.03 s),
                          MR# ◄── any latched fault, RESTART button
                          RESET = RUN ──► U4 ADM1186-1 UP and DOWN
                                     └──► U5 TPS3808 "POK" MR#
 U4 ADM1186-1: VIN1..4 = UV dividers on 3V3_OUT, 5V3_OUT, 12V_OUT, 24V_OUT
               OUT1..4 ──0 Ω link matrix──► CTRL_3V3, CTRL_5V3, CTRL_12, CTRL_24
               FAULT ◄─► L_PWR latch;   PWRGD ──► U5 SENSE
 U5 TPS3808 "POK": CT 39 nF (223 ms) ──► nPOK ──► PWR_OK LED, monitor header,
                                                optional nPWR_OK_OD / RESET_HOLD_H (header J_RST, DNP)
 U6..U9 TPS3700 OV comparators (one per rail, converter side) ──► OV_N ──► L_OV
 U13 TMP302C (100 °C) ──► L_OT
 U10..U12 SN74LVC1G74 latches L_OV, L_PWR, L_OT ──► red LEDs; Q# ──► U3 MR# (blocks restart)
 S1 RESTART/CLEAR: clears latches (CLR#) and forces an orderly power cycle (MR#)
```

---

## 3. Power sequencing

### 3.1 Implementation options compared

| Option | What it is | Rail check before next step | Power-down order | Behaviour if enable drops mid-start | Config effort | Verdict |
|---|---|---|---|---|---|---|
| Cascaded PG→EN | Each converter's PG enables the next, RC for delays | Yes, implicitly | Not reversed (dropping the first EN collapses the chain in forward order or all at once) | Chain collapses | None | Workable but no reverse order, no fault latch, no central PG; INFERENCE |
| **TI LM3880** | 3 open-drain flags, fixed delays 2/10/16/30/60/120 ms (±15 %, ±20 % for 2 ms), reverse power-down, SOT-23-6, VCC 2.7-5.5 V | **No** (open-loop timer) | Reversed | If EN falls after td1, it **finishes power-up**, then powers down about 120 ms after the last flag | Order code only | Rejected for this use: the mid-start behaviour is exactly wrong for a brown-out. VERIFIED https://www.ti.com/lit/gpn/LM3880 |
| **ADI ADM1186-1** | 4 UV comparators (0.6 V, 0.8 % worst case), 4 open-drain enables, capacitor delays (t = C × 0.1 s/µF, 1-220 ms), blanking timer, reverse power-down, FAULT (bidirectional), PWRGD, SEQ_DONE, QSOP-20, VCC 2.7-5.5 V | **Yes** (each VIN must reach threshold within blanking) | Reversed, same delays | Falling DOWN edge during power-up = internal fault → all outputs off at once | Resistors and capacitors only | **Recommended.** VERIFIED https://www.analog.com/media/en/technical-documentation/data-sheets/adm1186.pdf |
| ADI LTC2937 | 6-channel sequencer/supervisor, 12 programmable UV/OV comparators (±0.75 %), EEPROM configuration and fault log, I2C/SMBus, 2.9-16.5 V, QFN-28 | Yes | Programmable | Programmable | Must be programmed (LTpowerPlay + I2C adapter) | Capable but needs a programming flow; QFN. VERIFIED https://www.analog.com/en/products/ltc2937.html |
| TI UCD90120A | 12-rail PMBus sequencer/monitor, 12-bit ADC, 4 UV/OV thresholds per rail, fault logging, watchdog, 64-pin VQFN, Iq about 50 mA | Yes | Programmable | Programmable | Fusion Digital Power Designer GUI + PMBus adapter | Overkill, 9 × 9 mm QFN, firmware-like configuration risk. VERIFIED https://www.ti.com/product/UCD90120A |
| TI TPS38700 (probably what "TPS3870x" means) | I2C-programmable multichannel sequencer with window watchdog, up to 12 channels, VQFN-24 | Not checked | Not checked | Not checked | I2C programming | Not evaluated in depth; seen only in search excerpts of datasheet mirrors (e.g. https://www.alldatasheet.com/datasheet-pdf/pdf/2122823/TI1/TPS38700801NRGER.html). UNVERIFIED |
| Small MCU | Timers in firmware | As coded | As coded | As coded | Firmware | Violates R-SEQ-04 (no firmware in the protection path). Rejected |

**Recommendation (INFERENCE):** ADM1186-1. It is the simplest part that is *closed-loop*: it confirms each rail before going on, catches a rail that collapses later, reverses the order on power-down and needs only passive parts to configure. An unexpected edge forces a hard all-off, so the system always ends in a defined state.

### 3.2 Architecture choice: sequence the eFuses, not the converters

The converters (docs 03/05) run whenever the bus is above their own UVLO. Their outputs stay behind open eFuses until the sequencer closes them. Reasons (INFERENCE):

- The load sees the **eFuse dVdt ramp**, which is set by one capacitor and is monotonic. It does not depend on each converter's soft start (doc 03 uses 13 ms, others may differ), so 3.3/5.3/12 V can start from the *same instant* (R-SEQ-01).
- Converter start-up overshoot never reaches the scanner: each eFuse EN node also waits for its converter's PGOOD.
- At brown-out the converters keep regulating while the eFuses open in order. A converter that has lost its input cannot shape the shutdown.
- Requirement passed to docs 03/05 and the 3.3 V document: **converter bus-UVLO falling threshold ≤ 16 V** (below the 20.5 V bus warning), open-drain PGOOD, and converter RUN/EN able to be pulled low by an external diode (for the OV latch).

### 3.3 Order and timing (default "ATX-like", R-SEQ-01)

Link matrix: OUT1 → CTRL_3V3 + CTRL_5V3 + CTRL_12; OUT2, OUT3 → nothing (their VIN2/VIN3 still monitor 5.3 V and 12 V); OUT4 → CTRL_24.
VIN1 = 3.3 V, VIN2 = 5.3 V, VIN3 = 12 V, VIN4 = 24 V (UV dividers, section 3.5).

| Step | Event | Time after RUN rises (INFERENCE) |
|---|---|---|
| 0 | RUN rises: bus has been above 22.3 V for 1.03 s, no latched fault | 0 |
| 1 | DLY1 (10 nF → 1.0 ms) ends; OUT1 high; 3.3, 5.3 and 12 V eFuses start (each gated by its converter PGOOD, already high) | 1 ms |
| 2 | Ramps: 5.3 V at 0.979 V/ms (5.4 ms), 3.3 V at 0.676 V/ms (4.9 ms), 12 V at 2.44 V/ms (5.2 ms to 12.6 V) | in window by ≈ 7 ms |
| 3 | VIN1 confirmed within blanking (470 nF → 47 ms) → DLY2 → OUT2 (no load) → VIN2 confirmed → DLY3 → OUT3 → VIN3 confirmed → DLY4 | — |
| 4 | OUT4 high; 24 V eFuse ramps 0 → 24 V in ≈ 42 ms (TPS26600 dVdT 220 nF) | ≈ 10 ms best case, ≈ 145 ms worst case (see note) |
| 5 | VIN4 confirmed → PWRGD high → U5 delay 223 ms → nPOK released (PWR_OK) | ≈ 0.28-0.41 s |

Note on the ADM1186 delay reference: the datasheet text I read says each DLY runs from the end of the blanking period to the next enable, and also that the state machine moves on once VIN reaches threshold. If delays count from blanking expiry, each step costs 47 + 1 ms (worst case above). Either way the logic rails are already up together; only the 24 V start moves. VERIFIED wording / INFERENCE on timing; confirm on the bench.

Checks (INFERENCE):
- V5.3 ≥ V3.3 during the common ramp: 0.979 > 0.676 V/ms. With an eFuse turn-on skew Δt, the condition holds if 0.676·Δt < 0.2 V, i.e. Δt < 0.3 ms. Beyond that, the SS34 clamps at VF (a few hundred mV at low current).
- V12 ≥ V3.3: 2.44 > 0.676 V/ms. ✓
- All three logic rails within 20 ms of each other: ✓ (≤ 6.4 ms).
- 24 V only after 3.3, 5.3 and 12 V are confirmed: ✓ (R-SEQ-01).
- Total time from bus valid to all rails in window: 1.03 s + ≤ 0.15 s. That is slightly over R-RAMP-04 (1.0 s) because of the 1 s minimum-off rule (section 5.4).

**Alternative order (BOM only, R-SEQ-02):** "strict" 5.3 → 3.3 → 12 → 24. Move the links to OUT1 → CTRL_5V3, OUT2 → CTRL_3V3, OUT3 → CTRL_12, OUT4 → CTRL_24, and reassign VIN1 = 5.3 V and VIN2 = 3.3 V (0 Ω links on the VIN divider taps). Delays: any of 1-220 ms per step by DLY capacitor.

**Power-down (reverse, same delays, no blanking; VERIFIED behaviour of ADM1186):** 24 V off at 1 ms, then OUT3/OUT2 (no load), then 3.3/5.3/12 V off together at 4 ms after RUN falls.

### 3.4 ADM1186-1 circuit (U4)

| Pin / item | Connection / value | Basis |
|---|---|---|
| VCC | VAUX 3.3 V, 100 nF + 1 µF | VCC 2.7-5.5 V, UVLO 2.46 V falling: VERIFIED S2 |
| UP, DOWN | Both tied to RUN (U3 RESET, 10 kΩ pull-up to VAUX) | UP starts on a rising edge, DOWN powers down on a falling edge; threshold 1.4 V, inputs tolerant to 5.5 V; UP must be low when VCC comes up, so never tie UP to VCC: VERIFIED S2. U3 holds RUN low at power-up, which satisfies this (INFERENCE) |
| DLY_EN_OUT1..4 | 10 nF C0G each → 1.0 ms (t = 0.01 µF × 0.1 s/µF) | Formula and 10 nF-2.2 µF range: VERIFIED S2 |
| BLANK_DLY | 470 nF X7R → 47 ms | Same formula: VERIFIED S2. Must exceed the slowest rail's time to its UV threshold: 24 V, 19.56 V / 0.571 V/ms = 34 ms, plus eFuse turn-on (INFERENCE) |
| VIN1..4 | UV dividers (section 3.5) + 1 nF to GND each | 0.6 V reference, no hysteresis, digital glitch filter (positive ≈ 26.6 µs, negative ≈ 4.7 µs at 50 mV overdrive); VIN may exceed VCC; abs max 6 V: VERIFIED S2 |
| OUT1..4 | To link matrix → CTRL_x nets, each CTRL net 100 kΩ pull-up to VAUX | Open-drain active-high, VOL ≤ 0.4 V at 2 mA, abs max 6 V: VERIFIED S2 |
| FAULT | 10 kΩ pull-up to VAUX; → L_PWR PRE#; ← BAT54 from L_OV Q# | Bidirectional open-drain, external pull-low forces a fault, all OUT off: VERIFIED S2 |
| PWRGD | 10 kΩ pull-up to VAUX → U5 SENSE | Open-drain, high when all VIN > 0.6 V: VERIFIED S2 |
| SEQ_DONE | Test point only | VERIFIED S2 (function) |

### 3.5 UV thresholds (ADM1186 VINx), R_top / R_bottom with R_bottom = 10.0 kΩ, 0.1 %

V_UV = 0.6 V × (1 + R_top / R_bottom). Targets = lower edge of a window 5 % wider than the static window (R-PG-02), except 24 V (see note).

| Rail | Target | R_top | Result | Spread (0.8 % ref + 0.2 % resistors) |
|---|---|---|---|---|
| 3.3 V | 3.04 V (0.95 × 3.20) | 41.2 kΩ | 0.6 × 5.12 = **3.072 V** | 3.04-3.10 V |
| 5.3 V | 4.85 V (0.95 × 5.10) | 71.5 kΩ | 0.6 × 8.15 = **4.890 V** | 4.84-4.94 V |
| 12 V | 11.4 V (0.95 × 12.0) | 180 kΩ | 0.6 × 19.0 = **11.40 V** | 11.29-11.51 V |
| 24 V | ≤ bus-UV − margin | 316 kΩ | 0.6 × 32.6 = **19.56 V** | 19.36-19.76 V |

Note (INFERENCE): 24 V is the bus minus two eFuse drops. If its UV threshold sat at 22.5 V, the 24 V rail would cross it **before** the bus monitor (20.5-20.8 V) acts. That would turn every brown-out into a hard sequencer fault with a latched PWR LED. Hence 19.56 V, below the bus-UV threshold. The 24 V static window (23.5-24.5 V) is therefore enforced by the bus monitor plus the AC-DC regulation, not by PWRGD. This is a deviation from R-PG-01, flagged in section 10.

Divider abs-max check: at the OV trip of each rail, VIN = 3.80 × 10/51.2 = 0.74 V; 6.00 × 10/81.5 = 0.74 V; 14.0 × 10/190 = 0.74 V; 27.64 × 10/326 = 0.85 V, all < 6 V. ✓

### 3.6 eFuse ramps and enable nodes

| Rail | eFuse (VERIFIED source) | dVdt formula | Value | Ramp | Inrush into placeholder C_load (R-RAMP-05) |
|---|---|---|---|---|---|
| 3.3 V | TPS259822LNRGER, 2.7-24 V, 15 A, 2.7 mΩ typ, fixed OVP 3.7 V (1.5 µs) — S9 | C(pF) = 4600 / SR(V/ms) | 6.8 nF | SR 0.676 V/ms → 4.88 ms | 4.7 mF × 676 V/s = 3.2 A |
| 5.3 V | TPS259823LNRGER, same family, fixed OVP 7.6 V (5 µs) — S9 | same | 4.7 nF | SR 0.979 V/ms → 5.42 ms | 4.7 mF × 979 V/s = 4.6 A |
| 12 V | TPS259474 (A or L), 2.7-23 V, 28 V abs — S11 | C(pF) = 2000 / SR(V/ms) | 820 pF | SR 2.44 V/ms → 5.2 ms to 12.6 V | 1 mF × 2440 V/s = 2.4 A |
| 24 V | TPS26600PWPR, 4.2-60 V, −60 V reverse — S10 | t = 8×10³ × VIN × C | 220 nF | 8000 × 24 × 220 nF = 42 ms; SR 0.571 V/ms | (0.94 mF doc 05 + 0.47 mF) × 571 V/s = 0.81 A, below the 1.2 A limit of doc 05 |

EN nodes (each eFuse turns on only when all its inputs allow it; INFERENCE design, thresholds VERIFIED):
- **3.3 V / 5.3 V (TPS25982, EN/UVLO 1.2 V rising / 1.1 V falling, S9)**: divider from the eFuse input (converter output). 3.3 V: 15.0 kΩ / 10.0 kΩ → 1.2 × 2.5 = 3.0 V on, 2.75 V off. 5.3 V: 30.1 kΩ / 10.0 kΩ → 1.2 × 4.01 = 4.81 V on, 4.41 V off. Pulled low by BAT54 (cathode toward the puller) from: converter PGOOD, CTRL_3V3 or CTRL_5V3. Latch-off mode: RETRY_DLY to GND (S9). Driving EN/UVLO low turns the FET off (tD,OFF 151-262 µs in the datasheet test set-up) and clears a latched fault (S9).
- **12 V (TPS259474)**: keep doc 05's divider (80.6 kΩ / 10.0 kΩ from 12V_CONV) and its PGOOD connection; add a BAT54 from CTRL_12. Pulling EN/UVLO below 0.74 V gives full shutdown and clears the L-version latch (S11). Node current ≈ 12.6 V / 80.6 kΩ = 156 µA, so the node sits at ≈ 0.25-0.32 V when pulled (BAT54 VF ≤ 320 mV at 1 mA, S23). That is below 0.74 V ✓. I recommend the **L** (latch) version, because the sequencer decides about restarts. Doc 05's A version also works, because CTRL_12 holds it off.
- **24 V (TPS26600)**: SHDN via BAT54 from CTRL_24. SHDN falling threshold is 0.55-0.94 V; the pull-down must sink 10 µA at 0.4 V; the pin has about 400 kΩ to an internal rail of 2-3.4 V (S10). Node when pulled ≈ 0.2 V ✓. Cycling SHDN resets a latched TPS26600 (S10). Keep doc 05's MODE choice; with CTRL_24 low after any fault, its auto-retry cannot re-energise the motor on its own.

ITIMER of the TPS25982: footprint, default open (fastest response, S9); fit a capacitor only if load steps cause nuisance trips.

### 3.7 Current limits (to be re-set once real currents are measured, R-PROT-04 asks for 120-140 % of the ceiling)

| Rail | Formula (VERIFIED source) | Value | Limit | Fast trip |
|---|---|---|---|---|
| 3.3 V, 5.3 V | R_ILIM(Ω) = 1460 / (I − 0.11), 82-1650 Ω (S9) | 121 Ω | 1460/121 + 0.11 = **12.2 A** (122 % of 10 A) | 2.1 × 12.2 = 25.6 A, < 400 ns (S9) |
| 12 V | R(Ω) = 3334 / I (S11) | 1.37 kΩ (doc 05 may use another) | 3334/1370 = **2.43 A** (122 % of 2 A); raise to the measured motor-start peak | ≈ 2 × ILIM (S11) |
| 24 V | I = 12 / R(kΩ) (S10) | 10.0 kΩ (doc 05 uses 1.2 A) | **1.2 A** | 1.87 × I + 15 mA, 250 ns (S10) |
| Bus (U1) | I = 18 / R(kΩ), 3-30 kΩ (S8) | 3.0 kΩ | **6.0 A** (TPS26631 allows 2 × 6 A for ≈ 25.5 ms, then 6 A, then the fault response after ≈ 162 ms) | — |

Bus check (INFERENCE): 117 W ceiling / 0.88 / 24 V = 5.5 A, inside 6 A but tight. The real load is expected to be much lower (doc 02). If it is not, use a 48 V-class hot-swap controller instead (not researched here).

---

## 4. Power-good and reset assistance

### 4.1 Options evaluated

| Option | Effect | Pros | Cons | Decision |
|---|---|---|---|---|
| (a) Hold all rails off until the bus is stable, then ramp cleanly | The scanner always sees a fast (≈ 5 ms), monotonic ramp from 0 V, never a 50 ms ramp or a chattering bus | Needs no connection to the scanner; addresses ramp-shape and minimum-load causes [P07 §7] | Cannot help if the board's own reset generator is faulty | **Fitted** (U3 + eFuse ramps) |
| (b) Delayed global enable | Same as (a), with a fixed delay after bus valid; also a manual RESTART that enforces off ≥ 1.03 s | Gives the board a controlled power cycle on demand instead of re-plugging J18 | Delay ≥ 1 s conflicts slightly with R-RAMP-04 | **Fitted** (U3 CT, S1) |
| (c) Open-drain PWR_OK / reset output on a spare header | Lets the owner hold the board's reset network until PG + 223 ms | Covers a weak on-board reset generator | Injection point unknown (IC57/IC12/IC73/CPLD candidates [L05 §4]); a wrong connection can stop a working board | **Footprint, not connected by default** (J_RST) |

### 4.2 U3: bus monitor and restart timer (TPS3808G01DBVR, S7)

- Supply VAUX. SENSE threshold 0.405 V (±2 % range), internal hysteresis listed as 1.5 % / 3 %. RESET is open-drain, valid down to VDD = 0.8 V. MR# is active low with a 90 kΩ internal pull-up and 150 ns MR-to-RESET delay. Delay t_D = C_T(nF)/175 + 0.5 ms, up to 10 s. Abs max 7 V on SENSE/RESET/MR. All VERIFIED, S7.
- Divider with added hysteresis (INFERENCE arithmetic): R1 = 536 kΩ (VBUS_P to SENSE), R2 = 10.0 kΩ (SENSE to GND), R_H = 1.18 MΩ (RUN to SENSE), 10 nF on SENSE (≈ 98 µs filter against motor spikes).
  - RUN low (off state), rising trip: V_r = 0.405 + R1 × (0.405/R2 + 0.405/R_H) = 0.405 + 536k × (40.5 µA + 0.343 µA) = **22.30 V**.
  - RUN high (3.3 V), falling trip: V_f = 0.405 + R1 × (0.405/R2 − (3.3 − 0.405)/R_H) = 0.405 + 536k × (40.5 − 2.453) µA = **20.80 V**. With the internal 1.5 % hysteresis on V_IT, about **20.5 V**.
  - SENSE at a 53 V TVS clamp: 53 × 10/546 = 0.97 V < 7 V ✓.
- C_T = 180 nF X7R → t_D = 180/175 + 0.5 ms = **1.029 s** (the datasheet table gives the same pair). With 10 % X7R and the internal current-source spread, expect roughly 0.85-1.25 s (UNVERIFIED spread of the source).
- MR# is pulled low (BAT54 wired-OR) by: Q# of L_OV, L_PWR, L_OT; S1 RESTART. Low level ≈ 0.25 V (Q# ≈ 0 V plus BAT54 at about 37 µA) < 0.3 × 3.3 V = 0.99 V ✓.
- RUN (RESET, 10 kΩ to VAUX) drives ADM1186 UP and DOWN, U5 MR#, R_H, and the gate of the "RUN" LED FET.

### 4.3 U5: power-good delay (TPS3808G01DBVR, S7)

- SENSE ← ADM1186 PWRGD (3.3 V when good, 0 V when not; threshold 0.405 V). MR# ← RUN. C_T = 39 nF → t_D = 39/175 + 0.5 ms = **223 ms** (inside ATX's 100-500 ms and R-PG-01's 200 ms default; BOM 22 nF → 126 ms, 82 nF → 469 ms).
- nPOK (RESET) asserts low within about 150 ns of RUN falling (MR path, S7). On bus UV it is the first thing to change, 1 ms before the 24 V eFuse opens and 4 ms before the logic rails open (R-ACL-02, R-PG-02). INFERENCE.
- A rail dropping below its UV threshold reaches PWRGD through the ADM1186 glitch filter (µs) and then U5 SENSE. The total is expected to be tens of µs, within R-PG-02's 50 µs. UNVERIFIED: the TPS3808 SENSE-to-RESET delay was not extracted.
- nPOK net: 100 kΩ pull-up to VAUX → PWR_OK LED FET; monitor header PG through 1 kΩ (R-MON-04); J_RST options below.

### 4.4 J_RST: optional reset outputs (default **not connected**: links open, header unpopulated)

| Output | Circuit | Polarity | Intended target |
|---|---|---|---|
| nPWR_OK_OD | U5 RESET → 0 Ω link → 100 Ω → J_RST-1. Pull-up on the **scanner side** only (≤ 6.5 V; ≥ 2.2 kΩ to 5 V keeps the current ≤ 2.3 mA, under the ±5 mA pin rating, S7) | Low = power not OK, high-Z = OK | MR# input of the board's supervisor if it has one; or an active-low reset-capacitor node of an RC/Schmitt reset |
| RESET_HOLD_H | AO3400A, gate = nPOK, drain = node with 1 kΩ pull-up to **5V3_OUT**, then 100 Ω → J_RST-3 | High (≈ 5.3 V) = hold in reset, low = run. Rise ≈ 1 kΩ × 100 pF = 0.1 µs; fall through the FET | Only for an active-high reset net that has **no other push-pull driver** (R-PG-03 form a) |
| GND | J_RST-2 | — | Short, twisted with the signal |

AO3400A: VGS(th) 0.65-1.45 V, RDS(on) ≤ 48 mΩ at 2.5 V (S24), so a 3.3 V gate drive is enough (INFERENCE). The high level follows the CPU's own 5.3 V rail, so it can never exceed CPU VCC + 0.5 V (INFERENCE).

**Warnings (must be printed on the silkscreen next to J_RST and kept in the manual; INFERENCE from [L05 §2, §4]):**
1. **Do not wire anything to the 386EX RESET pin 110 directly while the on-board reset driver is fitted.** RESET is active HIGH. Pulling it LOW with nPWR_OK_OD *releases* reset, the opposite of the intent. Driving it HIGH with RESET_HOLD_H fights the on-board push-pull driver: through 1 kΩ + 100 Ω neither side wins cleanly, so the result is an undefined level on a pin without a noise filter.
2. Identify the reset generator first (continuity from pin 110 to IC57/IC12/IC73/CPLD, [L05 §4]). Then wire nPWR_OK_OD to its MR# (if present) or its active-low sense/timing node.
3. The CPU pins are on a 0.635 mm pitch; a slipped probe can short pin 110 to pin 111 [L05 §4]. Solder to a via or resistor pad on the net, never to the pin.
4. Common ground only through J_RST-2 and the main harness; keep the lead ≤ 30 cm and twisted.
5. Test the output on the bench into a 4.7 kΩ / 100 pF dummy before it ever touches the scanner (doc 09).
6. Expectation: with clean ramps (option a) the board's own reset may be enough, and J_RST may never be used (R-PG-05).

---

## 5. Brown-out, AC loss and the power-cycle timer

### 5.1 Sequence on bus droop (default links; INFERENCE)

| t | Event |
|---|---|
| 0 | VBUS_P falls through 20.5-20.8 V → U3 RUN low → nPOK low (≤ 150 ns) → ADM1186 DOWN falling edge |
| 1 ms | DLY4 → 24 V eFuse off (motor load shed); 24 V discharge FET on |
| 2-3 ms | OUT3, OUT2 off (no load in the default set-up) |
| 4 ms | OUT1 off → 3.3, 5.3, 12 V eFuses open together; discharge FETs on; SS34 keeps V5.3 ≥ V3.3 − VF while they fall |
| ≈ 11 ms | 5.3 V below 10 % with the 4.7 mF placeholder (section 5.3); 3.3 V below 10 % at ≈ 8 ms |
| bus back > 22.3 V | U3 timer starts; RUN rises 1.03 s later if nothing is latched |

If the bus collapses faster than this, a rail drops below UV before it was switched off. The ADM1186 then faults and opens all eFuses at once (VERIFIED behaviour, S2): still a defined, fast shutdown. If VAUX survives, the PWR LED is latched (nuisance). If VAUX dies, the power-on clear resets the latches (section 6.5).

BOM option "all together" (R-ACL-02 literal): fit link JP_DOWNFAULT (RUN-low → FAULT through an AO3400A inverter). Every brown-out then becomes an immediate all-off, but the PWR LED latches each time unless L_PWR's PRE# link is also opened. Default: ordered (24 V first), as asked in the task.

### 5.2 Hold-up arithmetic (INFERENCE)

Energy needed for the 4 ms sequence at the provisional ceiling (117 W out, η = 0.88):
- 0-1 ms: 117/0.88 = 133 W → 133 mJ
- 1-4 ms: (117 − 7.2)/0.88 = 124.8 W × 3 ms = 374 mJ
- Total ≈ 0.507 J.

Usable window on C_BULK from 20.6 V (warning) to 16.0 V (converter UVLO, the requirement from §3.2): ΔE/C = ½ (20.6² − 16.0²) = ½ (424.4 − 256) = 84.2 J/F.
- C needed at the ceiling: 0.507 / 84.2 = 6.0 mF.
- Chosen C_BULK = 4 × 1000 µF / 35 V low-ESR, 105 °C (4.0 mF) → 0.337 J → covers up to 0.337 J / 4 ms = 84 W input (≈ 74 W output) during the sequence. The realistic scanner load is expected to be well below that (doc 02). Above it, the ADM1186 all-off fallback applies.
- Inrush into 4 mF through U1 (dVdT gain 25, 2 µA, S8): SR = 25 × 2 µA / 220 nF = 227 V/s → 24 V in 106 ms, I = 4 mF × 227 V/s = 0.91 A. Check: the datasheet example of 22 nF → 2.3 V/ms (19.2 V in 8.35 ms) matches the formula. U1's FET dissipation during this ramp (≈ 11 W average for 0.1 s) must be checked against the TPS2663 thermal/SOA data (UNVERIFIED).
- Hold-up for R-ACL-01 (16 ms) comes from the AC-DC unit itself (doc 02). This layer only covers the collapse after it.

### 5.3 Active discharge (R-RAMP-06) and the deviation from R-ACL-02's 1 ms

Per rail: inverter AO3400A (gate = CTRL_x, drain pulled up 100 kΩ to VAUX) drives discharge FET Q_DIS (AO3400A for 3.3/5.3/12 V; 2N7002 for 24 V) in series with R_DIS from the rail (load side of the eFuse) to GND. When the rail is enabled, Q_DIS is off. Placeholder load capacitances from R-RAMP-05.

| Rail | Q_DIS (VERIFIED source) | R_DIS | Peak I | τ = (R + RDS) × C | t to 10 % = τ ln 10 | t to 0.3 V | Energy ½CV² |
|---|---|---|---|---|---|---|---|
| 3.3 V | AO3400A, 30 V, 5.7 A, IDM 30 A (S24) | 0.68 Ω, 2512 | 4.5 A | 0.728 × 4.7 mF = 3.4 ms | 7.9 ms | 8.2 ms | 26 mJ |
| 5.3 V | AO3400A | 1.0 Ω, 2512 | 5.1 A | 1.048 × 4.7 mF = 4.9 ms | 11.3 ms | 14.2 ms | 66 mJ |
| 12 V | AO3400A | 4.7 Ω, 2512 | 2.5 A | 4.75 × 1 mF = 4.75 ms | 10.9 ms | 17.5 ms (to 0.3 V) | 72 mJ |
| 24 V | 2N7002, 60 V, 300 mA, IDM 1.2 A, VGS(th) 1-2.5 V (S25); gate pulled up to 12V_CONV (≈ 12.6 V) instead of VAUX, so it is fully on | 100 Ω, 2512 | 0.24 A (< 300 mA) | 100 × 1.41 mF = 0.141 s | 0.325 s | — | 0.41 J |

- AO3400A is not used on 24 V because doc 05's SMBJ26A on that rail clamps at up to 42.1 V (S21 table), above its 30 V rating. INFERENCE.
- Resistor pulse ratings (2512 thick film, 15 W peak decaying over a few ms) are UNVERIFIED: pick a pulse-rated part and check its single-pulse curve.
- **R-ACL-02 says no rail may spend more than 1 ms between "in window" and "below 10 %".** With 4.7 mF that needs τ ≤ 0.43 ms, i.e. R ≤ 0.09 Ω and ≈ 57 A peak, which is a crowbar rather than a discharge. Proposal (for the owner of doc 01): relax to ≤ 15 ms. Basis: once the eFuses open, the board's own supervisor sees VCC fall through its threshold and asserts reset within tens of µs [P08 §4]. Nothing can re-apply power until the 1.03 s timer has run, so a 10 ms decay cannot produce a partial restart. The scanner's own load current shortens the decay further. INFERENCE.

### 5.4 Minimum off time

- Every shutdown path ends with RUN low. RUN can rise only after U3's 1.03 s timer, and the timer only starts when (a) the bus is back above 22.3 V, (b) no latch is set and (c) S1 is released.
- Off time ≥ 1.03 s (nominal; ≥ ≈ 0.85 s worst case with X7R) **from the end of the cause**, and all logic rails are below 0.3 V after ≤ 18 ms. So the scanner always gets a full discharge plus ≈ 1 s at 0 V. Ratio of off time to worst discharge time = 1030 / 18 ≈ 57. INFERENCE.
- R-RAMP-04 (≤ 1.0 s from bus valid) and R-RAMP-06 (off ≥ 1 s) cannot both hold if the timer starts at bus valid. I chose the reset guarantee (180 nF). BOM 150 nF gives 0.857 s if the owner prefers R-RAMP-04.
- Optional (DNP): a "rails discharged" comparator that holds MR# until all rails are below 0.3 V. It needs gating with RUN and was left out for simplicity, because the time margin above is 57×.

---

## 6. Protection

### 6.1 Input: fuse, TVS, reverse polarity, OV/UV, inrush (U1 and companions)

| Ref | Part | Function and values | Basis |
|---|---|---|---|
| F1 | SMD fuse, 8 A slow-blow, ≥ 32 V DC (generic) | Last resort if U1 fails short | INFERENCE |
| D1 | SMBJ33CA (Littelfuse), **bidirectional** | VR 33 V, VBR 36.7-40.6 V, VC 53.3 V at 11.3 A. Bidirectional, so a reverse-connected 24 V bus does not forward-bias it and blow F1 | VERIFIED S21; choice INFERENCE |
| Q1 | CSD18532Q5B, 60 V, 3.2 mΩ max at 10 V, VGS ±20 V | Reverse-polarity / reverse-current block, source to IN_SYS, drain to IN, gate to B_GATE (clamp 8.3-14 V) | Part VERIFIED S26; topology and 60 V rating for −60 V protection VERIFIED S8 |
| Q2 | BSS138 (the datasheet's own example) | DRV pull-down of Q1's gate | VERIFIED as the example in S8 |
| U1 | TPS26631PWPR | 4.5-60 V, 67 V abs; adjustable OVP; 2 × I(OL) pulse support; latch or auto-retry by MODE; FLT, PGOOD; ≈ 31 mΩ | VERIFIED S8 |
| U1 OVP | 221 kΩ / 10.0 kΩ from IN | 1.2 × 23.1 = **27.7 V** off, 1.122 × 23.1 = 25.9 V back on | Thresholds VERIFIED S8; arithmetic INFERENCE |
| U1 UVLO | 130 kΩ / 10.0 kΩ from IN | 1.2 × 14 = **16.8 V** on, 1.122 × 14 = 15.7 V off; below the 20.5 V warning, so the orderly shutdown always runs first | same |
| U1 MODE | GND = auto-retry | Input faults recover by themselves; output faults are latched by this layer's logic | VERIFIED S8 |
| U1 SHDN | ← BAT54 from L_OV Q# | Latched OV also removes the bus from all converters (R-PROT-03: the input element must open). Latch reset by toggling SHDN (S8). SHDN threshold UNVERIFIED | INFERENCE |
| U2 | TPS7A1633DGNR from node IN (after Q1, before U1's FET) | 3-60 V in, 62 V abs, 100 mA, 3.3 V fixed, PG with DELAY capacitor. Fed ahead of U1 so VAUX and the latches survive when U1 is shut down by L_OV | VERIFIED S15; placement INFERENCE |

### 6.2 Over-voltage per rail, independent of the converters (R-PROT-01/02)

Comparator: **TPS3700DDCR** per rail, VDD = VAUX. OUTB (OV) goes low when INB− exceeds 400 mV (396-404 mV), accuracy 1 % over temperature, hysteresis 5.5 mV, tPHL 18 µs typ at 10 mV overdrive. Outputs are open-drain, up to 18 V, 40 mA; INB− recommended 0-6.5 V. VERIFIED S6. INA+ tied to VDD (UV half unused). Sensed on the **converter side** of each eFuse, so a converter fault is identified even after the eFuse has cut off its own OVP.

V_OV = 0.400 × (1 + R_top/10.0 kΩ). Targets from R-PROT-01.

| Rail | R-PROT-01 range | R_top | Nominal | Spread (±1 % ref + 0.2 %) | Below the load limit? |
|---|---|---|---|---|---|
| 3.3 V | 3.70-3.90 V | 84.5 kΩ | 0.4 × 9.45 = **3.78 V** | 3.73-3.83 V | FPGA VCCIO abs max 4.6 V ✓ |
| 5.3 V | 5.85-6.10 V | 140 kΩ | 0.4 × 15.0 = **6.00 V** | 5.93-6.07 V | 386EX abs max 6.5 V ✓ |
| 12 V | 13.8-14.4 V | 340 kΩ | 0.4 × 35.0 = **14.00 V** | 13.83-14.17 V | manual max 13.0 V (latched, so brief) |
| 24 V | 27.0-28.0 V | 681 kΩ | 0.4 × 69.1 = **27.64 V** | 27.31-27.97 V | — |

- 1 nF on each INB− (Thevenin ≈ 9-10 kΩ → ≈ 9 µs) plus the 18 µs comparator delay gives the ≥ 20 µs filter of R-PROT-02. INFERENCE.
- OUTB of all four → net OV_N (10 kΩ to VAUX) → PRE# of L_OV.
- L_OV set → Q# low → (BAT54 each) ADM1186 FAULT (all eFuses open), U3 MR# (no restart), the RUN/EN node of each converter (converters stop), U1 SHDN (bus removed). L_OV Q high → OV-commanded crowbar trigger (6.3). All rails go off together, as R-PROT-02 requires.
- Second, built-in level: TPS259822 cuts at 3.7 V in 1.5 µs; TPS259823 at 7.6 V in 5 µs (S9); TPS259474 OVLO per doc 05 (14.4 V, 1.2 µs, S11); TPS26600 adjustable OV cut-off per doc 05 (26.6 V, S10). The 7.6 V level of TPS259823 is above the 386EX's 6.5 V abs max, which is why the TPS3700 and the crowbar are needed on 5.3 V. INFERENCE.

### 6.3 Crowbar on 3.3 V and 5.3 V (R-PROT-03), load side

Per rail: SCR **TS820-600B** (ST, DPAK, 8 A RMS, sensitive gate) from the rail to GND. ST's selection guide lists TS820 at 8 A, ITSM 70 A, IGT 0.2 mA, dV/dt 5 V/µs, Tj 125 °C; the product page confirms TS820-600B as active in DPAK. VERIFIED S19 (selection-guide excerpt and product page; the full datasheet was not opened, so VTM, IH and the RGK condition for dV/dt are UNVERIFIED).

Two triggers, diode-ORed into the gate (INFERENCE design):
1. **Independent analogue trigger** (needs no logic and no VAUX): TL431BIDBZR (Vref 2.495 V, B grade 2.483-2.507 V, VKA ≤ 36 V, IKA 1-100 mA, Iref ≤ 4 µA; S16). The TL431 cathode pulls the base of an MMBT3906LT1G PNP (VCEO 40 V, IC 200 mA, hFE 100-300 at 10 mA; S18) through R_B = 680 Ω; R_BE = 10 kΩ. Collector → 100 Ω → SCR gate; R_GK = 1 kΩ gate to cathode. 10 nF from the TL431 REF pin to GND (≈ 39-60 µs delay against spikes, as the crowbar literature recommends [P14 §4.1]).
   - 3.3 V: R_top 6.49 kΩ, R_bot 10.0 kΩ → 2.495 × 1.649 = **4.11 V** (4.09-4.13 V): above the 3.83 V OV maximum, below 4.6 V ✓. Base drive at trip: (4.11 − 0.75 − 2.5)/680 = 1.26 mA; gate drive (4.11 − 0.2 − 0.8)/100 ≈ 31 mA ≫ IGT 0.2 mA ✓.
   - 5.3 V: R_top 15.4 kΩ → 2.495 × 2.54 = **6.34 V** (6.31-6.37 V): above the 6.07 V OV maximum, below 6.5 V ✓. Base drive (6.34 − 0.75 − 2.5)/680 = 4.5 mA ✓.
   - Iref error: 4 µA × 6.49 kΩ = 26 mV at the rail (worst case), small. TL431 VKA in normal operation = rail voltage ≤ 36 V ✓.
2. **OV-commanded trigger** (fulfils "clamp within 10 µs of OV detection"): L_OV Q (3.3 V) → BAT54 → 1.0 kΩ → each SCR gate; (3.3 − 0.3 − 0.8)/1 kΩ = 2.2 mA ≫ 0.2 mA. Fitted by default; open the 0 Ω link if crowbar firing on every OV proves a nuisance.

What happens when it fires (INFERENCE): the rail's load-side capacitance dumps into the SCR (energy ½CV² = ½ × 4.7 mF × 4.11² = 40 mJ on 3.3 V). The rail eFuse fast-trips (25.6 A, < 400 ns), current falls below IH, and the SCR turns off. If the eFuse itself has failed short, the converter's current limit feeds the SCR. If the converter's high side has failed short, bus current is limited by U1 (6 A, 12 A for 25 ms) and then removed by U1 SHDN from L_OV. 6 A RMS is within 8 A ✓. The ADM1186 also sees UV and opens everything. Pulse I²t of the TS820 against the capacitor dump: UNVERIFIED.

Alternative SCR: TN1215-600B (DPAK, 12 A, IGT 15 mA max, ITSM 140-160 A class), VERIFIED S20. It needs a stronger gate drive; the PNP stage gives ≈ 31-51 mA, so it fits too.

### 6.4 Over-current / short (R-PROT-04)

- eFuse limits per §3.7; each eFuse latches off (TPS25982 RETRY_DLY = GND; TPS259474 L; TPS26600 SHDN held by CTRL).
- The collapsing rail drops below its ADM1186 UV threshold → SEQ fault → all eFuses open → FAULT low → L_PWR set → restart blocked.
- **Deviation:** R-PROT-04 asks for up to 3 automatic retries 1 s apart. The default here **latches on the first fault**, because the main board is irreplaceable and a short that persists through three 1 s retries has a reason. BOM option JP_RETRY: route FAULT into U3 MR# instead of L_PWR PRE#. That gives unlimited retries at 1.03 s intervals. A bounded 3-count needs two more SN74LVC1G74 as a ripple counter plus a gate: not drawn here, to keep the default simple. INFERENCE.

### 6.5 Fault latches, reset button, power-on clear

- Three **SN74LVC1G74DCUR** (1.65-5.5 V; PRE#/CLR# active low and override everything; both low → Q = Q# = H, non-stable; 5.5 V-tolerant inputs; Ioff; S14). Wiring per latch: D = GND, CLK = GND, PRE# = fault input, CLR# = nCLR, Q → red LED (680 Ω: (3.3 − 2.0)/680 = 1.9 mA), Q# → BAT54 → U3 MR#.
  - L_OV: PRE# ← OV_N.
  - L_PWR: PRE# ← ADM1186 FAULT (also set when L_OV forces FAULT, so OV lights OV + PWR; PWR alone = UV/OC/sequence fault).
  - L_OT: PRE# ← TMP302 OUT.
- **nCLR** net: TPS7A1633 PG (open-drain, 10 kΩ to VAUX, DELAY capacitor sized for ≥ 10 ms; the delay formula was not extracted: UNVERIFIED value) plus S1 to GND. At every VAUX power-up nCLR stays low for the PG delay. That clears the latches and masks the ADM1186's own start-up FAULT pulse (it powers up in SET FAULT, VERIFIED S2) and any TPS3700 output glitch during VDD rise. INFERENCE.
- **S1 RESTART/CLEAR** (tactile switch, generic): to GND from nCLR directly and from U3 MR# through a BAT54. While held: RUN low → orderly power-down. On release: latches cleared (if the cause has gone), then a 1.03 s off timer, then a normal start. It is also the field procedure for a hung scanner, replacing live re-plugging of J18 [P07 §6].
- **Thermal**: TMP302CDRLR (1.4-3.6 V; TRIPSET1 = VS, TRIPSET0 = GND → 100 °C; HYSTSET = VS → 10 °C; open-drain active-low; ±2 °C max; S13). Pull-up 47 kΩ to VAUX. Place it on the copper between the 5.3 V and 3.3 V power stages. A second footprint near U1 is optional. L_OT forces an orderly shutdown via MR# (thermal events are slow). The IC-level thermal shutdowns of the eFuses (S8, S10, S11) are a second layer: they collapse a rail, which the ADM1186 catches.

---

## 7. Fault table

| # | Fault | Detection | Action | Recovery | Indication |
|---|---|---|---|---|---|
| 1 | Bus connected reversed | Q1 blocked by U1 (to −60 V); D1 bidirectional does not conduct | Nothing is powered | Correct the wiring | VIN LED off (it sits after Q1) |
| 2 | Bus transient > 36.7 V | D1 clamps to ≤ 53.3 V at 11.3 A; U1 OVP at 27.7 V | U1 off for the event; VBUS_P sags; if below 20.5 V → orderly shutdown | Automatic (U1 auto-retry; U3 1.03 s) | none latched |
| 3 | Bus sustained > 27.7 V | U1 OVP | U1 off → VBUS_P decays → orderly shutdown | Automatic when < 25.9 V + 1.03 s | VIN on, RUN off |
| 4 | Bus brown-out < 20.5-20.8 V | U3 SENSE | nPOK low at once; 24 V off at 1 ms; logic + 12 V off at 4 ms; discharge | Automatic: bus > 22.3 V for 1.03 s | RUN, PWR_OK off |
| 5 | AC loss | AC-DC hold-up 16 ms (doc 02), then as #4 | As #4; if hold-up is short, ADM1186 all-off fallback | Automatic at next power-up (latches cleared by nCLR) | as #4 |
| 6 | Bus over-current | U1 6 A (12 A for ≈ 25 ms) | U1 limit, then off; auto-retry | Automatic | VIN on, others off |
| 7 | Rail OV at converter output | TPS3700 (≈ 20-30 µs incl. filter) | L_OV: all eFuses off, converters off, U1 SHDN, crowbar fired | Find the cause, then S1 | OV + PWR red |
| 8 | Gross OV at eFuse input | eFuse internal OVP (1.5 µs / 5 µs / 1.2 µs) | That eFuse opens; rail falls → ADM1186 fault (and TPS3700 already latched) | S1 | OV and/or PWR |
| 9 | Load-side OV (eFuse shorted, rail-to-rail short in the harness) | TL431 crowbar (4.11 V / 6.34 V) | SCR clamps; eFuse fast-trips; ADM1186 all-off | Inspect, then S1 | PWR (and OV if the converter side also rose) |
| 10 | Short / overload on 3.3 or 5.3 V | TPS25982 12.2 A / 25.6 A fast trip | eFuse latches off → UV → all-off | S1 | PWR |
| 11 | Short / overload on 12 or 24 V | TPS259474 / TPS26600 | eFuse trips → UV → all-off | S1 | PWR |
| 12 | Rail does not come up within 47 ms | ADM1186 blanking | All-off | S1 | PWR |
| 13 | 5.3 V lost while 3.3 V on | ADM1186 VIN2 (≈ 5 µs filter); SS34 meanwhile holds V5.3 ≥ V3.3 − VF | All-off | S1 | PWR |
| 14 | Bus dip during the power-up window | DOWN edge during power-up = ADM1186 internal fault | All-off | S1 (nuisance case) | PWR |
| 15 | PCB > 100 °C | TMP302 | Orderly shutdown via MR# | Cool below 90 °C, then S1 | TEMP |
| 16 | VAUX lost | ADM1186 UVLO; CTRL/EN pull-ups go to 0 V | Everything off (EN nodes need VAUX or the converter rails to be high) | Automatic with VAUX + nCLR | all off |
| 17 | Scanner hung (no watchdog) | not detectable | — | Press S1: orderly off, ≥ 1.03 s, restart | — |

---

## 8. Status LEDs and test points

**LEDs** (green = status, red = latched fault; 0603, generic, ≈ 1-2 mA):

| LED | Driven by | Resistor |
|---|---|---|
| VIN (green) | node IN → R → LED → GND | 10 kΩ: (24 − 2)/10k = 2.2 mA, 48 mW |
| RUN (green) | AO3400A, gate = RUN | 680 Ω from VAUX |
| 3V3 / 5V3 / 12V / 24V (green) | each rail (load side) → R → LED | 1.3 kΩ / 3.3 kΩ / 10 kΩ / 22 kΩ ≈ 1 mA each |
| PWR_OK (green) | AO3400A, gate = nPOK | 680 Ω from VAUX |
| OV, PWR, TEMP (red) | Q of each latch | 680 Ω |

Monitor header (R-MON-01/04): PG = nPOK through 1 kΩ; FAULT_OD = AO3400A whose gate is the BAT54-OR of the three Q outputs (100 kΩ gate pull-down), drain through 1 kΩ to the header; rail taps per doc 01 §13.

**Test points** (loop type with ground spring pads next to each; INFERENCE list):

| TP | Net | Purpose |
|---|---|---|
| TP-B1..B5 | IN, VBUS_P, VAUX, U1 FLT, U1 PGOOD | input stage |
| TP-S1..S6 | RUN, U3 CT, U3 SENSE, MR#, nCLR, S1 node | timer and hysteresis checks |
| TP-Q1..Q8 | OUT1..OUT4, BLANK_DLY, FAULT, PWRGD, SEQ_DONE | sequencer timing |
| TP-C1..C4 | CTRL_3V3, CTRL_5V3, CTRL_12, CTRL_24 | link matrix result |
| TP-E1..E8 | each eFuse EN node and eFuse input (converter side) | enable gating, converter-side OV |
| TP-R1..R4 | 3V3_OUT, 5V3_OUT, 12V_OUT, 24V_OUT at the header | ramp captures |
| TP-V1..V4 | each TPS3700 INB− | inject a voltage through 10 kΩ to test OV without raising a rail (doc 09) |
| TP-X1..X2 | each TL431 REF | inject to test the crowbar on a resistive load only |
| TP-P1..P2 | nPOK, RESET_HOLD_H node | reset-assist timing |
| TP-L1..L3 | Q of each latch | latch state |
| TP-B5 (scanner off) | 3V3_OUT with the 1394 cable plugged into a powered PC | back-feed check (§1.1 item 6) |

---

## 9. Parts of this layer (one per function, with alternatives)

| Function | Recommended | Alternatives (opened) | Source |
|---|---|---|---|
| Sequencer / UV monitor | ADM1186-1ARQZ | LM3880MF-1AA/NOPB (open loop, rejected); LTC2937; UCD90120A | S2; S1; S3; S4 |
| Bus monitor + restart timer, PG delay | TPS3808G01DBVR ×2 | — | S7 |
| OV comparator ×4 | TPS3700DDCR | — | S6 |
| Bus eFuse + reverse block | TPS26631PWPR + CSD18532Q5B + BSS138 | TPS16630PWPR (60 V eFuse, adjustable OVP, latch/auto-retry, no reverse FET driver) | S8, S26; S12 |
| 3.3 V eFuse | TPS259822LNRGER | — | S9 |
| 5.3 V eFuse | TPS259823LNRGER | — | S9 |
| 12 V eFuse (doc 05) | TPS259474LRPW (or ARPW) | — | S11 |
| 24 V eFuse (doc 05) | TPS26600PWPR | TPS16630PWPR | S10; S12 |
| Housekeeping 3.3 V | TPS7A1633DGNR | — | S15 |
| Fault latch ×3 | SN74LVC1G74DCUR | — | S14 |
| Thermal switch | TMP302CDRLR | TMP302BDRLR (80 °C set with VS/GND) | S13 |
| Crowbar reference ×2 | TL431BIDBZR | TLV431BIDBZR (1.24 V; VKA ≤ 6 V, too low for the 5.3 V crowbar) | S16; S17 |
| Crowbar driver ×2 | MMBT3906LT1G | — | S18 |
| Crowbar SCR ×2 | TS820-600B | TN1215-600B | S19; S20 |
| 3.3 → 5.3 V guard | SS34 (40 V, 3 A, IFSM 100 A, VF 0.5 V at 3 A, SMC) | — | S22 |
| Diode-OR (≈ 20 pcs) | BAT54 (30 V, 200 mA, VF ≤ 320 mV at 1 mA) | — | S23 |
| Logic / discharge FETs | AO3400A | 2N7002 for 24 V | S24; S25 |
| Input TVS | SMBJ33CA | — | S21 |

48 V bus note (INFERENCE): this layer is drawn for 24 V. On a 48 V bus, D1 SMBJ58CA would clamp at 93.6 V (S21), above U1's 67 V abs max. A 48 V version needs a different input stage and 60 V-rated eFuses on every bus-connected part.

---

## 10. Open points and deviations to resolve

1. **Deviations from `01-requirements.md`** (owner to decide): R-ACL-02 1 ms decay → proposed 15 ms (§5.3); R-PROT-04 3 retries → latch on first fault, retry as BOM option (§6.4); R-PG-01 24 V static window → not in PWRGD, because the 24 V UV must sit below bus-UV (§3.5); R-RAMP-04 1.0 s vs R-RAMP-06 1 s off → 1.03 s chosen (§5.4); R-ACL-02 "all together" → 24 V first by 3 ms, BOM link for literal compliance (§5.1).
2. Requirements passed to docs 03/05 and the 3.3 V document: converter bus-UVLO falling ≤ 16 V; open-drain PGOOD; RUN/EN pull-down by a diode from L_OV; eFuse EN nodes as specified in §3.6 (doc 05's 12 V divider kept; a BAT54 from CTRL_12 added).
3. Bench checks (add to doc 09): ADM1186 delay reference (§3.3 note); TPS3808 C_T spread; TPS25982 V_SD with the BAT54 drop; TPS26631 SHDN threshold; U1 SOA during 106 ms inrush; resistor pulse ratings for R_DIS; TS820 I²t against the capacitor dump; FireWire back-feed (TP-B5).
4. Real currents and the board's input capacitance decide ILIM, dVdt values, C_BULK and R_DIS. All values above use the doc 01 placeholders.
5. J_RST stays unconnected until the reset generator on SUCF01 is identified [L05 §4].

---

## 11. Sources opened in this session (part facts)

| Ref | Document | URL |
|---|---|---|
| S1 | TI LM3880 datasheet | https://www.ti.com/lit/gpn/LM3880 |
| S2 | ADI ADM1186 datasheet | https://www.analog.com/media/en/technical-documentation/data-sheets/adm1186.pdf |
| S3 | ADI LTC2937 product page | https://www.analog.com/en/products/ltc2937.html |
| S4 | TI UCD90120A product page | https://www.ti.com/product/UCD90120A |
| S5 | TPS38700 (search excerpts of datasheet mirrors only) | https://www.alldatasheet.com/datasheet-pdf/pdf/2122823/TI1/TPS38700801NRGER.html |
| S6 | TI TPS3700 datasheet | https://www.ti.com/lit/ds/symlink/tps3700.pdf |
| S7 | TI TPS3808 datasheet | https://www.ti.com/lit/ds/symlink/tps3808.pdf |
| S8 | TI TPS2663x datasheet | https://www.ti.com/lit/ds/symlink/tps2663.pdf |
| S9 | TI TPS25982 datasheet | https://www.ti.com/lit/ds/symlink/tps25982.pdf |
| S10 | TI TPS2660x datasheet | https://www.ti.com/lit/ds/symlink/tps2660.pdf |
| S11 | TI TPS25947 datasheet (TPS259474) | https://www.ti.com/lit/ds/symlink/tps25947.pdf |
| S12 | TI TPS1663x datasheet | https://www.ti.com/lit/ds/symlink/tps1663.pdf |
| S13 | TI TMP302 datasheet | https://www.ti.com/lit/ds/symlink/tmp302.pdf |
| S14 | TI SN74LVC1G74 datasheet | https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf |
| S15 | TI TPS7A16 datasheet | https://www.ti.com/lit/ds/symlink/tps7a16.pdf |
| S16 | TI TL431 datasheet | https://www.ti.com/lit/ds/symlink/tl431.pdf |
| S17 | TI TLV431 datasheet | https://www.ti.com/lit/ds/symlink/tlv431.pdf |
| S18 | onsemi MMBT3906 datasheet | https://www.onsemi.com/pdf/datasheet/mmbt3906lt1-d.pdf |
| S19 | ST TS820 product page; ST SCR selection guide (excerpt) | https://www.st.com/en/thyristors-scr-and-ac-switches/ts820.html ; https://www.st.com/resource/en/selection_guide/sgthyracs0920_v5.pdf |
| S20 | ST TN1215 / TYNx12 datasheet (excerpt) | https://www.st.com/resource/en/datasheet/tyn1012.pdf |
| S21 | Littelfuse SMBJ series datasheet | https://www.littelfuse.com/assetdocs/tvs-diodes-smbj-series-datasheet?assetguid=ba555e99-a12d-4f72-a0b6-86b06c67171e |
| S22 | Vishay SS32-SS36 datasheet | https://www.vishay.com/docs/88751/ss32.pdf |
| S23 | Nexperia BAT54 datasheet | https://assets.nexperia.com/documents/data-sheet/BAT54.pdf |
| S24 | AOS AO3400A datasheet | https://www.aosmd.com/res/datasheets/AO3400A.pdf |
| S25 | Nexperia 2N7002 datasheet | https://assets.nexperia.com/documents/data-sheet/2N7002.pdf |
| S26 | TI CSD18532Q5B product page | https://www.ti.com/product/CSD18532Q5B |

Project sources: `research/psu/README.md`, `07-startup-minload-protections.md`, `08-load-requirements-and-ripple-measurement.md`, `14-magamp-minload-ovp-deep-dive.md`, `04-contex-scanner-psu-reports.md`; `analysis/links/01-cpu-pins-chip-selects.md`, `05-boot-flash-reset-serial.md`; `design/psu-v2/01`, `02`, `03`, `05`.
