# PSU v2 for the HP Designjet 815mfp scanner (Contex GB67M, SUCF01): requirements specification

Versão em português (principal): [01-requirements.md](01-requirements.md)

Version 0.1, 5 Dec 2026. Status: draft, written before any current, pinout or envelope measurement. Nothing here has been built or tested.

## Resumo (pt-BR)

- Arquitetura já escolhida: fonte AC-DC comercial certificada (comprada no Brasil) entrega um barramento único de 12 V ou 24 V; uma placa de baixa tensão (PCBWay) gera 3,3 V, 5,3 V, 12 V e 24 V com conversores modernos, partida controlada, sinal de "power-good"/retenção de reset, proteção contra sobretensão e **sem carga mínima**.
- Tensões e tolerâncias vêm do manual Contex (seção 3.3): 3,3 V ±0,1; 5,3 V +0/-0,1 na fonte; 12 V +1/-0; 24 V ±1. Teto de corrente provisório: 10 / 10 / 2 / 0,3 A (valores da PPQ-1003D), até medirmos o consumo real.
- Requisitos de partida: rampa monotônica, no máximo 100 ms (FPGAs Altera) e, por alvo, 2 a 20 ms como numa fonte ATX, com a qual o scanner liga; o 386EX precisa de 4,5-5,5 V e o firmware não tem watchdog, então a placa nunca pode entregar uma tensão "meio caída".
- A placa deve aceitar o chicote original (JST VH, CN2 de 5 vias e CN3 de 8 vias), mas **toda pinagem está marcada como NÃO VERIFICADA** até medição com multímetro; o manual e a folha de dados numeram os pinos em sentidos opostos.
- O lado da rede fica numa fonte certificada porque só ela garante isolação reforçada, distâncias de escoamento e ensaios de segurança; a placa custom fica 100 % em extra-baixa tensão (SELV).
- Antes do layout, medir: corrente por trilho e por destino (J18, placa da lâmpada/motor, cabo de 4 fios da interface), pinagens, espaço físico do compartimento, tipo da placa de lâmpada (LME ou LMF) e tensão da rede no local.
- Inclui pontos de teste, conector opcional para o monitor ESP32 (sem pino de alimentação) e uma decisão provisória: barramento de 24 V (dedução, a confirmar no documento de arquitetura).

## 0. How to read this document

Labels used on every requirement and fact:

- **FACT**: stated in the service manual, a datasheet read by the research reports, the firmware, a photo, or measured on our unit (then marked "measured"). Forum reports are never FACT.
- **DEDUCTION**: engineering reasoning from facts; may be wrong; the basis is given.
- **UNKNOWN**: not known; must be measured or decided. Items in section 15 (OPEN DATA) block the layout.

Keywords: MUST = mandatory; SHOULD = strong recommendation, deviation needs a written reason; MAY = optional.

Source abbreviations (all paths relative to `/home/claude/repo/` unless absolute):

| Tag | File |
|---|---|
| MAN | `/home/claude/agents/placa/man.txt` (Contex FSG/MTM/001 060511 + addendum FSG/MTM/002 + parts list SOG/PLS/013); line numbers given as `MAN L1519` |
| COMP | `/home/claude/agents/placa/componentes.md` (board component and power-tree notes) |
| FIND | `docs/en/hp815mfp-findings.md` |
| LOG | `docs/en/hp815mfp-test-log.md` |
| UPD | `docs/en/hp815mfp-updates-2026-12-05.md` |
| CHK | `docs/en/hp815mfp-bench-checklist.md` |
| P-README, P01, P04, P07, P08, P09, P10, P14 | `research/psu/README.md`, `research/psu/01-...md`, `04-...`, `07-...`, `08-...`, `09-...`, `10-...`, `14-...` |
| L01, L05 | `analysis/links/01-cpu-pins-chip-selects.md`, `analysis/links/05-boot-flash-reset-serial.md` |
| ESP | `tools/esp32-monitor/scanner_monitor.ino` |

## 1. Context and goal

**C-1** The scanner is an HP Designjet 815mfp, nameplate Contex GB67M, UL Listed I.T.E. E125496; main board sticker SUCF01. FACT (UPD §1; FIND §1).

**C-2** The original supply is a Mean Well PPQ-1003D (+3.3 V 10 A, +5 V 10 A, +12 V 2 A, +24 V 0.3 A, 114.2 W, FAN4803CP-2 controller), PCB PPQ-1003-R4, stamp 0309. It is discontinued with no drop-in replacement. FACT (FIND §1; P01 §2, §6; P-README round 2). Contex spare part "Switch Mode Power Supply, Adjusted" 0080A058R01 is listed for the PPQ-based models. FACT (MAN L9481, L9581-9582).

**C-3** Fault being designed out: the scanner often does not start with the PPQ-1003D and starts after repeated re-plugging of J18; it starts first time on a PC ATX supply (n=1). The mechanism is not proven; candidates are 5 V under the 2 A minimum load while the board is in reset, slow or non-monotonic ramp, mag-amp 3.3 V start-up behaviour, OVP latch, contact resistance and board-side reset sensitivity. FACT for the symptoms (LOG session 1; FIND §2); mechanisms DEDUCTION (P-README synthesis; P07 §7; P14 §7).

**C-4** Architecture fixed by the owner (input to this document, not re-opened here): certified off-the-shelf AC-DC unit bought in Brazil, one intermediate bus (12 V or 24 V), custom low-voltage PCB fabricated and assembled by PCBWay generating the scanner rails, with controlled sequencing, power-good / reset-hold signal, OVP, and no minimum-load requirement.

## 2. Load map: rails and where each goes

| Rail | Loads (manual) | Physical path in our unit | Label / source |
|---|---|---|---|
| +3.3 V | SUC (main board "+3": LCX/LVT logic, SRAM, FLEX EPF6016A VCCINT/VCCIO, APEX VCCIO; probably the input of the 1.8 V LDO for APEX core), CBE/CBF camera boards, IMB/IMD interface board (TSB43AA82 FireWire, single 3.3 V supply), SKD panel | J18 to SUC; separate lead to the interface board; cameras via SUC | Loads FACT (MAN L1558; MAN L2209; COMP §2; P10 §1.1). Interface board fed directly from the PSU: FACT (FIND §1, "3.3 V from the PSU via J2"; P10 L84). APEX core LDO input from 3.3 V: DEDUCTION (COMP §2) |
| +5.3 V ("5V") | LME/LMx, CBE/CBF, SUC, IMB/IMD, MDA | J18 to SUC, where it becomes 5V_CAM (to cameras/MDA) and "+5" (CPU, about 0.24 V lower through an unidentified element); LMx J10 pin 4; interface board (R34 top +5.3 V) | Loads FACT (MAN L1560; MAN L2205-2210; MAN L1644; MAN L2468). +5 = 5V_CAM minus 0.24 V (PPQ) / 0.33 V (ATX): FACT measured, element UNKNOWN (FIND §2; COMP §2). 386EX powered from +5: DEDUCTION (COMP §2) |
| +12 V | LMx, CBE/CBF (CCD and camera motor), fan, MDA (ATAC elevation motor) | J18 to SUC, where it becomes 12V_CAM; LMx J10 pin 5; fan via LMx (J7 on LME, J13/J14 on LMF) under NTC speed control | Loads FACT (MAN L1563-1565; MAN L2205; MAN L1645; MAN L1773-1775; MAN L8067-8069). Fan powered through LMx, not directly: DEDUCTION. Whether our unit has ATAC/MDA: UNKNOWN |
| +24 V | Stepper motor driver on LMx only | LMx J10 pin 6 | FACT (MAN L1567; MAN L1646) |
| Local on SUC | APEX_SUP 1.8 V ±0.1, APEX_PLL 1.8 V ±0.05 (from on-board regulators, not from the PSU) | Not our output | FACT (MAN L2211; COMP §2) |
| Local on LMx | -5 V (from 12 V), ±200 V lamp drive generated from mains | Not our output; the fluorescent lamp is driven from the mains side of LMx | FACT for LME (MAN L1647-1649, Fig. 3-3 MAN L1800-1850); lamp power not drawn from our rails: DEDUCTION |

**C-5** Lamp/motor board type in our unit: UNKNOWN. The manual has LMEA (Cougar/Chroma Tx families) and LMFA (XL 42 family, which has a different connector set and "+3.3 V supplied from the LMF board"). Our scanner has a 42" ruler (UPD §1). Before layout the owner MUST read the board marking, because with an LMF board the 3.3 V path to SUC may run through the lamp board. FACT for both manual statements (MAN L1631-1650; MAN L8001-8020, L8239, L8324-8325); relevance to our unit UNKNOWN.

**C-6** Measured baseline on our board with the PPQ, good start (4 Dec 2026): 12V_CAM 12.19 V, 5V_CAM 5.27 V, +3 3.23 V, +5 5.03 V, APEX_SUP 1.79 V. Failed start: +5 = 4.95 V. With an ATX supply (starts first time): 5V_CAM 4.98 V, +5 4.65 V, +3 3.16 V. FACT, measured, n=1 (LOG session 1; FIND §2).

## 3. Intermediate bus (decision criteria)

**R-BUS-01** (MUST) The bus voltage SHALL be chosen in `02-architecture` from 12 V or 24 V using these criteria: (a) the 12 V output needs +1/-0 V (12.0-13.0 V) and the 24 V output ±1 V; (b) bus current at the provisional ceiling; (c) converter topology for each rail (buck only, or buck plus boost); (d) consequence of a shorted high-side switch on the 3.3 V rail. DEDUCTION.

**R-BUS-02** (info) Provisional ceiling output power = 3.3 x 10 + 5.3 x 10 + 12 x 2 + 24 x 0.3 = 117.2 W (the PPQ itself is rated 114.2 W total). At an assumed 88 % PCB efficiency the bus delivers about 133 W: about 5.6 A at 24 V or 11 A at 12 V. DEDUCTION (arithmetic on P01 §2).

**R-BUS-03** (info) Provisional preference: **24 V bus**. Reasons: half the bus current; all low rails become buck conversions; the 24 V rail (±1 V) can be a protected pass-through from a 24 V AC-DC set at about 24.0-24.5 V; a 12 V pass-through would inherit the AC-DC tolerance and cable drop against a strict 12.0 V lower limit, so 12 V would need its own regulator anyway. Counter-argument: a shorted buck switch exposes the 3.3 V loads to 24 V instead of 12 V; both exceed the 4.6 V absolute maximum of the FPGAs, so the crowbar of R-PROT-03 is needed either way. DEDUCTION.

## 4. Output voltage and tolerance per rail

Tolerances are the manual's; set-points are chosen inside them. "At the output connector" means at the PCB header pins, which replace the PPQ's CN2/CN3.

| ID | Rail | Manual tolerance (measuring point) | Required set-point and static window at the output connector (line, load 0-ceiling, temperature, ageing) | Label / source |
|---|---|---|---|---|
| R-V-01 | 3.3 V | +3.3 V ±0.1 V at PSU CN3 (MAN L1520); "+3" ±0.1 on SUC (MAN L2209); +3.3V_D1 ±0.1 on IMD (MAN L2469); FLEX/APEX VCCIO 3.00-3.60 V (P08 §1) | 3.30 V, window 3.26-3.34 V | Tolerance FACT; set-point DEDUCTION (leaves about 60 mV for harness drop and transients inside ±0.1 V) |
| R-V-02 | 5.3 V | +5.3 V +0/-0.1 V at PSU CN2 (MAN L1522); no more than 5.3 V at the SMPS and no less than 5.1 V at the camera board (MAN L1532-1534); 5V_CAM +5.3 +0/-0.2 and +5 = 5.1 +0.1/-0.2 on SUC (MAN L2207-2210); 386EX 4.5-5.5 V (P08 §2) | 5.27 V, window 5.22-5.30 V | Tolerance FACT; set-point DEDUCTION: +5 sits 0.24-0.33 V below 5V_CAM (C-6), and an L-class 5 V supervisor may trip anywhere from 4.50 to 4.75 V (P08 §4), so 5V_CAM must stay at or above about 5.1 V at all times |
| R-V-03 | 12 V | +12 V +1/-0 V (MAN L1523, L2205, L1645); Fig. 3-1 prints ±0.5 V (MAN L1608) | 12.40 V, window 12.20-12.60 V | Tolerance FACT (two conflicting manual values); set-point DEDUCTION: satisfies both readings (12.0-12.5 V overlap) |
| R-V-04 | 24 V | +24 V ±1 V (MAN L1524, L1646) | 24.0 V, window 23.5-24.5 V | Tolerance FACT; set-point DEDUCTION |

**R-V-05** (MUST) Dynamic window (load steps of 50 % of the actual measured maximum, 1 A/µs on 3.3 V and 5.3 V): 3.3 V stays within 3.20-3.40 V; 5.3 V within 5.10-5.40 V; 12 V within 12.0-13.0 V; 24 V within 23-25 V. DEDUCTION (manual limits used as the transient envelope; 5.10 V floor from R-V-02).

**R-V-06** (SHOULD) 3.3 V and 5.3 V SHOULD support optional remote sense (Kelvin) pins, default local sense selected by 0 Ω links, so the set-point can be held at J18 once its pinout is known. DEDUCTION (P09 §6 shows about 0.3 V lost between supply and board on the ATX set-up).

**R-V-07** (MUST) If an adjustment is provided (trimmer or resistor option) on 3.3 V or 5.3 V, its full range MUST stay below the OVP minimum trip of the same rail by at least 5 %. The PPQ's 3.3 V adjust range (3.14-3.63 V) overlapped its OVP window (from 3.6 V); this must not be repeated. FACT for the PPQ overlap (P14 §4.3); requirement DEDUCTION. Adjust range SHOULD be no wider than ±5 %.

## 5. Current per rail

Real currents are **not measured** (FIND open question 8; `docs/en/open-questions.md` item 8). Until they are, the original ratings are the ceiling.

| ID | Rail | Continuous ceiling | Short-term peak to deliver without tripping | Basis |
|---|---|---|---|---|
| R-I-01 | 3.3 V | 10 A | 13 A for 100 ms (start-up charging of board capacitance) | Rated 10 A, range 0-15 A: FACT (P01 §2). Peak value DEDUCTION |
| R-I-02 | 5.3 V | 10 A | 13 A for 100 ms | Rated 10 A, range 2-15 A: FACT (P01 §2). Peak DEDUCTION |
| R-I-03 | 12 V | 2 A | 3 A for 500 ms (camera DC gear motor, fan, ATAC motor start) | Rated 2 A, range 0.2-3 A: FACT (P01 §2). Motor loads FACT (MAN L1563-1565; MAN L9496 "DC Gear Motor, 12V (Camera)"). Peak DEDUCTION |
| R-I-04 | 24 V | 0.3 A | 1 A for 500 ms (stepper) | Rated 0.3 A, range 0-1 A: FACT (P01 §2). Peak DEDUCTION |

**R-I-05** (MUST) No minimum load on any rail: every rail regulates within section 4 from 0 A to its ceiling, with no preload resistor needed and no change of behaviour at light load. FACT for the owner's requirement (C-4); motivation: PPQ minimums 2 A on 5 V and 0.2 A on 12 V, and the mag-amp 3.3 V losing headroom when 5 V is under its minimum (FACT P01 §2; DEDUCTION P14 §2.3, §7).

**R-I-06** (SHOULD) Converters for 3.3 V, 5.3 V and 12 V SHOULD run in forced fixed-frequency PWM (no pulse skipping or burst mode) so that light load does not create low-frequency ripple on the CCD and FireWire supplies. DEDUCTION (P10 §1; R-RIP below).

**R-I-07** (MUST) The total of continuous ceilings MAY exceed the AC-DC rating only if R-AC-02 is met with measured currents; until measurement, the AC-DC unit MUST be sized for the full 117.2 W ceiling plus PCB losses. DEDUCTION.

## 6. Start-up ramp requirements of the loads

Facts from the loads:

- Altera APEX 20KE and FLEX 6000: VCC rise at most 100 ms and **monotonic**; any VCCINT/VCCIO order tolerated; if VCC "begins to fail" in user mode the FPGA stops and must be reconfigured (FACT, P08 §1.1-1.3).
- Intel386 EX (25 MHz, 5 V part): VCC 4.5-5.5 V, absolute maximum 6.5 V; RESET (pin 110, active high, Schmitt) high for at least 16 CLK2 cycles (320 ns); behaviour below 4.5 V without reset undefined; the RESET pin has no noise filter and needs a clean signal (FACT, P08 §2; L05 §2 step 0; L01 §8).
- No watchdog is enabled or serviced by the firmware; a CPU that leaves reset badly stays hung until power is cycled (FACT for the code, L01 §8, L05 §2.4; consequence DEDUCTION, L05 §2.5).
- Reset generator not identified (IC57 main candidate) (UNKNOWN, L05 §4; FIND §1).
- Board accepts the ATX supply: ATX requires 0.1-20 ms rise, smooth positive slope 10-90 %, overshoot under 10 %, +12 V and +5 V never below +3.3 V, 3.3 V in regulation within 20 ms of them (FACT for the ATX guide, P08 §6.3, P07 §4; acceptance by the board FACT measured n=1, LOG test 3).
- PPQ promises 800 ms set-up, 50 ms rise, no monotonicity or order guarantee, no power-good (FACT, P01 §2; P08 §6.1).
- TSB43AA82 class PHYs: reset at least 2 ms after the supply is stable (sibling-part figure, UNVERIFIED for the exact chip; P10 summary and §1).

Requirements:

**R-RAMP-01** (MUST) Each output rises monotonically (no negative slope, no plateau-and-reversal, no restart) from 0 V to its window, with the 10-90 % time between 2 ms and 20 ms. DEDUCTION: inside the FPGA 100 ms limit (FACT) and inside the ATX range the board is known to accept.

**R-RAMP-02** (MUST) Turn-on overshoot at most 3 % on 3.3 V and 5.3 V, 5 % on 12 V and 24 V, at any load from 0 A to the ceiling and with the output capacitance of R-RAMP-05. DEDUCTION (5.3 V has a +0 limit; 3.3 V OVP margin; ATX allows 10 %).

**R-RAMP-03** (MUST) Pre-bias safe start: if an output is already partly charged (residual charge or back-feed from another rail through the board), its converter MUST NOT sink current or pull it down during start. DEDUCTION (back-powering through protection structures, P07 §6; residual charge prevents a proper reset, P07 §4).

**R-RAMP-04** (MUST) All rails reach their windows within 1.0 s of the bus becoming valid, and within 2 s of AC switch-on including the AC-DC set-up time. DEDUCTION (the PPQ took 800 ms; P09 §5 notes 1-2 s start delay at 127 V on some single units).

**R-RAMP-05** (MUST) Start-up MUST meet R-RAMP-01/02 with an external capacitive load per rail up to at least 4.7 mF on 3.3 V and 5.3 V, 1 mF on 12 V and 470 µF on 24 V (board decoupling plus harness). DEDUCTION; values to be revised once the board's input capacitance is estimated (OPEN DATA).

**R-RAMP-06** (MUST) A restart is allowed only after every output has been actively discharged below 10 % of nominal and has stayed off for at least 1 s. DEDUCTION (residual charge above the POR lower threshold prevents a proper reset, P07 §4; no watchdog, L05 §2.4).

## 7. Sequencing

**R-SEQ-01** (MUST) Default sequence ("ATX-like"): 3.3 V, 5.3 V and 12 V start together from one common enable; during the ramp 5.3 V and 12 V MUST NOT be lower than 3.3 V minus 0.2 V; all three reach their windows within 20 ms of each other; 24 V (motor) starts no earlier than 3.3 V and 5.3 V are in window. DEDUCTION: copies the ATX order that the board accepts (FACT P08 §6.3; LOG test 3); FPGAs tolerate any order (FACT P08 §1); the PPQ derived all rails from one converter so they rose together (DEDUCTION P09 §5).

**R-SEQ-02** (MUST) The order and the delays (0-50 ms per rail) MUST be changeable by BOM options (resistors, capacitors, 0 Ω links) without a layout change, so a different sequence can be tried if bench captures demand it. DEDUCTION (the board's real sequencing need is UNKNOWN, P09 §8).

**R-SEQ-03** (MUST) Power-down: all rails are switched off together and actively discharged; during decay 3.3 V MUST NOT exceed 5.3 V by more than 0.3 V. DEDUCTION (back-powering risk, P07 §6; 386EX on +5 with 3.3 V logic, COMP §2).

**R-SEQ-04** (MUST) Sequencing, supervision and protection MUST work without firmware (supervisor/sequencer hardware). If a microcontroller is fitted for indication or logging, it MUST NOT be in the path that enables, sequences or protects the rails. DEDUCTION (the scanner has no watchdog; the supply must not add a second software failure point).

## 8. Power-good and reset-hold

**R-PG-01** (MUST) Internal PG: asserted only when all four rails are inside their static windows (section 4) and the bus is above its undervoltage threshold; asserted after a delay of 200 ms (BOM option 100-500 ms) after the last rail enters its window. DEDUCTION (ATX PWR_OK delay 100-500 ms, P07 §4; supervisor timeouts 120-560 ms, P08 §4).

**R-PG-02** (MUST) PG deasserts within 50 µs when any rail leaves a window 5 % wider than its static window, or when the bus falls below its warning threshold (R-ACL-02). DEDUCTION.

**R-PG-03** (MUST) A RESET_HOLD output MUST be provided, derived from PG, available in two BOM-selectable forms: (a) push-pull active-high, 5 V logic, monotonic edges with rise/fall under 1 µs, for direct use on a reset line like the 386EX RESET (active high, no noise filter); (b) open-drain active-low, for the manual-reset input of a supervisor. Default: not connected to the scanner. FACT for the 386EX reset polarity and cleanliness need (L05 §2, §4; P08 §2); requirement DEDUCTION. Where to inject it on SUCF01 is UNKNOWN until the reset generator is identified (L05 §4; open question 3).

**R-PG-04** (MUST) PG (open-drain, external pull-up only) is also routed to the monitoring header (section 13) and to a front LED.

**R-PG-05** (info) Expectation: with clean, monotonic, ATX-like ramps and no minimum load, the board's own reset generator may suffice and RESET_HOLD may never need wiring. DEDUCTION (ATX starts the board, LOG test 3).

## 9. Ripple and noise

Facts: PPQ spec 100 mVp-p on 3.3/5 V, 150 mVp-p on 12/24 V, 20 MHz, 12" twisted pair, 0.1 µF + 47 µF (P01 §2; P08 §6.1-6.2). ATX limits 50 mVp-p on 3.3/5 V and 120 mVp-p on 12 V, and the board works on ATX (P08 §6.3, §8 row 11). 12 V and 5.3 V feed the CCD camera boards (MAN L1891-1893). TSB43AA82 runs from 3.3 V with only local ferrite/capacitor filtering (P10 §1.1, L84).

**R-RIP-01** (MUST) Ripple and noise, measured with Mean Well's method at the output connector, at any load 0 A to ceiling: 3.3 V ≤ 30 mVp-p; 5.3 V ≤ 30 mVp-p; 12 V ≤ 50 mVp-p; 24 V ≤ 100 mVp-p. DEDUCTION (better than the ATX reference, because the CCD and the FireWire PHY sit on these rails).

**R-RIP-02** (MUST) No component at twice mains frequency (100/120 Hz) above 10 mVp-p on 3.3 V and 5.3 V at full load and 90 VAC input. DEDUCTION (low-frequency ripple from a weak primary caused a collapsing 3.3 V in a documented case, P14 §6 case 1).

**R-RIP-03** (SHOULD) Switching frequencies fixed, at or above 300 kHz, and not equal to or a low multiple of the CCD line rate or the 24.576 MHz FireWire clock. CCD line rate UNKNOWN; DEDUCTION.

## 10. Protection

**R-PROT-01** (MUST) OVP per rail, independent of the regulation loop (separate reference and comparator), thresholds:

| Rail | OVP trip (min-max over tolerance) | Load limit it protects | Original PPQ | Label / source |
|---|---|---|---|---|
| 3.3 V | 3.70-3.90 V | FLEX/APEX VCCIO abs. max 4.6 V; VCCIO recommended max 3.60 V; TSB-class PHY 3.6 V max | 3.6-4.3 V, latching | Load limits FACT (P08 §1.1-1.2; P10 §1.1 sibling PHY); threshold DEDUCTION |
| 5.3 V | 5.85-6.10 V | 386EX abs. max 6.5 V; camera and interface board limits UNKNOWN | 5.75-6.75 V, latching | FACT (P08 §2; P01 §2); threshold DEDUCTION |
| 12 V | 13.8-14.4 V | Manual max 13.0 V; CCD/motor abs. max UNKNOWN | none listed | DEDUCTION |
| 24 V | 27.0-28.0 V | Manual max 25 V; stepper driver abs. max UNKNOWN | none listed | DEDUCTION |

**R-PROT-02** (MUST) OVP response: any rail over its threshold for more than 20 µs shuts **all** rails off (common shutdown), deasserts PG, latches, and lights a fault LED. Reset of the latch by removing the bus (AC off) or by a local push-button. DEDUCTION (filter against harmless transients, P14 §4.1 Billings; latch matches the original behaviour, P01 §2).

**R-PROT-03** (MUST) Protection against a shorted high-side switch: on the 3.3 V and 5.3 V rails a crowbar (SCR or MOSFET) MUST clamp the rail below the R-PROT-01 range within 10 µs of OV detection, and the bus input element (eFuse/load switch plus fuse) MUST open so that the crowbar current is interrupted. The crowbar MUST survive until the input element opens. DEDUCTION (a 12 V or 24 V bus on a 3.3 V rail would exceed the 4.6 V absolute maximum of the FPGAs, P08 §1).

**R-PROT-04** (MUST) Overcurrent per rail: limit at 120-140 % of the continuous ceiling (after the R-I peak allowances); sustained overcurrent (> 200 ms) or short circuit shuts all rails off; up to 3 automatic retries at ≥ 1 s intervals with full discharge (R-RAMP-06), then latch. DEDUCTION (the PPQ used 105-135 % constant-current limiting with auto recovery, P01 §2; motors and capacitive loads need constant-current behaviour at start, P07 §3).

**R-PROT-05** (MUST) Bus input: fuse rated for the bus; reverse-polarity protection; TVS clamp; inrush limit so that the PCB's input capacitance stays within the AC-DC unit's rated capacitive load. DEDUCTION.

**R-PROT-06** (SHOULD) Over-temperature: PCB shuts down all rails above a hot-spot temperature that keeps all parts within ratings, and restarts only after cooling plus R-RAMP-06. The PPQ had none. FACT for the PPQ (P01 §2); requirement DEDUCTION.

## 11. Inrush, hot-plug and AC loss

**R-HP-01** (MUST) The scanner-side connectors are **not** hot-pluggable; the PCB MUST nevertheless survive a live plug or unplug of its output connectors without damage (TVS on each rail, current limit). Live re-plugging must stop as a field practice. FACT for the risks (P07 §6: random mating order, tin contacts must not break current, RLC ringing); requirement DEDUCTION.

**R-HP-02** (MUST) The bus connector between AC-DC and PCB MUST be keyed and polarised.

**R-ACL-01** (MUST) Hold-up: with AC removed at full load, all rails stay inside their static windows for at least 16 ms (the PPQ's 16-18 ms). This may come from the AC-DC unit's own hold-up plus PCB bus capacitance. FACT for the PPQ figure (P01 §2); requirement DEDUCTION.

**R-ACL-02** (MUST) Brown-out behaviour: when the bus falls below a warning threshold, PG deasserts first; then, at least 1 ms later and before any rail leaves its static window, all rails are switched off together and discharged (R-SEQ-03). The rails MUST NEVER sit for more than 1 ms between "in window" and "below 10 %" (no partial brown-out). DEDUCTION: a dip below 4.5 V on the CPU rail that does not produce a reset can hang a CPU that has no watchdog (P08 §4; L05 §2.4-2.5).

**R-ACL-03** (MUST) Restart after AC loss follows R-RAMP-06 and requires the bus to be continuously valid for ≥ 200 ms (undervoltage lock-out with hysteresis), so a chattering mains switch or a slowly rising variac cannot produce repeated partial starts. DEDUCTION (input chatter causes false trips and repeated starts, P07 §3).

**R-ACL-04** (MUST) Inrush seen by the mains: the AC-DC unit's cold-start inrush SHOULD not exceed the original's 40-50 A. FACT for the original (P01 §2; FIND §2); requirement DEDUCTION.

## 12. Connectors and pinouts

All pinouts below are **UNVERIFIED** until measured with a meter on our harness and board.

**C-7** PPQ connectors (datasheet numbering): CN1 JST B3P-VH: 1 AC/L, 2 no pin, 3 AC/N. CN2 JST B5P-VH: 1-3 +5 V, 4 +12 V, 5 +24 V. CN3 JST B8P-VH: 1-3 +3.3 V, 4-8 COM. Mating housing JST VHR, terminal SVH-21T-P1.1. FACT (P01 §3).

**C-8** Manual numbering of the same headers: CN2 pin 1 = 24 V, pin 2 = 12 V, pins 3-5 = 5.3 V; CN3 pins 6-8 = 3.3 V, pins 1-5 = GND. FACT (MAN L1519-1524). The two numberings are mirror images, which is consistent with the same physical pins counted from opposite ends: DEDUCTION. The physical pin functions MUST be confirmed with a meter before layout (P01 §3; P14 §8 step 0).

**C-9** Scanner side: J18 on SUC is a Molex Mini-Fit Jr 2x4, pinout not in the manual: UNKNOWN (FIND §1; COMP §2-3). LME J10: pin 4 +5.3 V, pin 5 +12 V, pin 6 +24 V, pins 1-3 not given (FACT for LME, MAN L1644-1646; UNKNOWN for our lamp board, C-5). Interface board: a separate 4-wire lead carrying 3.3 V and probably 5.3 V: pinout UNKNOWN (P09 §8; FIND §1; 5.3 V from MAN L2468 is a DEDUCTION for the lead). Fan: on LMx J7 (LME; text extraction suggests 1-2 NTC, 3-4 fan) or J13/J14 (LMF): UNVERIFIED (MAN L1820-1830, L8069). J19 (2-3 way, next to J18): function UNKNOWN (COMP §3).

**C-10** How the PPQ's CN2/CN3 wires split into J18, LMx J10 and the interface lead (splices, double-crimped terminals, separate housings): UNKNOWN.

Requirements:

**R-CON-01** (MUST) Primary outputs: one JST B5P-VH and one JST B8P-VH header with the **same physical pin functions as the PPQ-1003D**, so the original harness plugs in unchanged. DEDUCTION (keeps J18, LMx and interface wiring untouched; FACT that the harness ends in VHR housings, P01 §3; P07 §1).

**R-CON-02** (MUST) The PCB MUST NOT assume the datasheet or the manual numbering: the header footprints are placed only after C-8 is resolved by measurement, and the silkscreen MUST print the rail name at each pin, not only a number.

**R-CON-03** (SHOULD) Footprints (default unpopulated) for a second set of outputs on Molex Mini-Fit Jr (for a future new harness straight to J18), with at least two contacts per rail for 3.3 V, 5.3 V and GND. DEDUCTION (Mini-Fit Jr 7 A per circuit with 16-18 AWG in 7-10 circuit housings, 30 mating cycles durability, P07 §5).

**R-CON-04** (MUST) Current per contact: ≤ 5 A per JST VH contact and ≤ 5 A per Mini-Fit contact at the ceiling; with three VH contacts per rail (as on the PPQ) 10 A gives 3.3 A per contact. DEDUCTION; JST VH catalogue rating not read in local material (UNKNOWN; check before layout).

**R-CON-05** (MUST) Bus input: screw terminal or keyed power connector rated ≥ 1.5 x the bus current at the ceiling, with a separate PE/chassis point only if R-SAFE-05 requires it.

**R-CON-06** (MUST) The AC input of the AC-DC unit connects to the existing AC lead that fed PPQ CN1 (3-pin JST VH, L and N with the middle position empty). The mains path upstream (Power Entry Module, RFI filter, and on LME-based models through LMx J1 "to SMPS") is FACT for the manual models (MAN L9575-9576; MAN L1800-1810) and UNKNOWN for our unit: trace it.

## 13. Monitoring header for the ESP32 rail monitor

Facts from the tool: classic ESP32, ADC on GPIO34 (3.3 V rail, divider 10k/10k, factor 2.0) and GPIO35 (5 V rail, divider 22k/10k, factor 3.2); pin voltage must stay below 2.4 V; ESP32 powered only from the PC's USB; ground to GND_T1 or GND2; **never** connect the ESP32's 3V3 or 5V/VIN pins to the scanner; the tool sees events of a fraction of a millisecond, not fast noise. FACT (ESP header comment and constants; LOG "Tools built for the tests").

**R-MON-01** (MUST) A keyed 2.54 mm header (e.g. 2x5) with: 2 x GND; divided taps of 3.3 V, 5.3 V, 12 V, 24 V and the bus; PG; FAULT. **No supply pin** of any kind. DEDUCTION from FACT above.

**R-MON-02** (MUST) Scaling: the worst-case OVP maximum of each rail maps to ≤ 2.0 V at the header. To stay compatible with the existing sketch, 3.3 V uses factor 2.0 (3.90 V → 1.95 V) and 5.3 V factor 3.2 (6.10 V → 1.91 V); 12 V factor 8.0 (14.4 V → 1.80 V); 24 V and bus factor 16.0 (28 V → 1.75 V). Divider tolerance 0.1 %, factor printed on the silkscreen. DEDUCTION.

**R-MON-03** (MUST) Each tap: Thevenin source impedance ≤ 10 kΩ, series resistor ≥ 1 kΩ plus clamp to protect an ESP32 input with the ESP32 unpowered, bandwidth ≥ 10 kHz (RC). DEDUCTION.

**R-MON-04** (MUST) PG and FAULT as open-drain outputs with a series resistor; the pull-up is on the ESP32 side (to its own 3.3 V). DEDUCTION.

**R-MON-05** (MAY) Header pins arranged so the existing two-channel wiring (GPIO34 = 3.3 V, GPIO35 = 5 V) maps to adjacent pins; extra channels go to other ADC1 inputs in a later sketch revision.

## 14. Mechanical, thermal, mains, safety, serviceability, test points

### 14.1 Mechanical envelope

**C-11** Original PPQ: 177.8 x 107.95 x 40 mm plus up to 3 mm lead protrusion; 4 holes of 3.96 mm on a 165.1 x 95.25 mm pattern; M1 hole is the safety ground. FACT (P01 §3). It sits on a "mounting console" fixed by two screws and on an insulation sheet (part 6738A201R01). FACT (MAN L6425-6427; MAN L9573). The real free volume of the PSU bay is UNKNOWN (P09 §8).

**R-MECH-01** (SHOULD) The PCB, or a carrier plate holding the PCB and the AC-DC unit, mounts on the original four-hole pattern (165.1 x 95.25 mm) so the console is reused without drilling. DEDUCTION.

**R-MECH-02** (MUST) Total height and footprint fit the measured bay (OPEN DATA), with ≥ 5 mm insulation or clearance below the PCB and about 10 mm around open-frame mains parts. FACT for Mean Well's open-frame installation guidance (P01 §5); requirement DEDUCTION.

**R-MECH-03** (MUST) The assembly stays removable with the same tools as the original (the console is moved for stepper-motor service on some models). FACT for the service step (MAN L6425-6427); requirement DEDUCTION.

### 14.2 Thermal environment

**C-12** The scanner has a cooling fan (92 mm on some models) with NTC speed control and a dust filter, and a note "Airflow into scanner" on the wiring diagrams; whether the PSU bay is in the airflow is UNKNOWN. FACT (MAN L1773-1775, L6520-6527, L9558-9560, L7094). The PPQ was rated 100 % load to 50 °C with 17 CFM, and only 70 % up to 40 °C in natural convection. FACT (P01 §2). No ambient specification for the scanner was found in the manual: UNKNOWN.

**R-TH-01** (MUST) Deliver the full ceiling continuously at 50 °C ambient in natural convection, with every part inside its rating and electrolytic capacitors at a hot-spot giving ≥ 10 years at that temperature (105 °C rated long-life or polymer types). DEDUCTION (no airflow can be assumed until measured).

**R-TH-02** (SHOULD) The AC-DC unit is chosen with its derating applied for 50 °C ambient in convection. DEDUCTION.

### 14.3 Mains

**R-MAINS-01** (MUST) Universal input 90-264 VAC, 50/60 Hz, no voltage-selector switch, active PFC. FACT that the original had 90-264 VAC and PFC (P04 §4; P01 §2); São Paulo mains normally 127 V (P09 §5); Brazil also uses 220 V; the voltage at the owner's site is UNKNOWN. Requirement DEDUCTION (a selector switch can be set wrong).

**R-MAINS-02** (MUST) Full performance (sections 4-11) from 100 VAC upwards, and at 90 VAC with any derating stated by the AC-DC maker. DEDUCTION.

### 14.4 Safety and certification

**R-SAFE-01** (MUST) Everything connected to mains is inside the certified AC-DC unit. The custom PCB carries only the bus and the scanner rails (SELV / ES1, all below 60 V DC). DEDUCTION.

**R-SAFE-02** (MUST) The AC-DC unit MUST be certified to IEC/UL 62368-1 (or IEC/UL 60950-1) with a CB report, Class I (PE terminal), reinforced insulation input-output, leakage current ≤ 1 mA at 240 VAC (the PPQ figure), conducted emissions Class B. FACT for the PPQ's ratings (P01 §2, §7: UL60950-1, TUV EN60950-1, 3 kVAC I/P-O/P, < 1 mA leakage, EN55022 Class B); requirement DEDUCTION. Whether an INMETRO marking applies to this product category in Brazil was not researched: UNKNOWN.

Why the mains side must be certified (DEDUCTION): the scanner as a whole is UL-listed I.T.E. with a recognized-component supply (UPD §1; P01 §7); the isolation barrier, creepage, clearance, hi-pot, fault and temperature tests of a mains converter cannot be done or certified on a one-off PCBWay board; the original PSU sits beside the LMx board whose left half carries mains and ±200 V lamp drive (MAN L1637-1638; L1647-1649), so any home-made mains wiring there adds a shock and fire risk; and a certified unit keeps fuse rating, PFC and EMC under the maker's responsibility.

**R-SAFE-03** (MUST) No mains or primary-side probing is required for any adjustment or test of the new design (the PPQ needed primary-side probes for some diagnostics, P-README synthesis). DEDUCTION.

**R-SAFE-04** (MUST) The AC-DC unit is earthed through its FG/PE terminal to scanner chassis, as the PPQ was through FG/M1. FACT for the PPQ (P01 §3); requirement DEDUCTION.

**R-SAFE-05** (MUST) The PCB MUST NOT connect output GND to chassis/PE by itself. The PPQ outputs were tested at 0.5 kVAC to FG, i.e. not hard-tied inside the supply (FACT, P01 §2); the scanner may tie GND to chassis elsewhere (UNKNOWN). An unpopulated footprint (0 Ω / RC) MAY be provided for a GND-chassis link if measurement shows it is needed. DEDUCTION.

**R-SAFE-06** (MUST) Fusing: AC-DC unit internal fuse per its certification; PCB input fuse per R-PROT-05; label near the inlet. The original carried F4A/250 V, IEC 127-2/2 (FACT, MAN L1539-1541).

### 14.5 Serviceability

**R-SERV-01** (MUST) Status LEDs: bus present; one per rail "in window"; PG; FAULT (latched OVP/OC/OT), with the fault cause readable from distinct LEDs or a short blink code documented on the silkscreen.

**R-SERV-02** (MUST) The AC-DC unit is a standard catalogue part replaceable with a same-class unit without changing the PCB; the bus voltage, minimum power and connector are printed on the PCB.

**R-SERV-03** (SHOULD) Passive parts 0805 or larger; power parts in packages that can be reworked with a hot-air station; no BGA; all parts in active production and stocked by PCBWay's sourcing or LCSC/Mouser at order time. DEDUCTION.

**R-SERV-04** (MUST) Silkscreen: rail names at each pin, set-points, OVP thresholds, divider factors (R-MON-02), "SELV only", board name and revision.

**R-SERV-05** (MUST) A latched fault is cleared by AC off or by a local push-button; no other user adjustment is needed in normal service (the manual says SMPS outputs are factory set and should normally not be adjusted, MAN L1529-1530).

### 14.6 Test points

**R-TP-01** (MUST) For each rail and the bus: a test point plus an adjacent GND point spaced for a probe tip-and-barrel or ground-spring measurement, placed across the output capacitor, for ripple per R-RIP-01. FACT for the method (P08 §7.2); requirement DEDUCTION.

**R-TP-02** (MUST) Test points for: each converter's enable, PG, RESET_HOLD, the OVP comparator outputs, the crowbar gate, bus UVLO. DEDUCTION.

**R-TP-03** (SHOULD) A 4-wire current-sense point (shunt or sense resistor with Kelvin pads) on each rail so per-rail current can be measured in the scanner with a meter or the scope. DEDUCTION (per-rail current is the main OPEN DATA).

**R-TP-04** (SHOULD) A load-test header on each rail so the PCB can be validated on resistive loads outside the scanner (resistor values as in P14 §3.3 / CHK block 3). DEDUCTION.

## 15. OPEN DATA to measure before layout

| # | Data | How | Blocks | Source of the gap |
|---|---|---|---|---|
| OD-1 | Current per rail, per destination (J18, LMx J10, interface lead): during the first 2 s of power-up (board in reset), idle, scanning with lamp and motors, and peak at motor start | Clamp probe or temporary shunt on each wire; scope in single shot on power-up (P07 §8 row E) | Sections 3, 5; AC-DC rating; converter sizing | Open question 8; P08 §8 row 15; P09 §8 |
| OD-2 | Physical pin functions of the harness at the PSU end (CN2, CN3), at J18 and at LMx J10, and of the 4-wire interface lead; how the wires split (C-10) | Meter continuity, power off; photos of both sides | Section 12 | C-8, C-9; COMP §3 |
| OD-3 | Lamp/motor board type (LMEA or LMFA) and whether 3.3 V passes through it | Read board marking; continuity | Sections 2, 12 | C-5 |
| OD-4 | PSU bay envelope: free length, width, height to the cover, console hole pattern, harness exit side, distance to LMx mains area, room for the AC-DC unit | Ruler/calliper, photos with scale | Section 14.1 | C-11; P09 §8 |
| OD-5 | Airflow at the PSU bay and internal temperature after 1 h of scanning | Thermocouple near the PPQ; smoke or tissue test for airflow | Section 14.2 | C-12 |
| OD-6 | Mains voltage at the scanner's outlet (127 or 220 V) and path from the inlet to CN1 | Meter; trace the AC lead | R-MAINS, R-CON-06 | R-MAINS-01 |
| OD-7 | Whether output GND is tied to chassis inside the scanner | Ohmmeter GND to chassis, PSU disconnected | R-SAFE-05 | R-SAFE-05 |
| OD-8 | Rail ramps and RESET on SUCF01 with the ATX supply (the accepted reference): rise time, order, overshoot | Scope per L05 §5 step 5 and CHK | R-RAMP, R-SEQ default | P07 §8 rows A, D, G |
| OD-9 | Reset generator identity (IC57?) and its input, to know where RESET_HOLD could be injected | Continuity from CPU pin 110 (L05 §4) | R-PG-03 wiring (not layout) | Open question 3 |
| OD-10 | Presence of ATAC/MDA and fan supply path in our unit | Visual, harness trace | 12 V peak budget | Section 2 |

## 16. Design margins until OPEN DATA is in

| Item | Margin to use now | Revise when |
|---|---|---|
| Rail currents | Full original ratings continuous (10 / 10 / 2 / 0.3 A) plus peaks of R-I-01..04 | OD-1; then size to 1.5 x measured maximum, never below 1.25 x measured peak |
| AC-DC unit | ≥ 150 W continuous after 50 °C derating, single output, no minimum load, hold-up ≥ 16 ms at 117 W | OD-1, OD-5 |
| Inductors | Saturation current ≥ 1.3 x the converter current-limit setting | OD-1 |
| Ceramic capacitors | Rated voltage ≥ 2 x working voltage (DC-bias loss) | - |
| Electrolytic / polymer | Voltage ≥ 1.25 x working (polymer) or 1.5 x (wet electrolytic); 105 °C rated | - |
| Copper | 2 oz outer layers on 3.3 V, 5.3 V, GND and bus; temperature rise ≤ 20 °C at the ceiling | OD-1 |
| Connectors | ≤ 5 A per contact at the ceiling (R-CON-04) | OD-1, OD-2 |
| Output capacitance seen at start | R-RAMP-05 values | OD-8 |
| Thermal | 50 °C ambient, natural convection | OD-5 |
| Set-points | Centre of the windows in section 4 | OD-8 (drop between PCB and J18 measured under load) |

## 17. Verification summary (to be expanded in a test plan)

1. On resistive loads outside the scanner: every rail from 0 A to ceiling (no minimum load), ripple by the Mean Well method, ramps at 0 A and at ceiling, OVP trip with an external source on each rail, short circuit per rail, AC dropout 10 ms and 20 ms, slow AC ramp, restart lock-out. DEDUCTION.
2. In the scanner: at least 30 cold starts (unit off ≥ 10 min) with the new supply, scope on 5V_CAM, +3, +5 and RESET, compared with the ATX and PPQ captures (A-B-A). FACT for the method source (P14 §8; P07 §8); pass = 30 of 30 starts. DEDUCTION.
3. Rails at SUC test points within MAN L2205-2211 limits, and at the camera board (C46/C918 ≥ 5.1 V, MAN L1532-1534) and interface board (MAN L2468-2470) in idle and while scanning.
4. FireWire behaviour with the new supply logged separately; the supply is not expected to fix the Code 10 fault by itself (P-README "FireWire and the PSU": neither proven nor refuted).
