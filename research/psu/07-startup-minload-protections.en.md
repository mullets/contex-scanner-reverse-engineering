# 07 - Start-up, minimum load and protection behaviour (Mean Well PPQ-1003D feeding a scanner main board)

Versão em português (principal): [07-startup-minload-protections.md](07-startup-minload-protections.md)

## Resumo (pt-BR)

- A folha de dados da PPQ-1003D confirma carga mínima de 2 A no +5 V e 0,2 A no +12 V; a proteção de sobrecarga é por **corrente constante com retorno automático** (não é "hiccup"), e a de sobretensão (3,3 V e 5 V) **desliga as saídas até religar a rede**.
- Consequência lógica: se o defeito some ao reconectar apenas o conector DC, com a rede ligada, um travamento de OVP é improvável, porque tirar a carga não rearma um latch que exige desligar a rede. Isso é inferência, a confirmar no osciloscópio.
- As hipóteses mais fortes são: (a) a placa do scanner puxa menos de 2 A no +5 V enquanto está em reset, deixando a fonte fora da faixa garantida e os trilhos de 12 V/24 V fora de tolerância; (b) rampa lenta ou não monotônica (a fonte especifica 50 ms de subida, contra 0,1 a 20 ms de uma ATX), que o circuito de reset da placa não tolera; (c) contato ruim em terminais estanhados (Mini-Fit e também o JST VH da própria fonte).
- 4,95 V e 5,10 V estão ambos dentro de ±3 %; medições únicas com multímetro não distinguem nada. O sinal da diferença (tensão menor com a placa parada) não combina com queda em contato.
- Capacitores eletrolíticos envelhecidos (ESR alto, pior a frio) e o capacitor de VCC do FAN4803 podem causar tentativas repetidas de partida; isso aparece como dente de serra nas saídas.
- Reconectar o conector com a fonte ligada é arriscado: contatos estanhados não devem abrir/fechar corrente, a ordem dos pinos não é controlada e há sobretensão por ressonância.
- O plano de teste no final usa 4 canais no lado da placa, disparo único na subida do +5 V, e a mesma captura com a fonte ATX como referência.

## 0. How to read this file

Labels:

- **VERIFIED**: read on a page fetched in this session. Two sources were read as full text (PPQ-1003 datasheet PDF, the TDK-Lambda/Power Electronic Tips article). The others were read through a fetch tool that returns an extraction of the page, so wording details may be lost; numbers quoted here were in those extractions.
- **REPORTED**: seen only in a search result or stated by a source I did not open.
- **UNVERIFIED / INFERENCE**: my own engineering reasoning, not found in a source. Treat as hypothesis.

"General" sections are theory valid for any multi-output off-line supply. Section 1 and section 7 are the only places with statements about this specific model or this specific symptom.

## 1. Model-specific facts (PPQ-1003D)

Source: Mean Well PPQ-1003 series specification, file title "PPQ-1003-20150717", <https://media.onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf> (read in full).

| Item | Value | Label |
|---|---|---|
| CH1 3.3 V | rated 10 A, range 0 to 15 A, tolerance ±3 %, adj. 3.14 to 3.63 V | VERIFIED |
| CH2 5 V | rated 10 A, range **2** to 15 A, tolerance ±3 % (4.85 to 5.15 V), adj. 4.75 to 5.5 V | VERIFIED |
| CH3 12 V | rated 2 A, range **0.2** to 3 A, load regulation ±6 %; tolerance printed as "+7,0, -2.0%" (most likely +7.0 / -2.0 %, i.e. 11.76 to 12.84 V) | VERIFIED (tolerance reading is my interpretation of a garbled cell) |
| CH4 24 V | rated 0.3 A, range 0 to 1 A, tolerance ±6 % | VERIFIED |
| Set-up / rise | 800 ms / 50 ms, stated at full load | VERIFIED |
| Overload | 105 to 135 % of rated power, **constant current limiting, auto-recovery** | VERIFIED |
| Over-voltage | CH1 3.6 to 4.3 V, CH2 5.75 to 6.75 V; shuts the outputs down, re-power on to recover | VERIFIED |
| DC connectors on the supply | JST VH headers (mating housing VHR, terminal SVH-21T-P1.1); 5 V on pins 1-3 of one header, 3.3 V on pins 1-3 and COM on pins 4-8 of the other | VERIFIED |
| Power-good output | none listed | VERIFIED (absence) |
| Rated power, cooling | 114.2 W with 17 CFM forced air; 70 % with natural convection up to 40 °C | VERIFIED |

Notes that follow from the table:

- The datasheet names no hiccup mode for overload. A repetitive start/stop pattern on this unit would therefore point to something other than the documented overload protection, such as a controller supply (VCC) problem. INFERENCE.
- The supply's own DC connectors are JST VH, so the Molex Mini-Fit 2x4 is on the harness or scanner side. There are at least two mated contact sets in series per rail, and both deserve the millivolt-drop test of section 5. INFERENCE.
- Both spot readings (4.95 V failed, 5.10 V good) sit inside the ±3 % band, so neither is a fault indication by itself. VERIFIED band, INFERENCE conclusion.
- A different product, the PPQ-100 (B/C/D), has hiccup overload protection and different rails; do not mix the two datasheets. VERIFIED at <https://www.meanwellaustralia.com.au/sites/default/files/2024-09/MEAN%20WELL%20PPQ-100%20DATA%20SHEET.pdf>.

Controller (FAN4803, Fairchild/onsemi datasheet, <https://www.mouser.co.uk/ds/2/308/FAN4803-1122286.pdf>), all VERIFIED via extraction:

- PFC and PWM sections both start when VCC reaches about 12 V (11.5 to 12.5 V) and stop at about 9.1 V; hysteresis about 2.9 V.
- VCC over-voltage comparator at about 16.2 V stops the PFC drive and is self-resetting, not latching. VCC is used as a proxy for the PFC bus (about 15 V on VCC for 400 V).
- PWM current limit ("DC ILIMIT") is pulse-by-pulse at about 1.5 V; no hiccup timer is described.
- The "-2" version runs the PWM stage at twice the PFC frequency (134 kHz against 67 kHz).
- The datasheet's example schematic has secondary rectifiers plus an output inductor, which looks like a forward stage. The datasheet does not name the topology, and I have no schematic of the PPQ-1003, so the topology of this unit is UNVERIFIED.

How Mean Well implements the latching output OVP in this unit (secondary SCR, opto to primary latch, etc.) is UNVERIFIED; the FAN4803 itself has no latching output OVP.

## 2. General: minimum load and cross regulation

- Mean Well's FAQ says multi-output units carry a per-channel minimum load, listed as the lower end of "current range", and that without it the output can be unstable or leave its tolerance band. VERIFIED: <https://www.meanwell.com/qa.aspx?c=9> (Q3).
- TDK-Lambda's explanation (read in full): only the main channel is sensed and fed back through the optocoupler; the others are "semi-regulated". With little load on the main channel the converter's pulse width becomes very narrow and the auxiliary rails fall, the more so when those rails are loaded; their example is a 12 V rail sagging to about 8 V. The opposite load pattern (main fully loaded, auxiliaries empty) pushes a 12 V rail above 14 V. VERIFIED: <https://www.powerelectronictips.com/helpful-tips-about-minimum-load-cross-regulation-specs/>. The same article on TDK-Lambda's own blog is REPORTED: <https://www.us.lambda.tdk.com/resources/blogs/20120409.html>.
- Same source: running below minimum load does not normally damage the supply but "can stress the user's equipment". VERIFIED, same URL.
- Leakage inductance is the usual root of poor cross regulation in multi-output flybacks; an unloaded output next to a fully loaded one tends to rise. Remedies are preloads, post regulators or active shunts, at a cost in efficiency. VERIFIED: Power Integrations circuit idea <https://www.power.com/sites/default/files/documents/circuit-idea_20031104.pdf>; TI Power Tips (Brian King) <https://www.ti.com/lit/pdf/ssztcw3>, where a simulated output at 10 mA rises markedly against a sibling at 1 A.
- A classic Unitrode design review adds that changing the load on one flyback output shifts the other through leakage-inductance energy. VERIFIED: <https://edgeworker.ti.com/lit/pdf/slup072>.
- In forward converters the equivalent effect is an output inductor going discontinuous at light load, letting that output climb toward the peak secondary voltage. UNVERIFIED in this session (my search for a primary source did not return one I could open); standard textbook material.

What this means during the load's own start-up (INFERENCE, general):

1. A digital board held in reset, or with its downstream converters not yet enabled, may draw far less than its running current. If that is below the supply's minimum, the supply is outside its guaranteed band for exactly the interval in which the board's supervisors decide whether power is good.
2. Which rail misbehaves depends on which one is sensed. Loaded auxiliaries sag when the sensed rail is light; unloaded auxiliaries rise when the sensed rail is heavy.
3. A large load step (board leaving reset, motors or lamp enabling) moves the semi-regulated rails in the other direction within milliseconds.

## 3. General: start-up into difficult loads, protection types, latch versus auto-recovery

Protection types:

- Mean Well lists foldback, constant-current, over-power, hiccup and shut-off overload protection, and two recovery styles: automatic, or manual re-application of AC. VERIFIED: <https://www.meanwell.com/qa.aspx?c=9> (Q13).
- Mean Well states that motors, lamps and highly capacitive loads draw a turn-on surge that can make start-up fail, and recommends constant-current-limiting supplies for them. VERIFIED: <https://www.meanwell.com/qa.aspx?c=10> (Q9).
- Hiccup mode means the unit switches off, waits, and retries until the overload is gone, with no manual reset; this is the contrast with latching. VERIFIED: <https://forum.digikey.com/t/what-is-hiccup-mode-hiccup-protection/4212>; a Mean Well distributor describes the retry interval as roughly one second: <https://www.power-supplies-australia.com.au/blog/mean-well-power-supply-hiccup-mode>.

Downstream converters as loads:

- Mean Well's FAQ on DC-DC LED drivers describes the constant-power trap: a boost-type driver starts at about half the rated voltage and then needs about twice the rated current; if the source cannot give it, the driver never starts. VERIFIED: <https://www.meanwell.com/qa.aspx?c=10> (Q20). The same logic applies to point-of-load regulators on a logic board (INFERENCE).
- TDK-Lambda's white paper on non-linear loads: inrush during the supply's own soft-start is short and harmless, whereas a discharged capacitor bank connected to an already regulated output is the hard case; in their example relay contact bounce made the supply restart three times. VERIFIED: <https://emea.lambda.tdk.com/at/KB/How-to-handle-non-linear-loads-on-a-power-supply.pdf>.

Controller supply (VCC) hiccup, which is not an overload protection:

- TI's troubleshooting note for off-line controllers: the IC starts when VDD passes its turn-on threshold and stops when VDD sags to the turn-off threshold; if the auxiliary winding has not taken over by then, the unit cycles. More VDD capacitance, less output capacitance, or a faster output rise all help. Full load in constant-current mode is called the hardest start-up case. VERIFIED: <https://ti.com/lit/SLUA783>.
- Applied to a FAN4803 design, the cycle would run between roughly 12 V and 9.1 V on VCC. INFERENCE from the datasheet thresholds in section 1.

Over-voltage latch:

- Latching OVP stays off until input power is removed and re-applied. VERIFIED for Flex design note 012: <https://flex.com/downloads/dn012-ouput-overvoltage-protection>; TDK's FAQ on an external latch-type OVP says the input must be dropped briefly to release it and warns that input chatter at turn-on can cause false trips: <https://product.tdk.com/de/contact/faq/power-supplies-0047.html>.
- TDK lists typical OVP triggers: output trimmed too high, open sense lines, or voltage fed back from outside. VERIFIED: <https://product.tdk.com/en/contact/faq/power-supplies-0094.html>.
- Billings' Switchmode Power Supply Handbook has a chapter on turn-on overshoot: the output can exceed its set point before the loop takes control, even with soft start, through "race conditions in the control circuit". VERIFIED (excerpt only): <https://www.globalspec.com/reference/78996/203279/chapter-10-turn-on-voltage-overshoot-prevention>. That overshoot is larger at light load is common knowledge but UNVERIFIED here.

Would re-plugging the DC side clear an OVP latch? (INFERENCE)

- A latch that the datasheet says needs "re-power on" holds its state from energy on the AC side (primary VCC kept alive by the start-up resistor, or a secondary SCR held by a still-powered rail). Removing the load does not remove that energy. So with AC left on, re-plugging the DC connector should not bring the outputs back.
- Therefore: if the scanner comes alive after DC re-plugging alone, with AC never interrupted, a latched OVP is an unlikely cause. If the outputs are found at 0 V and only an AC off/on restores them, OVP latch becomes the lead suspect.
- Exception to keep in mind: if the mains switch is on the scanner and the person also cycles it while re-plugging, the two actions are confounded. The test matrix in section 8 separates them.

Why hot-plugging the DC connector can make a marginal system start (INFERENCE unless marked):

- The supply is already regulated and its soft-start is over, so the board sees a fast edge instead of a 50 ms ramp. A board that mis-resets on a slow or non-monotonic ramp may reset correctly on a fast one.
- The discharged board capacitance is a large momentary load. That satisfies the minimum load for an instant, and the TDK white paper shows such switched capacitance can even force the supply to restart (VERIFIED above).
- Contact bounce gives several power cycles in a few milliseconds; one of them may fall in the window the reset circuit likes.
- Fresh wipe on the terminals lowers contact resistance for a while (section 5).

## 4. General: non-monotonic ramps, soft start, aged capacitors

- Analog Devices on power-on reset: supply ramps should be monotonic; dips near a POR threshold cause failures, and because thresholds spread by 20 % or more between parts, the same ramp can work on one unit and fail on another. Ramps as slow as about 100 ms can also be a problem. Residual charge that keeps the rail above the lower POR threshold prevents a proper reset on the next attempt. VERIFIED: <https://www.analog.com/en/resources/analog-dialogue/articles/powering-ics-on-and-off.html>.
- The residual-charge point matters for retries: a quick off/on may fail where a longer off time works. INFERENCE.
- Reference for what the scanner board accepts from the PC supply: the Intel ATX12V design guide requires each output to rise in 0.1 to 20 ms, with a smooth positive slope from 10 % to 90 %, turn-on overshoot under 10 %, and a PWR_OK signal delayed 100 to 500 ms after the rails are good. VERIFIED: <https://www.manualsdir.com/manuals/128310/intel-atx12v.html?page=25> and <https://www.manualslib.com/manual/77811/Intel-Atx12v.html?page=23>.
- Comparison (INFERENCE): the PPQ-1003D's 50 ms rise is 2.5 times slower than the slowest ATX-compliant ramp and has no monotonicity guarantee and no power-good line. A board designed around ATX-like power may depend on properties the open-frame unit never promised.
- Electrolytic capacitors: Rubycon's technical notes say end of life shows as falling capacitance and rising tan delta/ESR, driven mainly by electrolyte loss through the seal and accelerated by heat (life roughly doubles per 10 °C cooler); at low temperature capacitance drops and ESR rises further. VERIFIED: <https://www.mouser.com/pdfDocs/al-technical-note_en.pdf>.
- Effects of aged capacitors on start-up (INFERENCE): high ESR on the output capacitors adds ripple and step-shaped glitches to the ramp and changes loop damping, which can add overshoot or ringing. A dried VCC capacitor stores too little energy to carry the controller from the start threshold to the point where the auxiliary winding feeds it, giving the VCC cycling of section 3. Both are worse cold, which fits "fails at first power-on, works after several tries" as the parts warm slightly. The unit runs at 70 % rating without forced air (section 1), so capacitor temperature history is relevant.

## 5. General: Mini-Fit Jr contacts, fretting, millivolt drop

Molex product specification PS-5556-001 (Mini-Fit Jr), VERIFIED: <https://www.farnell.com/datasheets/328793.pdf>:

- Contact resistance 10 mΩ maximum when new, 20 mΩ maximum after durability and environmental tests.
- Durability test is only 30 mating cycles.
- Current rating for 7 to 10 circuits: 7 A per circuit with 16 or 18 AWG and brass terminals (6 A phosphor bronze), 5 A with 20 AWG, 4 A with 22 AWG; the criterion is a 30 °C temperature rise.
- Low-level resistance test: 20 mV maximum, 100 mA, wire resistance subtracted.

Tin plating behaviour:

- Fretting corrosion is described as the main degradation mechanism of tin-plated connectors: micro-motion from vibration or thermal cycling breaks the oxide, fresh tin re-oxidises, debris builds up, and resistance climbs from about a milliohm to tens of milliohms, ohms, or open. Short high-resistance spikes appear before the average changes. VERIFIED: <https://www.connectorsupplier.com/?p=7033>.
- AMP's "Tin Commandments": at least 100 g normal force, wipe on engagement to break oxide, lubricate when stability is not assured, wear becomes a concern at around 50 cycles, and tin contacts should not make or break current because tin is not arc resistant. VERIFIED: <https://www.mikrocontroller.net/attachment/388232/Amp_-_Zinnkontakte_sncomrep.pdf>.
- That re-mating temporarily restores a fretted tin contact follows from the wipe mechanism but was not stated in a source I read. INFERENCE.

Arithmetic for this case (INFERENCE):

- At 20 mΩ, 5 A through one contact drops 100 mV. Supply and return paths add up, and the JST VH set at the supply adds again.
- A 2x4 Mini-Fit carrying 10 A on one rail needs at least two pins per rail to stay inside the 7 A rating; a single relaxed pin overloads its neighbour.
- However, the reported readings go the wrong way for a simple contact drop: a dead board draws less current, so a resistive drop would be smaller and the voltage higher. The lower reading on failed starts points more toward a regulation/load-state effect than toward contact resistance, unless the contact is so bad that the board browns out during inrush. Where the meter probes were placed (supply side or board side) decides this.

How to measure millivolt drop per contact:

1. Run the scanner (or a resistor load) so a known steady current flows; measure the current with a clamp or series shunt.
2. Measure DC millivolts from the wire crimp barrel on one side to the PCB pin or crimp on the other side of the same contact, back-probing without unplugging. Do it for each power pin and each COM pin.
3. R = V / I. Compare with 10 mΩ (new) and 20 mΩ (aged limit). Pins of the same rail should read alike; an outlier is the bad one.
4. Repeat while gently flexing the harness. A reading that jumps indicates a relaxed or fretted terminal.
5. Do the same across the JST VH headers on the supply.

## 6. General: risks of hot-plugging the DC connector

- TI application note SLUAAL8: plugging a live source into a board forms an RLC circuit from cable inductance and input capacitance, producing spikes and ringing that can exceed pin ratings; longer leads make it worse, and only series resistance (snubber) or clamps (TVS/Zener) tame it. VERIFIED: <https://ti.com/lit/pdf/sluaal8>.
- Analog Devices: recommended supply sequences should be respected; signals or rails present on an unpowered IC can turn on protection structures and drive large currents through other pins, with possible damage. VERIFIED: <https://www.analog.com/en/resources/analog-dialogue/articles/powering-ics-on-and-off.html>.
- A Mini-Fit housing has no staggered pins, so the order in which 3.3 V, 5 V, 12 V, 24 V and COM make contact during a live insertion is random. A rail arriving before ground, or 12 V/24 V before the logic rails, is exactly the sequence violation above. INFERENCE.
- Arcing at tin terminals erodes the plating (Tin Commandments, VERIFIED above), so each live re-plug makes the contact worse; 30 cycles is the tested durability (Molex, VERIFIED above).
- On the supply side, a discharged capacitor bank switched onto a regulated output can push the supply into its protection and make it restart (TDK white paper, VERIFIED above). With a latching OVP, any overshoot during the recovery from that step is a possible trip source. INFERENCE.

Practical consequence: stop using live re-plugging as the workaround. If a restart is needed, switch AC off, wait for the rails to decay to near 0 V, then switch on.

## 7. Candidate mechanisms for this symptom (INFERENCE, ranked by fit to the evidence so far)

| # | Mechanism | Fits | Does not fit / open point |
|---|---|---|---|
| 1 | 5 V below its 2 A minimum while the board is in reset, so semi-regulated rails are out of band at the moment the board checks them | ATX works; datasheet minimum loads; hot-plug gives a momentary load | Needs the board's idle current on 5 V; unknown |
| 2 | Slow or non-monotonic ramp that the board's reset circuit mishandles | 50 ms rise against 0.1 to 20 ms on ATX; no power-good; hot-plug gives a fast edge | Needs scope proof |
| 3 | Load-side reset/sequencing sensitivity (relative order of 3.3 V, 5 V, 12 V) | ATX has defined timing and PWR_OK | May be the same thing as 2 seen from the board |
| 4 | Aged capacitors: VCC cycling or ragged ramp, worse cold | "Several tries" pattern | Would normally also fail without re-plugging, by simple waiting |
| 5 | Connector contact (Mini-Fit and JST VH) | Re-plugging helps; tin terminals; cycle count already high | Voltage reading goes the wrong way; ATX test may have used the same Mini-Fit on the board side |
| 6 | OVP latch from start-up overshoot | Latch exists; light load raises overshoot risk | DC re-plug alone should not clear it; 4.95 V present on a failed start means the supply was not latched off at that moment |

Point 6 deserves emphasis: a reading of 4.95 V on +5 V during a failed start means the supply was running. A latched OVP would show about 0 V. So at least that one failed start was not an OVP latch. (Based on a single reported reading.)

## 8. Oscilloscope test plan

Common set-up:

- Probe only the secondary (DC) side with a grounded scope. The primary of this supply sits at rectified mains and about 380 to 400 V on the PFC bus. Row H below needs an isolated differential probe; skip it without one.
- 10:1 probes, shortest ground lead (spring clip), 20 MHz bandwidth limit, DC coupling, peak-detect or high-resolution acquisition, longest memory depth.
- Probe at the scanner board side of the Mini-Fit unless the row says otherwise. All grounds to the board COM pin.
- Single-shot trigger, 10 to 20 % pre-trigger. Record at least 10 cold starts (unit off for 10 minutes or more) and save every failed one plus two good ones.
- First capture the same channels with the ATX supply. That is the reference for ramp shape, rail order and timing that the board is known to accept.
- Pass limits from the datasheet: 5 V 4.85 to 5.15 V; 3.3 V 3.20 to 3.40 V; 12 V about 11.76 to 12.84 V; 24 V 22.56 to 25.44 V; OVP zones 5.75 V and 3.6 V upward.

Bench matrix before the scope work (separates latch from the rest):

| Action after a failed start | Outputs come back? | Meaning |
|---|---|---|
| Measure rails at the supply header, touch nothing | all about 0 V | supply is off: latch (OVP) or not starting |
| Measure rails at the supply header, touch nothing | rails present and in band | supply runs; fault is ramp, cross regulation, contact or board reset |
| Cycle AC only, DC connector untouched, 30 s off | starts | latch or reset-timing; not contact |
| Re-plug DC only, AC never interrupted | starts | not an OVP latch; ramp/min-load/contact/board |
| Leave everything alone for 1 to 2 minutes | starts by itself | retry cycling (VCC hiccup) or thermal/capacitor effect |

Scope plan:

| Row | Mechanism tested | Channels (probe point) | Trigger | Timebase | Signature that confirms it | Signature that excludes it | Cross-check |
|---|---|---|---|---|---|---|---|
| A | Baseline, all mechanisms | CH1 +5 V, CH2 +3.3 V, CH3 +12 V, CH4 +24 V (25 V on screen needs 5 V/div) | Single, CH1 rising, 1 V | 200 ms/div, then zoom to 10 ms/div | Any difference between failed and good starts, and against the ATX capture | Failed and good starts identical on all four rails: problem is not on the rails | Overlay with ATX reference |
| B | OVP latch | CH1 +5 V, CH2 +3.3 V, CH3 +12 V; peak detect on | Single, CH1 rising 1 V; second run: CH1 rising at 5.6 V and CH2 rising at 3.55 V to catch only overshoots | 20 ms/div for the edge; 500 ms/div to see the aftermath | Peak above 5.75 V on 5 V or 3.6 V on 3.3 V, then all rails fall to 0 V together and stay there until AC is cycled | Rails remain in band on a failed start; or outputs return with DC re-plug alone | Repeat with a 2.2 Ω 25 W resistor on 5 V (about 2.3 A): overshoot should shrink |
| C | UVLO / VCC hiccup (secondary view) | CH1 +5 V, CH2 +12 V | Auto, roll mode; or single on CH1 rising 0.5 V | 500 ms/div to 1 s/div, 10 s window | Repeating sawtooth: rails climb part-way, collapse, try again at a steady period (tenths of a second to seconds) | One clean rise and a flat line afterwards | Count attempts; warm the supply with a hair dryer (not hot) and see if cold starts improve; ESR-test output and VCC capacitors with power off and discharged |
| D | Slow or non-monotonic ramp | CH1 +5 V, CH2 +3.3 V, CH3 board reset line or supervisor output if accessible | Single, CH1 rising 0.5 V | 10 ms/div (5 ms/div for detail) | Plateau, dip or step between 10 % and 90 %; 10 to 90 % time well above 20 ms; reset released before rails are in band; 3.3 V/5 V order different from ATX | Smooth monotonic rise on failed starts, same rail order as ATX | Measure 10 to 90 % with cursors on five good and five failed starts |
| E | Cross-regulation / minimum load | CH1 +5 V, CH2 +12 V, CH3 +24 V, CH4 current on the 5 V wire (clamp probe) or voltage across a 10 mΩ shunt | Single, CH1 rising 1 V | 100 ms/div, 2 s window | 5 V current stays under 2 A while the board waits; 12 V or 24 V outside band or drifting in that interval; rails snap into band when current rises | 5 V current above 2 A within the rise time and all rails in band | Add preloads: 2.2 Ω 25 W on 5 V and 56 Ω 5 W on 12 V (about 0.21 A). If failures stop over 20 cold starts, this row is confirmed |
| F | Connector contact | CH1 +5 V at supply header pin, CH2 +5 V at scanner board pin; math CH1 minus CH2. Then the same for COM (supply COM against board COM) | Normal mode, CH2 falling at 4.6 V (dropout); or math trace above 150 mV | 1 ms/div for glitches; 200 ms/div for start-up | Math trace shows steps, spikes or more than about 20 mV per ampere per contact pair; dropouts on the board side that are absent on the supply side; changes when the harness is flexed | Both sides track within a few tens of millivolts during inrush and while flexing | DC millivolt-drop method of section 5 on every pin; inspect terminals for dark fretting marks, heat discoloration, spread sockets |
| G | Load-side reset problem | CH1 +5 V, CH2 +3.3 V (board side), CH3 reset line, CH4 a downstream regulator output or the CPU clock | Single, CH1 rising 1 V | 50 ms/div, then zoom | Rails clean, monotonic and in band, yet reset never releases, releases too early, or the downstream regulator stays off; behaviour differs from the ATX capture only in timing | Reset and downstream rails behave the same on failed and good starts | Hold the board in reset by hand (if a reset pin exists) and release 1 s after power: if it then always boots, the board needs a supervisor or power-good delay |
| H | VCC hiccup, primary confirmation (optional, differential probe only) | CH1 FAN4803 VCC to primary ground through an isolated differential probe; CH2 +5 V | Single, CH2 rising 0.5 V, or roll mode | 200 ms/div | VCC ramps to about 12 V, sags to about 9 V, repeats; outputs follow each attempt | VCC rises once to 12 V or more and stays between about 12 V and 16 V | Replace the VCC electrolytic and repeat |
| I | Hot-plug event itself (one capture only, to document the risk) | CH1 +5 V, CH2 +3.3 V, CH3 +12 V at the board | Single, CH1 rising 1 V | 100 µs/div to 1 ms/div | Bounce (several edges within milliseconds), ringing above the rail, rails arriving in random order | n/a | Compare edge speed with rows A and D: if only a fast edge boots the board, rows D and G are the cause |

Decision order after the captures (INFERENCE):

1. Rails at 0 V after a failure and overshoot seen in row B: OVP latch. Remedy direction: preload on 5 V, check trim-pot settings, check output capacitors.
2. Sawtooth in row C: controller supply or output capacitors. Remedy direction: replace electrolytics (VCC first).
3. Row E confirmed: permanent preload resistors or a supply without minimum load.
4. Row F confirmed: new terminals and housing, correct pin count per rail, no more live re-plugging.
5. Rows D or G confirmed with clean supply behaviour: add a reset supervisor or a delayed enable on the board, or use a supply with a defined ramp and power-good.

## Appendix: searches run (22)

Mean Well minimum load FAQ; PPQ-100 datasheet; PPQ-1003D datasheet; multi-output flyback cross regulation and leakage inductance; Mean Well capacitive/motor load start-up; FAN4803 datasheet; Molex Mini-Fit Jr product specification; TDK-Lambda minimum load and cross regulation; non-monotonic ramp and power-on reset; electrolytic ageing and start-up failure; constant-power loads and foldback; fretting corrosion of tin contacts; hot-plug overshoot; OVP latch and start-up overshoot; Power Integrations multi-output preload; forward converter coupled inductor cross regulation; VCC bootstrap capacitor hiccup; electrolytic end-of-life and cold ESR; ATX PWR_OK and rise time; Molex/AMP tin guidelines; Mean Well OVP "re-power on"; start-up overshoot at light load.

Sources searched for but not opened or not found: a primary source for discontinuous-mode output rise in multi-output forward converters; a Mean Well document describing how the PPQ-1003 OVP latch is built; the TDK-Lambda blog copy of the minimum-load article (identical text read elsewhere).
