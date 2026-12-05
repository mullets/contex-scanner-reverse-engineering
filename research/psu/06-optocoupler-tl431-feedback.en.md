# 06 — Isolated feedback loop (optocoupler + TL431-type reference): ageing, diagnosis, correct replacement

Versão em português (principal): [06-optocoupler-tl431-feedback.md](06-optocoupler-tl431-feedback.md)

Scope: Mean Well PPQ-1003D (3.3 V / 5 V regulated, 12 V / 24 V auxiliary, FAN4803CP-2), intermittent start.
Research date: 2026-12-05. About 30 web searches; every source listed below was fetched and read unless marked otherwise.

## Resumo (pt-BR)

1. A literatura dos fabricantes (Broadcom, Würth, Vishay, Toshiba) mostra que o optoacoplador envelhece devagar: a perda de CTR projetada é de 5 a 20 % em 10–25 anos em uso normal; só a Toshiba usa 50 % como margem de projeto conservadora. Um opto "fraco" é possível, mas não é a causa mais provável de partida intermitente; capacitores eletrolíticos (Vcc do controlador, soft-start, saída) e soldas frias aparecem com mais frequência nos relatos.
2. A ficha da PPQ-1003D diz que a proteção de sobretensão (3,3 V: 3,6–4,3 V; 5 V: 5,75–6,75 V) desliga a saída e só volta religando a rede. Um sobressinal na partida que arme essa trava produz exatamente o sintoma "às vezes não liga".
3. Troque o opto por um da mesma família e da mesma letra de CTR (PC817/EL817/LTV-817: A 80–160 %, B 130–260 %, C 200–400 %, D 300–600 %). O CTR entra direto no ganho da malha; uma letra mais alta sobe o ganho e a frequência de cruzamento e pode causar oscilação ou disparo de proteção.
4. Antes de comprar a referência, leia a marcação: TL431 (2,495 V, até 36 V, mínimo 1 mA) e TLV431 (1,24 V, máximo 6 V, mínimo ~0,1 mA) não são intercambiáveis. Use o grau igual ou melhor (A = 1 %, B = 0,5 %).
5. Não altere resistores nem capacitores da rede de compensação; confira apenas o eletrolítico de soft-start ligado à referência, se existir.
6. Bancada, passo a passo: (a) fonte desligada e capacitores descarregados; (b) teste de diodo no LED do opto (um sentido conduz, o outro não); (c) opto fora da placa: 5 V + ~750 Ω no LED (≈5 mA), 5 V no coletor com resistor de 100 Ω em série, medir IC e calcular CTR = IC/IF, comparar com a faixa da letra; (d) referência fora da placa: catodo ligado ao pino REF, 1 kΩ até 12 V, deve marcar ≈2,5 V (TL431) ou ≈1,24 V (TLV431, usar 5 V); (e) fonte montada, com carga mínima nas saídas de 3,3 V e 5 V, osciloscópio em 3,3 V e 5 V na partida (disparo único) para ver sobressinal; (f) degrau de carga e contagem das oscilações: nenhuma ou uma é bom, três ou mais indica margem de fase baixa.
7. SVR1/SVR2: as saídas de 3,3 V e 5 V vêm do mesmo transformador e, muito provavelmente, de uma malha com realimentação ponderada; ajustar uma mexe na outra e aproxima as duas dos limites de sobretensão. Ajuste pouco, com carga, medindo as duas.

## Legend

- **VERIFIED** — read on the fetched page/document.
- **REPORTED** — anecdote (forum, blog comment); read on the fetched page, but the underlying fact is one person's account.
- **UNVERIFIED** — not confirmed by a fetched source.
- **INFERENCE** — my own reasoning from verified facts; not stated by a source.

---

## 1. What the PPQ-1003D documents say (context for everything below)

| Item | Value | Status | Source |
|---|---|---|---|
| Outputs | 3.3 V/10 A, 5 V/10 A, 12 V/2 A, 24 V/0.3 A | VERIFIED | Mean Well PPQ-1003 spec, https://media.onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf |
| Adjust range | about 3.14–3.63 V and 4.75–5.5 V; block diagram shows "+3.3V ADJ" and "+5V ADJ" | VERIFIED (column alignment in the PDF text was ambiguous) | same |
| OVP | CH1 3.6–4.3 V, CH2 5.75–6.75 V; shuts the output down, needs re-power to recover | VERIFIED | same |
| Overload | 105–135 % rated power, constant-current limiting, auto recovery | VERIFIED | same |
| Which trimmer is SVR1 and which is SVR2 | not stated in the text I could read | UNVERIFIED | same |
| Minimum load per channel | not found in the text I could read | UNVERIFIED | same |

FAN4803 feedback path (Fairchild FAN4803 datasheet, https://www.mouser.co.uk/ds/2/308/FAN4803-1122286.pdf), all VERIFIED:

- Pin 5 (VDC) is the PWM voltage feedback input and is normally tied to the optocoupler collector. Inside, it goes to the 5 V reference through 26 kΩ and to ground through 40 kΩ.
- The PWM is peak-current-mode: the ILIMIT ramp, offset by 1.2 V, is compared with the opto feedback voltage. DC ILIMIT threshold is 1.5 V typical.
- The -2 version runs the PFC at 67 kHz and the PWM at 134 kHz.
- VCC UVLO: turn-on 12 V typical, turn-off 9.1 V. VCC OVP (which doubles as PFC OVP) is 16.3 V typical.
- The datasheet does not say what the chip does when PWM feedback is lost.

INFERENCE: since the opto transistor pulls VDC down to reduce duty, an opto that cannot sink enough current leaves VDC high and the outputs rise until the secondary OVP latches. A VCC electrolytic that is tired can also stop the chip from crossing the 12 V turn-on threshold cleanly; that produces intermittent start with no feedback fault at all.

---

## 2. Optocoupler ageing: what the manufacturers measured

| Claim | Status | Source |
|---|---|---|
| Thermal and electrical stress on the LED junction lowers light output over time, and CTR follows. | VERIFIED | Broadcom white paper AV02-3401EN, "Calculate Reliable LED Lifetime Performance in Optocouplers", https://docs.broadcom.com/doc/AV02-3401EN |
| HTOL at 125 °C and 20 mA continuous; worked example shows CTR at 99.2 % after 1,000 h. Black model with 0.43 eV activation energy and N = 2; 20 mA/125 °C stress versus 5 mA/60 °C field use gives an acceleration factor near 184.7, so 1,000 stress hours map to roughly 21 years. | VERIFIED | same |
| Typical-operation projection: under 10 % CTR loss after 30 field years (Broadcom's own LED types). | VERIFIED | same |
| Three levers for longer LED life: lower forward current, lower duty cycle, lower ambient temperature. | VERIFIED | same |
| Stress test of 1000 h at 110 °C and 30 mA; with EA = 0.7 eV and N = 2, field use at 5 mA / 80 °C / 100 % duty gives an acceleration factor of 218, about 25 years. Average CTR degradation over that span is at most 5 %; lower 2σ bound stays at or above 87 % of initial. | VERIFIED | Würth Elektronik ANO006, "Lifetime of Optocouplers", https://www.we-online.com/components/media/o303314v410%20ANO006b%20EN.pdf |
| Degradation is attributed to the LED; the phototransistor contributes little. Degradation falls with lower temperature and lower LED current (current term squared). | VERIFIED | same |
| Design guidance: allow about 20 % extra CTR reduction for ageing over ten years (factor 0.8), plus a tolerance factor of about 0.75 and the temperature factor from the normalized curves. | VERIFIED | Vishay Application Note 45, "How to Use Optocoupler Normalized Curves", https://www.vishay.com/docs/83706/applicationnote45.pdf |
| Worked example in a switching design assumes CTR falls to 50 % after about 88,000 h (44,000 h at 50 % working ratio); temperature factor 0.75 at 70 °C; degradation grows with IF, so keep IF low. | VERIFIED | Toshiba application note, "Basic Characteristics and Application Circuit Design of Transistor Output Photocouplers", https://toshiba.semicon-storage.com/info/docget.jsp?did=13438 |
| No fixed failure threshold: lifetime is the time until CTR has dropped by whatever the circuit can tolerate; IF and ambient temperature are the main drivers. | VERIFIED | Renesas R08AN0015EJ0100, "Lifetime of Optocoupler/Photocoupler", https://renesas.com/en/document/apn/lifetime-optocouplerphotocoupler |
| The input LED side is the lifetime-critical side; lifetime depends on IF, long-term temperature and LED degradation. | VERIFIED | Vishay "Optocouplers FAQs", https://www.vishay.com/docs/84360/optocouplersfaqs.pdf |
| In a feedback loop at low LED current and moderate ambient, LED degradation is treated as negligible. | VERIFIED | E. Falco (Würth), "Effect of Optocoupler Parameter Variations on the Control Loop of a Power Supply", https://eepower.com/technical-articles/effect-of-optocoupler-parameter-variations-on-the-control-loop-of-a-power-supply/ |

Reading for this repair (INFERENCE): a feedback opto in an off-line supply runs at a few mA or less. On the manufacturers' data, twenty years at that current costs somewhere between a few percent and 20 % of CTR, unless the part sits in a hot spot. None of the sources above documents a 2005-era PC817-class part specifically; older or lower-grade LEDs may be worse, but I found no measured data for that (UNVERIFIED).

---

## 3. How much CTR loss a loop tolerates

Two separate limits exist.

**3a. Static limit (can the loop still regulate at all?)**

- Brian King (TI), "Make sure your optocoupler is properly biased", https://ti.com/lit/pdf/SSZTCW5 — VERIFIED: the feedback network must be able to drive the controller's feedback pin over its full range with worst-case tolerances. His example takes the minimum CTR of an "A"-grade 817 (80 %), applies about 0.7 for 85 °C, and gets 56 %. If the opto is current-starved, the output keeps climbing until enough LED current flows, which shows up as output over-voltage and is more likely when hot.
- onsemi seminar "The TL431 in the Control of Switching Power Supplies" (TND381, https://onsemi.com/pub/Collateral/TND381-D.PDF; same slides as "FB2 - The TL431 in Switching Power Supplies", https://dtsheet.com/doc/1621842/fb2---the-tl431-in-switching-power-supplies) — VERIFIED: the LED series resistor has an upper limit set by output voltage, LED drop, the TL431's 2.5 V minimum cathode voltage, the pull-up and the minimum CTR. Example: 5 V output, CTRmin 0.3, 20 kΩ pull-up gives RLED,max ≤ 857 Ω.

INFERENCE: static regulation survives a CTR drop as long as CTR × (maximum LED current the TL431 can pull through the series resistor) still exceeds the collector current needed to pull the controller pin to its minimum-duty level. Designs done with worst-case numbers (minimum of the rank × temperature × ageing) therefore carry a margin of roughly a factor of two against the nominal part. The actual margin in the PPQ-1003D is unknown without its schematic (UNVERIFIED).

**3b. Dynamic limit (loop gain and stability)**

- TND381 — VERIFIED: mid-band gain is CTR × Rpullup / RLED, so CTR moves the gain and the crossover frequency directly. Target about 60° of phase margin and never less than 45°.
- C. Basso, "Dealing with Low-Current Optocouplers", Electronic Design 2009, https://www.electronicdesign.com/markets/article/21191374/dealing-with-low-current-optocouplers — VERIFIED: a CTR fall from 120 % to 30 % is 12 dB and moves crossover down by four (1 kHz to 250 Hz in his example). CTR itself falls at low LED current: 60–120 % at a few mA becomes under 30 % at 300 µA.
- Falco (eepower article above) — VERIFIED: minimum and maximum bin samples moved crossover between about 1.1 kHz and 2.2 kHz around a 2 kHz target, and phase margin stayed between 68° and 79°. Higher CTR also goes with higher output capacitance, so the opto pole moves down (24.4 kHz for the low sample, 12.5 kHz for the high sample).

Reading (INFERENCE): a lower CTR makes the loop slower and usually more damped, with larger start-up overshoot and worse transient droop. A higher CTR makes it faster and eats phase margin. So ageing by itself rarely causes oscillation; a wrong replacement rank can.

---

## 4. Symptoms: degraded opto versus failed electrolytics

| Symptom | Feedback opto / reference | Electrolytics | Source and status |
|---|---|---|---|
| Output too high, trimmer has little or no effect | Weak opto can let the output go high; check the opto and nearby parts | — | VERIFIED, S. Goldwasser, "Notes on the Troubleshooting and Repair of Small Switchmode Power Supplies", https://repairfaq.org/sam/smpsfaq.htm |
| Runaway / OVP trip | Open opto LED side can cause runaway; removing the TL431 leaves no regulation | Slew-rate-limiting (soft-start) capacitors feeding the regulator can cause start-up overshoot or over-voltage trips; substitution is the only reliable test | VERIFIED, same |
| No start | Shorted opto can prevent start; shorted TL431 turns the supply off or gives greatly reduced output | Bad controller Vcc capacitor: short burst of output, then nothing; supply slow to come alive | VERIFIED, same |
| Cycling / hiccup | Over-voltage trip on an underloaded supply can cycle with nothing faulty | Start-up electrolytic open or changed value | VERIFIED, same |
| Mains-frequency ripple, poor regulation | — | Dried main filter capacitors | VERIFIED, same |
| Start-up shutdown or latch during load transients | CTR above 200 % can trigger the controller's shutdown latch (TOPSwitch-specific) | Soft-start capacitor of 4.7–47 µF across the shunt reference limits turn-on overshoot | VERIFIED, Power Integrations AN-14, "TOPSwitch Tips, Techniques, and Troubleshooting Guide", https://www.thierry-lequeu.fr/data/TOPSWITCH/AN14.pdf |
| Oscillation, low gain/phase margin | Uncontrolled CTR; AN-14 recommends 50–200 % graded parts | — | VERIFIED, same |
| Temperature-dependent or random shutdown, ticking | Listed as signs of intermittent degradation; part can pass a diode test and still lack output current | — | VERIFIED as stated on page, but the page is an unsigned general article: https://macmyths.com/optocoupler-failure-possible-effects-symptoms-and-safe-testing/ |

Minimum load: many supplies need roughly 5–20 % load on the main output or they regulate poorly or over-voltage (VERIFIED, repairfaq). Test the PPQ with loads on both 3.3 V and 5 V.

Reading for an intermittent start with latching OVP (INFERENCE), in order of likelihood based on the sources above: (1) electrolytics — controller Vcc capacitor, any soft-start capacitor at the reference, output capacitors; (2) solder joints around the opto and reference; (3) a weak opto; (4) the reference. The owner's plan to replace opto and reference is cheap and reasonable, but it should not be the only action.

---

## 5. CTR ranks, and why the replacement must match

| Part | Rank and CTR | Test condition | Status / source |
|---|---|---|---|
| Sharp PC817X | A 80–160 %, B 130–260 %, C 200–400 %, D 300–600 %, unranked 50–600 % (ranges derived from IC limits of 4–8, 6.5–13, 10–20, 15–30 mA) | IF 5 mA, VCE 5 V, 25 °C | VERIFIED, Sharp PC817X datasheet, https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8886/PC817X.pdf |
| Everlight EL817 | L 50–100, A 80–160, B 130–260, C 200–400, D 300–600, none 50–600 | IF 5 mA, VCE 5 V | VERIFIED, Everlight EL817 datasheet, https://www.mouser.com/datasheet/2/143/EL817M_EL817S-1165962.pdf |
| Lite-On LTV-817 | L 50–100, A 80–160, B 130–260, C 200–400, D 300–600, no bin 50–600 | IF 5 mA, VCE 5 V | VERIFIED, Lite-On LTV-8x7 datasheet Rev. U, https://www.tme.eu/Document/e5b4af2b19ab34bc5c7ad5f0378d6a5b/LTV-8X7%20series%20Rev.U.pdf |
| Toshiba (transistor-output TLP family) | Free 50–600, GB 100–600, GR 100–300, BL 200–600 | IF 5 mA, VCE 5 V | VERIFIED, Toshiba application note (section 2) |
| Vishay SFH615A | -1 40–80, -2 63–125, -3 100–200, -4 160–320 | IF 10 mA, VCE 5 V | VERIFIED, Vishay SFH615A datasheet, https://www.mouser.com/datasheet/2/427/sfh615a-1767026.pdf |
| Vishay CNY17F | -1 40–80, -2 63–125, -3 100–200, -4 160–320 | IF 10 mA, VCE 5 V | VERIFIED, Vishay CNY17F datasheet, https://www.mouser.com/datasheet/2/427/cny17f-107298.pdf |
| Vishay 4N35/36/37 | 100 % (single value, most likely the minimum); no rank system; has a base pin | IF 10 mA, VCE 10 V | VERIFIED (min/typ column unclear), Vishay 4N35 datasheet, https://www.vishay.com/docs/83717/4n35x.pdf |

Other PC817X data, VERIFIED on the Sharp datasheet: VF 1.2 V typical / 1.4 V maximum at 20 mA; IF maximum 50 mA; VCEO 80 V (35 V on parts from date code P7, July 2002, onward); ICEO 100 nA maximum; cut-off frequency 80 kHz typical.

Why the rank matters:

- Vishay FAQ (VERIFIED): parts are sorted into bins with a minimum and maximum CTR at a stated current because LED output and transistor sensitivity vary.
- TND381 and Falco (VERIFIED): CTR sets the mid-band gain of the compensator, and the opto's output capacitance sets a pole; both shift with the bin.
- Power Integrations AN-14 (VERIFIED): generic 4N25/4N26-type parts are not recommended because their CTR is uncontrolled.
- Toshiba note (VERIFIED): switching time rises with CTR, so a lower rank is preferred when speed matters.
- Lite-On/DigiKey note (VERIFIED): an order without a rank suffix can be filled with any rank; the rank code is on the top marking. Source: https://forum.digikey.com/t/lite-on-ltv-817-series-ctr-and-part-markings/7880
- REPORTED: Jestine Yong advised a reader with 817B and 817C parts in a Dell supply to use the same version because the gain differs (comment thread at https://jestineyong.com/problem-in-optoisolator-ic/). EEVblog posters disagreed on how critical CTR is: one said it changes loop gain and stability, another that the high-gain loop hides it (https://eevblog.com/forum/projects/how-critical-is-optocouplers-ctr-parameter-in-smps-feedback).

Practical rule (INFERENCE from the above): read the letter on the old part and buy the same family and letter from an authorised distributor. If the old part is unranked, measure its CTR (section 6) and choose the rank whose range contains the value a healthy part would have had, not the highest rank available. A rank change from A to C can double or triple loop gain (6–10 dB), which is the same order as the whole phase-margin budget in the sources above.

---

## 6. Tests

### 6a. In circuit, supply off and discharged

- Diode test across the LED pins in both directions: conducts one way only (VERIFIED as a method on the macmyths page; repairfaq describes the same idea). This proves the junction, nothing more.
- Repairfaq (VERIFIED): a bench check does not catch a weak opto; substituting a known-good part is the better test.
- REPORTED: a Toshiba LCD TV supply went into OVP at every switch-on; touching a meter to the feedback opto output made it work, and resoldering the opto cured it for years (mkarcher, VOGONS thread "Dead Compaq Deskpro XE 450 AT PSU", https://www.vogons.org/viewtopic.php?p=1242807). Reflow the opto, reference and divider joints before judging the parts.

### 6b. Out of circuit CTR test (two supplies and resistors)

This procedure is my construction (INFERENCE) built on the datasheet test condition IF = 5 mA, VCE = 5 V (VERIFIED, Sharp/Everlight/Lite-On) and the definition CTR = IC / IF × 100 % (VERIFIED, Vishay FAQ).

1. LED side: 5 V bench supply, series resistor about 750 Ω, to pin 1 (anode); pin 2 to the supply negative. With VF near 1.2 V this gives roughly 5 mA. Measure the voltage across the resistor and compute the real IF.
2. Transistor side: second 5 V supply (or the same one; isolation is not needed for the test), positive through a 100 Ω sense resistor to pin 4 (collector), pin 3 (emitter) to negative. IC = voltage across the 100 Ω ÷ 100.
3. CTR = IC ÷ IF. Expected IC at IF = 5 mA: rank A 4–8 mA, B 6.5–13 mA, C 10–20 mA, D 15–30 mA (VERIFIED, Sharp). The 100 Ω drops 0.4–3 V at those currents, so VCE is somewhat below 5 V; for a closer match raise the second supply so that VCE reads 5 V.
4. Repeat at about 1 mA (3.9 kΩ on 5 V), which is closer to where a feedback loop actually runs. CTR is lower there (VERIFIED in general by Basso and Toshiba; SFH615A-2 is specified at 22 % minimum at 1 mA against 63 % at 10 mA).
5. Compare old and new parts side by side under identical conditions. A part reading below the minimum of its marked rank is degraded. Vishay AN45 allows 20 % for ten-year ageing, so a 2005 part reading within about 20–30 % below a same-rank new part is ageing normally and is probably not the fault (INFERENCE).
6. Warm the part with a hair dryer and repeat: CTR falls with temperature (factor 0.75 at 70 °C, VERIFIED, Toshiba).

### 6c. Reference (TL431 / TLV431)

Datasheet facts, VERIFIED:

| | TL431 | TLV431 |
|---|---|---|
| Vref | 2.495 V typical | 1.24 V |
| Grades | standard 2 % (2.440–2.550 V), A 1 % (2.470–2.520 V), B 0.5 % (2.483–2.507 V) | TLV431 1.5 %, A 1 %, B 0.5 % |
| Minimum cathode current for regulation | 0.4 mA typical, 1 mA maximum (0.6–0.7 mA for A/B) | 55 µA typical, 80–100 µA maximum |
| Cathode voltage | 36 V recommended, 37 V absolute | 6 V recommended, 7 V absolute |
| Cathode current | 1–100 mA recommended | 15 mA recommended, 20 mA absolute |
| Reference input current | 2 µA typical, 4 µA maximum | — |
| Source | TI TL431 datasheet, https://www.ti.com/lit/gpn/tl431 | TI TLV431 datasheet, https://www.ti.com/lit/gpn/TLV431 |

- TI SLLA618, "Optimization of a Shunt Reference for Flyback Converters", https://ti.com/lit/pdf/slla618 — VERIFIED: a shunt reference needs its minimum cathode current to work properly; with a resistor across the opto LED, Rbias = (minimum LED forward drop) ÷ IKA(min). TL431 1 mA, TLVH432 100 µA at 1.24 V, ATL431 35 µA.
- TND381 — VERIFIED: below 1 mA the TL431's open-loop gain suffers (10 dB difference between 1.3 mA and 300 µA); a 1 kΩ resistor across the LED is the usual bias. That resistor is part of the loop gain; keep its value.
- TL431 datasheet — VERIFIED: stable with no cathode capacitor; with capacitance there are forbidden regions shown in stability-boundary charts. Do not add a capacitor from cathode to anode that the original lacks.

Why TL431 and TLV431 are not interchangeable (INFERENCE from the table): different reference voltage changes the output by a factor of two, and a TLV431 fitted where the cathode can see more than 6–7 V will be destroyed. Also, 3.3 V − 1.0 V (LED) − 2.5 V (TL431 minimum cathode voltage) is negative, so a TL431 cannot drive an opto LED powered from the 3.3 V rail; the PPQ-1003D must either feed the LED from the 5 V rail or higher, or use a 1.24 V-type reference. Read the marking (431, AZ431, KA431, TL431A, TLV431, 432 and so on) and identify the pinout before ordering; "432" variants have a different pinout.

Failure modes:

- VERIFIED (repairfaq): a shorted TL431 turns the supply off or gives greatly reduced output; an absent one leaves no regulation. Test for shorts, but substitution is best.
- REPORTED: one poster says the part typically fails open and suggests temporarily substituting a forward-biased LED to see whether the rest of the loop responds (dannyf, AllAboutCircuits, https://forum.allaboutcircuits.com/threads/how-to-quick-test-a-tl-431-shunt-regulator.131264/). Another repair site says it cannot be judged with a meter and should simply be replaced (https://www.electronicsrepairfaq.com/?p=527).
- REPORTED / worked measurement: Tom's Hardware's Antec repair measured the reference pin at 2.74 V and the cathode at 2.05 V and concluded the part was fully on and healthy (D. Sauvageau, https://www.tomshardware.com/reviews/antec-aria-ar300-power-supply-repair,4258-7.html).

Out-of-circuit test (INFERENCE built on the datasheet test condition VKA = Vref): tie REF to cathode, anode to negative, cathode through 1 kΩ to +12 V (about 9.5 mA). A TL431 must read within its grade limits around 2.495 V. For a TLV431 use +5 V and 1 kΩ and expect about 1.24 V. In-circuit, running and regulating: the REF pin sits at Vref and the cathode sits somewhere between about 2.5 V and (rail − LED drop). REF at Vref with the cathode stuck high or low points to the reference or the opto LED path.

---

## 7. Compensation network: leave the values alone

- TND381 (VERIFIED): the LED series resistor sets mid-band gain when the "fast lane" is present; the bias resistor and the LED dynamic resistance (about 158 Ω at 300 µA, 38 Ω at 1 mA for an SFH615A) also enter the gain; the opto capacitance (about 2 nF, pole near 4 kHz with a 20 kΩ pull-up) adds to the pole capacitor.
- Basso 2009 (VERIFIED): the opto pole moves with the pull-up (10 kHz at 4.7 kΩ, 4 kHz at 15 kΩ for an SFH615A-2).
- AN-14 (VERIFIED): a soft-start electrolytic across the shunt element limits turn-on overshoot and barely affects the running loop.

Consequences (INFERENCE): changing the LED resistor, the bias resistor, the divider or the R-C between cathode and REF moves gain or phase. Replace compensation parts only with identical values (film/ceramic of the same value and at least the same voltage). The one part worth checking is any electrolytic connected to the reference or opto LED: if it has dried out, soft-start is lost and the output overshoots at switch-on, which would trip the PPQ's latching OVP now and then.

---

## 8. Crude stability check with a scope (no network analyser)

- TI SLVA381B, "Simplifying Stability Checks" (J. Stevens), https://ti.com/lit/pdf/slva381 — VERIFIED: apply a load step and count the oscillatory peaks. Table: about 54° or more of phase margin gives no ringing; 50° one peak; 45.7° one and a half; 40.6° two; 34.7° three; 27.8° four; 19.4° six; 9.1° seventeen. The lab example used a 50 % load step. The report warns that interpretation needs judgement.
- Analog Devices (Maxim AN3443), "Line and Load Transient Testing for Power Supplies", https://www.analog.com/en/resources/technical-articles/line-and-load-transient-testing-for-power-supplies.html — VERIFIED: overshoot and ringing grow as phase margin falls, with sustained oscillation near zero margin; the load is switched with an n-channel MOSFET placed right at the output capacitor; the step must be fast compared with the loop bandwidth; after a step the output recovers 63 % of the deviation in one time constant, 1/(2π·fc).

Procedure for this supply (INFERENCE):

1. Fixed base load on 3.3 V and 5 V (for example 1–2 A each), light loads on 12 V and 24 V.
2. Switch an extra resistor (adding roughly 30–50 % of rated current) on the 5 V rail with a logic-level MOSFET driven by a square wave of a few hertz to a few tens of hertz. Keep the wiring short.
3. Scope AC-coupled on the stepped rail, 50–100 mV/div, 20 MHz bandwidth limit, timebase 200 µs–2 ms/div, trigger on the gate drive. Probe with the short ground spring at the output terminals.
4. Count peaks after each edge. None or one: fine. Two: marginal. Three or more, or a ring that grows with load or temperature: do not put the supply back in service; recheck the opto rank and the output capacitors (their ESR is part of the loop).
5. Repeat on the 3.3 V rail, and watch the other three rails during each step to see cross-regulation.
6. Record a single-shot capture of 3.3 V and 5 V at mains switch-on, cold and warm, at light and heavy load. Compare the overshoot peak with the OVP bands (3.6–4.3 V and 5.75–6.75 V). Do this before and after the part swap so the effect of the repair is visible.

Safety (INFERENCE): the FAN4803's VDC pin and the opto transistor are on the primary, mains-referenced side. Probe them only with an isolation transformer feeding the supply or with a differential probe; never connect the scope earth clip to primary ground.

---

## 9. Two sensed rails: weighted feedback, SVR1/SVR2 and cross regulation

- onsemi TND351, "Multi-Output Flyback Off-Line Power Supply", https://www.onsemi.com/pub/Collateral/TND351-D.PDF — VERIFIED: each sensed output feeds the reference node through its own resistor; the shares are weights that sum to one (examples 0.9/0.1 and 0.7/0.3). Rn = (Voutn − Vref) / (Wn · i0), R0 = Vref / i0. With combined feedback neither output is as tightly held as a singly sensed one. Transformer construction and stacked windings decide cross regulation.
- R. Kollman (TI), "Power Tip 70: Use weighted feedback in multiple-output supplies to meet regulation specs", https://www.eenewseurope.com/en/power-tip-70-use-weighted-feedback-in-multiple-output-supplies-to-meet-regulation-specs/ — VERIFIED: in a 3.3 V / 5 V flyback, sensing only 3.3 V left ±12 % on 5 V; sensing only 5 V pushed 3.3 V to ±10 %. Weighting splits the error, and the resistor ratio follows the ratio of allowed variations.
- PPQ-1003 spec (VERIFIED): 3.3 V and 5 V tolerance ±3 %; 12 V +7/−2 %; 24 V ±6 %.

Whether the PPQ-1003D uses weighted sensing, or regulates one rail in the main loop and trims the other with a post-regulator (magnetic amplifier or similar), is UNVERIFIED; no schematic was found. Trace the board: two resistors (each possibly with a trimmer) from 3.3 V and 5 V into one reference pin means weighted feedback; a second reference with its own control element means post-regulation.

If it is weighted (INFERENCE):

- Each trimmer changes the weight and the set-point of both rails. Turning the "5 V" trimmer moves 3.3 V too, in the same direction, and moves 12 V and 24 V with them.
- The loop holds a weighted sum, so loading one rail heavily makes it sag and the other rise. Adjust with representative loads on both, and check the extremes (one rail loaded, the other light).
- The trimmers are in the divider, so large changes also shift loop gain slightly and bring a rail nearer its OVP band. Mark the original positions, move in small steps, and keep 3.3 V well under 3.6 V and 5 V well under 5.75 V under all load combinations.
- Trimmer wipers of this age are a known intermittent-contact risk (UNVERIFIED for this model): an open wiper in the upper divider leg removes feedback from that rail. Measure the trimmers and clean or replace them with the same value.

---

## 10. Repair reports collected

| Report | Outcome | Status / source |
|---|---|---|
| Toshiba LCD TV supply latched in OVP at every power-on; fault was a bad joint at the feedback opto, cured by resoldering | Fixed | REPORTED, mkarcher, https://www.vogons.org/viewtopic.php?p=1242807 |
| 3D-printer 12 V supply, unstable about 10 V, would not start under load; EL817 and then TL431 replaced | No change; fault elsewhere (thread unresolved) | REPORTED, "Faulty SMPSU", sci.electronics.repair, https://groups.google.com/g/sci.electronics.repair/c/MV1AAqqGSxI |
| LG TV with blinking standby; opto suspected; real cause was a 47 µF tantalum on the main board | Fixed by the capacitor | REPORTED, badcaps "Which optocoupler to buy?", https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/47508-which-optocoupler-to-buy |
| LG LGP32-08H supply: slow or failed start when cold, started when warmed with a heat gun; capacitors suspected; separate over-voltage case traced toward a feedback zener | Outcome not clearly stated | REPORTED, badcaps, https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-tvs-and-video-sources/55152-lg-psu-eay40504401-lgp32-08h-repair?p=1342672 |
| Supply in restart cycle; MOSFETs and three PC817-type optos replaced; ran, then relapsed in days | Not fixed by optos | REPORTED, comment on https://jestineyong.com/problem-in-optoisolator-ic/ |
| "Marginal" NEC 2561 opto blamed for over-voltage shutdown | No outcome posted | REPORTED, same page |
| Compaq AT supply dead with a single tick; opto LEDs tested good; started working after rework with no part found | Unexplained (joint or capacitor reforming suspected) | REPORTED, VOGONS thread above |
| 12 V supply dead; opto and reference only inspected; fault was a shorted small transistor, electrolytics renewed | Fixed, opto not involved | REPORTED, gecoz, element14, https://community.element14.com/challenges-projects/project14/restoration-repair/b/blog/posts/fix-that-power-supply-or-bin-it---part-2-troubleshoot-and-repair |

I did not find a documented case where a measured low-CTR optocoupler, replaced by a same-rank part, cured an intermittent start. The closest match to the PPQ symptom is the solder-joint case. This absence is a finding, not proof that it never happens.

---

## 11. Replacement checklist

1. Photograph the board; note opto marking (family, rank letter, date code) and reference marking and package.
2. Buy the same opto family and rank, and the same reference type in equal or tighter grade, from an authorised distributor (counterfeit risk is UNVERIFIED but commonly raised).
3. Keep creepage: same package and lead spacing across the isolation barrier; do not bridge the slot with flux residue.
4. Reflow the joints of the divider, trimmers, reference, opto and the controller's VDC pin.
5. Replace or measure the electrolytics near the feedback parts and the FAN4803 VCC capacitor.
6. Measure the old opto and reference out of circuit (section 6) and keep the numbers: they tell whether the swap addressed a real fault.
7. First power-up with dummy loads on 3.3 V and 5 V and a series lamp; repairfaq warns outputs can overshoot at reduced line and some designs will not start on a slow ramp.
8. Capture start-up and load-step waveforms (section 8) and compare with the pre-repair captures.

## 12. Gaps

- No schematic of the PPQ-1003D feedback section; reference type, opto rank, sensing scheme and the SVR1/SVR2 assignment are all unconfirmed.
- Ridley Engineering's TL431 article was searched for but not retrieved; nothing here is attributed to it.
- Basso's book was not consulted; only his onsemi seminar and the 2009 Electronic Design article.
- No reliability study specific to early-2000s PC817-class parts was found.
- repairfaq.org: only the first 100,000 characters of the page were read.
