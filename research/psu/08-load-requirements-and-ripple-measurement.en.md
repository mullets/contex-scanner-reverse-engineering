# 08 - What the load needs from the supply, and how to measure ripple correctly

Versão em português (principal): [08-load-requirements-and-ripple-measurement.md](08-load-requirements-and-ripple-measurement.md)

## Resumo (pt-BR)

- Os dois FPGAs Altera têm a mesma exigência de partida nas folhas de dados: VCC deve subir de forma **monotônica** e em **no máximo 100 ms**; a ordem entre VCCINT e VCCIO é livre. A PPQ-1003 declara 50 ms de subida (dentro do limite), mas a monotonicidade só o osciloscópio confirma.
- Se o VCC "começa a falhar", o FPGA para, segura nSTATUS em nível baixo e **precisa ser reconfigurado**; em esquema passivo quem reinicia a configuração é o host. Sem watchdog, isso explica um travamento permanente — é hipótese a testar, não conclusão.
- O 386EX (EXTC) exige 4,5–5,5 V e RESET alto por pelo menos 16 ciclos de CLK2; o datasheet **não diz** o que acontece com VCC abaixo de 4,5 V sem reset.
- Supervisores de 5 V classe "L" disparam entre 4,50 e 4,75 V (em temperatura); um trilho de 4,65 V cai **dentro** dessa faixa, 4,95 V não. Transientes curtos (cerca de 20 µs, 100 mV abaixo do limiar) não geram reset.
- A flash Am29LV bloqueia escrita abaixo de VLKO (2,3–2,5 V na folha lida) e ignora pulsos menores que 5 ns (típico).
- O MIC29302 precisa de enable ≥ 2,4 V, carga mínima de 7 mA e tem queda de centenas de mV; alimentado por 3,3 V ou 5 V há folga para 1,8 V.
- Método da própria Mean Well: 20 MHz de banda, par trançado de 12" terminado com 0,1 µF + 47 µF em paralelo. Limites: PPQ-1003D 100 mVp-p (3,3 V e 5 V) e 150 mVp-p (12 V e 24 V); ATX 50/50/120 mVp-p.
- Atenção: a faixa de corrente do canal de 5 V da PPQ-1003D começa em 2 A (carga mínima) — conferir o consumo real da placa.
- No fim há uma tabela de critérios passa/falha para a bancada.

## How to read this file

- **VERIFIED** = the statement was read on the fetched page/PDF named beside it. Reading was done through a text-extraction fetch tool, so page numbers are those the extraction reported (may be off by one) and a few table columns were ambiguous; those cases are flagged.
- **UNVERIFIED** = not read in a fetched source (general engineering knowledge or inference). Treat as a hypothesis.
- **DERIVED** = my arithmetic on VERIFIED numbers.
- Nothing here claims ripple is the cause of the fault. Section 8 gives test criteria.
- Not researched (gap): Altera MAX CPLD power-up, SRAM data-retention limits, the exact Am29LV part on the board, the exact supervisor part numbers.

## 1. Altera FPGAs: power-up requirements

### 1.1 APEX 20KE (EP20K200E)

Source A1: *APEX 20K Programmable Logic Device Family Data Sheet*, ver. 4.0, August 2001 (A-DS-APEX20K-04.0) - https://edg.uchicago.edu/~tang/capmap/apex.pdf

| Item | Finding | Where | Status |
|---|---|---|---|
| VCCINT (1.8 V core) | 1.71 V to 1.89 V recommended | Table 32, pp. 66-67 | VERIFIED |
| VCCIO | 3.00-3.60 V (3.3 V operation), 2.375-2.625 V (2.5 V), 1.71-1.89 V (1.8 V) | Table 32 | VERIFIED |
| Absolute maximum | VCCINT -0.5 to 2.5 V; VCCIO -0.5 to 4.6 V | Table 31, p. 66 | VERIFIED |
| Ramp | Rise time limited to 100 ms at most, and the rise has to be monotonic | Note (4), p. 68 (same note on p. 62 for 2.5 V APEX 20K) | VERIFIED |
| Sequencing | Any power-up sequence is tolerated by design | "Power Sequencing & Hot Socketing", p. 45 | VERIFIED |
| Driven pins before power | All pins (dedicated inputs, clock, I/O, JTAG) may be driven before VCCINT and VCCIO are up | Note (5), p. 68 | VERIFIED |
| Hot socketing | APEX 20KE is not damaged, but its I/O pins will drive out | p. 45 | VERIFIED |
| I/O during power-up | I/O pins are tri-stated during power-up and before/during configuration; pulled to VCCIO before and during configuration | pp. 113-114 | VERIFIED |
| 5 V tolerance | 20KE needs an external resistor to be 5.0 V tolerant; inputs are 1.8/2.5/3.3 V tolerant | p. 47 | VERIFIED |
| Consequence of a non-monotonic or too-slow ramp | The data sheet gives the requirement only; it does not describe the failure mode | - | UNVERIFIED (expected: unreliable POR / failed configuration) |

A dedicated POR section with trip voltages was not found in this data sheet (VERIFIED absence in the text read).

### 1.2 FLEX 6000 (EPF6016A)

Source A2: *FLEX 6000 Programmable Logic Device Family Data Sheet*, ver. 4.02, November 1999 (A-DS-F6000-04.02) - https://flex.phys.tohoku.ac.jp/riron/vhdl/up1/altera/ds/dsf6k.pdf

| Item | Finding | Where | Status |
|---|---|---|---|
| VCCINT, 3.3 V devices | 3.00 V to 3.60 V | Table 16, p. 35 | VERIFIED |
| VCCIO | 3.00-3.60 V (3.3 V operation) or 2.30-2.70 V (2.5 V) | Table 16 | VERIFIED |
| Absolute maximum VCC | -0.5 to 4.6 V | Table 15, p. 35 | VERIFIED |
| Ramp | 100 ms ceiling on rise time, monotonic rise mandatory | footnote, p. 36 | VERIFIED |
| Sequencing | VCCIO and VCCINT planes may come up in either order | p. 29 | VERIFIED |
| Signals before power | 3.3 V FLEX 6000 parts accept driven signals before and during power-up without damage, and do not drive out during power-up | p. 29 | VERIFIED |
| 5 V interface | 3.3 V FLEX 6000A can interface with 2.5/3.3/5.0 V systems (MultiVolt; not on 100-pin TQFP or FineLine BGA) | pp. 28-29 | VERIFIED |
| Reconfiguration time | Whole reconfiguration takes under 100 ms | p. 53 | VERIFIED |

Quote (A2, p. 36): "Maximum VCC rise time is 100 ms. VCC must rise monotonically."

### 1.3 Configuration start, errors and brown-out (both families)

Source A3: Altera *AN 116: Configuring APEX 20K, FLEX 10K & FLEX 6000 Devices*, ver. 1.02, December 1999 - https://edg.uchicago.edu/cdf/svt/hf/ds/an116.pdf

| Item | Finding | Where | Status |
|---|---|---|---|
| nSTATUS at power-up | The FPGA pulls nSTATUS low right after power-up and lets go within 5 us (once VCC reaches its minimum) | p. 59; Fig. 13 note p. 26 | VERIFIED |
| Configuration-device POR | An Altera configuration device adds up to 200 ms of POR delay, holding its OE (wired to nSTATUS) low so the supply can settle | p. 8 | VERIFIED |
| nCONFIG | Low level resets the FPGA; the rising edge starts configuration | p. 59 | VERIFIED |
| nCONFIG low pulse (tCFG) | 8 us (APEX 20K), 2 us (FLEX 6000) | Tables 10, 11, 14, pp. 27, 38 | VERIFIED |
| nSTATUS low pulse (tSTATUS) | 10-40 us (APEX 20K); 1 us (FLEX 6000 PS), 2.5 us (PSA) | same | VERIFIED |
| CONF_DONE high to user mode (tCD2UM) | 2-8 us (APEX 20K); 0.6-2 us (FLEX 6000 PS) | same | VERIFIED |
| Pull-ups | nSTATUS and CONF_DONE each need 1 kohm to VCC | p. 59 | VERIFIED |
| Error during configuration | CRC is checked per frame; on mismatch configuration halts and nSTATUS is pulled and held low | p. 68; p. 59 | VERIFIED |
| Recovery from error | With auto-restart off, the external system has to watch nSTATUS and pulse nCONFIG low; a microprocessor host can do the same | pp. 8, 23 | VERIFIED |
| Brown-out in user mode | When VCC begins to fail the FPGA stops operating and signals it by holding nSTATUS low; it must be reconfigured before working again | p. 69 | VERIFIED |
| Who restarts after brown-out | Active schemes with nCONFIG tied to VCC restart on their own when VCC recovers; in passive schemes the host has to start reconfiguration | p. 69 | VERIFIED |
| VCC ramp limits | AN 116 itself gives no ramp time limit (that is in the data sheets) | - | VERIFIED absence |

Related: Intel *Enhanced Configuration (EPC) Devices Datasheet*, Power-On Reset section - https://www.intel.com/content/www/us/en/docs/programmable/683253/current/power-on-reset.html - POR time equals VCC ramp time plus a programmable counter (100 ms default, 2 ms optional via PORSEL); the device re-enters reset if VCC falls below the minimum operating condition or the FPGA drives nSTATUS low (VERIFIED; only relevant if the board uses an EPC device, which is unknown).

**Bench implication (inference):** if the 386EX itself loads the FPGAs (passive scheme) and the CPU is hung, nobody pulses nCONFIG, so a single bad power-up stays bad. nSTATUS and CONF_DONE are therefore the most informative logic points to probe in the "dead" state. UNVERIFIED for this board: the configuration scheme is not known.

## 2. Intel386 EX: reset and VCC

Source I1: *Intel386 EX Embedded Microprocessor* datasheet, order no. 272420-007, October 1998 - https://people.ece.ubc.ca/~edc/379.fall98/pdf/27242007.pdf
Source I2: *Intel386 EX Embedded Microprocessor User's Manual*, section 8.4 - https://www.manualsdir.com/manuals/127325/intel-386.html?page=192 and ...?page=193 (third-party mirror)

| Item | Finding | Where | Status |
|---|---|---|---|
| VCC, 5 V part (EXTC, 25/33 MHz) | 4.5 V to 5.5 V | I1 p. 1; Table 7 p. 27 | VERIFIED |
| Absolute maximum | Supply -0.5 to 6.5 V; other pins -0.5 V to VCC + 0.5 V | I1 p. 27 | VERIFIED |
| RESET input type | Schmitt-triggered (type ST) | I1 Tables 3-4, pp. 12, 16 | VERIFIED |
| RESET setup / hold vs CLK2 (5 V, 25 MHz) | t25 = 5 ns setup, t26 = 3 ns hold | I1 Table 11, p. 33 | VERIFIED |
| CLK2 at 25 MHz | Period 20 ns; high/low time 7 ns; rise/fall 7 ns max | I1 Table 11, p. 32 | VERIFIED |
| Minimum RESET duration | High for 16 CLK2 cycles or more | I2 section 8.4.1, p. 8-11 | VERIFIED |
| Same, in time | 16 x 20 ns = 320 ns | - | DERIVED |
| Synchronous reset | Not needed by the CPU itself; a two-flip-flop synchroniser (Fig. 8-8) is suggested for other logic | I2 pp. 8-11, 8-12 | VERIFIED |
| Self-test trap | BUSY# sampled low at the falling edge of RESET starts the built-in self test (RESET high 80 CLK2 cycles; about 2^20 clock cycles long) | I1 p. 13; I2 section 8.4.2.1 | VERIFIED |
| JTAG | The JTAG unit must be reset before normal operation; Intel suggests inverted RESET to TRST# | I2 section 8.4.2.2 | VERIFIED |
| RESET relative to VCC/CLK2 stable at power-up | Neither page read states a time | - | VERIFIED absence on pages read; UNVERIFIED elsewhere in the manual |
| Behaviour with VCC below 4.5 V and no reset | Not addressed by the datasheet | - | VERIFIED absence (operation is simply not guaranteed) |

Quote (I2, 8.4.1): "The RESET input must remain high for at least 16 CLK2 cycles"

Points worth checking on the board (inference): a floating or noisy BUSY# at reset release sends the CPU into a long self test; a TRST# that is not asserted at power-up leaves the JTAG unit undefined.

## 3. AMD Am29LV flash: VCC lockout

Source F1: AMD *Am29LV400B* data sheet, publication 21523 Rev. C, January 1999 - https://docs.rs-online.com/c124/0900766b8002c34d.pdf (same Am29LVxxxB family; the board's exact part is unknown)
Source F2 (5 V contrast only): AMD/Spansion *Am29F160D* data sheet, Rev. D Amendment 5, May 2006 - https://docs.rs-online.com/f0d4/0900766b808c64fd.pdf

| Item | Am29LV400B (3 V) | Am29F160D (5 V) | Status |
|---|---|---|---|
| VCC range | 2.7-3.6 V full, 3.0-3.6 V regulated (p. 22) | 4.5-5.5 V or 4.75-5.25 V (p. 27) | VERIFIED |
| VLKO lock-out | Row reads 2.3 and 2.5 V (p. 24); min/max column assignment was not clear in the extraction | 3.2 V min, 4.2 V max (pp. 28-29) | VERIFIED (column caveat on LV) |
| Low-VCC write inhibit | Below VLKO no write cycle is accepted (p. 13) | same (p. 18) | VERIFIED |
| Glitch protection | Pulses shorter than 5 ns (typical) on OE#, CE# or WE# start no write | same | VERIFIED |
| Logical inhibit | Any one of OE# low, CE# high or WE# high blocks writes | same | VERIFIED |
| Power-up write inhibit | With WE# = CE# = low and OE# = high during power-up, no command is taken on the WE# rising edge | same | VERIFIED |
| tVCS (VCC setup) | 50 us min (p. 30) | 50 us min (p. 34) | VERIFIED |
| RESET# | tRP 500 ns min; tRH 50 ns min; tREADY 20 us max during embedded algorithms (p. 28) | same values (p. 32) | VERIFIED |

Reading: between VLKO and the minimum operating VCC the device still accepts commands, and a write needs the multi-byte unlock sequence, so a spurious program during brown-out requires a CPU running wild with valid bus cycles rather than mere noise. That last sentence is UNVERIFIED inference; a corrupted flash would give a permanent, not intermittent, fault.

## 4. 5 V reset supervisors (unknown SOT-23 parts)

| Family (source) | 5 V thresholds | Timeout | Other | Status |
|---|---|---|---|---|
| MAX803/809/810, Maxim 19-0344 Rev. 11 - https://cdn.sparkfun.com/assets/e/e/e/f/e/MAX809_Datasheet.pdf | L: 4.56/4.63/4.70 V; M: 4.31/4.38/4.45 V; J: 3.93/4.00/4.06 V (25 C) | 140/240/560 ms (SOT23, -40 to 85 C) | VCC-to-reset delay 20 us typ; output valid down to VCC = 1 V | VERIFIED |
| LM809/810, TI SNVS052E - https://www.ti.com/document-viewer/LM809/datasheet/specifications | Same 25 C values; over -40 to 85 C: L 4.50-4.75 V, M 4.25-4.50 V, J 3.89-4.10 V | 140/240/560 ms | 20 us typ delay; valid from 1.0 V (0-70 C) | VERIFIED |
| ADM803/809/810, ADI Rev. C - https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20(converters)/ADM809%20IC%20(AD).pdf | Same L/M/J values and temperature limits | 140/240/460 ms | SOT-23 brand codes: ADM809 "9LXX/9MXX/9JXX...", ADM810 "ALXX/AMXX/AJXX..." | VERIFIED |
| TPS3809I50, TI SLVS228D - https://ti.com/lit/gpn/TPS3809 | 4.45/4.55/4.65 V, 60 mV hysteresis | 120/200/280 ms | Defined reset from 1.1 V; VDD pulse of 10 us is the stated timing requirement | VERIFIED |
| MIC811/812, Micrel Feb. 2005 (SOT-143, with manual reset) - https://www.mouser.com/datasheet/2/268/mic811-812-1180968.pdf | L 4.50/4.63/4.75 V; M 4.25/4.38/4.50 V; J 3.89/4.00/4.10 V | 140/240/560 ms | Valid down to 1.4 V (0-70 C) | VERIFIED |

Glitch immunity: Maxim states that a dip reaching 100 mV under the threshold for 20 us or less produces no reset pulse (p. 5, VERIFIED). Micrel gives about 125 mV for 50 us or less on 5 V parts (VERIFIED).

What this means for 4.95 V versus 4.65 V (DERIVED from the tables):

- 4.95 V sits at least 200 mV above the worst-case L threshold (4.75 V) and 300 mV above the TPS3809I50 maximum (4.65 V): reset releases cleanly.
- 4.65 V lies inside the L-class window (4.50-4.75 V) and at the top edge of the TPS3809I50 window: depending on the individual part, reset may never release, may release late, or may chatter with ripple. With an M-class part (max 4.50 V) 4.65 V leaves only 150 mV of margin, less than a 100 mVp-p ripple allowance plus load dips.
- Supervisors deliberately ignore dips in the tens-of-microseconds range, so a rail can momentarily fall under 4.5 V (the CPU limit) without any reset being generated. Whether that upsets the CPU is not documented (section 2).
- The supervisor timeout (minimum 120-140 ms) starts when its own rail crosses the threshold. If the supervisor watches 5 V while 3.3 V or the 1.8 V core arrives later, reset can end before the FPGAs are powered. UNVERIFIED for this board; measurable (section 8).

## 5. MIC29302 (1.8 V core regulator)

Source M1: Micrel *MIC29150/29300/29500/29750 High-Current Low-Dropout Regulators*, M9999-110205 (Nov. 2005) - https://www.farnell.com/datasheets/94451.pdf

| Item | Finding | Where | Status |
|---|---|---|---|
| Part | MIC29302 = 3 A adjustable, 5 pins (Enable, In, Gnd, Out, Adjust) | pp. 1-2 | VERIFIED |
| Reference | 1.240 V typ (1.228-1.252 V; 1.215-1.265 V over temperature); VOUT = 1.240 V x (1 + R1/R2) | pp. 4-5 | VERIFIED |
| Dropout (MIC29300 class) | 80 / 250 / 370 mV at 100 mA / 1.5 A / 3 A; the extraction did not separate typ from max | p. 3 | VERIFIED (typ/max caveat) |
| Dropout definition | Input-output difference at which VOUT has fallen to 99 % of nominal | Note 3, p. 4 | VERIFIED |
| Minimum load | 7 mA | p. 15 | VERIFIED |
| Minimum output capacitor | 10 uF at full load | p. 14 | VERIFIED |
| Enable | Off at 0.8 V or less, on at 2.4 V or more (TTL/CMOS compatible); about 20 uA needed to enable | pp. 4, 15 | VERIFIED (column order ambiguous, standard reading) |
| Input | Up to 26 V operating | p. 3 | VERIFIED |
| Current limit | 4.5 A / 5.0 A at VOUT = 0 V; linear (constant current) limiting | pp. 3, 14 | VERIFIED |
| Start-up time / soft start | No figure given in this data sheet | - | VERIFIED absence |

Reading (DERIVED): for 1.8 V out, an input of roughly 2.2-2.4 V already clears dropout, so fed from 3.3 V or 5 V the regulator tracks its input early in the ramp. The 1.8 V rail's monotonicity is then inherited from the input rail and from the enable pin: if enable is driven by a slow or noisy node crossing 0.8-2.4 V, the core rail can step or restart. Check where the enable pin goes.

## 6. What the PSU promises, and the ATX reference

### 6.1 Mean Well PPQ-1003D

Source P1: Mean Well *PPQ-1003 series* spec, file PPQ-1003-SPEC 2017-07-14 - https://www.meanwell.com/Upload/PDF/PPQ-1003/PPQ-1003-SPEC.PDF (also https://media.onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf)
Source P2: same series, file PPQ-1003-SPEC 2012-02-21 (notes legible) - https://dtsheet.com/model/3045834

| Channel | Rated | Current range | Ripple and noise (max) | Tolerance |
|---|---|---|---|---|
| CH1 3.3 V | 10 A | 0-15 A | 100 mVp-p | +/-3.0 % |
| CH2 5 V | 10 A | 2-15 A | 100 mVp-p | +/-3.0 % |
| CH3 12 V | 2 A | 0.2-3 A | 150 mVp-p | +7.0 %, -2.0 % |
| CH4 24 V | 0.3 A | 0-1 A | 150 mVp-p | +/-6.0 % |

Status: VERIFIED on P1, with the caveat that the current ranges were mapped to channels by position in the extracted row. Line/load regulation rows were not reliably assignable (UNVERIFIED).

- Set-up time 800 ms, rise time 50 ms, hold-up 18 ms typ at full load (P1, VERIFIED). 50 ms is inside Altera's 100 ms limit; the sheet says nothing about monotonicity or about the order in which the four outputs rise (VERIFIED absence).
- Tolerance includes set-up tolerance, line regulation and load regulation (P2 note 3, VERIFIED). DERIVED: 5 V +/-3 % = 4.85-5.15 V; 3.3 V +/-3 % = 3.20-3.40 V. A 5 V rail at 4.65 V is outside the PSU's own specification even though it is above the 386EX minimum.
- Minimum load: the 5 V range starts at 2 A and the 12 V range at 0.2 A (P1, VERIFIED with the mapping caveat). Below these currents the stated regulation and ripple are not promised. An ATX supply has different cross-regulation behaviour, so this is one concrete, non-ripple difference between the two supplies to check.
- Overload: 105-135 % of rated power, constant-current limiting with auto-recovery; over-voltage: shuts down, re-power to recover (P1, VERIFIED).

### 6.2 Mean Well's stated ripple test method

Quote (P2, note 2): "measured at 20MHz of bandwidth by using a 12\" twisted pair-wire"

The note continues that the pair is terminated with 0.1 uF and 47 uF capacitors in parallel (P2, VERIFIED). The same wording appears on the older PPQ-100 sheet dated 2003-03-21 (https://www.dessy.ru/include/images/ware/pdf/p/ppq100.pdf, VERIFIED) and on a 2024 Mean Well sheet for another series (https://docs.rs-online.com/8f01/A700000014454262.pdf, VERIFIED), so it is Mean Well's standing method. A Mean Well FAQ page describing the probe arrangement was searched for and not found (UNVERIFIED whether one exists).

### 6.3 ATX reference values

Source X1: Intel *ATX12V Power Supply Design Guide*, version 2.0 (mirror) - https://www.manualsdir.com/manuals/128310/intel-atx12v.html?page=19 , ?page=20 , ?page=22 , ?page=25

| Item | Value | Where | Status |
|---|---|---|---|
| Ripple and noise limits | +12V1 120 mVp-p; +12V2 200; +5 V 50; +3.3 V 50; -12 V 120; +5 VSB 50 | Table 10 | VERIFIED |
| Band | Periodic or random signals from 10 Hz to 20 MHz; 20 MHz oscilloscope | section 3.2.6 | VERIFIED |
| Test capacitors | 0.1 uF ceramic disc plus 10 uF electrolytic at the connector, to imitate system loading | section 3.2.6 | VERIFIED |
| Probe | Differential set-up (Tektronix P6046 or equivalent); load isolated from PSU ground | Fig. 5 | VERIFIED |
| Rise time | 0.1 ms to 20 ms from 10 % or less to regulation | section 3.3.5 | VERIFIED |
| Ramp shape | Smooth, continuous, positive slope between 10 % and 90 % | section 3.3.5 | VERIFIED |
| Sequencing | +12 V and +5 V never below +3.3 V; +3.3 V in regulation within 20 ms of them | section 3.2.10 | VERIFIED |
| Turn-on overshoot | Under 10 % above nominal; no opposite polarity | section 3.3.6 | VERIFIED |
| DC regulation (+/-5 %) | Section 3.2.1 was not on the pages read | - | UNVERIFIED |

Comparison (DERIVED): an ATX supply is required to ramp in 20 ms or less with a positive slope and with defined 5 V / 3.3 V ordering, and to stay within 50 mVp-p on the logic rails. The PPQ-1003 promises 50 ms rise, 100 mVp-p, no ramp-shape or ordering guarantee and has a 5 V minimum load. Ripple amplitude is thus only one of at least four differences between the two supplies: ramp time, ramp shape, rail ordering, minimum load / DC level.

## 7. Measuring ripple and noise correctly

Sources:
- R1: Analog Devices AN-1144, *Measuring Output Ripple and Switching Transients in Switching Regulators* (A. Limjoco) - https://www.analog.com/en/resources/app-notes/an-1144.html
- R2: A. Limjoco, *Understanding Switching Regulator Output Artifacts...*, Analog Dialogue 48-03, Aug. 2014 - https://www.analog.com/en/resources/analog-dialogue/articles/understanding-switching-reg-output-artifacts.html
- R3: SL Power / Advanced Energy, *Output Noise Measurement for Switch Mode Power Supplies* (2014) - https://www.advancedenergy.com/getmedia/defb27fb-b0ac-41a5-8895-eb8642ec9ef6/output_noise_measurement.pdf
- R4: TDK-Lambda Americas, *Ripple & Noise Specs and Measurements*, 21 Nov. 2008 - https://www.us.lambda.tdk.com/resources/blogs/20081121.html
- R5: TDK FAQ, *How do I measure the output ripple and noise?* - https://product.tdk.com/en/contact/faq/power-supplies-0045.html
- R6: Teledyne LeCroy, *How to Test Noisy Power Supply Outputs*, 19 Jul. 2021 - https://blog.teledynelecroy.com/2021/07/how-to-test-noisy-power-supply-outputs.html
- R7: Tektronix, *Probing Techniques for Accurate Voltage Measurements on Power Supplies with Oscilloscopes* - https://www.tek.com.cn/document/application-note/probing-techniques-accurate-voltage-measurements-power-supplies-oscillosco
- R8: Bel (R. Stull), *How to Measure Ripple and Transient in Power Supplies*, 23 Apr. 2019 - https://www.belfuse.com/resource-library/blog/how-to-measure-ripple-and-transient-in-power-supplies
- R9: TI SSZTB25 (G. Lakkas), *How to Measure Ripple for Better Design Outcomes*, Jul. 2016 - https://ti.com/lit/pdf/ssztb25

### 7.1 Definitions

- Ripple: the AC residue at the converter's switching frequency and its harmonics (R1, R2, R3, R4 - VERIFIED).
- Noise / switching transients / spikes: short MHz-range bursts at the switching edges, with less energy but higher frequency content; their measured amplitude depends strongly on the probing set-up (R1, R2, R3 - VERIFIED).
- A data sheet gives a single peak-to-peak number covering both, valid only under its own test conditions (R4, R8 - VERIFIED).

### 7.2 Set-up rules

| Rule | Detail | Source | Status |
|---|---|---|---|
| Bandwidth limit 20 MHz | Matches Mean Well and ATX conditions; removes HF content so that the ripple remains | P2, X1, R1, R3, R8 | VERIFIED |
| Capacitors at the measuring point | 0.1 uF ceramic + 47 uF (Mean Well; also R3 for supplies with a long output cable) or + 10 uF (ATX; R3 for internal supplies, R8); voltage rating above the rail | P2, X1, R3, R8 | VERIFIED |
| No ground clip lead | The large probe loop is named as the biggest error; it acts as an antenna and inflates spikes | R3, R1, R8, R9, R7 | VERIFIED |
| Tip-and-barrel / ground spring | Remove hook and clip, touch the barrel (or a short bare-wire coil on the ground ring) right next to the tip, directly across the output capacitor | R1, R3, R4, R8 | VERIFIED |
| 50 ohm coax method | End-terminated 50 ohm coax soldered across the output capacitor with very short leads and a DC-blocking capacitor; called the best method by ADI | R1, R2 | VERIFIED |
| JEITA RC-9131 variant | 50 ohm coax up to 1.5 m, terminated at the scope by 50 ohm in series with 4700 pF; 22 uF electrolytic + 0.47 uF film at the point (TDK-Lambda uses 100 MHz bandwidth for its own specs) | R4, R5 | VERIFIED |
| Direct 50 ohm scope input | Limited to 5 V and loads the rail heavily (about 66 mA on 3.3 V); use the DC block instead | R6 | VERIFIED |
| 1x versus 10x | A 10x probe attenuates the signal 20 dB but not the scope noise; 1x (bandwidth around 15 MHz) or coax is preferred for millivolt ripple | R1, R6, R7 | VERIFIED |
| AC coupling | Keeps the trace on screen at high sensitivity but hides the DC level and slow drift; take a second DC-coupled acquisition, or use offset | R3, R6, R7 | VERIFIED |
| Test load | Use the specified load and input; a noisy system load feeds its own noise back | R4, R8 | VERIFIED |
| Ground loops | If needed isolate the scope/AC path; ATX uses a differential probe with load isolated from PSU ground | R4, X1 | VERIFIED |
| Measure at the regulation point for DC level | Cable drop adds an offset between load states | R8 | VERIFIED |

Two measurements answer two different questions (inference): the Mean Well method at the PSU connector tells whether the **PSU meets its own specification**; a tip-and-barrel measurement across a decoupling capacitor next to the CPU/FPGA tells what the **load actually sees**. Do both, and do not add the 0.1 uF + 47 uF for the second one.

### 7.3 Separating the three components

| Component | How to isolate it | What it points to | Status |
|---|---|---|---|
| Switching-frequency ripple (tens to hundreds of kHz) | 20 MHz limit, timebase of a few us/div, trigger on the ripple; triangular or sawtooth shape | Output filter: ripple grows with capacitor ESR and with loss of capacitance | Cause VERIFIED (R1: ESR and capacitance enter the ripple equation); "aged electrolytic = higher ESR" is UNVERIFIED general knowledge |
| HF spikes at the switching edges | Compare full bandwidth with 20 MHz limit (LeCroy example: 31 mVp-p at 200 MHz, 13 mVp-p at 20 MHz) | Parasitic inductance of loops and traces, switching-edge ringing; largely a probing artefact unless it persists with a correct tip-and-barrel or coax set-up | VERIFIED (R1, R2, R3, R6) |
| Low-frequency ripple at twice mains (120 Hz in a 60 Hz country) | Timebase 2-5 ms/div, trigger source "Line", 20 MHz limit; averaging removes the unsynchronised switching ripple | Primary bulk capacitor / PFC stage or loop gain, more visible at full load and low line | UNVERIFIED (no fetched source covered this; ATX only confirms that the band starts at 10 Hz) |
| Common-mode pickup | Touch the tip to the ground point with the barrel on the same point: whatever is displayed is set-up pickup, not rail noise | Probe loop / grounding | Method UNVERIFIED (standard practice); pickup mechanism VERIFIED (R5, R3) |

### 7.4 Power-up captures (more relevant to this symptom than steady-state ripple)

Inference from sections 1-6; no source prescribes this exact procedure.

- DC coupling, 10x probes, full bandwidth or 20 MHz, single-shot, 10-20 ms/div to see the 50 ms ramp, then zoom.
- Channels: 5 V, 3.3 V, 1.8 V core (MIC29302 output), and the CPU RESET pin; repeat with nSTATUS / CONF_DONE of each FPGA.
- Trigger on 5 V rising through about 1 V. Capture a good start and a bad start with the same settings, and the ATX supply as the reference.
- Also capture the re-plug of the DC connector that revives the board: it is a much faster edge than the PSU's own soft start, which is itself a clue about ramp-shape sensitivity (hypothesis, UNVERIFIED).

## 8. Bench pass/fail criteria

"Fail" means outside a limit read in a manufacturer document; it flags a candidate cause, not a proven one. The decisive test for any candidate is correlation: the anomaly is present on bad starts and absent on good starts and with the ATX supply.

| # | Measurement | Pass | Fail / suspicious | Basis |
|---|---|---|---|---|
| 1 | 5 V DC level at the board, steady state | 4.85-5.15 V (PSU spec); at least above the supervisor's worst-case threshold plus ripple (above about 4.85 V for an L-class part) | Below 4.75 V with an L-class or TPS3809I50-class supervisor; below 4.5 V at any time (CPU limit) | 6.1, 4, 2 |
| 2 | 3.3 V DC level at the board | 3.20-3.40 V (PSU spec); 3.00-3.60 V (FLEX 6000A and 20KE VCCIO limit) | Below 3.00 V or above 3.60 V | 6.1, 1.1, 1.2 |
| 3 | 1.8 V core at the EP20K200E | 1.71-1.89 V including ripple | Outside that window; any excursion above 2.5 V (absolute maximum) | 1.1 |
| 4 | Ramp time of 3.3 V and 1.8 V | Each reaches its minimum operating level in 100 ms or less (PSU states 50 ms; ATX 20 ms or less) | Longer than 100 ms | 1.1, 1.2, 6 |
| 5 | Ramp shape of 3.3 V and 1.8 V | Monotonic: no dip, plateau-with-reversal or restart between 10 % and 90 % | Any negative slope or step back during the ramp; compare bad start with good start | 1.1, 1.2 |
| 6 | CPU RESET versus rails | RESET stays asserted until 5 V, 3.3 V and 1.8 V are all inside their windows, then for a clean 120-560 ms, with one single edge | RESET released before a rail is in window; multiple edges (chatter); no reset pulse at all | 4, 2 |
| 7 | RESET duration | Far above 320 ns (16 CLK2 cycles) with CLK2 already running | CLK2 not oscillating when RESET is released | 2 |
| 8 | BUSY# at the falling edge of RESET | High | Low or floating (starts self test) | 2 |
| 9 | nSTATUS / CONF_DONE in the dead state | Both high (FPGAs configured) | nSTATUS held low, or CONF_DONE low: FPGA not configured or stopped after a VCC fault | 1.3 |
| 10 | Ripple and noise at the PSU connector, Mean Well method, rated-like load | 100 mVp-p or less on 3.3 V and 5 V; 150 mVp-p or less on 12 V and 24 V | Above those values (PSU out of its own spec) | 6.1, 6.2 |
| 11 | Same rails against the ATX reference figures | 50 mVp-p or less on 3.3 V and 5 V, 120 mVp-p on 12 V (the level the board is known to work at) | Between 50 and 100 mVp-p: inside PSU spec but worse than the working reference; only meaningful if it correlates with failures | 6.3 |
| 12 | Ripple at the load (tip-and-barrel on a decoupling capacitor near CPU/FPGA) | Rail minimum (DC minus half the p-p) stays above 4.5 V / 3.00 V / 1.71 V | Minimum crosses a limit; note that dips of about 20 us or shorter do not trip the supervisor | 2, 1, 4 |
| 13 | Full bandwidth versus 20 MHz | Spikes shrink sharply with the limit and with a shorter ground: probing artefact / edge noise | Large amplitude remains at 20 MHz with tip-and-barrel: real ripple (output filter) | 7.3 |
| 14 | Line-synchronous component (trigger "Line") | No visible twice-mains component | Clear twice-mains ripple growing with load (hypothesis: primary side) | 7.3 (UNVERIFIED cause) |
| 15 | 5 V and 12 V load current drawn by the scanner | 5 V at 2 A or more; 12 V at 0.2 A or more | Below the PPQ-1003D minimum load: regulation of the other rails not guaranteed | 6.1 |
| 16 | MIC29302 enable pin and input during the ramp | Enable crosses 0.8-2.4 V once; input above about 2.4 V before the core is needed | Enable hovering between thresholds or re-crossing; core rail stepping | 5 |
| 17 | A/B test | Fault disappears with ATX and reappears with PPQ under identical captures; one of rows 1-16 differs between them | No measurable difference in rows 1-16: look beyond the supply (connector contact, reset circuit, CLK2) | all |

## 9. Search log

24 distinct web searches were run (Altera APEX 20K / FLEX 6000 data sheets, AN 116, Altera POR; Intel386 EX datasheet and manual reset sections; Am29LV/Am29F hardware data protection; MAX809, ADM809, LM809, TPS3809, MIC809/811 supervisors; MIC29302; Mean Well PPQ-1003 and ripple method; ATX12V ripple and rise time; TI, ADI, Tektronix, TDK-Lambda, LeCroy ripple measurement; low-frequency ripple diagnosis). Pages that could not be read: iastate.edu APEX mirror (request rejected), tracopower.com ripple-noise PDF (fetch error).
