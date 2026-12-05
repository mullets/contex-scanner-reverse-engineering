# 14 - Mag-amp post-regulator, minimum load / cross regulation and the OVP latch: deep dive (round 2)

Versão em português (principal): [14-magamp-minload-ovp-deep-dive.md](14-magamp-minload-ovp-deep-dive.md)

Scope: Mean Well PPQ-1003D (3.3 V 10 A, 5 V 10 A, 12 V 2 A, 24 V 0.3 A; 2005 unit) feeding the scanner's digital board. Candidate causes 2 (minimum load / cross regulation), 3 (ramp anomalies) and 4 (OVP latch) from `README.md`, seen through the part round 1 did not study: the magnetic-amplifier (saturable-reactor) post-regulator on the 3.3 V output.
Research date: 2026-12-05. 47 distinct web searches in English, Portuguese, German, Russian, Polish, Chinese and Japanese (log in section 10).

## Resumo (pt-BR)

1. O 3,3 V desta fonte sai de um **regulador magnético (mag-amp)**: um indutor saturável que atrasa a borda de subida de cada pulso do secundário. Ele **só consegue subtrair** tensão do que o enrolamento entrega; quem define a largura do pulso é a malha principal, que regula o 5 V.
2. Consequência direta: se o **5 V está pouco carregado** (abaixo dos 2 A mínimos), o pulso fica estreito e o 3,3 V perde "folga" e **cai sob carga**. Há um relato lido por inteiro (Corsair CX600) em que o 3,3 V desabava acima de 200 mA com a placa-mãe "pelada" e ficava firme ao carregar o trilho principal; a Supermicro documenta um servidor que não dava boot por faltar carga mínima de 3 A no 5 V.
3. O mag-amp também se comporta mal **com pouca carga na própria saída e na partida**: a ST escreve que ele perde regulação em corrente baixa, que a saída sobe, e que partir com pouca carga dá sobressinal; uma patente da Alcatel descreve esse sobressinal disparando proteções de sobretensão na partida. A margem aqui é pequena: OVP do 3,3 V a partir de 3,6 V (9 % acima do nominal).
4. **3,3 V medindo 2,9 V não é "só trimpot"**: a faixa de ajuste da ficha vai de 3,14 a 3,63 V. Causas possíveis: excesso de "reset" (TL431, transistor PNP, resistores, limite de corrente), falta de folga (5 V sem carga mínima, ou ondulação de 120 Hz por capacitor primário cansado: caso do EEVblog, 2,7 V curado trocando os capacitores primários), diodo/núcleo, queda em contatos, ou o multímetro lendo a média de uma saída que oscila. O osciloscópio separa essas hipóteses (seção 8).
5. Trava de OVP: num exemplar irmão (relato romeno) há um segundo optoacoplador alimentado por zeners de 3,6 V e 5,4 V que dispara um tiristor BT169D no primário. Isso combina com "só volta religando a rede". Continua valendo a objeção da rodada 1: uma fonte travada não mostra 4,95 V na saída.
6. O LM358 (U5): no mesmo relato, um "358" aciona o LED do optoacoplador de realimentação; a literatura mostra o duplo amp-op em fontes com mag-amp como amplificador de erro mais limite de corrente/proteção. O papel exato na nossa placa não está confirmado.
7. Carga fantasma para o teste: 2 A em 5,3 V pede no máximo 2,65 Ω; com 2,5 Ω são 2,12 A e 11,2 W contínuos. Usar resistor de alumínio de 50 W parafusado em chapa (o de 25 W só vale 12,5 W sem dissipador) ou 4 x 10 Ω 5 W em paralelo. Para o 12 V: 56 Ω, 5 W.
8. Ordem sugerida na bancada: (a) fonte sozinha com cargas resistivas, com e sem a carga fantasma do 5 V; (b) forma de onda depois do indutor saturável; (c) 30 partidas a frio com o scanner, com e sem a carga fantasma (A-B-A). Tudo no lado secundário.

## 0. How to read this file

Labels:

- **VERIFIED** - I read it in the fetched document. Two reading modes were used and are marked per source in section 9: *raw* (full text extracted and read by me) and *summary* (the fetch tool returned a model-written extraction of the page; numbers come from that extraction and wording details may be lost).
- **REPORTED** - a forum or blog account; I read the page, but the fact is one person's statement.
- **UNVERIFIED** - not confirmed by a fetched source.
- **INFERENCE** - my reasoning from the facts above; not a source statement.

Sections 2 to 6 are general theory and other people's supplies unless a line says "PPQ". **We have no schematic of the PPQ-1003D.** Everything about its internals comes from the datasheet block diagram (report 01), the photos (reports 05 and 15) and one Romanian forum description of a sibling board (report 11, section D1), which is REPORTED.

At most one short quotation per source is used; everything else is paraphrase.

## 1. What is known about the PPQ-1003D itself

| Fact | Label | Source |
|---|---|---|
| Current range 3.3 V: 0 to 15 A; 5 V: 2 to 15 A; 12 V: 0.2 to 3 A; 24 V: 0 to 1 A | VERIFIED (round 1) | Mean Well PPQ-1003 spec, https://media.onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf ; see `01-ppq-1003d-datasheet-family.md` |
| Adjust range 3.14 to 3.63 V (3.3 V) and 4.75 to 5.5 V (5 V); OVP 3.6 to 4.3 V and 5.75 to 6.75 V, shut-down, recover by re-powering | VERIFIED (round 1) | same |
| Block diagram: "MA & CONTROL" block ahead of the 3.3 V rectifier/filter; a detection circuit on 3.3 V / 5 V drives one optocoupler; an "O.V.P." block drives a second optocoupler | VERIFIED (round 1) | same, page 3; `01-...md` section 4 |
| Photos: U5 = LM358P on the secondary side; SCR1 on the primary side beside the FAN4803, marking consistent with BT169D (partly read) | VERIFIED / PARTIAL (round 2 sibling report) | `15-photo-inventory-and-part-datasheets.md` |
| Sibling board marked PPQ-1003-R4: 3.3 V is taken from the same winding as 5 V and controlled by a TL431 plus a 2SA1020 PNP; a "6358" dual op-amp drives the feedback optocoupler LED; a second optocoupler is fed from the 3.3 V and 5 V rails through 3.6 V and 5.4 V zeners and fires a BT169D thyristor on the primary; fixed load resistors of 27 ohm (3.3 V), 51 ohm (5 V) and 270 ohm (12 V) are fitted | REPORTED | elforum.info thread, https://www.elforum.info/topic/33851-fan4803-ml4803/ , as read in `11-threads-read-in-full.md` section D1 (I did not re-read it) |
| Owner's 2024 reading: 3.3 V rail at 2.9 V, 5 V rail at 5.5 V before trimming; measuring point not stated | REPORTED | `11-threads-read-in-full.md` section A2 |
| Scanner service manual targets: 3.3 V +/-0.1 and 5.3 V +0/-0.1 | VERIFIED (round 1) | `04-contex-scanner-psu-reports.md` |

Arithmetic on the REPORTED fixed load resistors (mine):

- 5 V rail at 5.3 V: 5.3 / 51 = 0.104 A, 5.3 x 0.104 = 0.55 W.
- 3.3 V rail: 3.3 / 27 = 0.122 A, 0.40 W.
- 12 V rail: 12 / 270 = 0.044 A, 0.53 W.

INFERENCE: if those values apply to our board, the built-in load on 5 V is about one twentieth of the 2 A minimum and the built-in load on 12 V about one fifth of the 0.2 A minimum. The datasheet minimums are therefore real external requirements, not something the supply already satisfies internally. A TL431 with a PNP transistor next to a rail taken from the 5 V winding is the textbook mag-amp reset circuit (section 2.2), which agrees with the block diagram.

## 2. Mag-amp post-regulators (general theory)

### 2.1 Operating principle

| Claim | Label | Source |
|---|---|---|
| The device is a coil on a square-loop core used as a switch: unsaturated it blocks the secondary pulse, saturated it passes it. It delays the leading edge of each pulse; an LC filter averages the remainder. | VERIFIED (raw) | B. Mammano, "Magnetic Amplifier Control for Simple, Low-Cost, Secondary Regulation", Unitrode SEM-500 Topic 7 (TI SLUP129), section "Magnetic Amplifiers", pp. 7-2 to 7-3 - https://www.ti.com/lit/pdf/slup129 |
| Being a buck-type stage, it can only take away from the incoming waveform: the output can never exceed what it would be with the reactor bypassed. | VERIFIED (raw) | same |
| The delay equals the volt-seconds put into the core during the previous off-interval ("reset"). Worked example: 4 V for 10 microseconds of reset gives a 4 microsecond delay of a 10 V pulse. | VERIFIED (raw) | same, "Mag Amp Operation" |
| Reset is set by core and turns, not by load current, so a few milliamps control many amps. | VERIFIED (raw) | same |
| Magnetics Inc. gives the same picture with a forward-converter example: the primary PWM senses the 5 V output; without the saturable core the second output would only be semi-regulated. | VERIFIED (raw) | Magnetics Technical Bulletin SR-4, "Mag Amp Cores and Materials", section "Output Regulators for Switch-Mode Power Converters" - https://electronix.org.ru/datasheet/Magnetics/sr-4%20-%20MAGNETICS%20-%20mag%20amp%20cores%20and%20materials.pdf |
| The designer must leave headroom: SR-4 suggests a secondary voltage at least 20 % above what would be needed without the reactor, plus about 1 microsecond for the current rise after saturation. | VERIFIED (raw) | same, design step 1 |
| A dedicated controller exists (UC1838/UC3838): 2.5 V reference, two op-amps, and a PNP-type current source able to deliver up to 100 mA of reset current with up to -120 V compliance; meant for outputs of 2 to 20 A. | VERIFIED (raw) | TI UC2838A/UC3838A datasheet SLUS221A, pp. 1-3 - https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/2182/UC2838(A)_3838(A)_Rev_Mar_2017.pdf |
| Hitachi Metals describes the standard PC arrangement: +5 V regulated by the primary PWM, +3.3 V regulated on the secondary by a saturable reactor, a diode and an error amplifier. | VERIFIED (summary) | US 6,504,737 B2 (Hitachi Metals), Background - https://patents.google.com/patent/US6504737B2/en |
| Cobalt-based amorphous cores (Metglas 2714A): Curie temperature 225 C, continuous service below 120 C; coated mag-amp cores are listed with 90 C maximum continuous operating temperature; squareness falls slightly with temperature (0.93 at 25 C to 0.87 at 125 C in the typical curve). | VERIFIED (raw) | Metglas Technical Bulletin, MAGAMP square-loop cores - https://www.mouser.com/datasheet/2/957/magamp_opt-1509990.pdf |

### 2.2 The reset circuit

| Claim | Label | Source |
|---|---|---|
| Typical 3.3 V PC circuit: a TL431 is reference and error amplifier; a PNP transistor driven by it acts as a controlled current source that resets the core; an over-current comparator with open-collector output can saturate that PNP, which delays the pulses as far as possible and so limits the output. | VERIFIED (raw) | C. Adragna, ST AN1007, "L6561-based switcher replaces mag amps in silver boxes", p. 2 and Fig. 3 - https://www.st.com/resource/en/application_note/an1007-l6561--based-switcher-replaces-mag-amps-in-silver-boxes-stmicroelectronics.pdf |
| In the UC1838 the driver is turned on by pulling its input low, and more reset means the regulator output goes down. Two inputs are diode-ORed so that either amplifier can turn the output off. | VERIFIED (raw) | Mammano SEM-500, "The UC1838 Mag Amp Controller", p. 7-4 |
| The two op-amps are there so that one closes the voltage loop and the other does a protection job such as current limiting or over-voltage shutdown. | VERIFIED (raw) | same |
| Reset can come from a current source or a voltage source; current-source reset adds less phase lag. The modulator's phase lag grows with frequency because the output appears only after the reset has been applied. | VERIFIED (raw) | same, "Additional Phase Shift of the Modulator", p. 7-6; SR-4, text under Fig. 3 |
| Magnetics' alternative circuit draws the reset from the regulator's own output, and names this a "preload" that stops the reactor's magnetizing current from lifting the output at zero load. | VERIFIED (raw) | SR-4, "An alternative control circuit ... Figure 3" |
| Magnetics also shows a two-op-amp version (U1A voltage error amplifier, U1B current amplifier, 2.5 V reference, reset transistor Q1) with built-in current limiting. | VERIFIED (raw) | SR-4, "Current Mode Control", Fig. 5 |
| "Type B" circuits take the reset voltage from another output (often the main 5 V). They are used when the mag-amp must also give short-circuit protection, and they bring cross-talk from that other output. | VERIFIED (raw) | C. Jamerson and A. Hosseini, "Techniques for Reduction of Control-Loop Interactions in Magamp Supplies" (Magnetics reprint SR-6), "Source #2" - https://bitsavers.mirrorservice.org/components/magneticsInc/SR-6v5G_Techniques_for_Reduction_of_Control-Loop_Interactions_In_Magamp_Supplies.pdf |
| Reverse-recovery current of the reset diode can reach the error amplifier through the forward-biased collector-base junction of the reset transistor and confuse the control; cures are an extra diode from the reset diode's anode to return, or a small capacitor at the error-amplifier output. | VERIFIED (raw) | same, section "Oscillations", Fig. 5 |
| In the conventional single-transistor circuit the series diode's reverse recovery (25 ns to 200 ns and more, worse when hot) applies an unwanted reset to the core, which limits the maximum duty cycle so that the output drops and loses regulation. | VERIFIED (summary) | US 6,147,476 (Deltron), Background - https://patents.google.com/patent/US6147476 |
| The secondary output can fall below its set value as load current rises even with zero reset current, because of the core's residual flux swing and the series diode's recovery current. | VERIFIED (summary) | US 6,504,737 B2, Background |

### 2.3 Light load, minimum load, preload

| Claim | Label | Source |
|---|---|---|
| ST lists it among the drawbacks: "the system loses regulation at light output current", and the output drifts high. A minimum consumption that may be in the hundreds of mA has to be ensured, by a larger core or by a dummy load. | VERIFIED (raw) | ST AN1007, p. 3 |
| The magnetizing current of the reactor is what raises the output at zero load; a preload prevents it. | VERIFIED (raw) | SR-4, Fig. 3 text |
| A mag-amp can keep regulating with its output choke in discontinuous conduction only if the reactor was designed to shorten the pulse far enough; transient response gets poorer. | VERIFIED (raw) | Mammano SEM-500, "Continuous vs. Discontinuous Conduction of the Output Inductor", p. 7-9 |
| A reactor sized for "regulation only" withstands far fewer volt-seconds than one sized for full shut-down (60 against 200 volt-microseconds in the SR-4 example), so it cannot hold the output off completely. | VERIFIED (raw) | SR-4, design step 1 |
| The opposite limit also exists: when the *master* output is lightly loaded and the mag-amp output heavily loaded, the pulse set by the master loop can be too short for the mag-amp output to be maintained. The patent names a dummy load or an imposed minimum load on the master output as the usual answers and rejects both on efficiency grounds. | VERIFIED (summary) | US 6,501,666 B1 (System General), Background - https://patents.google.com/patent/US6501666B1/en |
| Toshiba's amorphous-core catalogue contrasts a cross-regulated design, which needs a minimum load on the main circuit, with a "full mag-amp" design in which every output has its own reactor and regulates from no load. | VERIFIED (summary; catalogue only partly extracted) | Toshiba Materials amorphous magnetic parts catalogue, p. 6 - https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6165/e_amo02_2014.pdf |
| In old ATX units a low-value resistor sits permanently across the 3.3 V output (4.7 ohm in the schematic discussed); forum members with repair experience say it is there so the mag-amp works and the rail stays stable at light load. | REPORTED | EEVblog, "ATX PSU 3.3V rail too low - dead dual diode?", posts 2, 11, 22, 23 - https://www.eevblog.com/forum/repair/atx-psu-3-3v-rail-too-low-dead-dual-diode/?wap2 |

INFERENCE for the PPQ: the datasheet allows 0 A on the 3.3 V output, and a 27 ohm resistor (0.12 A) is REPORTED across it. That is the preload the literature describes. It is at the low end of the "hundreds of mA" ST mentions, so behaviour of the 3.3 V rail when the scanner draws almost nothing from it (board in reset) is worth capturing, not assuming.

### 2.4 Start-up

| Claim | Label | Source |
|---|---|---|
| A mag-amp regulator that starts into a light load overshoots, which ST calls risky for the load. | VERIFIED (raw) | ST AN1007, p. 3 |
| Mechanism: the error amplifier cannot command reset until its own supply rails exist and its output has slewed; meanwhile the reactor saturates within the first one or two cycles and, with no reset, passes the full pulse. The patent names spurious over-voltage shutdowns at start-up as one consequence. | VERIFIED (summary) | US 5,521,808 (Alcatel), Background and Summary - https://patents.google.com/patent/US5521808A/en |
| Race conditions at start-up or after a fault are common when reset is taken from another output; an error amplifier that is not satisfied slews to a rail, and getting back from the rail takes time. A clamp on the error-amplifier output reduces the overshoot. | VERIFIED (raw) | Jamerson and Hosseini, "Large scale transients" |
| Overshoot after a large load step is common even with good phase margin, for the same rail-slewing reason; adding a transformer turn (more headroom) often helps more than changing compensation. | VERIFIED (raw) | same |

### 2.5 Interaction with the main loop that regulates 5 V

| Claim | Label | Source |
|---|---|---|
| The mag-amp is "inseparably" tied to the main output for its power; anything the main PWM does to the pulse reaches it. | VERIFIED (raw) | Jamerson and Hosseini, "Large scale transients" and Source #5 |
| With peak-current-mode control that senses primary current, mag-amp load changes alter the primary current waveform and so disturb the main loop; the main loop's gain dips near the mag-amp's crossover frequency. Keep the two crossover frequencies at least an octave apart. | VERIFIED (raw) | same, Source #1 and Summary |
| An oscillation in one loop is almost certain to produce a sympathetic one in the other in a current-mode supply; leading-edge jitter on the mag-amp step in the primary current is the sign that the mag-amp loop is the culprit. | VERIFIED (raw) | same, "Oscillations" |
| In PFC supplies the boost stage can talk to the downstream converter: glitches of about half a millisecond at a 240 Hz rate on the low-voltage outputs, with slight overshoot afterwards. | VERIFIED (raw) | same, Source #4 |
| Current limiting by squeezing the main PWM pulse while a mag-amp is present produces wild oscillation: the main output falls before the mag-amp output does. | VERIFIED (raw) | same, "Interaction in current limiting" |
| Mammano's earlier, more optimistic statement: if both loops are stable individually they will not upset each other. Jamerson's paper was written to correct exactly this view. | VERIFIED (raw) | Mammano SEM-500, p. 7-9; Jamerson, Introduction |
| The FAN4803 PWM section is peak-current-mode (round 1). | VERIFIED (round 1) | `06-optocoupler-tl431-feedback.md` section 1 |

INFERENCE for the PPQ: the controller is a PFC plus current-mode PWM combo and the 3.3 V rail is a mag-amp, which is the combination Jamerson treats as the difficult one. That does not show a fault; it says the design has less margin against aged output capacitors (they set both loops' dynamics) than a single-loop supply.

### 2.6 Failure modes of the reset path (theory, with the sources they follow from)

| Fault | Expected effect on the mag-amp output | Basis |
|---|---|---|
| Reset path open (reset diode open, PNP open, TL431 never conducting, broken track) | No reset, reactor passes the whole pulse, output rises to the unregulated value set by the winding and the main duty cycle. On a 3.3 V output taken from the 5 V winding that is well above 3.3 V and should trip a 3.6 to 4.3 V OVP. | INFERENCE from Mammano (can only subtract; more reset lowers the output) and US 5,521,808 (no reset means the pulse passes) |
| Reset path stuck on (PNP shorted or leaky collector-emitter, TL431 shorted or leaky, protection comparator output stuck low) | Maximum reset, pulses delayed as far as the core allows, output low or collapsing under load | INFERENCE from ST AN1007 (the over-current comparator limits the output by saturating the PNP) |
| Reference or divider drift, trimmer wiper resistance | Output regulates, but at the wrong voltage; stable with load | INFERENCE |
| Reactor winding insulation breakdown | Output pulled up toward the 5 V winding voltage; in the one report found the output capacitor bulged and OVP tripped | REPORTED: All About Circuits, "Magnetic amplifier I found in a SMPS released in 2013", post 10 (page 1 of 2 read) - https://forum.allaboutcircuits.com/threads/magnetic-amplifier-i-found-in-a-smps-released-in-2013-modern.211146/ |
| Loss of headroom (main pulse too narrow, or bulk-voltage ripple) | Reset current falls to zero and the output still sags, usually load-dependent and possibly with mains-frequency ripple | VERIFIED mechanism (US 6,501,666; SR-4 headroom rule); REPORTED cases in section 6 |
| Slow or ringing series diode, core with large residual flux swing | Output drops with load even at zero reset; worse when hot | VERIFIED (summary): US 6,504,737; US 6,147,476 |

### 2.7 What a 3.3 V output that reads 2.9 V suggests (INFERENCE, to be tested)

Starting facts: the adjust range in the datasheet stops at 3.14 V, so a healthy unit should not be able to sit at 2.9 V by trimmer position alone; 2.9 V is 12 % low against a +/-3 % tolerance; the measuring point of the 2024 reading is unknown.

| Hypothesis | What would be seen on the bench (secondary side) |
|---|---|
| A. Reading taken at the board under load, with voltage lost in JST VH + harness + Mini-Fit | 3.3 V correct at CN3 of the supply, low at J18. Millivolt drop across each contact pair. |
| B. The meter averaged an oscillating rail | Scope shows a large low-frequency swing. Precedent: 2.7 V on the meter was really 1.8 to 4 V at 100 Hz (EEVblog thread, post 4). |
| C. Too much reset (PNP, TL431, their resistors, a protection stage pulling the reset on) | Node after the reactor shows a long blocking delay while the output is low; TL431 reference pin below about 2.5 V and yet reset current flowing means the control is faulty, not the set-point. |
| D. No headroom because the 5 V rail is under its minimum load, so the main pulse is narrow | Blocking delay near zero and the output still low; 3.3 V recovers when 2 A is drawn from 5 V. Precedent: Corsair CX600 thread (section 6). |
| E. No headroom because of bulk-capacitor ripple or a weak primary stage | Mains-frequency (120 Hz in Brazil) ripple on 3.3 V that grows with load; 5 V also noisy. Precedent: EEVblog thread, fixed by the primary capacitors. Our unit has an 85 C Rubycon bulk capacitor (report 15) and was REPORTED serviced and recapped by a professional by January 2026 (report 11); which capacitors were replaced is not recorded. |
| F. Series rectifier or reactor (recovery, residual flux, changed diode type) | Output falls with load and with temperature although reset is zero. Precedent: after a rectifier of another type was fitted, a 3.3 V rail went from about 3.35 V to 3 V (Badcaps AXP thread, post 1). |
| G. Set-point really wrong (reference, divider, SVR2 wiper) | Output steady, clean and load-independent at the wrong value; TL431 reference pin at 2.5 V. |
| H. Main loop senses a mix of 3.3 V and 5 V (the block diagram draws the detection circuit on both) | A low 3.3 V would make the main loop raise 5 V. The 2024 pair (2.9 V low, 5.5 V high) fits this, but also fits a simple mis-set SVR1. Test: load only the 3.3 V output and watch the 5 V reading. |

## 3. Cross regulation and minimum load on the main output

### 3.1 What the other rails do when the main rail is under its minimum

| Claim | Label | Source |
|---|---|---|
| Only the main channel is sensed; the others follow the pulse width the main channel's load dictates. Light main load gives a very narrow pulse and the auxiliaries drop, the more so when they are loaded (example: a 12 V output at 8 V). Heavy main load with unloaded auxiliaries pushes them up (12 V above 14 V). | VERIFIED (summary; also read in round 1) | TDK-Lambda Americas blog, "Minimum loads and cross-regulation on multiple output power supplies", 9 Apr 2012 - https://www.us.lambda.tdk.com/resources/blogs/20120409.html |
| Running below minimum load does not normally damage the supply, but the excursions can stress the connected equipment. The remedies TDK names are design ones (two converters, or a post-regulator on every output); the article does not tell users to add a resistor. | VERIFIED (summary) | same |
| Mean Well FAQ: every output of a multi-output unit may need a minimum load, read from the "current range" row; without it the output may be unstable or out of tolerance. The page does not mention dummy loads. | VERIFIED (summary; also round 1) | https://www.meanwell.com/qa.aspx?c=9 , Q3 |
| Goldwasser: a typical SMPS wants 5 to 20 % of full load on at least the main output; an under-loaded supply may cycle on over-voltage with nothing faulty. For a PC supply he suggests a 2 or 3 ohm 15 W resistor on +5 V as test load. | VERIFIED (summary; page truncated after about half) | S. Goldwasser, "Notes on the Troubleshooting and Repair of Small Switchmode Power Supplies", sections "General SMPS troubleshooting approach", "Initial post-repair testing", "Periodic power cycling problems" - https://repairfaq.org/sam/smpsfaq.htm |
| In a supply with a mag-amp, low main load starves the mag-amp output specifically (section 2.3, US 6,501,666). | VERIFIED (summary) | https://patents.google.com/patent/US6501666B1/en |
| For a forward-type design with an output inductor, some minimum current must flow in the inductor for regulation to work; LLC designs with skip mode tolerate near-zero load. | REPORTED | Badcaps CX600 thread, post 7 (URL in section 6) |

### 3.2 Documented cases where a digital load fails to start because the supply is under its minimum load

| Case | Label | Source |
|---|---|---|
| Supermicro: a 400 W redundant supply (PWS-029) with a P4DCE+II board, CPU and memory only, does not start; another supply works. Cause given by the manufacturer: the supply needs a "minimum load of 3 Amps for 5V"; adding a hard disk and PCI cards cures it. Dated 04/04/03. | VERIFIED (summary) | Supermicro FAQ 560 - https://www.supermicro.com/es/support/faqs/faq.php?faq=560 |
| Corsair CX600 (two-switch forward, regulation point on 12 V, 3.3 V by mag-amp from the 5 V winding): a motherboard with no CPU, RAM or GPU switches on and is shut down after about 1 s because 3.3 V falls and power-good trips. With the main rail unloaded the duty cycle is low and erratic and 3.3 V collapses above 200 mA; a 22 ohm resistor on 12 V makes the switching clean and 3.3 V holds several amps. With CPU, GPU and RAM fitted the same board runs. An LLC supply with buck post-regulators starts the bare board without trouble. | REPORTED (raw, 8 posts, whole thread) | Badcaps, "Weird behavior on 3.3V rail of a CORSAIR CX600", Feb 2025 - https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/3570600-weird-behavior-on-3-3v-rail-of-a-corsair-cx600 |
| Same thread, experienced member: a bare motherboard disables most of its rails and draws very little, which is why it is a poor test load; older 5 V-heavy ATX units typically wanted 0.5 to 1 A on 5 V and 0.1 to 0.5 A on 12 V. | REPORTED | same, posts 3 and 5 |
| Mean Well QP-320D: with channel 3 almost unloaded and 0.5 A on channel 2, channel 2 sat at 9 V and could not be trimmed up; DigiKey's engineer calls it normal cross-regulation behaviour and recommends a dummy load on channel 1. | REPORTED (summary) | DigiKey TechForum, "DC Supply Complexity: Regulation Limitations", 22 Dec 2025 - https://forum.digikey.com/t/dc-supply-complexity-regulation-limitations/63568 |
| Mean Well RD-50A class supply: 5 V output at 8 to 9 V and 12 V at 18 to 19 V because the circuit drew less than the 0.3 A minimum per output. | REPORTED (summary) | DigiKey TechForum, "AC-DC converter incorrect output voltage", Dec 2021 - https://forum.digikey.com/t/ac-dc-converter-incorrect-output-voltage/18339 |
| A Fujitsu supply with a dried capacitor let 5 V rise to about 6 V unloaded and tripped OVP; a 100 ohm load cured the symptom. | REPORTED | EEVblog thread, post 18 |
| Mean Well RSP-750-24 units that give no output at remote-on after days off and work after AC is removed for 30 s; a forum member suspects OVP tripping at turn-on and suggests a small static load. Not resolved. | REPORTED (summary; hypothesis only) | All About Circuits, Jul 2022 - https://forum.allaboutcircuits.com/threads/mean-well-rsp-psus-not-working-on-startup-work-fine-on-restart.187889/ |

I found no document that describes this exact chain for an embedded 386-class board ("under minimum load only while the board is in reset"). The Supermicro and CX600 cases are the closest: a digital load in a low-consumption state, a supply with a minimum on its main rail, failure to start, cured by more load. INFERENCE: the mechanism is established; whether it applies here depends on one unknown number, the scanner's 5 V current during reset.

### 3.3 Dummy (preload) resistor practice

Manufacturer and distributor sources:

| Claim | Label | Source |
|---|---|---|
| A dummy load is a power resistor chosen to draw the specified minimum current; it costs efficiency and its dissipation must be included in the design. | VERIFIED (summary) | P. Ebbert (Riedon), "High performance resistors for custom power supplies" - https://riedon.com/media/pdf-tech/Resistor_-_Power_Supplies.pdf |
| Worked example by a DigiKey engineer for a 0.3 A minimum on 5 V: any value under 16.7 ohm; 15 ohm 3 W gives about 0.33 A and 1.67 W. For 12 V: 40 ohm or less, 4 W or more. | REPORTED (summary) | DigiKey TechForum thread of Dec 2021 above, post 5 |
| Mag-amp designers treat the preload as a cost: ST lists the dummy load as hurting efficiency; the System General patent says the same. | VERIFIED | ST AN1007 p. 3; US 6,501,666 |
| Aluminium-housed resistors carry their nameplate power only on the specified heatsink: TE HS series, HSA25 is 25 W on heatsink and 12.5 W without; HSA50 is 50 W and 20 W. | VERIFIED (summary) | TE Connectivity HS series datasheet 1773035 rev. F - https://www.mouser.lt/datasheet/3/80/46/ENG_DS_1773035_F.pdf |

Arithmetic for this supply (mine; shown in full):

| Rail | Requirement | Resistor | Current | Power |
|---|---|---|---|---|
| 5 V set to 5.3 V | at least 2 A, so R at most 5.3 / 2 = 2.65 ohm | 2.5 ohm | 5.3 / 2.5 = 2.12 A | 5.3 x 2.12 = 11.2 W |
| same | | 2.2 ohm | 5.3 / 2.2 = 2.41 A | 5.3 x 2.41 = 12.8 W |
| 5 V at 5.0 V | R at most 5.0 / 2 = 2.5 ohm | 2.5 ohm | 2.00 A | 10.0 W |
| same | | 2.2 ohm | 2.27 A | 11.4 W |
| 12 V | at least 0.2 A, so R at most 12 / 0.2 = 60 ohm | 56 ohm | 12 / 56 = 0.214 A | 12 x 0.214 = 2.57 W |

Practical realisations: four 10 ohm 5 W resistors in parallel (2.5 ohm; each carries 5.3 squared / 10 = 2.8 W); or two 4.7 ohm 10 W in parallel (2.35 ohm; each 5.3 squared / 4.7 = 6.0 W); or one 2.2 to 2.5 ohm 50 W aluminium-housed part bolted to a metal plate (20 W class without a heatsink per the TE table, so about 60 % loaded at 12.8 W). A 25 W aluminium-housed part without a heatsink is rated 12.5 W and would run at its limit. For 12 V: 56 ohm, 5 W.

Pros: cheap; direct test of candidate cause 2; removes the dependence on what the board draws in reset; gives the mag-amp its headroom. Cons: 11 to 13 W of continuous heat inside or near the scanner, about a tenth of the supply's 114 W rating; it uses up part of the 70 % natural-convection derating noted in report 01; it masks, and does not repair, an aged supply; the resistor surface gets hot enough to burn.

### 3.4 Mean Well's own statements about adding a dummy load

- FAQ Q3 (https://www.meanwell.com/qa.aspx?c=9): states the requirement and the consequence, says nothing about a resistor. VERIFIED (summary).
- A notice titled "Product Upgrade Notice: No More Minimum Load Limit & 62368-1 standard replacement For G3 Family" exists at https://www.meanwell.com/newsInfo.aspx?c=2&i=758 . The page now returns "content not found"; only the title was seen in search results. UNVERIFIED.
- A Mean Well distributor describes that change: for RD/RID/RT/RQ-50 to -125 and RD-35 made before the revision (first revised lot code Y1909B, 2019), every output must be loaded inside its listed current range or the unit will not work correctly; on some revised models channel 1 should still carry at least 10 %. VERIFIED (summary): https://power-supplies-australia.com.au/blog/important-information-about-using-multi-rail-power-supplies
- The current PPT-125 (same open-frame family style, no mag-amp visible in the extracted block-diagram labels) still lists minimum currents: 1 A on channel 1, 0.25 to 0.8 A on channel 2, 0.05 A on channel 3; datasheet dated 2024-10-30. VERIFIED (summary; table partly garbled): https://www.power-supplies-australia.com.au/sites/default/files/specifications/MEAN%20WELL%20PPT-125%20DATA%20SHEET.pdf
- I found no Mean Well document that recommends a specific dummy resistor for the PPQ series. Not found.

## 4. The OVP latch

### 4.1 Types and how they reset (general)

| Claim | Label | Source |
|---|---|---|
| Resettable OVP in AC-DC supplies uses a second optocoupler across the isolation barrier, separate from the regulation one, to tell the primary control to stop. Latching types are common and are reset by removing AC briefly; TDK advises waiting a few minutes because the bulk capacitors must discharge. | VERIFIED (summary) | TDK-Lambda Americas blog, "How does a power supply output overvoltage protection work?", 25 Oct 2023 - https://www.us.lambda.tdk.com/resources/blogs/20231025.html |
| Most common cause of an OVP trip: the output was adjusted too high. Others: sense or cable-drop compensation, and spikes fed back from inductive loads. | VERIFIED (summary) | same |
| Primary-side latch built as a discrete SCR (PNP + NPN): output zeners drive an optocoupler on over-voltage, the optocoupler fires the latch, the latch discharges the controller's bias capacitor and the controller stops at its under-voltage lock-out. Whether the unit then retries or stays off depends on the resistors that feed the latch: with enough current to hold it, power must be cycled. | VERIFIED (summary) | R. Kollman (TI), "Power Tip 38: Simple latch circuit protects power supplies", 2011 - https://www.eenewseurope.com/en/power-tip-38-simple-latch-circuit-protects-power-supplies/ |
| Secondary SCR crowbar: an SCR across the output pulls it to near zero; once fired it stays latched until the supply is cycled. Fast sensing trips on harmless transients, slow sensing lets damaging ones through; practical designs add a delay (an RC on the gate drive in Billings' example). | VERIFIED (summary) | K. Billings, "Crowbar Methods Protect Overvoltage Transients", Electronic Design, 1 Jun 2002 - https://www.electronicdesign.com/content/article/21186267/crowbar-methods-protect-overvoltage-transients |
| A momentary over-voltage spike at turn-on can trip a crowbar; Goldwasser links it to a faulty slew-rate-limiting (soft-start) circuit. A faulty sense circuit or SCR can also produce low output with a whine, or cycling. | VERIFIED (summary) | Goldwasser SMPS notes, "Components > SCRs", "Most Common Problems" |
| Start-up overshoot when the feedback is slow to take control, and soft-start capacitors at the reference as the usual cure, were covered in round 1. | VERIFIED (round 1) | `06-optocoupler-tl431-feedback.md`, `07-startup-minload-protections.md` |
| Mag-amp outputs overshoot at start with light load, and that overshoot is named as a cause of spurious over-voltage shutdown. | VERIFIED | ST AN1007 p. 3 (raw); US 5,521,808 (summary) |

### 4.2 PPQ specifics

- Arrangement REPORTED on the sibling board: zeners of 3.6 V (3.3 V rail) and 5.4 V (5 V rail) feed the second optocoupler; its transistor fires a BT169D on the primary (section 1). This is the optocoupler-to-primary-latch type, not a secondary crowbar. The SCR1 position and partial marking on our board agree (report 15).
- BT169D: sensitive gate, 200 microamp maximum trigger current, 5 mA maximum holding current. VERIFIED in report 15 (DigiKey listing).
- INFERENCE: the "active start circuit" keeps supplying current from the rectified mains while AC is present, which is what holds such a latch and explains the datasheet's "re-power on". Removing or re-plugging the DC load cannot release it (round 1 conclusion stands). If the start circuit can barely supply the holding current, the latch could drop out by itself and the unit would retry; that would look like slow hiccup, not like a dead supply.
- INFERENCE on thresholds: a simple sum of zener voltage and optocoupler LED drop (about 1 V at small current; LED figure UNVERIFIED) gives roughly 6.4 V for the 5 V rail, inside the 5.75 to 6.75 V window, but about 4.6 V for the 3.3 V rail, above the 3.6 to 4.3 V window. So either low-voltage zener knee softness or extra parts set the real 3.3 V threshold; the REPORTED description is incomplete. Do not rely on a computed trip point.

### 4.3 Is an OVP event plausible here?

Margins from datasheet numbers (my arithmetic):

| Rail | Set point | Lowest possible OVP threshold | Margin |
|---|---|---|---|
| 5 V at the manual's 5.3 V | 5.3 V | 5.75 V | 0.45 V = 8.5 % |
| 5 V as found in 2024 | 5.5 V | 5.75 V | 0.25 V = 4.5 % |
| 3.3 V nominal | 3.3 V | 3.6 V | 0.30 V = 9.1 % |
| 3.3 V at top of adjust range | 3.63 V | 3.6 V | none: the ranges overlap by 0.03 V |

INFERENCE:

1. A 3.3 V rail sitting at 2.9 V is far from its OVP threshold, so "3.3 V sitting wrong" does not by itself cause a trip. The risk is in the correction: if 2.9 V was caused by missing headroom (hypothesis D or E) and someone turned SVR2 up to compensate, the mag-amp would be commanded to zero reset; when headroom returns (board leaves reset, 5 V load rises) the 3.3 V output can jump toward the top of its range, where adjust range and OVP window meet.
2. With 5 V at 5.5 V the unit had only 0.25 V of guaranteed margin against start-up overshoot. At 5.3 V it is 0.45 V. An individual unit's threshold may be anywhere up to 6.75 V, so this is a worst-case statement.
3. Start-up overshoot of the mag-amp rail at light load is a documented behaviour (section 2.4) and the 3.3 V window starts 9 % above nominal. This is a new, specific path to candidate cause 4.
4. Against candidate 4, unchanged from round 1: a failed start with 4.95 V present means the supply was running, so that failure was not a latched OVP. Candidate 4 stays possible only for failures in which all outputs are found at zero.

### 4.4 How to recognise a trip on the scope

- Outputs rise, one rail crosses its threshold (peak above 5.75 V or above 3.6 V), then all rails decay together at the rate set by the output capacitors and loads and stay at zero with AC still applied. No retry. INFERENCE from 4.1.
- Hiccup from the controller's supply (candidate 1) looks different: repeated partial ramps (the Swedish unit: about two thirds of nominal, about 70 cycles per minute, REPORTED in report 11).
- Secondary-side confirmation without touching the primary: measure across the LED pins of the OVP optocoupler (secondary side of the part) with a second scope channel in single-shot. More than about 1 V there during the start means the OVP path conducted. INFERENCE.
- Recovery test: after a no-output event, removing AC until the bulk capacitor has discharged (minutes, per TDK) restores operation, while leaving AC on and re-plugging the DC side does not.

## 5. The LM358 on the secondary side

| Claim | Label | Source |
|---|---|---|
| Mag-amp controllers pair a reference with two op-amps: one for the voltage loop, the other for current limiting or over-voltage shutdown. | VERIFIED (raw) | Mammano SEM-500 p. 7-4; UC3838A datasheet |
| Magnetics' current-mode mag-amp circuit uses a dual op-amp: voltage error amplifier plus current amplifier driving the reset transistor. | VERIFIED (raw) | SR-4, Fig. 5 |
| In PC 3.3 V mag-amps the voltage loop is usually a TL431 and the second function is an open-collector over-current comparator acting on the reset PNP. | VERIFIED (raw) | ST AN1007, Fig. 3 |
| In a Mean Well S-350 (single output, TL494) an LM358 sits in the current-sensing and protection section. | VERIFIED (summary; page text only, schematic images not read) | https://320volt.com/en/meanwell-s-350-24-guc-kaynagi-semasi/ |
| On the PPQ-1003-R4 sibling a "6358" dual op-amp drives the LED of the feedback optocoupler; the 3.3 V control is a TL431 with a 2SA1020. | REPORTED | elforum.info thread via report 11 |
| LM358 limits: input common-mode range from the negative rail up to V+ minus 1.5 V at 25 C (minus 2 V over temperature); output high swing stops about 1.5 V below V+ on a 5 V supply; input offset up to 7 mV (9 mV over temperature); with the output near the negative rail the sink capability is only tens of microamps (12 typical, 30 maximum at 200 mV). | VERIFIED (summary) | TI LM158/LM258/LM358 datasheet SLOS068, electrical characteristics - https://www.ti.com/lit/gpn/lm358 |
| If both inputs are outside the valid common-mode range the output phase is undefined; at least one input must be inside it. Inputs may be driven before the supply is present without damage. | VERIFIED (summary) | same, section 7.3.3 and 8.1 |
| Field case: an LM358B output went to the wrong rail when a sense signal arrived before its supply rails; it behaved normally when signal and supply rose together. TI's engineer: behaviour with inputs outside the range differs between designs and usually recovers when the inputs return to range. | REPORTED (summary) | TI E2E, "LM358B bad behavior when signal to input comes before power supply goes up" - https://e2e.ti.com/support/amplifiers-group/amplifiers/f/amplifiers-forum/909667/lm358b-bad-behavior-when-signal-to-input-comes-before-power-supply-goes-up |

INFERENCE for the PPQ:

- Most likely roles of U5, in order: (1) error amplifier of the main 5 V (or 5 V + 3.3 V) loop driving the feedback optocoupler, as REPORTED on the sibling; (2) second half as current-limit amplifier (the datasheet's constant-current overload behaviour needs one) or as part of the mag-amp/OVP circuitry. Report 15 guessed "mag-amp error amplifier and/or OVP comparator" from position alone; the sibling description makes the main-loop role more likely. Tracing pins 1 and 7 on the board settles it in minutes.
- Failure signatures to look for if U5 is the main error amplifier: output stuck high or low gives runaway (OVP trip) or no output; a degraded input stage gives a shifted set-point on *both* regulated rails if they share the reference; start-up misbehaviour is possible in the interval where its supply is still rising and its inputs are outside the valid range (undefined phase), which would show as a different overshoot from one start to the next. None of these was found documented for this supply.
- A 358-type part is cheap and socketable; replacing it is reasonable only after its pin voltages have been recorded in the good and bad states, otherwise the evidence is lost.

## 6. Repair reports of mag-amp-regulated supplies, read in full

| # | Thread | Read | Supply and symptom | Findings | Outcome |
|---|---|---|---|---|---|
| 1 | EEVblog, "ATX PSU 3.3V rail too low - dead dual diode?", Mar 2023 - https://www.eevblog.com/forum/repair/atx-psu-3-3v-rail-too-low-dead-dual-diode/?wap2 | All 25 posts (summary mode, three overlapping fetches agree) | 300 W ATX, 3.3 V by mag-amp. Meter shows 2.7 V with and without load; other rails "fine" on the meter. | Scope: 3.3 V swings about 1.8 to 4 V at exactly 100 Hz; power-good never rises; other rails also noisy. Reset transistor Q7 (8550), its diodes and resistors test good. Secondary electrolytics had been replaced 1.5 years earlier, the two primary bulk capacitors had not. | Both primary capacitors had leaked. Replacing them gave a clean, correct 3.3 V with or without load. REPORTED. |
| 2 | Badcaps, "AXP AXP-500P12P 3.3V line issue", Nov-Dec 2021 - https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/89106-axp-axp-500p12p-3-3v-line-issue | All 3 posts (raw) | ATX, 3.3 V at 3.55 to 3.6 V, boards beep and shut off; sometimes about 3.4 V. Later the unit runs 1 to 2 s and switches off. | Recapping twice changed nothing. Swapping the 3.3 V rectifier for another type made the rail start at 3.35 V and fall to 3 V. A 50 ohm load resistor on 3.3 V was "played with". | Fixed by replacing the TL431, the 2SA1015 PNP and a suspect zener nearby; the owner cannot say which of the first two was bad. REPORTED. |
| 3 | Badcaps, "Weird behavior on 3.3V rail of a CORSAIR CX600", Feb 2025 (URL in 3.2) | All 8 posts (raw) | 3.3 V collapses above 200 mA, bare motherboard shuts down after 1 s. | Every mag-amp part tested good. Behaviour disappears when the main rail is loaded. | Declared not a fault: minimum load. REPORTED. |
| 4 | Badcaps, "Excellent power model IT ATX 300w - shuts down after a split second", 2024-2025 - https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/3563679-excellent-power-model-it-atx-300w-shuts-down-after-a-split-second | Posts 1 to 20 (summary); later pages not confirmed | Rails rise partly and the unit shuts down; 3.3 V about 0.5 V, 5 V about 1 V. | Mag-amp parts checked: PNP 8550 good, diodes D25/D26 good, 100 ohm resistor good; fixed load resistor on 3.3 V is 6.8 ohm (about 0.48 A). Warning that load resistors make in-circuit rectifier readings look shorted. | No fix reported. REPORTED. |
| 5 | elektroda.pl, "ENlight ATX-3001-200 - brak napiecia 3.3V", Aug-Sep 2003 - https://www.elektroda.pl/rtvforum/topic64742.html | All 6 posts (summary) | No 3.3 V at all; unit only starts with a load; a 100 microfarad 35 V capacitor near the 3.3 V output looks browned. | Posters point to the 3.3 V stage; one identifies it as a saturable choke controlled by a TL431 and cites a magazine series. | No fix reported. REPORTED. |
| 6 | All About Circuits, "Magnetic amplifier I found in a SMPS released in 2013 (modern)", Sep-Oct 2026 (URL in 2.6) | Page 1 of 2 (summary); page 2 not read | FSP350-60APN, 3.3 V mag-amp. | Insulation between the saturable inductor's leads broke down and connected the 5 V winding pulse to the 3.3 V rail; the filter capacitor bulged and OVP tripped. | New inductor, normal after three tests. REPORTED. |
| 7 | elforum.info, PPQ-1003-R4 with low outputs, 2011 | Via report 11 (not re-read) | **PPQ-1003D sibling**: all outputs low, steady and noisy; no power to the load. | TL431 + 2SA1020 on 3.3 V; all parts measured good; no capacitor replaced; controller replaced without effect. | Abandoned. REPORTED. |
| 8 | Svenska ElektronikForumet, PPQ-1003D hiccup, 2013 | Via reports 04 and 11 | **PPQ-1003D**: outputs cycle to two thirds and fall. | Output electrolytics replaced; slower cycling. | Unresolved. REPORTED. |

Patterns (INFERENCE from eight reports, a small sample):

- A low or collapsing mag-amp rail was caused by lost headroom in two of the three resolved cases (primary capacitors; under-loaded main rail) and by the reset semiconductors in one. In none was the saturable core itself aged; the one core-related fault was insulation damage.
- Meter readings hid oscillation in case 1. A scope reading of the 3.3 V rail is mandatory before any conclusion from "2.9 V".
- Secondary recapping alone did not cure cases 1 and 2.

## 7. What this changes for candidate causes 2, 3 and 4 (INFERENCE)

| Candidate | Round-1 status | After this round |
|---|---|---|
| 2. 5 V under its 2 A minimum while the board is in reset | Plausible, unmeasured | Strengthened and made more specific. With a mag-amp, an under-loaded main rail does not only disturb 12 V and 24 V: it removes the 3.3 V rail's headroom. The rail the FPGAs and flash depend on is the one that suffers. Two documented start failures of digital loads have this cause (3.2). The reported internal preload on 5 V is about 0.1 A. It also offers one explanation for the 2.9 V reading. Still depends on the unmeasured 5 V current of the scanner. |
| 3. Ramp anomalies | Aged output capacitors as the suspected cause | A second source of ramp anomalies exists that capacitors do not explain: the mag-amp loop at start-up (no reset until its error amplifier is alive, rail-slewing, light-load overshoot) and its interaction with a current-mode main loop. Expect the anomaly on 3.3 V rather than on 5 V, and expect it to vary with how the 5 V load comes up. A step or setback on 3.3 V when the board leaves reset would fail the FPGA "monotonic" requirement of report 08. |
| 4. OVP latch | Weakened by the 4.95 V reading and by the DC re-plug cure | Mechanism now concrete (zener + optocoupler + BT169D reported on a sibling) and one new trigger path identified (mag-amp overshoot against a threshold that can be as low as 3.6 V; margin on 5 V was only 0.25 V while it sat at 5.5 V). The round-1 objection is untouched: it cannot explain a failed start in which the rails are present. Keep it as the explanation only for "everything at zero until mains is cycled" events, if any occur. |

One measurement decides most of this: capture 5 V, 3.3 V and 12 V at the board on good and bad starts, with and without a 2 A dummy load on 5 V.

## 8. Bench checklist (secondary side only)

Safety rules for all steps: scope ground and meter common on the output COM pins only; nothing on the primary side of the isolation slot (FAN4803, SCR1, bulk capacitor, heatsink HS1) is to be probed; the two heatsinks must not be bridged (datasheet note); AC off and outputs discharged before moving a probe clip; x10 probes; resistors on a metal plate, never on the bench surface or against plastic. Do not hot-plug the DC connectors.

**Step 0 - Preparation**

1. Dummy loads: 5 V: 2.5 ohm (four 10 ohm 5 W in parallel) or 2.2 ohm 50 W aluminium-housed on a plate. 12 V: 56 ohm 5 W. 3.3 V: 3.3 ohm 10 W (1 A, 3.3 W) for the bench runs. 24 V: none needed (0 A minimum).
2. Make a short harness with the mating JST VH housings so that the resistors connect at the supply's CN2/CN3 and the scanner can be connected in parallel. Confirm pin functions with a meter (report 01 notes that pin numbering differs between documents).
3. Read and note the markings of the TL431-type parts, the PNP near the 3.3 V section, the zeners near U2 and the fixed load resistors; compare with the sibling description (27, 51, 270 ohm; 2SA1020; 3.6 V and 5.4 V zeners).

**Step 1 - Supply alone, minimum load satisfied (baseline)**

1. Scanner disconnected. All three dummy loads fitted.
2. Meter at the supply connector: 5 V rail, 3.3 V rail, 12 V, 24 V. Expected if healthy: 3.3 V inside 3.2 to 3.4 V, 5 V at the set value, 12 V inside 11.76 to 12.84 V (report 07).
3. Scope, DC coupling, 20 MHz limit: 3.3 V and 5 V. Look for mains-frequency (120 Hz) or low-frequency swing (hypotheses B and E). Then AC coupling for ripple against the 100 mV limit.
4. Do not touch SVR1 or SVR2 yet.

**Step 2 - Same, with the 5 V dummy load removed (tests candidate 2 and hypothesis D directly)**

1. Remove only the 5 V resistor; keep 3.3 V and 12 V loaded.
2. Repeat the meter and scope readings. Record how far 3.3 V and 12 V move.
3. Pass/fail reading: if 3.3 V drops (toward the 2.9 V of 2024) or becomes noisy without the 5 V load and recovers with it, minimum load on 5 V governs the 3.3 V rail in this unit.
4. Optional: load only 3.3 V more heavily (two 3.3 ohm in parallel, 2 A) and watch 5 V (hypothesis H).

**Step 3 - Mag-amp waveform (tests hypotheses C, D, F)**

1. Find the 3.3 V rectifier (dual diode on the secondary heatsink) and the saturable reactor (small toroid with few turns of heavy wire in series with it).
2. Channel 1 on the winding side of the reactor, channel 2 on the rectifier side, both referenced to COM. Expect tens of volts peak-to-peak and a negative excursion; set the probe to x10 and start at 10 V/div.
3. Healthy picture: channel 2 repeats channel 1 with the leading edge of each positive pulse delayed; the delay shrinks as 3.3 V load is added.
4. Reading: long delay while the output is low means the control is asking for too much reset (hypothesis C; then measure the TL431 reference pin: about 2.5 V in regulation; less than that with reset still flowing points at the PNP, the TL431 or a protection stage). Delay near zero while the output is low means no headroom (D or E) or diode/core loss (F). Leading-edge jitter means the mag-amp loop is unstable (section 2.5).
5. Repeat with and without the 5 V dummy load.

**Step 4 - Start-up captures, supply alone (tests candidates 3 and 4)**

1. Four channels: 5 V, 3.3 V, 12 V, and the LED pins of the OVP optocoupler (secondary side; identify it as the one whose LED goes to zeners, not to the op-amp). Single-shot, trigger on 5 V rising through 1 V, 20 ms/div, then 200 ms/div.
2. Ten cold starts with all dummy loads; ten with only the internal loads (all external resistors removed, minimum-load violated on purpose; resistive loads only, never with the scanner).
3. Record for each: peak of 5 V against 5.75 V; peak of 3.3 V against 3.6 V; any step or setback; time from 10 % to 90 %; whether all rails collapse and stay at zero.
4. If a latch event occurs: leave AC on for one minute and confirm the outputs stay at zero; then remove AC for five minutes and confirm recovery. That is the OVP signature (section 4.4).

**Step 5 - Safe dummy-load experiment with the scanner (A-B-A)**

1. First measure the scanner's real 5 V and 3.3 V current, in the first second and when running: a DC clamp meter on the 5 V wires, or the drop across a 10 milliohm shunt in the harness. If the 5 V current during reset is already above 2 A, candidate 2 is closed and the resistor is pointless.
2. Check the total: scanner 5 V current plus 2.1 to 2.4 A must stay below the 10 A rating (and below 70 % of rated power without forced air, per report 01).
3. A: 30 cold starts (AC off at least 5 minutes between starts, or the interval at which the fault normally shows) without the dummy load. Count failures; on each failure capture the four channels at the board connector.
4. B: 30 cold starts with the 2.5 ohm resistor on 5 V at the supply connector (and the 56 ohm on 12 V if the 12 V current measured under 0.2 A).
5. A again: 30 starts without. The fault should return if the resistor was the cure.
6. Reading the result: zero failures in 30 starts only bounds the failure rate below about 3 / 30 = 10 % (rule of three, 95 %). If the baseline failure rate in A is below about one in five, 30 starts are too few; extend B until its count is clearly different from A.
7. During B, check the resistor temperature after 15 minutes and do not leave the bench unattended. This is a test fixture, not yet a permanent fix: a permanent preload needs a mounted, derated resistor with airflow and should follow, not replace, the repair of whatever aged.

**Step 6 - Only after steps 1 to 5: adjustment**

1. With the minimum load satisfied and the scanner connected, set 5 V first (manual: 5.3 V +0/-0.1, measured at the board), then 3.3 V. Turn slowly, watch both rails; each rail moves the other if the detection circuit mixes them.
2. Keep 5 V at or below 5.3 V and 3.3 V at or below 3.4 V. If SVR2 has to be near its end to reach 3.3 V, stop: that is a fault to find (section 2.7), and extra turn-up brings the rail into the OVP window when conditions change.
3. Never test the OVP by turning the trimmers up with the scanner connected: the 3.3 V threshold may be as high as 4.3 V, and report 08 gives 4.6 V as the FPGA absolute maximum.

## 9. Sources: how each was read, and what was not read

Read as raw extracted text (by me, complete): Mammano SEM-500 Topic 7 (11 pages); Jamerson and Hosseini SR-6 paper including Appendix I up to the truncation of the extraction near its end; Magnetics SR-4 (12 pages, tables skipped); ST AN1007 (6 pages); UC2838A/UC3838A datasheet; Metglas MAGAMP bulletin; Badcaps AXP thread; Badcaps CX600 thread; EEVblog thread first page view.

Read through a model-written extraction ("summary" mode): all patents (US 6,501,666; 5,521,808; 6,147,476; 6,504,737); Toshiba catalogue (partial: reset-circuit and precaution pages were not in the extraction); TDK-Lambda blogs; Mean Well FAQ; Supermicro FAQ; DigiKey TechForum threads; Kollman Power Tip 38; Billings article; Goldwasser notes (first 100,000 of about 189,000 characters); TI LM358 datasheet (first 100,000 characters); TE HS datasheet; Riedon paper; PPT-125 datasheet; elektroda thread; All About Circuits threads; Badcaps "Excellent Power" thread; TI E2E thread.

Not read or failed:

- Mean Well "No More Minimum Load Limit ... G3 Family" notice: page gone (title only). UNVERIFIED.
- Jameco tech tip on minimum load (https://www.jameco.com/Jameco/workshop/techtip/fullload.html): fetch failed.
- endless-sphere.com Mean Well NES schematic thread: blocked by bot protection. A reverse-engineered Mean Well schematic showing the OVP latch and the LM358 wiring would have been the best comparison; not obtained.
- All About Circuits mag-amp thread, page 2.
- mikrocontroller.net "Der magnetische Verstaerker": only page 3 of 4 opened; it is about mains-frequency transductors and was not relevant.
- Tom's Hardware repair series (pages opened were about the 5 V standby rail, not the mag-amp); ON Semi TND359, Fairchild AN-4134, TI SLYT105, Power Integrations forum thread: opened and found not to cover mag-amps.
- Vacuumschmelze application notes on mag-amp chokes: search returned only product pages; nothing read. Not found.
- Conference papers cited by Jamerson (Lee/Chen/Jamerson APEC 1988 on extreme load conditions; Tedder 1988 on mag-amp limitations): not found online.
- elforum.info and Svenska ElektronikForumet threads were not re-read; this report relies on reports 04 and 11 for them.
- No schematic, service note or teardown of the PPQ-1003 mag-amp section was found.

## 10. Search log (47 distinct queries)

English: Unitrode mag-amp seminar paper SLUP129; UC3838 application and light-load behaviour; Magnetics Inc. mag-amp design guide; Metglas MAGAMP application guide; Mean Well minimum load dummy load FAQ; Magnetics SR-4 bulletin; Toshiba amorphous MS/MT mag-amp notes; Vacuumschmelze 6025Z mag-amp chokes; ATX 3.3 V mag-amp low rail repair (Badcaps); ATX 3.3 V too high at no load; ON Semi ATX reference design mag-amp; Mean Well minimum load distributor notes; minimum load not met during board reset; forward converter multi-output cross regulation; OVP latch optocoupler versus SCR crowbar; LM358 on SMPS secondary with OVP/SCR; Mean Well G3 "no more minimum load"; mag-amp repair reports industrial multi-output; saturable reactor post-regulator failure modes; Lee/Chen/Jamerson extreme load paper; Fairchild mag-amp application notes; TI mag-amp reference designs; Mean Well multi-output schematics with mag-amp; OVP latch circuit explanations with LM358; Mean Well OVP trip after trimming; start-up overshoot tripping OVP with aged soft-start capacitor; ATX 3.3 V at 2.9 V with sense wire; LM358 as mag-amp error amplifier; Mean Well reverse-engineered schematics with LM358; preload resistor application notes (XP, Cosel, Artesyn); embedded board boot failure and minimum load; LM358 failure modes in power supplies; Tedder mag-amp limitations; Billings OVP crowbar; aluminium-housed resistor derating; amorphous core ageing; trimmer wiper faults; mag-amp bleeder/preload design guides; TL431 headroom on 3.3 V mag-amp circuits.
Russian: three queries on the 3.3 V magnetic amplifier in ATX supplies (repair, forum reports, operating principle). Chinese: mag-amp 3.3 V output low, repair. German: Magnetverstaerker / Transduktor post-regulation and minimum load. Portuguese: amplificador magnetico em fonte ATX 3,3 V, conserto. Japanese: mag-amp 3.3 V minimum load and reset circuit. Polish: saturable choke 3.3 V ATX repair.
The non-English searches produced one usable thread (elektroda.pl) and otherwise general articles or unrelated results.
