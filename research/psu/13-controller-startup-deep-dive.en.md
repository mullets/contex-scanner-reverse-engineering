# 13 - Controller start-up and VCC supply: deep dive (FAN4803 and the PFC/PWM combo family)

Versão em português (principal): [13-controller-startup-deep-dive.md](13-controller-startup-deep-dive.md)

Research date: 2026-12-05. Round 2, candidate cause no. 1 only. Nothing here was measured on our unit and no cause is stated for it.

## Resumo (pt-BR)

- Achei um segundo tópico sobre a **mesma fonte** (placa "PPQ-1003-R4", FAN4803CP2), num fórum romeno, que descreve o circuito de partida ativa: um resistor de 15 kΩ vindo da tensão retificada, um transistor 2SC4242 com zener de 13,6 V na base, e depois a alimentação pelo secundário do indutor do PFC. É relato de fórum, a conferir na placa.
- A segunda página do tópico sueco (PPQ-1003D) dá a assinatura mais útil: todas as saídas sobem a cerca de 2/3 e caem a zero, sem parar, cerca de 70 vezes por minuto, com ou sem carga; depois da troca de eletrolíticos o ritmo ficou bem mais lento. Sem solução.
- Nos relatos com controladores da família (CM6800, ML4800, FAN4800, FAN4801, FAN4803), **nenhum** confirmou o eletrolítico do VCC como culpado de partida intermitente. Os culpados confirmados foram outros: resistores do divisor do PFC com cola condutiva, zener de 15 V em curto, eletrolítico do secundário, resistor do regulador de 3,3 V, o próprio CI.
- Em fontes com outros controladores e o mesmo esquema de partida, o eletrolítico do VCC e o resistor de partida aparecem como culpados confirmados, mas também há casos em que trocar o capacitor não resolveu.
- A literatura dá a conta: C = I × t / ΔV. Para o FAN4803 a janela é 2,4 a 3,4 V e o consumo 2,5 a 4 mA mais a carga de gate; os fabricantes da família recomendam 47 a 330 µF.
- Carga no instante da partida importa nos dois sentidos: carga pesada ou muito capacitiva atrasa a subida e o VCC acaba antes; carga leve demais deixa o enrolamento auxiliar sem energia. No FAN4803 o auxiliar fica no indutor do PFC, que para de chavear com carga leve.
- Dá para separar quase tudo pelo secundário com o osciloscópio (tabela abaixo). Medir o VCC no primário só com sonda diferencial ou transformador de isolamento; a alternativa barata é injetar 15 V externos no VCC com a rede desligada.

## Labels and reading depth

- **VERIFIED**: read by me in the full text of the fetched page or PDF (saved locally and searched).
- **VERIFIED-X**: read through a fetch tool that returns an extraction of the page; wording and details may be incomplete.
- **REPORTED**: forum anecdote, read on the page; not independently confirmed.
- **UNVERIFIED**: seen only in a search snippet.
- **INFERENCE**: my reasoning or arithmetic from read numbers.

## 1. Controller family: start-up numbers read in the datasheets

| IC | UVLO on | Hysteresis / off | Start-up current | VCC clamp / OVP | Other | Source |
|---|---|---|---|---|---|---|
| FAN4803 / ML4803 | 12 V (11.5-12.5) | 2.9 V (2.4-3.4), off 9.1 V | 0.2 mA typ, 0.4 max | OVP 16.3 V (15.5-16.8); clamp 17.5 V at 10 mA (16.7-18.3) | no VIN-OK, no PWM soft start | Fairchild FAN4803 datasheet REV 1.2.3, Electrical Characteristics and "Generating VCC": https://www.mouser.co.uk/ds/2/308/FAN4803-1122286.pdf (VERIFIED) |
| ML4824 | 13 V (12-14) | 3.0 V (2.7-3.3) | 0.7 mA typ, 1.0 max | internal shunt 13.5 V (12.8-14.4), max 55 mA | current-fed part; PWM soft start pin, VIN-OK | Fairchild ML4824 datasheet REV 1.0.6, "Generating VCC": https://www.mouser.com/datasheet/2/149/ML4824-1-1010935.pdf (VERIFIED) |
| ML4800 | 13 V (12.4-13.6) | 2.8 V (2.5-3.1) | 200 µA typ, 350 max | none inside; needs external 15 V regulator or zener | voltage-fed part | Fairchild ML4800 datasheet, "Generating VCC": https://www.mouser.com/datasheet/2/149/fairchild%20semiconductor_ml4800-320583.pdf (VERIFIED) |
| CM6800U / 02U / 62U | 13 V (12.5-13.5) | off 10 V (9.5-10.5) | 50 µA typ, 65 max | 17 V zener (16.15-17.85) at 20 mA | runs from 10 to 17.9 V | Champion CM6800U family datasheet Rev 1.0 (2014), "Generating VCC": https://www.kediman.com/attaches/2017/04/908-0n4C6q.pdf (VERIFIED) |
| CM6803 | 15 V (14.7-15.3) | 5 V | 100 µA typ, 150 max | VCC OVP 17.9 V, resets 16.4 V; no internal zener | VIN-OK, 10 ms PWM soft start | Champion CM6803 datasheet: https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/188/CM6803.pdf (VERIFIED) |

FAN4800, CM6802, CM6805 and ML4841 datasheets were not opened this round (FAN4800 links returned 404 or a missing-document page), so no numbers are given for them.

What the manufacturers say about the VCC network (all VERIFIED, same sources):

- FAN4803: the internal clamp must be protected by a series resistor to the bias supply (typically 14 to 18 V), sized for the IC's 4 mA maximum plus both gate-drive currents; the clamp tolerates 10 mA. The OVP comparator acts on the PFC only and is self-resetting; the datasheet example ties 15 V on VCC to 400 V on the bus and 16 V to 426 V.
- FAN4803: VCC is expected from a winding on the boost inductor. At light load the PFC can run away until VCC OVP stops it, and the cure shown (Fig. 9) is an offset on ISENSE that forces the PFC duty to zero at light load.
- ML4824: worked example for the series resistor, RBIAS = (20 V - 14.6 V) / (19 mA + 11 mA) = 180 Ω, check at minimum VCC gives 42.2 mA against the 55 mA limit; an electrolytic of 100 to 330 µF is said to be needed in most applications, also as part of the start-up bootstrap.
- ML4800: RBIAS = (20 V - 15 V) / (6 mA + 9 mA + 5 mA) = 250 Ω, 240 Ω chosen; electrolytic 47 to 220 µF.
- CM6800U: bootstrap winding may sit on the PFC choke or on the DC-DC transformer; winding voltage to be set between 15 and 18 V; RC filter between winding and VCC with R × IVCC about 2 V; electrolytic 47 to 220 µF.
- CM6803: an RC filter between the bootstrap winding and VCC is called necessary. Champion's list of improvements over the FAN4803 includes the VIN-OK comparator and the 10 ms soft start, which confirms the FAN4803 has neither.

## 2. The PPQ-1003D start circuit as described in a forum (REPORTED)

Source: elforum.info, "FAN4803 (ML4803)", 3 pages, all read: https://www.elforum.info/topic/33851-fan4803-ml4803/ (pages /page/2/ and /page/3/). A poster repairs a supply marked "PPQ-1003-R4" on the board and on C1, identified by him as PPQ-1003D, with 3.3 V 10 A, 5 V 10 A, 12 V 2 A, 24 V 0.3 A.

| Item reported | Detail |
|---|---|
| Start feed | A single 15 kΩ resistor fed from the 100 Hz pulsating rectified voltage, taken before diode CR1 |
| Start regulator | Transistor 2SC4242 with a 13.6 V zener on its base; the regulated voltage on the emitter feeds C11 (the VCC rail) |
| Run supply | Secondary of the PFC choke (L2); PFC MOSFET 2SK1940, PWM MOSFET 2SK2850 (single-switch) |
| Capacitors near the IC supply (named by a replier from the poster's drawing) | two 1 µF / 50 V, one 4.7 µF / 50 V, one 470 µF / 25 V |
| Secondary | 2 x SBL3040PT (3.3 V and 5 V), BYQ28X200 (12 V), AN7924 for 24 V, 2SA1020 + TL431 for 3.3 V, op-amp "6358", optocoupler PC123 |
| Preloads | 27 Ω on 3.3 V, 51 Ω on 5 V, 270 Ω on 12 V, 2-3 W |
| OVP | second optocoupler driven through zeners of 3.6 V and 5.4 V from the 3.3 V and 5 V rails; on the primary its transistor fires a BT169D thyristor |
| Symptom of that unit | all outputs low, stable but noisy, no power available; converter measured at 33 kHz |
| Measurements | pin 7 steady at 14.6 V with heavy noise, no cycling; pin 6 no voltage; IC replaced with no change; capacitors checked by capacitance only |
| Advice given | replace the two 1 µF and the 4.7 µF first (and the 470 µF), regardless of capacitance reading, because ESR is what matters; scope pin 7 for cycling between the on and off thresholds |
| Outcome | unresolved; owner gave up after finding no bad part |

INFERENCE from this description plus the datasheet numbers (to be checked on the board, values come from one forum post):

- Regulator output is about 13.6 V minus one base-emitter drop, roughly 13 V. The IC needs 11.5 to 12.5 V to start, so the margin is small: a zener that reads low, a leaky VCC capacitor or a weak transistor could leave VCC parked below the start threshold.
- Unlike a plain bleed resistor, this regulator sits above the 9.1 V stop level. It can keep the IC alive by itself whenever 15 kΩ can deliver the running current: 4 mA needs about 73 V of instantaneous rectified voltage (4 mA × 15 kΩ + 13 V), before gate-drive current is added. Whether the rail dips to 9.1 V therefore depends on gate charge and on the PFC-choke supply taking over.
- The 51 Ω preload on 5 V draws about 0.1 A, far below the 2 A minimum load of the datasheet.

## 3. Failure mechanisms documented, with sources

### 3.1 VCC electrolytic: capacitance and ESR

- Mechanism (VERIFIED): the IC starts at the upper threshold and stops at the lower one; if the auxiliary winding has not taken over, the unit cycles. TI lists the cures: more auxiliary turns, more VDD capacitance, less output capacitance, lower series resistance in the auxiliary diode path. TI SLUA783 "Troubleshooting TI PSR Controllers", section 2.1: https://www.ti.com/lit/pdf/slua783
- Worked calculation (VERIFIED-X): onsemi AND8069/D, section "Reducing the Burst in Overload Mode", pp. 11-12, uses C × V = I × T. With 22 µF, 1.5 mA and a 12 V to 10 V window it gets 29 ms of running time; it adds that this time should exceed the output rise time. https://onsemi.com/download/application-notes/pdf/and8069-d.pdf
- Worked design example (VERIFIED-X): TI UCC28C4x datasheet SLUS458I, section 8.2.2.9 "Start-Up Circuit": 420 kΩ start resistance giving 250 µA at low line, a 120 µF VDD capacitor, start-up time about 7 s. https://ti.com/document-viewer/UCC28C45/datasheet/GUID-45491580-EBE7-4979-B9B6-47B46ED75213
- Method (VERIFIED-X): TI UCC28740 datasheet SLUSBF3D, section 8.2.2.8, sizes CVDD as the largest of three results: start-up until the output reaches its target, a load-dump transient, and no-load ripple. https://ti.com/document-viewer/UCC28740/datasheet/vdd-capacitance-cvdd-slusbf33440
- Applied to the FAN4803 (INFERENCE): hold time per microfarad is ΔV / I. Typical 2.9 V / 2.5 mA is about 1.2 ms per µF; worst case 2.4 V / 4 mA is 0.6 ms per µF; both shrink when gate-drive current (Qg × f for two MOSFETs, PWM at 134 kHz in the -2) is added. Covering the datasheet's 50 ms output rise would need more than about 83 µF in the worst case even with no gate current. A capacitor that has lost half its value halves the time.
- ESR (INFERENCE): the outputs are specified for 1 A peaks, so 1 Ω of ESR without a good ceramic in parallel gives dips near 1 V at each edge; that is why the datasheet calls the ceramic bypass critical.
- No manufacturer formula for the FAN4803 VCC capacitor exists in its datasheet (VERIFIED absence); the family's notes only give ranges (section 1).

### 3.2 Start-up / bleed resistors

- Generic statement (VERIFIED-X): start-up resistors often open without visible sign; a higher-than-marked in-circuit reading means a bad part. repairfaq.org SMPS notes: https://www.repairfaq.org/sam/smpsfaq.htm (first 100,000 characters of the page were covered).
- Confirmed case: see G1 in section 7.

### 3.3 Active start circuits (transistor + zener)

- No application note describing failure modes of a discrete transistor-zener start regulator was found. Field evidence: a shorted 15 V zener in a FAN4800 supply (case C2), a transistor plus zeners in the VCC protection branch of an NCP1203 supply (round 1, report 03 case 12).
- For our model the parts to test are the 15 kΩ resistor, the 13.6 V zener and the 2SC4242 (section 2, REPORTED).

### 3.4 Bootstrap rectifier, series resistor, coupling capacitors

- Mean Well PSP-500 (FAN4803): advice to check start resistors R17/R18 even if they look good, then the self-supply chain D36, R51, C45 and R52; a member concludes the unit starts but never changes over to self-supply. Thread read in full (one page), unresolved. REPORTED. https://www.cqham.ru/forum/archive/index.php/t-34682.html
- In the PPQ thread the two 1 µF and the 4.7 µF electrolytics around the IC supply were named as the first suspects (section 2). REPORTED.

### 3.5 VCC clamp / OVP region

- FAN4803 text and numbers in section 1. The PFC is stopped while VCC is above about 16.2 V and resumes below it; this is not a latch. VERIFIED.
- INFERENCE: a missing or shorted series resistor lets the bootstrap push more than 10 mA into the clamp; a leaky external clamp zener loads VCC during start.

### 3.6 PFC not boosting

- CM6800 family: the PWM is held off until the bus feedback reaches about 2.3 to 2.5 V (VIN-OK), so a PFC that does not boost gives a supply that does not start or starts late. Confirmed in the field in case C1 and described in a bench test (PWM released near 360 V on the bus). REPORTED, vlab.su: https://vlab.su/viewtopic.php?p=766359 (VERIFIED-X).
- FAN4803: no VIN-OK, so the PWM runs from the un-boosted bus; but the run supply comes from the boost choke. INFERENCE: if the PFC is not switching, that winding delivers nothing and VCC depends on the start regulator alone.

### 3.7 Brown-out

- The FAN4803 lists brown-out protection without any threshold (round 1). No new source found.

### 3.8 Other parts that produced the same symptoms in the family

Conductive glue across high-value resistors (C1), a failed controller IC (C6, C7), a secondary regulator resistor (C4), a secondary electrolytic (C3). See section 7.

## 4. Secondary-side signatures

All rows are INFERENCE built on the sources named; "check" lists parts in the order suggested by the reports.

| Secondary-side signature (scope on the outputs) | Mechanism | Part to check | Basis |
|---|---|---|---|
| All rails rise together to a fraction (about 2/3 reported), fall to zero, repeat at a steady rate (about 70 per minute reported), identical with and without load; audible tick in step | Repeated start attempts; either VCC cycling between 12 V and 9.1 V or a protection cutting each attempt | VCC electrolytic and the small electrolytics beside the IC; bootstrap diode and series resistor; then feedback and OVP path | Swedish PPQ-1003D thread, page 2 (S2); SLUA783 section 2.1 |
| Same pattern, and the repetition rate changes when electrolytics are replaced | Period set by a capacitor's charge time (VCC reservoir or PFC soft-start network) | Same as above; note which capacitor was changed | S2 (rate dropped after recap); a replier links the period to the PFC soft start |
| Burst length nearly constant from attempt to attempt and close to C × ΔV / I | VCC reservoir discharging with no take-over | Bootstrap path, PFC stage activity | AND8069 pp. 11-12 |
| No rise at all for seconds or minutes, then a normal start; or dead until something is touched | VCC parked just below the start threshold | Start resistor, start regulator zener and transistor, leakage on VCC (capacitor, IC, clamp) | G1, G2, G4 |
| Fails cold, starts after warming (hair dryer, or after being left powered) | Electrolytic ESR or capacitance falling with temperature | VCC electrolytic; secondary auxiliary electrolytics; standby electrolytics | G3; round 1 report 03 cases 3 and 13; habr article (C12) |
| One short blip on all rails, then nothing until AC is cycled | Latching protection; in this model the OVP optocoupler fires a primary thyristor | 3.3 V and 5 V overshoot, the 3.6 V and 5.4 V zeners, the 3.3 V regulator parts | elforum thread (section 2); C4 for the analogous ATX case |
| One rail far above nominal during the blip while the others are normal | Fault in that rail's own regulator, supervisor or OVP shuts down | Reference resistors, TL431, post-regulator | C4 |
| Rails present but low, noisy, with no power available; ripple at a lower frequency than expected | Converter running in a limited mode | Unresolved in the only report | elforum thread |
| Rails start, but one output never appears or the supply stops under load | Secondary rectifier or electrolytic fault | Output diodes, secondary electrolytics | C5; round 1 report 03 cases 3 and 4 |
| Start succeeds after the load is removed and re-attached | See section 5 | Output capacitance and load current at the start instant, VCC reservoir, bootstrap path | SLUA783; AND8069; forum reports in section 5 |
| Step or plateau in the ramp at the same level each time | PWM running on the un-boosted bus while the PFC starts (no soft start in this IC) | Compare with a start at the other line voltage if available; bulk capacitor | FAN4803 datasheet, CM6803 improvement list |

Useful discriminators on the secondary alone: (a) repetition period and whether it is constant; (b) peak level reached per attempt; (c) time from AC-on to the first rise, against the 800 ms set-up time of the datasheet; (d) the same capture with the internal preloads only, then with a resistive 2 A load on 5 V.

## 5. Why removing and re-attaching the load could let such a supply start

Documented statements:

- Heavy or constant-current load at start is the hardest case for a self-supplied controller; reducing the load or the output capacitance, or enlarging the VDD capacitor, helps. VERIFIED, SLUA783 section 2.1.
- The run time on the reservoir should exceed the output rise time, otherwise a false fault occurs at power-up. VERIFIED-X, AND8069 p. 12.
- A large output capacitor can keep the auxiliary winding from supplying the IC before the reservoir is empty; the supply then never starts and retries. REPORTED, All About Circuits: https://forum.allaboutcircuits.com/threads/how-smps-starts-up-auxiliary-winding.179881/ (VERIFIED-X).
- Non-linear loads that draw a surge at start keep the output from reaching regulation within the allowed time. VERIFIED-X, Power Integrations PIU-106 (Rev. 11/09), cause "load characteristics": https://www.power.com/sites/default/files/PIU-106_FailsToReachRegulation.pdf
- With too little load the auxiliary supply can collapse because the burst energy is low. VERIFIED-X, AND8069 p. 3.
- TI notes that a lower resistor in series with the auxiliary diode raises VDD by collecting more leakage energy when there is some load. VERIFIED, SLUA783 section 2.1.
- A repairer reports that some ATX supplies will not start without a proper load and only twitch the fans. REPORTED, Badcaps thread C4.
- An underloaded supply may tick repeatedly with nothing wrong. VERIFIED-X, repairfaq.org.
- In the PSP-500 thread a member says start-up should take place almost without load and that a lamp load can keep the unit from reaching its operating mode. REPORTED, cqham.ru.
- In the Swedish PPQ-1003D case the behaviour was the same with and without the scanner connected. REPORTED, S2.

INFERENCE for a FAN4803 design:

1. Load too heavy at the start instant (board capacitance plus point-of-load converters drawing constant power while the rail is still low): the output rise outlasts the VCC reservoir and the attempt is abandoned. Unplugging the load lets the next attempt succeed on the internal preloads; re-plugging then loads a supply that is already running on its bootstrap.
2. Load too light: the PWM duty is small and, in this IC, the PFC goes to zero duty at light load; the run supply is a winding on the PFC choke, so it may deliver nothing until real load appears. A load step at re-plug makes the PFC switch.
3. Both directions predict different pictures on the scope: case 1 shows repeated partial rises with the load attached and a clean rise without it; case 2 shows the reverse.
4. A re-plug cannot reset a primary thyristor latch; if a re-plug cures the fault, the latch was not the state the supply was in (same argument as round 1).

## 6. Primary-side measurement, if it must be done

- The primary has no ground reference; a grounded probe clip on a primary node shorts it and can destroy primary parts and the scope. An isolation transformer allows the clip to go on a primary node; a variable autotransformer does not isolate. The bulk capacitor stays charged after unplugging. VERIFIED-X, Digi-Key, "Safely Test Line-Powered Switched Mode Power Supplies" (article partly covered): https://www.digikey.com/en/articles/safely-test-line-powered-switched-mode-power-supplies
- EEVblog, "Probing SMPS with oscilloscope" (3 pages; page 1 read, VERIFIED-X): most posters recommend a high-voltage differential probe; an isolation transformer on the device under test is called useful but not sufficient; floating the scope is rejected; a battery handheld scope with a 100x probe is offered as another route; a multimeter is said to cover most fault-finding. Products named: Micsig DP10013, EEVblog HVP70, a P2301C 100x passive probe. https://eevblog.com/forum/testgear/probing-smps-with-oscilloscope
- EEVblog, "HV differential probe versus isolation transformer" (1 page, VERIFIED-X): an isolation transformer together with an earthed scope is described as dangerous because an RCD may not trip; differential probes are called the proper tool, with limits in common-mode rejection and attenuation range. https://www.eevblog.com/forum/testgear/hv-differential-probe-versus-isolation-transformer/
- repairfaq.org: an isolation transformer is advised for any work on the line side. VERIFIED-X.

Inexpensive alternatives found in the repair threads:

- With mains disconnected and the bulk capacitor discharged, feed 15 V from a bench supply into VCC and GND and look for gate pulses; done on a PSP-500 (bus resistors lifted, pins 1 and 8 then switched) and proposed for an HRP-600. REPORTED, cqham.ru and https://forum.allaboutcircuits.com/threads/meanwell-hrp-600-36-no-dc-output.209303/ (VERIFIED-X). This tests the IC and drive, not the start path.
- Out-of-circuit checks with power off: start resistor value, zener voltage with a current-limited bench supply, capacitance and ESR of every small electrolytic near the IC, VCC-to-GND resistance of the IC (short readings were the finding in two FAN4803/ML4800 reports of round 1).
- A battery multimeter on VCC shows a parked or cycling rail well enough for a first answer (INFERENCE).

## 7. Repair reports

### 7.1 Combo-controller supplies (the family)

| # | Unit, IC | Symptom | Culprit | Status | Source |
|---|---|---|---|---|---|
| C1 | Corsair CX600, CM6800 | Power-good missing intermittently; bus stuck near 340 V instead of about 380 V | R2 and R3 (820 kΩ, bus divider) read 750 kΩ and 732 kΩ in circuit, in tolerance out of circuit; glue residue cleaned | Confirmed, starts every time | Badcaps (2026), thread read in full, VERIFIED: https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/3944678-corsair-cx600-power-supply-issues-no-power-good-intermittently-all-other-voltages-were-good-resolved |
| C2 | 750 W ATX, FAN4800 | Dead; later stopped intermittently after minutes | 15 V zener ZD3 shorted (had passed a diode test before) | Confirmed | jestineyong.com, VERIFIED-X: https://jestineyong.com/750-watt-pc-power-supply-repaired/ |
| C3 | Mean Well SP-320-24, FAN4801 | Runs under 1 s then stops; starts when warm | Secondary electrolytic C29 on the fan supply; output also set too high | Confirmed | round 1, report 03 case 3 |
| C4 | YL ATX-0200, CM6800 | All rails for a fraction of a second, then off; VCC on pin 13 only momentarily | 820 Ω resistor at a TL431 reference had risen to kilohms; 3.3 V rail went to 9.2 V and the supervisor shut down | Confirmed | Badcaps (2025), read in full, VERIFIED: https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/3615924-computer-smps-has-voltages-from-a-moment-and-then-disapear |
| C5 | Zalman ZM600-HP, CM6800 | No start; 310 V on the bulk capacitor | Shorted MBR3045 on the 12 V rail | Confirmed | Badcaps (2012), read in full, VERIFIED: https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/20982-zalman-zm600-hp-don´t-start |
| C6 | ATX supply, CM6800UX | No start; VCC steady 14.6 V; VREF swinging between 7.5 and 3.5 V; no PFC pulses | Controller IC (a first replacement did not work, a second one did) | Confirmed | vlab.su, 26 posts on one page, VERIFIED: https://vlab.su/viewtopic.php?f=46&t=121795 |
| C7 | Mean Well PSP-500, five units, FAN4803 | Dead | Controller IC in all five, per one repairer | Reported fixed | cqham.ru (round 1 and re-read) |
| C8 | Liteon PA-4291, ML4800 | No outputs | Electrolytic C206 measuring 26 µF and a shorted PFC sense resistor | Ran at no load after replacement; later damaged again by a wrong sense value | EEVblog (one post), VERIFIED: https://www.eevblog.com/forum/repair/liteon-pa-4291-smps-repair-gone-wrong-after-a-complete-reverse-engineering/ |
| C9 | AOpen FSP375-60GCU, CM6800G | Dead after a hard failure | Two 1N4002, sense resistor R18, R80, the MOSFET | Confirmed | pigoo.com, page 2 of 2, VERIFIED-X: https://bbs.pigoo.com/thread-13186-2-1.html |
| C10 | Mean Well SP-320-48, ML4800 | Dead | IC VCC pin about 18 Ω to ground | Measured, outcome not seen | round 1, report 03 case 10 |
| C11 | FSP300-601U, FAN4803 | Standby only | IC VCC to ground 168 Ω | Measured, outcome not reported | round 1, report 02 section 8 |
| C12 | FSP Epsilon 1010, CM6800G (article) | Author's general list: starts intermittently or only after about 5 minutes powered | Dried standby electrolytics C43, C44, C45, C49; in this design the controller is fed from the +15 V standby rail through an optocoupler and R82 | Author's rule, not a single documented repair | habr.com, VERIFIED-X: https://habr.com/post/149259 |

Unresolved family cases read: PPQ-1003D Sweden (S2), PPQ-1003D Romania (section 2), PSP-500-48 (cqham.ru), four Mean Well HRP-600-36 with FAN4800A showing 4.8 V on VDD and no PFC start (All About Circuits), Thermaltake TR2 750W with CM6800 (Badcaps, page 1 of 2 read), a second unit in the vlab thread that starts only after 1 to 5 minutes when the bus happens to pass 380 V, a CM6800 supply with PFC pulses but no PWM output (overclockers.ru page: https://forums.overclockers.ru/viewtopic.php?f=26&t=66131&start=2760).

S2 = Svenska ElektronikForumet, "Nätdel Mean Well PPQ-1003D", 26 posts on 2 pages, page 2 read in full this round (VERIFIED): https://elektronikforumet.com/forum/viewtopic.php?t=64015&start=15. Additions to round 1: ICs are FAN4803CP2 and HA17358A, optocouplers PC123; all 3.3 V and 5 V electrolytics replaced without effect; all outputs rise to about two thirds and drop to zero in an endless loop; LED and tick are synchronous at about 70 per minute; the rate became clearly slower after the electrolytic replacement; same with or without load; thread ends without a fix.

### 7.2 Other controllers with the same resistor-plus-reservoir start scheme

| # | Unit, IC | Symptom | Culprit | Status | Source |
|---|---|---|---|---|---|
| G1 | Fan-driver board, CR6224T | Starts only sometimes, mostly when the capacitors are fully discharged; 3-5 V left on the VDD capacitor | Start-up resistor gone open; VDD capacitor (10 then 47 µF) and IC had been replaced first without effect | Confirmed, 1.8 MΩ fitted | mikrocontroller.net, 15 posts, VERIFIED-X: https://www.mikrocontroller.net/topic/413133 |
| G2 | NAS supply | Does not start until the bulk capacitor is touched with a meter probe | 47 µF C107 measured 27 µF with ESR beyond range, replaced; joints reflowed; start resistor 1.2 MΩ for 1 MΩ replaced without effect | Runs; single cause not isolated | mikrocontroller.net, VERIFIED-X: https://www.mikrocontroller.net/topic/481512 |
| G3 | DSL modem (anecdote inside a servo-driver thread) | No start after cooling down; starts after warming with a hair dryer | Electrolytic on the controller supply | Reported cured by replacement | mikrocontroller.net, read in full, VERIFIED: https://www.mikrocontroller.net/topic/485317 |
| G4 | Monitor, UC3842 | No start at 118 V line; pin 7 at about 15.25 V under the 16 V threshold; starts when pin 7 is touched | NTC and one start resistor replaced | Fixed; which part mattered is not settled | All About Circuits, VERIFIED-X: https://forum.allaboutcircuits.com/threads/solved-smps-uc3842-ulvo-issue.203135/latest |
| G5 | Gaming PC supply | Dead; sometimes ran a few seconds after being unplugged for a while | Two bulged start-up capacitors | Fixed, no values given | iFixit story, VERIFIED-X: https://ru.ifixit.com/Story/26451/The_Case_of_the_Shy_Power_Supply:_A_Resurrection_Story |
| G6 | Antec SL300 | Will not start | Auxiliary-rail 47 µF 25 V capacitor measuring 112 pF | Fixed provisionally | Tom's Hardware case study, page 11, VERIFIED-X: https://www.tomshardware.com/reviews/psu-repair,4147-11.html |
| G7 | Astec LPT42, AS3842 | Continuous restart attempts | Open 0.47 Ω source resistor | Confirmed | EEVblog, page 2 of 2, VERIFIED-X: https://www.eevblog.com/forum/repair/smps-keeps-cycling/25/ |
| G8 | Monitor supply, NCP1203 | VCC only 4 V | Transistor and zeners of the VCC protection branch; new VCC capacitor alone was not enough | Confirmed | round 1, report 03 case 12 |

Capacitor replaced without cure, or not proven: sewing-machine supply, UC3842B (3 pages; page 2 searched locally and page 3 read by extraction this round; the VCC capacitor was swapped for a salvaged one and the unit worked, as it also did before; https://www.eevblog.com/forum/repair/why-smps-takes-20-minutes-to-power-up/50/); Peltier-fridge supply ticking every 0.7 s, all electrolytics replaced, fault stayed (https://www.mikrocontroller.net/topic/300894); Astec board with AS2333, a 10 µF-reading capacitor replaced, fault returned (https://www.elektroda.pl/rtvforum/topic398011.html); KA3842 board with open 180 kΩ start resistor and high-ESR auxiliary capacitor both replaced, still no start (https://eevblog.com/forum/repair/smps-troubleshooting-about-to-give-up). All VERIFIED-X.

### 7.3 Count of confirmed-culprit cases per part

Counted over C1-C9 and G1-G8 (17 cases with a stated outcome). A case with two parts counts in both rows.

| Part | Combo-controller family | Other controllers | Cases |
|---|---|---|---|
| Controller VCC / start-up electrolytic | 0 | 3 (G2 shared, G3, G5) | G2, G3, G5 |
| Other small electrolytic (secondary auxiliary rail, unidentified position) | 2 | 1 | C3, C8, G6 |
| Start-up resistor open or high (NTC in series counted here) | 0 | 2 | G1, G4 |
| High-value divider resistors with conductive glue | 1 | 0 | C1 |
| Zener or transistor in the VCC supply or its protection | 1 | 1 | C2, G8 |
| Controller IC | 2 reports (6 units) | 0 | C6, C7 |
| Secondary rectifier diode | 1 | 0 | C5 |
| Secondary regulator / reference resistor | 1 | 0 | C4 |
| Current-sense or source resistor | 2 | 1 | C8, C9, G7 |
| Power MOSFET and collateral parts | 1 | 0 | C9 |
| Bootstrap diode or series resistor | 0 | 0 | suspected only (cqham.ru) |
| Solder joints | 0 | 0 confirmed | reflow was one of two actions in G2 |

Reading of the table: in the combo family the confirmed causes are spread widely and none is the VCC electrolytic; in the wider population the VCC electrolytic and the start resistor are the classic confirmed parts, and four reports show capacitor replacement that did not cure the fault. Controller VCC measured as steady in two unresolved or IC-related family cases (14.6 V in the Romanian PPQ and in C6).

## 8. Not found

- No schematic of the PPQ-1003D; the only circuit description is the forum post of section 2.
- No report in any language of a FAN4803/ML4803 supply whose intermittent start was traced to the VCC electrolytic, bootstrap diode or series resistor.
- No manufacturer note on minimum load for the FAN4803 bootstrap, and no application note on failure modes of transistor-zener start regulators.
- Nothing confirmed from Chinese, Portuguese or Spanish forums for this family; a Chinese video caption (UNVERIFIED) mentions a CM6800TX supply with a failed controller, drive transistors and an open feedback optocoupler: https://m.douyin.com/share/video/7301965169595354402
- Micro Linear application notes for the ML4824 were not reachable; the 1995 Micro Linear handbook predates it and only its contents list was returned.

## 9. Method and limits

- 43 distinct searches (English, Russian, Chinese, German, Polish, Portuguese, Spanish) across two search tools; pages read through two fetch tools. Topics searched: intermittent start of CM6800/ML4800/ML4824/FAN4800/FAN4803 supplies in each language; VCC capacitor sizing and worked examples; bootstrap winding and minimum load; hiccup under capacitive load; active start circuits; primary-side measurement safety.
- Could not fetch: rom.by threads on CM6800 (server errors), forum.ixbt.com page 25 (a snippet mentions a unit starting after 10-15 tries, UNVERIFIED), hardforum.com FSP thread, TI SLUP392 and SLUP398 (login wall), onsemi FAN4800 datasheet (removed), mouser.com by direct download (blocked by the session proxy; read through a scraping tool instead).
- Threads read on part of their pages only: Badcaps Tagan TG480 (page 1 of 5; controllers there are TL3842 and L6561, not the family), Badcaps Thermaltake TR2 750W (page 1 of 2), EEVblog probing thread (page 1 of 3), pigoo.com (page 2 of 2), overclockers.ru (one page of a very long thread).
- Extraction-based readings (VERIFIED-X) can miss posts; treat counts as lower bounds.
