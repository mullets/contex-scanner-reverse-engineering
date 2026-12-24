# PPQ-1003D — critical review of the supply on 9 Dec 2026

*Translated from [docs/pt-BR/fonte-analise-critica-2026-12-09.md](../pt-BR/fonte-analise-critica-2026-12-09.md). Historical: the PPQ-1003D was retired on 15 Dec and replaced by an ATX supply.*

Status: analysis of documents, logs and two photographs. No new measurement or physical intervention carried out. Repository base: a45921e42609ee115d12e7bc06d2e4964463c63b.

## 1. Working conclusion

There is strong reason to investigate power, but not to state that the supply permanently damaged the FireWire. The [9 Dec log](../../logs/console/2026-12-09-1020-PRIMEIRO-LOGIN-SBP-OK-imac-xp.txt) records SBP LOGIN, an answer without additional error information, TEST UNIT READY and INQUIRY with data transfer. The recorded configuration includes the recapped PPQ, a new cable and host/scanner on the same power strip. Since several conditions changed, the success is not attributed to the recap alone. The sequence ends with unsupported SCSI command 1Eh and logout: that event, on its own, is not a power fault.

The current-state page still declared the 7 Dec revision at that time. Check the 8–9 Dec logs before treating its description of "no login" as current.

## 2. Four distinct problems

| Symptom | Candidates | Discriminating evidence still needed |
|---|---|---|
| Supply with no output or trying to start | auxiliary supply/VCC, control, protection, assembly | output waveform under known load; primary-side diagnosis by an equipped technician |
| Outputs present, panel does not start | sequence/reset, contact, drop on returns, scanner load | record whether the rails exist on the IMDB during the failure and compare with a good start |
| Hiss | operation outside the specified load, oscillation, magnetics, repetitive protection | correlation with load and outputs; sound alone does not identify a component |
| Loss of communication | cable/port/ground, local supply, protocol/driver | console and host synchronised, rails observed in the same condition |

Do not reproduce the fault by reseating J18 while energised. Recovery by reseating is a historical record, not a test procedure.

## 3. What the recap actually showed

According to the [component list](../pt-BR/fonte-ppq-lista-componentes.md):

- C9 had cracked solder: concrete evidence of a connection problem, without showing it was the only cause.
- C40 was fitted as 1 µF and then corrected to 4.7 µF. A factor of 4.7 can change a time constant, but the node's exact function needs tracing; do not attribute a failure mode to it without that.
- C44/C49/C51 appear as 1200 µF on Vagner's supply and 2200 µF in the earlier repair of our own. The comparison is not automatic proof of the original value for every revision: check board revision, photos and position identification.
- At 2200 µF, capacitance is about 83% higher than 1200 µF. At the same voltage, charge and stored energy increase in the same proportion. That can change the start-up, but does not prove overload or overshoot; ESR, ripple current, load and compensation also matter.
- C43 22 µF/25 V versus 22 µF/50 V: the printed voltage is the component's limit, not the voltage imposed by the circuit. Restoring the correct specification is appropriate; the rating difference alone does not explain the fault.
- ESR of 1.1–1.2 ohm on the three large capacitors is not enough to condemn them all without checking instrument, contact, method and a reference part. Capacitance within tolerance does not certify operation under ripple either.
- HYNCDZ/Ketuo without an identified series means unverified specifications; brand alone does not prove a defect. A random low-ESR or polymer capacitor is not automatically a correct replacement either.

The retrospective records initially forgotten components, pad repairs and the ZD8 splice. The continuity of the repairs and the FINAL assembled configuration take precedence over new speculative replacements.

## 4. Start-up and protection: avoiding the wrong conclusion

Fairchild's FAN4803 datasheet describes enabling around 12 V and shutting down near 9.1 V by UVLO. An auxiliary supply that cannot sustain the controller can produce repeated attempts. Applying this mechanism to C19 on this board requires confirming its connection; its position is not enough.

Mean Well's datasheet distinguishes overload limiting, with automatic recovery, from over-voltage shutdown that requires re-powering. Therefore:

- historical recovery by removing and refitting J18 while keeping AC weakens the hypothesis of a latched OVP as the only explanation;
- it does not prove the contact is the cause: removing the load can also change control conditions;
- recovery only after removing AC is compatible with a latch, but does not identify it without other observations.

The OVP trip limits are NOT acceptable limits for powering the scanner. An output below the trip point can still exceed the equipment's range.

Do not use an ESP32, an improvised divider or a battery-powered handheld oscilloscope as a substitute for properly isolated instrumentation on the primary. The historical suggestions to measure VCC on that side need professional review; they are not needed for the first round on the secondary.

## 5. Minimum load and the 3.3 V loop

The D model table specifies a minimum of 2 A on the 5 V channel and 0.2 A on 12 V. So a test with no load, or with load only on 5 V, is not a complete test under the specified conditions.

As a sizing calculation, not an instruction to build: 2 A at 5 V equals 2.5 ohm and 10 W; 0.2 A at 12 V equals 60 ohm and 2.4 W. The resistor's rating must consider dissipation and mounting; a 10 W resistor dissipating 10 W has no thermal margin. Prefer a properly sized bench load.

The 3.3 V mag-amp block makes an interaction with the main channel plausible, but does not allow assuming that every drop on 3.3 V comes from the regulator. First compare voltage at the supply, at the connector and next to the IMDB, including the return. If 5 V stays stable and only 3.3 V varies at the supply itself, the investigation focuses on the 3.3 V branch; if both vary, also examine the common supply/control.

## 6. Photographs and identification

IMG_5914 (centre/optos) and IMG_5915 (outputs/SVR2/Q4) were inspected. The first is from a stage with capacitors removed; it does not necessarily represent the final state. The SCR1 silkscreen near the controller does not by itself show that the thyristor is currently absent. Do not state that the OVP is disabled from that photo alone.

The documents disagree between U3 and U5 for the FAN4803 and the secondary IC. Temporarily use functional identifiers: primary controller, secondary IC, left/right opto. Photograph marking and silkscreen together before guiding measurements by reference. Associating each opto with feedback or OVP needs continuity, not left/right position.

## 7. Proposed next round

1. Consolidate the came-out/went-back list and current configuration, polarities, continuity of pads/splices, presence and orientation of the components touched. Cold work, under safe electrical conditions.
2. Supply on a proper bench, without the scanner as the first load; test with documented loads on the specified channels.
3. Record whether the fault is no output, rise/fall-back, or stable outputs with the scanner stuck. The DSO152 helps with slow events; its 200 kHz bandwidth does not rule out fast spikes.
4. With outputs confirmed, compare starts with a correct reference keeping board, firmware, panel, cables and host. The ATX below range is not a definitive reference.
5. Prioritise contact/return and reset if outputs are stable during a panel failure; prioritise the supply if the problem also appears under a test load.
6. VCC/PFC measurements on the primary are left to a technician with appropriate instrumentation if the earlier tests do not isolate the fault.

## Sources

- [Mean Well PPQ-1003, 2015 revision, D model table and protections](https://www.meanwellaustralia.com.au/sites/default/files/2024-09/MEAN%20WELL%20PPQ-1003%20DATA%20SHEET.pdf).
- [Fairchild FAN4803, revision 1.2.3, original datasheet hosted by DigiKey](https://media.digikey.com/pdf/Data%20Sheets/Fairchild%20PDFs/FAN4803.pdf).
- [Recap retrospective](psu-retrospective-2026-12-08.md), [inventory and corrections](../pt-BR/fonte-ppq-lista-componentes.md).
- [Photo IMG_5914](../../hardware/photos/2026-12-08_psu-rafael-desmontada/16-IMG_5914-centro-optos.png) and [IMG_5915](../../hardware/photos/2026-12-08_psu-rafael-desmontada/17-IMG_5915-saidas-svr2-q4.png).
