# 02 - FAN4803 / ML4803 controller and its application circuit (Mean Well PPQ-1003D)

Versão em português (principal): [02-fan4803-controller.md](02-fan4803-controller.md)

Research date: 2026-12-05. Scope: the controller IC only (FAN4803CP-2, DIP-8) and what its
documentation and field reports say about start-up behaviour.

## Resumo (pt-BR)

- O FAN4803 (ex-Micro Linear ML4803) liga PFC **e** PWM ao mesmo tempo quando o VCC chega a 12 V e desliga em 9,1 V (histerese típica 2,9 V). Ele **não** tem "PFC OK"/VIN-OK nem soft-start do PWM: o conversor principal parte com o barramento ainda sem boost.
- A partida depende de três peças externas: resistores de partida vindos do barramento (+380 V), o eletrolítico de VCC e o enrolamento auxiliar do indutor PFC. Corrente de partida do CI: 0,2 mA típ. / 0,4 mA máx.; em operação 2,5 mA típ. / 4 mA máx. mais a carga de gate.
- Se o eletrolítico de VCC perdeu capacitância ou os resistores de partida subiram de valor, o VCC cai abaixo de 9,1 V antes do auxiliar assumir: a fonte "soluça" e as saídas sobem aos trancos. Isso é coerente com um scanner que só inicia depois de reconectar o DC (hipótese, a confirmar com osciloscópio).
- A versão -2 roda o PWM a 134 kHz (PFC a 67 kHz); a -1 roda ambos a 67 kHz. Não trocar -2 por -1: o transformador e o filtro de saída foram dimensionados para 134 kHz.
- O CI está obsoleto (Digi-Key: "Obsolete", não é mais fabricado). Não achei substituto pino-a-pino; o CM6803 da Champion diz substituir o FAN4803, mas tem pinagem diferente e só existe em SOP. O ML4803CP-2 é o mesmo componente com a marca antiga.
- Nenhum relato de reparo encontrado fecha exatamente o nosso sintoma com causa confirmada; os relatos apontam resistores de partida, cadeia de auto-alimentação e o próprio CI morto (VCC em curto).
- Não achei aviso documentado de falsificação específico do FAN4803; como só há estoque de brokers, o risco é presumido, não comprovado.
- Antes de trocar o CI: medir VCC (pino 7) na partida, os resistores de partida fora do circuito e a capacitância/ESR do eletrolítico de VCC.

## Labels used

- **VERIFIED** = read by me on the fetched page/PDF named in the row.
- **REPORTED** = forum post or anecdote, read on the fetched page; not independently confirmed.
- **INFERENCE** = my own reasoning or arithmetic from VERIFIED numbers; not stated by any source.
- **UNVERIFIED** = seen only in a search-result snippet or a garbled extraction.

## Sources fetched

| ID | Document | URL |
|---|---|---|
| S1 | Fairchild/ON FAN4803 datasheet, footer "REV. 1.2.3 11/2/04", 15 PDF pages incl. ON cover pages (PDF downloaded, text extracted, Fig. 12 page rendered and read) | https://www.mouser.co.uk/ds/2/308/FAN4803-1122286.pdf |
| S2 | FAN4803 datasheet, second copy (text only; no footer in extracted text, so revision unknown) | https://www.mouser.com/ds/2/308/FAN4803-2-1191976.pdf |
| S3 | ML4803 datasheet copy hosted by RS (text only) | https://docs.rs-online.com/a457/0900766b80190e88.pdf |
| S4 | Micro Linear ML4803 datasheet, page 8 of 13, footer "February 1999" | https://www.datasheetq.com/en/pdf-html/515969/Micro-Linear/8page/ML4803.html |
| S5 | Fairchild Application Note 42047 "Power Factor Correction (PFC) Basics" | https://www.onsemi.com/pub/Collateral/AN-42047.pdf |
| S6 | Champion Microelectronic CM6803 datasheet | https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/CM6803.pdf |
| S7 | CQHAM.RU thread "Ремонт ИБП Meanwell PSP 500-48" (2016-2017) | https://www.cqham.ru/forum/archive/index.php/t-34682.html |
| S8 | forum-monitor.net.ru thread on FSP300-601U (FAN4803 + WT7510) | https://forum-monitor.net.ru/threads/588985/ |
| S9 | EEVblog thread, Mean Well AD-155C no output (2019) | https://www.eevblog.com/forum/repair/smps-meanwell-ad-155c-buffer-psu-no-voltage-on-output/ |
| S10 | Badcaps thread, Mean Well SP-100-24 | https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/47014-meanwell-sp-100-24 |
| S11 | mydigit.cn thread, Mean Well LPP-100-48 no output (2016; replies hidden behind login) | http://bbs.mydigit.cn/read.php?tid=1819079 |
| S12 | Digi-Key product page FAN4803CP2 | https://www.digikey.com.br/en/products/detail/onsemi/FAN4803CP2/480464 |
| S13 | Digi-Key product page FAN4803CS2 | https://www.digikey.de/en/products/detail/onsemi/FAN4803CS2/821111 |
| S14 | datasheets.com page for FAN4803CP2_NA3E220 | https://www.datasheets.com/onsemi/fan4803cp2-na3e220 |
| S15 | EEPower news item on the ML4803 launch (dated 1999-01-31) | https://eepower.com/new-industry-products/micro-linear-intros-ml4803-power-supply-chip/ |
| S16 | Mean Well PPQ-1003 spec sheet (file dated 2017-07-14; read through a summarising fetch, text partly garbled) | https://media.onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf |

Fetched but not about this IC (kept only so nobody repeats them): EEVblog "old PC power supply" (UC3844), elektroda topic3888402 (FAN7554, open 210 kOhm start resistor), Badcaps Mackie Th15 (FAN7631), endless-sphere SP-320-48 (ML4800CP).

## 1. Identity and versions

| Claim | Label | Source |
|---|---|---|
| FAN4803 is an 8-pin combined PFC + PWM controller; PFC is leading-edge, PWM is trailing-edge peak-current-mode, both synchronised from one oscillator. | VERIFIED | S1 p.1, Functional Description |
| ML4803 and FAN4803 datasheets carry the same text, block diagram, pinout and figures; only the part name changes. | VERIFIED | S1 vs S3 (compared by text) |
| Micro Linear announced the ML4803 on 1999-01-31 in SOIC-8 and DIP-8. | VERIFIED | S15 |
| A Micro Linear ML4803 datasheet page carries the footer date February 1999. | VERIFIED | S4 |
| -1 version: PFC 67 kHz / PWM 67 kHz. -2 version: PFC 67 kHz / PWM 134 kHz. | VERIFIED | S1 Ordering Information; S3 Ordering Information |
| Oscillator: 60 / 67 / 74 kHz at 25 C (FAN4803); ML4803 copy gives 62 / 67 / 74 kHz. | VERIFIED | S1 Electrical Characteristics; S3 |
| PWM duty-cycle range: -2 = 0-41 % min, 0-47 % typ, 0-50 % max; -1 = 0-49.5 % min, 0-50 % max. ML4803-2 minimum is 0-43 %. | VERIFIED | S1; S3 |
| VEAO current: FAN4803 34.0 / 36.5 / 39.0 uA; ML4803 copy 33.5 / 35.0 / 36.5 uA. | VERIFIED | S1; S3 |
| ML4803 was also listed in -40 to 85 C grades (IP/IS); FAN4803 lists only 0 to 70 C (CP/CS). | VERIFIED | S3; S1 |
| The manufacturer's stated reason for the -2: a higher PWM frequency permits smaller PWM magnetics and output filter while the PFC stays at 67 kHz. | VERIFIED | S1 General Description |
| Why -1 must not replace -2: the PWM transformer and output inductors of a -2 design were sized for 134 kHz. At 67 kHz each on-time is twice as long, so core flux swing and output ripple current roughly double, with saturation risk. The reverse swap halves the on-time and changes the maximum duty limit (47 % typ instead of about 50 %). | INFERENCE | from S1 numbers |
| FAN4803CP-2 = DIP-8, 0 to 70 C, 67/134 kHz. | VERIFIED | S1 Ordering Information |

## 2. Pin functions (S1, Pin Description and Detailed Pin Descriptions) - all VERIFIED

| Pin | Name | Function and numbers |
|---|---|---|
| 1 | PFC OUT | Gate driver for the boost MOSFET, peak +/-1 A. Held low below UVLO. |
| 2 | GND | Return for everything; datasheet insists on a low-impedance, high-frequency ground. |
| 3 | ISENSE | PFC current sense, negative with respect to GND. Peak limit trips at -1 V (table: -0.9 / -1 / -1.15 V). Signal is multiplied by 4 internally and compared with the internal ramp. Abs. max -5 V to +1 V. |
| 4 | VEAO | One-pin PFC error amplifier: a 35 uA current sink. Programming resistors go from the boost bus to this pin. Nominal 5 V, working range 4 to 6 V. Above about 6.5 V the internal ramp is defeated (PFC duty goes to zero). |
| 5 | VDC | PWM feedback input, normally the opto collector. Internally 26 kOhm to the 5 V reference and 40 kOhm to GND. |
| 6 | ILIMIT | PWM primary current sense. Pulse-by-pulse limit at 1.5 V (table: 1.4 / 1.5 / 1.6 V, 150 ns typ delay). The current ramp is offset by 1.2 V internally and compared with VDC to set the duty cycle. |
| 7 | VCC | Supply. See section 3. |
| 8 | PWM OUT | Gate driver for the main converter, peak +/-1 A. Held low below UVLO. |

Open-pin value of VDC: with the opto off, the internal divider would sit near 5 V x 40/(26+40), about 3 V. INFERENCE (my arithmetic from the two resistor values in S1).

## 3. VCC, UVLO, OVP, clamp (S1 Electrical Characteristics and VCC section) - VERIFIED unless marked

| Parameter | Min | Typ | Max | Note |
|---|---|---|---|---|
| UVLO turn-on threshold | 11.5 V | 12 V | 12.5 V | |
| UVLO hysteresis | 2.4 V | 2.9 V | 3.4 V | text gives turn-off at 9.1 V |
| Start-up current (VCC = 11 V, no load on outputs) | | 0.2 mA | 0.4 mA | features list and VCC text say 150 uA typ |
| Operating current (VCC = 15 V, no load on outputs) | | 2.5 mA | 4 mA | text says 2 mA no-load |
| VCC OVP comparator | 15.5 V | 16.3 V | 16.8 V | text uses 16.2 V and 16 V |
| VCC internal clamp at 10 mA | 16.7 V | 17.5 V | 18.3 V | |
| Absolute maximum VCC | | | 18.3 V | average ICC max 40 mA |

- Gate-drive current adds to the operating current: I = Qg x F per output, plus any gate-transformer magnetising current. VERIFIED, S1 VCC section.
- VCC is expected to come from a winding on the PFC boost inductor, so that VCC is proportional to the boost bus. VERIFIED, S1.
- Because of that proportionality the VCC OVP comparator doubles as a second PFC over-voltage protection: the datasheet's example is 15 V on VCC for 400 V on the bus, and 16 V for 426 V. VERIFIED, S1 "VCC OVP".
- When VCC OVP trips, only the PFC stops (VEAO sink is switched off, VEAO rises, PFC duty falls to zero); it resumes when VCC drops back. VERIFIED, S1 "PFC Soft Recovery Following VCC OVP".
- The internal clamp tolerates 10 mA; external series resistance is required if the bias source can exceed the clamp. An external clamp (two 1N4148 plus a 1N5246B) is shown as optional. VERIFIED, S1 Fig. 1.
- The datasheet calls a good ceramic bypass capacitor directly at the VCC pin critical to proper operation. VERIFIED, S1.

## 4. Start-up sequence, soft start, "PFC OK", brown-out

| Claim | Label | Source |
|---|---|---|
| Both stages are released together by the VCC UVLO: "Once VCC reaches 12V both the PFC and PWM are enabled." | VERIFIED | S1, UVLO paragraph |
| There is no input-OK / bus-OK comparator in the block diagram; the only gate on the PWM is VCC UVLO and the duty-cycle limit. | VERIFIED | S1 block diagram |
| Champion lists, as improvements of its CM6803 over the FAN4803, a VIN-OK comparator that holds the PWM off until the PFC bus is near its set value, and a 10 ms digital PWM soft start. This confirms from a third party that the FAN4803 has neither. | VERIFIED (that Champion says so) | S6, list of improvements over the FAN4803, items 5 and 6 |
| Consequence: at switch-on the FAN4803 PWM starts on the un-boosted bus (rectified line peak), while the PFC is still ramping. | INFERENCE | from the two rows above |
| PFC soft start: until VCC reaches 12 V the 35 uA VEAO sink is disabled, so VEAO is pulled up toward VCC and the PFC duty is zero; after enable, the sink slowly discharges the compensation network down to about 5 V. | VERIFIED | S1 "PFC Start-Up and Soft Start", Fig. 8 |
| Design rule from the manufacturer: VEAO must be able to reach 6 V before VCC reaches 12 V, otherwise PFC soft start is not guaranteed. | VERIFIED | S1 same section |
| Clamping VEAO externally at 7.4 V shortens PFC recovery after a shutdown. The application circuit shows a 7.0 V zener on VEAO. | VERIFIED | S1 text and Fig. 12 |
| PWM soft start is not described anywhere in the FAN4803 text. The block diagram has a box labelled SOFT START in the PFC area only. | VERIFIED (absence in S1) | S1 |
| In Fig. 12 the secondary side has C14 4.7 uF with R6 1.2 kOhm around the opto LED / TL431 network; this looks like a secondary-side soft start. | INFERENCE (my reading of the drawing) | S1 Fig. 12 |
| "Brownout protection" appears in the feature list, but no brown-out pin, threshold or paragraph exists. | VERIFIED | S1 p.1 and full text search |
| Likely mechanism: a sagging line lowers the bus, the bootstrap winding voltage follows, VCC falls to 9.1 V and the IC stops, then retries through the start-up resistors. | INFERENCE | from S1 |
| At light load the PFC can run away in discontinuous mode until VCC OVP stops it; the fix is an offset on ISENSE (Fig. 9) that forces pulse skipping. | VERIFIED | S1 "PFC Current Sense Filtering" |
| The PFC needs no line-voltage sensing and no multiplier; it changes the slope of an internal ramp from the error voltage. | VERIFIED | S5, "Input Current Shaping" |
| PFC power limit and bandwidth vary with line voltage; about twice the power is available at 220 V compared with 110 V; overall power is limited by the PWM stage. | VERIFIED | S1 "Component Reduction" |

## 5. Recommended start-up / bias circuit (S1 Fig. 12, the 240 W universal-input, 12 V output example)

Read from the rendered schematic page (doc page 10). Designators belong to the datasheet example, not to the Mean Well board.

| Element | Value in Fig. 12 | Label |
|---|---|---|
| Start-up feed from the boost bus to the VCC rail | R27 20 kOhm 3 W in series with R26 20 kOhm 3 W | VERIFIED |
| VCC reservoir electrolytic | C11, printed as 1000 uF | VERIFIED (as printed) |
| Bootstrap winding | L2, 4 turns on the boost choke, with C9 1 uF, C21 1 uF, CR8 and CR15 1N4148 (a capacitor-coupled charge-pump arrangement) | VERIFIED values; topology description is my reading |
| Series resistor into the VCC rail | R31 10 Ohm | VERIFIED |
| Bypass at pin 7 | C6 1 uF, C28 1 uF, C27 0.01 uF | VERIFIED |
| VCC zener and Schottky clamp | CR9 (printed 1N52468, i.e. the 16 V 1N5246B of Fig. 1), CR11 1N5818 | VERIFIED as printed |
| VEAO programming chain | R12 5.8 MOhm + R13 5.8 MOhm to the bus; R25 390 kOhm, C8 0.15 uF, C15 0.015 uF compensation; 7.0 V zener | VERIFIED |
| PWM sense | R10 0.75 Ohm 3 W, R11 150 Ohm, C10 2.2 nF filter to pin 6 | VERIFIED |
| VDC feedback | opto U3 collector via R32 100 Ohm to pin 5 | VERIFIED |

Notes:
- 40 kOhm from a 400 V bus is about 9.6 mA and about 3.7 W in the two resistors, which matches their 3 W rating. So in the datasheet example the bus feed is strong enough to run the IC, not just to start it. INFERENCE (my arithmetic).
- Mean Well boards use their own values. A PSP-500 schematic discussed in S7 has two start-up resistors R17, R18 from +380 V and a self-supply chain D36, R51, C45 feeding the IC through R52. REPORTED, S7. The PPQ-1003D values are not documented anywhere I found.
- The datasheet gives no formula for the VCC capacitor and no minimum value. VERIFIED (absence), S1.

## 6. What happens when the VCC capacitor fades or the start-up resistors drift high

All rows here are INFERENCE from the VERIFIED numbers of section 3; no manufacturer text describes this for the FAN4803.

1. Before turn-on the capacitor charges with (bus voltage / start-up resistance) minus the IC start-up current (0.2 mA typ, 0.4 mA max). If the resistors have drifted high, the net charging current shrinks: the delay before the first attempt grows, and if the feed falls below the start-up current plus leakage of the capacitor and of any zener, VCC never reaches 12 V.
2. At 12 V the IC starts drawing 2.5 to 4 mA plus the gate charge of two MOSFETs (PWM at 134 kHz in the -2). The start-up resistors cannot supply that on a high-value design, so the capacitor alone must carry the IC until the bootstrap winding delivers.
3. The usable window is the hysteresis: 2.9 V typ, 2.4 V worst case. The energy available is proportional to capacitance. A capacitor that has lost capacitance or gained ESR lets VCC dip to 9.1 V first; both outputs are forced low, the capacitor recharges, and the cycle repeats.
4. Visible result: output rails that rise, collapse and rise again (hiccup), possibly succeeding after a random number of tries. A logic load can latch up or miss its power-on reset on such a rail. Re-plugging the DC connector after the PSU has settled gives the load a clean, fast edge, and an ATX supply gives a monotonic rise with a power-good signal. This fits the reported symptom but is not proven.
5. Extra aggravation specific to this IC: because the PWM starts before the bus is boosted and has no internal soft start (section 4), the first tens of milliseconds are the heaviest for both the bus and the VCC reservoir.
6. A weak bootstrap path gives the same picture with a good capacitor: open or high series resistor, leaky diode, cracked 1 uF coupling capacitor, or a leaky zener on VCC.
7. If the main electrolytic on the bus is tired, the bus dips more during the un-boosted start, which lowers the bootstrap voltage at the worst moment.

## 7. Manufacturer hints that bear on troubleshooting (S1) - VERIFIED

- VCC must have a good ceramic bypass right at the pin; the datasheet says this twice.
- Ground quality is called critical.
- VEAO must reach 6 V before VCC reaches 12 V. A leaky compensation capacitor or zener on VEAO would break this. (The leaky-part consequence is INFERENCE.)
- Light-load PFC instability ends in repetitive VCC OVP trips unless the ISENSE offset network is present and intact.
- No troubleshooting section, fault table or known-failure list exists in the datasheet or in AN-42047.

## 8. Repair reports of FAN4803 supplies (all REPORTED)

| Unit | Symptom | What was found | Outcome | Source |
|---|---|---|---|---|
| Mean Well PSP-500-48 | With the bus resistors lifted and 15 V applied externally, pins 1 and 8 switch normally. On mains the PWM does not start properly: pin 1 gives very short pulses at long intervals, series lamp flashes, relay clicks in rhythm. | Power parts tested good; IC swapped for a known-good one in a socket with no change. Advice given: measure start-up resistors R17/R18 even if they look fine, then the self-supply chain D36, R51, C45, R52; another member concluded it starts but never changes over to self-supply. | Not reported | S7 |
| Mean Well PSP-500 (13.8 V versions), five units | Dead | One repairer says the controller IC had died in all five; he now fits turned-pin sockets. | Fixed by IC replacement | S7 |
| Mean Well, general remark | - | One member says he lately finds SMD capacitors in Mean Well units that have become resistive (leaky). | - | S7 |
| FSP300-601U (FAN4803 + WT7510) | One unit: standby only, main converter dead. VCC about 1.5 V. | VCC-to-GND resistance 168 Ohm on the bad board against 23 kOhm on the other; FAN4803 judged dead. Dried electrolytics in the standby supply were also replaced. | IC ordered; result not reported | S8 |
| Mean Well SP-100-24 | Dead | Pin 7 (VCC) read as shorted; owner had fitted a socket; a reply warns sockets can cause contact faults in PSUs. | Not reported | S10 |
| Mean Well AD-155C | No output; bulk capacitor charges; IC has supply; optos test good | Nothing identified. | Not reported | S9 |
| Mean Well LPP-100-48 | No output, transformer silent; more than 300 V on the bulk capacitor; secondary side proven good with an external supply | Nothing visible without login. | Unknown | S11 |

Reading of the set: the recurring suspects are (a) start-up resistors, (b) the changeover to self-supply, (c) a dead IC that loads VCC. None of the threads documents an intermittent-start fault traced to a named part.

## 9. Availability, replacements, counterfeits

| Claim | Label | Source |
|---|---|---|
| Digi-Key shows FAN4803CP2 (DIP-8) with Part Status "Obsolete" and states it is no longer manufactured; no substitute is suggested in the visible part of the page. | VERIFIED | S12 |
| Same status for FAN4803CS2 (SOIC-8). | VERIFIED | S13 |
| The ON-branded datasheet's distributor page lists the orderable number FAN4803CP2_NA3E220. | VERIFIED | S1 last page |
| A Fairchild discontinuance notice P318A (March 2013) is linked as a related document for FAN4803CP2_NA3E220; the page does not say the part is covered. | VERIFIED (link exists) / UNVERIFIED (coverage) | S14 |
| The onsemi product URL for FAN4803 now lands on the generic PFC-controller table. | VERIFIED | https://www.onsemi.com/products/power-management/ac-dc-power-conversion/power-factor-controllers/fan4803 |
| ML4803CP-2 is the same device under the earlier brand: same pinout, thresholds and frequencies; small differences in a few limits (section 1). Usable as a replacement. | INFERENCE from VERIFIED datasheet comparison | S1, S3 |
| Champion CM6803 says it is "designed to replace FAN4803", but it is not a drop-in: pinout is 1 GND, 2 ISENSE, 3 VEAO, 4 VFB, 5 DC ILIMIT, 6 VCC, 7 PFC OUT, 8 PWM OUT; SOP-8 only; 67 kHz for both stages; voltage-input error amplifier (2.5 V VFB) instead of the one-pin current sink; no internal zener. | VERIFIED | S6 |
| FAN4800 / ML4800 / CM6800 family parts are 16-pin and pin-compatible only among themselves. | UNVERIFIED (search snippet of the onsemi FAN4800AS datasheet) | https://www.onsemi.com/download/data-sheet/pdf/fan4801s-d.pdf |
| No pin-compatible second source for the FAN4803 -2 in DIP-8 was found. | VERIFIED (absence in my searches) | - |
| Parts are offered by brokers and marketplaces (eBay, MercadoLivre, Ariat, Conevo and similar). | UNVERIFIED (search snippets only) | - |
| No published counterfeit report specific to FAN4803 was found. With an obsolete part sold only through brokers the risk is real but undocumented. | VERIFIED (absence) + INFERENCE | - |
| Practical acceptance test for a bought IC, from datasheet numbers: on a bench supply with outputs unloaded it should draw about 0.2 mA below turn-on, switch on near 12 V, draw about 2.5 mA, switch off near 9.1 V, and show 67 kHz on pin 1 and 134 kHz on pin 8 for a -2. A remarked -1 would show 67 kHz on pin 8. | INFERENCE from S1 | S1 |

## 10. PPQ-1003 context that touches the controller (S16)

- Set-up time 800 ms and rise time 50 ms at full load; hold-up 18 ms typical. REPORTED via summarising fetch.
- Overload: 105 to 135 % of rated power, constant-current limiting with automatic recovery. Over-voltage: output shuts down and needs a mains re-power. REPORTED via summarising fetch.
- The extracted current ranges read CH1 0-15 A, CH2 2-15 A, CH3 0.2-3 A, CH4 0-1 A for the C and D models. If correct, the 5 V rail has a 2 A minimum load and the 12 V rail 0.2 A. UNVERIFIED: the extraction was garbled; check the PDF by eye. This matters because a scanner in its first second may load the 5 V rail below the minimum, which worsens cross-regulation of the other rails in a single-loop quad supply (the last clause is INFERENCE).

## 11. Symptom -> likely part -> how to check

Safety: the primary side sits at about 380 V and stays charged after unplugging. Use an isolation transformer or a differential probe for any scope work on the primary; discharge the bus capacitor before resistance measurements. Thresholds below are the S1 figures.

| Symptom | Likely part | Multimeter check | Oscilloscope check |
|---|---|---|---|
| Rails come up in bursts or after a delay at mains-on; load boots only after DC re-plug | VCC reservoir electrolytic (low capacitance / high ESR) | Measure capacitance and ESR out of circuit; compare with the printed value. DC volts on pin 7 while running should sit between the 12 V turn-on and the 15.5 V OVP minimum. | Pin 7 at mains-on, single shot, 100 to 500 ms/div: a sawtooth between about 12 V and 9 V means hiccup. Healthy: one rise to 12 V, a shallow dip, then a steady level. |
| Long or variable delay before anything happens; sometimes never starts | Start-up resistors from the bus drifted high or open | Discharge bus, lift one end, measure each resistor against its colour code. High-value, high-voltage resistors read correct in-circuit only by luck. | Pin 7 ramp slope at mains-on: compare with the slope expected from R and C; a ramp that flattens below 12 V means the feed barely exceeds the start-up current. |
| Starts, runs a fraction of a second, drops out, repeats, even with a new VCC capacitor | Bootstrap path: winding series resistor, rectifier diodes, coupling capacitors | Diode test both rectifiers; ohms on the series resistor; capacitance of the coupling capacitors; continuity of the auxiliary winding. | Winding node during a start attempt: bursts of 67 kHz should be present; pin 7 should be lifted by them. No lift = bootstrap path open. |
| VCC stuck low (1 to 2 V) with start-up resistors good | IC shorted on VCC, leaky VCC zener, or leaky ceramic on pin 7 | Power off: ohms pin 7 to pin 2. One report had 168 Ohm on a dead IC against 23 kOhm on a good board (S8). Lift the zener and the ceramics one at a time. | Not needed. |
| Rails rise but with a step, overshoot or sag in the first 50 to 100 ms | PWM starting on the un-boosted bus without soft start; tired bulk capacitor; secondary soft-start capacitor | Capacitance/ESR of the bulk capacitor and of the secondary soft-start capacitor near the TL431/opto. | Two channels: 5 V (or 3.3 V) rail and bus voltage (differential probe) at mains-on. Look for non-monotonic rise on the rail while the bus is still climbing from line peak to about 380 V. |
| PFC never boosts (bus stays at line peak) but the outputs work at light load | VEAO network: open programming resistor chain, leaky compensation capacitor or zener; PFC MOSFET gate path | Chain resistors out of circuit; DC on pin 4 running should be near 5 V (range 4 to 6 V). Pin 4 stuck above 6.5 V = PFC held off. | Pin 1: 67 kHz pulses present or not. |
| Bus pumps up and down at light load; ticking | ISENSE offset network or VCC OVP cycling | DC on pin 7 wandering up to about 16 V. | Pin 7 touching 16 V repeatedly while pin 1 pulses stop and resume. |
| Output collapses under load, fine when light | PWM sense resistor gone high, filter on pin 6, or opto/VDC | Ohms of the primary sense resistor (sub-ohm, use 4-wire or compare with a known part). | Pin 6 ramp peak reaching 1.5 V = cycle-by-cycle limit active. Pin 5 level shows what the loop is asking for. |
| Wrong replacement IC fitted (-1 in place of -2) | Controller version | - | Pin 8 frequency: about 134 kHz for a -2, about 67 kHz for a -1. Pin 1 is about 67 kHz for both. |
| Everything on the primary looks right, load still fails on first power-up | Minimum load or sequencing of the multi-output secondary, not the controller | Rail voltages with the real load at idle against a dummy load on 5 V. | All four rails at mains-on on one screen: order, rise time, overshoot. |

Order of work suggested by the above: scope pin 7 and one logic rail at mains-on first; that single capture separates "controller hiccup" from "clean start but bad rail shape".

## 12. Not found

- No Fairchild/onsemi application note or reference design dedicated to the FAN4803, and no Micro Linear application note or evaluation-kit guide for the ML4803. AN-42047 only uses the FAN4803 as an example of input-current-shaping PFC; AN-8027 is for the FAN480X 16-pin family.
- No manufacturer statement on VCC capacitor sizing, minimum capacitance, bleed-resistor value or allowed tolerance, other than the values in Fig. 12.
- No description of the "brownout protection" claimed in the feature list.
- No datasheet text on PWM soft start; the absence is consistent with Champion's list of additions, but Fairchild never states "there is none".
- Only one FAN4803 revision could be dated (REV. 1.2.3, 11/2/04). The second Mouser copy and the RS ML4803 copy were read as text without footers; I could not establish their revision numbers or list a revision history.
- The complete Micro Linear ML4803 datasheet (13 pages, February 1999) was read only in part (page 8) from the page-image site; the RS copy was read in full as text.
- No schematic of the PPQ-1003D or of any PPQ/PQ model; no start-up resistor or VCC capacitor designators or values for this board.
- No repair report of a PPQ-1003, and no report anywhere that traces an intermittent-start FAN4803 supply to a confirmed part.
- No documented counterfeit FAN4803 case; no manufacturer counterfeit advisory for this part.
- No pin-compatible replacement other than the ML4803 itself.
- Lifecycle: no dated end-of-life notice confirmed for FAN4803CP-2; only the distributor status "Obsolete".
- Pages that could not be read: manualmachine.com (bot check), pdf.elecfans.com (WAF), endless-sphere "repairing meanwell power supplies" (access denied), whirlpool.net.au thread mentioning FAN4803-CP1 (robots), tw-meanwell.com FAQ (unreachable), electronics.stackexchange question 652964 with a FAN4803 supply schematic (blocked), page 2 and all replies of the mydigit.cn thread (login).
- Direct PDF download by curl is blocked by the workspace proxy; PDFs were obtained through the scraping tool instead.

## 13. Search log (more than 30 queries)

English: FAN4803 datasheet; ML4803 datasheet; FAN4803/ML4803 application note and reference design; -1 vs -2 difference; FAN4803 repair not starting VCC capacitor; ML4803 evaluation board; CM6803 pin compatible; FAN4803/ML4803 forum start-up resistor; Mean Well PPQ-1003D repair; "FAN4803" no start / intermittent; "ML4803" start-up problem forum; onsemi FAN4803CP-2 obsolete; FAN4803 counterfeit / fake; ML4803 evaluation kit; StackExchange FAN4803; PPQ-1003 specification; Mean Well FAN4803 start-up resistors hiccup; FAN4803 equivalent / pin compatible; site:badcaps.net FAN4803; FAN4803 lifecycle Digi-Key/Mouser; FAN4803 end of life PCN; ML4803/FAN4803 bleed resistor bootstrap; bootstrap start-up UVLO capacitor sizing; FAN4803 PWM starts before PFC; Digi-Key FAN4803CP-2 status; Mean Well intermittent start start-up resistor.
Russian: "FAN4803 ремонт блок питания не запускается"; "FAN4803 БП ремонт не стартует / дежурка"; ML4803/FAN4803 Mean Well запуск резисторы.
Chinese: "FAN4803 电源 不启动 维修 启动电阻 VCC 电容"; "FAN4803 维修 电源 无输出 / 不起振 / 打嗝"; "明纬 电源 FAN4803 启动电阻 变值".
German: "FAN4803 Netzteil Reparatur startet nicht". Portuguese: "FAN4803 fonte chaveada não liga conserto". Polish: "FAN4803 zasilacz naprawa nie startuje".
