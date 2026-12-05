# PSU v2: bring-up and validation plan (test before the scanner ever sees the board)

Versão em português (principal): [09-test-and-bring-up-plan.md](09-test-and-bring-up-plan.md)

Version 0.1, 5 Dec 2026. Status: plan only. Nothing here has been built, powered or measured. It is written against the requirement IDs of [`01-requirements.md`](01-requirements.md) (R-V, R-RAMP, R-SEQ, R-PG, R-RIP, R-PROT, R-ACL, R-MON, R-TP). If the schematic changes a value, the schematic and `01-requirements.md` win, and this plan must be updated.

## Resumo (pt-BR)

- Regra principal: **o scanner só recebe a placa nova depois de ela passar por todas as etapas 1 a 4 com cargas resistivas**. Placa principal insubstituível = nenhum teste "para ver o que acontece" com ela ligada.
- Etapa 1 (sem energia): inspeção visual, polaridade de capacitores, diodos, LEDs e CIs, e resistência de cada trilho ao GND comparada com o valor calculado do esquema e com uma segunda placa do mesmo lote.
- Etapa 2 (primeira energização, sem carga): fonte de bancada com limite de corrente (100-200 mA) ou a fonte AC-DC com fusível e lâmpada automotiva em série **no barramento DC**; medir cada trilho, ordem e tempo de subida, PG, LEDs de falha e o disparo da OVP **sem jamais subir um trilho com o scanner ligado** (injeção no nó de detecção por resistor, ou deslocamento do divisor de realimentação com só carga resistiva).
- Etapa 3 (carga): resistores de alumínio 50 W em dissipador e/ou carga eletrônica de 150 W; degraus de 10/50/100 %, 1-2 h de aquecimento com termopar, eficiência, ripple pelo método Mean Well (20 MHz, 0,1 µF + 47 µF, mola de terra curta), degrau de carga com MOSFET, partida com carga total e sem carga, 100 ciclos automáticos com o ESP32 registrando as rampas, subtensão no barramento e curto em cada trilho.
- Etapa 4: tabela passa/falha com dois níveis: limite do scanner (manual Contex) = reprovação absoluta; alvo de projeto (`01-requirements.md`) = reprovação de especificação.
- Etapa 5: ligação ao scanner em degraus (chicote conferido pino a pino com o scanner desconectado, depois só a placa de interface fora do scanner, depois scanner sem a placa de interface, depois tudo), com critérios de aborto escritos antes.
- Segurança: rede elétrica só dentro da fonte certificada; nunca medir o lado AC; variac não isola; nunca "flutuar" o osciloscópio. No fim: checklist para imprimir e tabela de resultados.

## 0. How to read this document

- **VERIFIED (URL)**: read on the cited page in this session (5 Dec 2026), or read by an earlier research report of this repository, then marked "VERIFIED in report NN" with the URL that report gives.
- **INFERENCE**: my engineering reasoning or common bench practice; not taken from a fetched source. Every threshold marked INFERENCE is a proposal to be agreed before testing, not a fact.
- **REQ**: a value copied from `design/psu-v2/01-requirements.md` (itself a draft, mostly DEDUCTION).
- Prices: only those seen on the listed page on 5 Dec 2026, in BRL. Marketplace prices change daily; treat them as an order of magnitude.
- Rails are written 3V3, 5V3, 12V, 24V; "bus" is the 12 V or 24 V intermediate rail from the AC-DC unit. "Ceiling" = provisional current ceiling of REQ section 5 (10 / 10 / 2 / 0.3 A) until the scanner's real currents (OD-1) are measured.
- Golden rule (INFERENCE): **no step may be skipped, and a failed step is repeated after the fix, never waived.** Every measurement goes into the results table of section 8 with a capture file name.

## 1. Equipment and build list

### 1.1 What the owner already has

Oscilloscope with 10x probes and ground springs, multimeter, ESP32 rail monitor (`tools/esp32-monitor/scanner_monitor.ino`). Scope channel count and bandwidth are not recorded here; the plan assumes 4 channels and repeats captures in pairs if it has only 2 (INFERENCE).

### 1.2 Items to buy (prices seen 5 Dec 2026)

| Item | Use | Listing and price seen | Status |
|---|---|---|---|
| Bench supply 0-30 V, 0-10 A | Bus source for first power (current-limited) and for first scanner connection; 300 W covers the 133 W bus estimate of REQ R-BUS-02 at 24 V | Amazon BR, R$ 360,05 - https://www.amazon.com.br/dp/B0DDPVDWPZ | VERIFIED (search listing) |
| Electronic load 150 W / 20 A, 4 modes (CC/CV/CP/CR) | Sweeps of one rail at a time; efficiency; not for transient tests | Eacam, Amazon BR, R$ 208,33 - https://www.amazon.com.br/dp/B0HJRLD1G6 (delivery shown 30 Dec - 8 Jan) | VERIFIED (search listing; specs from title only) |
| Alternative: Atorch DL24 150 W / 20 A, 0-150 V, four-wire sensing, needs 12 V 1 A adapter | Same | Mercado Livre, R$ 623,69 - https://www.mercadolivre.com.br/dl24-150w-20a-testador-de-bateria-carga-eletronica-descarga/up/MLBU3072074745 | VERIFIED (listing page; 150 W derated to 60 W above 120 V per listing) |
| 5 x 1 Ω 50 W aluminium-housed | 3V3 and 5V3 banks | Amazon BR, R$ 64,10 (5 pcs) - https://www.amazon.com.br/dp/B09S8HSKC3 | VERIFIED (search listing) |
| 5 x 3 Ω 50 W aluminium-housed | 3V3 10 %/55 %, 12V 50/100 % | Amazon BR, R$ 45,13 (5 pcs) - https://www.amazon.com.br/dp/B0GHN3D61W | VERIFIED (search listing) |
| 2 x 5 Ω 50 W aluminium-housed | 5V3 10 % | Amazon BR, R$ 27,33 (2 pcs) - https://www.amazon.com.br/dp/B0H83XBVTJ | VERIFIED (search listing) |
| 3 x 47 Ω 50 W aluminium-housed | 12V 10 %, 24V 100 % | Amazon BR, R$ 90,65 (3 pcs) - https://www.amazon.com.br/dp/B0F843D6KT | VERIFIED (search listing) |
| 100 Ω 50 W aluminium-housed | 24V 50 % | Amazon BR, R$ 92,54 - https://www.amazon.com.br/dp/B0DRD9GYQG | VERIFIED (search listing) |
| 3 x 0.1 Ω 10 W aluminium-housed | Trim resistor in series to reach exactly 100 % on 5V3; not a precision shunt | Amazon BR, R$ 78,80 (3 pcs) - https://www.amazon.com.br/dp/B0C745N3RT | VERIFIED (search listing) |
| Local alternative: 1 Ω 50 W, Fenghua, 7 in stock | Same as the 1 Ω pack; housing type not clear on the page ("AC05" style code) | Soldafria, R$ 39,99 - https://www.soldafria.com.br/resistor-de-1r-50w-5 | VERIFIED (product page) |
| Type-K thermocouple thermometer TM-902C (-50 to 1300 °C) | Thermal soak, contact readings | Amazon BR, R$ 46,54 - https://www.amazon.com.br/dp/B0BXFMG7T5 | VERIFIED (search listing) |
| MAX6675 type-K module (optional) | Lets the ESP32 log one temperature beside the rails | Amazon BR, R$ 45,59 - https://www.amazon.com.br/dp/B0CZVBLHWD | VERIFIED (search listing) |
| IR thermometer -50 to 550 °C, 12:1 | Quick scans; only on taped/matte spots (section 3.4) | Amazon BR, R$ 122,29 (sponsored listing) - https://www.amazon.com.br/dp/B0H42QPZ2H | VERIFIED (search listing) |
| Wi-Fi smart plug 10 A with consumption meter (EKAZA T206M) | AC-side automatic power cycling of the certified AC-DC unit; no mains wiring by the owner | Amazon BR, R$ 44,69 - https://www.amazon.com.br/dp/B0BN4KR5GJ | VERIFIED (search listing) |
| Not priced (buy locally): large aluminium heatsink or plate plus a 12 V fan; 1.5 mm² and 2.5 mm² silicone wire; ring terminals; JST VHR-5N/VHR-8N housings with SVH-21T-P1.1 terminals (a spare output harness stub); 0.1 µF ceramic (50 V) and 47 µF electrolytic (35 V for 3V3/5V3/12V, 63 V for 24V); logic-level N-MOSFET (IRLZ44N or IRLB8721 class) and a TC4420/TC4427 gate driver; relay module with contacts rated ≥ 10 A at 30 VDC; blade fuse holder with 1 A, 3 A and 10 A fuses; 12 V 21 W or 24 V 21 W automotive bulb with socket; DC clamp meter (optional); 4.7 mF/10 V and 1 mF/25 V capacitors (capacitive load per R-RAMP-05) | | Price not checked |

Notes (INFERENCE):

- Aluminium-housed resistors give their nameplate power only on the specified heatsink; the TE HS datasheet rates the 50 W size at 20 W without a heatsink (VERIFIED in report 14, https://www.mouser.lt/datasheet/3/80/46/ENG_DS_1773035_F.pdf). Bolt all resistors to one plate with thermal paste and run the fan; keep each part under 20 W if the fan stops.
- Total full-load heat is about 53 + 33 + 24 + 12 = 122 W. That needs forced air.
- Cheap 150 W loads are battery testers: their transient behaviour is slow and their low-voltage capability at 10 A is not published. On arrival, check that the load really sinks 10 A at 3.2 V through its own leads (use a known-good source, e.g. the bench supply in CV mode with a 1 Ω resistor in series as protection). Use CR mode, not CC mode, for start-up tests: a CC load demands full current from 0 V and can stop a converter from starting, which is a load artefact, not a board fault.

### 1.3 Resistor banks (values at nominal voltage)

| Rail | 10 % | 50 % | 100 % (ceiling) |
|---|---|---|---|
| 5V3 (10 A) | 5 Ω: 1.06 A, 5.6 W | 1 Ω: 5.3 A (53 %), 28 W | 1 Ω ∥ (1 Ω + 0.1 Ω) = 0.524 Ω: 10.1 A, 54 W (28 + 26 W) |
| 3V3 (10 A) | 3 Ω: 1.1 A (11 %), 3.6 W | 5 x 3 Ω in parallel = 0.6 Ω: 5.5 A (55 %), 18 W | 3 x 1 Ω in parallel = 0.333 Ω: 9.9 A, 33 W |
| 12V (2 A) | 47 Ω: 0.255 A (13 %), 3.1 W | 4 x 3 Ω in series = 12 Ω: 1.0 A, 12 W | 2 x 3 Ω in series = 6 Ω: 2.0 A, 24 W |
| 24V (0.3 A ceiling; 0.5 A if the design rates it so) | 470 Ω 5 W (not in list): 0.05 A | 100 Ω: 0.24 A (80 % of 0.3 A) | 47 Ω + 47 Ω = 94 Ω: 0.255 A (85 % of 0.3 A); 47 Ω: 0.51 A (100 % of 0.5 A), 12 W |

All values DERIVED (Ohm's law); resistor tolerance ±5 % and lead resistance shift the real current by a few percent. **Always read the real current** (electronic load display, DC clamp meter, or voltage across the resistor divided by its measured hot resistance) and record it. Do not use the multimeter's 10 A range for continuous currents; most meters limit it to tens of seconds (INFERENCE; check your meter's manual).

Wiring rules (INFERENCE): load wires 2.5 mm² for 5V3/3V3, 1.5 mm² for 12V/24V, as short as possible; separate thin Kelvin wires from the output connector pins to the meter; change resistor combinations only with the bus off (no switches carrying 10 A DC unless rated for it).

## 2. Step 1 - Incoming inspection (no power)

Do this on **every** assembled board received, and keep one board as an untouched reference if PCBWay ships more than one (INFERENCE: two boards from the same lot are the best reference for each other).

### 2.1 Visual and documents

1. Compare with the PCBWay assembly report/photos and the BOM: every populated position, no extra parts, DNP positions empty (option links for sequencing, R-SEQ-02; GND-chassis link footprint, R-SAFE-05, must be empty by default).
2. Under a loupe or phone macro: solder bridges on fine-pitch ICs and QFN edges, tombstoned passives, lifted leads, cold joints on the bus and output headers, flux residue, cracks on ceramic capacitors near board edges and mounting holes.
3. Board flatness; mounting holes free; headers straight; no metal debris.
4. Photograph both sides at high resolution; file `IN-<board serial>-top/bottom.jpg`.

### 2.2 Polarity and value checks

| Part type | What to check | Typical mistake |
|---|---|---|
| Aluminium/polymer electrolytics | Stripe (negative) matches silkscreen; voltage rating per BOM (24V rail and bus ≥ 35 V class) | Reversed cap on bus input (vents at first power) |
| Tantalum (if any) | The **marked band is positive** on tantalums, opposite to aluminium electrolytics | Reversed by analogy with aluminium caps |
| TVS, Schottky, reverse-polarity MOSFET | Cathode band / orientation vs silkscreen; TVS voltage marking per rail | 24 V TVS fitted on a 3V3 rail (clamps far too high) or 3V3 TVS on 24V (conducts and burns) |
| LEDs | Polarity (diode test lights them weakly) | Reversed status LED looks like "fault not shown" |
| ICs | Pin-1 mark; exact marking against BOM (regulators often have pin-compatible variants with different fixed outputs) | Wrong voltage variant |
| Feedback and OVP divider resistors | Read the markings of each converter's FB divider and each OVP sense divider; compute the set-point and trip point from them (VOUT = VREF x (1 + Rtop/Rbot)) | A swapped 0402/0603 resistor gives a wrong rail before power is ever applied |
| Fuse, inductors | Fuse rating per BOM; inductor marking/size per BOM | |
| Output headers | JST B5P-VH and B8P-VH orientation; silkscreen rail names at each pin (R-CON-02) match the measured harness pinout (OD-2) | Header footprint mirrored: the original harness would then put 24 V on 3V3 pins |

### 2.3 Resistance to ground per rail (meter, board unpowered, all loads disconnected)

Method (INFERENCE): black lead on output GND, red on the rail pin at the header; wait for the reading to settle (capacitors charge from the meter's test current, the reading climbs); then reverse the leads and use diode mode as a second reading. Fill the "expected" column **from the schematic before measuring**: expected ≈ (feedback divider Rtop + Rbot) ∥ (OVP sense divider) ∥ (monitor divider of R-MON-02) ∥ (active discharge/bleeder, if not switched) ∥ (LED + resistor, which reads as open below its forward voltage).

| Node | Expected (from schematic) | Board A | Board B | Rule |
|---|---|---|---|---|
| Bus input + to GND | climbs to ≥ UVLO/monitor divider value | | | < 100 Ω: stop |
| 3V3 to GND | | | | |
| 5V3 to GND | | | | |
| 12V to GND | | | | |
| 24V to GND | | | | |
| 3V3 to 5V3, 5V3 to 12V, 12V to 24V, 24V to bus | high (sum of dividers or open) | | | Any < 1 kΩ between rails: stop |
| GND to mounting holes / chassis | open (R-SAFE-05) | | | Continuity: check the GND-chassis option link |
| PG, FAULT, RESET_HOLD to GND | per pull-ups | | | |

Pass rule (INFERENCE): within ±20 % of expected, and boards A and B within ±10 % of each other. **Anything below 10 Ω on any rail is a short: do not power the board.** Low but non-zero readings that match between boards are usually real (dividers, discharge resistors).

### 2.4 Set-up of option links

Record the sequencing option links (R-SEQ-02), PG delay option (R-PG-01), RESET_HOLD form (R-PG-03, default not connected to the scanner), remote-sense links (R-V-06, default local sense) and any current-limit resistor values. Photograph.

## 3. Step 2 - First power, no load

### 3.1 Source choices (in order of preference)

**A. Bench supply (preferred).** Set the bus voltage (12 or 24 V per the design) with the output **off**, set current limit to 100 mA, connect through a 1 A fuse. Turn the voltage knob to 0, switch on, raise slowly to the nominal bus while watching the current (INFERENCE):

- Below the board's UVLO the current should be a few mA (dividers, supervisor).
- At UVLO + the bus-valid delay of R-ACL-03 (≥ 200 ms) the converters start; current jumps briefly (output capacitors charging, limited by the soft start) then settles to the no-load quiescent value. Compute the expected no-load input power from the schematic (converter quiescent currents + LEDs + dividers + monitor dividers); typically well under 2 W (INFERENCE).
- If the supply sits in current limit and the voltage collapses: switch off at once; go back to section 2.
- Then raise the limit to 500 mA, cycle the bus a few times, and record the no-load input current at nominal bus.

**B. The certified AC-DC unit through a fuse and a series bulb, on the DC side only.** Put a 1 A fuse and an automotive bulb matching the bus (12 V 21 W for a 12 V bus, 24 V 21 W for a 24 V bus) in series with the bus **positive** between the AC-DC unit's output and the board. A board at no load draws little current and the bulb stays dark; a short makes the bulb glow and limits the current (INFERENCE). The bulb lowers the bus during the inrush and may make the board's UVLO chatter: if the board cycles on and off with the bulb, note it as a finding (R-ACL-03 hysteresis should prevent it) and continue with source A. **Never** put a lamp, a "dim-bulb tester" or anything else in the mains wiring: the mains side stays exactly as the certified unit's installation instructions require (section 7).

### 3.2 Static check of every rail and every LED

Meter at the output header pins (Kelvin, not at the load end):

| Check | Expected | Basis |
|---|---|---|
| 3V3 / 5V3 / 12V / 24V at no load | Inside REQ static windows: 3.26-3.34 / 5.22-5.30 / 12.20-12.60 / 23.5-24.5 V | REQ R-V-01..04 (no minimum load, R-I-05) |
| Bus-present LED, rail-in-window LEDs, PG LED | All on after the PG delay; FAULT off | REQ R-SERV-01 |
| PG at its test point | High (after the delay) | REQ R-PG-01 |
| RESET_HOLD | Inactive state per the BOM form | REQ R-PG-03 |
| Monitor header taps (R-MON-02) | Rail divided by the printed factor (2.0, 3.2, 8.0, 16.0), ±1 % | REQ R-MON-02 |

### 3.3 Sequencing, ramp and PG timing (scope)

Set-up (INFERENCE): DC coupling, 10x probes, ground springs on the GND test points next to each rail test point (R-TP-01), single-shot, 10-20 % pre-trigger, 5 ms/div first then 50 ms/div for PG. Channels: CH1 3V3, CH2 5V3, CH3 12V, CH4 24V; second set CH1 3V3, CH2 5V3, CH3 PG, CH4 bus. Trigger on CH1 rising through 0.3 V (or on the bus for the PG run).

Read for each capture:

1. 10-90 % rise time of each rail: REQ R-RAMP-01 asks 2-20 ms.
2. Monotonic: no negative slope, plateau-with-reversal or restart. Use cursors; a setback larger than 50 mV between 10 % and 90 % fails (INFERENCE; the bench checklist used about 100 mV as a heuristic, the FPGA datasheets give no number, VERIFIED in report 08 that the FPGA requirement itself is "monotonic").
3. Order: 3V3, 5V3 and 12V together; 5V3 and 12V never below 3V3 - 0.2 V; all three in window within 20 ms of each other; 24V only after 3V3 and 5V3 are in window (REQ R-SEQ-01).
4. Turn-on overshoot: ≤ 3 % on 3V3/5V3, ≤ 5 % on 12V/24V (REQ R-RAMP-02).
5. PG: rises once, 200 ms (BOM 100-500 ms) after the last rail enters its window (REQ R-PG-01); no glitch.
6. Power-down (trigger on 3V3 falling): all rails switched off together and discharged; 3V3 never more than 0.3 V above 5V3 during decay (REQ R-SEQ-03); PG falls before any rail leaves its window.
7. Restart lock-out: switch the bus off and on again after 0.3 s: the board must not restart until every rail is below 10 % and 1 s has passed (REQ R-RAMP-06).

Capture also with the ESP32 (section 3.7) at the same time; its "maior recuo" (largest setback) and "10%->90%" figures are an independent check of points 1 and 2 at low bandwidth.

### 3.4 OVP thresholds, tested without endangering anything

The scanner is **never** connected during OVP tests. Do them with the bench supply as bus (current limit about 1-2 A, so a crowbar event cannot draw large current) and the 10 % resistor load on every rail (INFERENCE).

**Method 1 - inject at the OVP sense node (preferred first; the rail is never raised).** REQ R-PROT-01 requires an OVP comparator independent of the regulation loop, i.e. its own divider from the rail to a comparator input, and R-TP-02 gives test points on the comparator outputs. Procedure (INFERENCE):

1. From the schematic note the comparator reference VREF and the sense divider ratio k (rail = k x node voltage).
2. Connect a second adjustable source (or a 10 kΩ potentiometer across a 5 V source) to the sense node **through a 10 kΩ series resistor**; meter on the node itself.
3. Raise the node slowly until the comparator output flips. Rail-equivalent trip = k x (node voltage at the flip). Compare with REQ: 3V3 3.70-3.90 V, 5V3 5.85-6.10 V, 12V 13.8-14.4 V, 24V 27.0-28.0 V.
4. Confirm the chain: all rails shut off together, PG drops, FAULT LED latches, crowbar gate test point pulses (REQ R-PROT-02, R-PROT-03); latch clears only by bus removal or the reset button (REQ R-SERV-05).
5. The 10 kΩ resistor limits the injected current to well under 1 mA, so a wrong node cannot be damaged. Remove the injection lead before the next power-up.

**Method 2 - raise the real rail with a feedback trim offset (proves the whole chain including the 20 µs filter).** Only after Method 1 passed, one rail at a time (INFERENCE):

1. Bus off. Solder a 1 MΩ trimmer in series with 100 kΩ from that converter's FB node to GND (parallel with the lower feedback resistor). With the trimmer at maximum the rail moves only a few percent; decreasing it raises the rail.
2. Scope CH1 on the rail, single shot, trigger rising at the REQ minimum trip value (e.g. 3.70 V), 1 ms/div; CH2 on the crowbar gate or FAULT test point.
3. Bus on; turn the trimmer slowly. Record the rail value at which the board trips (the last stable reading before the event, plus the scope peak). The crowbar fires and the input element opens (REQ R-PROT-03); the bench supply's current limit keeps the event small.
4. Remove the trimmer and the 100 kΩ, check the set-point is back to normal, and record the event.
5. Do not use Method 2 if the converter's datasheet allows FB to be pulled hard low (some controllers go to maximum duty with FB at 0 V): then the trimmer must never reach 0 Ω; add a fixed series resistor that limits the shift to about +25 % (INFERENCE).

**Method 3 - back-driving the output from an external source: avoid.** REQ R-I-06 asks forced-PWM converters; a forced-PWM synchronous buck sinks current when its output is pushed above set-point and pumps it back into the bus (INFERENCE). Only acceptable with that converter disabled, the source current-limited below 0.5 A, through 2.2 Ω, and knowing that the crowbar will short the source.

### 3.5 Fault LEDs and indications

Provoke each fault once and record which LED or blink code shows (REQ R-SERV-01): OVP (3.4), overcurrent/short (4.10), bus undervoltage (4.9), over-temperature if fitted (warm the sensor gently with a hair dryer, never a hot-air rework gun; INFERENCE), and PG low. Check the documented reset of each latched fault.

### 3.6 Exit criteria of Step 2

All rails in their static windows at no load; ramps, order, overshoot, PG and power-down per 3.3; OVP trips inside the REQ windows on all four rails with the full shutdown chain; no LED or latch anomaly. Otherwise stop and fix.

### 3.7 ESP32 monitor set-up (used from here on)

The existing sketch samples two channels (GPIO34 = 3V3 with factor 2.0, GPIO35 = 5V with factor 3.2), triggers when a rail passes 300 mV, captures 4000 sample pairs and prints rise time, peak, largest setback during the rise and dips after the rise; `c` dumps the capture as CSV (VERIFIED in `tools/esp32-monitor/scanner_monitor.ino`). The new board's monitor header already holds 0.1 % dividers with factors 2.0 / 3.2 / 8.0 / 16.0 (REQ R-MON-02), so the ESP32 needs **no external divider** on that header.

Changes needed for this plan (INFERENCE; a sketch revision, not done here):

1. Add 12V on GPIO32 (factor 8.0) and 24V on GPIO33 (factor 16.0); both are ADC1 pins, which stay usable with Wi-Fi on. Four channels halve the per-rail sample rate; the 2-20 ms ramps are still well resolved, sub-millisecond events are not (the sketch header itself says it sees events from a fraction of a millisecond upward).
2. Read PG and FAULT as digital inputs (open-drain, pull-up to the ESP32's own 3.3 V, REQ R-MON-04); log the PG delay after the last rail reaches 90 %.
3. Optional relay output (one GPIO through a transistor or a relay module) for DC-side power cycling (4.8), and a cycle counter that prints one CSV line per start: cycle, t10-90 per rail, peak per rail, largest setback per rail, order, PG delay, FAULT state, pass/fail against the section 5 limits.
4. Optional MAX6675 thermocouple on SPI for the thermal soak.

Grounding (INFERENCE): ESP32 GND only to the header GND pins; never connect the ESP32's 3V3 or 5V/VIN pins to the board (the sketch says the same). If the laptop is on its charger, the USB cable is a second ground path to earth beside the scope's; run ripple measurements with the laptop on battery or the ESP32 disconnected (section 7).

## 4. Step 3 - Load tests

Common set-up (INFERENCE): resistor banks on the plate with the fan running; electronic load on the rail under detailed test; bench supply as bus for the first load run of each rail, the certified AC-DC unit for everything from 4.4 onward. Record ambient temperature.

### 4.1 Load steps 10 / 50 / 100 % per rail, then all rails together

1. One rail at a time at 10 %, 50 %, 100 % with the others at 10 %; then all rails at 50 %, then all at 100 % (combined ceiling about 117 W, REQ R-BUS-02).
2. Each point: meter reading of every rail at the header (Kelvin), current of every rail, bus voltage and current, LEDs.
3. Cross-regulation: any rail must stay in its static window whatever the others do, including 0 A on one rail with 100 % on the others (no minimum load, REQ R-I-05).
4. Repeat the full-load point at the lowest and highest bus voltage the design accepts.

### 4.2 Efficiency

Pin = Vbus x Ibus measured at the board's bus input terminals (Kelvin), Pout = Σ (Vrail x Irail) at the output header; efficiency = Pout / Pin; loss = Pin - Pout. Points: 10 %, 50 %, 100 % combined, at both bus limits. Use the same instrument for the same quantity in every point; the bench supply's own current display is good enough for trends but typically only ±1-2 % (INFERENCE; check its manual). The loss at 100 % predicts the temperature rise of 4.3. There is no REQ efficiency number; the REQ bus estimate assumed 88 % (R-BUS-02). Proposed acceptance: ≥ 85 % at 50-100 % load (INFERENCE), and loss consistent with the thermal soak.

### 4.3 Thermal soak, 1-2 h

1. All rails at 100 % (or at 1.25 x the measured scanner maximum once OD-1 is known), certified AC-DC unit as source, board in its final orientation, **no fan blowing on the board** (fan only on the resistor plate, shielded from the board), because REQ R-TH-01 asks for natural convection.
2. Thermocouple (Kapton tape, tip in contact) on: each converter's inductor, each switching MOSFET or regulator IC case, the hottest output capacitor of each rail, the bus input element/fuse, the output headers' pins (on the solder side), and ambient 10 cm from the board. IR thermometer only on spots covered with masking tape or matte black paint: shiny metal reflects and reads wrong, and the usual fix is a matte coating of known emissivity about 0.95 (VERIFIED, Calex, https://www.calex.co.uk/find-correct-emissivity-setting-infrared-temperature-sensor/).
3. Log every 10 minutes (or continuously with the MAX6675): temperatures, all rail voltages, bus current. Steady state = change below 1 °C in 10 minutes (INFERENCE).
4. Extrapolate to the REQ 50 °C ambient: T(50 °C ambient) ≈ T measured + (50 - ambient) (INFERENCE; first-order, ignores the rise of loss with temperature).
5. Acceptance (INFERENCE unless marked): every part inside its datasheet rating at the extrapolated temperature with at least 15 °C margin; electrolytic/polymer capacitors inside the hot-spot that gives ≥ 10 years (REQ R-TH-01); PCB copper rise ≤ 20 °C at the ceiling (REQ section 16); header pins: the Mini-Fit rating criterion is a 30 °C rise (VERIFIED in report 07, https://www.farnell.com/datasheets/328793.pdf), use it as the upper limit for the VH headers too; rails stay inside their static windows during the whole soak.
6. Optional, after the scanner tests: repeat for 1 h in the scanner's PSU bay with the scanner idle (OD-5).

### 4.4 Ripple and noise, exactly by Mean Well's method

Mean Well's standing note: measured at 20 MHz bandwidth with a 12" twisted pair terminated by 0.1 µF and 47 µF in parallel (VERIFIED in report 08 on Mean Well sheets, e.g. https://dtsheet.com/model/3045834 and https://docs.rs-online.com/8f01/A700000014454262.pdf).

Fixture (INFERENCE where not stated by that note):

1. Load connected at the output header by its own heavy wires.
2. A separate 30 cm (12") twisted pair from the same header pins (rail and its GND) to a small measuring point: 0.1 µF ceramic in parallel with 47 µF electrolytic, voltage rating above the rail (35 V for 3V3/5V3/12V, 63 V for 24V).
3. Probe across those two capacitors with the hook and ground lead removed: tip on the + pad, ground spring on the - pad, as short as possible. The long ground clip lead is the biggest error source and acts as an antenna (VERIFIED in report 08, sources R1/R3/R8/R9 listed there, e.g. https://www.analog.com/en/resources/app-notes/an-1144.html).
4. Scope: 20 MHz bandwidth limit on, AC coupling, 10 or 20 mV/div, 2-5 µs/div for switching ripple, then 2 ms/div for low-frequency content, peak-detect off, read Vpp over at least 10 ms of record. Then a DC-coupled shot with offset to see the DC level (AC coupling hides drift; VERIFIED in report 08).
5. Pickup check: tip and ground spring both on the - pad; what remains is set-up pickup, not rail noise (method from report 08, marked UNVERIFIED standard practice there).
6. Points: each rail at 10 % and 100 %, at both bus limits, with the AC-DC unit as source (and once with the bench supply to see whether ripple comes from the bus).
7. Second measurement, not the Mean Well one: the same probe directly across the board's output capacitor test points (R-TP-01) without the 0.1 + 47 µF; this shows what the board itself does (report 08 makes the same distinction).
8. Line-frequency component: 5 ms/div, trigger source "Line" on the scope (the scope's own mains), 20 MHz limit, averaging on: REQ R-RIP-02 limits 100/120 Hz content to 10 mVp-p on 3V3/5V3 at full load. Run with the AC-DC unit at the lowest mains it will see (90 VAC only with the variac set-up of 4.9; otherwise at local mains and say so).

### 4.5 Load-step transient test with a MOSFET switch

Basis: ADI recommends an n-channel MOSFET placed directly across the output capacitor as the load element, with a low-inductance sense resistor and short gate drive (VERIFIED, https://www.analog.com/en/resources/technical-articles/line-and-load-transient-testing-for-power-supplies.html). TI AN-1733 adds: use the output capacitor's negative terminal as the single ground point, connect the scope directly across the output capacitor, trigger on the transient edge, and measure the current step on a low-value sense resistor rather than a current probe, whose bandwidth rounds the edge; non-inductive (metal-film) load resistors are best (VERIFIED, https://www.ti.com/lit/an/snoa507/snoa507.pdf).

Circuit (INFERENCE):

- Static load (resistor bank) sets the base current I1; a second resistor Rstep in series with the MOSFET drain adds the step (e.g. 5V3: base 25 % = 2.5 A with 2.1 Ω, step to 75 % with Rstep = 1.06 Ω for +5 A; 3V3: base 2.5 A with 1.33 Ω, Rstep 0.66 Ω for +5 A).
- REQ R-V-05 specifies steps of 50 % of the measured maximum at 1 A/µs on 3V3 and 5V3. Wirewound aluminium resistors are inductive; keep the Rstep loop tiny, or build Rstep from several 2512 metal-film/metal-strip parts in parallel (price not checked).
- MOSFET (IRLZ44N / IRLB8721 class) source to the output GND pad, drain via Rstep to the rail pad, both at the output capacitors or the R-TP-04 load-test header, leads under 3 cm.
- Gate drive: ESP32 LEDC output → TC4420/TC4427 powered from 12 V → 10 Ω → gate. Pulse 5 ms on every 100 ms (5 % duty) keeps Rstep dissipation low. A gate RC slows the edge if 1 A/µs must be matched (TI AN-1733 does the same with a gate RC).
- Current sense: 25-50 mΩ metal-film between source and GND, voltage on CH2 (trigger on its rising edge).

Reading (TI AN-1733 describes the waveform features; acceptance values are INFERENCE/REQ):

1. On load increase: a narrow spike (ESL x di/dt), a step (ESR x ΔI), the discharge dip until the loop reacts, then recovery; on load release the mirror image (overshoot).
2. Measure: peak undershoot, peak overshoot (on release), settling time back into the static window, number of rings. TI's figures show a near-critically-damped response (one clean ring) at about 49° phase margin and growing sine-like ringing as margin falls toward 5° (VERIFIED, AN-1733 section 5).
3. Acceptance: the whole excursion stays in the REQ dynamic window (3V3 3.20-3.40 V; 5V3 5.10-5.40 V; 12V 12.0-13.0 V; 24V 23-25 V, R-V-05); return into the static window within 1 ms; at most 2 visible rings; no excursion near the OVP minimum; PG never drops (R-PG-02 widens the PG window by 5 %) (INFERENCE for the 1 ms and ring count).
4. Repeat at both bus limits and with the R-RAMP-05 capacitive load added.

### 4.6 Start-up into full load, into no load, into capacitance

1. No load (0 A on all rails): 10 starts, scope as in 3.3: overshoot and monotonicity at light load are the classic failure (light-load overshoot is a documented mag-amp problem of the old supply, VERIFIED in report 14, ST AN1007).
2. Full resistive load on all rails (resistor banks, not CC-mode electronic load): 10 starts; ramp still 2-20 ms and monotonic; no OCP trip during the charge of the output capacitors.
3. Full load plus the R-RAMP-05 capacitors (4.7 mF on 3V3 and 5V3, 1 mF on 12V, 470 µF on 24V): 10 starts; same criteria (REQ R-RAMP-05).
4. Pre-bias: charge 3V3 to about 1.5 V through 100 Ω from the bench supply, remove, and start the board within 1 s: the rail must not be pulled down (REQ R-RAMP-03). In practice R-RAMP-06 should block such a start until discharge; record which happens.

### 4.7 Start from the AC side

Start the AC-DC unit with the smart plug (AC on) at full load and at no load, 5 times each: the bus ramp of the AC-DC unit plus the board's bus-valid delay must still give clean output ramps; all rails in window within 2 s of AC on (REQ R-RAMP-04).

### 4.8 50-100 repeated power cycles with logging

Two automated series (INFERENCE):

| Series | Switch | Load | On / off times | Count |
|---|---|---|---|---|
| DC-side | ESP32 relay in the bus positive (contacts ≥ 10 A at 30 VDC) | Scanner-like: measured scanner currents (OD-1) or 50 % ceiling, plus R-RAMP-05 capacitance | 15 s on / 15 s off | 100 |
| AC-side | Smart plug on the AC-DC unit's mains lead (no mains wiring by the owner) | Same | 30 s on / 60 s off (AC-DC bulk capacitors must discharge; record the bus decay time first and set off-time ≥ 3 x that) | 50 |
| No-load | DC-side relay | 0 A | 15 s / 15 s | 25 |

- Smart plug scheduling: many Tuya-type plugs offer timers or cycle schedules in the app; whether this model offers a repeating cycle was not checked (INFERENCE). If not, the ESP32 can only switch the DC side; do not build a mains relay box.
- The ESP32 logs one CSV line per start (3.7); afterwards check every line against section 5: ramp time, setback, peak, order, PG delay, FAULT.
- The ESP32 cannot see fast overshoot. Leave the scope armed in **Normal** trigger mode for the whole series with the trigger on 3V3 rising above 3.40 V (and on a second run 5V3 above 5.46 V, i.e. +3 %): any capture is an overshoot event (INFERENCE). A second armed run triggers on 3V3 falling below 3.20 V after start (dips).
- Statistics: 0 failures in 100 starts bounds the failure rate below about 3 % with 95 % confidence (rule of three, the same reasoning report 14 applied to 30 starts).

### 4.9 Brown-out and bus interruptions

**DC-side, preferred (no mains involvement), with the bench supply as bus, full load (within the supply's 10 A) and then 10 % load (INFERENCE):**

1. Slow ramp down: lower the bus from nominal to 0 at about 1 V/s. Expected (REQ R-ACL-02): PG deasserts first, then at least 1 ms later and before any rail leaves its window, all rails go off together and discharge; never more than 1 ms between "in window" and "below 10 %"; no chatter, no partial state at any bus voltage.
2. Slow ramp up from 0 to nominal at about 1 V/s: no output until the bus has been valid for ≥ 200 ms, then one clean start (REQ R-ACL-03). Try also a very slow ramp (0.1 V/s) around the UVLO threshold.
3. Hold at each voltage between UVLO-falling and UVLO-rising for 10 s: outputs either fully in window or fully off.
4. Short interruptions with the ESP32 relay: bus off for 1, 5, 10, 20, 50 ms and 0.5 s at full load. Record whether rails stay in window (board hold-up from its bus capacitance) or go cleanly through a full off-discharge-restart cycle. A relay bounces; capture the bus too.

**AC-side, optional, variac.** A variac (autotransformer) does not isolate the output from mains; it only changes the voltage (INFERENCE; standard electrical knowledge). If used: variac feeding **only** the certified AC-DC unit through its normal mains lead; nothing on the scope touches the AC side; measure only the bus and the outputs; set 127 V, then lower slowly to 90 V (REQ R-MAINS-02 full performance from 100 VAC, stated derating at 90 VAC), then to the point where the AC-DC unit stops, then up again. Expected: the AC-DC unit either regulates the bus or stops; the board's UVLO converts a sagging bus into a clean shutdown (same criteria as above). If no variac is at hand, rely on the DC-side test plus the AC-DC unit's own datasheet.

**AC hold-up (REQ R-ACL-01, 16 ms at full load):** a smart plug cannot make a 16 ms dropout and the AC side is not probed. Accept the AC-DC unit's datasheet hold-up plus the DC-side interruption results. A rough check without touching mains: plug a small USB charger into the same switched socket and use its output collapse as the "AC lost" marker on one scope channel (INFERENCE; the charger's own hold-up adds an unknown few ms, so this only gives a lower bound).

### 4.10 Short-circuit test per rail

Order: bench supply as bus with limit 3 A first, then the AC-DC unit. One rail at a time, others at 10 % load (INFERENCE):

1. Short at the output header through 2.5 mm² wire and a switch rated for the DC current (or a heavy MOSFET), never by touching wires by hand.
2. Short applied while running: 1 s, 10 s, 60 s. Expected (REQ R-PROT-04): current limited to 120-140 % of the ceiling; sustained overcurrent (> 200 ms) shuts all rails off; up to 3 automatic retries at ≥ 1 s with full discharge, then latch; FAULT LED; PG low.
3. Start into short: short applied, then bus on: same behaviour, no fuse blown (input fuse must not be the first line of defence for an output short).
4. After removing the short and clearing the latch: clean monotonic restart, no overshoot above the static window.
5. Measure peak short-circuit current on a sense resistor or DC clamp; touch-check (thermocouple) the converter's switch and inductor right after the 60 s short.
6. Crowbar path (REQ R-PROT-03) is proven by 3.4 Method 2; do not try to provoke a real shorted high-side switch.

## 5. Step 4 - Pass/fail criteria

Two levels: **SCANNER LIMIT** = derived from the scanner's documented requirements (manual Contex section 3.3 and load datasheets); violating it means the board must never be connected. **DESIGN TARGET** = REQ value from `01-requirements.md`; violating it means the board is out of its own specification (decide fix or waiver in writing before scanner tests). All measured at the PCB output header unless stated.

| # | Quantity | SCANNER LIMIT (hard fail) | Basis | DESIGN TARGET | Basis |
|---|---|---|---|---|---|
| 1 | 3V3 static, all loads 0-100 %, bus range, cold and hot | 3.20-3.40 V (3.3 V ±0.1) | Manual 3.3.2, VERIFIED in report 04 | 3.26-3.34 V | REQ R-V-01 |
| 2 | 5V3 static | 5.20-5.30 V (5.3 V +0/-0.1); at the camera board ≥ 5.1 V | Manual 3.3.2/3.3.3, VERIFIED in report 04 | 5.22-5.30 V | REQ R-V-02 |
| 3 | 12V static | 12.0-13.0 V (+1/-0; manual figure also prints ±0.5) | Manual 3.3.2, VERIFIED in report 04 | 12.20-12.60 V | REQ R-V-03 |
| 4 | 24V static | 23.0-25.0 V (±1) | Manual 3.3.2, VERIFIED in report 04 | 23.5-24.5 V | REQ R-V-04 |
| 5 | Ripple + noise, Mean Well method, 3V3 and 5V3 | ≤ 100 mVp-p (old PPQ spec); ≤ 50 mVp-p is the ATX level the board is known to run on | VERIFIED in report 08 | ≤ 30 mVp-p | REQ R-RIP-01 |
| 6 | Ripple + noise, 12V | ≤ 150 mVp-p (PPQ); ≤ 120 mVp-p ATX | VERIFIED in report 08 | ≤ 50 mVp-p | REQ R-RIP-01 |
| 7 | Ripple + noise, 24V | ≤ 150 mVp-p (PPQ) | VERIFIED in report 08 | ≤ 100 mVp-p | REQ R-RIP-01 |
| 8 | 100/120 Hz component on 3V3, 5V3 | none visible above the switching ripple limit | INFERENCE | ≤ 10 mVp-p | REQ R-RIP-02 |
| 9 | Ramp shape, 3V3 and 5V3 (and the APEX 1.8 V core it feeds) | Monotonic; no setback > 50 mV between 10 % and 90 % | FPGA datasheets "monotonic", VERIFIED in report 08; 50 mV is INFERENCE | Same, all four rails | REQ R-RAMP-01 |
| 10 | Ramp time | Every logic rail at its minimum operating level ≤ 100 ms after it starts rising | FPGA datasheets, VERIFIED in report 08 | 10-90 % in 2-20 ms; all rails in window ≤ 1 s from bus valid, ≤ 2 s from AC on | REQ R-RAMP-01, R-RAMP-04 |
| 11 | Turn-on overshoot | Below the OVP minimum trip of that rail, and 3V3 ≤ 3.60 V (FPGA VCCIO recommended max), 5V3 ≤ 5.5 V (386EX max) | VERIFIED in report 08; combination INFERENCE | ≤ 3 % on 3V3/5V3, ≤ 5 % on 12V/24V, 0 A to ceiling, with R-RAMP-05 capacitance | REQ R-RAMP-02 |
| 12 | Order during ramp | No rail order that the ATX reference did not show; 5V3 and 12V not below 3V3 by more than 0.2 V | ATX behaviour accepted by the board, VERIFIED in report 08 (ATX guide) and measured n=1 (findings) | REQ R-SEQ-01 timing (all three within 20 ms; 24V after 3V3/5V3 in window) | REQ R-SEQ-01 |
| 13 | Power-down | No partial state; 3V3 never > 5V3 + 0.3 V | INFERENCE (back-powering, report 07) | Same plus active discharge | REQ R-SEQ-03 |
| 14 | PG | Never high while any rail is outside its window | INFERENCE | Delay 200 ms (100-500 ms option) after last rail in window; deassert ≤ 50 µs on a 5 %-wider window violation | REQ R-PG-01, R-PG-02 |
| 15 | OVP trip point | 3V3 ≤ 4.0 V (absolute max of FLEX/APEX VCCIO 4.6 V, with margin); 5V3 ≤ 6.3 V (386EX absolute max 6.5 V, with margin); 12V/24V below the load limits once known | Limits VERIFIED in report 08; margins INFERENCE | 3.70-3.90 / 5.85-6.10 / 13.8-14.4 / 27.0-28.0 V; common shutdown, latch, LED | REQ R-PROT-01, R-PROT-02 |
| 16 | OVP versus normal operation | No trip in any test of section 4 (starts, steps, cycles, brown-out) | INFERENCE | Same | REQ R-PROT-02 |
| 17 | Load-step excursion | 3V3 stays 3.00-3.60 V; 5V3 stays ≥ 4.9 V (above the worst-case L-class supervisor threshold 4.75 V plus ripple) | VERIFIED in report 08 (VCCIO window; supervisor 4.50-4.75 V); margin INFERENCE | 3V3 3.20-3.40, 5V3 5.10-5.40, 12V 12.0-13.0, 24V 23-25 V; back in static window ≤ 1 ms, ≤ 2 rings | REQ R-V-05; settle/rings INFERENCE |
| 18 | Repeated starts | 100/100 clean starts DC-side, 50/50 AC-side, 25/25 no-load; zero overshoot triggers; zero OVP/OCP trips | INFERENCE (rule of three, report 14) | Same | REQ §17 |
| 19 | Brown-out | Rails never between "in window" and "below 10 %" for more than 1 ms; no chatter; restart only after bus valid ≥ 200 ms | INFERENCE (no watchdog: a half-dead CPU rail hangs the board, report 08 / findings) | Same | REQ R-ACL-02, R-ACL-03 |
| 20 | Short circuit | No damage; other rails do not exceed their windows; no fuse blown | INFERENCE | Limit 120-140 % ceiling; > 200 ms → all off; 3 retries ≥ 1 s, then latch | REQ R-PROT-04 |
| 21 | Thermal (extrapolated to 50 °C ambient) | Every part inside its rating | INFERENCE | ≥ 15 °C margin; copper rise ≤ 20 °C; header rise ≤ 30 °C | REQ R-TH-01, §16; Molex criterion VERIFIED in report 07 |
| 22 | Efficiency | Loss consistent with thermal result | INFERENCE | ≥ 85 % at 50-100 % (proposal) | INFERENCE |
| 23 | Monitor header | Taps within ±1 % of rail / factor; no supply pin present | REQ R-MON-01 | Same | REQ R-MON-02 |

A board that meets all SCANNER LIMIT rows but misses a DESIGN TARGET row may go to section 6 only with a written waiver naming the row and the reason (INFERENCE).

## 6. Step 5 - First connection to the scanner (staged)

Pre-conditions: Step 1-4 complete and passed on this board; the harness pinout (REQ OD-2) measured and written down; ATX reference captures of the scanner exist (REQ OD-8), so there is something to compare with; scanner currents (OD-1) measured if possible.

Never hot-plug J18 or any scanner connector: tin contacts must not make or break current, the mating order is random, and the edge rings (VERIFIED in report 07, Tin Commandments and TI SLUAAL8). Every connect/disconnect with the bus off and rails discharged (rail LEDs off, meter < 0.3 V).

### 6.1 Stage S0 - harness, everything unpowered

1. Original harness (PSU-end VHR housings to J18 plug, LMx J10 plug, interface lead) on the bench or in place but **unplugged at both ends**.
2. Continuity pin by pin from each VHR position to each far-end position; fill the harness table (section 8.3). Confirm the physical pin functions; the datasheet and manual number the VH headers from opposite ends (VERIFIED in report 01/04; REQ C-8).
3. Insulation: each rail wire to every other wire and to chassis: open.
4. Compare with the new board's silkscreen rail names (R-CON-02). Any mismatch: stop.

### 6.2 Stage S1 - harness live on the new board, scanner ends free

1. Plug the harness into the new board only. Far ends hang free, insulated (no two housings touching).
2. Add a small load at each far end where practical (e.g. a 10 Ω 5 W from a 5V3 position to a GND position of the J18 plug) so a high-resistance crimp shows as a drop (INFERENCE).
3. Bus on (bench supply, limit 2 A). Back-probe each far-end position with the meter, black lead on a GND position **of the same housing**: the right voltage at the right pin, GND positions at 0 V, empty positions at 0 V. Record.
4. Bus off; rails discharged.

### 6.3 Stage S2 - scanner-side input resistances (unpowered)

As in the bench checklist block 2: resistance of each rail to GND at J18 (+5, +3, 5V_CAM, 12V_CAM side), at LMx J10 and at the interface lead connector, with the scanner unplugged from any supply. Record and compare with earlier readings. A rail that reads near 0 Ω on the scanner side: stop and investigate the scanner, not the supply.

### 6.4 Stage S3 - interface board alone, out of the scanner

Rationale (INFERENCE): the interface board is the only scanner load with an available spare (a refurbished Q1278-60015 was listed at US$ 158.50, VERIFIED in report 04, https://wideimagesolutions.com/products/interface-board-for-the-hp-designjet-815mfp-5500mfp-4200-series-q1278-60015-refurbished), and it has its own supply lead (findings: 3.3 V from the PSU via J2). It must be **removed from J21** for this stage: powering it while it is plugged into an unpowered main board would drive signals into an unpowered board, which can turn on protection structures and push current through other pins (VERIFIED in report 07, ADI "powering ICs on and off").

1. Bus off. ESD precautions. Remove the interface board from J21, place it on an insulating surface, connect only its supply lead from the new board's harness.
2. Bus on from the bench supply with the current limit at about 1 A (INFERENCE; the board's real current is unknown).
3. Watch: +3.3V_D1 (3.3 V ±0.1) and R34 top (+5.3 V +0/-0.2) per manual 3.8/3.9 (VERIFIED in report 04); bus current; LED D4; no heat (finger-safe test after 1 min, then thermocouple).
4. Abort if: any value outside those windows, current limit reached, smell or a part above 60 °C (INFERENCE).
5. Bus off; refit the interface board on J21 only for Stage S5 (Stage S4 runs without it).

If removing the interface board is judged too risky for its connector, skip S3 and go to S4 (REQ notes the 4-wire lead pinout is still UNKNOWN).

### 6.5 Stage S4 - scanner without the interface board

Rationale: with the interface board out, the panel is known to show Ready 4x (MEASURED, findings), so there is a known expected state. The main board, cameras and lamp/motor board are powered together: they are wired to each other by signal cables, so splitting them would back-power whichever is left unpowered (INFERENCE from the same ADI source). Do not disturb camera cables or switches (bench checklist rules).

Set-up:
- Bus from the bench supply (300 W class), current limit at the expected scanner bus current + 50 % (from OD-1 if known; otherwise 5 A at 24 V or 10 A at 12 V, INFERENCE).
- Scope at the scanner side: CH1 5V_CAM, CH2 +3, CH3 +5, CH4 CPU RESET (pin 110, active high, measured on a via or passive part, never on the pin itself; bench checklist). Single shot on 5V_CAM rising.
- ESP32 on the new board's monitor header; if the console point (J12 candidate, 115200 8N1) is known, its listening input on GPIO16 to log boot messages (sketch feature; console location per findings/updates).
- Meter ready for SUC test points: 5V_CAM (5.3 V +0/-0.2), +3 (3.3 V ±0.1), +5 (5.1 V +0.1/-0.2), 12V_CAM, APEX_SUP (1.8 V ±0.1) (VERIFIED in report 04 / findings).

Run:
1. Bus on. Watch the bench supply current during the first second, the scope capture, the panel, the console.
2. Within 10 s: read all SUC test points and the camera board point (C46/C918 ≥ 5.1 V) (VERIFIED in report 04).
3. Leave on 5 minutes; check temperatures of the new board and of the J18/J10 housings (thermocouple).
4. Bus off; 2 minutes; repeat 5 times. Compare each capture with the ATX reference captures (OD-8).

### 6.6 Stage S5 - complete scanner

1. Bus off; refit the interface board; reconnect.
2. Bench supply as bus for 5 starts, then the certified AC-DC unit for the rest.
3. Expected state: the scanner's current baseline (Ready or Wait 2x camera-class code, see findings); the power supply is not expected to fix the camera or FireWire faults by itself (REQ §17 item 4).
4. Cold-start series: at least 30 starts with the unit off ≥ 10 minutes between starts (REQ §17 item 2), scope on 5V_CAM, +3, +5, RESET each time; pass = 30 of 30.
5. Then idle 1 h and one scan (if the scanner allows), reading rails at SUC and at the camera board during the scan.

### 6.7 Abort criteria (any stage, act immediately: bus off by its switch, never by pulling J18)

| Observation | Action |
|---|---|
| Bench supply in current limit, or bus current > expected + 50 % | Off; back to S2 and section 4.10 |
| Any rail at SUC outside its manual window for more than the ramp | Off; compare with S1 readings (harness drop?) |
| Any rail ramp non-monotonic or with an order different from the ATX reference | Off; analyse capture before another start |
| RESET released before +5 and +3 are in window, or more than one RESET edge | Off; this is the original fault class; analyse |
| New board FAULT LED, OVP or OCP event | Off; do not clear and retry before the cause is known |
| Panel code never seen before (e.g. Ready 1x = SUC error) or console stopping at a step earlier than the ATX baseline | Off; compare console logs |
| Smell, smoke, crackle, any part > 60 °C on the scanner side, connector housing > 30 °C above ambient | Off; inspect |
| PG of the new board low while the scanner runs | Off; rails were out of window |

## 7. Safety

1. **Mains only inside the certified unit.** The AC-DC unit is wired exactly per its installation manual, with its PE/FG terminal to the scanner chassis (REQ R-SAFE-02, R-SAFE-04), mains lead strain-relieved, covers fitted. The custom board is SELV only (REQ R-SAFE-01). On LME-based models the mains path to the supply passes through the lamp board's J1 (REQ R-CON-06): treat that area as live.
2. **Never probe the AC side.** No probe, meter lead or clip on the AC-DC unit's input, its primary heatsinks, or the lamp board's mains/±200 V area. No plan step needs it (REQ R-SAFE-03).
3. **Enclosure and discharge.** Open-frame AC-DC units keep their bulk capacitor charged after unplugging; wait at least 5 minutes before handling it (bench checklist rule), and handle only from the DC side.
4. **Variac is not isolation.** An autotransformer shares one winding between input and output, so its output stays referenced to mains (INFERENCE, standard knowledge). Use it only to feed the certified unit, never to "isolate" anything for probing.
5. **Never float the scope.** Floating a ground-referenced oscilloscope by cutting its earth or through an isolation transformer puts its chassis at the probed voltage; Tektronix calls it unsafe and says it should never be done (VERIFIED, https://download.tek.com/document/3AW_19134_2_MR_Letter.pdf). All measurements in this plan are on SELV nodes referenced to the board GND, so the scope stays earthed.
6. **Ground loops.** Two separate ground paths joined at two points form a loop that picks up varying magnetic fields (VERIFIED, same Tektronix note). In practice (INFERENCE): all probe grounds on the same GND node (the output capacitor negative or the R-TP-01 GND points); never clip a probe ground to a node other than GND (with an earthed scope that shorts the node to earth through the scope); bench supply outputs are usually floating, but check whether the AC-DC unit's DC minus is tied to earth (REQ R-SAFE-05 says the board must not tie GND to chassis; the scanner may); laptop on battery during ripple work; the ESP32's USB is another earth path.
7. **Battery-powered or isolated-channel scopes** may measure floating nodes within their rated category, but even then never on this plan's mains side (INFERENCE).
8. **Heat and current.** Resistor plates reach temperatures that burn; keep them on a metal tray away from cables and paper; never leave a soak or a cycle series unattended (report 14 gives the same rule for its dummy loads). 10 A at low voltage does not shock but a shorted wire or ring can burn: remove rings and watches.
9. **Fuses** in the bus line at every stage (1 A first power, 3 A partial load, then the design fuse value).

## 8. Printable checklist and results templates

### 8.1 Checklist

```
BOARD SERIAL: ________  DATE: ________  AMBIENT: ____ °C  BUS: 12 / 24 V  OPERATOR: ________

STEP 1 - INCOMING (no power)
[ ] 1.1 Assembly report and BOM compared, DNP positions empty, photos taken
[ ] 1.2 Loupe inspection: bridges, tombstones, cracks, cold joints, debris
[ ] 1.3 Polarity: electrolytics, tantalums (band = +), TVS, Schottky, LEDs, IC pin 1
[ ] 1.4 FB and OVP divider markings read; computed set-points and trips match design
[ ] 1.5 Output header orientation and silkscreen match measured harness pinout
[ ] 1.6 Resistance table filled (bus, 4 rails, rail-to-rail, GND-chassis open)
[ ] 1.7 Option links recorded (sequencing, PG delay, RESET_HOLD form, sense)

STEP 2 - FIRST POWER, NO LOAD
[ ] 2.1 Bench supply 100 mA limit, 1 A fuse; slow ramp; no-load current = ____ mA
    (or AC-DC unit + 1 A fuse + bulb in bus +; bulb dark)
[ ] 2.2 Rails at header in static windows; LEDs and PG correct; monitor taps OK
[ ] 2.3 Scope: rise 2-20 ms, monotonic, order, overshoot, PG delay, power-down
[ ] 2.4 Restart lock-out (off 0.3 s: no restart until <10 % and 1 s)
[ ] 2.5 OVP Method 1 on 3V3 / 5V3 / 12V / 24V: trips ____ / ____ / ____ / ____ V
[ ] 2.6 OVP Method 2 (trim offset) per rail; chain: all off, PG low, FAULT, crowbar
[ ] 2.7 Each fault LED provoked and cleared as documented
[ ] 2.8 ESP32 sketch extended (4 rails, PG, FAULT, relay, CSV per cycle) and tested

STEP 3 - LOAD
[ ] 3.1 10/50/100 % per rail, then all 50 %, all 100 %, both bus limits
[ ] 3.2 Cross-regulation incl. 0 A on one rail with others at 100 %
[ ] 3.3 Efficiency at 10/50/100 %, both bus limits
[ ] 3.4 Thermal soak ____ h; steady state reached; extrapolated to 50 °C
[ ] 3.5 Ripple, Mean Well method, each rail 10 % and 100 %, both bus limits
[ ] 3.6 Ripple at board capacitors; pickup check; line-frequency component
[ ] 3.7 Load step per rail, both edges, both bus limits, with capacitive load
[ ] 3.8 Start into no load (10), full load (10), full load + capacitance (10), pre-bias
[ ] 3.9 AC-side starts 5 at full load, 5 at no load (smart plug)
[ ] 3.10 Cycles: DC 100 ___ fails, AC 50 ___ fails, no-load 25 ___ fails; scope armed: ___ events
[ ] 3.11 Brown-out DC ramps down/up, holds, interruptions 1-500 ms; (variac optional)
[ ] 3.12 Short per rail: 1 s / 10 s / 60 s, start into short, retries then latch

STEP 4 - VERDICT
[ ] 4.1 All SCANNER LIMIT rows pass
[ ] 4.2 DESIGN TARGET rows pass, or written waiver: ______________________

STEP 5 - SCANNER (never hot-plug)
[ ] S0 Harness continuity and insulation table complete; matches silkscreen
[ ] S1 Harness live on board, far ends free: right voltage at right pin
[ ] S2 Scanner-side resistances recorded, no short
[ ] S3 Interface board alone (removed from J21): +3.3V_D1 ____ V, R34 ____ V
[ ] S4 Scanner without interface board: Ready 4x expected; SUC points in window; 5 starts
[ ] S5 Complete scanner: 30/30 cold starts; idle 1 h; scan; rails at SUC and camera
```

### 8.2 Results table template

| Test ID | Condition (bus V, loads per rail, ambient) | Quantity | Measured | Limit (scanner / design) | Pass/Fail | Capture or log file | Notes |
|---|---|---|---|---|---|---|---|
| 1.6-3V3 | unpowered | R to GND | | expected ____ | | | |
| 2.2-5V3 | 24 V, 0 A | DC at header | | 5.20-5.30 / 5.22-5.30 V | | | |
| 2.3-ramp | 24 V, 0 A | 3V3 10-90 %, setback, overshoot | | ≤100 ms, ≤50 mV / 2-20 ms, ≤3 % | | S2-01.png | |
| 2.5-OVP-3V3 | Method 1 | trip (rail equiv.) | | ≤4.0 / 3.70-3.90 V | | | |
| 3.5-rip-5V3-100 | 24 V, 10 A | Vpp, Mean Well | | ≤100 / ≤30 mVpp | | | |
| 3.7-step-3V3 | 2.5→7.5 A | undershoot / overshoot / settle | | 3.00-3.60 V / 3.20-3.40 V, ≤1 ms | | | |
| 3.10-DC | 100 cycles | fails / overshoot events | | 0 / 0 | | cycles_dc.csv | |
| ... | | | | | | | |

### 8.3 Harness table template (Stage S0/S1)

| Board header pin (silkscreen name) | Wire colour | Far-end housing and position | Continuity (Ω) | Insulation to other wires / chassis | Live voltage at far end (S1) | OK |
|---|---|---|---|---|---|---|
| CN2-? (5V3) | | J18-? | | | | |
| CN2-? (12V) | | J18-? / J10-5 | | | | |
| CN2-? (24V) | | J10-6 | | | | |
| CN3-? (3V3) | | J18-? / interface lead-? | | | | |
| CN3-? (GND) | | | | | | |

### 8.4 Thermal log template

| Time (min) | Ambient | Inductor 3V3 | Inductor 5V3 | Switch/IC 3V3 | Switch/IC 5V3 | 12V conv. | Hottest cap | Bus input element | Header pins | 3V3 | 5V3 | 12V | 24V | Bus I |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | | | | | | | | | | | | | | |
| 10 | | | | | | | | | | | | | | |

## 9. Sources read for this plan

Local: `research/psu/07`, `08`, `14`; `docs/en/hp815mfp-bench-checklist.md`; `docs/en/hp815mfp-findings.md`; `research/psu/README.md`, `01`, `04`, `09` (excerpts); `tools/esp32-monitor/scanner_monitor.ino`; `design/psu-v2/01-requirements.md`.

Web, read 5 Dec 2026: ADI "Line and Load Transient Testing for Power Supplies"; TI AN-1733 (SNOA507) "Load Transient Testing Simplified"; Tektronix "Fundamentals of Floating Measurements and Isolated Input Oscilloscopes"; Calex emissivity article; product pages Soldafria (1 Ω 50 W) and Mercado Livre (DL24); TMG Eletrônica 1 Ω 50 W aluminium (R$ 195,00, https://www.tmgeletronica.com.br/resistor/resistor-de-aluminio-50w/resistor-de-aluminio-1r-50watts-5-gold-dourado-resistors-aluminium-2-terminais; not chosen, price only); Amazon BR search result listings for the other items (title, price and delivery text only, product pages not opened).

Not verified / gaps: specifications of the cheap electronic loads beyond their titles (minimum voltage at full current, transient behaviour); whether the chosen smart plug supports repeating cycle schedules; the AC-DC unit model and its hold-up, capacitive-load limit and DC-minus earthing (not yet selected); the board schematic (all "expected" values in sections 2 and 3 must be filled from it); a primary source stating that a variac gives no isolation was seen only in search snippets and is therefore given as INFERENCE.
